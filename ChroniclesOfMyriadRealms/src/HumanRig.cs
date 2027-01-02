using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Godot;

// One animated skeleton and render target for all combinations of a single actor.
// The main canvas composites the texture in depth order alongside the town sprites.
internal sealed class HumanRig : IDisposable
{
    public const int Run = 6, Draw = 7, Return = 8;
    public static readonly string[] Clips = ["Idle", "Walk", "Cut", "Rise", "Thrust", "Sweep", "Run", "Draw", "Return"];
    public const float RunStride = 3.06f * PixelsPerUnit;
    const float PixelsPerUnit = 18.75f;
    const float Extent = 192;
    public readonly SubViewport Target;
    public readonly Skeleton3D Skeleton;
    public readonly AnimationPlayer Player;
    readonly Node3D actor;
    readonly DirectionalLight3D sun, fire;
    readonly ShaderMaterial[] inks = new ShaderMaterial[4];
    // Every rig parses a fresh in-memory GLB. No ResourceLoader assets,
    // viewport internals or shared scene nodes belong to this collection.
    readonly HashSet<Resource> privateResources = new();
    public void Dispose()
    {
        foreach (var resource in privateResources) resource.Dispose();
        privateResources.Clear();
    }
    readonly int head, hair;
    readonly int blade, sheath;
    Transform3D dock, baseSword;
    bool calibrated;
    public Transform3D SwordInSheath => Skeleton.GetBoneGlobalPose(sheath).AffineInverse() * Skeleton.GetBoneGlobalPose(blade);
    Quaternion baseHead, baseHair;
    readonly Dictionary<string, MeshInstance3D> parts = new();
    readonly List<Joint> loose = new();
    readonly string[] animations = new string[Clips.Length];
    public int Clip { get; private set; } = -1;
    public int JointCount => loose.Count;
    public float Sway { get; private set; }
    public double Duration(int index) => Player.GetAnimation(animations[index]).Length;
    public Texture2D Texture { get; }
    public bool IsVisible(string name) => parts[name].Visible;
    public Rect2 At(Vector2 feet) => new(feet - new Vector2(Extent / 2, Extent / 2), new(Extent, Extent));

    const string Toon = """
        shader_type spatial;
        render_mode cull_disabled, specular_disabled, ambient_light_disabled;
        uniform vec3 fill = vec3(.56,.53,.50);
        uniform vec3 glint = vec3(0.);
        uniform vec3 surface = vec3(0.); // cloth, hair, face
        // Rest-space UVs follow the skinned vertices, even when the camera
        // moves. Fade frequencies finer than one pixel on receding folds.
        float grain(vec2 p) {
            vec3 cell = fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
            cell += dot(cell,cell.yzx + 33.33);
            return fract((cell.x+cell.y)*cell.z)-.5;
        }
        float fibre_noise(vec2 uv) {
            vec2 cell = floor(uv);
            vec2 t = fract(uv);
            t = t*t*(3.-2.*t);
            float n = mix(mix(grain(cell),grain(cell+vec2(1.,0.)),t.x),
                          mix(grain(cell+vec2(0.,1.)),grain(cell+vec2(1.)),t.x),t.y);
            vec2 footprint = fwidth(uv);
            return n*(1.-smoothstep(.64,1.16,max(footprint.x,footprint.y)));
        }
        void fragment() {
            vec3 c = max(COLOR.rgb, vec3(0.));
            vec3 dye = OUTPUT_IS_SRGB ? mix(12.92*c,1.055*pow(c,vec3(1./2.4))-.055,step(vec3(.0031308),c)) : c;
            float value = dot(dye,vec3(.21,.72,.07));
            dye = mix(dye,vec3(value),.13 + .09*surface.y);
            float grazing = 1. - clamp(dot(NORMAL,VIEW),0.,1.);
            float rim = smoothstep(.53,.95,grazing);
            float seam = smoothstep(.38,.98,grazing);
            float fibre = .87*fibre_noise(UV*vec2(21.,15.))+.5*fibre_noise(UV*vec2(11.,6.));
            float tooth = .073*fibre;
            dye *= 1.+tooth*(surface.x+.65*surface.y);
            dye *= 1. - (.12*surface.x+.09*surface.y)*seam;
            float sheen = smoothstep(.34,.84,NORMAL.y + .27*NORMAL.x);
            vec3 gleam = surface.y*vec3(.094,.080,.064)*(.19 + sheen + fibre*.22);
            // The underside of pale fabric picks up reflected colour from the
            // street. Keep recesses legible without lifting ink-black details.
            float cloth = surface.x * smoothstep(.24,.73,value);
            vec3 fold = cloth*vec3(.047,.064,.081)*(1.-smoothstep(-.28,.65,NORMAL.y));
            vec3 skin = surface.z * smoothstep(.38,.78,value)*vec3(.094,.067,.042);
            ALBEDO = dye;
            EMISSION = dye * (fill-fold) + (.012 + .045*rim + glint*(.23+rim)) * (1.-value) + gleam + skin;
        }
        void light() {
            float n = dot(NORMAL,LIGHT);
            float diffuse = .070+.20*smoothstep(-.13,.14,n)+.19*smoothstep(.42,.68,n);
            DIFFUSE_LIGHT += ALBEDO * LIGHT_COLOR * diffuse * ATTENUATION / PI;
        }
        """;

