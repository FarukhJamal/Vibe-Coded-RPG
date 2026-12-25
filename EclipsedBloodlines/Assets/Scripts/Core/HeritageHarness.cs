using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace EB
{
    /// Proves the peoples' weapons: every one exists, is sold, is painted, and really hits harder in its own people's hands. Hits are thrown through the normal input and measured on a real foe.
    public class HeritageHarness : MonoBehaviour
    {
        int bad; void Want(bool ok, string s) { if (!ok) { bad++; Debug.Log("[EB] PROBLEM " + s); } }
        IEnumerator Start()
        {
            Trace.On(); Game.Skip = true; Application.SetStackTraceLogType(LogType.Log, StackTraceLogType.None); QualitySettings.vSyncCount = 0; Time.captureDeltaTime = 1 / 60f; Random.InitState(7); new GameObject("Atmosphere").AddComponent<Atmosphere>(); new GameObject("Fx").AddComponent<Fx>(); gameObject.AddComponent<Clock>(); new GameObject("Sound").AddComponent<Sound>(); gameObject.AddComponent<Game>(); yield return null;
            // ---- the list itself
            var own = Item.All.Values.Where(i => i.people != "").ToList(); Want(own.Count == 24, $"{own.Count} heritage weapons"); var meshes = Catalog.Prefab("heritage") ? Catalog.Prefab("heritage").GetComponentsInChildren<MeshFilter>(true).Select(m => m.name).ToHashSet() : new HashSet<string>(); Want(meshes.Count == 26, $"{meshes.Count} heritage meshes");
            foreach (var r in Race.All) { Want(Heritage.Of(r.id).Count() == 2, $"{r.id} has {Heritage.Of(r.id).Count()} weapons"); Want(Heritage.Gifts.ContainsKey(r.id), r.id + " has no gift"); }
            foreach (var f in Family.All) Want(own.Any(i => i.fam == f.id), f.id + " has no heritage weapon"); var game = GetComponent<Game>(); game.S = new SaveData { race = "elf" }; Game.I = game;
            foreach (var i in own) { var l = new Look(); i.style(l); Want(meshes.Contains(l.weapon), $"{i.id} no mesh {l.weapon}"); Want(l.offhand == "" || meshes.Contains(l.offhand), $"{i.id} no offhand {l.offhand}"); Want(Resources.Load<Texture2D>("UI/i_" + i.art), i.id + " no picture"); Want(i.Fam != null, i.id + " no family"); Want(ShopScreen.Where(i) != "", i.id + " is sold nowhere"); }
            Game.I = null; // the arena below runs without a loaded world, as the other combat tests do
            // ---- bonds, in every combination, and a saved game from before
            foreach (var r in Race.All) foreach (var i in own) { var s = new SaveData { race = r.id }; int b = Heritage.Bond(s, i); Want(b == (i.people == r.id ? 2 : 0), $"{r.id} with {i.id} is {b}"); s.bloods.Add(i.people); Want(Heritage.Bond(s, i) == (i.people == r.id ? 2 : 1), $"{r.id} remembering {i.people}"); }
            foreach (var f in Fusion.All) { var s = new SaveData { race = "goblin", form = f.id }; Want(Heritage.Bond(s, Heritage.First(f.a)) == 2 && Heritage.Bond(s, Heritage.First(f.b)) == 2, f.id + " does not carry both bloods"); }
            { var s = new SaveData { race = "ogre", cls = "mage" }; s.Kit(); s.Give("h_ogre_maul"); s.Upgrade("h_ogre_maul"); s.weapon2 = "h_ogre_maul"; var t = JsonUtility.FromJson<SaveData>(JsonUtility.ToJson(s)); Want(t.weapon2 == "h_ogre_maul" && t.Count("h_ogre_maul") == 1 && t.Plus("h_ogre_maul") == 1, "save round trip"); var plain = new SaveData { race = "human", cls = "samurai", level = 6 }; plain.weapon = "w_samurai1"; float p0 = plain.Stats().power; Want(Mathf.Abs(p0 - (plain.Class.power * (1 + .085f * 5) * plain.Race.power + 6.5f)) < .01f, "an ordinary weapon changed"); Want(new SaveData { cls = "mage", race = "ogre", weapon = "h_ogre_maul" }.Trained && !new SaveData { cls = "mage", race = "human", weapon = "h_ogre_maul" }.Trained, "taught by blood"); }
            Debug.Log($"[EB] list, bonds and saves checked, {bad} problems");
            // ---- real blows
            var w = Regions.All["moonveil"].Build(); Fx.Ground = w.H; var cam = new GameObject("Cam").AddComponent<Cam>(); cam.cam.enabled = false; Inp.Bot = true; Inp.Free = false; float got = 0; int hits = 0; float post = 0; var seen = new HashSet<string>(); Combatant dummy = null; Combatant.Damaged += (c, d, k) => { if (c != dummy) return; if (k is "hit" or "crit") { got += d; hits++; } else seen.Add(k); };
            IEnumerator Try(string race, string cls, string weapon, string bloods, string key, int n, System.Action<float, float, float> done)
            {
                var S = new SaveData { race = race, cls = cls, level = 8, weapon = weapon }; S.look = Looks.Make(S.Race, S.Class, false, 1); foreach (var b in bloods.Split(',')) if (b != "") S.bloods.Add(b); var p = Player.Create(S, w.On(0, -14), 0); p.Redress(); cam.follow = p; cam.Snap(0); var f = Foe.Spawn("hollow", w.On(0, -12.4f), 180, 8); f.asleep = true; dummy = f; f.st.hp = f.hp = 1e6f; f.poiseMax = 1e6f; f.st.guard = 0; f.radius = .6f; p.st.crit = 0; p.locked = f; yield return null; got = 0; hits = 0; post = 0; seen.Clear(); float t0 = Time.time; int blows = 0;
                while (blows < n && Time.time - t0 < 60) { p.st.crit = 0; p.sta = p.st.sta; p.mana = 1; f.hp = f.st.hp; f.exposedT = f.stunT = 0; var at = p.To(f); if (p.Dist(f) > 1.1f) p.Teleport(f.Pos - at.normalized * (1.0f + p.radius + f.radius)); p.transform.rotation = Quaternion.LookRotation(at); if (!p.Busy) { Inp.botDown.Add(key); blows++; } float was = f.poise; yield return null; Inp.EndFrame(); post += Mathf.Max(0, f.poise - was); }
                for (float t = 0; t < 1.4f; t += Time.deltaTime) { float was = f.poise; yield return null; Inp.EndFrame(); post += Mathf.Max(0, f.poise - was); } done(got / Mathf.Max(1, blows), post / Mathf.Max(1, blows), (Time.time - t0) / Mathf.Max(1, blows)); Debug.Log($"[EB] {race} {cls} {weapon} [{bloods}] {key}: {got / Mathf.Max(1, blows):0.0} harm a blow over {blows} blows ({hits} hits), {post / Mathf.Max(1, blows):0.0} posture, power {p.st.power:0.0}, seen {string.Join(",", seen)}"); dummy = null; foreach (var c in Combatant.All.ToArray()) Destroy(c.gameObject); Fx.Clear(); Inp.botDown.Clear(); yield return null; yield return null;
            }
            float A = 0, B = 0, C = 0, D = 0, pa = 0, pb = 0; yield return Try("ogre", "berserker", "h_ogre_maul", "ogre", "light", 12, (h, p, t) => { A = h; pa = p; }); yield return Try("human", "berserker", "h_ogre_maul", "human", "light", 12, (h, p, t) => { B = h; pb = p; }); yield return Try("human", "berserker", "h_ogre_maul", "human,ogre", "light", 12, (h, p, t) => C = h); yield return Try("human", "berserker", "x_maul1", "human", "light", 12, (h, p, t) => D = h);
            Debug.Log($"[EB] ogre maul: ogre {A:0.0}, human who remembers {C:0.0}, human stranger {B:0.0}; ordinary maul of the same rank in human hands {D:0.0}"); Want(A > C * 1.15f && C > B * 1.1f, "ogre maul does not favour ogres enough"); Want(B < D * .85f, "a stranger's maul should be worse than an ordinary one");
            foreach (var r in Race.All) foreach (var i in Heritage.Of(r.id)) { float mine = 0, theirs = 0; string cls = i.Fam.adept[0], other = r.id == "human" ? "hobgoblin" : "human"; yield return Try(r.id, cls, i.id, r.id, "light", 6, (h, p, t) => mine = h); yield return Try(other, cls, i.id, other, "light", 6, (h, p, t) => theirs = h); Want(mine > 0 && theirs > 0, i.id + " never landed"); Want(mine > theirs * 1.2f, $"{i.id}: own {mine:0.0}, stranger {theirs:0.0}"); }
            // ---- gifts that leave a mark
            foreach (var (r, id, mark) in new[] { ("demon", "h_demon_greatsword", "burn"), ("revenant", "h_revenant_katana", "chill") }) { var S = Heritage.First(r); bool hit = false; Combatant ail = null; var co = StartCoroutine(Watch(() => { if (dummy && dummy.Ail(mark)) hit = true; })); yield return Try(r, "samurai", id, r, "heavy", 3, (h, p, t) => { }); StopCoroutine(co); Want(hit, $"{r} heavy leaves no {mark}"); hit = false; co = StartCoroutine(Watch(() => { if (dummy && dummy.Ail(mark)) hit = true; })); yield return Try("human", "samurai", id, "human", "heavy", 3, (h, p, t) => { }); StopCoroutine(co); Want(!hit, $"a stranger wakes {r}'s gift"); _ = ail; }
            Debug.Log($"[EB] heritage finished, {bad} problems");
#if UNITY_EDITOR
            UnityEditor.EditorApplication.Exit(bad > 0 ? 3 : 0);
#endif
        }
        IEnumerator Watch(System.Action a) { while (true) { a(); yield return null; } }
    }
}
