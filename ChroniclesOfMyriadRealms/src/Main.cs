using Godot;
using System;
using System.Collections.Generic;
using System.Linq;
using System.IO;
using System.Text.Json;
using static World;

public partial class Main : Node2D
{
    const int OX = 16, OY = 72, S = 36;
    static readonly Color Ink = new("101b20"), Panel = new("172628f4"), Line = new("526056"), Paper = new("f8f1dc"), Jade = new("a1dbbf"), Gold = new("ecc787"), Dim = new("b3bcaf"), Red = new("ef9275");
    readonly Dictionary<string, Texture2D> tex = new();
    readonly Dictionary<string, int[][]> rects = new();
    readonly List<(Rect2 r, Action doIt)> buttons = new();
    readonly SystemFont font = new() { FontNames = new[] { "Microsoft YaHei", "Microsoft YaHei UI", "Noto Sans CJK SC", "SimHei", "SimSun" } };
    readonly SystemFont title = new() { FontNames = new[] { "STKaiti", "KaiTi", "SimSun", "Microsoft YaHei" }, FontWeight = 700 };
    readonly string[] args = OS.GetCmdlineUserArgs();
    World w = null!;
    int selected = 0, structure = -1, face, action = -1, frameCount, town, idBase, attack = -1, speed = 1, follow = -1;
    bool agenda, map, help, paused, showLabels, life, bird, dragging, freeCam, details, hideUi;
    string input = "", inputMode = "", message = "";
    double clock, pass, step, flash, notice, walk;
    Vector2 visual, camera, focus;
    const float DefaultZoom = .87f;
    float zoom = DefaultZoom, aim = DefaultZoom;
    readonly Vector2 center = new(720, 420);
    Queue<int> path = new();
    string Save => ProjectSettings.GlobalizePath("user://bailu-v2.json");
    bool Modal => help || inputMode != "";
    Vector2 Mid(int c) => new(X(c) * S + 18, Y(c) * S + 18);
    Vector2 Project(Vector2 pos) => (pos - camera) * zoom + center;
    static string ActorId(int id) => "npc" + (id % 5 + 1);
    Window? motionWindow;
    void WatchFocus()
    {
        motionWindow = GetWindow();
        motionWindow.FocusExited += motionHeld.Clear;
    }
    public override void _ExitTree()
    {
        if (GodotObject.IsInstanceValid(motionWindow)) motionWindow!.FocusExited -= motionHeld.Clear;
        motionWindow = null;
    }
    // Predelete, rather than ExitTree, keeps the scene reusable if it is merely
    // detached. Only dispose resources allocated by this Main instance.
    void ReleaseSceneResources()
    {
        buttons.Clear();
        foreach (var image in tex.Values) image.Dispose();
        tex.Clear();
        foreach (var page in studyPages.Values) page.Dispose();
        studyPages.Clear();
        foreach (var page in bailuArt) page?.Dispose();
        foreach (var item in jianFrames) item.Frame.Dispose();
        jianFrames.Clear();
        angleSheet?.Dispose();
        terrain?.Dispose();
        localMap?.Dispose();
        if (halo != null)
        {
            halo.Gradient.Dispose();
            halo.Dispose();
        }
        rig?.Dispose();
        title.Dispose();
        font.Dispose();
    }
    public override void _Ready()
    {
        if (args.Contains("--selftest"))
        {
            try { SimulationTests.Run(); GetTree().Quit(); } catch (Exception e) { GD.PrintErr(e.ToString()); GetTree().Quit(1); }
            return;
        }
        TextureFilter = TextureFilterEnum.LinearWithMipmaps;
        foreach (var dir in new[] { "demo", "region" })
        {
            string root = ProjectSettings.GlobalizePath($"res://assets/{dir}");
            if (!Directory.Exists(root)) continue;
            foreach (string file in Directory.GetFiles(root, "*.png"))
            {
                var id = Path.GetFileNameWithoutExtension(file);
                using var im = Image.LoadFromFile(file);
                if (im.IsEmpty()) continue;
                im.GenerateMipmaps();
                tex[id] = ImageTexture.CreateFromImage(im);
                var spec = Path.ChangeExtension(file, "json");
                if (File.Exists(spec)) rects[id] = JsonSerializer.Deserialize<int[][]>(File.ReadAllText(spec))!;
            }
        }
        Reset(World.Create(1701));
        paused = args.Contains("--capture") || args.Contains("--paused");
        if (args.Contains("--realtime")) BeginRealtime();
        else if (args.Contains("--bailu-motion")) BeginBailu();
        else if (args.Contains("--jian-study")) BeginStudy(StudyProfile.Jian);
        else if (args.Contains("--weapon-study")) BeginStudy(StudyProfile.Weapon);
    }
    void Reset(World world)
    {
        w = world; paused = true; idBase = residentOffset = face = town = selected = 0; notice = flash = pass = walk = step = 0;
        action = attack = structure = follow = -1; inputMode = ""; path.Clear(); agenda = map = help = life = bird = dragging = freeCam = details = hideUi = false;
        visual = Mid(w.Hero); camera = HeroCamera(); zoom = aim = DefaultZoom; BuildMap(); BuildRegion();
    }
    void Toast(string s) { message = s; notice = 3; }
    void SaveWorld()
    {
        try { File.WriteAllText(Save + ".tmp", w.Encode()); File.Move(Save + ".tmp", Save, true); Toast("已封存当前时刻 · 第二卷"); }
        catch (Exception e) { Toast("存档失败 · " + e.Message); }
    }
    void Restore()
    {
        if (!File.Exists(Save)) { Toast("尚无区域存档 · 按 F5 保存"); return; }
        try { Reset(World.Decode(File.ReadAllText(Save))); Toast("已读档 · 时间暂停"); }
        catch (Exception e) { Toast("读取失败 · " + e.Message); }
    }
    void OpenInput(string mode)
    {
        path.Clear(); action = -1; inputMode = mode; input = mode == "换种重建" ? (w.Seed % 999999 + 1).ToString() : "";
    }
    void Confirm()
    {
        if (!int.TryParse(input, out int n) || n < 1) { Toast("请输入正整数"); return; }
        if (inputMode == "换种重建")
        {
            if (n > 999999) return; Reset(World.Create(n)); Toast($"种子 {n} · 时间暂停");
        }
        else
        {
            if (n > w.People.Count) { Toast("未找到该编号"); return; }
            inputMode = ""; Who(n - 1);
        }
    }
    void Who(int id)
    {
        selected = id; agenda = false; structure = -1; idBase = 0; bird = map = false; life = true; details = w.Slot(id) < 0;
        if (follow >= 0) FollowPerson();
    }
    void FollowPerson()
    {
        int n = w.Slot(selected);
        if (n < 0) { follow = -1; Toast("此人不在本地跟踪名册"); return; }
        map = bird = freeCam = false; follow = n; path.Clear(); action = -1; life = true;
        aim = 1.17f;
    }
    void Pan(int c)
    {
        follow = -1; freeCam = true; focus = Mid(c); map = bird = false;
    }
    void HomeView() { life = map = bird = freeCam = false; follow = structure = -1; aim = DefaultZoom; }
    void Go(int dest, int target = -1)
    {
        if (w.Hp <= 0) { Toast("观世中 · 无法行动"); return; }
        action = -1;
        if (!w.Find(dest, target, out path)) { Toast("此路不通 · 请另寻通路"); return; }
        follow = -1; freeCam = false;
        action = target; if (path.Count == 0) Strike();
    }
    void Strike()
    {
        if (action < 0) return;
        int t = action; action = -1;
        face = Direction(Mid(Sites[t]) - Mid(w.Hero)); attack = t; flash = .35;
        Toast(w.Hit(t)); visual = Mid(w.Hero); structure = t; life = false;
        if (t < 4 && w.Durability[t] == 0) BuildRegion();
    }
    int Direction(Vector2 d) => Math.Abs(d.X) > Math.Abs(d.Y) ? d.X > 0 ? 1 : 3 : d.Y > 0 ? 0 : 2;
    void Move(int c) { face = Direction(Mid(c) - Mid(w.Hero)); w.Hero = c; walk = .18; step = .105; }
    void Jump(int minutes)
    {
        w.AdvanceMinutes(minutes);
        if (w.Hp == 0) { action = -1; path.Clear(); }
        if (follow >= 0 && w.Locals[follow].Person != selected) { follow = -1; details = true; Toast("所跟踪居民已过世，继任者接手岗位。"); }
    }
    void ToggleMap() { map = !map; bird = false; town = residentOffset = 0; path.Clear(); action = -1; }
    void ToggleBird() { bird = !bird; map = false; path.Clear(); action = -1; }
    void CycleSpeed() { speed = speed == 1 ? 4 : speed == 4 ? 12 : 1; paused = false; }
    Vector2 HeroCamera() => visual + new Vector2(4 * 36, 15) * Math.Clamp(1 - Math.Abs(X(w.Hero) - 62) / 10f, 0, 1);
    Vector2 Citizen(int i)
    {
        var s = w.Locals[i];
        if (w.Now >= s.Arrive || s.Blocked) return Mid(w.Villagers[i]);
        int j = (w.Now - s.Start) * 2;
        float pct = (float)pass * 2;
        if (pct >= 1) { pct--; j++; }
        if (j >= s.Steps.Length) return Mid(s.Goal);
        return Mid(j == 0 ? s.From : s.Steps[j - 1]).Lerp(Mid(s.Steps[j]), pct);
    }
    public override void _Process(double delta)
    {
        if (w == null) return;
        if (realtime) { ProcessRealtime(delta); return; }
        if (bailu) { ProcessBailu(delta); return; }
        if (IsStudy) { ProcessStudy(delta); return; }
        clock += delta; step -= delta; notice -= delta; walk -= delta; flash -= delta;
        if (args.Contains("--capture")) Capture();
        if (!Modal)
        {
            if (!paused)
            {
                pass += Math.Min(delta, .12) * speed * 2;
                if (pass >= 1) { int n = (int)pass; pass -= n; Jump(n); }
            }
            if (!map && !bird && w.Hp > 0)
            {
                int dx = (Input.IsKeyPressed(Key.D) || Input.IsKeyPressed(Key.Right) ? 1 : 0) - (Input.IsKeyPressed(Key.A) || Input.IsKeyPressed(Key.Left) ? 1 : 0);
                int dy = (Input.IsKeyPressed(Key.S) || Input.IsKeyPressed(Key.Down) ? 1 : 0) - (Input.IsKeyPressed(Key.W) || Input.IsKeyPressed(Key.Up) ? 1 : 0);
                if (step <= 0)
                {
                    if (dx != 0 || dy != 0)
                    {
                        path.Clear(); action = -1; freeCam = false; follow = -1;
                        int x = X(w.Hero) + dx, y = Y(w.Hero) + (dx == 0 ? dy : 0); face = Direction(new(dx, dy));
                        if (Valid(x, y) && w.Walk(Cell(x, y))) Move(Cell(x, y));
                    }
                    else if (path.TryDequeue(out int c)) Move(c); else Strike();
                }
                visual = visual.MoveToward(Mid(w.Hero), (float)(370 * delta));
            }
        }
        float a = 1 - MathF.Exp(-(float)delta * 9);
        zoom += (aim - zoom) * a;
        var goal = freeCam ? focus : follow >= 0 ? Citizen(follow) : HeroCamera();
        if (life && follow >= 0) goal.X += 162 / zoom;
        camera = camera.Lerp(goal, a);
        camera = camera.Clamp(center / zoom, new Vector2(W * S, H * S) - center / zoom);
        QueueRedraw();
    }
    int TargetAt(int c)
    {
        if (c < 0) return -1;
        if (Math.Abs(X(c) - 66) <= 3 && Y(c) >= 48 && Y(c) <= 51) return 0;
        for (int t = 1; t < Sites.Length; t++) if (Sites[t] == c || t >= 4 && c == Sites[t] - W) return t;
        return -1;
    }
    int Tile(Vector2 p)
    {
        Vector2 a = (p - center) / zoom + camera; int x = (int)(a.X / S), y = (int)(a.Y / S);
        return Valid(x, y) ? Cell(x, y) : -1;
    }
    public override void _Input(InputEvent e)
    {
        if (w == null) return;
        if (realtime) { InputRealtime(e); return; }
        if (bailu) { InputBailu(e); return; }
        if (IsStudy) { InputStudy(e); return; }
        if (e is InputEventKey k && k.Pressed && !k.Echo)
        {
            Key key = k.Keycode;
            if (inputMode != "")
            {
                if (key == Key.Escape) inputMode = "";
                else if (key == Key.Backspace && input.Length > 0) input = input[..^1];
                else if (key == Key.Enter || key == Key.KpEnter) Confirm();
                else if (k.Unicode >= 48 && k.Unicode <= 57 && input.Length < 6) input += (char)k.Unicode; return;
            }
            if (key == Key.H || help && key == Key.Escape) { help = !help; return; }
            if (help) return;
            switch (key)
            {
                case Key.Space: paused = !paused; break;
                case Key.Key1: Jump(1440); break;
                case Key.Key2: Jump(90 * 1440); break;
                case Key.Key3: Jump(360 * 1440); break;
                case Key.T: Jump(60); break;
                case Key.G: CycleSpeed(); break;
                case Key.M: ToggleMap(); break;
                case Key.B: ToggleBird(); break;
                case Key.P: OpenInput("查人物"); break;
                case Key.F: if (follow >= 0) HomeView(); else FollowPerson(); break;
                case Key.Tab: Who((selected + 1) % w.People.Count); break;
                case Key.Home: HomeView(); break;
                case Key.F5: SaveWorld(); break;
                case Key.F9: Restore(); break;
                case Key.R: OpenInput("换种重建"); break;
                case Key.V: showLabels = !showLabels; break;
                case Key.F2: hideUi = !hideUi; break;
                case Key.Escape: HomeView(); hideUi = false; path.Clear(); action = -1; break;
            }
        }
        if (e is InputEventMouseMotion mm && dragging)
        {
            follow = -1; freeCam = true; focus = (camera - mm.Relative / zoom * 4).Clamp(center / zoom, new Vector2(W * S, H * S) - center / zoom); return;
        }
        if (e is not InputEventMouseButton b) return;
        if (b.ButtonIndex == MouseButton.Middle) { dragging = b.Pressed && !Modal && !map && !bird; return; }
        if (!b.Pressed) return;
        var mouse = b.Position;
        if (b.ButtonIndex == MouseButton.Left)
        {
            for (int i = buttons.Count - 1; i >= 0; i--) if (buttons[i].r.HasPoint(mouse)) { buttons[i].doIt(); return; }
        }
        if (Modal) return;
        if (map) { if (b.ButtonIndex == MouseButton.Left) ClickMap(mouse); return; }
        if (bird) { if (b.ButtonIndex == MouseButton.Left) BirdPick(mouse); return; }
        if (b.ButtonIndex == MouseButton.WheelUp || b.ButtonIndex == MouseButton.WheelDown)
        {
            bool up = b.ButtonIndex == MouseButton.WheelUp;
            if (life && !agenda && mouse.X >= 1080) idBase = Math.Clamp(idBase + (up ? 1 : -1), 0, Math.Max(0, w.People[selected].Life.Count - (details ? 7 : 3)));
            else aim = Math.Clamp(aim * (up ? 1.16f : .862f), .46f, 2.45f); return;
        }
        if (!hideUi && (mouse.Y < 56 || mouse.Y > 782 || (life || structure >= 0) && mouse.X > 1080)) return;
        int c = Tile(mouse); if (c < 0) return;
        int t = TargetAt(c);
        if (b.ButtonIndex == MouseButton.Right)
        {
            if (t < 0 || w.Durability[t] <= 0) { Toast("右击桥、堤、薄岩、仓墙或山贼"); return; }
            structure = t; life = false; Go(-1, t); return;
        }
        for (int i = Local - 1; i >= 0; i--)
        {
            var d = (mouse - Project(Citizen(i))) / zoom;
            if (Math.Abs(d.X) < 17 && d.Y >= -46 && d.Y <= 15) { Who(w.Locals[i].Person); return; }
        }
        if (t >= 0 && w.Durability[t] > 0) { structure = t; life = false; return; }
        Go(c);
    }
    void Box(float x, float y, float wd, float ht, Color fill, bool outline = false) => DrawRect(new Rect2(x, y, wd, ht), fill, !outline);
    void Text(string text, float x, float y, int size, Color colour, float max = -1, bool serif = false)
    {
        DrawString(serif ? title : font, new Vector2(x, y), text, HorizontalAlignment.Left, max, size, colour);
    }
    void Button(string label, float x, float y, float width, Action callback, bool accent = false, int height = 32)
    {
        var r = new Rect2(x, y, width, height);
        bool hover = r.HasPoint(GetLocalMousePosition());
        DrawRect(r, hover ? new Color("435c54") : accent ? new Color("324741") : new Color("233538"));
        DrawRect(r, hover || accent ? Jade : Line, false);
        DrawString(font, new Vector2(x, y + height / 2 + 6), label, HorizontalAlignment.Center, width, 15, accent ? Gold : Paper);
        buttons.Add((r, callback));
    }
    void Sprite(string id, float x, float y, int wd, int ht, int col = 0, int row = 0, Color? tint = null)
    {
        if (tex.TryGetValue(id, out var t)) DrawTextureRectRegion(t, new Rect2(x, y, wd, ht), new Rect2(col * wd, row * ht, wd, ht), tint ?? Colors.White);
    }
    void Tag(string label, float x, float y, Color col)
    {
        int size = (int)font.GetStringSize(label, fontSize: 14).X + 14;
        Box(x - size / 2, y - 16, size, 23, new Color("111d1de6"));
        Text(label, x - size / 2 + 7, y + 1, 14, col);
    }
}
