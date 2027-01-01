using System;
using System.Linq;
using System.Collections.Generic;
using System.Text.Json.Serialization;

// A slot denotes one bed and one job. A successor never inherits a dead person's
// name, money or history. Arrival and reward are recorded separately.
public sealed class Daily
{
    public int PaidSlot = -1;
    public int Person, Bed, Meal, Work, Rest, House, Offset, Coins, Meals, Shifts, Sleeps, Satiety = 50, Energy = 80;
    public int Phase = -1, Goal, From, Start, Next, EvacuateUntil, Arrive, Face;
    public bool Blocked, Paid, Warned;
    public string Place = "", Diner = "", Report = "尚未起身";
    [JsonIgnore] public int[] Steps = Array.Empty<int>();
}
public sealed partial class World
{
    public static readonly string[] Activities = { "早饭", "早工", "午饭", "午歇", "晚工", "晚饭", "散心", "就寝", "避水" };
    public static readonly string[] Crafts = { "运送粮袋", "清点仓储", "耕种西田", "配制药材", "锻造铁器", "采薪伐木", "把脉问诊", "研习剑法", "刨木制器", "摆摊招徕" };
    public static readonly int[] Hours = { 315, 420, 660, 730, 805, 1035, 1125, 1230 };
    public Daily[] Locals = new Daily[Local];
    public int Minute;
    public bool CircuitDelivered;
    readonly HashSet<int> residents = new();
    [JsonIgnore] public int Now => Day * 1440 + Minute;
    [JsonIgnore] public string Clock => TimeOf(Minute);
    public static string TimeOf(int minute) => $"{minute % 1440 / 60:00}:{minute % 60:00}";
    public int Slot(int person) => Array.FindIndex(Locals, s => s.Person == person);
    public string Activity(Daily s) => s.Blocked ? "道路中断" : Now < s.Arrive ? "前往" + Destination(s) : s.Phase is 1 or 4 ? Crafts[People[s.Person].Job] : Activities[s.Phase];
    public string Destination(Daily s, int? phase = null) => (phase ?? s.Phase) switch
    {
        0 or 2 or 5 => s.Diner,
        1 or 4 => s.Place,
        3 or 6 => Math.Abs(Y(s.Rest) - Courts[s.House].Y - 7) == 0 && Math.Abs(X(s.Rest) - Courts[s.House].X) < 10 ? "宅前" : X(s.Rest) < 66 ? "西埠头" : "东市廊下",
        7 => Courts[s.House].Name,
        _ => "东滩高地"
    };
    Daily Assign(int slot, int person)
    {
        int row = slot / 16, group = slot / 2 % 4, bank = slot % 2;
        int house = 9 + row * 8 + group + bank * 4;
        var home = Courts[house];
        int k = slot / 10;
        (int x, int y, string place) = (slot % 10) switch
        {
            0 => new[] { (82, 44, "东滩粮仓"), (85, 48, "东仓外场"), (70, 50, "桥头粮车"), (90, 44, "东仓外场"), (81, 48, "东仓外场"), (84, 42, "东滩粮仓"), (77, 50, "东仓外场") }[k],
            1 => new[] { (80, 42, "东滩粮仓"), (86, 45, "东滩粮仓"), (81, 47, "仓外守望"), (88, 49, "晒谷场"), (92, 43, "东市押运"), (89, 40, "晒谷场"), (79, 48, "仓外守望") }[k],
            2 => new[] { (17, 45, "西郊梯田"), (12, 41, "西郊梯田"), (18, 57, "西郊梯田"), (22, 48, "田埂"), (13, 56, "西郊梯田"), (11, 52, "西郊梯田"), (21, 42, "西郊梯田") }[k],
            3 => new[] { (53, 44, "济仁丹房"), (56, 42, "济仁丹房"), (46, 44, "药圃"), (47, 39, "药圃"), (39, 10, "栖霞观"), (56, 47, "丹房外廊"), (55, 57, "客舍送药") }[k],
            4 => new[] { (35, 43, "炉火坊"), (38, 44, "炉火坊"), (33, 47, "炉前"), (40, 42, "炉火坊"), (42, 48, "铁器铺"), (30, 40, "锻工台") }[k],
            5 => new[] { (25, 16, "松林"), (23, 12, "山脚"), (28, 17, "竹林"), (45, 16, "松林"), (50, 13, "竹林"), (57, 17, "山脚") }[k],
            6 => new[] { (55, 45, "济仁丹房"), (58, 43, "济仁丹房"), (50, 48, "丹房前堂"), (36, 10, "栖霞观"), (52, 59, "客舍义诊"), (38, 57, "酒楼问诊") }[k],
            7 => new[] { (81, 57, "问剑堂"), (85, 58, "问剑堂"), (36, 12, "栖霞观"), (45, 51, "西坊巡逻"), (80, 52, "问剑堂前"), (88, 61, "问剑堂前") }[k],
            8 => new[] { (96, 57, "木作坊"), (99, 59, "木作坊"), (103, 61, "木作坊前"), (92, 55, "木作坊前"), (102, 57, "木作坊"), (96, 50, "集市") }[k],
            _ => new[] { (26, 42, "西市茶棚"), (109, 42, "东市果摊"), (26, 48, "西市菜铺"), (109, 48, "东市茶棚"), (26, 54, "西市鱼摊"), (109, 54, "东市菜摊") }[k]
        };
        int eat = Cell(home.X + (slot % 16 < 8 ? 3 : 6), home.Y + 4);
        string diner = "家中";
        if (slot / 2 % 4 == 0)
        {
            if (bank == 0)
            {
                eat = Cell(32 + slot / 8 % 4 * 2, slot / 8 < 4 ? 56 : 58); diner = "醉春楼";
            }
            else { eat = Cell(108 + slot / 8 % 4, slot / 8 < 4 ? 49 : 51); diner = "东市茶棚"; }
        }
        if (slot / 2 % 4 == 1 && bank == 0) { eat = Cell(50 + slot / 8 % 4 * 2, slot / 8 < 4 ? 56 : 58); diner = "听雨客舍"; }
        if (slot % 10 == 5 || slot == 43) { eat = Cell(slot == 43 ? 41 : 32 + slot / 10, 57); diner = "醉春楼"; }
        // Bed pairing follows the home, not the order of execution.
        return new Daily
        {
            Person = person,
            House = house,
            Bed = Cell(home.X + (slot % 16 < 8 ? 1 : 8), home.Y + 2),
            Work = Cell(x, y),
            Place = place,
            Meal = eat,
            Diner = diner,
            Rest = slot % 4 < 2 ? Cell((bank == 0 ? 55 : 79) + slot / 2 % 8, bank == 0 ? 61 + row : 48 + row) : Cell(home.X + (slot % 16 < 8 ? 2 : 7), home.Y + 7),
            Offset = Roll(person, 321) % 45
        };
    }
    void InitLocals()
    {
        for (int i = 0; i < Local; i++)
        {
            residents.Add(i); var d = Locals[i] = Assign(i, i);
            Villagers[i] = d.Bed;
            Plan(i, Now);
        }
        foreach (var s in Locals) { s.Paid = true; s.PaidSlot = Token(s, 0); }
        AdvanceMinutes(453);
    }
    void Successors()
    {
        for (int i = 0; i < Local; i++)
        {
            int old = Locals[i].Person;
            if (People[old].AgeAtDeath < 0) continue;
            residents.Remove(old);
            var p = People.First(c => c.AgeAtDeath < 0 && c.Home == 0 && Age(c) >= 18 && Age(c) < 46 && !residents.Contains(c.Id));
            residents.Add(p.Id);
            Locals[i] = Assign(i, p.Id);
            p.Job = i % 10;
            p.Record($"{Stamp}  接替{People[old].Name}，任{Jobs[p.Job]}");
            Villagers[i] = Locals[i].Bed; Plan(i, Now);
        }
    }
    void RestoreSchedule()
    {
        if (Locals.Length != Local || Minute < 0 || Minute >= 1440) throw new FormatException();
        foreach (var d in Locals)
        {
            if (!residents.Add(d.Person) || People[d.Person].AgeAtDeath >= 0 || d.Phase < 0 || d.Phase >= 9 || d.Next <= Now || d.Start > Now) throw new FormatException();
            d.Steps = ComputePath(d.From, d.Goal) ?? Array.Empty<int>();
        }
    }
    void Reroute()
    {
        for (int i = 0; i < Local; i++)
        {
            var d = Locals[i];
            Villagers[i] = Dry(Villagers[i]);
            if (Villagers[i] == d.Goal && d.EvacuateUntil <= Now)
            {
                d.From = d.Goal; d.Steps = Array.Empty<int>(); continue;
            }
            Plan(i, Now);
        }
    }
    static int Token(Daily s, int now)
    {
        int day = now / 1440;
        if (s.Phase == 7 && now % 1440 < Hours[0] + s.Offset) day--;
        return (day + 1) * 10 + s.Phase;
    }
    void Plan(int i, int now)
    {
        Daily s = Locals[i];
        int minute = now % 1440 - s.Offset, phase = 7, next = now - minute + Hours[0];
        for (int stage = 0; stage < Hours.Length; stage++)
        {
            if (minute < Hours[stage]) break;
            phase = stage; next = now - minute + (stage == 7 ? 1440 + Hours[0] : Hours[stage + 1]);
        }
        if (now < s.EvacuateUntil) { phase = 8; next = s.EvacuateUntil; }
        bool changed = s.Phase != phase;
        s.Phase = phase; s.Start = now; s.Next = next; s.From = Villagers[i];
        if (changed) s.Paid = s.Phase == 8 ? false : s.PaidSlot == Token(s, now);
        s.Goal = phase switch { 0 or 2 or 5 => s.Meal, 1 or 4 => s.Work, 3 or 6 => s.Rest, 7 => s.Bed, _ => Cell(88, 37) };
        var route = ComputePath(s.From, s.Goal);
        s.Steps = route ?? Array.Empty<int>(); s.Blocked = route == null;
        s.Arrive = now + (s.Steps.Length + 1) / 2;
        if (s.Blocked)
        {
            s.Report = TimeOf(now) + "  路断，未能前往" + Destination(s);
            if (!s.Warned)
            {
                LocalEvent(i, $"{TimeOf(now)}  路断，未抵{Destination(s)}");
                s.Warned = true;
            }
        }
    }
    void Apply(int i, int end)
    {
        var s = Locals[i];
        if (s.Blocked) return;
        int steps = Math.Min(s.Steps.Length, (end - s.Start) * 2);
        if (steps > 0)
        {
            int dir = s.Steps[steps - 1] - (steps == 1 ? s.From : s.Steps[steps - 2]);
            s.Face = dir switch { 1 => 1, -1 => 3, W => 0, _ => 2 };
            Villagers[i] = s.Steps[steps - 1];
        }
        if (end < s.Arrive || s.Paid) return;
        bool food = s.Phase is 0 or 2 or 5;
        int earn = s.Arrive + (s.Phase == 8 ? 0 : food ? 10 : s.Phase is 3 or 6 ? 8 : 60);
        if (end < earn) return;
        s.Paid = true; if (s.Phase != 8) s.PaidSlot = Token(s, earn);
        string time = TimeOf(earn) + "  ";
        if (s.Phase is 1 or 4)
        {
            int cash = Diverted && People[s.Person].Job == 2 ? 1 : 3;
            s.Report = time + Crafts[People[s.Person].Job] + $"  +{cash}文";
            s.Shifts++; s.Coins += cash; s.Satiety = Math.Max(0, s.Satiety - 30); s.Energy = Math.Max(0, s.Energy - 24);
            if (i == 0) CircuitDelivered = true;
        }
        else if (food)
        {
            s.Meals++; s.Satiety = Math.Min(100, s.Satiety + 30); s.Energy = Math.Min(100, s.Energy + 12);
            s.Report = time + Activities[s.Phase] + "  体力回升";
        }
        else if (s.Phase == 7)
        {
            s.Sleeps++; s.Satiety = Math.Max(0, s.Satiety - 30); s.Energy = 100; s.Report = time + "安寝，体力恢复";
        }
        else if (s.Phase == 8) s.Report = time + "撤至高地";
        else { s.Energy = Math.Min(100, s.Energy + 5); s.Report = time + "小憩片刻"; }
    }
    public void Advance(int days, bool parallel = true) => AdvanceMinutes(checked(days * 1440), parallel);
    // Integrate whole sections of each path. Time skips visit the exact same
    // boundaries as frame-by-frame simulation, including midnight and season.
    public void AdvanceMinutes(int minutes, bool parallel = true)
    {
        int end = checked(Now + minutes);
        while (Now < end)
        {
            int stop = Math.Min(end, Day * 1440 + 1440);
            for (int i = 0; i < Local; i++)
            {
                var s = Locals[i];
                while (s.Next <= stop)
                {
                    Apply(i, s.Next); Plan(i, s.Next);
                }
                Apply(i, stop);
            }
            Minute = stop % 1440; Day = stop / 1440;
            if (Minute == 0 && Day % 90 == 0) SeasonBoundary(parallel);
        }
    }
}




