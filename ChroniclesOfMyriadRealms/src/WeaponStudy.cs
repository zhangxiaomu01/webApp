using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using System.Threading.Tasks;
using Godot;
using static World;

// The clip metadata is deliberately independent of Godot and of save data.
internal sealed class WeaponClip
{
    public string Image { get; set; } = "";
    public int Cols { get; set; }
    public int Count { get; set; }
    public int W { get; set; }
    public int H { get; set; }
    public float Ox { get; set; }
    public float Oy { get; set; }

    public void Validate(int width, int height)
    {
        if (Cols <= 0 || Count <= 0 || W <= 0 || H <= 0 || Cols > width / W ||
            Count > (long)(height / H) * Cols || Ox < 0 || Ox > W || Oy < 0 || Oy > H)
            throw new InvalidDataException($"图集尺寸或足点无效 · {Image}");
    }
}

internal sealed class WeaponSheet
{
    public int Fps { get; set; }
    public float BodyHeight { get; set; }
    public float Stride { get; set; }
    public Dictionary<string, Dictionary<string, WeaponClip>> Clips { get; set; } = new();
    public static WeaponSheet Read(string directory)
    {
        string json = File.ReadAllText(Path.Combine(directory, "clip.json"));
        var sheet = JsonSerializer.Deserialize<WeaponSheet>(json, new JsonSerializerOptions { PropertyNameCaseInsensitive = true });
        if (sheet == null || sheet.Fps <= 0 || sheet.BodyHeight <= 0 || sheet.Stride <= 0)
            throw new InvalidDataException("图集帧率、身高或步幅无效");
        return sheet;
    }
}

internal enum Form { Idle, Walk, Attack }

internal sealed record StudyProfile(
    string Id, string Folder, string[] Keys, string[] Labels, int[] Poses, int Lead)
{
    public static readonly StudyProfile Weapon = new("weapon", "WhiteRobeMotion",
        ["jian", "great", "spear"], ["单手剑", "双手剑", "长枪"], [20, 24, 22], 12);
    public static readonly StudyProfile Jian = new("jian", "WhiteRobeJian",
        ["cut", "rise", "thrust", "sweep"], ["挥砍", "上挑", "刺击", "横劈"], [22, 37, 27, 37], 18);
}

internal sealed class WeaponPlayer
{
    public string[] Keys { get; }
    public static readonly string[] Actions = { "idle", "walk", "attack" };
    public WeaponSheet Sheet { get; }
    public Form State { get; private set; }
    public int Weapon { get; private set; }
    public int Facing { get; private set; } = 1;
    public float Scale => 64f / Sheet.BodyHeight;
    public float CycleDistance => Scale * Sheet.Stride;
    public WeaponClip Clip => Sheet.Clips[Keys[Weapon]][Actions[(int)State]];
    double phase;
    public int Frame => Math.Clamp((int)Math.Floor(phase + 1e-8), 0, Clip.Count - 1);
    public WeaponPlayer(WeaponSheet sheet, StudyProfile profile) { Sheet = sheet; Keys = profile.Keys; }

    public void Select(int index)
    {
        Weapon = index;
        State = Form.Idle;
        phase = 0;
    }
    public void Turn() { Facing *= -1; }
    public bool Strike()
    {
        if (State == Form.Attack) return false;
        State = Form.Attack;
        phase = 0;
        return true;
    }
    public void Move(float travelled)
    {
        if (State == Form.Attack || travelled == 0) return;
        int dir = Math.Sign(travelled);
        if (State != Form.Walk || dir != Facing) phase = 0;
        Facing = dir;
        State = Form.Walk;
        Step(travelled);
    }
    public void Step(float travelled)
    {
        double count = Clip.Count;
        phase = (phase + Facing * (double)travelled / CycleDistance * count + count) % count;
    }
    public (float back, float forward) SupportOffsets()
    {
        // Both feet are planted twice per stride. Reverse only the partial
        // step, retaining the original facing and contact foot.
        float half = .5f * CycleDistance;
        float offset = (float)(phase / Clip.Count * CycleDistance) % half;
        return (-Facing * offset, Facing * (half - offset));
    }
    public void Tick(double seconds)
    {
        if (State == Form.Walk) Select(Weapon);
        phase += seconds * Sheet.Fps;
        if (State == Form.Attack && phase + 1e-8 >= Clip.Count)
        {
            phase = Math.Max(0, phase - Clip.Count);
            State = Form.Idle;
        }
        phase %= Clip.Count;
    }
    public float StepLength(double seconds)
    {
        var walk = Sheet.Clips[Keys[Weapon]]["walk"];
        return (float)(seconds * Sheet.Fps * CycleDistance / walk.Count);
    }
}

