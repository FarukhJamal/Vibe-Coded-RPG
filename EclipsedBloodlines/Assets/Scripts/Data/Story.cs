using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Text.RegularExpressions;
using UnityEngine;
namespace EB
{
    public class Line { public string text, cond = "", who = ""; } public class Choice { public string text, cond = "", go = ""; public string[] fx = Array.Empty<string>(); }
    public class Node { public string id, cond = ""; public string[] fx = Array.Empty<string>(); public List<Line> lines = new(); public List<Choice> choices = new(); public bool hidden; }
    public class Talker { public string id, name; public float voice = 1; public List<Node> nodes = new(); }
    public class Stage { public string kind, target, region, text; public int count = 1; }
    public class Quest { public string id, name, kind, region = "", from = "", desc = "", next = "", need = ""; public List<Stage> stages = new(); public string[] reward = Array.Empty<string>(); }
    /// Parses Resources/story.txt: every conversation, quest and book in the game lives there as plain text.
    public static class Story
    {
        public static readonly Dictionary<string, Talker> Talk = new(); public static readonly Dictionary<string, Quest> Quests = new(); public static readonly Dictionary<string, (string title, string text)> Lore = new();
        static string Q(string s) { int a = s.IndexOf('"'), b = s.LastIndexOf('"'); return a >= 0 && b > a ? s.Substring(a + 1, b - a - 1) : ""; } static string Br(string s, char o, char c) { var t = Regex.Replace(s, "\"[^\"]*\"", m => new string(' ', m.Length)); int a = t.IndexOf(o), b = t.IndexOf(c, Math.Max(0, a)); return a >= 0 && b > a ? s.Substring(a + 1, b - a - 1) : ""; } static string[] Sp(string s) => s.Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries);
        static Story()
        {
            Talker t = null; Node n = null; Quest q = null; string lore = null; int ln = 0; foreach (var raw in Resources.Load<TextAsset>("story").text.Replace("\r", "").Split('\n'))
            {
                ln++; var s = raw.Trim(); if (s == "" || s.StartsWith("//")) continue; var w = Sp(s); try
                {
                    if (w[0] == "npc") { t = new Talker { id = w[1], name = Q(s) }; q = null; lore = null; var v = w.FirstOrDefault(x => x.StartsWith("voice:")); if (v != null) t.voice = F(v[6..]); Talk[t.id] = t; }
                    else if (w[0] == "node") { n = new Node { id = w[1], hidden = w[1].StartsWith("."), cond = Br(s, '[', ']'), fx = Sp(Br(s, '{', '}').Replace(',', ' ')) }; t.nodes.Add(n); }
                    else if (w[0] == "quest") { q = new Quest { id = w[1], kind = w[2], name = Q(s) }; foreach (var x in w.Skip(3)) { if (x.StartsWith("in:")) q.region = x[3..]; if (x.StartsWith("from:")) q.from = x[5..]; if (x.StartsWith("next:")) q.next = x[5..]; if (x.StartsWith("need:")) q.need = x[5..]; } Quests[q.id] = q; t = null; lore = null; }
                    else if (w[0] == "desc") q.desc = Q(s); else if (w[0] == "stage") { var st = new Stage { kind = w[1], target = w[2], text = Q(s), region = q.region }; foreach (var x in w.Skip(3)) { if (x.StartsWith("@")) st.region = x[1..]; if (x.StartsWith("x") && int.TryParse(x[1..], out var c)) st.count = c; } q.stages.Add(st); } else if (w[0] == "reward") q.reward = w.Skip(1).ToArray();
                    else if (w[0] == "lore") { lore = w[1]; Lore[lore] = (Q(s), ""); t = null; q = null; } else if (lore != null) Lore[lore] = (Lore[lore].title, (Lore[lore].text + "\n" + s).Trim());
                    else if (s[0] == '>') { int ar = s.LastIndexOf("->"); n.choices.Add(new Choice { text = Q(ar > 0 && s.LastIndexOf('"') > ar ? s[..ar] : s), cond = Br(s, '[', ']'), go = ar > 0 ? Sp(s[(ar + 2)..])[0].Trim('{') : "", fx = Sp(Br(s, '{', '}').Replace(',', ' ')) }); }
                    else if (s.Contains('"')) { var pre = s[..s.IndexOf('"')]; n.lines.Add(new Line { text = Q(s), cond = Br(pre, '(', ')'), who = Regex.Match(Regex.Replace(pre, @"\([^)]*\)", ""), @"(\w+):").Groups[1].Value }); } else Debug.LogError($"[EB] story line {ln}: {s}");
                }
                catch (Exception e) { Debug.LogError($"[EB] story line {ln}: {s} — {e.Message}"); }
            }
        }
        public static float F(string s) => float.Parse(s, CultureInfo.InvariantCulture);
        /// "flag,!flag,q:x,q:x=2,done:x,race:elf,blood:x,bloods>=5,rep:elf>=2,item:x,lv>=4"
        public static bool Test(string cond, SaveData S)
        {
            if (string.IsNullOrWhiteSpace(cond)) return true; foreach (var c0 in cond.Split(new[] { ',', ' ' }, StringSplitOptions.RemoveEmptyEntries))
            {
                var c = c0; bool not = c[0] == '!'; if (not) c = c[1..]; bool r; if (c.Contains(">=")) { var k = c.Split(new[] { ">=" }, StringSplitOptions.None); int v = k[0] == "bloods" ? S.bloods.Count : k[0] == "lv" ? S.level : k[0] == "fusions" ? S.fusions.Count : k[0] == "coin" ? S.coin : k[0].StartsWith("rep:") ? S.Rep(k[0][4..]) : k[0] == "oaths" ? S.flags.Count(f => f.StartsWith("oath:")) : 0; r = v >= int.Parse(k[1]); }
                else if (c.StartsWith("q:")) { var k = c[2..].Split('='); var a = S.quests.FirstOrDefault(x => x.id == k[0]); r = a != null && !a.done && (k.Length < 2 || a.stage == int.Parse(k[1])); } else if (c.StartsWith("done:")) r = S.quests.Any(x => x.id == c[5..] && x.done); else if (c.StartsWith("race:")) r = S.race == c[5..]; else if (c.StartsWith("class:")) r = S.cls == c[6..]; else if (c.StartsWith("blood:")) r = S.bloods.Contains(c[6..]); else if (c.StartsWith("fusion:")) r = S.fusions.Contains(c[7..]); else if (c.StartsWith("form:")) r = S.form == c[5..]; else if (c.StartsWith("item:")) r = S.Count(c[5..]) > 0; else r = S.Flag(c); if (r == not) return false;
            } return true;
        }
        /// authoring errors surface in tests rather than in play
        public static List<string> Validate()
        {
            var e = new List<string>(); foreach (var t in Talk.Values) foreach (var n in t.nodes) { foreach (var c in n.choices) { if (c.go != "" && c.go != "end" && t.nodes.All(x => x.id != c.go)) e.Add($"{t.id}/{n.id}: no node {c.go}"); foreach (var f in c.fx) Fx_(t.id, f, e); } foreach (var f in n.fx) Fx_(t.id, f, e); if (n.lines.Count == 0) e.Add($"{t.id}/{n.id}: silent"); }
            foreach (var q in Quests.Values) { foreach (var s in q.stages) { var r = Regions.All.GetValueOrDefault(s.region); if (r == null) { e.Add($"quest {q.id}: region {s.region}"); continue; } bool ok = s.kind switch { "talk" => r.npcs.Any(n => n.id == s.target) || r.arenas.Any(a => a.foe == s.target), "use" => r.spots.Any(p => p.id == s.target), "clear" => r.camps.Any(c => c.id == s.target), "beat" => r.arenas.Any(a => a.foe == s.target), "goto" => Regions.All.ContainsKey(s.target), "fuse" => Fusion.Get(s.target) != null, "lamp" => r.lamps.Any(l => l.id == s.target), _ => false }; if (!ok) e.Add($"quest {q.id}: cannot find {s.kind} {s.target} in {s.region}"); } foreach (var w in q.reward) Fx_("quest " + q.id, w, e); if (q.next != "" && !Quests.ContainsKey(q.next)) e.Add($"quest {q.id}: next {q.next}"); if (q.from != "" && !Talk.ContainsKey(q.from)) e.Add($"quest {q.id}: from {q.from}"); }
            foreach (var r in Regions.All.Values) { foreach (var n in r.npcs) if (!Talk.ContainsKey(n.id)) e.Add($"{r.id}: npc {n.id} has nothing to say"); foreach (var s in r.spots) if (s.lore != "" && !Lore.ContainsKey(s.lore)) e.Add($"{r.id}: lore {s.lore}"); foreach (var c in r.camps) foreach (var f in c.foes) if (!FoeDef.All.ContainsKey(f)) e.Add($"{r.id}: foe {f}"); foreach (var x in r.exits) if (!Regions.All.ContainsKey(x.to)) e.Add($"{r.id}: exit {x.to}"); else if (Regions.All[x.to].lamps.All(l => l.id != x.lamp) && Regions.All[x.to].exits.All(y => y.to != r.id)) e.Add($"{r.id}: arrival in {x.to}"); foreach (var c in r.chests) foreach (var l in c.loot.Split(' ')) Fx_(r.id + " chest", l.StartsWith("coin") ? l : "give:" + l, e); } return e;
        }
        static void Fx_(string at, string f, List<string> e) { var k = f.Split(':'); if (k[0] is "give" or "take") { if (!Item.Expand(k[1].Split('*')[0]).Any()) e.Add($"{at}: item {k[1]}"); } else if (k[0] is "quest") { if (!Quests.ContainsKey(k[1])) e.Add($"{at}: quest {k[1]}"); } else if (k[0] == "fight") { if (!FoeDef.All.ContainsKey(k[1])) e.Add($"{at}: foe {k[1]}"); } else if (k[0] == "lore") { if (!Lore.ContainsKey(k[1])) e.Add($"{at}: lore {k[1]}"); } else if (k[0] is not ("flag" or "unflag" or "coin" or "xp" or "rep" or "shop" or "forge" or "train" or "fuse" or "restyle" or "travel" or "heal" or "ending" or "blood" or "oath" or "spar" or "title" or "join")) e.Add($"{at}: effect {f}"); }
    }
    /// Quest progress and story effects applied to the save.
    public static class Tale
    {
        static SaveData S => Game.I.S; public static QuestState St(string id) => S.quests.FirstOrDefault(q => q.id == id); public static bool Active(string id) => St(id) is { done: false }; public static Stage Now(QuestState q) => q == null || q.done ? null : Story.Quests[q.id].stages[Mathf.Min(q.stage, Story.Quests[q.id].stages.Count - 1)];
        public static QuestState Tracked { get { var t = St(S.tracked); if (t != null && !t.done) return t; return S.quests.Where(q => !q.done).OrderBy(q => Story.Quests[q.id].kind == "main" ? 0 : 1).FirstOrDefault(); } }
        public static void Begin(string id) { if (St(id) != null) return; var q = Story.Quests[id]; S.quests.Add(new QuestState { id = id }); if (q.kind == "main" || Tracked == null || Story.Quests[Tracked.id].kind != "main") S.tracked = id; Hud.Banner(q.kind == "main" ? "New Chapter" : "New Quest", q.name); Sound.Play("quest"); Settle(); Game.I.Refresh(); }
        /// some stages may already be satisfied when they begin
        static void Settle() { bool moved; do { moved = false; foreach (var q in S.quests.Where(q => !q.done).ToArray()) { var s = Now(q); bool ok = s.kind == "beat" && S.Flag(s.target) || s.kind == "goto" && S.region == s.target || s.kind == "clear" && S.Flag("clear:" + s.target) || s.kind == "use" && S.Flag("used:" + s.target) || s.kind == "fuse" && S.fusions.Contains(s.target) || s.kind == "lamp" && S.lamps.Contains(s.target); if (ok) { Step(q); moved = true; } } } while (moved); }
        static void Step(QuestState q) { var d = Story.Quests[q.id]; q.stage++; q.count = 0; if (q.stage >= d.stages.Count) { q.done = true; Hud.Banner(d.kind == "main" ? "Chapter Complete" : "Quest Complete", d.name); Sound.Play("quest_done"); foreach (var r in d.reward) Apply(r); if (S.tracked == q.id) S.tracked = ""; if (d.next != "") Begin(d.next); } else { Sound.Play("quest", .6f, 1.2f); Hud.Nudge(Now(q).text); } }
        public static void Event(string kind, string target) { foreach (var q in S.quests.Where(q => !q.done).ToArray()) { var s = Now(q); if (s.kind == kind && s.target == target && (kind is not ("talk" or "use" or "clear") || s.region == S.region) && ++q.count >= s.count) Step(q); } Settle(); Game.I.Refresh(); }
        public static void Apply(string f)
        {
            var k = f.Split(':'); string a = k.Length > 1 ? k[1] : ""; switch (k[0])
            {
                case "flag": S.Set(a); break; case "unflag": S.flags.Remove(a); break; case "quest": Begin(a); break; case "give": { var p = a.Split('*'); int n = p.Length > 1 ? int.Parse(p[1]) : 1; Loot(p[0], n); break; } case "take": S.Give(a, -1); break; case "coin": Coin(int.Parse(a)); break; case "xp": Game.I.Xp(int.Parse(a)); break; case "rep": { var p = a.Split('+'); int n = p.Length > 1 ? int.Parse(p[1]) : 1; S.AddRep(p[0], n); Hud.Nudge($"{(p[0] == "kin" ? "Kin" : Race.Get(p[0]).name)} trust +{n}"); break; } case "blood": Game.I.Blood(a); break; case "oath": S.Set("oath:" + a); Hud.Banner("Oath Sworn", FoeDef.All["g_" + a].name); break; case "lore": S.See("lore:" + a); break; case "heal": Game.I.P.Rest(); break; case "title": break; default: Game.I.Do(f); break;
            }
        }
        public static void Loot(string id, int n) { var set = Item.Expand(id).ToArray(); if (set.Length > 1) { foreach (var x in set) Loot(x.id, 1); return; } var i = set.FirstOrDefault(); if (i == null) { Debug.LogError("[EB] loot " + id); return; } if (i.slot == "weapon" && i.cls != "" && i.cls != S.cls) { var o = Item.Get($"w_{S.cls}{i.tier}"); i = o; } if (i.Equip && S.Count(i.id) > 0) { Coin(i.price / 3); return; } S.Give(i.id, n); Hud.Got(i, n); Sound.Play("item"); }
        public static void Coin(int n) { if (S.race == "goblin" && n > 0) n = Mathf.RoundToInt(n * 1.3f); S.coin = Mathf.Max(0, S.coin + n); if (n > 0) { Hud.Coin(n); Sound.Play("coin"); } }
        public static Node Entry(string id) { if (!Story.Talk.TryGetValue(id, out var t)) return null; return t.nodes.FirstOrDefault(n => !n.hidden && Story.Test(n.cond, S)); }
    }
}
