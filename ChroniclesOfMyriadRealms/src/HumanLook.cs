using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Text.Json;
using System.Text.Json.Serialization;
using Godot;

// Persistent choices use part IDs, independent of GLB mesh names and UI order.
[JsonUnmappedMemberHandling(JsonUnmappedMemberHandling.Disallow)]
internal sealed record HumanLook
{
    [JsonRequired] public int Version { get; init; } = 2;
    [JsonRequired] public string Face { get; init; } = "face.f";
    [JsonRequired] public string Hair { get; init; } = "hair.long";
    [JsonRequired] public string Robe { get; init; } = "robe.white";
    [JsonRequired] public string Charm { get; init; } = "charm.jade";
    [JsonRequired] public bool Motion { get; init; } = true;
    [JsonRequired] public bool HairSwing { get; init; } = true;
    [JsonRequired] public bool RobeSwing { get; init; } = true;
    [JsonRequired] public bool CharmSwing { get; init; } = true;
    public int HairLevel { get; init; } = 1;
    public int RobeLevel { get; init; } = 1;
    public int CharmLevel { get; init; } = 1;
    public int Level(int group) => group switch
    {
        0 => HairLevel,
        1 => RobeLevel,
        2 => CharmLevel,
        _ => throw new ArgumentOutOfRangeException(nameof(group))
    };
    public HumanLook WithLevel(int group, int level) => group switch
    {
        0 => this with { HairLevel = level },
        1 => this with { RobeLevel = level },
        2 => this with { CharmLevel = level },
        _ => throw new ArgumentOutOfRangeException(nameof(group))
    };
    public static readonly HumanLook Default = new();

    internal sealed record Part(string Id, string Label, string Mesh, string Anchor, float Gain = 1, float Damping = 1);
    public static readonly Part[][] Slots =
    [
        [new("face.f","女修","FaceF","head"), new("face.m","男修","FaceM","head")],
        [new("hair.long","披发","HairLong","head"),new("hair.pony","马尾","HairPony","head",1.25f)],
        [new("robe.white","月白","RobeWhite","chest"),new("robe.jade","青玉","RobeJade","chest",.91f),new("robe.plum","墨梅","RobePlum","chest",.75f,1.08f)],
        [new("charm.none","不佩","","",0),new("charm.jade","玉佩","Pendant","pendant"),new("charm.sachet","香囊","Sachet","pendant",.81f,1.28f)]
    ];
    public string Id(int row) => row switch { 0 => Face, 1 => Hair, 2 => Robe, 3 => Charm, _ => throw new ArgumentOutOfRangeException(nameof(row)) };
    public Part Selected(int row) => Array.Find(Slots[row], option => option.Id == Id(row)) ?? throw new InvalidDataException("外观编号不匹配");
    public HumanLook WithPart(int row, int position)
    {
        string id = Slots[row][position].Id;
        return row switch { 0 => this with { Face = id }, 1 => this with { Hair = id }, 2 => this with { Robe = id }, _ => this with { Charm = id } };
    }
    public static HumanLook FromSlots(int sex, int hair, int robe, int charm) =>
        Default.WithPart(0, sex).WithPart(1, hair).WithPart(2, robe).WithPart(3, charm);
    public static void ValidateRig(Skeleton3D skeleton, IReadOnlyDictionary<string, MeshInstance3D> meshes)
    {
        void Mesh(string name, string anchor)
        {
            if (!meshes.TryGetValue(name, out var part) || part.Mesh == null || part.Mesh.GetSurfaceCount() == 0 ||
                part.Skin == null || part.GetNodeOrNull<Skeleton3D>(part.Skeleton) != skeleton)
                throw new InvalidDataException($"部件缺失或未绑定共用骨架 · {name}");
            int joint = skeleton.FindBone(anchor);
            if (joint < 0 || !Enumerable.Range(0, part.Skin.GetBindCount()).Any(i =>
                part.Skin.GetBindBone(i) == joint || part.Skin.GetBindName(i) == anchor))
                throw new InvalidDataException($"骨骼挂点不匹配 · {name} / {anchor}");
        }
        var ids = new HashSet<string>();
        foreach (var entry in Slots.SelectMany(row => row))
        {
            if (!ids.Add(entry.Id)) throw new InvalidDataException("外观编号重复");
            if (entry.Mesh.Length > 0) Mesh(entry.Mesh, entry.Anchor);
        }
        Mesh("Body", "spine"); Mesh("Sword", "Sword_R"); Mesh("Scabbard", "sheath");
        int cover = skeleton.FindBone("sheathCover");
        if (cover < 0 || skeleton.GetBoneParent(cover) != skeleton.FindBone("sheath"))
            throw new InvalidDataException("鞘盖挂点不匹配");
    }
    public void Remember(string path)
    {
        string tmp = path + ".tmp";
        File.WriteAllText(tmp, JsonSerializer.Serialize(this, new JsonSerializerOptions { WriteIndented = true }));
        File.Move(tmp, path, true);
    }
    public static HumanLook Recall(string path, string? legacy = null)
    {
        bool old = legacy != null && !File.Exists(path);
        if (old) path = legacy!;
        if (new FileInfo(path).Length > 8192) throw new InvalidDataException("外观文件过长");
        using var json = JsonDocument.Parse(File.ReadAllText(path));
        var look = json.Deserialize<HumanLook>();
        if (look == null || look.Version != (old ? 1 : 2)) throw new InvalidDataException("外观版本无效");
        var keys = new HashSet<string>();
        foreach (var field in json.RootElement.EnumerateObject())
            if (!keys.Add(field.Name)) throw new InvalidDataException("衣冠属性重复");
        foreach (string key in new[] { nameof(HairLevel), nameof(RobeLevel), nameof(CharmLevel) })
            if (keys.Contains(key) == old) throw new InvalidDataException("随动幅度版本不匹配");
        for (int group = 0; group < 3; group++)
            if (look.Level(group) is < 0 or > 2) throw new InvalidDataException("随动幅度无效");
        for (int row = 0; row < Slots.Length; row++) look.Selected(row);
        return look with { Version = 2 };
    }
}
