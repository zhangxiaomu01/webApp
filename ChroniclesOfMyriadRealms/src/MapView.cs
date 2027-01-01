using Godot;
using System;
using System.Linq;
using static World;

public partial class Main
{
    Atlas atlas = null!;
    ImageTexture? terrain;
    int residentOffset;
    Vector2 Pt((int X, int Y) p) => new(OX + p.X * 2, OY + p.Y * 2);
    void BuildMap()
    {
        atlas = new Atlas(w.Seed);
        using var picture = Image.CreateEmpty(Atlas.Width, Atlas.Height, false, Image.Format.Rgb8);
        Color[] palette = { new("204455"), new("285562"), new("336b74"), new("4a898b"), new("c1b37c"), new("849962"), new("708657"), new("4b745d"), new("44675a"), new("526454"), new("696d5f"), new("95917e"), new("cdc3a1") };
        for (int y = 0; y < Atlas.Height; y++) for (int x = 0; x < Atlas.Width; x++)
        {
            int k = x + y * Atlas.Width, h = atlas.Heightmap[k];
            int level = h <= 0 ? Math.Clamp(3 + h / 10, 0, 3) : h < 16 ? 4 : Math.Min(12, 5 + h / 26);
            if (y < 45 && h > 0) level = 11;
            float shade = (w.Roll(k, 908) % 20 - 10) * .004f;
            if (h > 0 && x > 0 && y > 0) shade += Math.Clamp((h - atlas.Heightmap[k - 541]) * .013f, -.32f, .3f);
            picture.SetPixel(x, y, h == 0 ? new Color("73b5b6") : palette[level] * (1 + shade));
        }
        terrain?.Dispose(); terrain = ImageTexture.CreateFromImage(picture);
    }
    void ClickMap(Vector2 mouse)
    {
        for (int i = 0; i < 16; i++)
        {
            Vector2 delta = mouse - Pt(atlas.Town[i]);
            if (Math.Abs(delta.X) < 34 && delta.Y >= -18 && delta.Y <= 33) { town = i; residentOffset = 0; return; }
        }
    }
    void DrawMap()
    {
        DrawTextureRect(terrain, new Rect2(OX, OY, 1080, 648), false);
        Color vein = new("f3ce7aac");
        Vector2[] course = new Vector2[540];
        for (int x = 0; x < 540; x++) course[x] = Pt((x, atlas.Horizontal(x)));
        DrawPolyline(course, vein, 2, true);
        foreach (int i in Enumerable.Range(0, w.Veins))
        {
            Vector2[] v = new Vector2[324];
            for (int y = 0; y < 324; y++) v[y] = Pt((atlas.Vertical(i, y), y));
            DrawPolyline(v, vein, 2, true);
        }
        void Region(string text, float x, float y)
        {
            Text(text, x + 1, y + 2, 22, Ink, -1, true); Text(text, x, y, 22, Paper, -1, true);
        }
        Region("北  境", 518, 118); Region("寂 海 · 隔 绝", 490, 173);
        Region("灵 山", 44, 340); Region("苦 海", 139, 455); Region("十万大山", 990, 376);
        Region("毒 瘴", 909, 277); Region("虚 无 之 海", 490, 661); Region("精 怪 群 岛", 495, 710);
        for (int i = 0; i < 16; i++)
        {
            var m = Pt(atlas.Town[i]); if (i == town) DrawCircle(m, 19, Gold, false, 2);
            Sprite("town", m.X - 12, m.Y - 12, 24, 24);
            Tag(Towns[i], m.X, m.Y + 29, i == town ? Gold : Paper);
        }
        for (int i = 0; i < atlas.Sect.Length; i++)
        {
            var m = Pt(atlas.Sect[i]); Sprite("sect", m.X - 12, m.Y - 12, 24, 24);
            Tag(Atlas.Sects[w.Veins == 2 && i > 0 ? i + 1 : i], m.X, m.Y + 29, Gold);
        }
        var ids = w.People.Where(p => p.Home == town && p.AgeAtDeath < 0).ToArray();
        if (residentOffset >= ids.Length) residentOffset = 0;
        Text("中 州  ·  " + Towns[town], 1129, 122, 26, Gold, -1, true);
        Text($"在籍 {ids.Length} 人    有灵根 {ids.Count(p => p.Root != 0)} 人", 1129, 163, 17, Jade);
        Text("点击城镇查阅当地人物", 1129, 203, 16, Dim);
        for (int i = 0; i < Math.Min(7, ids.Length - residentOffset); i++)
        {
            var p = ids[residentOffset + i];
            Button($"{p.Name}     {w.Age(p)} 岁     {(w.Age(p) < 16 ? "孩童" : Jobs[p.Job])}", 1129, 230 + i * 42, 276, () => { Who(p.Id); map = false; });
        }
        Button("上一页", 1129, 534, 130, () => residentOffset = Math.Max(0, residentOffset - 7)); Button("下一页", 1271, 534, 134, () => { if (residentOffset + 7 < ids.Length) residentOffset += 7; });
        Text($"灵脉  一横{(w.Veins == 2 ? "二" : "三")}纵   ·   {atlas.Sect.Length} 座大宗", 1129, 614, 17, Gold);
        Text("寂海隔北境，外域不可通行。", 1129, 652, 16, Dim);
        Text("此图查人，近景仅开放白芦津。", 1129, 684, 16, Dim);
    }
}
