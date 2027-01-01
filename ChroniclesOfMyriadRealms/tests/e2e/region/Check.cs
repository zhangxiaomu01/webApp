using static World;

// Run this harness on v2 only. No changes to the global game clock, settings or real saves.
const int seed = 1701;
int failures=0,passed=0;
void Case(string title,Action run)
{
    try { run(); Console.WriteLine("PASS "+title); passed++; }
    catch(Exception e) {Console.Error.WriteLine($"FAIL {title} {e.Message}"); failures++;}
}
void Check(bool ok,string why)
{
    if(!ok) throw new InvalidOperationException(why);
}
int Distance(int a,int b)=>Math.Abs(X(a)-X(b))+Math.Abs(Y(a)-Y(b));
void Break(World w,int t)
{
    Check(w.Find(-1,t,out var steps),$"no player path to {Targets[t]}");
    foreach(int c in steps)
    {
        Check(Distance(c,w.Hero)==1 && w.Walk(c),"player path invalid");
        w.Hero=c;
    }
    for(int i=w.Durability[t]-1;i>=0;i--)
    {
        w.Hit(t);
        Check(w.Durability[t]==i,$"failed to hit {Targets[t]}");
    }
}
void Same(World a,World b)
{
    var aa=a.Encode();
    var bb=b.Encode();
    if(aa==bb)return;
    int i=0;
    while(i<Math.Min(aa.Length,bb.Length)&&aa[i]==bb[i])i++;
    string At(string s)=>s.Substring(Math.Max(0,i-72),Math.Min(s.Length-Math.Max(0,i-72),144));
    throw new Exception($"diverged at {a.Now}: {At(aa)} <> {At(bb)}");
}
World RoundTrip(World w)
{
    var loaded=Decode(w.Encode());
    Same(w,loaded);
    return loaded;
}

Case("R1 region and work assignments",()=>
{
    var w=Create(seed);
    Check(W==132 && H==100 && w.Locals.Length==64 && w.Villagers.Length==64 && w.Alive==10000,"population/region");
    Check(w.Locals.Select(d=>d.Person).Distinct().Count()==64,"duplicate active identity");
    Check(w.Locals.Select(d=>d.Bed).Distinct().Count()==64,"shared bed");
    Check(w.Locals.Select(d=>d.Work).Distinct().Count()==64,"duplicate job tile");
    var sharedFood=w.Locals.GroupBy(d=>d.Meal).Where(g=>g.Count()>1)
        .Select(g=>$"({X(g.Key)},{Y(g.Key)}) #"+string.Join(" #",g.Select(d=>d.Person+1))).ToArray();
    Check(sharedFood.Length==0,"duplicate meal tile "+string.Join(", ",sharedFood));
    var invalid=w.Locals.SelectMany(d=>new[]{d.Bed,d.Work,d.Meal,d.Rest}
        .Where(c=>!w.Walk(c)||!w.Find(c,-1,out _)).Select(c=>$"#{d.Person+1} ({X(c)},{Y(c)}) {d.Place}")).ToArray();
    Check(invalid.Length==0,"inaccessible "+string.Join(", ",invalid));
    foreach(var d in w.Locals)
    {
        var job=w.People[d.Person].Job;
        var x=X(d.Work);var y=Y(d.Work);
        var court=Courts.FirstOrDefault(c=>c.In(x,y));
        bool rightJob=job switch {
            0 or 1=>x is >=70 and <=92 && y is >=39 and <=51,
            2=>x<24 && (w.Farm(x,y)||w.Farm(x+1,y+1)||w.Farm(x-1,y-1)),
            3 or 6=>court.Name is "济仁丹房" or "栖霞观" or "听雨客舍" or "醉春楼" ||
                x is >=45 and <=60 && y is >=37 and <=48,
            4=>x is >=29 and <=43 && y is >=39 and <=48,
            5=>y<19 && x<59,
            7=>court.Name is "问剑堂" or "栖霞观" || x is >=76 and <=90 && y is >=50 and <=62 || x==45 && y==51,
            8=>x is >=92 and <=105 && y is >=49 and <=62,
            9=>x is >=23 and <=30 or >=105 and <=114,
            _=>false
        };
        Check(rightJob,$"person #{d.Person+1} {Jobs[job]} at ({x},{y})");
        if(Courts.Any(c=>c.Name==d.Place))
            Check(court.Name==d.Place,$"place mismatch #{d.Person+1}");
        Check(Courts[d.House].In(X(d.Bed),Y(d.Bed)) && Courts[d.House].Art=="homes","bed outside home");
        foreach(int site in new[]{d.Bed,d.Work,d.Meal,d.Rest}) Check(w.Walk(site),$"blocked destination for #{d.Person+1}");
    }
    foreach(var court in Courts) Check(w.Find(court.Door,-1,out _),"unreachable "+court.Name);
    foreach(var point in new[]{Cell(38,13),Cell(15,49),Cell(108,49),Cell(63,66),Cell(31,95),Cell(102,12)})
        Check(w.Find(point,-1,out _),$"unreachable ({X(point)},{Y(point)})");
    var first=w.Locals[0];
    Console.WriteLine($"  {w.Clock} #1 at {X(w.Villagers[0])},{Y(w.Villagers[0])} target {X(first.Work)},{Y(first.Work)} phase {first.Phase}");
});

