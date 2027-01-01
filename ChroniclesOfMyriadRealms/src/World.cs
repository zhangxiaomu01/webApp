using System;
using System.Linq;
using System.Collections.Generic;
using System.Text.Json;
using System.Text.Json.Serialization;
using System.Threading.Tasks;

public sealed class Resident
{
    public string Name = "";
    public int Id, Born, Lifespan, Home, Job, Taste, Friend, Root, Mood, Hp = 10, AgeAtDeath = -1;
    public bool Buried;
    public List<string> Life = new();
    public void Record(string message)
    {
        Life.Add(message);
    }
}

public sealed partial class World
{
    public const int W = 132, H = 100, Initial = 10000, Local = 64;
    public static readonly string[] Towns = { "白芦津", "东皋", "石溪", "长汀", "鹿鸣", "清泉", "贺兰", "云屏", "寒松", "涌金", "栖霞", "雁回", "九渡", "双槐", "枕月", "上林" };
    public static readonly string[] Jobs = { "运粮人", "守仓人", "佃农", "药师", "铁匠", "樵夫", "郎中", "剑客", "木工", "客商" };
    public static readonly string[] Tastes = { "听雨", "寻访古迹", "泛舟", "焙茶", "登高", "读游记", "养鹤", "下棋", "酿酒", "钓鱼" };
    public static readonly string[] Natures = { "寡言", "果敢", "随和", "谨慎", "好奇", "重诺", "疏狂", "仁厚" };
    public static readonly string[] Roots = { "无灵根", "金灵根", "木灵根", "水灵根", "火灵根", "土灵根", "雷灵根" };
    public static int Cell(int x, int y) => x + y * W;
    public static int X(int c) => c % W;
    public static int Y(int c) => c / W;
    public int Seed, Day, Hero = Cell(62, 49), Hp = 10, Grain = 8, Lost, Delivered, Revision;
    public int[] Durability = (int[])Max.Clone();
    public List<Resident> People = new();
    public List<string> Log = new();
    public int[] Villagers = new int[Local];
    public int Deaths, LastMoves;
    [JsonIgnore] public int Alive => People.Count - Deaths;
    [JsonIgnore] public bool Diverted => Durability[1] == 0 && Durability[2] == 0;
    [JsonIgnore] public bool Cross => Durability[0] > 0 || Diverted;
    [JsonIgnore] public int Channel => 74 + Seed % 2;
    [JsonIgnore] public int Veins => 2 + Seed % 2;
    [JsonIgnore] public int Season => Day / 90 % 4;
    [JsonIgnore] public string Stamp => $"{Day / 360 + 1}年{"春夏秋冬"[Season]}{Day % 90 + 1}日";
    [JsonIgnore] public string Route => Diverted ? "旧河可涉 · 东滩断路" : Cross ? "津桥畅通 · 东沟干涸" : "津桥已断 · 商道停运";
    public static int Hash(int seed, int id, int salt = 0)
    {
        unchecked
        {
            uint n = (uint)(seed * 73517 + id * 114007 + salt * 410041);
            n ^= n >> 16; n *= 0x7feb352d; n ^= n >> 15; n *= 0x846ca68b; n ^= n >> 16;
            return (int)(n & 0x7fffffff);
        }
    }
    public int Roll(int id, int salt = 0) => Hash(Seed, id, salt);
    public static World Create(int seed)
    {
        World w = new() { Seed = seed };
        for (int i = 0; i < Initial; i++) w.People.Add(w.Generate(i, false));
        w.InitLocals();
        w.News("晨钟已过，渡口开市。");
        return w;
    }
    static string NameAt(int n)
    {
        const string family = "陈何沈李杜林叶段陆许吴柳苏辛方韩白姚顾朱宁萧闻温姜傅梅云江";
        const string given = "松寒长海照临风凌青若明安南知行问静听雪秋书山岚玉如云鹤平竹远水溪棠鸣逸舒归羽清石春桐川";
        int count = given.Length * given.Length * family.Length;
        // 7919 is prime and exceeds the length of both alphabets.
        n = (int)((long)(n % count) * 7919 % count) + n / count * count;
        return $"{family[n % family.Length]}{given[n / family.Length % given.Length]}{given[n / family.Length / given.Length % given.Length]}" + (n < count ? "" : $"·{n / count + 1}");
    }
    Resident Generate(int i, bool birth)
    {
        int life = i < Local ? 70 + Roll(i, 33) % 26 : 54 + Roll(i, 33) % 42;
        int age = birth ? 0 : i < Local ? 18 + Roll(i, 41) % 31 : Roll(i, 41) % life;
        int town = i < Local ? 0 : Roll(i, 21) % Towns.Length;
        int root = (i + Seed) % 6 == 0 ? 1 + Roll(i, 37) % 6 : 0;
        var p = new Resident
        {
            Id = i,
            Name = NameAt(i + Seed % 10000),
            Born = Day / 360 - age,
            Lifespan = life,
            Home = town,
            Job = i < Local ? i % 10 : Roll(i, 51) % 10,
            Taste = Roll(i, 12) % 10,
            Root = root,
            Friend = i < Local ? (i ^ 1) : (birth ? Roll(i, 17) % i : i ^ 1),
            Mood = 50 + Roll(i, 67) % 36
        };
        p.Record(birth ? $"{Stamp}  降生于{Towns[town]}" : $"籍贯  {Towns[town]} · {(p.Born < 0 ? $"开元前{-p.Born}" : $"景和{p.Born + 1}")}年生");
        if (age >= 16) p.Record($"十六岁  开始做{Jobs[p.Job]}");
        if (i == 0) p.Record("开春  受托从西岸送粮至东滩");
        if (i == 1) p.Record("开春  清点东仓存粮八袋");
        if (i == 2) p.Record("开春  引旧河水灌溉西田");
        return p;
    }
    public int Age(Resident p) => p.AgeAtDeath >= 0 ? p.AgeAtDeath : Day / 360 - p.Born;
    public string Stage(Resident p) => p.AgeAtDeath >= 0 ? (p.Buried ? "已安葬" : "待安葬") : Age(p) < 16 ? "幼儿" : Age(p) < 32 ? "青年" : Age(p) < 60 ? "壮年" : "暮年";
    public void News(string text) { Log.Add(Stamp + "  " + text); if (Log.Count > 60) Log.RemoveAt(0); }
    void LocalEvent(int i, string text)
    {
        var p = People[Locals[i].Person]; if (p.AgeAtDeath < 0) p.Record($"{Stamp}  {text}");
    }
    // Each worker proposes one independent seasonal event. All writes and
    // cross-person references are resolved in stable identity order.
    void SeasonBoundary(bool parallel)
    {
        int size = People.Count, born = 0;
        int[] rolls = new int[size];
        void Propose(int i)
        {
            var p = People[i];
            rolls[i] = p.AgeAtDeath >= 0 ? -1 : Hash(Seed, i, Day / 90 + 300);
        }
        if (parallel) Parallel.For(0, size, Propose);
        else for (int i = 0; i < size; i++) Propose(i);
        LastMoves = 0;
        for (int i = 0; i < size; i++)
        {
            var p = People[i];
            int r = rolls[i];
            if (r < 0)
            {
                if (!p.Buried) { p.Buried = true; p.Record($"{Stamp}  葬于{Towns[p.Home]}"); }
                continue;
            }
            int age = Age(p);
            if (age >= p.Lifespan)
            {
                p.Hp = 0; p.AgeAtDeath = age; p.Record($"{Stamp}  寿尽，享年{age}岁");
                Deaths++; born++;
                if (i < Local) News(p.Name + "寿尽。");
                continue;
            }
            if (age == 16 && Season == 0) p.Record($"{Stamp}  开始做{Jobs[p.Job]}");
            p.Mood = Math.Clamp(p.Mood + r % 11 - 5, 10, 98);
            if (r % 57 == 0 && p.Hp >= 7) { p.Hp -= 3; p.Record($"{Stamp}  患时疾，卧病休养"); }
            else if (p.Hp < 10) { p.Hp++; if (p.Hp == 10) p.Record($"{Stamp}  病愈"); }
            if (p.Hp < 10 && r % 83 == 0 && !residents.Contains(i) && age >= 16)
                p.Record($"{Stamp}  因病暂缓迁居");
            else if (!residents.Contains(i) && age >= 16 && r % 83 == 0)
            {
                int dest = (p.Home + 1 + r % 15) % 16;
                p.Record($"{Stamp}  从{Towns[p.Home]}迁往{Towns[dest]}");
                p.Home = dest; LastMoves++;
            }
            if (r % 29 == 0 && People[p.Friend].AgeAtDeath < 0 && People[p.Friend].Lifespan > Age(People[p.Friend]))
            {
                var friend = People[p.Friend];
                p.Record($"{Stamp}  致信{friend.Name}，相约{Tastes[p.Taste]}");
                friend.Record($"{Stamp}  收到{p.Name}来信，邀我{Tastes[p.Taste]}");
            }
        }
        for (int i = 0; i < born; i++) People.Add(Generate(People.Count, true));
        // Independent delivery test. No reimbursement after a recorded loss.
        bool freight = Durability[0] > 0 && !Diverted && CircuitDelivered;
        CircuitDelivered = false;
        if (freight) { Delivered += 3; Grain += 3; LocalEvent(0, "运粮三袋至东仓"); }
        else LocalEvent(0, Diverted ? "新河隔断东仓，停运" : Durability[0] <= 0 ? "断桥候渡，粮留西岸" : "未及交粮");
        LocalEvent(1, $"东仓盘点，存粮{Grain}袋");
        LocalEvent(2, Diverted ? "西田缺水，转做旱耕" : "旧河引水，照料西田");
        Successors();
        News($"迁居 {LastMoves} 人 · 新生 {born} 人");
        if (Day >= 60 * 360 && Hp > 0) { Hp = 0; News("寿元已尽，世间仍在流转。"); }
    }

