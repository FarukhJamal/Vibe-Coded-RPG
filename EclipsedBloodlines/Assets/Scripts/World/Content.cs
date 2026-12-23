using System;
using System.Collections.Generic;
using UnityEngine;
namespace EB
{
    public class Lamp { public string id, name; public float x, z, yaw; } public class NpcDef { public string id, clip = "npc_calm", when = "", role = ""; public float x, z, yaw; public Func<Look> look; public bool sheathed = true; }
    public class Camp { public string id, when = ""; public float x, z, r = 3.5f; public string[] foes; public int lv = 1; public bool once; } public class Arena { public string foe, when = "", clip = "npc_calm"; public float x, z, yaw = 180, r = 15; public int lv = 1; public bool optional; }
    public class Chest { public string id, loot; public float x, z, yaw; public bool secret; } public class Spot { public string id, prefab = "", label = "Examine", lore = "", when = "", need = "", needMsg = "", text = ""; public float x, z, yaw, scale = 1, up; public string[] fx = Array.Empty<string>(); public bool once = true, glow = true; } public class Exit { public string to, lamp = "", label = "", need = "", msg = ""; public float x, z, yaw; }
    public partial class Region
    {
        public readonly List<Lamp> lamps = new(); public readonly List<NpcDef> npcs = new(); public readonly List<Camp> camps = new(); public readonly List<Arena> arenas = new(); public readonly List<Chest> chests = new(); public readonly List<Spot> spots = new(); public readonly List<Exit> exits = new(); public string music = "", ambience = "forest", ambience2 = null, surface = "grass", tip = ""; public int lv = 1; public string people = "";
        public float fall = -999; public Region With(Action<Region> f) { f(this); return this; }
        public Region Lamp(string id, string name, float x, float z, float yaw = 180) { lamps.Add(new Lamp { id = id, name = name, x = x, z = z, yaw = yaw }); return this; }
        public Region Npc(string id, float x, float z, float yaw, string clip, string role, Func<Look> look, string when = "") { npcs.Add(new NpcDef { id = id, x = x, z = z, yaw = yaw, clip = clip, role = role, look = look, when = when }); return this; }
        public Region Camp(string id, float x, float z, int lv, string foes, string when = "", bool once = false) { camps.Add(new Camp { id = id, x = x, z = z, lv = lv, foes = foes.Split(' '), when = when, once = once }); return this; }
        public Region Arena(string foe, float x, float z, float yaw, float r, int lv, string clip = "npc_calm", string when = "", bool optional = false) { arenas.Add(new Arena { foe = foe, x = x, z = z, yaw = yaw, r = r, lv = lv, clip = clip, when = when, optional = optional }); return this; }
        public Region Chest(string id, float x, float z, float yaw, string loot, bool secret = false) { chests.Add(new Chest { id = id, x = x, z = z, yaw = yaw, loot = loot, secret = secret }); return this; }
        public Region Stele(string lore, float x, float z, float yaw = 180, string prefab = "stele", float scale = 1) { spots.Add(new Spot { id = "lore_" + lore, lore = lore, x = x, z = z, yaw = yaw, prefab = prefab, scale = scale, label = "Read", once = false, glow = false }); return this; }
        public Region Spot(string id, float x, float z, string prefab, string label, string when, string fx, string text = "", float scale = 1, float yaw = 180, string need = "", string needMsg = "", float up = 0, bool once = true) { spots.Add(new Spot { id = id, x = x, z = z, prefab = prefab, label = label, when = when, fx = fx.Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries), text = text, scale = scale, yaw = yaw, need = need, needMsg = needMsg, up = up, once = once }); return this; }
        public Region Exit(string to, float x, float z, float yaw, string label, string need = "", string msg = "") { exits.Add(new Exit { to = to, x = x, z = z, yaw = yaw, label = label, need = need, msg = msg }); return this; }
    }
}
