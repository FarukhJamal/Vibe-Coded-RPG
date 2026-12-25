using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;
namespace EB
{
    [Serializable] public class Stack { public string id; public int n; }
    [Serializable] public class QuestState { public string id; public int stage, count; public bool done; }
    [Serializable] public class SaveData
    {
        public int version = 2; public string name = "Nameless", race = "human", cls = "samurai"; public Look look = new(); public int level = 1, coin = 40; public float xp, hp = 1, mana = 1; public List<string> bloods = new(), fusions = new(), flags = new(), seen = new(), lamps = new(); public string form = ""; public List<Stack> bag = new(), ranks = new(), upgrades = new(), rep = new(); public string weapon = "", weapon2 = "", head = "", torso = "", arms = "", legs = "", feet = "", acc1 = "", acc2 = "", armor = "", charm = "", mask = ""; public bool hideHead; public List<QuestState> quests = new(); public string tracked = "", region = "moonveil", lamp = "", ending = ""; public float x, z, yaw, time; public int kills, deaths; public string stamp = "";
        // ---- small helpers over the lists ----------------------------------------------------
        public bool Flag(string f) => flags.Contains(f); public void Set(string f) { if (!flags.Contains(f)) flags.Add(f); } public bool Seen(string f) => seen.Contains(f); public void See(string f) { if (!seen.Contains(f)) seen.Add(f); }
        static int N(List<Stack> l, string id) => l.FirstOrDefault(s => s.id == id)?.n ?? 0; static void Add(List<Stack> l, string id, int n) { var s = l.FirstOrDefault(q => q.id == id); if (s == null) l.Add(s = new Stack { id = id }); s.n += n; if (s.n <= 0) l.Remove(s); }
        public int Count(string item) => N(bag, item); public void Give(string item, int n = 1) => Add(bag, item, n); public int Rank(string ability) => N(ranks, ability); public void RankUp(string a) => Add(ranks, a, 1); public int Plus(string item) => N(upgrades, item); public void Upgrade(string i) => Add(upgrades, i, 1); public int Did(string deed) => N(rep, "deed:" + deed); public void Deed(string deed) => Add(rep, "deed:" + deed, 1); public int Rep(string people) => N(rep, people); public void AddRep(string p, int n) => Add(rep, p, n);
        public Race Race => EB.Race.Get(race); public ClassDef Class => ClassDef.Get(cls); public Fusion Form => string.IsNullOrEmpty(form) ? null : Fusion.Get(form); public float XpNeed => 60 + 45 * level + 11 * level * level;
        public IEnumerable<(string slot, Item it)> Worn() { foreach (var (s, id) in new[] { ("weapon", weapon), ("head", head), ("torso", torso), ("arms", arms), ("legs", legs), ("feet", feet), ("acc1", acc1), ("acc2", acc2) }) if (Item.Get(id) is { } i) yield return (s, i); }
        public static readonly string[] Slots = { "weapon", "weapon2", "head", "torso", "arms", "legs", "feet", "acc1", "acc2" }; public string Slot(string s) => s switch { "weapon" => weapon, "weapon2" => weapon2, "head" => head, "torso" => torso, "arms" => arms, "legs" => legs, "feet" => feet, "acc1" => acc1, "acc2" => acc2, _ => "" };
        public void Equip(string s, string id) { switch (s) { case "weapon": weapon = id; break; case "weapon2": weapon2 = id; break; case "head": head = id; break; case "torso": torso = id; break; case "arms": arms = id; break; case "legs": legs = id; break; case "feet": feet = id; break; case "acc1": acc1 = id; break; case "acc2": acc2 = id; break; } }
        /// where a thing goes when it is simply put on
        public string Place(Item i) => i.slot != "acc" ? i.slot : acc1 == "" || acc1 == i.id ? "acc1" : acc2 == "" || acc2 == i.id ? "acc2" : "acc1"; public string Wearing(string id) => id == "" ? "" : Slots.FirstOrDefault(s => Slot(s) == id) ?? ""; public void Swap() => (weapon, weapon2) = (weapon2, weapon);
        public Family Arm => Item.Get(weapon)?.Fam ?? Family.Get(Family.Start(cls)); public int Bond => Heritage.Bond(this, Item.Get(weapon)); public string Gift => Bond == 2 ? Item.Get(weapon).people : ""; public Item Held => Item.Get(weapon); public bool Knows(Item i) => i.Fam != null && (i.Fam.Trained(cls) || Heritage.Bond(this, i) == 2); public bool Trained => Arm.Trained(cls) || Bond == 2; public int Order => 1 + Mathf.Clamp(flags.Count(f => f.StartsWith("order:")), 0, 2); public EB.Order Oath => EB.Order.Of(cls); public string Perk => Item.Get(weapon)?.perk ?? "";
        /// 0 light, 1 medium, 2 heavy, averaged over what covers the body
        public float Load => Item.Pieces.Sum(p => Item.Get(Slot(p))?.weight ?? 0) / 4f; public string Heft => Load < .6f ? "Light" : Load < 1.45f ? "Medium" : "Heavy";
        public void Kit() { weapon = $"w_{cls}0"; Give(weapon); foreach (var p in Item.Pieces) { var id = $"s_{cls}_{p[0]}"; if (Count(id) == 0) Give(id); Equip(p, id); } }
        /// journeys begun before equipment had separate pieces
        public void Mend() { if (version >= 2) return; version = 2; string w = weapon, a = armor, c = charm, m = mask; int had = Count(w); Kit(); if (had > 0 && w != "") { if (w == weapon) Give(w, -1); weapon = w; } foreach (var b in bag.ToArray()) if (Item.Get(b.id) == null) { bag.Remove(b); foreach (var i in Item.Expand(b.id)) if (Count(i.id) == 0) Give(i.id); } foreach (var i in Item.Expand(a)) if (i.Body) { Equip(i.slot, i.id); if (Plus(a) > 0) for (int k = 0; k < Plus(a); k++) Upgrade(i.id); } if (Item.Get(c) != null) acc1 = c; if (Item.Get(m) != null) head = m; armor = charm = mask = ""; }
        /// Every number the player has, from one place.
        public Stats Stats()
        {
            var r = Race; var c = Class; var f = Form; float g = 1 + .085f * (level - 1); var s = new Stats { hp = c.hp * g * r.hp, sta = c.sta * (1 + .012f * (level - 1)) * r.sta, mana = c.mana * (1 + .04f * (level - 1)) * r.mana, power = c.power * g * r.power, spirit = c.spirit * g * r.spirit, guard = (c.guard + level * .55f) * r.guard, speed = r.speed, crit = c.crit + r.crit };
            foreach (var (_, i) in Worn()) { float u = 1 + .22f * Plus(i.id), h = Heritage.Stat(Heritage.Bond(this, i)); s.power += i.power * u * h; s.spirit += i.spirit * u * h; s.guard += i.guard * u; s.hp += i.hp * u; s.sta += i.sta; s.mana += i.mana * u; s.crit += i.crit; s.leech += i.leech; }
            s.hp += 6 * bloods.Count; if (race == "vampire") s.leech += .05f; if (Gift == "vampire") s.leech += .04f; if (f != null) { s.hp *= f.hp; s.power *= f.power; s.spirit *= f.spirit; s.speed *= f.speed; s.guard *= f.guard; s.crit += f.crit; s.leech += f.leech; } return s;
        }
        public Look Dressed(bool withForm = true)
        {
            var l = look.Clone(); var c = Class; l.outfit = c.outfit; l.weapon = c.weapon; l.offhand = c.offhand; l.glow = Race.eyeGlow > 0 ? Race.glow : c.glow; string own = l.hat; foreach (var (s, i) in Worn()) if (s != "head") i.style?.Invoke(l); if (Item.Get(head) is { } h && !hideHead) h.style?.Invoke(l); if (withForm) Form?.style(l);
            string P(string slot) { var i = Item.Get(Slot(slot)); if (i == null || i.outfit == "") return ""; string k = "_" + slot[0]; return CharacterRig.HasPart(l.build, "out_" + i.outfit + k) ? i.outfit : i.alt != "" && CharacterRig.HasPart(l.build, "out_" + i.alt + k) ? i.alt : ""; } l.gearT = P("torso"); l.gearA = P("arms"); l.gearL = P("legs"); l.gearF = P("feet"); return l;
        }
    }
    /// Three slots of plain JSON plus a settings file, written atomically.
    public static class Saves
    {
        public static string Dir => Environment.GetEnvironmentVariable("EB_SAVES") is { Length: > 0 } d ? d : Path.Combine(Application.persistentDataPath, "Saves"); static string P(int i) => Path.Combine(Dir, $"slot{i}.json"); public static int Slot = 0;
        public static bool Exists(int i) => File.Exists(P(i)); public static bool Any => Enumerable.Range(0, 3).Any(Exists); public static int Latest => Enumerable.Range(0, 3).Where(Exists).OrderByDescending(i => File.GetLastWriteTimeUtc(P(i))).DefaultIfEmpty(-1).First();
        public static void Write(SaveData s, int i) { Directory.CreateDirectory(Dir); s.stamp = DateTime.Now.ToString("d MMM, HH:mm"); var t = P(i) + ".tmp"; File.WriteAllText(t, JsonUtility.ToJson(s, true)); if (File.Exists(P(i))) File.Delete(P(i)); File.Move(t, P(i)); }
        public static SaveData Read(int i) { try { if (!Exists(i)) return null; var s = JsonUtility.FromJson<SaveData>(File.ReadAllText(P(i))); s.Mend(); return s; } catch (Exception e) { Debug.LogError("[EB] save unreadable: " + e.Message); return null; } }
        public static void Delete(int i) { if (Exists(i)) File.Delete(P(i)); }
    }
    [Serializable] public class Settings
    {
        public float master = .8f, music = .65f, effects = .85f, sense = 1, shake = 1, fov = 58, grass = 1, scale = 1; public int quality = 1; public bool invert, full = true, numbers = true, subtitles = true, finisher = true, holdLock = false; public string difficulty = "Balanced"; public static Settings S = new(); static string F => Path.Combine(Saves.Dir, "settings.json");
        public float Harm => difficulty == "Story" ? .55f : difficulty == "Fierce" ? 1.35f : 1; public static void Load() { try { if (File.Exists(F)) S = JsonUtility.FromJson<Settings>(File.ReadAllText(F)); } catch { S = new(); } S.Apply(); } public static void Save() { Directory.CreateDirectory(Saves.Dir); File.WriteAllText(F, JsonUtility.ToJson(S, true)); S.Apply(); }
        public void Apply() { Sound.Master = master; Sound.Music = music; Sound.Effects = effects; GrassField.Density = Mathf.Clamp(grass, .1f, 1.5f); if (UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline is UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset u) { u.renderScale = Mathf.Clamp(scale, .5f, 1); u.shadowDistance = quality == 0 ? 30 : quality == 1 ? 48 : 80; u.shadowCascadeCount = quality == 0 ? 1 : quality == 1 ? 2 : 3; u.msaaSampleCount = quality == 0 ? 1 : quality == 1 ? 2 : 4; } if (!Application.isBatchMode && !Application.isEditor) { QualitySettings.vSyncCount = 1; Screen.fullScreenMode = full ? FullScreenMode.FullScreenWindow : FullScreenMode.Windowed; } }
    }
}
