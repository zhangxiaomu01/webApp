using System.Diagnostics;
using static World;

// Run from project root: dotnet run --project tests/e2e/Acceptance.csproj -c Release
// Link the game's simulation without initializing Godot, opening user:// or touching player files.
const int seed = 1701;
const int bridge = 0, dam = 1, rock = 2, wall = 3, bandit = 4;
int failures = 0;
void Test(string name, Action run)
{
    try { run(); Console.WriteLine($"PASS {name}"); }
    catch (Exception ex) { failures++; Console.Error.WriteLine($"FAIL {name}  {ex}"); }
}
void Require(bool ok, string message)
{
    if (!ok) throw new InvalidOperationException(message);
}
void Move(World w, int goal = -1, int target = -1)
{
    Require(w.Find(goal,target,out var path), $"unreachable goal {goal}, target {target}, hero {w.Hero}");
    foreach (var c in path)
    {
        Require(w.Walk(c) && Math.Abs(X(c)-X(w.Hero))+Math.Abs(Y(c)-Y(w.Hero))==1, "invalid step");
        w.Hero = c;
    }
    if (goal>=0) Require(w.Hero==goal, "path stops short");
}
void Strike(World w,int t)
{
    Move(w,target:t);
    var expected = (int[])w.Durability.Clone();
    expected[t]--;
    w.Hit(t);
    Require(expected[t]>=0 && w.Durability.SequenceEqual(expected), $"unexpected damage on {Targets[t]}");
    Require(w.Walk(w.Hero), "stranded after destruction");
}
void Miss(World w,int t)
{
    var before=w.Encode();
    w.Hit(t);
    Require(w.Encode()==before, "invalid hit changed world");
}
World Reload(World w)
{
    var save=w.Encode();
    var other=Decode(save);
    Require(other.Encode()==save && Map(other).SequenceEqual(Map(w)), "round trip changed state");
    return other;
}
IEnumerable<(bool,bool,bool,bool)> Map(World w)
{
    for(int c=0;c<W*H;c++)
        yield return (w.Walk(c), w.Water(X(c),Y(c)), w.Canal(X(c),Y(c)), w.Bridge(X(c),Y(c)));
}
void Audit(World w)
{
    var alive=w.People.Where(p=>p.AgeAtDeath<0).ToArray();
    Require(alive.Length>=10000 && w.Alive==alive.Length && w.Deaths==w.People.Count-alive.Length, "census mismatch");
    Require(w.People.Select(p=>p.Id).Distinct().Count()==w.People.Count,"duplicate identity");
    Require(w.People.All(p=>!string.IsNullOrWhiteSpace(p.Name) && p.Taste>=0 && p.Taste<Tastes.Length &&
        p.Life.Count>0 && p.Friend>=0 && p.Friend<w.People.Count && p.Friend!=p.Id), "invalid personal history/relationships");
    Require(alive.All(p=>p.Hp>0 && !p.Buried && w.Age(p)>=0 && w.Age(p)<p.Lifespan), "invalid living status");
    Require(w.People.Where(p=>p.AgeAtDeath>=0).All(p=>p.Hp==0 && p.Life.Count(s=>s.Contains("寿尽"))==1 &&
        p.Life.Count(s=>s.Contains("葬于"))==(p.Buried ? 1 : 0)), "duplicate or missing death/burial");
}