    public HumanRig(Node parent)
    {
        string path = ProjectSettings.GlobalizePath("res://assets/HumanRealtime/Human.glb");
        if (!File.Exists(path)) throw new FileNotFoundException("缺少 assets/HumanRealtime/Human.glb");
        using var doc = new GltfDocument();
        using var data = new GltfState();
        var status = doc.AppendFromFile(path, data);
        if (status != Error.Ok) throw new InvalidDataException($"人物载入失败 · {status}");
        Target = new SubViewport
        {
            Name = "RigViewport",
            Size = new Vector2I(192, 192),
            TransparentBg = true,
            OwnWorld3D = true,
            Msaa3D = Viewport.Msaa.Msaa4X,
            RenderTargetUpdateMode = SubViewport.UpdateMode.Always
        };
        parent.AddChild(Target);
        Texture = Target.GetTexture();
        privateResources.Add(Texture);
        actor = new Node3D { Name = "Actor" };
        Target.AddChild(actor);
        var model = doc.GenerateScene(data, 60, true, false) ?? throw new InvalidDataException("未生成人物节点");
        model.Name = "Human";
        actor.AddChild(model);
        var camera = new Camera3D
        {
            Name = "Lens",
            Projection = Camera3D.ProjectionType.Orthogonal,
            Size = Extent / PixelsPerUnit,
            Near = .1f,
            Far = 80,
            Position = new Vector3(0, .6156615f, .7880108f) * 30
        };
        Target.AddChild(camera); camera.LookAt(Vector3.Zero); camera.Current = true;
        sun = new DirectionalLight3D { Name = "Sun", ShadowEnabled = false };
        Target.AddChild(sun);
        fire = new DirectionalLight3D { Name = "Lantern", LightColor = new Color("ffbc71"), ShadowEnabled = false };
        Target.AddChild(fire);
        Skeleton = model.FindChildren("*", "Skeleton3D", true, false).OfType<Skeleton3D>().Single();
        head = Skeleton.FindBone("head"); hair = Skeleton.FindBone("hair");
        blade = Skeleton.FindBone("Sword_R"); sheath = Skeleton.FindBone("sheath");
        if (blade < 0 || sheath < 0) throw new InvalidDataException("缺少剑与鞘的挂点");
        if (head < 0 || hair < 0) throw new InvalidDataException("缺少头颈或发根");
        Player = model.FindChildren("*", "AnimationPlayer", true, false).OfType<AnimationPlayer>().Single();
        Player.CallbackModeProcess = AnimationMixer.AnimationCallbackModeProcess.Manual;
        var shader = new Shader { Code = Toon };
        privateResources.Add(shader);
        for (int i = 0; i < inks.Length; i++)
        {
            inks[i] = new ShaderMaterial { Shader = shader };
            privateResources.Add(inks[i]);
            inks[i].SetShaderParameter("surface", i switch { 1 => Vector3.Right, 2 => Vector3.Up, 3 => Vector3.Back, _ => Vector3.Zero });
        }
        foreach (MeshInstance3D part in model.FindChildren("*", "MeshInstance3D", true, false))
        {
            parts.Add(part.Name.ToString(), part);
            if (part.Mesh != null) privateResources.Add(part.Mesh);
            if (part.Skin != null) privateResources.Add(part.Skin);
            string name = part.Name;
            part.MaterialOverride = inks[name.StartsWith("Robe") ? 1 : name.StartsWith("Hair") ? 2 : name.StartsWith("Face") ? 3 : 0];
            part.ExtraCullMargin = 4;
        }
        var names = Player.GetAnimationList();
        GD.Print("Human.glb: ", Skeleton.GetBoneCount(), " bones, ", string.Join(", ", parts.Keys),
            " / ", string.Join(", ", names));
        for (int i = 0; i < Clips.Length; i++)
        {
            string key = Clips[i];
            animations[i] = names.SingleOrDefault(n => n == key || n.EndsWith("|" + key) || n.EndsWith("/" + key))
                ?? throw new InvalidDataException("缺少动作 " + key);
            var anim = Player.GetAnimation(animations[i]);
            privateResources.Add(anim);
            anim.LoopMode = i < 2 || i == Run ? Animation.LoopModeEnum.Linear : Animation.LoopModeEnum.None;
            if (anim.Length <= 0) throw new InvalidDataException("动作时长无效 " + key);
        }
        foreach (var name in new[]{"hair_L","hair_C","hair_R","hairTip_L","hairTip_C","hairTip_R",
            "front_L","front_R","back_L","back_R","frontHem_L","frontHem_R","backHem_L","backHem_R",
            "sleeve_L","sleeve_R","belt","beltTip","pendant","tassel"})
        {
            int index = Skeleton.FindBone(name);
            if (index < 0) throw new InvalidDataException($"随动骨缺失 · {name}");
            loose.Add(new Joint(index, name));
        }
        GD.Print("Secondary motion: ", loose.Count, " joints. Clip times: ", string.Join(", ", Enumerable.Range(0, Clips.Length).Select(Duration)));
        Light(0, 0, 0, 0, Vector2.Zero);
        HumanLook.ValidateRig(Skeleton, parts);
        Dress(HumanLook.Default);
        Pose(0, 0, 0, false, true);
    }

