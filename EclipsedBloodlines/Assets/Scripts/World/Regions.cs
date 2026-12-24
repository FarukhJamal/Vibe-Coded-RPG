using System;
using System.Collections.Generic;
using UnityEngine;
namespace EB
{
    /// Authored regions. Each entry: palette + layout strokes + dressing + vista cameras for screenshots.
    public partial class Region
    {
        public string id, name, sub; public float size = 180; public Palette palette = new(); public Action<WorldBuilder> layout; public Vector3 start; public float startYaw; public (Vector3 pos, Vector3 look, float fov)[] vistas = Array.Empty<(Vector3, Vector3, float)>();
        public WorldBuilder Build() { Atmosphere.I.Apply(palette); var w = new WorldBuilder(id, size, Mathf.Abs(id.Length * 31 + id[0] * 7 + id[1])); w.region = this; layout(w); w.Finish(); Ambient.Region(w.root, palette); return w; }
    }
    public static partial class Regions
    {
        public static readonly Dictionary<string, Region> All = new(); const float N = float.NaN;
        static Region Add(Region r) => All[r.id] = r;
        static Regions() { Moonveil(); Mirror(); Blossomwind(); Emerald(); Hollowroot(); Scarlet(); MapleCourt(); Ironheart(); Crimson(); Ashen(); Heights(); Citadel(); Twinbridge(); Origins(); }
        static readonly string[] Trees = { "tree_a", "tree_b", "tree_c", "tree_a" }, Undergrowth = { "bush", "bush", "fern", "bush_flower" };

        static Look Folk(string race, string cls, bool fem, int v, string outfit, Action<Look> f = null) { var l = Looks.Make(Race.Get(race), ClassDef.Get(cls), fem, v); l.outfit = outfit; l.weapon = l.offhand = ""; f?.Invoke(l); return l; }