Test("Q1 seed replay", () =>
{
    var a=Create(seed);
    var b=Create(seed+1);
    var replay=Create(seed);
    Require(a.Encode()==replay.Encode() && Map(a).SequenceEqual(Map(replay)), "same seed differs");
    Require(!Map(a).SequenceEqual(Map(b)), "adjacent seed leaves all map layers equal");
    Require(a.People.Zip(b.People).Any(pair=>pair.First.Taste!=pair.Second.Taste), "all preferences identical");
    foreach (var t in Enumerable.Range(0,Targets.Length)) Require(a.Find(-1,t,out _), $"initial target {t} unreachable");
});
Test("Q2 resident population and immutable histories", () =>
{
    var w=Create(seed);
    Audit(w);
    var old=w.People.ToDictionary(p=>p.Id,p=>(p.Name,p.Taste,life:p.Life.ToArray()));
    w.Advance(3600);
    Audit(w);
    Require(w.Deaths>0 && w.People.Count>old.Count && w.People.Any(p=>p.Buried), "time advanced without turnover");
    foreach (var (id,p) in old)
    {
        var next=w.People[id];
        Require(next.Id==id && next.Name==p.Name && next.Taste==p.Taste &&
            next.Life.Take(p.life.Length).SequenceEqual(p.life), $"identity {id} overwritten");
    }
    Console.WriteLine($"  alive={w.Alive} all={w.People.Count} deaths={w.Deaths} buried={w.People.Count(p=>p.Buried)}");
});
Test("Q2 correspondence and postponed moves", () =>
{
    var w=Create(seed);
    int sent=0,received=0,deferred=0,moved=0;
    for(int season=0;season<40;season++)
    {
        var previous=w.People.Select(p=>(p.Home,count:p.Life.Count)).ToArray();
        w.Advance(90);
        foreach(var p in w.People.Take(previous.Length))
        {
            var (home,start)=previous[p.Id];
            if(p.Home!=home)
            {
                Require(p.Hp==10, $"sick migrant {p.Id}");
                moved++;
            }
            for(int i=start;i<p.Life.Count;i++)
            {
                var entry=p.Life[i];
                if(entry.Contains("因病暂缓迁居"))
                {
                    Require(home==p.Home && p.Hp is >0 and <10, $"invalid postponement {p.Id}");
                    deferred++;
                }
                if(entry.Contains("来信"))received++;
                if(!entry.Contains("致信"))continue;
                var friend=w.People[p.Friend];
                var invite=Tastes[p.Taste];
                Require(entry.Contains(friend.Name) && entry.Contains(invite) && friend.AgeAtDeath<0 &&
                    friend.Life.Skip(previous[friend.Id].count).Count(item=>item.Contains(p.Name+"来信") &&
                    item.Contains(invite) && item.Contains(w.Stamp))==1, $"unmatched message {p.Id} to {friend.Id}");
                sent++;
            }
        }
    }
    Require(sent>0 && sent==received && deferred>0 && moved>0, "empty or unpaired event set");
    Console.WriteLine($"  paired messages={sent} postponed={deferred} moves={moved}");
});
Test("Q3 serial / parallel / save midway", () =>
{
    var a=Create(seed);
    var b=Create(seed);
    var c=Create(seed);
    var timer=Stopwatch.StartNew();
    a.Advance(3600,false);
    var serial=timer.Elapsed.TotalMilliseconds;
    timer.Restart();
    b.Advance(3600,true);
    Console.WriteLine($"  10 years single observation: serial={serial:F1}ms parallel={timer.Elapsed.TotalMilliseconds:F1}ms");
    c.Advance(89);
    Require(c.Day==89 && c.Season==0 && c.Delivered==0, "early seasonal event");
    c.Advance(1);
    Require(c.Day==90 && c.Season==1 && c.Delivered==3, "season boundary skipped");
    c.Advance(723);
    c=Reload(c);
    c.Advance(3600-813);
    Require(a.Day==3600 && a.Season==0 && a.Delivered==120 && a.Grain==128, "wrong seasonal accounting");
    var expected=a.Encode();
    Require(expected==b.Encode() && expected==c.Encode(), "different schedule changed state");
});
Test("Q4 combat / misses / saved partial damage", () =>
{
    var w=Create(seed);
    Miss(w,bandit);
    foreach (var hp in new[]{8,6,6})
    {
        Strike(w,bandit);
        Require(w.Hp==hp, "counterattack mismatch");
        w=Reload(w);
    }
    Miss(w,bandit);
});
Test("Q4 building and bridge", () =>
{
    var w=Create(seed);
    Strike(w,wall);
    Require(!w.Walk(Sites[wall]), "wall disappeared early");
    Strike(w,wall);
    Require(w.Walk(Sites[wall]) && w.Walk(Sites[bridge]), "wall destruction affects route");
    Miss(w,wall);
    Move(w,Sites[wall]);
    Move(w,Sites[bridge]);
    for(int hit=1;hit<=3;hit++)
    {
        Strike(w,bridge);
        Require(w.Walk(Sites[bridge])==(hit<3) && w.Water(14,9), "bridge support or old river incorrect");
    }
    Miss(w,bridge);
    w=Reload(w);
    w.Advance(90);
    Require(!w.Diverted && w.Delivered==0 && w.Grain==8, "damaged bridge affects water or freight incorrectly");
});