    public void FrameForZoom(float zoom)
    {
        // Matching viewport sampling to the final sprite avoids dropping
        // thin jewelry and eye highlights under threefold minification.
        int pixels = zoom < 1.2f ? 192 : zoom < 1.9f ? 320 : 470;
        if (Target.Size.X != pixels) Target.Size = new Vector2I(pixels, pixels);
    }

    public void Light(float night, float dusk, float shade, float warmth, Vector2 local)
    {
        sun.RotationDegrees = new Vector3(-55, -33, 0).Lerp(new(-42, 55, 0), night).Lerp(new(-21, -60, 0), dusk);
        sun.LightColor = new Color("fffaf6").Lerp(new("ccdcff"), night).Lerp(new("ffc795"), dusk);
        sun.LightEnergy = (1 + .18f * dusk) * (1 - .59f * shade - .39f * warmth);
        fire.LightEnergy = warmth * .89f;
        fire.RotationDegrees = new Vector3(-30 - 55 * local.Y, 115 * local.X, 0);
        Vector3 ambient = new Vector3(.69f, .69f, .71f).Lerp(new(.69f, .76f, .87f), night).Lerp(new(.64f, .56f, .55f), dusk);
        foreach (var palette in inks)
        {
            palette.SetShaderParameter("fill", ambient + shade * new Vector3(-.022f, -.020f, .013f) + warmth * new Vector3(.11f, .015f, -.12f));
            palette.SetShaderParameter("glint", night * new Vector3(.08f, .12f, .16f) + warmth * new Vector3(.12f, .043f, .014f));
        }
    }
    public void Dress(HumanLook look)
    {
        for (int row = 0; row < HumanLook.Slots.Length; row++)
        {
            var selected = look.Selected(row);
            foreach (var part in HumanLook.Slots[row])
                if (part.Mesh.Length != 0) parts[part.Mesh].Visible = part == selected;
        }
        foreach (var j in loose)
        {
            var option = look.Selected(j.Hair ? 1 : j.Jade ? 3 : 2);
            bool active = j.Hair ? look.HairSwing : j.Jade ? look.CharmSwing : look.RobeSwing;
            j.Gain = active ? option.Gain : 0;
            j.Damping = option.Damping;
            j.Scale = look.Level(j.Hair ? 0 : j.Jade ? 2 : 1) switch { 0 => .64f, 2 => 1.28f, _ => 1 };
        }
    }

