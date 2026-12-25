using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace EB
{
    /// Weapons made by a people for their own hands. Class training decides which moves you know; blood decides how much of the weapon answers you.
    ///   2 own blood: the full weapon, taught by blood, and its gift is awake (a fused form counts as both of its bloods)
    ///   1 remembered: you carry that people's bloodline, so it works, a little stiffly, gift asleep
    ///   0 stranger: it is just heavy
    /// Weapons that belong to nobody in particular are always plain: factor one, no gift.
    public static class Heritage
    {
        static readonly float[] stat = { .60f, .85f, 1.30f }, strike = { .80f, .95f, 1.12f };
        public static int Bond(SaveData S, Item i) => i == null || i.people == "" ? -1 : i.people == S.race || S.Form is { } f && (f.a == i.people || f.b == i.people) ? 2 : S.bloods.Contains(i.people) ? 1 : 0;
        /// what the weapon adds to power and resonance, and what each blow is worth
        public static float Stat(int bond) => bond < 0 ? 1 : stat[bond]; public static float Strike(int bond) => bond < 0 ? 1 : strike[bond];
        public static string Word(int bond) => bond switch { 2 => "Your blood", 1 => "Remembered", 0 => "Stranger's hands", _ => "Anyone's" };
        public static Color Tone(int bond) => bond switch { 2 => Kit.Jade, 1 => Kit.Gold, 0 => Kit.Rose, _ => Kit.Dim };
        public static string Line(SaveData S, Item i) { int b = Bond(S, i); string r = Race.Get(i.people).name; return b switch { 2 => $"Your blood: weapon {Pct(stat[2])}, blows {Pct(strike[2])}, gift awake", 1 => $"{r} blood remembered: weapon {Pct(stat[1])}, blows {Pct(strike[1])}, gift asleep", _ => $"Made for {Many(i.people)}: weapon {Pct(stat[0])}, blows {Pct(strike[0])}, gift asleep" }; }
        static string Pct(float k) => $"{(k >= 1 ? "+" : "")}{Mathf.RoundToInt((k - 1) * 100)}%"; public static string Many(string r) => r switch { "elf" => "elves", "dwarf" => "dwarves", "dragonkin" => "dragonkin", "kitsune" => "kitsune", _ => Race.Get(r).name.ToLower() + "s" };
        /// the gift each people put into its weapons; only their own blood wakes it
        public static readonly Dictionary<string, (string n, string t)> Gifts = new()
        {
            ["human"] = ("Second Wind", "Landing the last cut of a chain returns 18 stamina and 5 focus."), ["elf"] = ("First Leaf", "+30% harm to foes above four fifths of their health."), ["dwarf"] = ("Rune of Weight", "Heavy blows wear down posture 40% faster."), ["goblin"] = ("Loose Change", "Blows out of a dodge hit 20% harder and cause bleeding."),
            ["hobgoblin"] = ("By the Manual", "Ripostes hit 35% harder."), ["ogre"] = ("Landslide", "Heavy blows that land shake everyone standing near."), ["vampire"] = ("House Call", "Blows return another 4% of their harm as health."), ["demon"] = ("Ember Clause", "Heavy blows burn. +20% harm to burning foes."),
            ["celestial"] = ("Answered Light", "Perfect guards restore 6% health and 12 focus."), ["kitsune"] = ("Foxfire", "Heavy blows that land throw a foxfire at the foe."), ["dragonkin"] = ("Stormwake", "The last cut of a chain calls down lightning."), ["revenant"] = ("Cold Company", "Heavy blows chill. +20% harm to chilled foes."),
        };
        /// cloth a b c, dark accent, cord, gold, metal, blade, glow, leather, wood, horn, scale: the same values the Blender icons are painted with
        static readonly Dictionary<string, string> dye = new()
        {
            ["human"] = "43455e 2f2b38 cabfae 2e2832 a83436 c89a4c 9a9aa4 dfe6f0 ffd890 5a3a30 7a5238 e8dcc0 4a8a7a", ["elf"] = "4c6238 5d8a42 d8cbb4 4a3a30 b88a3c c8a85c b0c8b0 e2ecdc a8f0a0 52382c 8a6444 e8dcc0 5a8a6a", ["dwarf"] = "4a3a34 3a3842 cfc2ae 3a3840 c08430 c8944a 8a8a94 d8dce4 ffb050 6c4630 7a5236 e8dcc0 4a8a7a", ["goblin"] = "3f5a60 3a343a a8875a 4a3a34 3c7078 b8925a 7c8088 cdd4d8 a8f060 6a4a34 7a5a3a d8c8a0 6a8a4a",
            ["hobgoblin"] = "3c3840 352f36 cbbba8 34323c b03a30 c09450 7a7a84 d4d8e0 ff9040 4a3a36 6a4632 e8dcc0 4a8a7a", ["ogre"] = "5a4e4a 6c8a4c c8b498 3a3640 a03c38 a8885a 8c8a90 ccd0d8 a8b4e0 5a4236 7a5a40 e8dcc4 4a8a7a", ["vampire"] = "6e2438 3a2c34 e0d4cc 30262c b02438 c89a50 a8a8b4 e8e8f0 ff4058 4a342e 5a3a34 d8c8b8 4a8a7a", ["demon"] = "2f2a30 3a343a b88a50 2e2a32 8a2430 b08850 5a545e b8a8a8 ff6a2a 3e3032 4a3634 6a5054 4a3a4a",
            ["celestial"] = "34508c 33406e eae0d4 e4ded6 4a6ab0 d8ac5c dcd6d0 f0f4fc a8d8ff 6a5040 a8845a f0e8dc 4a8a9a", ["kitsune"] = "b83a40 54262c f0e4dc 3a262c c02c38 d0a050 a8a8b4 f0ecf0 ff80a0 54392e 7a4a38 e8dcc0 4a8a7a", ["dragonkin"] = "2e6a78 2c3a4a e0d8cc 2c3440 b08a40 c89c50 7c8894 dce8f0 70e0f0 4c3a34 5a4238 e0cca4 2f7a84", ["revenant"] = "4a5470 3a3c4c a8a4a4 44444f 8a8ab0 86765e 74747e b0b8c4 68e8ff 463a3a 5a4a44 d8d0c0 4a6a7a",
        };
        public static string Glow(string people) => dye[people].Split(' ')[8]; static readonly Dictionary<string, Texture2D> pals = new();
        /// a heritage weapon keeps its own colours whoever carries it
        public static Texture2D Palette(string people) { if (pals.TryGetValue(people, out var t) && t) return t; var d = dye[people].Split(' '); return pals[people] = PaletteBuilder.Build(new Look { cloth = string.Join(",", d.Take(5)), gold = d[5], metal = d[6], blade = d[7], glow = d[8], leather = d[9], wood = d[10], horn = d[11], scale = d[12] }); }
        /// h_ogre_maul is held as a maul; everything else is held as itself
        public static string Kind(string model) => model.StartsWith("h_") ? model[(model.LastIndexOf('_') + 1)..] : model; public static string People(string model) => model.StartsWith("h_") ? model.Split('_')[1] : "";
        public static IEnumerable<Item> Of(string people) => Item.All.Values.Where(i => i.people == people).OrderBy(i => i.tier); public static Item First(string people) => Of(people).First(); public static Item Second(string people) => Of(people).Last();
        /// six honest numbers for the arsenal: power, resonance, blows a second (relative), reach in metres, posture, critical
        public static float[] Figures(SaveData S, Item i, int bond) { var f = i.Fam; float u = 1 + .22f * S.Plus(i.id), k = Stat(bond); return new[] { i.power * u * k, i.spirit * u * k, f.light.Average(x => x.speed) * i.pace, f.light.Average(x => x.reach) * i.reach, f.light.Average(x => x.pos) * i.impact * Strike(bond), i.crit * 100 }; }
        // tier, model, family, name, line, pace, reach, impact, share of the usual power
        public static readonly (string people, int t, string kind, string fam, string n, string d, float pace, float reach, float impact, float power)[] Forge =
        {
            ("human", 1, "katana", "katana", "Wayfarer's Promise", "Every keeper of it has added one notch to the scabbard and no names.", 1.05f, 1, 1, 1), ("human", 2, "odachi", "nodachi", "Cherry Crest", "The crest belongs to a house that gave its rice away and was never forgiven.", 1.04f, 1.03f, 1, 1),
            ("elf", 1, "bow", "bow", "The Unhurried", "Still growing. It asks to be watered on the road.", .95f, 1, 1.05f, 1.1f), ("elf", 2, "staff", "staff", "Moonflower Crook", "It opens at night, like the archive.", 1.04f, 1, 1, 1),
            ("dwarf", 1, "hammer", "sword", "Hearthwall", "A hammer to build the wall, a shield to be it.", .92f, .98f, 1.35f, 1.05f), ("dwarf", 2, "maul", "maul", "The Ledger", "The rune on its face is a receipt.", .92f, 1, 1.25f, 1.08f),
            ("goblin", 1, "dagger", "daggers", "Unlisted Pair", "Neither appears on any census.", 1.14f, .95f, .85f, .94f), ("goblin", 2, "sickle", "sickles", "Receipts", "Proof of purchase, with teeth.", 1.12f, 1, .92f, .96f),
            ("hobgoblin", 1, "spear", "spear", "Standard-Bearer", "Follow the cloth. Mind the point.", 1, 1.06f, 1.1f, 1), ("hobgoblin", 2, "katana", "katana", "Scarlet Commission", "Issued to officers who refused at least one order.", .96f, 1, 1.22f, 1.06f),
            ("ogre", 1, "maul", "maul", "Bridge-Stone", "The one stone left over. The bridge is still standing.", .84f, 1.08f, 1.4f, 1.15f), ("ogre", 2, "greataxe", "axe", "Avalanche Flower", "It blooms once a swing.", .88f, 1.08f, 1.3f, 1.14f),
            ("vampire", 1, "rapier", "runeblade", "Physician's Visit", "It finds the vein politely.", 1.1f, 1.04f, .88f, 1), ("vampire", 2, "scythe", "scythe", "Long Mourning", "Red all the way through. Nobody painted it.", 1.05f, 1.03f, .95f, 1.02f),
            ("demon", 1, "glaive", "glaive", "Broken Clause", "The edge is where the contract was torn.", .97f, 1.03f, 1.1f, 1.08f), ("demon", 2, "greatsword", "greatsword", "Kept Promise", "The cracks are not damage. That is the promise.", .95f, 1.03f, 1.15f, 1.12f),
            ("celestial", 1, "sword", "sword", "Choir's Answer", "It was silent for nine hundred years and is sorry.", 1.05f, 1, 1, 1), ("celestial", 2, "spear", "spear", "Sunwheel", "Hold it up and it is noon for one person.", 1.05f, 1.05f, 1, 1.03f),
            ("kitsune", 1, "fan", "fan", "The Ninth Door", "Open, it is a door. Closed, it is an argument.", 1.08f, 1.05f, .95f, 1), ("kitsune", 2, "sickle", "sickles", "Both Halves of the Moon", "One was borrowed. The other was not returned.", 1.1f, 1.06f, .92f, 1),
            ("dragonkin", 1, "glaive", "glaive", "River Fin", "Shed in spring, sharpened by the current.", 1.03f, 1.05f, 1, 1.02f), ("dragonkin", 2, "greatsword", "greatsword", "Last Weather", "The dragon on the blade turns its head before rain.", 1, 1.05f, 1.08f, 1.06f),
            ("revenant", 1, "fists", "gauntlets", "Gravewrapped Hands", "Buried in them. Kept them.", 1.08f, 1.08f, 1, .98f), ("revenant", 2, "katana", "katana", "Unfinished Sentence", "Three pieces missing. It remembers where they are.", 1.06f, 1, .95f, 1.04f),
        };
    }
}
