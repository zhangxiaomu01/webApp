using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.Json.Serialization;

public readonly record struct Courtyard(string Art, int Index, int X, int Y, int Width, int Height, string Name)
{
    public int Door => World.Cell(X + Width / 2, Y + Height - 1);
    public bool In(int x, int y) => x >= X && x < X + Width && y >= Y && y < Y + Height;
}

public sealed partial class World
{
    public static readonly int[] Sites = { Cell(66, 49), Cell(69, 31), Cell(71, 31), Cell(77, 45), Cell(44, 51), Cell(97, 63), Cell(28, 13) };
    public static readonly int[] Max = { 3, 3, 2, 2, 3, 3, 3 };
    public static readonly string[] Targets = { "镇桥", "石堤", "薄岩", "仓墙", "山贼", "山贼", "山贼" };
    public static readonly List<Courtyard> Courts = Layout();
    static List<Courtyard> Layout()
    {
        List<Courtyard> all = new(){
            new("courts",0,49,39,12,8,"济仁丹房"),
            new("courts",1,77,39,12,8,"东滩粮仓"),
            new("courts",2,49,53,12,8,"听雨客舍"),
            new("courts",3,77,53,12,8,"问剑堂"),
            new("shops",0,31,39,12,8,"炉火坊"),
            new("shops",1,93,39,12,8,"云锦庄"),
            new("shops",2,93,53,12,8,"木作坊"),
            new("shops",3,31,53,12,8,"醉春楼"),
            new("temple",0,31,5,14,9,"栖霞观")
        };
        string[] lanes = { "松风里", "竹溪坊", "杏子巷", "枕霞巷" };
        for (int row = 0; row < 4; row++) for (int j = 0; j < 8; j++)
        {
            int x = (j < 4 ? 12 : 77) + (j % 4) * 13;
            int y = new[] { 19, 29, 65, 75 }[row] + (j % 2 == 0 ? 1 : 0);
            all.Add(new("homes", (row * 3 + j * 3 + j / 3) % 4, x, y, 10, 7, lanes[row] + (j + 1) + "号"));
        }
        return all;
    }
    public static readonly (int X, int Y, string Label)[] Landmarks = {
        (66,49,"白芦津"),(38,13,"栖霞观"),(15,49,"西郊梯田"),(108,49,"东市"),(27,49,"西市"),(57,47,"丹房"),
        (86,47,"粮仓"),(54,61,"客舍"),(83,61,"问剑堂"),(69,31,"分水堤"),(63,66,"南埠头"),
        (32,28,"松风里"),(103,73,"枕霞巷"),(21,90,"青竹溪"),(103,10,"雁回峰")
    };
    public static bool Valid(int x, int y) => x >= 0 && x < W && y >= 0 && y < H;
    public bool River(int x, int y)
    {
        int d = y < 28 ? 28 - y : y > 68 ? y - 68 : 0;
        int drift = (int)(Math.Sin(d * .13 + Seed) * d * .23);
        return x >= 64 + drift && x <= 68 + drift && (!Diverted || y <= 31);
    }
    public bool Canal(int x, int y) => (y == 31 && x >= 69 && x <= Channel) || (y > 31 && x == Channel);
    public bool Brook(int x, int y)
    {
        int top = 89 + (int)(2 * Math.Sin(x * .23 + Seed) + 2 * Math.Sin(x * .08));
        return x <= 67 && y >= top && y <= top + 1;
    }
    public bool Water(int x, int y) => River(x, y) || Diverted && Canal(x, y) || Brook(x, y);
    public bool Bridge(int x, int y) => Durability[0] > 0 && y >= 49 && y <= 50 && x >= 63 && x <= 69;
    public bool Plank(int x, int y) => x >= 30 && x <= 31 && Brook(x, y);
    public bool Farm(int x, int y) => y >= 39 && y <= 61 && (x >= 9 && x <= 22 || x >= 114 && x <= 123) && y != 49 && y != 50 && x != 16 && x != 120;
    public bool Street(int x, int y)
    {
        if (x >= 47 && x <= 90 && y >= 37 && y <= 62) return true;
        if (x >= 24 && x <= 111 && y >= 38 && y <= 61) return true;
        if (x >= 11 && x <= 126 && y >= 17 && y <= 83)
        {
            int u = (x < 65 ? x - 12 : x - 77);
            return y >= 47 && y <= 52 || y >= 27 && y <= 28 || y >= 36 && y <= 37 || y >= 62 && y <= 64 || y >= 72 && y <= 74 || y >= 82 && y <= 83 ||
                  u >= 0 && u % 13 >= 10 || x >= 61 && x <= 70;
        }
        return false;
    }
    public bool Trail(int x, int y) =>
        (Math.Abs(x - 37 - (int)(Math.Sin(.27 * y) * 2)) <= 1 && y >= 11 && y < 24) ||
        (x >= 29 && x <= 32 && y >= 78 && y <= 97) ||
        (Math.Abs(y - 49 - (int)(Math.Sin(.25 * x) * 2)) <= 1 && (x < 27 || x > 108)) ||
        (x >= 68 && x <= 72 && y <= 37);
    public int Elevation(int x, int y)
    {
        if (y >= 17 && y < 85 && x >= 8 && x < 126 || Trail(x, y) || Water(x, y)) return 0;
        if (y < 17 && x >= 29 && x <= 47 && y >= 4) return 1;
        double rise = Math.Max(Math.Max(15 - y, y - 87), Math.Max(6 - x, x - 126));
        return Math.Clamp((int)((rise + 3 * Math.Sin(.21 * x + Seed) + Math.Cos(.21 * y) * 2) / 4), 0, 3);
    }