        static void Moonveil() => Add(new Region
        {
            id = "moonveil", name = "Moonveil Sanctuary", sub = "Neutral ground, and always a kettle on", size = 190, start = new(0, 0, -52), startYaw = 0,
            palette = new Palette(),
            vistas = new[] { (new Vector3(-1, 2.1f, -23), new Vector3(1.5f, 4.2f, 10), 52f), (new Vector3(0, 3.2f, -60), new Vector3(0, 4.5f, 0), 48f), (new Vector3(-14, 5, 20), new Vector3(3, 4, 46), 58f), (new Vector3(34, 14, -30), new Vector3(-6, 2, 14), 55f), (new Vector3(-22, 2, -26), new Vector3(-34, 2.5f, -4), 55f) },
            layout = w =>
            {
                w.hill = 1.7f; w.wall = 30; w.wallStart = .66f;
                w.Level(0, -2, 13, 0, 8, false); w.Level(-20, 10, 9, .5f, 8); w.Level(20, 9, 11, 1.1f, 9); w.Level(0, 44, 14, 3.4f, 9); w.Level(44, -16, 10, .6f, 8); w.Level(-44, 26, 9, 2.4f, 8);
                w.Road(0, 4.2f, 0, -72, .2f, 1, -48, .1f, -1.5f, -28, 0, 0, -8, 0, 2, 12, .4f, 0, 26, 2.2f, 0, 36, 3.4f); w.Road(0, 2.6f, 0, -4, 0, -9, 0, .1f, -20, 3, .4f); w.Road(0, 2.8f, 1, -3, 0, 11, -2, .4f, 20, 1.5f, 1); w.Road(0, 3.2f, 0, -10, 0, 22, -16, .3f, 44, -18, .6f, 74, -22, .5f); w.Road(1, 2.8f, -4, -8, 0, -22, -12, .3f, -42, 0, .9f, -56, 12, 1.8f, -78, 16, 2); w.Road(1, 2.2f, -20, 12, .5f, -34, 20, 1.8f, -44, 26, 2.4f);
                w.Pond(-33, -22, 9, -.5f, 1.8f, 1.35f, 20); w.Stream(3.4f, 1.1f, -40, 62, 5.5f, -30, 44, 2.6f, -29, 28, 1f, -33, 8, .2f, -34, -12, -.5f); w.Commit();
                w.Put("shrine_main", 21, 13, 200, 1.08f, -.1f, 8); w.Put("house_small", -20, 14, 158, 1.1f, 0, 7); w.Put("fusion_shrine", 0, 46, 180, 1, 0, 11); w.Put("torii", 0, -44, 180, 1.05f, 0, 0); w.Put("torii", 0, 29, 180, .85f, 0, 0); w.Put("house_small", 45, -8, 190, 1, 0, 7); w.Put("storehouse", 54, -28, 300, 1, 0, 5); w.Put("pagoda", -46, 34, 150, 1, -.1f, 8);
                w.Put("bridge", -33.5f, 4, 62, 1, .1f, 0); w.Put("giant_tree", -62, -2, 0, 1.25f, -.2f, 6); w.Put("giant_tree", 60, 32, 90, 1.35f, -.2f, 6); w.Put("giant_tree", 30, 62, 40, 1.2f, -.2f, 6);
                w.Put("owl", -4.2f, -14, 170, 1.15f, 4.4f, -17.5f, 195, 1, 9, -11, 220, .8f, -10, -9.5f, 150, .9f, -4.5f, 24, 180, 1.1f, 4.5f, 24, 180, 1.1f, 13, 0, 200, .7f); w.Put("fox_statue", -5, -42, 180, .95f, 5, -42, 180, .95f); w.Put("ruin_arch", -13, 56, 150, 1); 
                w.StoneLantern(-3.4f, -30); w.StoneLantern(3.2f, -30); w.StoneLantern(-4, 14); w.StoneLantern(5.2f, 14); w.StoneLantern(-11, 6); w.StoneLantern(11, 3); w.Lantern(-3.2f, -22, 0); w.Lantern(8, -20, 90); w.Lantern(38, -20, 0); w.Lantern(-26, -8, 180); w.Lantern(-39, 20, 0);
                w.Put("stall", 40, -24, 0, 1); w.Put("weapon_rack", 34, -11, 200, 1); w.Put("dummy", 30, -8, 200, 1, 27, -10, 180, 1); w.Put("crate", 57, -20, 20, 1, 58, -19, 50, .8f); w.Put("sake", 49, -22, 200, 1); w.Put("barrel", 50.5f, -23, 0, 1); w.Put("banner", 36, -21, 180, 1, 47, -21, 180, 1, -3, -46, 180, 1, 3.4f, -46, 180, 1); w.Put("well", -12, -26, 30, 1);
                foreach (var (x, z) in new[] { (-3f, 2f), (3.5f, 3f), (7f, -14f), (-7f, -4f) }) w.Put("slabs", x, z, w.R(0, 180), 1, .02f, 0);
                w.Waterfall(new Vector3(-40, 15, 66), new Vector3(.45f, 0, -1), 5, 10);
                w.Put("rock_b", -46, 60, 0, 1.6f, -33, 66, 60, 1.7f, -26, -30, 40, .8f, -42, -14, 120, .9f); w.Put("cherry_a", 11, 22, 0, 1.15f, -10, 32, 60, 1.1f, 33, 2, 40, 1f, -30, 8, 10, .9f); w.Put("lilypads", -33, -24, 0, 1.3f, -36, -18, 60, 1.1f, -29, -28, 90, 1); w.Put("bamboo", 32, 22, 0, 1, 35, 19, 60, 1.1f, 30, 26, 120, 1, 37, 24, 200, .9f);
                w.Scatter(new[] { "tree_a", "tree_c", "tree_b" }, 34, 4.4f, .85f, 1.3f, (x, z) => new Vector2(x, z + 6).magnitude > 30); w.Scatter(Undergrowth, 130, 1.5f, .8f, 1.5f, (x, z) => new Vector2(x, z).magnitude > 13); w.Scatter(new[] { "flowers" }, 190, .8f, .8f, 1.35f, null, .4f, .7f, .3f, 0); w.Scatter(new[] { "rock_a", "rock_c" }, 34, 1.6f, .25f, .75f, null, .8f); w.Scatter(new[] { "mushrooms" }, 22, 1, .5f, .9f, (x, z) => new Vector2(x, z).magnitude > 34);
                w.Forest(new[] { "tree_a", "tree_b", "tree_far", "tree_b" }, 330, .72f, 1f, 2.7f, 1.1f, 1.9f);
            }
        })
            .Lamp("lamp_moon", "Moonveil Lamp", 6.5f, -7, 220).Lamp("lamp_gate", "Pilgrim's Lamp", -7, -50, 90)
            .Npc("ume", 5.5f, 37, 190, "npc_calm", "fuse", () => Folk("revenant", "mage", true, 1, "kimono", l => { l.hair = "hime"; l.hairCol = "f4e8ff"; l.cloth = "4a2f7a,f0e6f8,e8b860,2a1f48,ff9ad0"; l.hat = ""; l.mark = 4; l.markCol = "c080ff"; l.eye = "ff80e0"; }))
            .Npc("hanae", 40, -21.6f, 180, "npc_hip", "shop", () => Folk("goblin", "ranger", true, 1, "villager", l => { l.hat = "kasa"; l.hair = "braids"; l.cloth = "b0503a,f0dcb8,e0a83a,5a3a3a,e8c050"; }))
            .Npc("hagga", 34, -8.5f, 200, "npc_hammer", "forge", () => Folk("dwarf", "berserker", true, 0, "smith", l => { l.beard = ""; l.hair = "braids"; }))
            .Npc("genji", 28.5f, -12.5f, 330, "npc_cross", "train", () => Folk("human", "monk", false, 4, "kimono", l => { l.hair = "topknot"; l.hairCol = "e8e4e8"; l.beard = "full"; l.cloth = "3a4a5a,e8e0d0,8a7a50,2a323c,a83a3a"; }))
            .Npc("koto", -3, -11, 160, "npc_wave", "", () => Folk("kitsune", "mage", true, 1, "villager", l => { l.tail = "fox1"; l.height = .88f; l.hair = "buns"; l.cloth = "d8603a,f8ecd8,e8c050,8a3a2a,f0e0c0"; }))
            .Npc("yuki", 2.2f, 8.5f, 185, "npc_calm", "", () => Champion.Look("yuki_a"), "!party:yuki,!q:f01=0")
            .Npc("ren", -9.5f, -24f, 120, "npc_calm", "", () => Champion.Look("ren_a"), "ally:ren,!party:ren")
            .Npc("sylvara", -24f, -14f, 60, "npc_calm", "", () => Champion.Look("sylvara_a"), "ally:sylvara,!party:sylvara")
            .Npc("bram", 31.5f, -5.5f, 200, "npc_hip", "", () => Champion.Look("bram_a"), "ally:bram,!party:bram")
            .Npc("nix", 46f, -20.5f, 200, "npc_wave", "", () => Champion.Look("nix_a"), "ally:nix,!party:nix")
            .Npc("kurogane", 3.4f, -41f, 160, "npc_cross", "", () => Champion.Look("kurogane_a"), "ally:kurogane,!party:kurogane")
            .Npc("gorath", 23f, -6f, 220, "npc_sit", "", () => Champion.Look("gorath_a"), "ally:gorath,!party:gorath")
            .Npc("seraphine", 8.5f, 25f, 200, "npc_calm", "", () => Champion.Look("seraphine_a"), "ally:seraphine,!party:seraphine")
            .Npc("akuma", -14f, 8f, 150, "npc_cross", "", () => Champion.Look("akuma_a"), "ally:akuma,!party:akuma")
            .Npc("aurelia", -7.5f, 28f, 160, "npc_calm", "", () => Champion.Look("aurelia_a"), "ally:aurelia,!party:aurelia")
            .Npc("ryujin", -41f, 19f, 120, "npc_cross", "", () => Champion.Look("ryujin_a"), "ally:ryujin,!party:ryujin")
            .Npc("kael", 9f, 36f, 220, "npc_sit", "", () => Champion.Look("kael_a"), "ally:kael,!party:kael")
            .Arena("g_yuki", -46, 22, 130, 15, 4, "npc_calm", "q:f01=0")
            .Camp("m_first", -14, -27, 1, "hollow", "", true).Camp("m_bridge", -45, 1, 1, "hollow hollow hollow_archer").Camp("m_east", 60, -14, 2, "hollow hollow_spear").Camp("m_south", 16, -58, 1, "wolf wolf")
            .Chest("m1", -10, 38, 160, "dew*2 coin:35").Chest("m2", 60, -31, 300, "ore coin:30").Chest("m3", -60, 6, 90, "c_owl coin:20", true).Chest("m4", 14, 52, 200, "ink*2 ore", true)
            .Stele("flame", -14, -18, 160).Stele("severance", 15, 28, 210).Spot("voice", -4.5f, 38, "stele", "Lay your hand on the shrine stone", "q:m00=2", "", "Twelve voices, all at once, each of them asking a different question. Then one of them asks for you.", .8f, 170)
            .Spot("owl1", -10, -9.5f, "", "Lift the spirit lantern", "q:s02=0", "", "It is cold, and it weighs nothing, and it leans towards the stair.").Spot("owl2", 4.5f, 24, "", "Lift the spirit lantern", "q:s02=1", "", "This one leans west, over the water. Someone small is humming.")
            .Spot("redcup", -34, -10, "sake", "Look under the willow", "q:s02=2", "", "Two cups, set out for tea. One has been filled every month for a very long time. The other has been emptied.")
            .Exit("emerald", -78, 16, 270, "Emeraldspirit Forest", "yuki_met", "Yuki asked you to speak with her before you take a road.").Exit("blossomwind", 0, -74, 180, "Blossomwind Village", "yuki_met", "Yuki asked you to speak with her before you take a road.").Exit("scarlet", 74, -22, 90, "Scarlet Blade Province", "yuki_met", "Yuki asked you to speak with her before you take a road.").Exit("citadel", -13, 54, 330, "The Eclipse Citadel", "act3", "The arch is only an arch. Something on the other side is waiting for you to know enough.")
            .With(r => { r.music = "moonveil"; r.ambience = "forest"; r.ambience2 = "water"; r.lv = 1; r.people = "kitsune"; r.tip = "Owl statues always face something worth finding."; });
    }
}