Case("R2 physical attendance and reward boundaries",()=>
{
    var w=Create(seed);
    var jumped=Create(seed);
    int end=3*1440;
    jumped.AdvanceMinutes(end-jumped.Now);
    // A few early risers already reached work before the player spawned.
    var at=w.Locals.Select((d,i)=>w.Villagers[i]==d.Goal?d.Arrive:-1).ToArray();
    var doors=new HashSet<int>();
    while(w.Now<end)
    {
        var old=w.Locals.Select((d,i)=>(pos:w.Villagers[i],d.Phase,d.Meals,d.Sleeps,d.Shifts,d.Coins,d.Energy,d.Satiety)).ToArray();
        w.AdvanceMinutes(1);
        for(int i=0;i<Local;i++)
        {
            var d=w.Locals[i]; int pos=w.Villagers[i];var p=old[i];
            if(d.Blocked||!w.Walk(pos)||Distance(pos,p.pos)>2)throw new Exception($"#{i+1} invalid at {w.Now} {d.Place}");
            // The final minute of a visit still counts if the next errand begins now.
            int held=at[i]<0?-1:w.Now-at[i];
            bool gotMeal=p.Phase is 0 or 2 or 5 && held==10;
            bool gotPay=p.Phase is 1 or 4 && held==60;
            bool gotSleep=p.Phase==7 && held==60;
            if(p.Phase!=d.Phase || pos!=d.Goal)at[i]=-1;
            if(pos==d.Goal && at[i]<0)at[i]=w.Now;
            if(pos==d.Work)doors.Add(i);
            if(d.Meals-p.Meals!=(gotMeal?1:0) || d.Shifts-p.Shifts!=(gotPay?1:0) ||
                d.Sleeps-p.Sleeps!=(gotSleep?1:0) || d.Coins-p.Coins!=(gotPay?3:0))
                throw new Exception($"reward at minute {w.Now} #{i+1} phase {d.Phase}, held {held}, position {pos}, goal {d.Goal}");
            if(gotMeal && d.Satiety!=Math.Min(100,p.Satiety+30) || gotSleep && d.Energy!=100)
                throw new Exception($"food/sleep mismatch #{i+1}");
        }
    }
    var missed=w.Locals.Where(d=>d.Meals!=9||d.Shifts!=6||d.Sleeps!=3).Select(d=>$"#{d.Person+1}={d.Meals}/{d.Shifts}/{d.Sleeps}").ToArray();
    Console.WriteLine($"  3 days: {doors.Count} work tiles reached; meals={w.Locals.Sum(d=>d.Meals)} shifts={w.Locals.Sum(d=>d.Shifts)} sleeps={w.Locals.Sum(d=>d.Sleeps)}");
    Check(missed.Length==0,string.Join(", ",missed));
    Same(w,jumped);
});
Case("R3 approach, partial work and restore before payday",()=>
{
    var w=Create(seed);
    while(w.Now<610 && w.Villagers[0]!=w.Locals[0].Work)w.AdvanceMinutes(1);
    Check(w.Now<610,"carrier never arrived");
    int arrival=w.Now;
    w.AdvanceMinutes(59);
    Check(w.Locals[0].Coins==0,"paid too soon");
    var saved=RoundTrip(w);
    w.AdvanceMinutes(1);
    saved.AdvanceMinutes(1);
    Same(w,saved);
    Check(w.Locals[0].Coins==3,"missed wage");
    w.AdvanceMinutes(4);
    Check(w.Locals[0].Coins==3,"double wage");
    Console.WriteLine($"  #1 arrives {TimeOf(arrival)}, paid {TimeOf(arrival+60)}");
});
Case("R4 break bridge west of river during crossing",()=>
{
    var w=Create(seed);
    while(w.Now<600 && X(w.Villagers[0])<53)w.AdvanceMinutes(1);
    Check(w.Now<600 && X(w.Villagers[0])<64,"no westbound test setup");
    Break(w,0);
    Check(w.Locals[0].Blocked,"carrier thought he could walk on water");
    var jumped=RoundTrip(w);
    int end=1440*3;
    jumped.AdvanceMinutes(end-w.Now);
    while(w.Now<end)
    {
        w.AdvanceMinutes(1);
        Check(X(w.Villagers[0])<64 && w.Walk(w.Villagers[0]),"carrier crossed broken bridge");
        Check(w.Locals[0].Coins==0,"paid offsite");
    }
    Same(w,jumped);
    Check(w.Locals[0].Meals==9 && w.Locals[0].Sleeps==3,"west bank amenities inaccessible");
    Check(w.Locals[1].Coins==18&&w.Locals[2].Coins==18,"local employment blocked");
    Check(w.People[0].Life.Count(e=>e.Contains("路断"))==1,"repeated complaint");
    w.Advance(87);
    Check(w.Day==90&&w.Grain==8&&w.Delivered==0,"bridge freight");
});
Case("R5 destroy underfoot and after crossing",()=>
{
    foreach(int x in new[]{64,70})
    {
        var w=Create(seed);
        while(w.Now<600 && X(w.Villagers[0])<x)w.AdvanceMinutes(1);
        int c=w.Villagers[0];
        Check(w.Now<600 && (x!=64 || w.Bridge(X(c),Y(c))),"no crossing found");
        Break(w,0);
        Check(w.Walk(w.Villagers[0]),"carrier left on destroyed span");
        bool west=X(w.Villagers[0])<64;
        Check(x!=70 || !west,"carrier teleported across river");
        w.AdvanceMinutes(1440-w.Now);
        Check(w.Locals[0].Coins==(west?0:6),"bank wages");
        Check(w.Locals[0].Sleeps==(west?1:0) && w.Locals[0].Meals==(west?3:1),"remote meal/sleep");
    }
});
Case("R6 diversion in transit, 90 minute refuge and split save",()=>
{
    foreach(int s in new[]{seed,seed+1})
    {
        var a=Create(s);var b=Create(s);
        Break(a,1);Break(b,2);
        Check(!a.Diverted && !b.Diverted && a.Lost==0 && b.Lost==0,"partial works caused losses");
        int prior=a.Villagers[1];
        Break(a,2);Break(b,1);
        Check(a.Diverted&&a.Lost==4&&b.Diverted&&b.Lost==4,"wrong loss");
        Check(a.Locals[1].Phase==8 && prior==a.Villagers[1],"keeper didn't begin evacuation where standing");
        int now=a.Now;
        for(int i=1;i<90;i++)
        {
            a.AdvanceMinutes(1);
            if(i==5)a=RoundTrip(a);
            Check(a.Locals[1].Phase==8 && Distance(prior,a.Villagers[1])<=2 && a.Locals[1].Coins==0,"invalid evacuation");
            prior=a.Villagers[1];
        }
        Check(prior==Cell(88,37),"keeper did not reach high ground");
        a.AdvanceMinutes(1);
        Check(a.Now==now+90 && a.Locals[1].Phase!=8,"evacuation didn't end");
        a.Advance(2);b.AdvanceMinutes(2*1440+90);
        Check(a.Villagers.SequenceEqual(b.Villagers) &&
            a.Locals.Zip(b.Locals).All(p=>p.First.Coins==p.Second.Coins && p.First.Meals==p.Second.Meals),"order-dependent outcome");
        Check(a.People[1].Life.Count(line=>line.Contains("浸损"))==1,"duplicate flood");
        Check(a.Locals[0].Coins==0 && a.Locals[2].Coins==a.Locals[2].Shifts && a.Locals[2].Shifts is 4 or 5,
            $"carrier or farm income: seed={s} time={a.Now} coins={a.Locals[0].Coins}/{a.Locals[2].Coins}");
        if(s==seed)
        {
            a.Advance(88);
            Check(a.Grain==4 && a.Delivered==0 && a.Lost==4,"flood freight");
        }
    }
});
Case("R7 forced death at season rollover and replacement",()=>
{
    var w=Create(seed);
    var old=w.People[0];
    // Controlled fixture: one resident reaches their lifespan at the next census.
    old.Lifespan=w.Age(old);
    var oldName=old.Name;
    int bed=w.Locals[0].Bed;
    w.AdvanceMinutes(90*1440-w.Now);
    var successor=w.Locals[0];
    Check(w.Day==90 && old.AgeAtDeath>=0 && !old.Buried && successor.Person!=0 && w.Slot(0)==-1,"missing replacement");
    var current=w.People[successor.Person];
    Check(current.Job==0 && current.Home==0 && current.Life.Any(e=>e.Contains(oldName)) && successor.Bed==bed,"wrong assignment");
    Check(w.Alive==10000 && w.Grain==11 && successor.Coins==0 && successor.Sleeps==0,"inherited income or population error");
    var loaded=RoundTrip(w);
    loaded.Advance(1);
    Check(loaded.Locals[0].Coins==6 && loaded.People[0].Life.SequenceEqual(old.Life),"dead worker or unpaid successor");
    loaded.Advance(89);
    Check(loaded.People[0].Buried && loaded.People[0].Life.Count(e=>e.Contains("葬于"))==1,"bad burial");
});
Case("R8 no repeat morning salary when returning from evacuation",()=>
{
    var w=Create(seed);
    Break(w,1);
    while(w.Now<640 && w.Locals[1].Shifts==0)w.AdvanceMinutes(1);
    var d=w.Locals[1];
    Check(d.Coins==3 && d.Phase==1,"keeper first wage missing");
    int first=w.Now, end=d.Next;
    Break(w,2);
    w.AdvanceMinutes(end-w.Now);
    Check(d.Shifts==1 && d.Coins==3,$"paid twice #2 paid {TimeOf(first)} last {d.Report} by {TimeOf(end)} total {d.Coins}文");
});
Case("R9 mid-shift demolition does not change a saved future",()=>
{
    foreach(int t in new[]{3,0})
    {
        var a=Create(seed);
        a.AdvanceMinutes(605-a.Now);
        Break(a,t);
        var b=RoundTrip(a);
        a.AdvanceMinutes(1);
        b.AdvanceMinutes(1);
        Same(a,b);
    }
});
Case("R10 same night interrupted after midnight",()=>
{
    var w=Create(seed);
    Break(w,2);
    w.AdvanceMinutes(1445-w.Now);
    Check(w.Locals[1].Sleeps==1,"initial night missing");
    Break(w,1);
    w=RoundTrip(w);
    w.AdvanceMinutes(270);
    Check(w.Locals[1].Sleeps==1,$"#2 sleeps={w.Locals[1].Sleeps} by 04:35");
});
Case("R11 representative seeds",()=>
{
    foreach(int n in new[]{1,2,1695,1702,999999})
    {
        var w=Create(n);
        w.AdvanceMinutes(1440-w.Now);
        Check(w.Locals.All(d=>d.Shifts==2&&d.Meals==3&&d.Sleeps==1),$"missed day in seed {n}");
        Check(w.Locals.All(d=>w.Villagers[w.Slot(d.Person)]==d.Bed),$"outside at midnight in seed {n}");
    }
});
Case("R12 diverted and broken, streamed vs saved",()=>
{
    var a=Create(seed);var b=Create(seed);
    foreach(var t in new[]{3,0,1,2})
    {
        a.AdvanceMinutes(4);
        for(int i=0;i<4;i++)b.AdvanceMinutes(1);
        Break(a,t); Break(b,t);
        b=RoundTrip(b);
    }
    a.AdvanceMinutes(3*1440);
    for(int i=0;i<3*1440;i++)b.AdvanceMinutes(1);
    Same(a,b);
});
Case("R13 unbroken season serial and parallel schedule",()=>
{
    var a=Create(seed);var b=Create(seed);
    a.Advance(90,false);
    b.Advance(89);
    b=RoundTrip(b);
    for(int i=0;i<1440;i++)b.AdvanceMinutes(1);
    Same(a,b);
    Check(a.Delivered==3 && a.Lost==0 && a.Grain==11,"unbroken bridge and granary");
    Check(a.Locals.All(d=>d.Coins==540 && d.Shifts==180 && d.Sleeps==90 && d.Meals==271),"seasonal attendance");
});
Case("R14 breached while in transit over future flood plain",()=>
{
    var w=Create(seed);
    Break(w,1);
    while(X(w.Villagers[0])<71 && w.Now<600)w.AdvanceMinutes(1);
    int carrier=w.Villagers[0];
    Check(X(carrier)>=71 && X(carrier)<w.Channel,"test requires carrier on approach");
    Break(w,2);
    Check(w.Villagers[0]==carrier && w.Locals[0].Blocked,"unnecessary teleport or no replanning");
    var viaSave=RoundTrip(w);
    for(int i=0;i<600;i++)
    {
        w.AdvanceMinutes(1);
        Check(w.Walk(w.Villagers[0]) && X(w.Villagers[0])<w.Channel,"carrier walked through water");
        Check(w.Locals[0].Coins==0,"unreached warehouse produced wages");
    }
    viaSave.AdvanceMinutes(600);Same(w,viaSave);
});
Case("R15 combat death during resident morning",()=>
{
    var w=Create(seed);
    foreach(int t in new[]{4,5})
    {
        Break(w,t);
        Check(w.Hp==(t==4?6:2),"bandit counterattack mismatch");
    }
    Check(w.Find(-1,6,out var route),"third bandit unreachable");
    foreach(var c in route)w.Hero=c;
    w.Hit(6);
    Check(w.Hp==0 && w.Durability[6]==2,"death on fifth counterattack");
    w=RoundTrip(w);
    w.Hit(6);
    w.Advance(1);
    Check(w.Hp==0 && w.Durability[6]==2 && w.Locals.All(d=>d.Shifts==2 && d.Sleeps==1),"world stopped or dead hero attacked");
});
Case("R16 work, meal and rest labels",()=>
{
    var w=Create(seed);
    foreach(int minute in new[]{600,710,780,980,1100,1190,1360})
    {
        w.AdvanceMinutes(minute-w.Now);
        foreach(var d in w.Locals)
        {
            var house=Courts[d.House];
            string label=w.Destination(d);
            var gx=X(d.Goal);var gy=Y(d.Goal);
            if(d.Phase is 3 or 6 && gy==house.Y+house.Height && gx>=house.X && gx<house.X+house.Width)
                Check(label!="西埠头" && label!="东市廊下",$"#{d.Person+1} at ({gx},{gy}) outside {house.Name} but labelled {label}");
            if(label=="家中")Check(house.In(gx,gy),"incorrect household");
            if(Courts.Any(c=>c.Name==label))
                Check(Courts.Any(c=>c.Name==label&&c.In(gx,gy)),$"#{d.Person+1} outside {label}");
        }
    }
});
Console.WriteLine($"{passed} passed; {failures} failed");
return failures>0?1:0;
