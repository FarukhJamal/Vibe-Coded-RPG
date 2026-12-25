using System.Linq;
using UnityEngine;
using UnityEngine.UI;
namespace EB
{
    /// Every people's weapons on one wall, and everything you carry: what each one is, what it is worth in your hands, and what it would be worth in theirs.
    public class ArsenalPage : MenuPage
    {
        public override string key => "arsenal"; static bool mine; RectTransform d; static readonly string[] N = { "Power", "Resonance", "Swiftness", "Reach", "Posture", "Critical" }; static readonly float[] Max = { 24, 24, 1.6f, 4, 44, 8 };
        protected override void Build()
        {
            var S = Game.I.S; Tabs(); d = null; Row(frame, "Weapons of the twelve peoples", 70, 100, 420, () => { mine = false; sel = 0; Rebuild(); }, 26, true, "", null, 44).baseCol = mine ? Kit.Dim : Kit.Gold; Row(frame, "What you carry", 510, 100, 260, () => { mine = true; sel = 0; Rebuild(); }, 26, true, "", null, 44).baseCol = mine ? Kit.Gold : Kit.Dim; var p = Panel(50, 150, 1180, 856); var q = Panel(1250, 150, 620, 856);
            void T(Transform at, Item i, float x, float y, float s) { var it = i; bool own = S.Count(i.id) > 0, on = S.Wearing(i.id) != ""; var b = Tile(at, x, y, s, Kit.Icon(i), own ? Kit.C(i.rarity) : Kit.A(Kit.C(i.rarity), .6f), () => Take(it), () => Show(q, it), i.id); if (on) Kit.Img(b.rt, "slot_edge", Kit.Gold, -3, -3, s + 6, s + 6); if (S.Plus(i.id) > 0) Kit.Shade(Kit.Txt(b.rt, "+" + S.Plus(i.id), 8, 2, 60, 28, 22, Kit.Gold, TextAnchor.MiddleLeft, Kit.Bold)); if (!own) Kit.Img(b.rt, "i_lock", Kit.A(Kit.Cream, .8f), s - 30, s - 30, 24, 24); }
            if (!mine) for (int k = 0; k < Race.All.Count; k++)
            {
                var r = Race.All[k]; float x = 28 + k % 2 * 566, y = 22 + k / 2 * 136; int b = Heritage.Bond(S, Heritage.First(r.id)); Kit.Img(p, "panel_soft", b == 2 ? new Color(1, 1, 1, 1) : new Color(1, 1, 1, .7f), x, y, 558, 130); Kit.Img(p, "i_" + r.id, Kit.A(Kit.C(r.glow), b == 0 ? .55f : 1), x + 22, y + 34, 60, 60); Kit.Title(p, r.name, x + 98, y + 24, 220, 40, 29, b == 2 ? Kit.Gold : Kit.Cream); Kit.Txt(p, Heritage.Word(b), x + 98, y + 66, 220, 30, 22, Heritage.Tone(b)); int j = 0; foreach (var i in Heritage.Of(r.id)) T(p, i, x + 322 + j++ * 114, y + 13, 104);
            }
            else { var v = Scroll(p, 36, 30, 1110, 796); int k = 0; foreach (var i in S.bag.Select(z => Item.Get(z.id)).Where(i => i != null && i.slot == "weapon").OrderByDescending(i => S.Wearing(i.id) != "").ThenByDescending(i => Heritage.Bond(S, i) == 2).ThenByDescending(i => i.tier)) { T(v, i, 10 + k % 8 * 134, 10 + k / 8 * 134, 116); k++; } Extent(v, 20 + (k + 7) / 8 * 134); }
            Foot("Enter to take a weapon in hand    Q and E to turn the page    Esc to close"); if (sel < 2 && btns.Count > 2) { int own = btns.FindIndex(b => Item.Get(b.id)?.people == S.race); sel = own > 0 && !mine ? own : 2; }
        }
        void Take(Item i)
        {
            var S = Game.I.S; if (S.Count(i.id) == 0) { Sound.Play("deny", .6f); return; } if (S.weapon == i.id) return; if (S.weapon2 == i.id) S.Swap(); else S.Equip("weapon", i.id); Sound.Play("item", .8f); Game.I.P.Redress(); Game.I.P.Rig.Sheathe(true); Tale.Event("wear", i.slot); Rebuild();
        }
        void Show(Transform q, Item i)
        {
            if (d) Object.DestroyImmediate(d.gameObject); d = Kit.Box(q, 0, 0, 620, 856, "detail"); var S = Game.I.S; var f = i.Fam; int b = Heritage.Bond(S, i); bool own = S.Count(i.id) > 0; string Col(Color c, string s) => $"<color=#{Kit.Hx(c)}>{s}</color>";
            Kit.Img(d, "disc", Kit.A(Kit.Ink, .75f), 205, 22, 210, 210); Kit.Img(d, "ring_thin", Kit.A(Kit.C(i.rarity), .8f), 205, 22, 210, 210); float s = i.people != "" ? 184 : 120; Kit.Img(d, "i_" + Kit.Icon(i), Kit.C(i.rarity), 310 - s / 2, 127 - s / 2, s, s);
            Kit.Title(d, i.name + (S.Plus(i.id) > 0 ? $" +{S.Plus(i.id)}" : ""), 20, 240, 580, 44, 32, Kit.C(i.rarity), TextAnchor.MiddleCenter); Kit.Txt(d, $"{i.Rank} {f.name.ToLower()}    " + (b == 2 ? Col(Kit.Jade, "Taught by blood") : f.Trained(S.cls) ? Col(Kit.Jade, "Trained") : Col(Kit.Rose, "Untrained: no branch or riposte")), 20, 284, 580, 30, 23, Kit.Dim, TextAnchor.MiddleCenter); Kit.Txt(d, i.desc, 40, 318, 540, 60, 23, Kit.Cream, TextAnchor.UpperCenter);
            Kit.Txt(d, b < 0 ? "Belongs to nobody in particular. The same in any hands." : Heritage.Line(S, i), 24, 382, 572, 34, 22, Heritage.Tone(b), TextAnchor.MiddleCenter, Kit.Bold); var a = Heritage.Figures(S, i, b); var full = Heritage.Figures(S, i, b < 0 ? -1 : 2);
            for (int k = 0; k < 6; k++) { float y = 428 + k * 38; Kit.Txt(d, N[k], 40, y, 150, 30, 23, Kit.Dim, TextAnchor.MiddleLeft); Kit.Img(d, "", new Color(.06f, .04f, .14f, .8f), 176, y + 9, 300, 12); if (full[k] > a[k] + .01f) Kit.Img(d, "", Kit.A(Kit.Jade, .32f), 176, y + 9, 300 * Mathf.Clamp01(full[k] / Max[k]), 12); Kit.Img(d, "", b == 0 && k is 0 or 1 or 4 ? Kit.Rose : Kit.Gold, 176, y + 9, 300 * Mathf.Clamp01(a[k] / Max[k]), 12); string u = k switch { 2 => $"{a[k] * 100:0}%", 3 => $"{a[k]:0.0} m", 5 => $"{a[k]:0.#}%", _ => $"{a[k]:0.#}" }; Kit.Txt(d, u + (full[k] > a[k] + .05f ? Col(Kit.Jade, $"  ({full[k]:0.#})") : ""), 486, y, 128, 30, 23, Kit.Cream, TextAnchor.MiddleLeft, Kit.Bold); }
            float yy = 664; if (i.people != "") { var g = Heritage.Gifts[i.people]; Kit.Img(d, "rule", Kit.A(Kit.Gold, .4f), 110, 656, 400, 12); Kit.Txt(d, Col(b == 2 ? Kit.Jade : Kit.Dim, $"{g.n}{(b == 2 ? "" : " (asleep)")}") + "   " + g.t, 40, 674, 540, 64, 23, b == 2 ? Kit.Cream : Kit.Dim); yy = 744; } else if (i.perkText != "") { Kit.Txt(d, i.perkText, 40, 674, 540, 64, 23, Kit.Gold); yy = 744; }
            if (i.people != "" && b != 2) Kit.Txt(d, $"In brackets: what it would be for {Heritage.Many(i.people)}.", 40, yy, 540, 28, 20, Kit.Dim); string at = S.Wearing(i.id); Kit.Txt(d, own ? at == "weapon" ? "In your hand" : at == "weapon2" ? "Second weapon. Enter to swap." : "Enter to take it in hand" : "Not yours yet. " + ShopScreen.Where(i), 40, yy + 30, 540, 60, 23, own ? Kit.Gold : Kit.Sky);
        }
    }
}