public partial class Main
{
    StudyProfile profile = StudyProfile.Weapon;
    bool JianMode => profile == StudyProfile.Jian;
    float StudyZoomDefault => Math.Min(closeZoom, JianMode ? 5.25f : TownZoom);
    static readonly string[] FormLabels = { "待机", "行走", "攻击" };
    static readonly float[] StudyRates = { 1, .5f, .25f };
    static readonly string[] RateLabels = { "原速", "半速", "四分之一速" };
    readonly Dictionary<string, Texture2D> studyPages = new();
    WeaponPlayer? study;
    string studyError = "";
    bool studyLeft, studyRight, studyCapture, studyMovie;
    float? settleAt;
    double strideRemainder;
    float settleSpeed;
    bool strikeAfterStop;
    int blockedDirection;
    string movieDirectory = "";
    readonly List<(Image Frame, string Path)> jianFrames = new();
    const int StartColumn = 60;
    int studyRate;
    float closeZoom;
    float edgeInset;
    const float TownZoom = 2.38f;
    const int StudyRow = 49;

    void BeginStudy(StudyProfile settings)
    {
        // Use the normal simulation and navigable town, with a dedicated
        // transient player. Neither the regular input nor save UI is reached.
        paused = args.Contains("--paused");
        profile = settings;
        studyMovie = args.Contains($"--{profile.Id}-movie");
        studyCapture = args.Contains($"--{profile.Id}-capture") || studyMovie;
        bool verify = args.Contains($"--{profile.Id}-verify");
        try
        {
            string root = ProjectSettings.GlobalizePath($"res://assets/SpineProject/{profile.Folder}/game");
            var sheet = WeaponSheet.Read(root);
            study = new WeaponPlayer(sheet, profile);
            closeZoom = 6.0f;
            foreach (string weapon in profile.Keys)
                foreach (string form in WeaponPlayer.Actions)
                {
                    if (!sheet.Clips.TryGetValue(weapon, out var set) || !set.TryGetValue(form, out var clip))
                        throw new InvalidDataException($"缺少 {weapon} · {form}");
                    if (string.IsNullOrEmpty(clip.Image) || Path.GetFileName(clip.Image) != clip.Image)
                        throw new InvalidDataException("图集文件名无效");
                    if (!studyPages.TryGetValue(clip.Image, out var page))
                    {
                        string path = Path.Combine(root, clip.Image);
                        if (!File.Exists(path)) throw new FileNotFoundException("找不到 " + clip.Image);
                        using var image = Image.LoadFromFile(path);
                        if (image == null || image.IsEmpty()) throw new InvalidDataException("无法读取 " + clip.Image);
                        image.GenerateMipmaps();
                        studyPages[clip.Image] = page = ImageTexture.CreateFromImage(image);
                    }
                    clip.Validate(page.GetWidth(), page.GetHeight());
                    float top = clip.Oy * study.Scale - 39;
                    float bottom = (clip.H - clip.Oy) * study.Scale + 39;
                    float side = Math.Max(clip.Ox, clip.W - clip.Ox) * study.Scale + 18;
                    edgeInset = Math.Max(side, edgeInset);
                    closeZoom = Math.Min(closeZoom, Math.Min(350f / Math.Max(top, bottom), 690f / side));
                }
            w.AdvanceMinutes(122);
            w.Hero = Cell(StartColumn, StudyRow);
            visual = Mid(w.Hero);
            camera = StudyCenter();
            zoom = aim = StudyZoomDefault;
            GetWindow().Title = JianMode ? "大千录 · 白芦津   /   白衣女修 · 剑术四式" : "大千录 · 白芦津   /   白衣行者演武";
            if (studyMovie)
            {
                movieDirectory = ProjectSettings.GlobalizePath($"res://.godot/testing/{profile.Id}-movie");
                Directory.CreateDirectory(movieDirectory);
                hideUi = true;
                if (!JianMode) zoom = aim = Math.Min(4.15f, closeZoom);
            }
            if (verify)
            {
                WeaponTests.Verify(study);
                VerifyStudyControls();
                GetTree().Quit();
            }
        }
        catch (Exception exc)
        {
            studyError = exc.Message;
            GD.PrintErr(exc);
            if (studyCapture || verify) GetTree().Quit(1);
        }
    }
    bool IsStudy => study != null || studyError != "";
    Vector2 StudyCenter() => visual + new Vector2(18 * study!.Facing, -25);

