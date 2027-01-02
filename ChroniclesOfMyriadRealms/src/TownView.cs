using Godot;
using System;
using System.Linq;
using System.Collections.Generic;
using static World;
public partial class Main
{
    ImageTexture? localMap;
    readonly List<(string Id, int Index, Vector2 Pos, float Height)> decor = new();
    void BuildRegion()
    {
        using var picture = Image.CreateEmpty(W, H, false, Image.Format.Rgb8);
        decor.Clear();
        void Scatter(int x, int y, string id, int index, float size, int j = 0)
        {
            decor.Add((id, index, Mid(Cell(x, y)) + new Vector2(w.Roll(x + y * W, 225) % (2 * j + 1) - j, 15 + w.Roll(x + y * W, 68) % (2 * j + 1) - j), size));
        }
        for (int y = 0; y < H; y++) for (int x = 0; x < W; x++)
        {
            int c = Cell(x, y), n = w.Roll(c, 245); bool water = w.Water(x, y), farm = w.Farm(x, y), street = w.Street(x, y);
            int h = w.Elevation(x, y);
            var color = w.Bridge(x, y) || w.Plank(x, y) ? "e7c690" : water ? "326672" : w.Canal(x, y) ? "6c6955" : farm ? "a6a35d" : street || w.Trail(x, y) ? "ad9d7e" : h >= 2 ? "3d5045" : h > 0 ? "52634a" : "6c794e";
            picture.SetPixel(x, y, new Color(color));
            if (!water && n % 3 != 1 && !Courts.Any(b => b.In(x, y)))
            {
                if (!street && (w.Street(x + 1, y) || w.Street(x - 1, y) || w.Street(x, y + 1) || w.Street(x, y - 1))) Scatter(x, y, "transition", n % 3, 32 + n % 19, 6);
                else if (street && n % 3 == 0 && (!w.Street(x + 1, y) || !w.Street(x - 1, y) || !w.Street(x, y + 1) || !w.Street(x, y - 1))) Scatter(x, y, "transition", 3 + w.Roll(c, 124) % 3, 22 + n % 11, 3);
                else if (w.Trail(x, y)) Scatter(x, y, "transition", 3 + w.Roll(c, 124) % 3, 21 + n % 15, 4);
            }
            if (water)
            {
                if (!w.Bridge(x, y) && Math.Abs(y - 49) > 3 && n % 22 == 0) Scatter(x, y, "forest", w.Roll(c, 121) % 2 == 0 ? 9 : 8, 34 + n % 15);
            }
            else if (!street && !farm && !w.Trail(x, y) && !w.Canal(x, y) && !Courts.Any(b => b.In(x, y)) && !(x >= 63 && x <= 69 && y >= 31))
            {
                if (h >= 1 && x % 4 == 0 && y % 3 == 0 && !(x >= 28 && x <= 47 && y > 4 && y <= 17))
                    Scatter(x, y, "cliffs", (3 - h) * 4 + n % 4, h * 76 + 80 + n % 61, 24);
                else if ((x < 10 || x >= 125 || y < 17 || y >= 84) && n % 5 == 0) Scatter(x, y, "forest", n % 6, 68 + n % 86, 16);
                else if (n % 8 == 0) Scatter(x, y, "forest", new[] { 6, 7, 10, 11 }[w.Roll(c, 124) % 4], 28 + n % 24, 8);
            }
        }
        foreach (var b in Courts)
        {
            for (int i = 0; i < b.Width; i++) for (int j = 0; j < b.Height; j++) picture.SetPixel(b.X + i, b.Y + j, new Color(b.Art == "homes" ? "80644c" : "b2794d"));
            if (b.Art == "homes")
            {
                int f = w.Roll(b.Door);
                if (f % 3 != 0) Scatter(b.X - 1, b.Y + 4, "forest", f % 6, 85 + f % 51);
                else Scatter(b.X - 1, b.Y + 5, "waterside", 6, 71);
                if (f % 5 > 1) Scatter(b.X + 9, b.Y + 7, "forest", 6, 50);
                if (f % 4 != 0) Scatter(b.X + 1, b.Y + 7, "forest", 11, 46);
                Scatter(b.X + 3, b.Y + 7, "transition", f % 3, 27);
                if (f % 4 == 1) Scatter(b.X + 7, b.Y + 7, "waterside", 8, 45);
            }
        }
        foreach (var (x, y, index, h) in new[] { (47, 46, 2, 114), (74, 56, 1, 120), (62, 60, 1, 139), (73, 41, 2, 122), (46, 58, 3, 139), (90, 43, 3, 132), (89, 60, 1, 105), (62, 53, 2, 90), (70, 52, 7, 60), (69, 43, 8, 62), (63, 45, 8, 58), (70, 40, 2, 124), (61, 35, 3, 145), (57, 36, 5, 124), (32, 14, 0, 126), (44, 13, 1, 148), (45, 43, 6, 38), (45, 41, 11, 40), (45, 39, 6, 44) })
            if (!w.Water(x, y)) Scatter(x, y, "forest", index, h);
        for (int n = 0; n < 4; n++) Scatter(47, 40 + n * 2, "waterside", 8 + n % 2, 55);
        foreach (var (x, y, index, height) in new[] { (61, 39, 2, 115), (72, 45, 2, 116), (70, 41, 2, 98), (77, 52, 2, 80), (74, 60, 3, 123), (69, 61, 2, 106), (43, 46, 0, 111), (45, 56, 5, 82), (60, 54, 2, 90), (110, 37, 2, 105) })
            if (!w.Water(x, y)) Scatter(x, y, "forest", index, height);
        foreach (var (x, y, index, height) in new[] { (43, 39, 6, 85), (73, 45, 7, 58), (74, 50, 6, 83), (34, 14, 10, 76), (41, 14, 10, 76), (44, 47, 7, 59), (26, 28, 6, 78), (97, 62, 7, 55), (88, 38, 7, 49), (55, 36, 6, 84), (68, 74, 6, 75), (69, 27, 6, 79) })
            if (!w.Water(x, y)) Scatter(x, y, "waterside", index, height);
        foreach (int y in new[] { 35, 38, 42, 45, 53, 57, 60, 65, 68 })
            if (!w.Diverted) { Scatter(64, y, "forest", y % 3 == 0 ? 9 : 8, 52); Scatter(68, y - 1, "forest", y % 3 == 1 ? 9 : 8, 45); }
        decor.Sort((a, b) => a.Pos.Y.CompareTo(b.Pos.Y));
        localMap?.Dispose(); localMap = ImageTexture.CreateFromImage(picture);
    }
    void StampArt(string id, int index, Vector2 feet, float height, Color? colour = null)
    {
        if (!tex.TryGetValue(id, out var sheet) || !rects.TryGetValue(id, out var rect) || index >= rect.Length) return;
        var a = rect[index]; float width = height * a[2] / a[3];
        DrawTextureRectRegion(sheet, new Rect2(feet.X - width / 2, feet.Y - height, width, height), new Rect2(a[0], a[1], a[2], a[3]), colour ?? Colors.White);
    }
    void Structure(string id, int n, float x, float y, float width, float height)
    {
        if (!tex.TryGetValue(id, out var sheet)) return;
        Rect2 uv = id switch
        {
            "courts" => new(40, 40, 688, 436),
            "shops" => new(34, 17, 700, 460),
            "homes" => new(34, 42, 700, 426),
            "temple" => new(47, 31, 1442, 964),
            "stalls" => new(90, 34, 580, 438),
            _ => new(Vector2.Zero, sheet.GetSize())
        };
        uv.Position += new Vector2((n % 2) * 768, n / 2 * 512);
        float shadeX = height * .14f, shadeY = height * .16f;
        DrawColoredPolygon(new[]{new Vector2(x+4,y+6),new Vector2(x+width-9,y+8),new Vector2(x+width-9+shadeX,y+8+shadeY),
            new Vector2(x+width-9+shadeX,y+height-9+shadeY),new Vector2(x+shadeX+6,y+height-9+shadeY),new Vector2(x+6,y+height-9)},
            new Color("15202d53"));
        DrawTextureRectRegion(sheet, new Rect2(x, y, width, height), uv);
    }
    void TileArt(string id, int x, int y, int unit, int variant = 0)
    {
        int u = x * S, v = y * S;
        if (tex.TryGetValue(id, out var sheet))
        {
            float size = sheet.GetWidth() / (float)unit;
            DrawTextureRectRegion(sheet, new Rect2(u, v, S, S), new Rect2((x % unit) * size, (y % unit) * size, size, size));
        }
        else Sprite(id.Replace("_hd", ""), u, v, S, S, variant);
    }
    static readonly (int dx, int dy)[] offsets = { (-1, 0), (0, -1), (1, 0), (0, 1) };
    Color ActorTint(int i) => (i / 10 % 3) switch { 0 => Colors.White, 1 => new Color("ffe4ca"), _ => new Color("d6ecfd") };
    void DrawBank(int x, int y, int side)
    {
        bool stream = w.Brook(x, y);
        int slice = side % 2 == 0 ? y : x;
        int strip = (stream ? 3 : 0) + (slice / 6) % (stream ? 2 : 3);
        var rc = rects["bankdetail"][strip];
        int frame = slice % 6;
        if (side == 0 || side == 3) frame = 5 - frame;
        var pos = Project(Mid(Cell(x, y)));
        DrawSetTransform(pos, (side - 1) * Mathf.Pi * .5f, new Vector2(zoom, zoom));
        DrawTextureRectRegion(tex["bankdetail"], new Rect2(-18, -26, 36, 19), new Rect2(rc[0] + frame * rc[2] / 6f, rc[1], rc[2] / 6f, rc[3]));
        DrawSetTransform(center - camera * zoom, 0, new Vector2(zoom, zoom));
    }
    void Stalls()
    {
        foreach (var (x, y, index) in new[] { (25, 40, 0), (25, 46, 1), (25, 52, 2), (109, 40, 3), (109, 46, 0), (109, 52, 1), (110, 59, 2), (26, 59, 3) })
            Structure("stalls", index, (x - 1) * S, (y - 1) * S, 4 * S, 3 * S);
    }
    static readonly int[] BridgePosts = [38,134,229,324];
    // Two walkable rows share a narrower painted deck. Only the projected
    // footpoint bends over the ramp, never the navigation cell or gait clock.
    static Vector2 BridgePosition(Vector2 world)
    {
        float x = world.X / S, y = (world.Y + 14) / S;
        if (x <= 61.55f || x >= 71.45f || y <= 50.1f || y >= 52.5f) return world;
        float ramp = Mathf.SmoothStep(61.55f,62.85f,x) * (1-Mathf.SmoothStep(70.15f,71.45f,x));
        float weight = ramp * (1-Mathf.SmoothStep(51.39f,52.5f,y));
        float delta = y-50.1f;
        world.Y -= weight * S * delta*delta / (.30f+delta);
        return world;
    }
    void DrawTown()
    {
        DrawSetTransform(center - camera * zoom, 0, new Vector2(zoom, zoom));
        int minX = Math.Max(0, (int)((camera.X - 720 / zoom) / S) - 1), maxX = Math.Min(W - 1, (int)((camera.X + 720 / zoom) / S) + 1);
        int minY = Math.Max(0, (int)((camera.Y - 420 / zoom) / S) - 1), maxY = Math.Min(H - 1, (int)((camera.Y + 420 / zoom) / S) + 1);
        for (int y = minY; y <= maxY; y++) for (int x = minX; x <= maxX; x++)
        {
            int u = x * S, v = y * S, n = w.Roll(Cell(x, y), 227);
            if (w.Water(x, y))
            {
                TileArt("water_hd", x, y, 17, n % 4);
                bool east = w.Diverted && y == 31 && x < w.Channel || w.Brook(x, y);
                float a1 = (float)((clock * 23 + n % 40) % 32) + 2;
                if (n % 3 == 0) DrawLine(new(u + (east ? a1 : 11), v + (east ? 11 : a1)), new(u + (east ? a1 : 22), v + (east ? 22 : a1)), new Color("cee5e058"), 1.4f);
                if (w.Plank(x, y)) Sprite("dirt", u, v, S, S);
            }
            else if (w.Canal(x, y) || w.Diverted && x >= 64 && x <= 68 && y >= 32)
            {
                TileArt(w.Diverted ? "dirt_hd" : "ditch_hd", x, y, 17, n % 4);
            }
            else if (w.Farm(x, y))
            {
                if (w.Diverted && x < 64) { TileArt("dirt_hd", x, y, 17, n % 4); if (n % 5 == 1) StampArt("forest", 8, new(u + 16, v + 36), 28, new Color("d7a36c")); }
                else if (tex.ContainsKey("field_hd")) TileArt("field_hd", x, y, 10);
                else { TileArt("dirt_hd", x, y, 17, n % 4); StampArt("forest", n % 5 == 0 ? 11 : 6, new(u + 18, v + 39), 36); }
            }
            else if (w.Street(x, y)) TileArt("paving", x, y, 8);
            else if (w.Trail(x, y)) TileArt("dirt_hd", x, y, 17, n % 4);
            else TileArt("grass_hd", x, y, 17, n % 4);
        }
        for (int y = minY; y <= maxY; y++) for (int x = minX; x <= maxX; x++) if (w.Water(x, y))
        {
            for (int i = 0; i < 4; i++)
            {
                int a = x + offsets[i].dx, b = y + offsets[i].dy;
                if (Valid(a, b) && !w.Water(a, b)) DrawBank(x, y, i);
            }
        }
        foreach (var b in Courts) if (b.X + b.Width >= minX && b.X <= maxX && b.Y + b.Height >= minY && b.Y <= maxY)
            Structure(b.Art, b.Index, b.X * S, b.Y * S, b.Width * S, b.Height * S);
        Stalls();
        var brect = rects["waterside"][w.Durability[0] > 0 ? 0 : 1];
        void BridgeSlice(float x, float y, float width, float height)
        {
            DrawTextureRectRegion(tex["waterside"],
                new Rect2((62.2f + 8.6f*x)*S, (47.9f + 4.15f*y)*S, 8.6f*width*S, 4.15f*height*S),
                new Rect2(brect[0]+brect[2]*x, brect[1]+brect[3]*y, brect[2]*width, brect[3]*height));
        }
        // The bridge atlas includes both lamps and rails. Give each foreground
        // slice one depth without repainting a second copy of its soft edges.
        const float lampWidth = .118f, caps = 117f/214, rail = 130f/214;
        if (realtime)
        {
            BridgeSlice(lampWidth,0,1-2*lampWidth,caps);
            // At the cap height only the four posts are in front of the feet.
            // The intervening planks are background, including the entrance.
            float from=0;
            foreach (int left in BridgePosts)
            {
                BridgeSlice(from/399,caps,(left-from)/399,rail-caps);
                from=left+20;
            }
            BridgeSlice(from/399,caps,1-from/399,rail-caps);
        }
        else BridgeSlice(0,0,1,1);
        if (!w.Diverted)
        {
            foreach (int y in new[] { 59, 68 })
            {
                StampArt("waterside", 3, new Vector2(63.85f * S, y * S), 163);
                StampArt("waterside", 2, new Vector2(65.7f * S, y * S + MathF.Sin((float)clock) * 2), 137);
            }
        }
        for (int i = 1; i <= 3; i++)
        {
            var m = Mid(Sites[i]); if (w.Durability[i] == 0)
            {
                if (!w.Water(X(Sites[i]), Y(Sites[i]))) Sprite(i == 3 ? "breach" : "debris", m.X - 18, m.Y - 18, 36, 36);
            }
            else if (i < 3) Sprite(i == 1 ? "levee" : "crag", m.X - 18, m.Y - 18, 36, 36);
        }
        foreach (var (x, y, type, size) in new[]{
            (54,42,3,24),(50,45,3,32),(73,42,2,42),(77,48,2,43),(91,46,2,42),(58,38,3,34),
            (51,59,1,16),(24,54,2,36),(110,49,1,22),(111,49,1,22)
        }) StampArt("wares", type, Mid(Cell(x, y)), size);
        if (w.Minute >= 315 && w.Minute <= 440 || w.Minute >= 660 && w.Minute <= 775 || w.Minute >= 1035 && w.Minute <= 1170)
        {
            foreach (int x in new[] { 33, 37, 40 }) foreach (int y in new[] { 56, 58 })
                StampArt("wares", 0, Mid(Cell(x, y)) + new Vector2(0, 33), 19);
            foreach (var b in Courts) if (b.Art == "homes") StampArt("wares", 0, Mid(Cell(b.X + 5, b.Y + 4)) + new Vector2(-13, 6), 19);
        }
        if (realtime) foreground.Clear();
        foreach (var prop in decor)
        {
            if (prop.Pos.X < (minX - 7) * S || prop.Pos.X > (maxX + 7) * S || prop.Pos.Y < (minY - 1) * S || prop.Pos.Y > (maxY + 10) * S) continue;
            if (prop.Id == "forest" && prop.Index < 6) DrawEllipse(prop.Pos + new Vector2(9, -6), prop.Height * .35f, prop.Height * .09f, new Color("141e263c"));
            if (realtime && prop.Height >= 37)
            {
                foreground.Add(prop);
                continue;
            }
            StampArt(prop.Id, prop.Index, prop.Pos, prop.Height);
        }
        foreach (var b in Courts)
        {
            var p = Mid(b.Door);
            if (realtime)
            {
                if (b.Art == "homes") foreground.Add(("waterside", 4, p + new Vector2(-81,28),57));
                else
                {
                    foreground.Add(("waterside",5,p+new Vector2(-89,26),61));
                    foreground.Add(("waterside",5,p+new Vector2(46,26),61));
                }
                continue;
            }
            if (b.Art == "homes") StampArt("waterside", 4, p + new Vector2(-81, 28), 57);
            else { StampArt("waterside", 5, p + new Vector2(-89, 26), 61); StampArt("waterside", 5, p + new Vector2(46, 26), 61); }
        }
        void Landmark(int x, int y, int index, int height)
        {
            if (!tex.TryGetValue("landmarks", out var t)) return;
            Rect2 uv = new Rect2[] { new(54, 18, 671, 496), new(834, 13, 652, 500), new(96, 605, 609, 377), new(926, 526, 454, 485) }[index];
            float width = height * uv.Size.X / uv.Size.Y;
            var rect = new Rect2((x + .5f) * S - width / 2, (y + 1) * S - height, width, height);
            bool under = rect.HasPoint(visual) || (follow >= 0 && rect.HasPoint(Citizen(follow)));
            DrawTextureRectRegion(t, rect, uv, under ? new Color(1, 1, 1, .41f) : Colors.White);
        }
        Landmark(37, 18, 0, 122); Landmark(31, 85, 0, 144); Landmark(92, 28, 1, 118);
        Landmark(91, 51, 2, 80); Landmark(24, 37, 2, 75); Landmark(70, 57, 3, 125);
        Landmark(19, 64, 2, 88); Landmark(21, 89, 3, 154); Landmark(58, 87, 1, 127);

        foreach (int c in path) DrawCircle(Mid(c), 2, Gold);
        if (!bailu && study == null && !hideUi && !bird && Tile(GetLocalMousePosition()) is int hover && hover >= 0) DrawRect(new Rect2(Mid(hover) - new Vector2(17, 17), new(34, 34)), new Color("ffe8ac70"), false);
        if (realtime)
        {
            depthOrder.Clear();
            depthOrder.Add((BridgePosition(visual).Y+14,Local));
            for (int i=0;i<Local;i++) depthOrder.Add((BridgePosition(Citizen(i)).Y+14,i));
            for (int i=0;i<foreground.Count;i++) depthOrder.Add((foreground[i].Pos.Y,-1-i));
            depthOrder.Add((51.05f*S,Local+1));
            depthOrder.Add((BridgeLampDepth,Local+2));
            depthOrder.Sort();
        }
        for (int slot = 0; slot < (realtime ? depthOrder.Count : Local); slot++)
        {
            int i = realtime ? depthOrder[slot].Slot : slot;
            if (i == Local) { DrawRigActor(); continue; }
            if (i == Local+1)
            {
                foreach (int left in BridgePosts) BridgeSlice(left/399f,caps,20f/399,rail-caps);
                BridgeSlice(0,rail,1,1-rail);
                continue;
            }
            if (i == Local+2)
            {
                BridgeSlice(0,0,lampWidth,caps);
                BridgeSlice(1-lampWidth,0,lampWidth,caps);
                continue;
            }
            if (i < 0)
            {
                var prop=foreground[-1-i];
                float obscure = prop.Id == "forest" && prop.Index < 6 && prop.Pos.Y>visual.Y+14 ?
                    1-Mathf.SmoothStep(0,prop.Height*.46f,(prop.Pos-new Vector2(0,prop.Height*.48f)-visual+new Vector2(0,14)).Length()) : 0;
                StampArt(prop.Id, prop.Index, prop.Pos, prop.Height, new Color(1,1,1,1-.57f*obscure));
                continue;
            }
            var s = w.Locals[i]; var p = Citizen(i); bool moving = w.Now < s.Arrive && !s.Blocked, active = !moving && !s.Blocked;
            if (realtime) p=BridgePosition(p);
            if (p.X < (minX - 1) * S || p.X > (maxX + 1) * S || p.Y < (minY - 1) * S || p.Y > (maxY + 2) * S) continue;
            if (i == follow || life && selected == s.Person) DrawEllipse(p + new Vector2(0, 10), 19, 8, Jade, false, 1.7f);
            DrawEllipse(p + new Vector2(0, 10), 13, 5, new Color("160c0580"));
            bool sleep = active && s.Phase == 7;
            int role = w.People[s.Person].Job;
            bool eating = active && s.Phase is 0 or 2 or 5;
            bool working = active && s.Phase is 1 or 4;
            string jobArt = role < 5 ? "folk_a" : "folk_b";
            string verticalArt = role < 5 ? "folk_ns_a" : "folk_ns_b";
            bool vertical = moving && (s.Face is 0 or 2) && rects.ContainsKey(verticalArt);
            if (vertical) jobArt = verticalArt;
            if ((sleep || eating) && rects.ContainsKey("folk_rest"))
            {
                StampArt("folk_rest", role * 2 + (sleep ? 1 : 0), p + new Vector2(sleep ? (i % 16 < 8 ? 4 : -4) : 0, sleep ? 36 : 14), sleep ? 65 : 53, ActorTint(i));
            }
            else if ((moving || working) && rects.ContainsKey(jobArt))
            {
                double cadence = working ? 1.6 + (i / 10 % 5) * .27 : 6;
                int idx = (role % 5) * 4 + (working || vertical && s.Face == 2 ? 2 : 0) + ((int)(clock * cadence + i * .427) % 2);
                bool mirror = moving && s.Face == 3;
                if (mirror) DrawSetTransform(Project(p), 0, new Vector2(-zoom, zoom));
                StampArt(jobArt, idx, (mirror ? Vector2.Zero : p) + new Vector2(0, 14), 60, ActorTint(i));
                if (mirror) DrawSetTransform(center - camera * zoom, 0, new Vector2(zoom, zoom));
            }
            else if (sleep)
            {
                StampArt("folk", role, p + new Vector2(0, 32), 53, new Color("e4dad2"));
                Box(p.X - 21, p.Y + 1, 42, 34, new Color("665d4af6"));
                Box(p.X - 22, p.Y - 1, 44, 5, new Color("e2d2b9"));
            }
            else
            {
                float bob = (float)(Math.Sin(clock * (working ? 4 : 13) + i) * (working ? 1.4 : moving ? 2 : 0));
                float lean = working && role is 2 or 4 or 8 ? (float)Math.Sin(clock * 5 + i) * .085f : 0;
                if (lean != 0) DrawSetTransform(Project(p), lean, new Vector2(zoom, zoom));
                Color tint = ActorTint(i);
                StampArt("folk", role, (lean != 0 ? Vector2.Zero : p) + new Vector2(0, 14 + bob), 59 + (i % 3 - 1) * 2, tint);
                if (lean != 0) DrawSetTransform(center - camera * zoom, 0, new Vector2(zoom, zoom));
                if (working && role == 4)
                {
                    for (int k = 0; k < 3; k++) { float a = (float)((clock * 2 + k * .33 + i) % 1); DrawCircle(p + new Vector2(-9 + 8 * k, -14 - 14 * a), 1.5f, new Color(1, .72f, .15f, 1 - a)); }
                }
            }
        }
        for (int t = 4; t < Sites.Length; t++) if (w.Durability[t] > 0)
        {
            var m = Mid(Sites[t]); DrawEllipse(m + new Vector2(0, 10), 15, 6, Red, false, 1.7f);
            StampArt("folk", 12 + t % 2, m + new Vector2(0, 13), 61, flash > 0 && attack == t ? Red : Colors.White);
        }
        if (!realtime && study != null) DrawStudyActor();
        else if (!realtime && w.Hp > 0)
        {
            DrawEllipse(visual + new Vector2(0, 11), 16, 6, new Color("160c0580"));
            DrawEllipse(visual + new Vector2(0, 11), 18, 7, Gold, false, 1.8f);
            int pose = flash > 0 ? 3 : walk > 0 ? new[] { 0, 1, 0, 2 }[(int)(clock * 13) % 4] : 0;
            if (bailu) DrawBailuActor();
            else StampArt("hero_hd", face * 4 + pose, visual + new Vector2(0, 14), 64);
        }
        if (flash > 0 && attack >= 0) DrawArc(Mid(Sites[attack]), (float)(21 + 38 * flash), .3f, 4.4f, 20, Gold, 3);
        DrawSetTransform(Vector2.Zero);
        Color tintSeason = w.Season switch { 1 => new Color("ffcf560a"), 2 => new Color("e999331c"), 3 => new Color("b8dcff2b"), _ => Colors.Transparent };
        if (realtime) { DrawAir(tintSeason); return; }
        Box(0, 56, 1440, 727, tintSeason);
        float dark = Math.Clamp(Math.Max(380 - w.Minute, w.Minute - 1040) / 180f, 0, 1);
        if (dark > 0)
        {
            Box(0, 0, 1440, 840, new Color(.03f, .08f, .20f, dark * .49f));
            foreach (var b in Courts)
            {
                var p = Project(Mid(b.Door) - new Vector2(70, 11));
                if (p.X < -450 || p.X > 1920 || p.Y < -160 || p.Y > 1310) continue;
                for (int r = 88; r > 4; r -= 4) DrawCircle(p, r * zoom, new Color(1, .68f, .24f, .022f * dark));
                if (b.Art == "homes")
                {
                    var glow = Project(Mid(Cell(b.X + 5, b.Y + 3)));
                    for (int r = 88; r > 4; r -= 4) DrawCircle(glow, r * zoom, new Color(1, .68f, .24f, .012f * dark));
                }
            }
        }
        if (hideUi || study != null || bailu) return;
        int at = TargetAt(Tile(GetLocalMousePosition()));
        for (int i = 0; i < Sites.Length; i++) if ((showLabels || i == at || i == structure) && w.Durability[i] > 0)
        {
            var p = Project(Mid(Sites[i])); Tag($"{Targets[i]}  {w.Durability[i]}", p.X, p.Y - ((i >= 4 ? 58 : 32) * zoom), i >= 4 ? Red : Gold);
        }
        if (showLabels) foreach (var b in Courts)
        {
            var p = Project(Mid(b.Door)); Tag(b.Name, p.X, p.Y + 17, Paper);
        }
        for (int i = 0; i < Local; i++)
        {
            var p = Project(Citizen(i)); var d = (GetLocalMousePosition() - p) / zoom;
            if ((Math.Abs(d.X) < 17 && d.Y >= -46 && d.Y < 15) || i == follow || life && w.Locals[i].Person == selected)
                Tag(w.People[w.Locals[i].Person].Name + " · " + w.Activity(w.Locals[i]), p.X, p.Y - 58 * zoom, Jade);
        }
    }
}
