using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;
using Random = UnityEngine.Random;
namespace EB
{
    /// Six pairs of champions. Their trust grows through quests and choices only, and is stored as rep under the pair's id.
    public class Bond
    {
        public string id, a, b, art, says, wary, trusted, bonded, color, color2;
        public static readonly string[] Names = { "Wary", "Trusted", "Bonded" };
        public static readonly Bond[] All =
        {
            new() { id = "p_ren", a = "ren", b = "seraphine", art = "Crossed Vows", color = "ffb070", color2 = "ff3a5a", says = "Two cuts that meet in the middle. Mends you.", wary = "One of them has a sword, the other has a ledger. Neither has put it down.", trusted = "They have read the same page, and they are still in the same room.", bonded = "He walks on her left. Nobody asked him to." },
            new() { id = "p_sylvara", a = "sylvara", b = "yuki", art = "Lantern Rain", color = "a0f090", color2 = "70c8ff", says = "Arrows and foxfire over a wide ring.", wary = "Sylvara is keeping a tally of true things Yuki has said. It is a short tally.", trusted = "Yuki has started volunteering things. Sylvara has started believing them.", bonded = "They finish each other's evidence." },
            new() { id = "p_bram", a = "bram", b = "gorath", art = "One Forge", color = "ffa040", color2 = "c0b0ff", says = "A shared blow that shatters posture.", wary = "There are thirty collars between them.", trusted = "Bram has raised his doors. Gorath still ducks, to be polite.", bonded = "One holds it still. One hits it. They take turns." },
            new() { id = "p_nix", a = "nix", b = "kurogane", art = "Left and Right", color = "ffd050", color2 = "ff6040", says = "A charge from the front, knives from behind.", wary = "Accuser and accused. The rope has been apologised to.", trusted = "Kurogane counts heads. Nix makes sure that he is counted.", bonded = "He salutes the goblin. The goblin salutes back, badly, on purpose." },
            new() { id = "p_akuma", a = "akuma", b = "aurelia", art = "Gilded Ember", color = "ff6a20", color2 = "ffe9a0", says = "Fire around the foe and a ward around you.", wary = "She has a warrant. He has a great many jokes about it.", trusted = "She asks questions. He rations the answers, so that she comes back.", bonded = "Between them they have broken every rule that needed it." },
            new() { id = "p_ryujin", a = "ryujin", b = "kael", art = "Remembered Storm", color = "50e8d8", color2 = "80c0ff", says = "Lightning on every foe, and every ailment lifted.", wary = "One would wait for the right moment. The other has waited a thousand years.", trusted = "Ryujin stands in doorways for him. Kael has not mentioned the walls.", bonded = "Guardian and witness. They argue about the truth, and tell it anyway." },
        };
        public static Bond Get(string id) => All.FirstOrDefault(b => b.id == id); public static Bond Of(string who) => All.FirstOrDefault(b => b.a == who || b.b == who);
        public static int Level(SaveData s, string id) { int r = s.Rep(id); return r >= 4 ? 2 : r >= 2 ? 1 : 0; }
        public string An => Story.Talk[a].name; public string Bn => Story.Talk[b].name; public string Other(string who) => who == a ? b : a; public string Text(int l) => l == 2 ? bonded : l == 1 ? trusted : wary;
    }
    /// Companions: who walks with you, what they are told to do, and what a pair can do together.
    public partial class Game
    {
        public readonly List<Foe> allies = new(); public string order = "free"; float pairCd; public float PairCool => pairCd; bool pairing;
        public static readonly string[] Champions = { "ren", "sylvara", "bram", "nix", "kurogane", "gorath", "seraphine", "akuma", "aurelia", "yuki", "ryujin", "kael" };
        public IEnumerable<string> Party => S.flags.Where(f => f.StartsWith("party:")).Select(f => f[6..]); public int Room => S.Flag("act2") ? 2 : S.flags.Any(f => f.StartsWith("ally:")) ? 1 : 0;
        public bool With(string id) => S.Flag("party:" + id);
        void Join(string id)
        {
            if (S.Flag("ally:" + id)) return; S.Set("ally:" + id); string n = Story.Talk[id].name; Sound.Play("quest_done"); if (Party.Count() < Room) { S.Set("party:" + id); Hud.Banner("Companion", $"{n} walks with you"); } else Hud.Banner("Companion", $"{n} will wait at Moonveil"); Hud.Hint("party"); Refresh(); Ally();
        }
        public void Enlist(string id, bool on)
        {
            if (!on) { S.flags.Remove("party:" + id); }
            else if (S.Flag("ally:" + id) && !With(id)) { while (Party.Count() >= Mathf.Max(1, Room)) Enlist(Party.First(), false); S.Set("party:" + id); }
            Refresh(); Ally(); Save();
        }
        void Leave(Foe f) { allies.Remove(f); things.RemoveAll(t => t.id == "ally:" + f.who); if (f) { Fx.Burst(f.Mid, Fx.C(f.glow), 24, 2, .25f, Fx.Dot, .7f, Vector3.up, 1, .4f, true, .5f); Destroy(f.gameObject); } }
        /// keep the bodies in the world matching the party; someone already standing here as part of a scene is not doubled
        void Ally()
        {
            if (S == null || P == null || R == null) return; if (talking != "") { later = true; return; } allies.RemoveAll(f => !f); if (R.id.StartsWith("o_")) return;
            foreach (var f in allies.ToArray()) if (!With(f.who) || Standing(f.who) || bossArena != null && bossArena.foe == "g_" + f.who) Leave(f);
            int i = allies.Count; foreach (var id in Party.ToArray()) { if (allies.Any(f => f.who == id) || Standing(id) || bossArena != null && bossArena.foe == "g_" + id) continue; var side = P.transform.right * (i++ % 2 == 0 ? 1.8f : -1.8f); var f = Foe.Spawn("ally_" + id, Clean(P.Pos + side - P.transform.forward), P.transform.eulerAngles.y, Mathf.Max(1, S.level), 0, 0, P); f.who = id; f.body.name = Story.Talk[id].name; allies.Add(f); var F = f; things.Add(new Interact { id = "ally:" + id, r = 2.2f, verb = "Speak", label = Story.Talk[id].name, pos = f.Pos, when = () => F && !F.dead && !P.InCombat && still > .6f, act = () => StartCoroutine(Converse(new NpcBody { d = new NpcDef { id = id }, rig = F.Rig, go = F.gameObject, yaw = F.transform.eulerAngles.y }, null)) }); }
        }
        bool Standing(string id) => npcs.Any(n => n.go && n.go.activeSelf && (n.d?.id == id || n.arena?.foe == "g_" + id));
        float still;
        void Companions(float dt)
        {
            still = Inp.Move.sqrMagnitude < .02f ? still + dt : 0;
            pairCd = Mathf.Max(0, pairCd - dt); foreach (var f in allies) { if (!f) continue; var t = things.FirstOrDefault(x => x.id == "ally:" + f.who); if (t != null) t.pos = f.Pos; if ((f.Pos - P.Pos).magnitude > 30 || f.Pos.y < R.fall + 5) f.Teleport(Clean(P.Pos - P.transform.forward * 2)); }
            if (Busy || allies.Count == 0) return; if (Inp.Down("focus")) Order("focus", P.locked ? $"All on {P.locked.name}" : "On your target"); if (Inp.Down("hold")) Order(order == "hold" ? "free" : "hold", order == "hold" ? "As you see fit" : "Hold here"); if (Inp.Down("regroup")) Order("regroup", "To me"); if (Inp.Down("pair")) Together();
        }
        void Order(string o, string say) { order = o; foreach (var f in allies) if (f) { f.post = f.Pos; if (o == "focus") f.target = P.locked; if (o == "regroup") { f.target = null; f.regroup = 2.5f; } } Hud.Called(say); Sound.Play("ui_ok", .5f); }
        // ---- pair techniques -----------------------------------------------------------------------------------------
        public Bond Pair => Bond.All.FirstOrDefault(b => With(b.a) && With(b.b)); public bool PairReady => Pair is { } b && Bond.Level(S, b.id) == 2 && pairCd <= 0 && allies.Count(f => f && !f.dead) == 2;
        public void Together()
        {
            var b = Pair; if (b == null) { Hud.Nudge("Two companions who trust one another can fight as one"); return; } if (Bond.Level(S, b.id) < 2) { Hud.Nudge($"{b.An} and {b.Bn} are not that close yet"); return; } if (!PairReady || pairing) { Sound.Play("deny", .6f); return; }
            var t = P.locked && !P.locked.dead ? P.locked : P.Foes.OrderBy(P.Dist).FirstOrDefault(); if (!t || P.Dist(t) > 18) { Hud.Nudge("Nobody is near enough"); return; } StartCoroutine(Perform(b, t));
        }
        IEnumerator Perform(Bond b, Combatant t)
        {
            pairing = true; pairCd = 50; var x = allies.First(f => f.who == b.a); var y = allies.First(f => f.who == b.b); Hud.Title(b.art, $"{b.An} and {b.Bn}"); Sound.Play("fusion", .6f, 1.4f); Clock.Slow(.5f, .35f); Color ca = Fx.C(b.color), cb = Fx.C(b.color2); var c = t.Pos; var ax = Vector3.Cross(Vector3.up, (c - P.Pos).normalized);
            void Set(Foe f, Vector3 at, string clip, float sp) { Fx.Burst(f.Mid, Fx.C(f.glow), 16, 3, .4f, Fx.Flame, .4f); f.Interrupt(); f.invul = true; at.y = Fx.Ground(at.x, at.z) + .05f; f.Teleport(at); f.transform.rotation = Quaternion.LookRotation(Flat(c - at)); f.busyT = 1.6f; f.body.Act(clip, sp); f.Trails(true); }
            Vector3 Flat(Vector3 v) { v.y = 0; return v.sqrMagnitude < .01f ? Vector3.forward : v; } float pw = (x.st.power + y.st.power) * .5f; IEnumerable<Combatant> Near(float r) => P.Foes.Where(f => new Vector2(f.Pos.x - c.x, f.Pos.z - c.z).magnitude < r);
            void Hit(float r, float k, float stag, string col, string status, bool magic) { foreach (var f in Near(r)) f.Take(P, new Blow { raw = pw * k, stagger = stag, heavy = true, magic = magic, color = col, status = status, dir = f.Pos - c, unblock = true }); }
            switch (b.id)
            {
                case "p_ren": Set(x, c + ax * 2.6f, "iai", 1.2f); Set(y, c - ax * 2.6f, "rap_h", 1.2f); yield return new WaitForSeconds(.45f); Fx.Slash(t.Mid, Quaternion.LookRotation(-ax), 3.6f, 170, ca); Hit(3.4f, 3.2f, 45, b.color, "", false); yield return new WaitForSeconds(.16f); Fx.Slash(t.Mid, Quaternion.LookRotation(ax), 3.6f, 170, cb); Hit(3.4f, 3.2f, 45, b.color2, "bleed", false); P.Heal(P.st.hp * .2f); break;
                case "p_sylvara": Set(x, c + ax * 5 - Flat(P.Pos - c).normalized, "cast_up", 1); Set(y, c - ax * 5, "cast_up", 1); yield return new WaitForSeconds(.5f); for (int k = 0; k < 12; k++) { var p = c + Quaternion.Euler(0, Random.Range(0, 360), 0) * Vector3.forward * 5.5f * Mathf.Sqrt(Random.value); if (k % 4 == 0) p = c; p.y = Fx.Ground(p.x, p.z); Fx.Pillar(p, k % 2 == 0 ? ca : cb, .5f, 7, .4f); Fx.Burst(p, k % 2 == 0 ? ca : cb, 10, 4, .3f, Fx.Flame, .4f); if (k % 3 == 2) { Hit(5.8f, 1.5f, 16, k % 2 == 0 ? b.color : b.color2, "chill", true); Sound.At("burst", p, .6f, 1.3f); } yield return new WaitForSeconds(.08f); } break;
                case "p_bram": Set(x, c + ax * 2.2f, "slam", 1.1f); Set(y, c - ax * 2.6f, "slam", 1.1f); yield return new WaitForSeconds(.62f); Fx.Ring(c, ca, 6.5f, .6f); Fx.Ring(c, cb, 4.5f, .5f); Fx.Dust(c, 30, 1.6f); Cam.Shake(.9f); Sound.At("burst", c, 1, .6f); Hit(6, 3.6f, 160, b.color, "", false); break;
                case "p_nix": Set(y, c + Flat(P.Pos - c).normalized * 5, "spear_1", .9f); Set(x, c - Flat(P.Pos - c).normalized * 1.6f, "dual_h", 1); y.knock = Flat(c - y.Pos).normalized * 15; yield return new WaitForSeconds(.4f); Hit(3.2f, 2.8f, 50, b.color2, "", false); Cam.Shake(.5f); for (int k = 0; k < 4; k++) { Fx.Slash(t.Mid, Random.rotation, 2.2f, 140, ca); Hit(2.6f, 1, 10, b.color, "poison", false); yield return new WaitForSeconds(.09f); } break;
                case "p_akuma": Set(x, c + ax * 3, "cast_ground", 1.1f); Set(y, P.Pos - P.transform.forward * 1.4f, "cast_up", 1.1f); y.transform.rotation = P.transform.rotation; P.Buff("stone", 8); P.Buff("regen", 8); Fx.Glyph(P.Pos, cb, 2.4f, 4); yield return new WaitForSeconds(.5f); for (int k = 0; k < 10; k++) { var p = c + Quaternion.Euler(0, k * 36, 0) * Vector3.forward * 3.4f; p.y = Fx.Ground(p.x, p.z); Fx.Pillar(p, ca, .6f, 4.5f, .6f); } Sound.At("burst", c, 1, .8f); Hit(4.6f, 4.4f, 40, b.color, "burn", true); break;
                case "p_ryujin": Set(x, c + ax * 4, "cast_up", 1.1f); Set(y, c - ax * 4, "cast_up", 1.1f); P.Cleanse(); foreach (var f in allies) f.Cleanse(); yield return new WaitForSeconds(.5f); foreach (var f in P.Foes.Where(f => P.Dist(f) < 22).ToArray()) { for (int k = 0; k < 2; k++) Fx.Beam(f.Mid + Vector3.up * 9 + Random.insideUnitSphere, f.Mid, k == 0 ? ca : cb, .6f, .35f); Fx.Ring(f.Pos, ca, 2.4f, .4f); f.Take(P, new Blow { raw = pw * 4.6f, stagger = 40, heavy = true, magic = true, color = b.color, status = "chill", dir = f.Pos - P.Pos, unblock = true }); Sound.At("burst", f.Pos, .8f, 1.5f); yield return new WaitForSeconds(.08f); } Atmosphere.I.Flash(.35f); break;
            }
            Cam.Shake(.4f); yield return new WaitForSeconds(.5f); foreach (var f in new[] { x, y }) if (f) { f.invul = false; f.Trails(false); f.body.EndAct(); } pairing = false;
        }
        // ---- the black shard ------------------------------------------------------------------------------------------------
        IEnumerator Shard() { var c = Fx.C("a050ff"); var at = P.Pos + P.transform.right * .4f + Vector3.up * 1.2f; Sound.Play("shrine", .8f, .6f); Atmosphere.I.Flash(.25f); Cam.Shake(.25f); for (int i = 0; i < 26; i++) { Fx.Burst(at, i % 3 == 0 ? Fx.C(Race.All[i % Race.All.Count].glow) : c, 3, 1.4f, .22f, Fx.Star, 1.1f, Vector3.up, 1, .7f, true, .5f); if (i % 8 == 0) Fx.Ring(P.Pos, c, 3 + i * .15f, .8f); yield return null; yield return null; } }
    }
    /// The party's small panel beside the vitals: name, health, and the pair technique.
    public class PartyHud : MonoBehaviour
    {
        class Card { public RectTransform r; public Text n; public Image hp, icon; } Card[] cards; RectTransform pair; Text pt; Image pf;
        public static void Make(Transform hud) { var h = new GameObject("party", typeof(RectTransform)).AddComponent<PartyHud>(); var r = (RectTransform)h.transform; r.SetParent(hud, false); r.anchorMin = Vector2.zero; r.anchorMax = Vector2.one; r.offsetMin = r.offsetMax = Vector2.zero; h.Build(); foreach (var t in h.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = 5; }
        void Build()
        {
            cards = new Card[2]; for (int i = 0; i < 2; i++) { var r = Kit.Corner(transform, 0, 1, 48, -290 - i * 58, 330, 52, "ally"); Kit.Img(r, "stroke", new Color(.06f, .04f, .15f, .62f), -20, 0, 350, 52); cards[i] = new Card { r = r, icon = Kit.Img(r, "i_human", Kit.Gold, 6, 8, 36, 36), n = Kit.Shade(Kit.Txt(r, "", 54, 2, 240, 28, 22, Kit.Cream, TextAnchor.MiddleLeft)), hp = Kit.Bar(r, 54, 32, 230, 12, Kit.Jade) }; r.gameObject.SetActive(false); }
            pair = Kit.Corner(transform, 0, 1, 48, -410, 330, 44, "pair"); Kit.Img(pair, "stroke", new Color(.06f, .04f, .15f, .62f), -20, 0, 350, 44); pf = Kit.Bar(pair, 54, 34, 230, 6, Kit.Gold); pt = Kit.Shade(Kit.Txt(pair, "", 14, 0, 310, 34, 21, Kit.Gold, TextAnchor.MiddleLeft)); pair.gameObject.SetActive(false);
        }
        void Update()
        {
            var g = Game.I; if (!g || g.S == null) return; for (int i = 0; i < 2; i++) { var f = i < g.allies.Count ? g.allies[i] : null; cards[i].r.gameObject.SetActive(f); if (!f) continue; cards[i].n.text = Story.Talk[f.who].name + (f.dead ? $"   <color=#{Kit.Hx(Kit.Rose)}>down: stand close</color>" : g.order == "hold" ? "   holding" : ""); cards[i].icon.sprite = Kit.Sp("i_" + f.D.people); Kit.Fill(cards[i].hp, f.dead ? f.wake : f.hp / f.st.hp); cards[i].hp.color = f.dead ? Kit.Rose : Kit.Jade; }
            var b = g.P ? g.Pair : null; bool on = b != null && Bond.Level(g.S, b.id) == 2 && g.allies.Count == 2; pair.gameObject.SetActive(on); if (on) { pt.text = $"{Inp.Key("pair")}   {b.art}"; pt.color = g.PairReady ? Kit.Gold : Kit.Dim; Kit.Fill(pf, 1 - g.PairCool / 50); }
        }
    }
    /// Who walks with you, and how the six pairs stand.
    public class PartyPage : MenuPage
    {
        public override string key => "party";
        protected override void Build()
        {
            var g = Game.I; var S = g.S; Tabs(); var p = Panel(60, 200, 700, 790); var q = Panel(790, 200, 1070, 790); var v = Scroll(p, 30, 40, 640, 710); float y = 0; RectTransform d = null; var known = Game.Champions.Where(c => S.Flag("ally:" + c)).ToList();
            Kit.Txt(frame, g.Room == 0 ? "No one has joined you yet" : $"{(g.Room == 1 ? "One companion" : "Two companions")} may walk with you", 90, 138, 900, 40, 27, Kit.Dim);
            foreach (var id in known) { var c = id; var def = FoeDef.All["ally_" + c]; var b = Bond.Of(c); int lv = Bond.Level(S, b.id); bool on = g.With(c); Row(v, Story.Talk[c].name, 0, y, 630, () => { if (g.P.InCombat) { Sound.Play("deny"); return; } g.Enlist(c, !on); Rebuild(); }, 29, true, on ? "with you" : "at Moonveil", () => { if (d) UnityEngine.Object.DestroyImmediate(d.gameObject); d = Kit.Box(q, 60, 50, 950, 700, "detail"); Kit.Img(d, "i_" + def.people, Kit.C(Race.Get(def.people).glow), 0, 0, 96, 96); Kit.Title(d, Story.Talk[c].name, 124, 0, 800, 56, 42, Kit.Gold); Kit.Txt(d, def.title, 126, 58, 800, 34, 25, Kit.Dim); var t = Kit.Txt(d, def.lines[0], 0, 130, 930, 90, 28, Kit.Cream); float yy = 160 + Kit.Tall(t); bool met = S.Flag("ally:" + b.Other(c)); Kit.Title(d, met ? $"{b.An} and {b.Bn}" : "Someone they have not made peace with yet", 0, yy, 930, 44, 30, Kit.Gold); if (met) { for (int i = 0; i < 3; i++) Kit.Txt(d, Bond.Names[i], i * 190, yy + 54, 180, 36, 27, i == lv ? Kit.Jade : Kit.Dim, TextAnchor.UpperLeft, i == lv ? Kit.Bold : null); Kit.Txt(d, b.Text(lv), 0, yy + 100, 930, 70, 27, Kit.Cream); Kit.Txt(d, $"<color=#{Kit.Hx(lv == 2 ? Kit.Gold : Kit.Dim)}>{b.art}</color>    {b.says}{(lv == 2 ? $"  Press {Inp.Key("pair")} with both beside you." : "  Learned when they are bonded.")}", 0, yy + 180, 930, 70, 26, lv == 2 ? Kit.Cream : Kit.Dim); } }, 54, null, def.people, on ? Kit.Gold : Kit.Dim).baseCol = on ? Kit.Gold : Kit.Cream; y += 58; }
            if (known.Count == 0) Kit.Txt(p, "People join you when you have settled something with them. Nobody can be made to.", 60, 60, 580, 100, 27, Kit.Dim); Extent(v, y); Foot($"Enter to ask someone along, or to let them rest    {Inp.Key("focus")} focus    {Inp.Key("hold")} hold    {Inp.Key("regroup")} regroup");
        }
    }
}