    void ProcessStudy(double delta)
    {
        if (studyError != "" || study == null) { QueueRedraw(); return; }
        if (studyCapture)
        {
            if (studyMovie) CaptureMovie();
            else CaptureStudy();
            QueueRedraw();
            return;
        }
        notice -= delta;
        if (!paused)
        {
            AdvanceStudy(Math.Min(.125, delta) * StudyRates[studyRate]);
        }
        float a = 1 - MathF.Exp(-(float)delta * 10);
        zoom += (aim - zoom) * a;
        camera = camera.Lerp(StudyCenter(), a);
        camera = camera.Clamp(center / zoom, new Vector2(W * S, H * S) - center / zoom);
        QueueRedraw();
    }
    void AdvanceStudy(double dt, bool stepping = false)
    {
        var actor = study!;
        clock += dt;
        pass += dt * 2;
        if (pass >= 1) { int n = (int)pass; pass -= n; w.AdvanceMinutes(n); }
        int dir = (studyRight ? 1 : 0) - (studyLeft ? 1 : 0);
        if (stepping && dir == 0 && actor.State == Form.Walk) dir = actor.Facing;
        if (blockedDirection != dir) blockedDirection = 0;
        if (actor.State != Form.Attack && !settleAt.HasValue && dir != 0 && blockedDirection == 0)
        {
            if (WalkStudy(dir * actor.StepLength(dt))) return;
            blockedDirection = dir;
        }
        if (actor.State != Form.Walk) { actor.Tick(dt); return; }
        if (!settleAt.HasValue) BeginSettle();
        float next = Mathf.MoveToward(visual.X, settleAt!.Value, settleSpeed * (float)dt);
        if (WalkStudy(next - visual.X, true) && visual.X != settleAt.Value) return;
        settleAt = null;
        actor.Select(actor.Weapon);
        if (strikeAfterStop) actor.Strike();
        strikeAfterStop = false;
    }
    bool CanStand(float x)
    {
        int tile = (int)MathF.Floor(x / S);
        return x >= edgeInset && x <= W * S - edgeInset && Valid(tile, StudyRow) && w.Walk(Cell(tile, StudyRow));
    }
    void BeginSettle()
    {
        var (a, b) = study!.SupportOffsets();
        if (Math.Abs(a) > Math.Abs(b)) (a, b) = (b, a);
        float offset = CanStand(visual.X + a) ? a : CanStand(visual.X + b) ? b : 0;
        settleAt = visual.X + offset;
        settleSpeed = Math.Max(study.StepLength(1), Math.Abs(offset) / .18f);
    }
    bool WalkStudy(float distance, bool settling = false)
    {
        // Keep sub-pixel distance across ticks. Rounding each addition at the
        // town's world coordinates loses enough precision to repeat frame 0.
        double position = (double)visual.X + distance + (settling ? 0 : strideRemainder);
        float next = (float)position;
        int tile = (int)MathF.Floor(next / S);
        if (!CanStand(next)) return false;
        float moved = next - visual.X;
        if (moved == 0) return false;
        if (settling) study!.Step(moved);
        else study!.Move(distance);
        strideRemainder = position - next;
        visual.X = next;
        w.Hero = Cell(tile, StudyRow);
        return true;
    }
    void DrawStudyActor()
    {
        var actor = study!;
        var c = actor.Clip;
        var feet = visual + new Vector2(0, 14);
        // Soften the contact shadow at high zoom, without altering the anchor.
        for (int r = 17; r >= 7; r--)
            DrawEllipse(feet, r, r * .24f, new Color("111a1920"));
        DrawSetTransform(Project(feet), 0, new Vector2(actor.Facing, 1) * actor.Scale * zoom);
        var source = new Rect2(actor.Frame % c.Cols * c.W, actor.Frame / c.Cols * c.H, c.W, c.H);
        DrawTextureRectRegion(studyPages[c.Image], new Rect2(-c.Ox, -c.Oy, c.W, c.H), source);
        DrawSetTransform(center - camera * zoom, 0, new Vector2(zoom, zoom));
    }