    // Frequency and damping ratio define settling time. Drag, turn and impulse
    // are independent so a silk hem does not respond like a hanging jade bead.
    readonly record struct Swing(float Frequency, float Damping, float Drag, float Turn,
        float Impulse, float Offset, float Limit);
    static Swing ForPart(string name) => name switch
    {
        "pendant" => new(15.5f, .23f, -.052f, 2.6f, 1.25f, .4f, .17f),
        "tassel" => new(21f, .21f, -.035f, 3.7f, 2.15f, -.55f, .17f),
        "belt" => new(11f, .51f, -.072f, 1.8f, 1.1f, .35f, .21f),
        "beltTip" => new(9.3f, .39f, -.083f, 2.85f, 1.85f, -.85f, .34f),
        _ when name.StartsWith("hairTip") => new(8.7f, .34f, .107f, 2.75f, 1.2f, -.68f, .31f),
        _ when name.StartsWith("hair") => new(11.4f, .44f, .073f, 1.7f, .94f, -.15f, .20f),
        _ when name.StartsWith("sleeve") => new(13f, .39f, .041f, 1.35f, 1.1f, 1.4f, .20f),
        _ when name.StartsWith("backHem") => new(9.7f, .54f, .072f, 1.3f, .98f, -1.1f, .15f),
        _ when name.StartsWith("back") => new(12.8f, .61f, .037f, .99f, .49f, -.1f, .12f),
        _ when name.StartsWith("frontHem") => new(11f, .58f, -.037f, 1.12f, .75f, -.6f, .14f),
        _ => new(14f, .65f, -.022f, .72f, .47f, .5f, .11f)
    };
    sealed class Joint(int index, string name)
    {
        public readonly int Index = index;
        public readonly Swing Response = ForPart(name);
        public readonly bool Hair = name.StartsWith("hair");
        public readonly bool Jade = name is "pendant" or "tassel";
        public readonly int Side = name.EndsWith("_R") ? 1 : name.EndsWith("_L") ? -1 : 0;
        public Quaternion Base;
        public Vector2 Angle, Speed;
        public float Gain, Damping, Scale;
    }
    float lastHeading, lastPace;
    bool applied;
    const double PhysicsStep = 1.0 / 120;
    double elapsed, remainder, oscillation;
    public Vector2 JointAngle(string name) => loose.Single(j => j.Index == Skeleton.FindBone(name)).Angle;
    public void ResetSwing()
    {
        foreach (var j in loose) j.Angle = j.Speed = Vector2.Zero;
        elapsed = remainder = oscillation = lastPace = lastHeading = 0;
        FaceNow(0);
    }
    void Integrate(float pace, float turn, float surge, bool strike, bool sweep, double dt)
    {
        foreach (var j in loose)
        {
            if (j.Gain == 0) continue;
            var p = j.Response;
            float push = MathF.Sign(p.Drag) * surge * p.Impulse;
            // A sudden stop throws the pendant away from the robe. The
            // lateral recoil remains visible even when facing the viewer.
            float stop = Math.Max(-surge, 0);
            if (j.Jade) push = -stop * p.Impulse;
            float sideKick = j.Jade ? stop * p.Impulse * 1.6f : 0;
            float yaw = Math.Clamp(turn, -1.35f, 1.35f);
            j.Speed += new Vector2(push, sideKick + yaw * p.Turn) * j.Gain;
            if (strike) j.Speed += new Vector2(MathF.Sign(p.Drag) * p.Impulse, (sweep ? -1 : 1) * p.Turn * .7f) * j.Gain;
        }
        remainder += dt;
        while (remainder + 1e-10 >= PhysicsStep)
        {
            remainder -= PhysicsStep;
            elapsed += PhysicsStep;
            oscillation += PhysicsStep * (pace > 1 ? 10.47 : pace > 0 ? 7.25 : 3.2);
            const float h = (float)PhysicsStep;
            foreach (var j in loose)
            {
                var p = j.Response;
                float gain = j.Gain;
                if (gain == 0) continue;
                float omega = p.Frequency * (1 + j.Side * .035f) / gain;
                float ripple = MathF.Sin((float)oscillation + j.Side * .8f + p.Offset);
                float flutter = MathF.Sin((float)elapsed * (omega * .33f) + p.Offset);
                Vector2 target = new(p.Drag * pace, (.006f + .019f * pace) * ripple + .005f * flutter);
                j.Speed += ((target * gain - j.Angle) * (omega * omega) - j.Speed * (2 * j.Damping * p.Damping * omega)) * h;
                j.Angle = (j.Angle + j.Speed * h).LimitLength(p.Limit);
                if ((j.Jade || p.Drag < 0) && j.Angle.X > .01f)
                {
                    j.Angle.X = .01f;
                    j.Speed.X = Math.Min(0, j.Speed.X);
                }
            }
        }
    }
    void TurnBone(int index, Quaternion basis, Quaternion offset)
    {
        int p = Skeleton.GetBoneParent(index);
        Quaternion parent = p < 0 ? Quaternion.Identity : Skeleton.GetBoneGlobalPose(p).Basis.Orthonormalized().GetRotationQuaternion();
        Skeleton.SetBonePoseRotation(index, (parent.Inverse() * offset * parent * basis).Normalized());
    }
    // Keep the root on its exact gameplay path. A direction change only affects
    // the visible yaw, with a short lead of the head in the same direction.
    int facing;
    float arc, origin;
    double turnAge, turnDuration;
    public float Heading { get; private set; }
    public void FaceNow(int dir)
    {
        facing = dir;
        Heading = -dir * Mathf.Pi / 4;
        turnAge = turnDuration = 0;
    }
    float FacingLead(int dir, int action, double dt, bool still)
    {
        if (still || action >= 2) FaceNow(dir);
        if (dir != facing)
        {
            if (dt == 0) FaceNow(dir);
            else
            {
                facing = dir;
                origin = Heading;
                arc = Mathf.AngleDifference(origin, -dir * Mathf.Pi / 4);
                // Resolve an exact about-face via the near side, independent
                // of rounding at +/- PI. Retarget from the rendered pose.
                if (Math.Abs(Math.Abs(arc) - Mathf.Pi) < .0001f)
                    arc = Mathf.Sin(origin) > 0 ? -Mathf.Pi : Mathf.Pi;
                turnAge = 0;
                turnDuration = (1 + Math.Abs(arc) / (Mathf.Pi / 4)) / 30.0;
            }
        }
        if (turnDuration == 0) return 0;
        turnAge += dt;
        if (turnAge + 1e-7 >= turnDuration) { FaceNow(dir); return 0; }
        float u = (float)(turnAge / turnDuration);
        Heading = origin + arc * u * (2 - u);
        return Mathf.Clamp((origin + arc - Heading) * .28f, -.24f, .24f);
    }
    void LiftGaze(float heading, float lead)
    {
        // Match the overhead presentation. Keep hanging hair close to gravity
        // while the face looks up and turns a little towards profile views.
        baseHead = Skeleton.GetBonePoseRotation(head);
        baseHair = Skeleton.GetBonePoseRotation(hair);
        float lift = Mathf.DegToRad(13);
        float side = Mathf.Sin(heading);
        float turn = -side * Mathf.DegToRad(10 + 12 * side * side) + lead;
        TurnBone(head, baseHead, new Quaternion(Vector3.Up, turn) * new Quaternion(Vector3.Right, -lift));
        TurnBone(hair, baseHair, new Quaternion(Vector3.Right, lift * .88f));
    }
    public void Pose(int dir, int action, double dt, bool run, bool inertia, double? seek = null)
    {
        // Restore before sampling so even unkeyed bones cannot integrate drift.
        if (applied)
        {
            Skeleton.SetBonePoseRotation(head, baseHead);
            Skeleton.SetBonePoseRotation(hair, baseHair);
            Skeleton.SetBonePose(blade, baseSword);
            foreach (var j in loose) Skeleton.SetBonePoseRotation(j.Index, j.Base);
        }
        int next = action == 1 && run ? Run : action;
        bool change = Clip != next;
        if (change)
        {
            // Draw, the four strokes and Return share authored boundary poses.
            // Only blend into Draw while the sword is still locked in the sheath.
            double blend = seek.HasValue ? 0 : action == Draw ? .08 : action >= 2 ? 0 : action == 0 ? .16 : .115;
            Player.Play(animations[next], blend);
            Clip = next;
        }
        if (seek.HasValue) Player.Seek(seek.Value, true);
        else Player.Advance(dt);
        baseSword = Skeleton.GetBonePose(blade);
        if (!calibrated) { dock = SwordInSheath; calibrated = true; }
        bool stowed = action < 2 || action == Draw && Player.CurrentAnimationPosition < 7.0 / 60
            || action == Return && Player.CurrentAnimationPosition >= 20.0 / 60;
        if (stowed)
        {
            // Sword_R and sheath have different parents. Blending their local
            // keys independently does not preserve a rigid relationship.
            Skeleton.SetBoneGlobalPose(blade, Skeleton.GetBoneGlobalPose(sheath) * dock);
        }
        float lead = FacingLead(dir, action, dt, seek.HasValue);
        float heading = Heading;
        actor.Rotation = new Vector3(0, heading, 0);
        LiftGaze(heading, lead);
        float pace = action == 1 ? (run ? 1.8f : 1) : 0;
        float turn = Mathf.AngleDifference(lastHeading, heading);
        float surge = pace - lastPace;
        lastHeading = heading; lastPace = pace;
        Sway = 0;
        if (inertia && dt > 0) Integrate(pace, turn, surge, change && action is >= 2 and <= 5, action == 5, dt);
        foreach (var j in loose)
        {
            j.Base = Skeleton.GetBonePoseRotation(j.Index);
            if (!inertia || j.Gain == 0)
            {
                // A paused wardrobe preview may hide a joint, but cannot advance
                // or discard its spring state until simulation time resumes.
                if (dt > 0) j.Angle = j.Speed = Vector2.Zero;
                continue;
            }
            // Scaling the output rather than the oscillator makes a paused
            // preview reversible and preserves the motion of adjacent pieces.
            Vector2 offset = j.Scale == 1 ? j.Angle : (j.Angle * j.Scale).LimitLength(j.Response.Limit);
            if (j.Jade || j.Response.Drag < 0) offset.X = Math.Min(.01f, offset.X);
            Sway = Math.Max(Sway, offset.Length());
            // Convert model-space swing into the parent frame, preserving the clip twist.
            Quaternion delta = new Quaternion(Vector3.Right, offset.X) * new Quaternion(Vector3.Back, offset.Y);
            TurnBone(j.Index, j.Base, delta);
        }
        applied = true;
    }
}













