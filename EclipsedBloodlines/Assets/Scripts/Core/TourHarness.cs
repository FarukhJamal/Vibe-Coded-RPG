using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;
namespace EB
{
    /// Photographs the running game with its interface. EB_ARGS "front" | "pages" | "talk" | "fight foe,foe race class level" | "fuse id,id" | "regions a,b"
    public class TourHarness : MonoBehaviour
    {
        RenderTexture rt; Game G => Game.I; Player P => Game.I.P; int n; string tag = "";
        Color32[] Grab(Camera c) { c.Render(); RenderTexture.active = rt; var t = new Texture2D(rt.width, rt.height, TextureFormat.RGBA32, false); t.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0); t.Apply(); RenderTexture.active = null; var p = t.GetPixels32(); Destroy(t); return p; }
        /// A manual render skips the overlay camera's canvas, so the interface is drawn over black and over white and its true coverage recovered from the difference.
        void Shot(string name)
        {
            var c = G.cam.cam; var u = UI.I.cam; var gf = FindAnyObjectByType<GrassField>(); if (gf) gf.Draw(c); Canvas.ForceUpdateCanvases(); var w = Grab(c); var ad = UnityEngine.Rendering.Universal.CameraExtensions.GetUniversalAdditionalCameraData(u); var st = UnityEngine.Rendering.Universal.CameraExtensions.GetUniversalAdditionalCameraData(c).cameraStack; st.Clear(); ad.renderType = UnityEngine.Rendering.Universal.CameraRenderType.Base; u.clearFlags = CameraClearFlags.SolidColor; u.backgroundColor = Color.black; var b = Grab(u); u.backgroundColor = Color.white; var h = Grab(u); ad.renderType = UnityEngine.Rendering.Universal.CameraRenderType.Overlay; u.clearFlags = CameraClearFlags.Depth; st.Add(u);
            var L = Enumerable.Range(0, 256).Select(k => Mathf.GammaToLinearSpace(k / 255f)).ToArray(); byte Mix(byte s, byte k, byte g) => (byte)Mathf.RoundToInt(255 * Mathf.LinearToGammaSpace(Mathf.Clamp01(L[k] + L[s] * Mathf.Clamp01(L[g] - L[k])))); for (int i = 0; i < w.Length; i++) if (h[i].r - b[i].r < 254 || h[i].g - b[i].g < 254) w[i] = new Color32(Mix(w[i].r, b[i].r, h[i].r), Mix(w[i].g, b[i].g, h[i].g), Mix(w[i].b, b[i].b, h[i].b), 255);
            var t = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false); t.SetPixels32(w); t.Apply(); Directory.CreateDirectory(ShotHarness.Dir); File.WriteAllBytes(Path.Combine(ShotHarness.Dir, $"tour_{tag}_{name}.jpg"), t.EncodeToJPG(92)); Destroy(t); Debug.Log($"[EB] tour {tag}_{name}");
        }
        IEnumerator Sec(float t) { for (float k = 0; k < t; k += Time.deltaTime > 0 ? Time.deltaTime : 1 / 30f) yield return null; }
        IEnumerator Page_(Page p, string name, float t = .9f) { UI.Push(p); yield return new WaitForSecondsRealtime(t + .5f); Shot(name); UI.CloseAll(); yield return Sec(.3f); }
        SaveData Make(string race, string cls, int lv, string region)
        {
            var S = new SaveData { name = "Mitsu", race = race, cls = cls, level = lv, region = region }; S.look = Looks.Make(S.Race, S.Class, true, 1); S.bloods.Add(race); S.lamp = region + "/" + Regions.All[region].lamps[0].id; S.x = Regions.All[region].start.x; S.z = Regions.All[region].start.z; S.yaw = Regions.All[region].startYaw; S.Kit(); S.weapon = $"w_{cls}{(lv > 9 ? 2 : lv > 4 ? 1 : 0)}"; S.weapon2 = "x_spear1"; foreach (var g in new[] { "w_" + cls + "1", "x_spear1", "x_nodachi1", "x_maul0", "a_reed", "a_hob", "m_fox", "m_kabuto", "c_owl", "c_reed", "tonic" }) foreach (var i in Item.Expand(g)) S.Give(i.id); foreach (var i in Item.Expand("a_reed")) S.Equip(i.slot, i.id); S.acc1 = "c_owl"; if (S.Count(S.weapon) == 0) S.Give(S.weapon); S.Give("dew", 3); S.Give("ink", 2); S.Give("ore", 5); S.Give("tear", 1); S.coin = 640;
            foreach (var r in Regions.All.Keys) S.See("region:" + r); foreach (var r in Regions.All.Values.Where(q => q.lamps.Count > 0).Take(5)) S.lamps.Add(r.lamps[0].id); foreach (var b in new[] { "human", "elf", "kitsune", "vampire", "celestial" }) if (!S.bloods.Contains(b)) S.bloods.Add(b); return S;
        }
        IEnumerator Enter(SaveData S) { G.Begin(S, false); yield return null; yield return new WaitUntil(() => G.mode == "play" && !G.Loading); yield return Sec(3.2f); }
        IEnumerator Start()
        {
            var a = (System.Environment.GetEnvironmentVariable("EB_ARGS") ?? "front").Split(' '); Trace.On(); Application.SetStackTraceLogType(LogType.Log, StackTraceLogType.None); Time.captureDeltaTime = Application.isEditor ? 1 / 30f : 0; Inp.Bot = true; UI.BotShow = true; tag = a[0]; Game.Boot(); rt = new RenderTexture(1600, 900, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; yield return null; G.cam.cam.targetTexture = rt; UI.I.cam.targetTexture = rt; StartCoroutine(Dog()); yield return new WaitUntil(() => UI.Top is TitleScreen); yield return Sec(3);
            if (a[0] == "front")
            {
                Shot("title"); UI.Push(new SettingsPage()); yield return Sec(.8f); Shot("settings"); UI.Pop(); UI.Push(new ControlsPage()); yield return Sec(.8f); Shot("controls"); UI.Pop(); UI.Push(new SlotPage(false)); yield return Sec(.8f); Shot("slots"); UI.Pop(); Saves.Slot = 0; G.NewGame(); yield return new WaitUntil(() => UI.Top is CreateScreen); yield return Sec(2.5f); var c = (CreateScreen)UI.Top; Shot("create_0"); int i = 1; foreach (var (r, k, t) in new[] { ("kitsune", "mage", "Path"), ("demon", "berserker", "Features"), ("celestial", "paladin", "Hair"), ("dragonkin", "spellblade", "Body"), ("goblin", "assassin", "Face"), ("vampire", "necromancer", "Clothes") }) { c.Race_(r); c.Class_(k); c.Go(t); yield return Sec(1.6f); Shot("create_" + i++); }
            }
            else if (a[0] == "pages")
            {
                var S = Make("kitsune", "samurai", 8, "moonveil"); yield return Enter(S); foreach (var q in new[] { "m01", "m03", "s01", "s02", "s06" }) if (Tale.St(q) == null) Tale.Begin(q); yield return Sec(6); Shot("hud"); yield return Page_(new BagPage(), "bag"); yield return Page_(new SelfScreen(true), "arts"); yield return Page_(new OrderPage(), "order"); yield return Page_(new JournalPage(), "journal"); yield return Page_(new MapPage(true), "map"); yield return Page_(new PausePage(), "pause"); yield return Page_(new LampScreen(G.R.lamps[0]), "lamp"); yield return Page_(new ShopScreen("moon"), "shop"); yield return Page_(new ForgeScreen(), "forge"); yield return Page_(new FuseScreen(), "fuse"); yield return Page_(new BookScreen(Story.Lore.First().Value.title, Story.Lore.First().Value.text), "book"); UI.Loading(G.R); yield return Sec(.3f); Shot("loading"); UI.EndLoading(); UI.Death(); yield return Sec(1.5f); Shot("death"); UI.EndDeath();
            }
            else if (a[0] == "arsenal")
            {
                var S = Make("ogre", "berserker", 8, "moonveil"); foreach (var i in new[] { "h_ogre_maul", "h_human_katana", "h_vampire_rapier", "h_celestial_sword", "h_dwarf_maul", "h_kitsune_fan" }) S.Give(i); S.weapon2 = S.weapon; S.weapon = "h_ogre_maul"; yield return Enter(S); yield return Sec(5); Shot("hud"); yield return Page_(new ArsenalPage(), "peoples");
                IEnumerator At(Page p, string id, string name, System.Action pre = null) { UI.Push(p); yield return new WaitForSecondsRealtime(.6f); pre?.Invoke(); yield return null; int k = p.btns.FindIndex(b => b.id == id || b.id.StartsWith(id)); Debug.Log($"[EB] focus {id} {k}"); p.Focus(k); yield return new WaitForSecondsRealtime(.5f); Shot(name); int miss = p.Hits().Count(h => h.over != h.i && h.inside); Debug.Log($"[EB] {name}: {p.btns.Count} buttons, {miss} not reachable with the pointer in view"); UI.CloseAll(); yield return Sec(.3f); }
                yield return At(new ArsenalPage(), "h_human_katana", "stranger"); yield return At(new ArsenalPage(), "h_demon_greatsword", "missing"); var page = new ArsenalPage(); yield return At(page, "h_celestial_sword", "carried", () => page.Press(1)); page = new ArsenalPage(); yield return At(page, "h_ogre_maul", "back", () => page.Press(0)); BagPage.cat = "weapon"; yield return At(new BagPage(), "h_ogre_maul", "bag"); yield return At(new ShopScreen("moon"), Heritage.Second("ogre").name, "shop"); BagPage.cat = "all";
            }
            else if (a[0] == "talk")
            {
                foreach (var id in a[1].Split(',')) { var r = Regions.All.Values.First(q => q.npcs.Any(x => x.id == id) || q.arenas.Any(x => x.foe == id)); if (!G.P || G.R != r) { yield return Enter(Make("elf", "ranger", 8, r.id)); } var npc = G.Find(id); if (npc == null) { Debug.Log("[EB] absent " + id); continue; } var f = npc.go.transform; P.Teleport(G.Clean(f.position + f.forward * 2)); Dialog.Auto = o => { StartCoroutine(Later("choice_" + id)); return o.Count - 1; }; StartCoroutine(G.Converse(npc, null)); yield return Sec(2.4f); Shot(id); float t = 0; while (G.talking != "" && (t += Time.deltaTime) < 40) yield return null; UI.CloseAll(); yield return Sec(.5f); }
            }
            else if (a[0] == "fight")
            {
                foreach (var id in a[1].Split(',')) { var r = Regions.All.Values.First(q => q.arenas.Any(x => x.foe == id)); var S = Make(a[2], a[3], int.Parse(a[4]), r.id); if (a.Length > 5) { S.fusions.Add(a[5]); S.form = a[5]; } yield return Enter(S); G.Do("fight:" + id); yield return Sec(2.2f); Shot(id + "_intro"); yield return new WaitUntil(() => G.bossFoe && !G.bossFoe.asleep); for (int i = 0; i < 4; i++) { for (float t = 0; t < 3.1f && !P.dead; t += Time.deltaTime) { Bot.Drive(P); yield return null; Inp.EndFrame(); } Shot($"{id}_{i}"); if (P.dead) break; } Inp.botMove = Vector2.zero; Inp.botHeld.Clear(); Inp.botDown.Clear(); G.Title(); yield return new WaitUntil(() => UI.Top is TitleScreen); }
            }
            else if (a[0] == "intro")
            {
                var r = Regions.All.Values.First(q => q.arenas.Any(x => x.foe == a[1])); yield return Enter(Make("human", "samurai", 7, r.id)); G.Do("fight:" + a[1]); for (int i = 0; i < 6; i++) { yield return Sec(.6f); Shot($"{a[1]}_{i}"); Debug.Log($"[EB] cam {G.cam.transform.position} cine {G.cam.cine:0.00} {G.cam.cinePos} player {P.Pos} boss {(G.bossFoe ? G.bossFoe.Pos : Vector3.zero)}"); }
            }
            // duel <foe> <race:cls,race:cls> <level> [shots]: full bouts played to the end, with what happened written to the log
            else if (a[0] == "duel")
            {
                int k = 0; foreach (var who in a[2].Split(',')) { var q = who.Split(':'); var r = Regions.All.Values.First(z => z.arenas.Any(x => x.foe == a[1])); yield return Enter(Make(q[0], q[1], int.Parse(a[3]), r.id)); G.Do("fight:" + a[1]); yield return new WaitUntil(() => G.bossFoe && !G.bossFoe.asleep); var b = G.bossFoe; float t = 0, lost = 0, hp = P.hp, snap = 6; int hits = 0; string marks = ""; b.onPhase += (f, ph) => { marks += $" phase{ph}@{t:0}s"; snap = t + 2.4f; };
                    while (t < 170 && !P.dead && b && !b.dead && G.bossFoe == b) { Bot.Drive(P); yield return null; Inp.EndFrame(); t += Time.deltaTime; if (P.hp < hp - .5f) { hits++; lost += hp - P.hp; } hp = P.hp; if (a.Length > 4 && t > snap) { snap = t + 7; Shot($"{q[1]}_{k++}"); if (a[4] == "close") { var cp = G.cam.cam.transform; var p0 = cp.position; var r0 = cp.rotation; float f0 = G.cam.cam.fieldOfView; cp.position = b.Pos + b.transform.forward * 3.4f + Vector3.up * 1.7f + b.transform.right * .6f; cp.LookAt(b.Pos + Vector3.up * 1.45f); G.cam.cam.fieldOfView = 40; Shot($"close_{k}"); cp.position = p0; cp.rotation = r0; G.cam.cam.fieldOfView = f0; } } }
                    Debug.Log($"[EB] duel {who} {(P.dead ? "LOST" : t >= 170 ? "TIME" : "won")} in {t:0}s, hits taken {hits}, health lost {lost / P.st.hp:P0} of one bar, boss left {(b ? b.hp / b.st.hp : 0):P0}{marks}"); Inp.botMove = Vector2.zero; Inp.botHeld.Clear(); Inp.botDown.Clear(); yield return Sec(6); G.Title(); yield return new WaitUntil(() => UI.Top is TitleScreen); }
            }
            else if (a[0] == "trials")
            {
                // every named guardian at its own level: the opening shot, two looks at the fight, and how long it lasted
                var who = a[2].Split(':'); foreach (var id in a[1].Split(',')) { var r = Regions.All.Values.First(z => z.arenas.Any(x => x.foe == id)); var ar = r.arenas.First(x => x.foe == id); int lv = a.Length > 3 ? int.Parse(a[3]) : ar.lv + 1; yield return Enter(Make(who[0], who[1], lv, r.id)); if (a.Length > 4) { foreach (var i in Item.Expand(a[4])) { G.S.Give(i.id); G.S.Equip(i.slot, i.id); } P.Redress(); G.Refresh(); P.hp = P.st.hp; } if (who.Length > 2) { if (!G.S.fusions.Contains(who[2])) G.S.fusions.Add(who[2]); P.SetForm(who[2]); G.Refresh(); yield return Sec(.5f); P.hp = P.st.hp; } G.Do("fight:" + id); yield return Sec(1.6f); Shot(id + "_0"); yield return new WaitUntil(() => G.bossFoe && !G.bossFoe.asleep); var b = G.bossFoe; float t = 0, hp = P.hp, lost = 0; int n = 1; string marks = ""; b.onPhase += (f, ph) => marks += $" phase{ph}@{t:0}s";
                    while (t < 240 && !P.dead && b && !b.dead && G.bossFoe == b) { Bot.Drive(P); yield return null; Inp.EndFrame(); t += Time.deltaTime; if (P.hp < hp) lost += hp - P.hp; hp = P.hp; if (n < 5 && t > n * 9 - 3) Shot(id + "_" + n++); }
                    Debug.Log($"[EB] trial {id} L{ar.lv} vs {a[2]} L{lv} {Settings.S.difficulty} {(P.dead ? "LOST" : t >= 240 ? "TIME" : "won")} in {t:0}s, health lost {lost / P.st.hp:P0}, boss left {(b ? b.hp / b.st.hp : 0):P0}{marks}"); Inp.botMove = Vector2.zero; Inp.botHeld.Clear(); Inp.botDown.Clear(); yield return Sec(3); G.Title(); yield return new WaitUntil(() => UI.Top is TitleScreen); yield return Sec(.5f); }
            }
            else if (a[0] == "fuse")
            {
                yield return Enter(Make(a[2], a[3], 10, "moonveil")); foreach (var id in a[1].Split(',')) { var f = Fusion.All.First(x => x.id == id); P.Teleport(G.Clean(new Vector3(0, 0, 38))); P.transform.rotation = Quaternion.Euler(0, 180, 0); StartCoroutine(G.Ritual(f)); yield return Sec(2.1f); Shot(id + "_0"); yield return Sec(2.4f); Shot(id + "_1"); yield return Sec(1.7f); Shot(id + "_2"); yield return Sec(4); }
            }
            else if (a[0] == "hits")
            {
                // every button on every screen: is it on screen, and does a pointer at its centre pick exactly it?
                int bad = 0, all = 0; IEnumerator T(Page p, string n, bool pop = true) { if (p != null) UI.Push(p); yield return Sec(.7f); var q = UI.Top; var L = q.Hits(); foreach (var (i, over, inside) in L) { all++; if (over != i || !inside) { bad++; Debug.Log($"[EB] hit problem {n} button {i} -> {over} inside={inside}"); } } Debug.Log($"[EB] hits {n}: {L.Count} buttons"); if (pop) { UI.Pop(); yield return Sec(.2f); } }
                yield return T(null, "title", false); yield return T(new SettingsPage(), "settings"); yield return T(new ControlsPage(), "controls"); yield return T(new SlotPage(false), "slots"); var S = Make("kitsune", "samurai", 8, "moonveil"); yield return Enter(S); yield return Sec(1); yield return T(new PausePage(), "pause"); yield return T(new BagPage(), "bag"); yield return T(new SelfScreen(true), "arts"); yield return T(new OrderPage(), "order"); yield return T(new JournalPage(), "journal"); yield return T(new MapPage(true), "map"); yield return T(new LampScreen(G.R.lamps[0]), "lamp"); yield return T(new ShopScreen("moon"), "shop"); yield return T(new ForgeScreen(), "forge"); yield return T(new FuseScreen(), "fuse"); G.Title(); yield return new WaitUntil(() => UI.Top is TitleScreen); yield return Sec(1); Saves.Slot = 0; G.NewGame(); yield return new WaitUntil(() => UI.Top is CreateScreen); var c = (CreateScreen)UI.Top; foreach (var t in c.T) { c.Go(t); yield return T(null, "create " + t, false); } Debug.Log($"[EB] hits total {all} buttons, {bad} problems");
            }
            else if (a[0] == "slots")
            {
                // erase one memory: the first press only asks, the second erases that one and leaves its neighbour alone
                Saves.Write(Make("elf", "mage", 5, "emerald"), 1); Saves.Write(Make("human", "samurai", 5, "scarlet"), 2); var p = new SlotPage(false); UI.Push(p); yield return Sec(.6f); int n0 = p.Hits().Count;
                p.Press(Enumerable.Range(0, p.btns.Count).Where(i => p.btns[i].id == "Erase").ElementAt(Saves.Exists(0) ? 1 : 0)); yield return Sec(.3f); bool asked = Saves.Exists(1); Shot("ask"); yield return Sec(.3f); p.Press(Enumerable.Range(0, p.btns.Count).Where(i => p.btns[i].id == "Erase").ElementAt(Saves.Exists(0) ? 1 : 0)); yield return Sec(.5f); Shot("gone"); yield return Sec(.3f);
                Debug.Log($"[EB] slots: first press only asks={asked}, erased={!Saves.Exists(1)}, neighbour kept={Saves.Exists(2)}, buttons {n0} -> {p.Hits().Count}");
            }
            else if (a[0] == "party")
            {
                // two companions beside you: their page, a walk, a fight and the pair's technique
                var ids = a[1].Split(','); var S = Make("human", "samurai", 12, a.Length > 2 ? a[2] : "emerald"); S.Set("act1"); S.Set("act2"); foreach (var id in ids) { S.Set("ally:" + id); S.Set("party:" + id); } yield return Enter(S); yield return Sec(2); Shot("walk"); yield return Page_(new PartyPage(), "page"); var c = P.Pos + P.transform.forward * 9; for (int i = 0; i < 4; i++) Foe.Spawn(i == 0 ? "hollow_shield" : "hollow", G.Clean(c + Quaternion.Euler(0, i * 90, 0) * Vector3.forward * 2.5f), 180, 12); bool used = false; for (float k = 0; k < 14 && !P.dead; k += Time.deltaTime) { Bot.Drive(P); if (k > 5 && !used) { used = true; G.Together(); } if (k is > 5.4f and < 5.45f) Shot("together"); yield return null; Inp.EndFrame(); } Shot("fight"); Debug.Log($"[EB] party bodies={FindObjectsByType<Foe>(FindObjectsSortMode.None).Count(f => f.who != "")} foes left={P.Foes.Count()} hp={P.hp / P.st.hp:0.00}");
            }
            else if (a[0] == "regions")
            {
                foreach (var id in a[1].Split(',')) { var r = Regions.All[id]; yield return Enter(Make("human", "samurai", 10, id)); Shot(id + "_play"); UI.Hide(true); int i = 0; foreach (var v in r.vistas) { G.cam.Cine(G.W.On(v.pos.x, v.pos.z, v.pos.y), G.W.On(v.look.x, v.look.z, v.look.y), v.fov); G.cam.CutCine(); yield return Sec(1.4f); Shot($"{id}_{i++}"); } G.cam.EndCine(); UI.Hide(false); }
            }
            Quit();
        }
        IEnumerator Later(string s) { Shot(s); yield break; }
        IEnumerator Dog() { float t = Time.realtimeSinceStartup; while (Time.realtimeSinceStartup - t < 480) yield return null; Debug.Log("[EB] tour ran out of time"); Quit(); }
        static void Quit()
        {
#if UNITY_EDITOR
            UnityEditor.EditorApplication.Exit(0);
#else
            Application.Quit();
#endif
        }
    }
}