World Divert(int worldSeed, int first, int second)
{
    var w=Create(worldSeed);
    var original=w.People.Select(p=>p.Life.Count).ToArray();
    var origin=w.Villagers[1];
    int east=Cell(w.Channel,10), west=Cell(14,10);
    foreach (var t in new[]{first,second})
    {
        for(int i=1;i<=(t==rock?2:3);i++)
        {
            Strike(w,t);
            var active=t==second && w.Durability[t]==0;
            Require(w.Diverted==active && w.Walk(west)==active && w.Walk(east)!=active &&
                w.Water(X(west),10)!=active && w.Water(X(east),10)==active, "unexpected flood map");
            Require(w.Lost==(active?4:0) && w.Grain==8-w.Lost, "wrong loss");
            if(t==first && i==1) w=Reload(w);
        }
        Miss(w,t);
        w=Reload(w);
    }
    Require(w.Villagers[1]!=origin && w.Walk(w.Villagers[1]), "keeper did not evacuate to safety");
    foreach(var p in w.People)
        Require(p.Life.Count==original[p.Id]+(p.Id<3?1:0), $"unexpected river history on {p.Id}");
    Require(w.People[1].Life.Last().Contains("避") && w.People[1].Life.Last().Contains(w.Stamp), "missing dated evacuation");
    Move(w,west);
    Move(w,Cell(11,9));
    Move(w,west);
    Require(!w.Find(east,-1,out _), "flooded goal reachable");
    w.Advance(360);
    Require(w.Lost==4 && w.Delivered==0 && w.Grain==4 && w.People[1].Life.Count(s=>s.Contains("避"))==1,
        "flood effects repeated on later seasons");
    return Reload(w);
}
foreach (int s in new[]{seed,seed+1})
    Test($"Q5/Q6 reverse diversion, no duplicates, replay seed={s}", () =>
    {
        var a=Divert(s,dam,rock);
        var b=Divert(s,rock,dam);
        Require(Map(a).SequenceEqual(Map(b)) && a.Villagers.SequenceEqual(b.Villagers) &&
            a.People.Zip(b.People).All(pair=>pair.First.Life.SequenceEqual(pair.Second.Life)), "order changed river outcome");
    });
Test("Q7 world continues after death", () =>
{
    var w=Create(seed);
    foreach(var t in new[]{4,4,4,5,5,5,6}) Strike(w,t);
    Require(w.Hp==0, "hero survived lethal counterattack");
    Miss(w,6);
    w=Reload(w);
    w.Advance(360);
    Require(w.Day==360 && w.Hp==0 && w.Deaths>0 && w.Durability[4]==0, "world stopped or reset");
});
Test("Q8 atlas generation", () =>
{
    var reference = new Atlas(seed);
    Console.WriteLine($"  seed {seed} town 1={reference.Town[1]}");
    var replay = new Atlas(seed);
    Require(reference.Heightmap.SequenceEqual(replay.Heightmap) && reference.Town.SequenceEqual(replay.Town)
        && reference.Sect.SequenceEqual(replay.Sect) && reference.Lodes.SequenceEqual(replay.Lodes), "atlas replay");
    var next = new Atlas(seed+1);
    Require(!reference.Heightmap.SequenceEqual(next.Heightmap) && !reference.Town.SequenceEqual(next.Town), "atlas variation");
    var seeds = new[]{1,2,999999}.Concat(Enumerable.Range(1670,64)).ToArray();
    double nearest = double.MaxValue;
    string pair = "";
    foreach (var s in seeds)
    {
        var atlas = new Atlas(s);
        var sites=atlas.Town.Concat(atlas.Sect).ToArray();
        Require(atlas.Town.Length==Towns.Length && atlas.Sect.Length is 5 or 6 && atlas.Lodes.Length is 2 or 3,
            $"bad atlas counts seed={s}");
        Require(sites.Distinct().Count()==sites.Length, $"overlapping site seed={s}");
        foreach(var (x,y) in sites)
            Require(x>=0 && x<Atlas.Width && y>=0 && y<Atlas.Height && atlas.Heightmap[x+Atlas.Width*y]>0,
                $"water/out of bounds seed={s} ({x},{y})");
        for(int i=0;i<sites.Length;i++)
        for(int j=i+1;j<sites.Length;j++)
        {
            var dx=sites[i].X-sites[j].X;
            var dy=sites[i].Y-sites[j].Y;
            // Half-resolution terrain. Reserve 68 x 50 display pixels per icon and name.
            Require(Math.Abs(dx)>=34 || Math.Abs(dy)>=25, $"crowded locations {i}/{j}, seed={s}");
            var d=Math.Sqrt(dx*dx+dy*dy);
            if(d<nearest){nearest=d;pair=$"seed={s} sites {i}={sites[i]}, {j}={sites[j]}";}
        }
    }
    Console.WriteLine($"  seeds={seeds.Length} nearest={nearest:F2} {pair}");
});
return failures==0 ? 0 : 1;