    public string Hit(int target)
    {
        if (Hp <= 0 || Durability[target] <= 0 || !Adjacent(Hero, target)) return "未命中";
        Revision++;
        int left = --Durability[target];
        if (target >= 4 && left > 0)
        {
            Hp = Math.Max(0, Hp - 2);
            if (Hp == 0) News("遭山贼反击，身死。转入观世。");
            return Hp == 0 ? "身死 · 世界仍在继续" : "山贼反击 · 气血 −2";
        }
        if (left > 0) return $"{Targets[target]}耐久 −1";
        if (target >= 4)
        {
            LocalEvent(9, "商旅来报，山贼被击退"); News("击退山贼，商旅传来捷报。");
        }
        else if (target == 0)
        {
            News(Diverted ? "桥已断，仍可涉过旧河床。" : "镇桥断裂，西岸运粮暂停。");
            LocalEvent(0, Diverted ? "镇桥坍塌，旧河可涉" : "镇桥坍塌，西岸运粮暂停");
        }
        else if (target == 3)
        {
            News("仓墙破开，西侧出现缺口。"); LocalEvent(1, "西墙被毁，仓房出现缺口");
        }
        else if (Diverted)
        {
            int loss = Math.Min(4, Grain); Lost += loss; Grain -= loss;
            LocalEvent(0, "东沟涨水，运粮受阻"); LocalEvent(1, $"东仓浸损{loss}袋，避往高地");
            LocalEvent(2, "河水东引，西田失灌");
            Locals[1].EvacuateUntil = Day * 1440 + Minute + 90;
            News($"改河 · 浸损{loss}袋，西田失灌。");
        }
        else News(Targets[target] + "破碎，另一处仍挡水。");
        Rebuild();
        Hero = Dry(Hero);
        Reroute();
        return Log[^1];
    }
    static readonly JsonSerializerOptions Opt = new() { IncludeFields = true };
    public string Encode() => JsonSerializer.Serialize(this, Opt);
    public static World Decode(string s)
    {
        var w = JsonSerializer.Deserialize<World>(s, Opt) ?? throw new FormatException();
        if (w.Seed < 1 || w.Seed > 999999 || w.Day < 0 || w.Hp < 0 || w.Hp > 10 || w.Durability.Length != Max.Length ||
            w.Durability.Where((value, i) => value < 0 || value > Max[i]).Any() || !w.Walk(w.Hero) ||
            w.Villagers.Length != Local || w.Villagers.Any(c => !w.Walk(c)) ||
            w.Alive != Initial || w.People.Count(p => p.AgeAtDeath >= 0) != w.Deaths ||
            w.Grain != 8 + w.Delivered - w.Lost || w.Lost != (w.Diverted ? 4 : 0) || w.Log.Count < 1 ||
            w.People.Where((p, i) => p.Id != i || p.Friend < 0 || p.Friend >= w.People.Count ||
                p.Home < 0 || p.Home >= Towns.Length || p.Job < 0 || p.Job >= Jobs.Length ||
                p.Root < 0 || p.Root >= Roots.Length || p.Taste < 0 || p.Taste >= Tastes.Length ||
                string.IsNullOrWhiteSpace(p.Name) || p.Life.Count == 0).Any()) throw new FormatException("此存档不完整");
        w.RestoreSchedule();
        return w;
    }
}
