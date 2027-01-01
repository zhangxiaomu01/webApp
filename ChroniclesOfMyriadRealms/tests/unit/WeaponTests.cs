using System;
using System.IO;
using Godot;

internal static class WeaponTests
{
    internal static void Verify(WeaponPlayer player)
    {
        static void Check(bool condition, string explanation)
        {
            if (!condition) throw new InvalidOperationException("Weapon study: " + explanation);
        }

        Check(Math.Abs(player.Scale * player.Sheet.BodyHeight - 64) < 1e-4, "body scale");
        for (int i = 0; i < player.Keys.Length; i++)
        {
            player.Select(i);
            Check(player.State == Form.Idle && player.Weapon == i && player.Frame == 0, "weapon selection");
            player.Move(player.CycleDistance * .5f);
            Check(player.State == Form.Walk && player.Frame == player.Clip.Count / 2, "half stride");
            Check(Math.Abs(player.StepLength((double)player.Clip.Count / player.Sheet.Fps)
                - player.CycleDistance) < 1e-4, "distance per cycle");
            player.Move(player.CycleDistance * .5f);
            Check(player.Frame == 0, "stride loop");
            player.Move(-player.CycleDistance * .5f);
            Check(player.Facing == -1 && player.Frame == player.Clip.Count / 2, "mirrored stride");
            player.Tick(0);
            Check(player.State == Form.Idle, "stop");
            player.Turn();
            Check(player.Strike() && !player.Strike(), "attack lock");
            player.Move(-3);
            Check(player.State == Form.Attack && player.Frame == 0 && player.Facing == 1, "stationary strike");
            player.Tick((player.Clip.Count - 1.0) / player.Sheet.Fps);
            Check(player.State == Form.Attack && player.Frame == player.Clip.Count - 1, "last frame");
            player.Tick(1.0 / player.Sheet.Fps);
            Check(player.State == Form.Idle && player.Frame == 0, "automatic recovery");
        }
        bool rejected = false;
        try { player.Clip.Validate(1, 1); }
        catch (InvalidDataException) { rejected = true; }
        Check(rejected, "inconsistent sheet dimensions");
        GD.Print($"Weapon study: {player.Keys.Length} sets / {3 * player.Keys.Length} clips, distance, mirror, attack lock and recovery passed.");
    }
}

public partial class Main
{
    void VerifyStudyControls()
    {
        static void Check(bool condition, string explanation)
        {
            if (!condition) throw new InvalidOperationException("Weapon controls: " + explanation);
        }
        void Press(Key key, bool pressed = true)
        {
            using var e = new InputEventKey { Keycode = key, Pressed = pressed };
            _Input(e);
        }
        var actor = study!;
        if (JianMode)
        {
            Check(studyPages.Count == 6, "shared idle and walk atlases");
            Check(actor.Sheet.Fps == 60 && actor.CycleDistance == 24, "60 fps sword profile");
            int[] attacks = [72, 69, 60, 76];
            int duration = 0;
            foreach (string name in actor.Keys)
            {
                var set = actor.Sheet.Clips[name];
                Check(set["idle"].Count == 144 && set["walk"].Count == 56, "sword locomotion");
                Check(set["attack"].Count == attacks[Array.IndexOf(actor.Keys, name)], "sword stroke");
                duration += set["attack"].Count + 2 * profile.Lead;
                foreach (var clip in set.Values)
                {
                    float top = (clip.Oy * actor.Scale - 39) * closeZoom;
                    float bottom = ((clip.H - clip.Oy) * actor.Scale + 39) * closeZoom;
                    float side = (Math.Max(clip.Ox, clip.W - clip.Ox) * actor.Scale + 18) * closeZoom;
                    Check(top < 354 && bottom < 354 && side < 720, "sword inside unobstructed viewport");
                }
            }
            Check(duration == 421, "movie length");
        }
        double tick = 1.0 / actor.Sheet.Fps;
        int steps = (int)Math.Ceiling(.2 / tick);
        paused = false;
        Press(Key.Key2);
        Check(actor.Weapon == 1, "selection");
        Press(Key.D);
        _Process(tick);
        Press(Key.Space);
        Press(Key.D, false);
        var start = visual;
        _Process(tick);
        Check(visual == start && paused, "pause");
        Press(Key.N);
        Check(visual.X > start.X && paused, "walk step");
        Check(actor.Frame == 2, "walk frame after two ticks");
        for (int n = 3; n <= actor.Clip.Count; n++)
        {
            Press(Key.N);
            Check(actor.Frame == n % actor.Clip.Count, "one frame per walk step");
        }
        Press(Key.G);
        Press(Key.Space);
        double oldTime = clock;
        _Process(tick);
        Check(Math.Abs(clock - oldTime - tick * .5) < 1e-6, "slow motion");
        Press(Key.G); Press(Key.G);
        for (int i = 0; i < steps; i++) _Process(tick);
        Check(actor.State == Form.Idle, "stopping");
        for (int k = 0; k < actor.Keys.Length; k++)
        {
            Press((Key)((int)Key.Key1 + k));
            Check(actor.Weapon == k, "numeric selection");
            int frames = actor.Sheet.Clips[actor.Keys[k]]["walk"].Count;
            for (int f = 1; f <= frames; f++)
            {
                Press(Key.Home);
                Press(Key.D);
                for (int i = 0; i < f; i++) _Process(tick);
                Press(Key.J);
                for (int i = 0; i < steps && actor.State != Form.Attack; i++) _Process(tick);
                Check(actor.State == Form.Attack, "settle within 0.2 seconds");
                float cycles = (visual.X - Mid(World.Cell(StartColumn, StudyRow)).X) / actor.CycleDistance;
                Check(Math.Abs(cycles * 2 - MathF.Round(cycles * 2)) < .001, "support phase");
                start = visual;
                Press(Key.D, false);
                int count = actor.Clip.Count;
                for (int i = 0; i < count; i++) _Process(tick);
                Check(actor.State == Form.Idle && start == visual, "locked attack and recovery");
            }
        }
        Press(Key.Home);
        Press(Key.D);
        for (int i = 0; i < 54 * actor.Sheet.Fps; i++) _Process(tick);
        Check(World.X(w.Hero) > 69 && CanStand(visual.X), "crossing and terrain");
        for (int i = 0; i < 67 * actor.Sheet.Fps && blockedDirection == 0; i++) _Process(tick);
        for (int i = 0; i < steps; i++) _Process(tick);
        start = visual;
        for (int i = 0; i < 30; i++) _Process(tick);
        Check(actor.State == Form.Idle && visual == start && CanStand(start.X), "no terrain-edge oscillation");
        Press(Key.D, false);
        Press(Key.A);
        for (int i = 0; i < 8; i++) _Process(tick);
        Check(actor.Facing < 0 && visual.X < start.X, "leave boundary");
        using var click = new InputEventMouseButton { ButtonIndex = MouseButton.Right, Pressed = true };
        _Input(click);
        for (int i = 0; i < steps && actor.State != Form.Attack; i++) _Process(tick);
        Check(actor.State == Form.Attack, "right click");
        start = visual;
        for (int i = 0; i < 8; i++) _Process(tick);
        Check(start == visual, "direction key locked during attack");
        GD.Print($"Weapon controls: movement, pause, rate, frame step, {actor.Keys.Length} full walking cycles of interruptions, bridge crossing passed.");
    }
}
