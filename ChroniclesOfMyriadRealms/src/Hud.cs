using Godot;
using System;
using System.Linq;
using static World;
public partial class Main
{
    void Capture()
    {
        if (++frameCount % 10 != 0) return;
        int index = frameCount / 10 - 1;
        string[] shots = { "town", "clinic", "work", "night", "map", "ridge", "market", "farm", "meal", "after", "panorama", "interior", "schedule", "south" };
        using var image = GetViewport().GetTexture().GetImage();
        var target = ProjectSettings.GlobalizePath($"res://docs/tech/v2-{shots[index]}.png");
        GD.Print("Capture ", target, " ", image.SavePng(target));
        void Look(int x, int y, float z) { Pan(Cell(x, y)); camera = focus; zoom = aim = z; life = false; }
        switch (index)
        {
            case 0: Jump(120); Look(55, 43, 1.8f); break;
            case 1: Who(0); FollowPerson(); zoom = aim = 1.5f; camera = Citizen(0) + new Vector2(105, 0); break;
            case 2: Jump(795); Look(41, 69, 1.38f); break;
            case 3: bird = true; break;
            case 4: Jump(720); Look(37, 12, .93f); break;
            case 5: Look(30, 49, 1.12f); break;
            case 6: Look(20, 48, .85f); break;
            case 7: Jump(109); Who(0); FollowPerson(); zoom = aim = 1.4f; camera = Citizen(0) + new Vector2(110, 0); break;
            case 8:
                foreach (int t in new[] { 2, 1 })
                {
                    if (!w.Find(-1, t, out var q)) throw new Exception("Capture path unavailable");
                    foreach (int c in q) w.Hero = c;
                    for (int h = 0; h < Max[t]; h++) w.Hit(t);
                }
                visual = Mid(w.Hero); BuildRegion(); Jump(50); Look(69, 38, .76f); Who(1); break;
            case 9: Reset(World.Create(1701)); hideUi = true; break;
            case 10: Jump(120); Look(55, 43, 1.65f); break;
            case 11: hideUi = false; Who(0); FollowPerson(); agenda = true; camera = Citizen(0) + new Vector2(120, 0); zoom = aim = 1.30f; break;
            case 12: Look(58, 67, 1.2f); break;
            default: GetTree().Quit(); break;
        }
    }
    void Pad(float x, float y, float width, float height)
    {
        Box(x + 3, y + 5, width, height, new Color("10121266")); Box(x, y, width, height, Panel);
        Box(x + 2, y + 2, width - 4, height - 4, new Color("9b8b6380"), true);
        Box(x + 3, y + 3, 18, 2, Gold); Box(x + width - 21, y + height - 5, 18, 2, Gold);
    }
    void DrawLife()
    {
        const int x = 1108;
        var p = w.People[selected];
        Pad(1084, 67, 342, 695);
        Button("×", 1373, 84, 33, () => { life = false; structure = follow = -1; });
        if (structure >= 0)
        {
            int t = structure;
            Text("津口勘察", x, 110, 23, Gold, -1, true);
            Text(Targets[t], x, 170, 33, Paper, -1, true);
            Text($"耐久 / 气血    {w.Durability[t]} / {Max[t]}", x, 215, 18, Red);
            string[] words = t switch
            {
                0 => new[] { "镇桥横跨旧河。", "桥断，往来两岸的行人受阻。", "改河以后，干涸的河床可以穿过。", "试验不同走向，记得提前按 F5。" },
                1 or 2 => new[] { "石堤与薄岩共同阻水。", "两处击穿后，流水改道东沟。", "旧河见底，西田失灌。", "东仓会浸损，守仓人退往高地。" },
                3 => new[] { "西墙出现缺口后可以穿行。", "守仓人会记下此事。" },
                _ => new[] { "单次普攻造成一点伤害。", "若山贼存活，你将受到两点反击。", "气血耗尽后可观世。" }
            };
            for (int i = 0; i < words.Length; i++) Text(words[i], x, 274 + i * 36, 17, Dim);
            if (w.Durability[t] > 0) Button("走近并攻击一次", x, 482, 291, () => Go(-1, t), true, 42);
            Button("看当事人生平", x, 555, 291, () => Who(w.Locals[t switch { 0 => 0, 1 or 2 or 3 => 1, _ => 9 }].Person)); return;
        }
        int i0 = w.Slot(selected);
        Text(p.Name, x, 115, 28, Gold, -1, true); Text($"№ {selected + 1:00000}", 1260, 112, 15, Dim);
        Text($"{Towns[p.Home]}   ·   {Jobs[p.Job]}   ·   {w.Age(p)} 岁   {w.Stage(p)}", x, 150, 17, Paper);
        Button("起居", x, 172, 63, () => { if (i0 >= 0) { details = agenda = false; idBase = 0; } else Toast("远方人物按季记录生平"); }, !details && !agenda);
        Button("日程", 1178, 172, 63, () => { if (i0 >= 0) { details = false; agenda = true; idBase = 0; } else Toast("仅本地人物有详细日程"); }, agenda);
        Button("生平", 1248, 172, 63, () => { details = true; agenda = false; idBase = 0; }, details);
        Button(i0 >= 0 && follow == i0 ? "回身" : "跟随 F", 1318, 172, 81, () => { if (i0 >= 0 && follow == i0) HomeView(); else FollowPerson(); }, i0 >= 0 && follow == i0);
        int y = 0;
        if (agenda && i0 >= 0)
        {
            var daily = w.Locals[i0];
            Text("出发", x, 244, 15, Dim); Text("安排", 1193, 244, 15, Dim); Text("地点", 1280, 244, 15, Dim);
            for (int phase = 0; phase < 8; phase++)
            {
                int y1 = 281 + phase * 42; var fg = phase == daily.Phase ? Gold : Paper;
                if (phase == daily.Phase) Box(x - 8, y1 - 24, 305, 35, new Color("314943"));
                var goal = phase switch { 0 or 2 or 5 => daily.Meal, 1 or 4 => daily.Work, 3 or 6 => daily.Rest, _ => daily.Bed };
                Text(TimeOf(Hours[phase] + daily.Offset), x, y1, 16, fg);
                Text(Activities[phase], 1193, y1, 16, fg);
                Text(w.Destination(daily, phase), 1280, y1, 16, fg);
                buttons.Add((new Rect2(x - 8, y1 - 24, 305, 35), () => Pan(goal)));
            }
            Text(daily.Phase == 8 ? "临时避险 · 前往东滩高地" : daily.Blocked ? "因路不通，当前计划中止" : "点任一时段，查看目的地", x, 630, 16, Jade);
            Text("出发后需步行，抵达才开始计时。", x, 664, 16, Dim);
        }
        else if (!details && i0 >= 0)
        {
            var s = w.Locals[i0];
            Text(w.Activity(s), x, 245, 18, s.Blocked ? Red : Jade, -1, true);
            Text($"{TimeOf(s.Next)}  转入下一时段", 1260, 243, 14, Dim);
            Text(s.Report, x, 279, 16, Paper);
            Text($"工钱 {s.Coins} 文     体力 {s.Energy}     饱腹 {s.Satiety}", x, 314, 16, Paper);
            Text($"完工 {s.Shifts} 次    三餐 {s.Meals} 次    安寝 {s.Sleeps} 次", x, 345, 15, Dim);
            Box(x, 364, 292, 1, Line);
            Button("家 · " + Courts[s.House].Name, x, 385, 142, () => Pan(s.Bed));
            Button("工 · " + s.Place, 1258, 385, 142, () => Pan(s.Work));
            Button("饭 · " + s.Diner, x, 428, 142, () => Pan(s.Meal));
            Button("人 · 定位此刻", 1258, 428, 142, () => Pan(w.Villagers[i0]));
            Text("近事", x, 504, 21, Gold, -1, true); y = 538;
        }
        else
        {
            Text($"{Roots[p.Root]}   ·   气血 {p.Hp}/10   ·   心境 {p.Mood}", x, 245, 17, Jade);
            Text($"{Natures[w.Roll(selected, 14) % 8]}   ·   喜好{Tastes[p.Taste]}", x, 277, 17, Paper);
            Button($"故交   {w.People[p.Friend].Name}   ›", x, 298, 291, () => Who(p.Friend));
            Text("生平", x, 365, 21, Gold, -1, true); y = 399;
        }
        if (!agenda) Text($"滚轮翻阅   {p.Life.Count - idBase}/{p.Life.Count}", 1257, y - 35, 14, Dim);
        for (int i = 0; !agenda && i < (details ? 7 : 3) && i + idBase < p.Life.Count; i++)
        {
            string text = p.Life[^(1 + i + idBase)];
            Text(text.Length > 19 ? text[..19] : text, x, y, 14, i == 0 ? Paper : Dim);
            if (text.Length > 19) Text(text[19..], x, y + 19, 14, Dim);
            y += 43;
        }
        Button("‹  上一人", x, 700, 140, () => Who((selected + w.People.Count - 1) % w.People.Count));
        Button("下一人  ›", 1258, 700, 142, () => Who((selected + 1) % w.People.Count));
    }
    static readonly Rect2 BirdRect = new(80, 77, W * 6.8f, H * 6.8f);
    void BirdPick(Vector2 p)
    {
        if (!BirdRect.HasPoint(p)) return;
        var pt = (p - BirdRect.Position) / 6.8f; Pan(Cell((int)pt.X, (int)pt.Y));
    }
    void DrawOverview()
    {
        Pad(67, 64, 924, 706); DrawTextureRect(localMap, BirdRect, false);
        Vector2 At(int c) => BirdRect.Position + Mid(c) * 6.8f / 36;
        DrawSetTransform(BirdRect.Position, 0, new Vector2(6.8f / 36f, 6.8f / 36f));
        foreach (var prop in decor)
        {
            if (prop.Id == "transition" || prop.Pos.Y < prop.Height || prop.Pos.X < prop.Height * .7f || prop.Pos.X > W * S - prop.Height * .7f) continue;
            StampArt(prop.Id, prop.Index, prop.Pos, prop.Height);
        }
        foreach (var b in Courts) Structure(b.Art, b.Index, b.X * S, b.Y * S, b.Width * S, b.Height * S);
        Stalls();
        for (int y = 39; y <= 61; y++) for (int x = 9; x <= 123; x++) if (w.Farm(x, y))
            TileArt(w.Diverted && x < 64 ? "dirt" : "field_hd", x, y, 10);
        var r = rects["waterside"][w.Durability[0] > 0 ? 0 : 1];
        DrawTextureRectRegion(tex["waterside"], new Rect2(62.2f * S, 47.9f * S, 8.6f * S, 4.15f * S), new Rect2(r[0], r[1], r[2], r[3]));
        for (int i = 1; i < 3; i++) if (w.Durability[i] > 0) Sprite(i == 1 ? "levee" : "crag", X(Sites[i]) * S, Y(Sites[i]) * S, S, S);
        DrawSetTransform(Vector2.Zero);
        foreach (var (x, y, name) in Landmarks)
        {
            var p = At(Cell(x, y)); Tag(name, p.X, p.Y + (name == "白芦津" ? 27 : 0), Paper);
        }
        foreach (var c in w.Villagers) { DrawCircle(At(c), 3, Ink); DrawCircle(At(c), 2, Jade); }
        DrawCircle(At(w.Hero), 5, Gold); DrawCircle(At(w.Hero), 8, Gold, false, 2);
        int tracked = w.Slot(selected);
        if (tracked >= 0) DrawCircle(At(w.Villagers[tracked]), 7, Colors.White, false, 2);
        Text("白 芦 津", 1037, 151, 37, Gold, -1, true);
        Text("点击舆图俯看任意地点", 1037, 206, 18, Paper);
        Text("金色为行者    青色为乡民", 1037, 242, 16, Dim);
        for (int i = 0; i < Landmarks.Length; i++)
        {
            var loc = Landmarks[i]; Button(loc.Label, 1037 + i % 2 * 178, 277 + i / 2 * 50, 166, () => Pan(Cell(loc.X, loc.Y)));
        }
        Button("返回行者  Home", 1037, 670, 344, HomeView, true, 40);
    }
    void Mini()
    {
        var r = new Rect2(1289, 73, 132, 100);
        if (r.HasPoint(GetLocalMousePosition())) r = new Rect2(1223, 73, 198, 150);
        float factor = r.Size.X / 132;
        Pad(r.Position.X - 4, 69, r.Size.X + 8, r.Size.Y + 8); DrawTextureRect(localMap, r, false);
        Vector2 a = r.Position + camera * (factor / S);
        var size = new Vector2(1440, 840) * factor / (zoom * S);
        DrawRect(new Rect2(a - size / 2, size), new Color("ead7a7b0"), false);
        DrawCircle(r.Position + visual * factor / S, 3.8f, Gold);
        buttons.Add((r, () => { var pos = (GetLocalMousePosition() - r.Position) / factor; Pan(Cell((int)pos.X, (int)pos.Y)); }));
    }
    public override void _Draw()
    {
        if (w == null) return;
        buttons.Clear(); Box(0, 0, 1440, 840, Ink);
        if (realtime) { DrawRealtime(); return; }
        if (bailu) { DrawBailu(); return; }
        if (IsStudy) { DrawStudy(); return; }
        if (map) { Pad(1110, 72, 314, 648); DrawMap(); }
        else if (bird) DrawOverview();
        else
        {
            DrawTown(); if (hideUi && !Modal) return;
            if (life || structure >= 0) DrawLife(); else Mini();
        }
        Box(0, 0, 1440, 56, Panel); Box(0, 55, 1440, 1, Gold);
        Text("大 千 录", 16, 39, 30, Gold, -1, true);
        Text(map ? "现世山舆" : "白芦津", 159, 36, 19, Paper);
        Text($"景和 {w.Stamp}   {w.Clock}", 265, 36, 18, Jade);
        Button(paused ? "继续" : "暂停", 488, 12, 65, () => paused = !paused, true);
        Button(speed + " 倍", 560, 12, 64, CycleSpeed); Button("+1 时", 631, 12, 68, () => Jump(60));
        Button(bird ? "返回 B" : "全域 B", 731, 12, 82, ToggleBird, true); Button(map ? "返回 M" : "现世 M", 820, 12, 82, ToggleMap);
        Button("查人 P", 909, 12, 77, () => OpenInput("查人物"));
        Button("存 F5", 1008, 12, 68, SaveWorld); Button("读 F9", 1083, 12, 68, Restore);
        Button($"种子 {w.Seed} ↻", 1169, 12, 139, () => OpenInput("换种重建"));
        Button("指引 H", 1324, 12, 97, () => help = true);
        Box(0, 783, 1440, 57, Panel); Box(0, 783, 1440, 1, Line);
        Text(w.Hp == 0 ? "陨落 · 观世" : $"气血   {w.Hp} / 10", 19, 818, 17, Red);
        Text($"东仓 {w.Grain} 袋  ·  损 {w.Lost} 袋", 166, 817, 16, Paper);
        Text(w.Route, 355, 817, 16, Jade);
        if (freeCam || follow >= 0) Button("返回行者  Home", 566, 795, 178, HomeView, true);
        else Button("F  跟随" + Jobs[w.People[selected].Job], 566, 795, 178, FollowPerson, true);
        Text("G 倍速   ·   滚轮缩放   ·   V 地标   ·   B 全域", 772, 817, 16, Paper);
        Text($"在世 {w.Alive:N0}    已故 {w.Deaths:N0}", 1210, 817, 15, Dim);
        if (Modal) DrawModal();
        if (notice > 0) Tag(message, 672, 744, Gold);
    }
    void DrawModal()
    {
        buttons.Clear(); Box(0, 0, 1440, 840, new Color("061014a0")); Pad(395, 170, 650, 500);
        Text(help ? "津口行记" : inputMode, 440, 232, 31, Gold, -1, true);
        if (help)
        {
            string[] lines = { "左击人物查看起居与生平，F 跟随，Tab 切换人物，P 按编号查人。", "空格暂停日历，G 切换 1 / 4 / 12 倍，T 推一小时。", "1 / 2 / 3 过一日、一季、一年。随时可用 F5 保存、F9 读档。", "WASD 行走或点地面寻路。滚轮缩放，中键拖图，Home 返回行者。", "B 俯览全镇并定位，M 查现世和异乡人。V 显示地标，F2 隐藏界面。", "右击目标，走近后攻击一次。断桥前先存档，避免无法过河。", "北侧石堤和薄岩全破后水路改道。查 1、2、3 号的起居与生平。", "R 重建世界。手动存档只有一份，重建不会覆盖它。" };
            for (int i = 0; i < lines.Length; i++) Text(lines[i], 440, 287 + 37 * i, 16, Paper);
            Button("返回 H", 660, 604, 133, () => help = false, true);
        }
        else
        {
            Text(inputMode == "换种重建" ? "输入 1–999999。未保存的进度将丢失。" : $"输入 1–{w.People.Count} 查看人物，含已故人物。", 440, 327, 18, Paper);
            Text("退格删除，回车确认", 440, 369, 16, Dim); Box(439, 402, 545, 65, Ink); Text(input + "_", 454, 444, 25, Jade);
            Button("取消 Esc", 440, 553, 147, () => inputMode = ""); Button("确认 Enter", 836, 553, 147, Confirm, true);
        }
    }
}
