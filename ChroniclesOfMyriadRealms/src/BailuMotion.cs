using Godot;
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using static World;

public partial class Main
{
    static readonly string[] BailuClips = ["idle", "walk", "cut", "rise", "thrust", "sweep"];
    static readonly int[] BailuLengths = [1, 26, 36, 35, 30, 38];
    static readonly string[] BailuDirs = ["南", "西南", "西", "西北", "北", "东北", "东", "东南"];
    static readonly int[] BailuSequence = [6, 2, 0, 4, 7, 3, 1, 5];
    static readonly Vector2[] BailuSteps = [
        new(0,1),new(-1,1),new(-1,0),new(-1,-1),new(0,-1),new(1,-1),new(1,0),new(1,1)];
    readonly Texture2D[,] bailuArt = new Texture2D[8, 6];
    readonly HashSet<Key> motionHeld = new();
    bool bailu, motionCompare, motionCapture, motionSample;
    int motionDir, motionChoice, motionClip, motionRate;
    double motionPhase;
    string motionPath = "", motionError = "";
    const int MotionFrames = 582;
    const float Stride = 31.875f;

    void BeginBailu()
    {
        bailu = true;
        motionCapture = args.Contains("--bailu-capture");
        motionSample = args.Contains("--bailu-sample");
        motionCompare = motionSample && args.Contains("--original");
        bool verify = args.Contains("--bailu-verify");
        try
        {
            string root = ProjectSettings.GlobalizePath("res://assets/BailuMotion");
            motionPath = ProjectSettings.GlobalizePath("res://.godot/testing/d54");
            if (motionSample || motionCapture) Directory.CreateDirectory(Path.Combine(motionPath, "capture"));
            for (int d = 0; d < 8; d++) for (int c = 0; c < 6; c++)
            {
                string name = $"{d}-{BailuClips[c]}.png";
                string path = Path.Combine(root, name);
                if (!File.Exists(path)) throw new FileNotFoundException("缺少动作图集 " + name);
                using var image = Image.LoadFromFile(path);
                if (image.IsEmpty() || image.GetWidth() < Math.Min(8, BailuLengths[c]) * 192 ||
                    image.GetHeight() < ((BailuLengths[c] + 7) / 8) * 192)
                    throw new InvalidDataException("动作图集尺寸异常 " + name);
                image.GenerateMipmaps();
                bailuArt[d, c] = ImageTexture.CreateFromImage(image);
            }
            w.AdvanceMinutes(122);
            MotionHome();
            hideUi = motionCapture || motionSample;
            paused = args.Contains("--paused");
            GetWindow().Title = "大千录 · 白芦津   /   八向走剑";
            WatchFocus();
            if (verify) { VerifyBailu(); GetTree().Quit(); return; }
            if (motionCapture) MotionPose(0);
        }
        catch (Exception ex)
        {
            motionError = ex.Message;
            GD.PrintErr(ex);
            if (verify || motionCapture || motionSample) GetTree().Quit(1);
        }
    }
    void MotionHome()
    {
        w.Hero = Cell(59, 49);
        visual = camera = Mid(w.Hero);
        zoom = aim = DefaultZoom;
        motionPhase = motionClip = motionDir = 0;
        motionHeld.Clear();
    }
    void InputBailu(InputEvent e)
    {
        if (e is not InputEventKey k || k.Echo) return;
        if (k.Pressed && k.Keycode == Key.Escape) { GetTree().Quit(); return; }
        if (motionCapture || motionSample || motionError != "") return;
        if (!k.Pressed) { motionHeld.Remove(k.Keycode); return; }
        motionHeld.Add(k.Keycode);
        switch (k.Keycode)
        {
            case Key.Key1:
            case Key.Key2:
            case Key.Key3:
            case Key.Key4:
                if (motionClip < 2) motionChoice = (int)k.Keycode - (int)Key.Key1;
                break;
            case Key.Space:
                if (motionClip < 2)
                {
                    int d = HeldDir();
                    if (d >= 0) motionDir = d;
                    motionClip = motionChoice + 2; motionPhase = 0; paused = false;
                }
                break;
            case Key.P: paused = !paused; break;
            case Key.G: motionRate = (motionRate + 1) % 3; break;
            case Key.C: motionCompare = !motionCompare; break;
            case Key.F2: hideUi = !hideUi; break;
            case Key.Home: MotionHome(); break;
        }
    }
    int HeldDir()
    {
        int Held(Key a, Key b) => motionHeld.Contains(a) || motionHeld.Contains(b) ? 1 : 0;
        return Array.IndexOf(BailuSteps, new Vector2(Held(Key.D, Key.Right) - Held(Key.A, Key.Left),
            Held(Key.S, Key.Down) - Held(Key.W, Key.Up)));
    }
    static Vector2 MotionStep(int d) => BailuSteps[d].Normalized() * new Vector2(1, .61566f) * Stride;
    bool MotionMove(Vector2 to)
    {
        int x = (int)Math.Floor(to.X / S), y = (int)Math.Floor(to.Y / S);
        if (!Valid(x, y) || !w.Walk(Cell(x, y)) || !w.Walk(Cell(X(w.Hero), y)) || !w.Walk(Cell(x, Y(w.Hero)))) return false;
        visual = to; w.Hero = Cell(x, y); return true;
    }
    void TickBailu(double dt)
    {
        clock += dt; pass += dt * 2;
        if (pass >= 1) { w.AdvanceMinutes((int)pass); pass %= 1; }
        if (motionClip >= 2)
        {
            motionPhase += dt * 30;
            if (motionPhase + 1e-8 >= BailuLengths[motionClip]) { motionClip = 0; motionPhase = 0; }
            return;
        }
        int dir = HeldDir();
        if (dir >= 0)
        {
            motionDir = dir;
            if (MotionMove(visual + MotionStep(dir) * (float)(dt * 30 / 26)))
            {
                motionClip = 1; motionPhase = (motionPhase + dt * 30) % 26;
                return;
            }
        }
        motionClip = 0; motionPhase = 0;
    }
    void ProcessBailu(double delta)
    {
        if (motionError == "")
        {
            if (motionCapture || motionSample) CaptureBailu();
            else if (!paused)
            {
                TickBailu(Math.Min(delta, .1) * StudyRates[motionRate]);
                camera = camera.Lerp(visual, 1 - MathF.Exp(-8 * (float)delta));
                camera = camera.Clamp(center / zoom, new Vector2(W * S, H * S) - center / zoom);
            }
        }
        QueueRedraw();
    }
    void DrawBailuActor()
    {
        int f = (int)(motionPhase + 1e-8) % BailuLengths[motionClip];
        Vector2 feet = visual + new Vector2(0, 14);
        if (motionCompare)
        {
            int face4 = motionDir switch { 0 => 0, 4 => 2, 1 or 2 or 3 => 3, _ => 1 };
            int pose = motionClip >= 2 ? 3 : motionClip == 1 ? new[] { 0, 1, 0, 2 }[(int)(clock * 13) % 4] : 0;
            StampArt("hero_hd", face4 * 4 + pose, feet, 64);
            return;
        }
        DrawTextureRectRegion(bailuArt[motionDir, motionClip], new Rect2(feet - new Vector2(96, 108), new Vector2(192, 192)),
            new Rect2(f % 8 * 192, f / 8 * 192, 192, 192));
    }
    void DrawBailu()
    {
        if (motionError != "") { Text(motionError + "    Esc 退出", 360, 420, 21, Gold); return; }
        DrawTown();
        if (hideUi) return;
        Box(0, 0, 1440, 54, Panel); Box(0, 53, 1440, 1, Gold);
        Text("大 千 录", 20, 38, 28, Gold, -1, true);
        Text("白芦津  /  八向走剑", 155, 35, 19, Paper);
        for (int i = 0; i < 4; i++)
            Text($"{i + 1}  {StudyProfile.Jian.Labels[i]}", 432 + i * 108, 35, 19, motionChoice == i ? Gold : Dim, -1, motionChoice == i);
        Text($"{BailuDirs[motionDir]}   ·   {(motionClip == 0 ? "待机" : motionClip == 1 ? "行走" : "出剑")}   /   {(paused ? "暂停" : RateLabels[motionRate])}", 925, 35, 18, Jade);
        Text(motionCompare ? "原版对照" : "白衣女修", 1315, 35, 18, Gold);
        Box(0, 790, 1440, 50, Panel);
        Text("WASD / 方向键  行走      1–4  选招      空格  出剑      P  暂停      G  慢放      C  原版对照      Home  回桥头      F2  隐藏界面      Esc  退出", 85, 822, 18, Paper);
    }