    void StudySelect(int index)
    {
        strideRemainder = 0;
        settleAt = null;
        strikeAfterStop = false;
        study!.Select(index);
    }
    void StudyAttack()
    {
        if (study!.State == Form.Walk)
        {
            if (!settleAt.HasValue) BeginSettle();
            strikeAfterStop = true;
        }
        else study.Strike();
        paused = false;
    }
    void StudyRate() { studyRate = (studyRate + 1) % StudyRates.Length; }
    void StudyZoom() { aim = aim < closeZoom - .15f ? closeZoom : TownZoom; }
    void StudyStep()
    {
        paused = true;
        AdvanceStudy(1.0 / study!.Sheet.Fps, true);
    }
    public override void _Notification(int what)
    {
        if (what == NotificationPredelete) ReleaseSceneResources();
        if (what == NotificationWMWindowFocusOut) studyLeft = studyRight = false;
    }
    void InputStudy(InputEvent e)
    {
        if (e is InputEventKey { Pressed: true, Keycode: Key.Escape }) { GetTree().Quit(); return; }
        if (study == null || studyError != "" || studyCapture) return;
        if (e is InputEventKey key)
        {
            if (key.Keycode is Key.A or Key.Left) { studyLeft = key.Pressed; return; }
            if (key.Keycode is Key.D or Key.Right) { studyRight = key.Pressed; return; }
            if (!key.Pressed || key.Echo) return;
            switch (key.Keycode)
            {
                case Key.Key1: StudySelect(0); break;
                case Key.Key2: StudySelect(1); break;
                case Key.Key3: StudySelect(2); break;
                case Key.Key4 when JianMode: StudySelect(3); break;
                case Key.J: StudyAttack(); break;
                case Key.Tab: study.Turn(); break;
                case Key.Space: paused = !paused; break;
                case Key.G: StudyRate(); break;
                case Key.Z: StudyZoom(); break;
                case Key.N: StudyStep(); break;
                case Key.F2: hideUi = !hideUi; break;
                case Key.F5: case Key.F9: Toast("演练不会读写旅途存档"); break;
                case Key.Home:
                    w.Hero = Cell(StartColumn, StudyRow); visual = Mid(w.Hero);
                    StudySelect(study.Weapon); camera = StudyCenter(); aim = StudyZoomDefault; break;
            }
        }
        if (e is not InputEventMouseButton { Pressed: true } b) return;
        switch (b.ButtonIndex)
        {
            case MouseButton.WheelDown: aim = Math.Max(.87f, aim * .85f); return;
            case MouseButton.WheelUp: aim = Math.Min(closeZoom, aim / .85f); return;
            case MouseButton.Right: StudyAttack(); return;
            case MouseButton.Left:
                for (int i = buttons.Count - 1; i >= 0; i--) if (buttons[i].r.HasPoint(b.Position)) { buttons[i].doIt(); return; }
                break;
        }
    }
    void DrawStudy()
    {
        if (studyError != "" || study == null)
        {
            Text("白芦津   ·   演武图集未就绪", 420, 328, 32, Gold, -1, true);
            Text(studyError, 220, 406, 18, Paper, 1000);
            Text($"请检查 {profile.Folder}/game 目录，再重新启动。    Esc 退出", 420, 482, 16, Jade);
            return;
        }
        DrawTown();
        if (hideUi) return;
        Box(0, 0, 1440, 66, Panel); Box(0, 65, 1440, 1, Gold);
        Text("大 千 录", 24, 43, 30, Gold, -1, true);
        Text(JianMode ? "白芦津  /  剑术四式" : "白芦津   /   演武", 171, 41, 20, Paper);
        int gap = JianMode ? 99 : 129;
        for (int i = 0; i < profile.Keys.Length; i++)
        {
            int index = i;
            Button($"{i + 1}   {profile.Labels[i]}", 366 + gap * i, 14, gap - 10, () => StudySelect(index), i == study.Weapon, 38);
        }
        Button("出招  J", 778, 14, 100, StudyAttack, true, 38);
        Button("转身  Tab", 889, 14, 102, study.Turn, false, 38);
        Button(paused ? "继续  空格" : "暂停  空格", 1003, 14, 110, () => paused = !paused, paused, 38);
        Button(RateLabels[studyRate] + "  G", 1124, 14, 143, StudyRate, studyRate > 0, 38);
        Button(aim < closeZoom - .15f ? "近看  Z" : JianMode ? "远看  Z" : "还原  Z", 1279, 14, 134, StudyZoom, false, 38);
        Box(0, 774, 1440, 66, Panel); Box(0, 774, 1440, 1, Line);
        Text($"{profile.Labels[study.Weapon]}  ·  {FormLabels[(int)study.State]}", 25, 814, 19, Gold, -1, true);
        Text($"{study.Frame + 1:00} / {study.Clip.Count:00} 帧", 188, 814, 16, Jade);
        Button("下一帧  N", 305, 790, 105, StudyStep, false, 35);
        Text("A / D  行走     ·     J 或右键  出招     ·     滚轮  缩放     ·     Home  回桥头     ·     F2  隐藏界面", 454, 814, 16, Paper);
        Button("退出  Esc", 1301, 790, 112, () => GetTree().Quit(), false, 35);
        if (notice > 0) Tag(message, 720, 741, Gold);
    }
    bool WriteMovieFrame(int index)
    {
        string path = Path.Combine(movieDirectory, $"frame-{index:D4}.png");
        var screen = GetViewport().GetTexture().GetImage();
        if (!JianMode)
        {
            using (screen) return screen.SavePng(path) == Error.Ok;
        }

        // Only independent CPU images are encoded in parallel. Viewport reads,
        // animation and writes to the ordered frame list stay on the main thread.
        jianFrames.Add((screen, path));
        int duration = profile.Keys.Sum(k => study!.Sheet.Clips[k]["attack"].Count + 2 * profile.Lead);
        if (jianFrames.Count < 8 && index + 1 < duration) return true;
        try
        {
            return Parallel.ForEach(jianFrames, (item, loop) =>
            {
                if (item.Frame.SavePng(item.Path) != Error.Ok) loop.Stop();
            }).IsCompleted;
        }
        catch (Exception ex) { GD.PrintErr(ex); return false; }
        finally
        {
            foreach (var item in jianFrames) item.Frame.Dispose();
            jianFrames.Clear();
        }
    }
    void CaptureMovie()
    {
        // Read the fully rendered previous frame. Simulation time advances
        // strictly in atlas ticks, independent of PNG encoding duration.
        int lead = profile.Lead;
        int index = ++frameCount - 6;
        if (index < 0) return;
        if (!WriteMovieFrame(index))
        {
            GD.PrintErr("Cannot save frames in ", movieDirectory);
            GetTree().Quit(1);
            return;
        }
        int next = index + 1;
        var actor = study!;
        for (int i = 0; i < profile.Keys.Length; i++)
        {
            int count = actor.Sheet.Clips[profile.Keys[i]]["attack"].Count;
            if (next >= count + 2 * lead) { next -= count + 2 * lead; continue; }
            if (next == 0) StudySelect(i);
            else if (next == lead) actor.Strike();
            else actor.Tick(1.0 / actor.Sheet.Fps);
            clock += 1.0 / actor.Sheet.Fps;
            return;
        }
        GD.Print($"Saved {index + 1} frames at {actor.Sheet.Fps} fps in {movieDirectory}");
        GetTree().Quit();
    }
    void CaptureStudy()
    {
        if (++frameCount % 10 != 0) return;
        int i = frameCount / 10 - 1;
        string[] names = ["town", "idle", .. profile.Keys, "walk", "left", "wide"];
        using var screen = GetViewport().GetTexture().GetImage();
        string path = ProjectSettings.GlobalizePath($"res://docs/tech/{profile.Id}-{names[i]}.png");
        if (screen.SavePng(path) != Error.Ok) { GD.PrintErr("Cannot save ", path); GetTree().Quit(1); return; }
        GD.Print("Saved ", path);
        if (i == names.Length - 1) { GetTree().Quit(); return; }
        zoom = aim = closeZoom;
        int n = profile.Keys.Length;
        if (i >= 1 && i <= n)
        {
            study!.Select(i - 1); study.Strike();
            int pose = profile.Poses[i - 1];
            study.Tick((double)Math.Min(pose, study.Clip.Count - 1) / study.Sheet.Fps);
        }
        else if (i == n + 1)
        {
            study!.Select(0); WalkStudy(study.CycleDistance * .29f);
        }
        else if (i == n + 2)
        {
            study!.Select(1); study.Turn(); study.Strike();
            study.Tick((double)profile.Poses[1] / study.Sheet.Fps); hideUi = true;
        }
        else if (i == n + 3)
        {
            study!.Select(0); study.Turn(); zoom = aim = .87f;
        }
        camera = StudyCenter();
    }
}