    // Tile occupancy and paths are derived caches. A breach invalidates everything
    // affected by a route, but a swing that merely reduces HP never moves anyone.
    bool[]? passable;
    int[] parent = new int[W * H], frontier = new int[W * H];
    readonly Dictionary<(int, int), int[]> routes = new();
    public bool Walk(int c)
    {
        if ((uint)c >= W * H) return false;
        if (passable == null) Rebuild();
        return passable![c];
    }
    void Rebuild()
    {
        passable = new bool[W * H];
        for (int c = 0; c < W * H; c++)
        {
            int x = X(c), y = Y(c);
            passable[c] = (!Water(x, y) || Bridge(x, y) || Plank(x, y)) && Elevation(x, y) < 3;
        }
        foreach (var b in Courts) for (int y = 0; y < b.Height; y++) for (int x = 0; x < b.Width; x++)
        {
            int c = Cell(b.X + x, b.Y + y);
            bool door = y == b.Height - 1 && (x == b.Width / 2 - 1 || x == b.Width / 2);
            bool furniture = b.Art switch
            {
                "homes" => y == 1 || (x == 4 || x == 5) && y == 4,
                "courts" when b.Index == 0 => y <= 2 || x >= 2 && x <= 3 && y >= 4 && y <= 5 || x >= 5 && x <= 8 && y == 4 || x >= 7 && x <= 9 && y == 6,
                "courts" when b.Index == 1 => y <= 2 || x >= 2 && x <= 4 && y >= 4 && y <= 5 || x >= 7 && x <= 9 && y >= 4 && y <= 5,
                "courts" when b.Index == 2 => y <= 2 || x == 8 && y != 4,
                "courts" => y <= 2,
                "shops" when b.Index == 0 => y <= 2 || x == 6 && y == 4,
                "shops" when b.Index == 3 => y <= 2 || (x == 2 || x == 6 || x == 9) && (y == 3 || y == 5),
                "shops" => y <= 2,
                _ => y <= 2
            };
            passable[c] = door || x > 0 && x < b.Width - 1 && y > 0 && y < b.Height - 1 && !furniture;
        }
        for (int t = 1; t <= 3; t++) passable[Sites[t]] = Durability[t] <= 0 && !Water(X(Sites[t]), Y(Sites[t]));
        routes.Clear();
    }
    public bool Adjacent(int c, int t)
    {
        if (t == 0) return Math.Abs(X(c) - 66) <= 3 && Y(c) >= 48 && Y(c) <= 51;
        return Math.Abs(X(c) - X(Sites[t])) + Math.Abs(Y(c) - Y(Sites[t])) <= 1;
    }
    int[]? ComputePath(int from, int goal, int t = -1)
    {
        if (t < 0 && routes.TryGetValue((from, goal), out var found)) return found.Length == 0 && from != goal ? null : found;
        if (!Walk(from) || t < 0 && !Walk(goal)) return null;
        Array.Fill(parent, -1);
        parent[from] = from; frontier[0] = from; int start = 0, end = 1;
        void Push(int n, int c)
        {
            if (parent[n] >= 0 || !passable![n]) return;
            parent[n] = c; frontier[end++] = n;
        }
        while (start < end)
        {
            int c = frontier[start++];
            if (t < 0 ? c == goal : Adjacent(c, t))
            {
                int steps = 0;
                for (int k = c; k != from; k = parent[k]) steps++;
                int[] result = new int[steps];
                for (int k = c; k != from; k = parent[k]) result[--steps] = k;
                if (t < 0) routes[(from, goal)] = result;
                return result;
            }
            if (X(c) > 0) Push(c - 1, c);
            if (X(c) < W - 1) Push(c + 1, c);
            if (c >= W) Push(c - W, c);
            if (c < W * (H - 1)) Push(c + W, c);
        }
        if (t < 0) routes[(from, goal)] = Array.Empty<int>();
        return null;
    }
    public bool Find(int goal, int target, out Queue<int> path)
    {
        int[]? steps = ComputePath(Hero, goal, target);
        path = new Queue<int>(steps ?? Array.Empty<int>());
        return steps != null;
    }
    public int Dry(int c)
    {
        if (Walk(c)) return c;
        for (int d = 1; d < W; d++)
        {
            int x = X(c), y = Y(c);
            if (Valid(x - d, y) && Walk(c - d)) return c - d;
            if (Valid(x + d, y) && Walk(c + d)) return c + d;
        }
        return Cell(62, 49);
    }
}