    void MotionPose(int index)
    {
        clock = index / 30.0;
        int t = index;
        Vector2 pos = camera;
        for (int i = 0; i < 8; i++)
        {
            int dir = BailuSequence[i], clip = 2 + i % 4, len = BailuLengths[clip];
            if (t >= 38 + len) { t -= 38 + len; pos += MotionStep(dir); continue; }
            motionChoice = i % 4; motionDir = dir;
            visual = pos + MotionStep(dir) * Math.Clamp((t - 5) / 26f, 0, 1);
            motionClip = t < 6 || t >= 32 + len ? 0 : t < 32 ? 1 : clip;
            motionPhase = motionClip == 0 ? 0 : motionClip == 1 ? t - 6 : t - 32;
            return;
        }
        throw new InvalidOperationException("Invalid motion frame");
    }
    void CaptureBailu()
    {
        int i = ++frameCount - 6;
        if (i < 0) return;
        var im = GetViewport().GetTexture().GetImage();
        if (motionSample)
        {
            using (im) GetTree().Quit(im.SavePng(Path.Combine(motionPath, motionCompare ? "original.png" : "sample.png")) == Error.Ok ? 0 : 1);
            return;
        }
        jianFrames.Add((im, Path.Combine(motionPath, "capture", $"{i:D4}.png")));
        if (jianFrames.Count == 8 || i + 1 == MotionFrames)
        {
            var result = Parallel.ForEach(jianFrames, (a, loop) => { if (a.Frame.SavePng(a.Path) != Error.Ok) loop.Stop(); });
            foreach (var a in jianFrames) a.Frame.Dispose();
            jianFrames.Clear();
            if (!result.IsCompleted) { GetTree().Quit(1); return; }
        }
        if (i + 1 == MotionFrames) { GD.Print("582 frames at 30 fps: ", motionPath); GetTree().Quit(); return; }
        MotionPose(i + 1);
    }
    void VerifyBailu()
    {
        int[] visits = new int[8];
        for (int i = 0; i < MotionFrames; i++)
        {
            MotionPose(i);
            if (!MotionMove(visual)) throw new Exception("Blocked route");
            if (motionClip == 1) visits[motionDir]++;
        }
        if (visual.DistanceTo(camera) > .01f || visits.Any(v => v != 26)) throw new Exception("Motion drift");
        for (int d = 0; d < 8; d++)
        {
            MotionHome();
            var v = BailuSteps[d];
            if (v.X != 0) motionHeld.Add(v.X > 0 ? Key.D : Key.A);
            if (v.Y != 0) motionHeld.Add(v.Y > 0 ? Key.S : Key.W);
            for (int i = 0; i < 26; i++) TickBailu(1.0 / 30);
            if (motionDir != d || visual.DistanceTo(camera + MotionStep(d)) > .01f) throw new Exception("Stride");
            var start = visual;
            using var k = new InputEventKey { Pressed = true, Keycode = Key.Space };
            motionChoice = d % 4; InputBailu(k);
            for (int i = 0; i < BailuLengths[2 + d % 4]; i++) TickBailu(1.0 / 30);
            if (motionClip != 0 || visual != start) throw new Exception("Strike");
        }
        GD.Print("Eight directions, 48 clips, locked attacks and 582 poses passed");
    }
}

