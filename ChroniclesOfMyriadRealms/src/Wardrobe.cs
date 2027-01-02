using System;
using System.IO;
using Godot;

public partial class Main
{
    static readonly string[] RowLabels = ["容貌", "发式", "衣袍", "腰饰"];
    static readonly string[] RowKeys = ["X", "H", "R / Y", "V / B"];
    string lookMessage = "";
    ulong lookUntil;
    string LookPath => ProjectSettings.GlobalizePath("user://d57-look-v2.json");
    string LegacyLookPath => ProjectSettings.GlobalizePath("user://d57-look.json");

    void VisitLook(int action)
    {
        try
        {
            if (action == 0) { look.Remember(LookPath); lookMessage = "已记下此套衣冠"; }
            if (action == 1) { Wear(HumanLook.Recall(LookPath, LegacyLookPath)); lookMessage = "已取回所记衣冠"; }
            if (action == 2) { Wear(HumanLook.Default); lookMessage = "已换回初始衣冠，所记搭配仍保留"; }
        }
        catch (FileNotFoundException) { lookMessage = "尚未记下衣冠"; }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException or System.Text.Json.JsonException or InvalidDataException)
        {
            lookMessage = action == 0 ? "未能记下衣冠，请检查写入权限" : "无法读取所记衣冠，保留当前搭配";
        }
        lookUntil = Time.GetTicksMsec() + 3000;
    }

    void DrawWardrobe()
    {
        const int x = 886;
        Pad(x, 84, 530, 674);
        Text("衣 冠", x + 28, 131, 30, Gold, -1, true);
        Text("白芦津  /  行装", x + 146, 129, 16, Dim);
        Button("收起  F", 1290, 103, 99, ToggleWardrobe);
        Box(912, 150, 480, 1, Line);
        Text("造型", 914, 179, 16, Jade);
        Text("任意搭配，动作不中断", 1202, 179, 15, Dim);
        for (int r = 0; r < HumanLook.Slots.Length; r++)
        {
            int row = r;
            int cy = 220 + 60 * r;
            Text(RowLabels[r], 914, cy, 17, Paper);
            Text(RowKeys[r], 914, cy + 17, 13, Dim);
            var entries = HumanLook.Slots[r];
            int gap = 402 / entries.Length;
            for (int j = 0; j < entries.Length; j++)
            {
                int col = j, bx = 998 + gap * j;
                var item = entries[j];
                bool active = item.Id == look.Id(row);
                Button(item.Label, bx, cy - 19, gap - 10, () => Wear(look.WithPart(row, col)), active, 38);
                if (active) Box(bx + 1, cy - 17, 3, 34, Gold);
                if (row == 2) DrawCircle(new Vector2(bx + 20, cy), 5, j switch { 0 => Paper, 1 => new Color("57a8a2"), _ => new Color("b87f9d") });
            }
        }
        Box(912, 436, 480, 1, Line);
        Text("随动", 914, 468, 17, Jade);
        Text(inertia ? "分项开关与幅度独立，关闭仍记住幅度" : "总开关已关闭，分项选择保留", 1045, 468, 15, Dim);
        void Toggle(int c, string label, bool active, Action select)
        {
            int bx = 986 + 134 * c;
            Button(label, bx, 484, 122, select, active, 34);
            for (int i = 0; i < 3; i++)
            {
                int level = i;
                Button(level switch { 0 => "轻", 1 => "标准", _ => "明显" }, bx + 42 * i, 529, 38,
                    () => Wear(look.WithLevel(c, level)), look.Level(c) == level, 32);
            }
        }
        Toggle(0, "发梢  U", hairSwing, () => Wear(look with { HairSwing = !hairSwing }));
        Toggle(1, "衣摆  J", robeSwing, () => Wear(look with { RobeSwing = !robeSwing }));
        Toggle(2, "腰饰  K", charmSwing, () => Wear(look with { CharmSwing = !charmSwing }));
        Text("开关", 914, 507, 16, Paper);
        Text("幅度", 914, 551, 16, Paper);
        Button(inertia ? "随动已开  I" : "随动已关  I", 914, 579, 159, () => Wear(look with { Motion = !inertia }), inertia);
        Button("左转  Q", 1091, 579, 139, () => TurnRig(-1));
        Button("右转  E", 1248, 579, 139, () => TurnRig(1));
        Box(912, 624, 480, 1, Line);
        Text("常用衣冠", 914, 648, 17, Jade);
        Text("本机仅记一套，启动时使用初始造型", 1118, 648, 15, Dim);
        Button("记下", 980, 658, 126, () => VisitLook(0), false, 40);
        Button("取回", 1118, 658, 126, () => VisitLook(1), false, 40);
        Button("初始", 1256, 658, 126, () => VisitLook(2), false, 40);
        bool flash = Time.GetTicksMsec() < lookUntil;
        Text(flash ? lookMessage : "记下会替换上一套，与旅途存档分开。", 914, 733, 15, flash ? Gold : Dim);
    }
}

