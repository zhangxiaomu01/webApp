using Godot;
using System;
using System.IO;
using System.Threading.Tasks;

public partial class Main
{
    static readonly string[] RigShots = ["day","close","male","pony","jade","plain","sunset","night","run","cut","rise","thrust","sweep","wardrobe",
        "diagonal","side","rear-angle","back","rear-left","left","diagonal-left",
        "plum","sachet","plum-male","plum-back","plum-side","controls","sachet-male",
        "bridge-day","bridge-dusk","bridge-night","eaves","clinic-day","clinic-night","bamboo",
        "lamp","outing","shade","behind","entry","natural","lantern",
        "herb-pair","herb-male","male-white","male-long","female-pony","male-profile","male-back"];
    const int TravelFrames = 510;
    static readonly int[] TravelPoints = [1, 32, 62, 90, 121, 141, 176, 204, 234, 240, 285, 312, 342, 366, 380, 403, 419, 445, 480, 509];
    Image? angleSheet;
    const int RunFrames = 430;
    const int SwordFrames = 838;
    static readonly int[] SwordChapters = [0, 106, 211, 311, 419, 525, 630, 730];
    static readonly int[] RunPoints = [14,15,16,17,20, 70,82,93,122,128, 150,151,152,153,154,
        155,161,222,223,224, 240,241,242,243,244, 262,269,271,274,277, 285,300,316,330,331,
        332,333,337,349,377, 381,387,390,411,429];
    static readonly int[] SwordPoints = [36,39,41,42,43,44,45,46,47,49,84,86,88,90,92,94,96,98,99,101,
        150,195,255,300,355,400,463,674,775,821];
    static readonly int[] WardrobePoints = [10, 26, 47, 70, 89, 106, 148, 163, 192, 201, 217, 242, 266, 297, 331, 342, 359, 368, 403, 425];
    void PreviewRoute()
    {
        int tile = swordPreview || wardrobePreview || travelPreview ? 290 : 244;
        var points = travelPreview ? TravelPoints : wardrobePreview ? WardrobePoints : swordPreview ? SwordPoints : RunPoints;
        int n = frameCount / 4 - 2;
        if (n < 0 || frameCount % 4 != 0) return;
        if (n > 0)
        {
            using var image = GetViewport().GetTexture().GetImage();
            if (rigPreview && points[n - 1] >= 377)
                image.SavePng(Path.Combine(rigDir, $"bridge-{points[n - 1]:D4}.png"));
            angleSheet ??= Image.CreateEmpty(5 * tile, points.Length / 5 * tile, false, image.GetFormat());
            angleSheet.BlitRect(image, new Rect2I((image.GetWidth() - tile) / 2, (image.GetHeight() - tile) / 2 - 39, tile, tile),
                new Vector2I((n - 1) % 5 * tile, (n - 1) / 5 * tile));
            if (n == points.Length)
            {
                var result = angleSheet.SavePng(Path.Combine(rigDir, travelPreview ? "travel-summary.png" : wardrobePreview ? "wardrobe-summary.png" : swordPreview ? "sword-summary.png" : "run-summary.png"));
                angleSheet.Dispose(); angleSheet = null;
                GetTree().Quit(result == Error.Ok ? 0 : 1);
                return;
            }
        }
        int previous = n == 0 ? 0 : points[n - 1];
        for (int i = previous + 1; i <= points[n]; i++)
            if (travelPreview) TravelInputFrame(i);
            else if (wardrobePreview) WardrobeInputFrame(i);
            else if (swordPreview) SwordInputFrame(i);
            else RunInputFrame(i);
    }
    // Feed the regular keyboard path. No animation scrubbing or actor teleport.
    void KeyEvent(Key code, bool down = true)
    {
        using var e = new InputEventKey { Keycode = code, Pressed = down };
        injectingKeys = true;
        try { InputRealtime(e); } finally { injectingKeys = false; }
    }
    void SwordInputFrame(int frame)
    {
        int section = Array.FindLastIndex(SwordChapters, t => t <= frame);
        int t = frame - SwordChapters[section], dir = BailuSequence[section];
        if (t == 0) KeyEvent((Key)((int)Key.Key1 + section % 4));
        if (t is 6 or 32)
        {
            var v = BailuSteps[dir];
            if (v.X != 0) KeyEvent(v.X > 0 ? Key.D : Key.A, t == 6);
            if (v.Y != 0) KeyEvent(v.Y > 0 ? Key.S : Key.W, t == 6);
        }
        if (t == 38) KeyEvent(Key.Space);
        AdvanceRealtime(1.0 / 30);
        camera = camera.Lerp(visual, 1 - MathF.Exp(-10f / 30));
    }
    void RunInputFrame(int frame)
    {
        switch (frame)
        {
            case 15: KeyEvent(Key.D); break;
            case 67: KeyEvent(Key.Shift); break;
            case 121: KeyEvent(Key.D, false); KeyEvent(Key.Shift, false); break;
            case 151: KeyEvent(Key.A); KeyEvent(Key.Shift); break;
            case 223: KeyEvent(Key.W); break;
            case 241: KeyEvent(Key.W, false); KeyEvent(Key.A, false); KeyEvent(Key.S); break;
            case 268: KeyEvent(Key.S, false); KeyEvent(Key.Shift, false); break;
            case 314: KeyEvent(Key.X); KeyEvent(Key.H); KeyEvent(Key.R); break;
            case 330: KeyEvent(Key.D); KeyEvent(Key.Shift); break;
            case 384: KeyEvent(Key.D, false); KeyEvent(Key.Shift, false); break;
        }
        AdvanceRealtime(1.0 / 30);
        camera = camera.Lerp(visual, 1 - MathF.Exp(-10f / 30));
    }
    const int WardrobeFrames = 450;
    void WardrobeInputFrame(int frame)
    {
        void Click(int x, int y)
        {
            using var e = new InputEventMouseButton { Pressed = true, ButtonIndex = MouseButton.Left, Position = new Vector2(x, y) };
            injectingKeys = true;
            try { InputRealtime(e); } finally { injectingKeys = false; }
        }
        hideUi = !closet;
        switch (frame)
        {
            case 0: case 128: case 420: KeyEvent(Key.F); break;
            case 25: Click(1290, 280); break;
            case 45: Click(1320, 340); break;
            case 68: Click(1320, 400); break;
            case 85: Click(1040, 400); break;
            case 105: Click(1180, 400); break;
            case 110: Click(1089, 545); break;
            case 116: Click(1139, 545); break;
            case 122: Click(1357, 545); break;
            case 142: case 196: KeyEvent(Key.S); KeyEvent(Key.Shift); break;
            case 160: case 214: KeyEvent(Key.S, false); KeyEvent(Key.Shift, false); break;
            case 190: case 365: KeyEvent(Key.B); break;
            case 240: KeyEvent(Key.X); break;
            case 250: KeyEvent(Key.D); break;
            case 260: KeyEvent(Key.R); break;
            case 290: KeyEvent(Key.Y); break;
            case 310: KeyEvent(Key.D, false); break;
            case 320: KeyEvent(Key.Key2); KeyEvent(Key.Space); break;
            case 340: KeyEvent(Key.V); break;
            case 400: case 406: KeyEvent(Key.Q); break;
        }
        hideUi = !closet;
        AdvanceRealtime(1.0 / 30);
        camera = camera.Lerp(visual, 1 - MathF.Exp(-10f / 30));
    }
    void TravelInputFrame(int frame)
    {
        hideUi = frame >= 84;
        switch (frame)
        {
            case 30: case 60: case 372: KeyEvent(Key.T); break;
            case 84: KeyEvent(Key.D); break;
            case 206: KeyEvent(Key.D, false); KeyEvent(Key.E); break;
            case 219: KeyEvent(Key.E); break;
            case 238: KeyEvent(Key.Key7); break;
            case 252: KeyEvent(Key.W); break;
            case 348: KeyEvent(Key.W, false); KeyEvent(Key.E); break;
            case 354: case 360: case 366: KeyEvent(Key.E); break;
            case 402: KeyEvent(Key.Key9); break;
            case 412: KeyEvent(Key.S); break;
            case 493: KeyEvent(Key.S, false); break;
        }
        AdvanceRealtime(1.0 / 30);
        camera = camera.Lerp(visual, 1 - MathF.Exp(-10f / 30));
    }
    void SetRigFrame(int index)
    {
        hideUi = true;
        zoom = aim = CloseView;
        if (rigMovie)
        {
            rig.FrameForZoom(zoom);
            if (rigTravel) { TravelInputFrame(index); return; }
            if (rigWardrobe) { WardrobeInputFrame(index); return; }
            if (rigRun) { RunInputFrame(index); return; }
            SwordInputFrame(index);
            return;
        }
        string name = RigShots[index];
        int sex = name is "male" or "plum-male" or "sachet-male" or "herb-male" || name.StartsWith("male-") ? 1 : 0;
        int hair = sex == 1 && name != "male-long" || name is "pony" or "plum-back" or "controls" or "female-pony" ? 1 : 0;
        int robe = name is "male" or "jade" ? 1 : name.StartsWith("plum") || name == "controls" ? 2 : 0;
        int charm = name is "plain" or "male" ? 0 : name is "sachet" or "sachet-male" or "plum-male" or "controls" ? 2 : 1;
        Wear(HumanLook.FromSlots(sex, hair, robe, charm) with
        {
            HairLevel = name == "controls" ? 2 : 1,
            RobeLevel = name == "controls" ? 0 : 1,
            RobeSwing = name != "controls"
        });
        lighting = name switch { "sunset" or "bridge-dusk" => 1, "night" or "bridge-night" or "clinic-night" or "lamp" or "lantern" or "entry" => 2, _ => 0 };
        if (index >= 28)
        {
            VisitLightStop(name switch
            {
                "bridge-day" or "bridge-dusk" or "bridge-night" or "lamp" => 1,
                "eaves" or "entry" => 2,
                "clinic-day" or "clinic-night" or "herb-pair" or "herb-male" => 3,
                "bamboo" or "behind" => 4,
                _ => 0
            });
            if (name is "shade" or "lantern") { w.Hero = World.Cell(57, 47); visual = camera = Mid(w.Hero); }
            if (name == "behind") { w.Hero = World.Cell(62, 54); visual = camera = Mid(w.Hero); }
        }
        if (index == 0 || name is "outing" or "lamp") zoom = aim = DefaultZoom;
        rig.FrameForZoom(zoom);
        running = name == "run";
        closet = name is "wardrobe" or "controls"; hideUi = !closet && name != "natural";
        motionDir = index is >= 8 and <= 12 ? 6 : 0;
        if (index is >= 14 and <= 20) motionDir = 21 - index;
        if (name == "plum-back") motionDir = 4;
        if (name == "plum-side") motionDir = 7;
        if (name is "herb-pair" or "herb-male") motionDir = 1;
        if (name == "male-profile") motionDir = 6;
        if (name == "male-back") motionDir = 4;
        motionClip = running ? 1 : index is >= 9 and <= 12 ? index - 7 : 0;
        motionChoice = Math.Max(0, motionClip - 2);
        double at = index switch { 8 => .13, 9 => .367, 10 => .617, 11 => .45, 12 => .617, _ => 0 };
        rig.Pose(motionDir, motionClip, 0, running, false, at);
    }
    void CaptureRealtime()
    {
        int t = ++frameCount - 8;
        if (rigPreview || swordPreview || wardrobePreview || travelPreview) { PreviewRoute(); return; }
        if (t < 0 || !rigMovie && t % 6 != 0) return;
        int i = rigMovie ? t : t / 6;
        int count = rigTravel ? TravelFrames : rigWardrobe ? WardrobeFrames : rigRun ? RunFrames : rigMovie ? SwordFrames : RigShots.Length;
        string path = rigMovie ? Path.Combine(rigDir, RecordingFolder, $"{i:D4}.png") : Path.Combine(rigDir, RigShots[i] + ".png");
        var screen = GetViewport().GetTexture().GetImage();
        if (!rigMovie)
        {
            const int tile = 288;
            angleSheet ??= Image.CreateEmpty(tile * 7, tile * (count / 7), false, screen.GetFormat());
            int offset = i is >= 9 and <= 12 ? 39 : 0;
            angleSheet.BlitRect(screen, new Rect2I(screen.GetWidth() / 2 - tile / 2 + offset, screen.GetHeight() / 2 - tile / 2 - 38, tile, tile),
                new Vector2I(i % 7 * tile, i / 7 * tile));
            if (i + 1 == count)
            {
                angleSheet.SavePng(Path.Combine(rigDir, "details.png"));
                angleSheet.Dispose(); angleSheet = null;
            }
        }
        jianFrames.Add((screen, path));
        if (jianFrames.Count == 8 || i + 1 == count)
        {
            var result = Parallel.ForEach(jianFrames, (item, loop) => { if (item.Frame.SavePng(item.Path) != Error.Ok) loop.Stop(); });
            foreach (var a in jianFrames) a.Frame.Dispose();
            jianFrames.Clear();
            if (!result.IsCompleted) { GetTree().Quit(1); return; }
        }
        if (i + 1 == count) { GD.Print($"Saved {count} images in {rigDir}"); GetTree().Quit(); return; }
        SetRigFrame(i + 1);
    }
}
