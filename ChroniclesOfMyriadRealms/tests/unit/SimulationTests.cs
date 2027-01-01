using System;
using System.Diagnostics;
using System.Linq;
using Godot;
using static World;
static class SimulationTests
{
    public static void Run()
    {
        static void Check(bool b, string test) { if (!b) throw new Exception(test); GD.Print("PASS ", test); }
        World w = Create(1701);
        Check(w.People.Select(p => p.Name).Distinct().Count() == Initial, "10k unique names");
        Check(w.People.Count(p => p.Root == 0) >= 8000, "root distribution");
        var sample = Create(1701);
        foreach (var s in sample.Locals) foreach (int c in new[] { s.Work, s.Meal, s.Bed, s.Rest }) if (!sample.Walk(c)) GD.Print($"blocked slot {s.Person} {X(c)} {Y(c)}"); Check(sample.Locals.All(s => sample.Walk(s.Work) && sample.Walk(s.Bed) && sample.Walk(s.Meal) && sample.Walk(s.Rest)), "64 schedules use walkable anchors");
        var fast = Create(1701);
        int next = 1440 - sample.Minute;
        fast.AdvanceMinutes(next);
        for (int i = 0; i < next; i++) sample.AdvanceMinutes(1);
        Check(fast.Encode() == sample.Encode(), "daily parity");
        foreach (var s in fast.Locals) if (s.Shifts != 2 || s.Meals != 3 || s.Sleeps != 1) GD.Print($"slot {s.Person} {s.Place} shift {s.Shifts} meal {s.Meals} sleep {s.Sleeps} blocked {s.Blocked}");
        Check(fast.Locals.All(s => s.Shifts == 2 && s.Meals == 3 && s.Sleeps == 1), "complete daily cycle");
        sample = Create(1701);
        Check(sample.Age(sample.People[78]) == 85 && sample.People[118].Home == 14, "reference residents");
        sample.Advance(90); Check(sample.People[118].Home == 3, "resident 119 move");
        sample.Advance(270); Check(sample.People[78].AgeAtDeath == 86 && !sample.People[78].Buried, "resident 79 death");
        sample.Advance(90); Check(sample.People[78].Buried, "resident 79 burial");
        void Attack(int t)
        {
            if (!w.Find(-1, t, out var path)) throw new Exception("Unreachable " + t);
            foreach (var c in path) w.Hero = c;
            for (int i = 0; i < Max[t]; i++) w.Hit(t);
        }
        Attack(3); Check(w.Walk(Sites[3]), "wall opening");
        Attack(0); Check(!w.Find(Cell(60, 49), -1, out _), "destroyed crossing");
        Attack(1); Check(!w.Diverted, "single barrier");
        Attack(2); Check(w.Diverted && w.Lost == 4 && w.Walk(Cell(66, 53)) && !w.Walk(Cell(w.Channel, 53)), "diversion");
        Check(Decode(w.Encode()).Encode() == w.Encode(), "snapshot");
        var other = Decode(w.Encode());
        var sw = Stopwatch.StartNew(); w.Advance(3600, false); GD.Print("10 years serial ms ", sw.ElapsedMilliseconds);
        sw.Restart(); other.Advance(3600, true); GD.Print("10 years parallel ms ", sw.ElapsedMilliseconds);
        Check(w.Encode() == other.Encode() && w.Alive == 10000, "serial / parallel parity, ten years");
        other.Grain++;
        bool rejected = false;
        try { Decode(other.Encode()); } catch (FormatException) { rejected = true; }
        Check(rejected, "invalid grain balance rejected");
        GD.Print("SELFTEST PASS");
    }
}

