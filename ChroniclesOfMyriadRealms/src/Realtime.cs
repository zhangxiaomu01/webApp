using Godot;
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using static World;

public partial class Main
{
    bool realtime, running, male, ponytail, jadeRobe, plumRobe, sachet, pendant = true, closet, inertia = true;
    bool hairSwing = true, robeSwing = true, charmSwing = true, rigWardrobe;
    int hairLevel = 1, robeLevel = 1, charmLevel = 1;
    HumanLook look = HumanLook.Default;
    string RecordingFolder => rigTravel ? "travel" : rigWardrobe ? "wardrobe" : rigRun ? "run" : "movie";
    int lighting;
    int queuedStroke = -1, firstStroke;
    static readonly string[] LightLabels = ["随时辰", "夕景预览", "夜景预览"];
    const float CloseView = 2.45f;
    HumanRig rig = null!;
    readonly List<(string Id, int Index, Vector2 Pos, float Height)> foreground = new();
    readonly List<(float Y, int Slot)> depthOrder = new();
    bool rigTravel, travelPreview;
    bool rigImages, rigMovie, rigRun, rigPreview, swordPreview, wardrobePreview, injectingKeys;
    Vector2 travelError;
    string rigDir = "";
    void BeginRealtime()
    {
        bailu = realtime = true;
        rigPreview = args.Contains("--realtime-run-sample");
        rigRun = rigPreview || args.Contains("--realtime-run");
        swordPreview = args.Contains("--realtime-sword-sample");
        wardrobePreview = args.Contains("--realtime-wardrobe-sample");
        travelPreview = args.Contains("--realtime-travel-sample");
        rigTravel = travelPreview || args.Contains("--realtime-travel");
        rigWardrobe = wardrobePreview || args.Contains("--realtime-wardrobe");
        rigImages = args.Contains("--realtime-capture"); rigMovie = rigTravel || rigWardrobe || rigRun || swordPreview || args.Contains("--realtime-movie");
        bool verify = args.Contains("--realtime-verify");
        try
        {
            w.AdvanceMinutes(122); MotionHome();
            // Leave a clear lane for both southbound runs and the final rising stroke.
            if (rigWardrobe) { w.Hero = Cell(58, 48); visual = camera = Mid(w.Hero); }
            GetWindow().Title = "大千录 · 白芦津   /   行者衣冠";
            if (!rigMovie) WatchFocus();
            rig = new HumanRig(this);
            BuildLanterns();
            UpdateEnvironment();
            if (verify) { VerifyRealtime(); GetTree().Quit(); return; }
            if (rigImages || rigMovie)
            {
                rigDir = ProjectSettings.GlobalizePath("res://.godot/testing/d57");
                Directory.CreateDirectory(Path.Combine(rigDir, RecordingFolder));
                SetRigFrame(0);
            }
        }
        catch (Exception e)
        {
            motionError = e.Message; GD.PrintErr(e);
            if (verify || rigMovie || rigImages) GetTree().Quit(1);
        }
    }
    void Wear(HumanLook next)
    {
        rig.Dress(next);
        look = next;
        // Existing observable switches remain available for input diagnostics.
        male = look.Face == "face.m"; ponytail = look.Hair == "hair.pony";
        jadeRobe = look.Robe == "robe.jade"; plumRobe = look.Robe == "robe.plum";
        pendant = look.Charm == "charm.jade"; sachet = look.Charm == "charm.sachet";
        hairSwing = look.HairSwing; robeSwing = look.RobeSwing; charmSwing = look.CharmSwing;
        hairLevel = look.HairLevel; robeLevel = look.RobeLevel; charmLevel = look.CharmLevel;
        inertia = look.Motion;
    }
    void LightCycle() { lighting = (lighting + 1) % 3; UpdateEnvironment(); }
    void TurnRig(int dir)
    {
        if (motionClip >= 2) return;
        motionDir = (motionDir + dir + 8) % 8;
        rig.FaceNow(motionDir);
    }
    void ToggleWardrobe() { closet = !closet; hideUi = false; }
    void ZoomRig() { aim = aim > 1.7f ? DefaultZoom : CloseView; }
    void InputRealtime(InputEvent e)
    {
        if (e is InputEventKey { Keycode: Key.Escape, Pressed: true, Echo: false })
        {
            if (closet) closet = false; else GetTree().Quit();
            return;
        }
        if (motionError != "" || rigImages || rigMovie && !injectingKeys) return;
        if (e is InputEventMouseButton { Pressed: true } b)
        {
            if (b.ButtonIndex == MouseButton.WheelUp) aim = Math.Min(CloseView, aim * 1.2f);
            if (b.ButtonIndex == MouseButton.WheelDown) aim = Math.Max(DefaultZoom, aim / 1.2f);
            if (b.ButtonIndex == MouseButton.Left && !hideUi)
                for (int i = buttons.Count - 1; i >= 0; i--) if (buttons[i].r.HasPoint(b.Position)) { buttons[i].doIt(); break; }
            return;
        }
        if (e is InputEventKey { Pressed: true, Echo: false } k)
        {
            switch (k.Keycode)
            {
                case Key.X: Wear(look.WithPart(0, male ? 0 : 1)); return;
                case Key.H: Wear(look.WithPart(1, ponytail ? 0 : 1)); return;
                case Key.R: Wear(look.WithPart(2, jadeRobe ? 0 : 1)); return;
                case Key.Y: Wear(look.WithPart(2, plumRobe ? 0 : 2)); return;
                case Key.V: Wear(look.WithPart(3, pendant ? 0 : 1)); return;
                case Key.B: Wear(look.WithPart(3, sachet ? 1 : 2)); return;
                case Key.I: Wear(look with { Motion = !inertia }); return;
                case Key.U: Wear(look with { HairSwing = !hairSwing }); return;
                case Key.J: Wear(look with { RobeSwing = !robeSwing }); return;
                case Key.K: Wear(look with { CharmSwing = !charmSwing }); return;
                case Key.F: ToggleWardrobe(); return;
                case Key.Z: ZoomRig(); return;
                case Key.T: LightCycle(); return;
                case >= Key.Key5 and <= Key.Key9: VisitLightStop((int)k.Keycode - (int)Key.Key5); return;
                case Key.Q: TurnRig(-1); return;
                case Key.E: TurnRig(1); return;
                case Key.C: return;
                case Key.Key1:
                case Key.Key2:
                case Key.Key3:
                case Key.Key4:
                    motionChoice = (int)k.Keycode - (int)Key.Key1;
                    return;
                case Key.Space:
                    if (motionClip < 2)
                    {
                        int d = HeldDir();
                        if (d >= 0) motionDir = d;
                        running = paused = false; motionClip = HumanRig.Draw; motionPhase = 0;
                        firstStroke = motionChoice + 2; queuedStroke = -1;
                    }
                    else if (motionClip is >= 2 and <= 5 && queuedStroke < 0 && motionChoice + 2 != motionClip)
                        queuedStroke = motionChoice + 2;
                    return;
                case Key.Home: running = false; queuedStroke = -1; travelError = Vector2.Zero; rig.ResetSwing(); break;
            }
        }
        InputBailu(e);
    }
    void AdvanceRealtime(double dt)
    {
        clock += dt; pass += 2 * dt;
        if (pass >= 1) { w.AdvanceMinutes((int)pass); pass %= 1; }
        bool wasRunning = running;
        running = false;
        if (motionClip >= 2)
        {
            AdvanceSword(dt);
            return;
        }
        else
        {
            int dir = HeldDir();
            bool sprint = motionHeld.Contains(Key.Shift);
            double phase = dt / rig.Duration(sprint ? HumanRig.Run : 1);
            if (dir >= 0) motionDir = dir;
            float scale = sprint ? HumanRig.RunStride / Stride : 1;
            Vector2 delta = MotionStep(motionDir) * (float)phase * scale + travelError;
            Vector2 previous = visual;
            if (dir >= 0 && MotionMove(visual + delta))
            {
                travelError = delta - (visual - previous);
                if (wasRunning != sprint) motionPhase = 0;
                running = sprint; motionClip = 1; motionPhase = (motionPhase + phase) % 1;
            }
            else { motionClip = 0; motionPhase = 0; travelError = Vector2.Zero; }
        }
        rig.Pose(motionDir, motionClip, dt, running, inertia);
    }
    void AdvanceSword(double remaining)
    {
        // Consume exact clip lengths. A frame can straddle a hand-off, e.g.
        // the 21/60 s draw at a 30 Hz rendering rate.
        while (motionClip >= 2)
        {
            double duration = rig.Duration(motionClip);
            double advance = Math.Min(remaining, duration - motionPhase);
            rig.Pose(motionDir, motionClip, advance, false, inertia);
            motionPhase += advance; remaining -= advance;
            if (motionPhase + 1e-7 < duration) return;
            motionPhase = 0;
            if (motionClip == HumanRig.Draw) motionClip = firstStroke;
            else if (motionClip == HumanRig.Return) motionClip = 0;
            else
            {
                motionClip = queuedStroke >= 0 ? queuedStroke : HumanRig.Return;
                queuedStroke = -1;
            }
            if (motionClip == 0 || remaining <= 1e-8)
            {
                rig.Pose(motionDir, motionClip, Math.Max(0, remaining), false, inertia);
                return;
            }
        }
    }
    void ProcessRealtime(double delta)
    {
        if (motionError == "")
        {
            if (rigImages || rigMovie) CaptureRealtime();
            else
            {
                if (!paused) AdvanceRealtime(Math.Min(.1, delta) * StudyRates[motionRate]);
                else rig.Pose(motionDir, motionClip, 0, running, inertia);
                float a = 1 - MathF.Exp(-10 * (float)delta);
                zoom = Mathf.Lerp(zoom, aim, a);
                if (Math.Abs(zoom - aim) < .001f) zoom = aim;
                // Pause also freezes the follow lag. Deliberate zoom remains available for inspection.
                if (!paused) camera = camera.Lerp(visual, a).Clamp(center / zoom, new Vector2(W * S, H * S) - center / zoom);
                rig.FrameForZoom(zoom);
            }
            UpdateEnvironment();
        }
        QueueRedraw();
    }
    void DrawRigActor()
    {
        var feet = BridgePosition(visual) + new Vector2(0, 14);
        GroundRig(feet);
        var ring = new Vector2[49];
        for (int i = 0; i < ring.Length; i++)
            ring[i] = feet + new Vector2(0, -1) + Vector2.FromAngle(i * Mathf.Tau / 48) * new Vector2(16.5f, 6.4f);
        DrawPolyline(ring, new Color("eed59aab"), Math.Max(.75f, 1.05f / zoom), true);
        var at = rig.At(feet);
        var ink = new Color("291f1ea1");
        float pen = Math.Max(.43f, .67f / zoom);
        foreach (Vector2 axis in new[] { Vector2.Left, Vector2.Right, Vector2.Up, Vector2.Down })
            DrawTextureRect(rig.Texture, new Rect2(at.Position + axis * pen, at.Size), false, ink);
        DrawTextureRect(rig.Texture, at, false);
    }
    void DrawRealtime()
    {
        if (motionError != "") { Text("人物加载失败 · " + motionError, 128, 375, 20, Gold, 1180); Text("Esc  退出", 128, 441, 17, Paper); return; }
        DrawTown();
        if (hideUi) return;
        Box(0, 0, 1440, 58, Panel); Box(0, 57, 1440, 1, Gold);
        Text("大 千 录", 22, 40, 28, Gold, -1, true);
        Text($"白芦津    {"春夏秋冬"[w.Season]}   {TimeOf(w.Minute)}", 160, 27, 17, Paper);
        Text(LightLabels[lighting], 160, 46, 14, lighting == 0 ? Dim : Gold);
        for (int i = 0; i < 4; i++)
        {
            int id = i;
            Button($"{i + 1}  {StudyProfile.Jian.Labels[i]}", 336 + i * 100, 12, 88, () => motionChoice = id, motionChoice == id, 34);
        }
        string label = motionClip switch
        {
            HumanRig.Draw => "拔剑",
            HumanRig.Return => "归鞘",
            >= 2 and <= 5 => StudyProfile.Jian.Labels[motionClip - 2],
            1 => running ? "奔跑" : "行走",
            _ => "待机"
        };
        Text($"{BailuDirs[motionDir]}  ·  {label}    {(paused ? "暂停" : RateLabels[motionRate])}", 764, 36, 16, Jade);
        Button("光景  T", 974, 12, 91, LightCycle, false, 34);
        Button(aim > 1.7 ? "远看  Z" : "近看  Z", 1076, 12, 94, ZoomRig, false, 34);
        Button("衣冠  F", 1181, 12, 104, ToggleWardrobe, closet, 34);
        Button(paused ? "继续  P" : "暂停  P", 1296, 12, 122, () => paused = !paused, paused, 34);
        Box(0, 790, 1440, 50, Panel);
        string helpLine = motionClip is >= 2 and <= 5
            ? queuedStroke < 0 ? "连招    ·    选择另一式后按空格，当前剑式结束时接招。未接招时自动归鞘。"
                : "下一式    ·    " + StudyProfile.Jian.Labels[queuedStroke - 2] + "    /    接招后可继续选择下一式"
            : "WASD / 方向键  行走    Shift  奔跑    Q / E  转身    1–4  选招    空格  出剑    G  慢放    5 桥西   6 桥灯   7 檐下   8 丹房   9 竹影    滚轮 缩放    Home 归位    F2 隐藏    Esc 退出";
        Text(helpLine, 32, 822, 16, Paper);
        if (closet) DrawWardrobe();
    }
}

