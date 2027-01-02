using Godot;
using System;

public partial class Main
{
    void VerifyRealtime()
    {
        static void Check(bool ok, string msg) { if (!ok) throw new InvalidOperationException(msg); }
        Check(rig.JointCount >= 10, "missing secondary bones");
        Check(Math.Abs(rig.Duration(1) - 26.0 / 30) < .001, "walk duration");
        Check(rig.Target.TransparentBg, "transparent background");
        Transform3D dock = rig.SwordInSheath;
        float peakDrift = 0;
        void CheckDock()
        {
            Transform3D actual = rig.SwordInSheath;
            float error = (actual.Origin - dock.Origin).Length() +
                2 * Math.Max(actual.Basis.X.DistanceTo(dock.Basis.X),
                Math.Max(actual.Basis.Y.DistanceTo(dock.Basis.Y), actual.Basis.Z.DistanceTo(dock.Basis.Z)));
            Check(error < .0001f, "sword drift " + error);
            peakDrift = Math.Max(error, peakDrift);
        }
        int head = rig.Skeleton.FindBone("head");
        var front = rig.Skeleton.GetBonePoseRotation(head);
        for (int i = 0; i < 20; i++) rig.Pose(0, 0, 0, false, true);
        Check(front.AngleTo(rig.Skeleton.GetBonePoseRotation(head)) < .001f, "paused gaze drift");
        rig.Pose(6, 0, 0, false, true);
        Check(front.AngleTo(rig.Skeleton.GetBonePoseRotation(head)) > .15f, "profile turn");
        rig.Pose(0, 0, 0, false, true);
        Check(front.AngleTo(rig.Skeleton.GetBonePoseRotation(head)) < .001f, "front gaze return");
        for (int d = 0; d < 8; d++)
        {
            MotionHome();
            var v = BailuSteps[d];
            if (v.X != 0) motionHeld.Add(v.X > 0 ? Key.D : Key.A);
            if (v.Y != 0) motionHeld.Add(v.Y > 0 ? Key.S : Key.W);
            for (int f = 0; f < 52; f++) AdvanceRealtime(1.0 / 60);
            Check(visual.DistanceTo(camera + MotionStep(d)) < .02f && d == motionDir, "stride");
            var before = visual;
            motionChoice = d % 4;
            using var e = new InputEventKey { Keycode = Key.Space, Pressed = true };
            InputRealtime(e);
            AdvanceRealtime(.1);
            var at = rig.Player.CurrentAnimationPosition;
            for (int j = 0; j < 36; j++)
            {
                Wear(HumanLook.FromSlots(j % 2, j / 2 % 2, j / 4 % 3, j / 12 % 3));
                Check(rig.IsVisible("RobePlum") == plumRobe && rig.IsVisible("Sachet") == sachet, "alternate gear");
                Check(rig.IsVisible("FaceM") == male && rig.IsVisible("HairPony") == ponytail && rig.IsVisible("RobeJade") == jadeRobe && rig.IsVisible("Pendant") == pendant, "appearance");
                Check(at == rig.Player.CurrentAnimationPosition, "outfit resets time");
            }
            for (int f = 0; f < 180 && motionClip >= 2; f++) AdvanceRealtime(1.0 / 60);
            Check(motionClip == 0 && before == visual, "attack end");
        }
        Check(rig.Sway > 0, "inertia");
        Check(Math.Abs(rig.Duration(HumanRig.Run) - .6) < 1e-5, "run duration");
        for (int d = 0; d < 8; d++)
        {
            MotionHome(); travelError = Vector2.Zero;
            var v = BailuSteps[d];
            if (v.X != 0) motionHeld.Add(v.X > 0 ? Key.D : Key.A);
            if (v.Y != 0) motionHeld.Add(v.Y > 0 ? Key.S : Key.W);
            motionHeld.Add(Key.Shift);
            for (int f = 0; f < 36; f++) AdvanceRealtime(1.0 / 60);
            Check(running && rig.Clip == HumanRig.Run && rig.Player.CurrentAnimation == "Run", "dedicated Run");
            Check(visual.DistanceTo(camera + MotionStep(d) * (HumanRig.RunStride / Stride)) < .005f, "running stride");
        }
        Vector2? beadReference = null, tasselReference = null;
        foreach (int fps in new[] { 24, 30, 60, 120, 144 })
        {
            MotionHome(); rig.ResetSwing(); travelError = Vector2.Zero;
            motionHeld.UnionWith([Key.Shift, Key.D]);
            for (int i = 0; i < fps; i++) AdvanceRealtime(1.0 / fps);
            var start = visual;
            motionHeld.Clear();
            for (int i = 0; i < fps / 6; i++) AdvanceRealtime(1.0 / fps);
            Check(!running && motionClip == 0 && visual == start, "instant root stop");
            var bead = rig.JointAngle("pendant"); var tail = rig.JointAngle("tassel");
            beadReference ??= bead; tasselReference ??= tail;
            Check(bead.DistanceTo(beadReference.Value) < .001f && tail.DistanceTo(tasselReference.Value) < .001f, "dt stability");
            Check(bead.DistanceTo(tail) > .01f, "independent pendant and tassel");
            Check(bead.Length() <= .171f && tail.Length() <= .171f, "pendant limits");
            for (int i = 0; i < 10; i++) rig.Pose(motionDir, 0, 0, false, true);
            Check(bead == rig.JointAngle("pendant") && tail == rig.JointAngle("tassel"), "paused inertia");
        }
        MotionHome(); rig.ResetSwing();
        Wear(HumanLook.Default);
        for (int i = 0; i < RunFrames; i++)
        {
            var previous = visual;
            RunInputFrame(i);
            CheckDock();
            bool moving = i is >= 15 and < 121 or >= 151 and < 268 or >= 330 and < 384;
            Check((visual != previous) == moving, "blocked recording route at " + i);
            Check(running == (moving && i >= 67), "recording gait");
            if (i == 314) Check(male && ponytail && jadeRobe && pendant, "recording wardrobe");
        }
        Check(Math.Abs(rig.Duration(HumanRig.Draw) - .35) < 1e-5 && Math.Abs(rig.Duration(HumanRig.Return) - .5) < 1e-5, "sword timing");
        MotionHome(); rig.ResetSwing(); travelError = Vector2.Zero;
        Wear(HumanLook.Default);
        int draws = 0, returns = 0, strokes = 0;
        for (int i = 0; i < SwordFrames; i++)
        {
            var previous = visual;
            int last = motionClip;
            SwordInputFrame(i);
            int part = Array.FindLastIndex(SwordChapters, start => start <= i);
            int offset = i - SwordChapters[part];
            if (offset >= 6) Check(motionDir == BailuSequence[part], "input movie heading");
            if (offset >= 10) Check(rig.Heading == -motionDir * Mathf.Pi / 4, "direction settled before draw");
            Check((previous != visual) == (offset is >= 6 and < 32), "input movie travel");
            if (last != motionClip)
            {
                if (motionClip == HumanRig.Draw) { draws++; Check(offset == 38, "draw frame"); }
                else if (motionClip == HumanRig.Return) returns++;
                else if (motionClip is >= 2 and <= 5) { strokes++; Check(motionClip == 2 + part % 4 && offset == 48, "stroke frame"); }
            }
            if (motionClip < 2 || motionClip == HumanRig.Draw && motionPhase < .11 ||
                motionClip == HumanRig.Return && motionPhase > .35) CheckDock();
        }
        Check(draws == 8 && returns == 8 && strokes == 8 && motionClip == 0, "sword route");
        foreach (int fps in new[] { 24, 30, 60, 120, 144 })
        {
            MotionHome(); motionChoice = 0; queuedStroke = -1;
            KeyEvent(Key.Space);
            int count = 0;
            for (int i = 0; i < fps * 7 && motionClip >= 2; i++)
            {
                AdvanceRealtime(1.0 / fps);
                if (motionClip is >= 2 and <= 5 && count == motionClip - 2)
                {
                    count++;
                    if (count < 4)
                    {
                        KeyEvent((Key)((int)Key.Key1 + count));
                        KeyEvent(Key.Space);
                    }
                }
                if (motionClip == HumanRig.Return) Check(count == 4, "premature return");
            }
            Check(count == 4 && motionClip == 0 && visual == camera, "four-hit sequence");
            CheckDock();
        }
        // The shared ready pose must line up at both ends of every stroke.
        // Sample tip and hilt, so a rotation-only pop is caught as well.
        int socket = rig.Skeleton.FindBone("Sword_R");
        Transform3D SampleBlade(int clip, double t)
        {
            rig.Pose(6, clip, 0, false, false, t);
            return rig.Skeleton.GetBoneGlobalPose(socket);
        }
        Transform3D ready = SampleBlade(HumanRig.Draw, rig.Duration(HumanRig.Draw));
        float seamError = 0;
        void CheckReady(Transform3D current)
        {
            foreach (Vector3 local in new[] { Vector3.Zero, Vector3.Up * 1.94f, Vector3.Right * .2f })
                seamError = Math.Max(seamError, (current * local).DistanceTo(ready * local));
        }
        for (int i = 2; i <= 5; i++)
        {
            CheckReady(SampleBlade(i, 0)); CheckReady(SampleBlade(i, rig.Duration(i)));
        }
        CheckReady(SampleBlade(HumanRig.Return, 0));
        Check(seamError < .01f, "blade discontinuity " + seamError);
        VerifyLooks();
        VerifyFacing();
        VerifyPausedOutfit();
        VerifyDaylight();
        VerifyClothCoordinates();
        VerifyBridgeProjection();
        GD.Print($"REALTIME PASS: 8 walks/runs, 36 outfits, 5 timing rates, 430 run + 838 sword frames, four strokes, peak dock drift {peakDrift:E3}, seam error {seamError:E3}");
    }
    void VerifyBridgeProjection()
    {
        // The visible deck ends at atlas y=130; the post caps start at 117.
        // Check both approach directions, both lanes and both outfits.
        float rail = S * (47.9f + 4.15f * 130 / 214);
        for (int sex = 0; sex < 2; sex++)
            foreach (int dir in new[] { -1, 1 })
                foreach (int lane in new[] { 49, 50 })
                {
                    MotionHome();
                    travelError = Vector2.Zero;
                    Wear(HumanLook.FromSlots(sex, sex, sex, 1));
                    w.Hero = World.Cell(dir > 0 ? 61 : 71, lane);
                    visual = Mid(w.Hero);
                    motionHeld.Add(dir > 0 ? Key.D : Key.A);
                    motionHeld.Add(Key.Shift);
                    var previous = BridgePosition(visual);
                    for (int tick = 0; tick < 112; tick++)
                    {
                        AdvanceRealtime(1.0 / 30);
                        var projected = BridgePosition(visual);
                        if ((projected.X - previous.X) * dir <= 0 || Math.Abs(projected.Y - previous.Y) > 2.4f ||
                            projected.X >= 63 * S && projected.X <= 70 * S && projected.Y + 14 >= rail)
                            throw new Exception($"bridge projection at {visual}");
                        previous = projected;
                    }
                }
        GD.Print("Bridge projection: eight full crossings passed.");
    }
    void VerifyClothCoordinates()
    {
        // The hair and robe shaders sample UV, never screen pixels. Ensure the
        // imported mesh still has a varying rest coordinate for every vertex.
        for (int row = 1; row <= 2; row++)
            foreach (var part in HumanLook.Slots[row])
            {
                var node = (MeshInstance3D)rig.Target.FindChild(part.Mesh, true, false);
                using var arrays = node.Mesh.SurfaceGetArrays(0);
                var uv = arrays[(int)Mesh.ArrayType.TexUV].AsVector2Array();
                if (uv.Length == 0 || uv.Length != arrays[(int)Mesh.ArrayType.Vertex].AsVector3Array().Length ||
                    !Array.Exists(uv, p => p.DistanceSquaredTo(uv[0]) > .25f) || Array.Exists(uv, p => !p.IsFinite()))
                    throw new Exception("missing cloth coordinates " + part.Mesh);
            }
        GD.Print("Cloth coordinates: 2 hair and 3 robes passed.");
    }
    void VerifyDaylight()
    {
        for (int season = 0; season < 4; season++)
        {
            var previous = NaturalLight(1439, season);
            for (int minute = 0; minute < 1440; minute++)
            {
                var now = NaturalLight(minute, season);
                if (now.Night < 0 || now.Night > 1 || Math.Abs(now.Night - previous.Night) > .011 ||
                    Math.Abs(now.Dusk - previous.Dusk) > .02) throw new Exception($"time seam {minute}");
                previous = now;
            }
        }
        KeyEvent(Key.T);
        KeyEvent(Key.T);
        for (int i = 0; i < LightStops.Length; i++)
        {
            KeyEvent((Key)((int)Key.Key5 + i));
            UpdateEnvironment();
            var stop = LightStops[i];
            if (w.Hero != World.Cell(stop.X, stop.Y) || !w.Walk(w.Hero)) throw new Exception("stop " + stop.Name);
            if (i == 1 && lampFactor < .55f || i is 2 or 3 && shadeFactor < .5f)
                throw new Exception($"light {stop.Name} {lampFactor} {shadeFactor}");
        }
        KeyEvent(Key.T);
        KeyEvent(Key.Key5);
        float last = 0;
        for (int f = 0; f < TravelFrames; f++)
        {
            var p = visual;
            TravelInputFrame(f);
            UpdateEnvironment();
            if (f is >= 84 and <= 205 or >= 252 and <= 347 or >= 412 and <= 492)
            {
                if (p == visual) throw new Exception("route blocked at " + f);
                if (Math.Abs(last - lampFactor) > .055f) throw new Exception("local light pop at " + f);
            }
            last = lampFactor;
        }
        GD.Print("Daylight: four 24h cycles, five stops, 510 travel frames passed.");
    }
    void VerifyFacing()
    {
        static float Yaw(int dir) => -dir * Mathf.Pi / 4;
        static float Distance(float a, float b) => Math.Abs(Mathf.AngleDifference(a, b));
        foreach (int hz in new[] { 24, 30, 60, 120, 144 })
            for (int start = 0; start < 8; start++)
                for (int target = 0; target < 8; target++)
                {
                    rig.Pose(start, 0, 0, false, true, 0);
                    float gap = Distance(Yaw(start), Yaw(target));
                    int steps = Math.Min(Math.Abs(target - start), 8 - Math.Abs(target - start));
                    int frames = (int)Math.Ceiling((1 + steps) * hz / 30.0);
                    for (int i = 1; i <= frames; i++)
                    {
                        rig.Pose(target, 1, 1.0 / hz, true, true);
                        float now = rig.Heading;
                        float remaining = Distance(now, Yaw(target));
                        if (remaining > gap + .00001f || steps > 0 && i < frames && remaining == 0)
                            throw new Exception($"yaw {hz} {start}->{target} frame {i}");
                        rig.Pose(target, 1, 0, true, true);
                        if (now != rig.Heading) throw new Exception("turn advanced on pause");
                        gap = remaining;
                    }
                    if (rig.Heading != Yaw(target)) throw new Exception("orientation did not settle");
                }
        KeyEvent(Key.Home); KeyEvent(Key.Shift); KeyEvent(Key.W);
        AdvanceRealtime(1.0 / 30);
        if (motionDir != 4 || rig.Heading == Yaw(4)) throw new Exception("movement turn not started");
        var at = visual;
        KeyEvent(Key.Space); AdvanceRealtime(1.0 / 60);
        if (motionClip != HumanRig.Draw || rig.Heading != Yaw(4) || visual != at) throw new Exception("mid-turn draw alignment");
        KeyEvent(Key.Home); KeyEvent(Key.D);
        AdvanceRealtime(1.0 / 30);
        KeyEvent(Key.P);
        var follow = camera;
        var stopped = rig.Heading;
        for (int f = 0; f < 50; f++) ProcessRealtime(1.0 / 60);
        if (camera != follow || stopped != rig.Heading) throw new Exception("paused tracking drift");
        KeyEvent(Key.E);
        ProcessRealtime(1.0 / 60);
        if (!paused || rig.Heading != Yaw(7)) throw new Exception("manual turn while paused");
        KeyEvent(Key.Q); ProcessRealtime(1.0 / 60);
        if (rig.Heading != Yaw(6)) throw new Exception("manual turn inverse");
        KeyEvent(Key.P); KeyEvent(Key.Home);
        GD.Print("Facing: 320 direction/rate pairs, pause, manual review and mid-turn draw passed.");
    }
    void VerifyPausedOutfit()
    {
        string[] bones = ["pendant", "tassel", "hairTip_C", "sleeve_L", "frontHem_R"];
        Quaternion Rotation(string name) => rig.Skeleton.GetBonePoseRotation(rig.Skeleton.FindBone(name));
        Vector2[] Thrust(bool change)
        {
            Wear(HumanLook.Default);
            KeyEvent(Key.Home);
            KeyEvent(Key.Key3);
            KeyEvent(Key.Space);
            for (int f = 0; f < 41; f++) AdvanceRealtime(1.0 / 60);
            KeyEvent(Key.P);
            if (!paused || motionClip != 4) throw new Exception("expected paused thrust");
            ProcessRealtime(1.0 / 60);
            double time = rig.Player.CurrentAnimationPosition;
            var pose = Array.ConvertAll(bones, Rotation);
            if (change)
            {
                for (int group = 0; group < 3; group++)
                {
                    bool changed = false;
                    foreach (int level in new[] { 0, 2, 1 })
                    {
                        Wear(look.WithLevel(group, level));
                        ProcessRealtime(1.0 / 60);
                        if (time != rig.Player.CurrentAnimationPosition) throw new Exception("paused level advanced time");
                        for (int i = 0; i < bones.Length; i++)
                        {
                            bool affected = group == (i < 2 ? 2 : i == 2 ? 0 : 1);
                            bool equal = Rotation(bones[i]).IsEqualApprox(pose[i]);
                            if ((level == 1 || !affected) && !equal) throw new Exception("level disturbed " + bones[i]);
                            changed |= !equal;
                        }
                    }
                    if (!changed) throw new Exception("group level had no effect " + group);
                }
                foreach (Key key in new[] { Key.V, Key.B, Key.H, Key.X, Key.R, Key.Y, Key.U, Key.J, Key.K, Key.I })
                {
                    for (int pass = 0; pass < 2; pass++)
                    {
                        KeyEvent(key);
                        ProcessRealtime(1.0 / 60);
                        if (time != rig.Player.CurrentAnimationPosition) throw new Exception("paused time changed");
                        for (int i = 0; i < bones.Length; i++)
                        {
                            bool affected = key switch
                            {
                                Key.V or Key.K => i < 2,
                                Key.U => i == 2,
                                Key.J => i > 2,
                                Key.I => true,
                                _ => false
                            };
                            if ((pass == 1 || !affected) && !Rotation(bones[i]).IsEqualApprox(pose[i]))
                                throw new Exception($"paused {key} disturbed {bones[i]}");
                        }
                    }
                }
            }
            KeyEvent(Key.P);
            AdvanceRealtime(1.0 / 60);
            return Array.ConvertAll(bones, rig.JointAngle);
        }
        var reference = Thrust(false);
        var resumed = Thrust(true);
        for (int i = 0; i < bones.Length; i++)
            if (reference[i] != resumed[i]) throw new Exception("resumed inertia mismatch " + bones[i]);
        GD.Print("Paused outfit: thrust frame 20, 10 toggles, five joints and resume passed.");
    }
    void VerifyLooks()
    {
        string root = ProjectSettings.GlobalizePath("res://.godot/testing/d57");
        System.IO.Directory.CreateDirectory(root);
        string path = System.IO.Path.Combine(root, "test-look.json");
        var outfit = HumanLook.FromSlots(1, 1, 2, 2) with { RobeSwing = false, HairLevel = 0, CharmLevel = 2 };
        string legacy = path + ".legacy";
        string json = System.Text.Json.JsonSerializer.Serialize(new
        {
            Version = 1,
            outfit.Face,
            outfit.Hair,
            outfit.Robe,
            outfit.Charm,
            outfit.Motion,
            outfit.HairSwing,
            outfit.RobeSwing,
            outfit.CharmSwing
        });
        System.IO.File.WriteAllText(legacy, json);
        if (HumanLook.Recall(path + ".absent", legacy) != (outfit with { HairLevel = 1, CharmLevel = 1 }))
            throw new Exception("legacy import defaults");
        outfit.Remember(path);
        if (outfit != HumanLook.Recall(path, legacy) || System.IO.File.ReadAllText(legacy) != json)
            throw new Exception("outfit snapshot");
        foreach (var bad in new[] { outfit with { HairLevel = -1 }, outfit with { RobeLevel = 3 }, outfit with { CharmLevel = 9 } })
        {
            bad.Remember(path);
            try { HumanLook.Recall(path, legacy); } catch (System.IO.InvalidDataException) { continue; }
            throw new Exception("bad level accepted");
        }
        (outfit with { Robe = "missing" }).Remember(path);
        bool invalid = false;
        try { HumanLook.Recall(path); } catch (System.IO.InvalidDataException) { invalid = true; }
        if (!invalid) throw new Exception("bad part ID accepted");
        outfit.Remember(path);
        Wear(outfit);
        for (int i = 0; i < 24; i++) rig.Pose(6, 1, 1.0 / 60, true, true);
        if (rig.JointAngle("sleeve_L") != Vector2.Zero || rig.JointAngle("hairTip_C") == Vector2.Zero ||
            rig.JointAngle("tassel") == Vector2.Zero) throw new Exception("independent motion controls");
        Wear(HumanLook.Default);
    }
}
