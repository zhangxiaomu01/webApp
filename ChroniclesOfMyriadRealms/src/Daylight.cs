using System;
using System.Collections.Generic;
using Godot;
using static World;

public partial class Main
{
    // T chooses a lighting preview only. Simulation time and daily schedules keep running.
    static readonly (int X, int Y, string Name)[] LightStops =
    [
        (59,49,"桥西"),(63,49,"桥灯"),(54,46,"檐下"),(54,44,"丹房"),(62,52,"竹影")
    ];
    const float BridgeLampDepth = 49.8f * S;
    readonly record struct Lamp(Vector2 Flame, float Radius, float Energy, bool Pool = false, float Depth = 0);
    readonly List<Lamp> lanterns = new();
    GradientTexture2D halo = null!;
    float nightFactor, duskFactor, lampFactor, shadeFactor;
    Vector2 localLight;
    void BuildLanterns()
    {
        lanterns.Clear();
        halo = new GradientTexture2D
        {
            Width = 256,
            Height = 256,
            Fill = GradientTexture2D.FillEnum.Radial,
            FillFrom = new(.5f, .5f),
            FillTo = new(1, .5f),
            Gradient = new Gradient
            {
                Offsets = [0, .18f, .38f, .68f, 1],
                Colors = [Colors.White, new(1, 1, 1, .84f), new(1, 1, 1, .48f), new(1, 1, 1, .15f), new(1, 1, 1, 0)]
            }
        };
        foreach (float x in new[] { 62.79f, 70.18f }) lanterns.Add(new(new(x * S, 48.58f * S), 118, 1, Depth: BridgeLampDepth));
        foreach (var b in Courts)
        {
            Vector2 door = Mid(b.Door);
            if (b.Art == "homes") lanterns.Add(new(door + new Vector2(-74, -7), 100, .87f, Depth: door.Y + 28));
            else
            {
                lanterns.Add(new(door + new Vector2(-89, -7), 97, .78f, Depth: door.Y + 26));
                lanterns.Add(new(door + new Vector2(46, -7), 97, .78f, Depth: door.Y + 26));
            }
            lanterns.Add(new(Mid(Cell(b.X + b.Width / 2, b.Y + b.Height / 2)), b.Width * 13, .67f, true));
        }
        lanterns.Add(new(Mid(Cell(52, 44)) + new Vector2(-9, -2), 112, 1));
        foreach (int x in new[] { 49, 60 }) lanterns.Add(new(Mid(Cell(x, 45)) + new Vector2(x == 49 ? 10 : -10, 9), 77, .72f));
    }
    void VisitLightStop(int index)
    {
        var p = LightStops[index];
        if (!w.Walk(Cell(p.X, p.Y))) return;
        motionHeld.Clear(); travelError = Vector2.Zero;
        running = false; queuedStroke = -1;
        motionPhase = motionClip = motionDir = 0;
        w.Hero = Cell(p.X, p.Y); visual = camera = Mid(w.Hero);
        rig.ResetSwing();
        rig.Pose(0, 0, 0, false, inertia, 0);
    }
    static (float Night, float Dusk) NaturalLight(float minute, int season)
    {
        // Longer summer days, shorter winter ones. Midnight rests on the same plateau.
        float shift = season switch { 1 => 40, 2 => -14, 3 => -40, _ => 0 };
        float night = 1 - Mathf.SmoothStep(240 - shift, 420 - shift, minute) + Mathf.SmoothStep(1005 + shift, 1200 + shift, minute);
        float dawn = 1 - Mathf.SmoothStep(0, 87, Math.Abs(minute - (336 - shift)));
        float dusk = 1 - Mathf.SmoothStep(0, 87, Math.Abs(minute - (1080 + shift)));
        return (night, Math.Max(.61f * dawn, dusk));
    }
    void UpdateEnvironment()
    {
        (nightFactor, duskFactor) = lighting switch
        {
            1 => (.30f, 1f),
            2 => (1f, 0f),
            _ => NaturalLight(w.Minute + (float)pass, w.Season)
        };
        shadeFactor = 0;
        var feet = BridgePosition(visual) + new Vector2(0, 14);
        foreach (var b in Courts)
        {
            float x = Math.Min(feet.X - b.X * S, (b.X + b.Width) * S - feet.X);
            float y = Math.Min(feet.Y - b.Y * S, (b.Y + b.Height) * S - feet.Y);
            float side = Mathf.SmoothStep(-10, 26, x);
            float shelter = side * Mathf.SmoothStep(-46, -10, y);
            float roof = side * (1 - Mathf.SmoothStep(0, 65, Math.Abs(y + 7)));
            shadeFactor = Math.Max(shadeFactor, .59f * shelter + .40f * roof);
        }
        var chest = feet - new Vector2(0, 33);
        float unlit = 1;
        localLight = Vector2.Zero;
        foreach (var lamp in lanterns)
        {
            Vector2 offset = lamp.Flame - chest;
            if (offset.LengthSquared() >= lamp.Radius * lamp.Radius) continue;
            float power = (1 - Mathf.SmoothStep(0, lamp.Radius, offset.Length())) * lamp.Energy;
            unlit *= 1 - power;
            localLight += offset * (power / lamp.Radius);
        }
        lampFactor = (1 - unlit) * nightFactor;
        rig.Light(nightFactor, duskFactor, shadeFactor, lampFactor, localLight);
    }
    void GroundRig(Vector2 feet)
    {
        // Shadow direction turns away from the local light as the actor passes it.
        Vector2 cast = new Vector2(6 + 6 * duskFactor, 3) * (1 - nightFactor) * (1 - shadeFactor) - localLight * nightFactor * 20;
        float amount = (1 - nightFactor) * (.66f - .34f * shadeFactor) + lampFactor;
        for (int i = 7; i > 0; i--)
        {
            float t = i / 7f;
            DrawEllipse(feet + new Vector2(0, -2) + cast * t, 10 - t * 3, 4 - t, new Color(.06f, .07f, .13f, .072f * amount));
        }
        for (int r = 14; r >= 6; r -= 2) DrawEllipse(feet + new Vector2(0, -2), r, r * .32f, new Color("1e100e25"));
    }
    void DrawAir(Color season)
    {
        // This is the only night exposure. The rig's own lights change hue and
        // rim highlights, rather than multiplying by the night factor again.
        if (season.A > 0) Box(0, 0, 1440, 840, season);
        if (duskFactor > 0) Box(0, 0, 1440, 840, new Color(.95f, .47f, .19f, .17f * duskFactor));
        if (nightFactor <= 0) return;
        Box(0, 0, 1440, 840, new Color(.027f, .069f, .19f, .42f * nightFactor));
        foreach (var lamp in lanterns)
        {
            Vector2 at = Project(lamp.Flame);
            float r = lamp.Radius * zoom;
            if (at.X < -r || at.X > 1440 + r || at.Y < -r || at.Y > 840 + r) continue;
            float power = nightFactor * lamp.Energy;
            void Glow(float radius, Color color)
            {
                Vector2 extent = new(radius * zoom, radius * zoom);
                DrawTextureRect(halo, new Rect2(at - extent, extent * 2), false, color);
            }
            Glow(lamp.Radius, new Color(1, .685f, .32f, .185f * power));
            if (lamp.Pool) continue;
            // Suppress a flame only when its post is behind the passer-by.
            float Occlusion(Vector2 actor)
            {
                actor = BridgePosition(actor);
                if (actor.Y + 14 <= lamp.Depth) return 1;
                var delta = lamp.Flame - actor;
                return Mathf.SmoothStep(8, 22, new Vector2(delta.X, delta.Y - Math.Clamp(delta.Y, -39, 3)).Length());
            }
            power *= Occlusion(visual);
            for (int i = 0; i < Local && power > .001f; i++) power *= Occlusion(Citizen(i));
            Glow(30, new Color(1, .79f, .4f, .63f * power));
            Glow(9, new Color(1, .95f, .77f, .96f * power));
        }
    }
}

