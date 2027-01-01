using System;
using static World;

// Atlas coordinates are in half-resolution pixels. Settlements are bound by
// index to World.Towns. Only these mainland sites participate in migration.
public sealed class Atlas
{
    public const int Width = 540, Height = 324;
    public readonly int[] Heightmap = new int[Width * Height];
    public readonly (int X, int Y)[] Town = new (int, int)[16];
    public readonly (int X, int Y)[] Sect;
    public readonly int[] Lodes;
    public readonly int Seed;
    public static readonly string[] Sects = { "天剑宗", "归衡宫", "青囊谷", "渡尘寺", "千机门", "听潮宗" };
    public int Horizontal(int x) => 155 + (int)(12 * Math.Sin(x * .024 + Seed) + 5 * Math.Cos(x * .057));
    public int Vertical(int n, int y) => Lodes[n] + (int)(7 * Math.Sin(y * .046 + Seed + n));
    public int RiverX(int n, int y) => ((Town[4 + n].X + Town[8 + n].X) / 2) + (int)(6 * Math.Sin(.06 * y + Seed + n) + 3 * Math.Cos(.124 * y));
    double Noise(int x, int y, int s)
    {
        int ix = x / s, iy = y / s;
        double t = (x % s) / (double)s, u = (y % s) / (double)s;
        t = t * t * (3 - 2 * t); u = u * u * (3 - 2 * u);
        double V(int a, int b) => Hash(Seed, a + b * 1000, s) % 2000 * .001 - 1;
        return (V(ix, iy) * (1 - t) + V(ix + 1, iy) * t) * (1 - u) + (V(ix, iy + 1) * (1 - t) + V(ix + 1, iy + 1) * t) * u;
    }
    public Atlas(int seed)
    {
        Seed = seed;
        int count = 2 + seed % 2;
        Lodes = new int[count]; Sect = new (int, int)[count + 3];
        for (int j = 0; j < count; j++)
        {
            Lodes[j] = (count == 2 ? 202 : 167) + j * (count == 2 ? 137 : 104) + Hash(seed, j, 14) % 23 - 11;
            int xx = Lodes[j], yy = Horizontal(xx);
            for (int r = 0; r < 4; r++) { xx = Vertical(j, yy); yy = Horizontal(xx); }
            Sect[j] = (xx, yy);
        }
        for (int j = count; j < count + 3; j++)
        {
            int n = (j - count) % count, y = j == count + 1 ? 222 : 93;
            if (j == count + 2) { n = count - 1; y = count == 3 ? 91 : 177 + 28; }
            if (count == 2 && j == count + 1) n = 0;
            Sect[j] = (Vertical(n, y), y);
        }
        for (int i = 0; i < 16; i++)
        {
            int col = i % 4, row = i / 4;
            int x = 148 + col * 80 + Hash(seed, i, 56) % 31 - 15;
            int y = 76 + row * 54 + Hash(seed, i, 57) % 21 - 10;
            if (row == 0 || row == 3) x += (col < 2 ? 28 : -28);
            Town[i] = (x, y);
        }
        for (int i = 0; i < 16; i++)
        {
            int x = Town[i].X, y = Town[i].Y;
            for (int a = 0; a < 4; a++)
                foreach (var s in Sect)
                    if (Math.Abs(x - s.X) < 25 && Math.Abs(y - s.Y) < 16)
                        y = s.Y + (y < s.Y ? -17 : 17);
            for (int tries = 0; tries < 1200; tries++)
            {
                bool ok = true;
                for (int j = 0; j < i; j++) if (Math.Abs(Town[j].X - x) < 36 && Math.Abs(Town[j].Y - y) < 25) ok = false;
                foreach (var s in Sect) if (Math.Abs(x - s.X) < 34 && Math.Abs(y - s.Y) < 25) ok = false;
                if (ok) break;
                x = 126 + Hash(seed, i + 18, tries) % 292; y = 67 + Hash(seed, i + 217, tries) % 188;
            }
            Town[i] = (x, y);
        }
        for (int y = 0; y < Height; y++) for (int x = 0; x < Width; x++)
        {
            double v = Noise(x, y, 25) * .55 + Noise(x, y, 12) * .28 + Noise(x, y, 6) * .13 + Noise(x, y, 3) * .09;
            double Ellipse(double mx, double my, double sx, double sy) => 1 - Math.Pow((x - mx) / sx, 2) - Math.Pow((y - my) / sy, 2);
            double main = Ellipse(270, 162, 177, 112);
            foreach (var t in Town) if (Math.Abs(t.X - x) < 30 && Math.Abs(t.Y - y) < 24)
                main = Math.Max(main, Ellipse(t.X, t.Y, 30, 24) * .6);
            double land = Math.Max(main, Math.Max(Math.Max(Ellipse(7, 160, 62, 119), Ellipse(257, -14, 224, 53)), Math.Max(Ellipse(540, 162, 70, 140), Ellipse(270, 330, 126, 25))));
            double coast = land + v * .48;
            int h = coast <= 0 ? (int)(coast * 60) - 1 : (int)Math.Clamp(coast * 130 + v * 120, 1, 255);
            if (y >= 46 && y < 52) h = Math.Min(h, -2);
            Heightmap[x + y * Width] = h;
        }
        for (int i = 0; i < 4; i++)
        {
            int start = i == 0 ? Town[0].Y - 16 : 118 + i * 7;
            for (int y = start; y < Height; y++)
            {
                int x = RiverX(i, y);
                if (i == 0) x = Town[0].X + 8 + (int)(4 * Math.Sin(.09 * y + Seed) + 4 * Math.Cos(.07 * y));
                int p = x + y * Width;
                if (Heightmap[p] <= 0) break;
                Heightmap[p] = 0; Heightmap[p + 1] = 0; if (y > 186) Heightmap[p + 2] = 0;
            }
        }
        foreach (var site in Town) Heightmap[site.X + site.Y * Width] = 72;
        foreach (var site in Sect) Heightmap[site.X + site.Y * Width] = 160;
    }
}

