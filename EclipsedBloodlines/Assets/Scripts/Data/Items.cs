using System.Collections.Generic;
using System.Linq;
namespace EB
{
    /// Everything that can sit in a bag. Equipment changes both numbers and what the character visibly wears.
    public class Item
    {
        public string id, name, desc, slot = "misc", cls = "", icon = "◆", fam = "", set = "", setName = "", outfit = "", alt = "", perk = "", perkText = "", people = "", art = ""; public float pace = 1, reach = 1, impact = 1; public int price, tier, weight; public float power, spirit, guard, hp, sta, mana, crit, leech; public System.Action<Look> style; public string rarity = "d8d4e8";
        public static readonly Dictionary<string, Item> All = new(); public static Item Get(string id) => id != null && All.TryGetValue(id, out var i) ? i : null;
        static void A(Item i) => All[i.id] = i; public bool Equip => slot is "weapon" or "torso" or "arms" or "legs" or "feet" or "head" or "acc"; public bool Body => slot is "torso" or "arms" or "legs" or "feet"; public Family Fam => fam == "" ? null : Family.Get(fam); public string Rank => new[] { "Common", "Fine", "Relic", "Mythic" }[tier]; public string Heft => new[] { "Light", "Medium", "Heavy" }[weight]; public static readonly string[] Pieces = { "torso", "arms", "legs", "feet" };
        /// a set name stands for its four pieces, in shops, chests and rewards
        public static IEnumerable<Item> Expand(string id) => Get(id) is { } i ? new[] { i } : Pieces.Select(p => Get($"{id}_{p[0]}")).Where(x => x != null);
        static readonly string[] R = { "d8d4e8", "90d8ff", "d8a0ff", "ffc860" };
        static Item()
        {
            // ---- consumables and materials
            A(new Item { id = "dew", name = "Moon Dew", slot = "use", icon = "●", price = 24, desc = "Restores 45% health. Gathered before the moon notices." });
            A(new Item { id = "ink", name = "Spirit Ink", slot = "use", icon = "◐", price = 26, desc = "Restores half your focus. Tastes of unfinished letters." });
            A(new Item { id = "tonic", name = "Ox-Root Tonic", slot = "use", icon = "▲", price = 34, desc = "Strengthens every attribute for 40 seconds." });
            A(new Item { id = "salve", name = "Clean Linen Salve", slot = "use", icon = "✚", price = 18, desc = "Cures poison, burning, bleeding and chill, and mends a little." });
            A(new Item { id = "ore", name = "Moonsteel", icon = "◈", price = 40, desc = "Star-cold metal. Smiths use it to improve weapons and armour.", rarity = R[1] });
            A(new Item { id = "tear", name = "Eclipse Tear", icon = "✦", price = 150, desc = "A drop of light that fell when the Flame broke. Needed for the last tempering.", rarity = R[2] });
            // ---- weapons: every one belongs to a family; anyone may carry any of them, training decides what they can do with it
            string[] blade = { "", "b8e4ff", "ffd890", "ffe0b0" }, wglow = { "", "70c0ff", "ff9a40", "ffb060" }, trim = { "", "c8d4e8", "f0c050", "ffd070" };
            Item V(string id, string fam, int t, string n, string d, string model = "", string perk = "", string perkText = "", string cls = "")
            {
                var f = Family.Get(fam); float m = f.magic ? 1.6f : 0; string mo = model != "" ? model : f.model; var i = new Item { id = id, name = n, desc = d, slot = "weapon", fam = fam, cls = cls, icon = "⚔", tier = t, price = 60 + t * 190, power = 2 + t * 4.5f - m, spirit = f.magic ? 3 + t * 5 : t * 1.5f, crit = t * .015f, rarity = R[t], perk = perk, perkText = perkText };
                i.style = l => { l.weapon = mo; l.offhand = f.off; if (t > 0) { l.blade = blade[t]; l.glow = wglow[t]; l.gold = trim[t]; } }; A(i); return i;
            }
            void W(string cls, string model, params string[] n) { for (int t = 0; t < 3; t++) V($"w_{cls}{t}", Family.Start(cls), t == 2 ? 2 : t, n[t * 2], n[t * 2 + 1], model, cls: cls); }
            W("samurai", "", "Reedsteel Katana", "Plain, honest, sharp.", "Mooncut Blade", "Folded under a new moon so it would learn restraint.", "Last Word", "It has never needed a second one.");
            W("assassin", "", "Paired Thorns", "Kitchen-sized. Not for kitchens.", "Whisper & Denial", "Named by the person they were not used on.", "Two Small Eclipses", "Light bends to avoid the edge.");
            W("berserker", "", "Woodsman's Grief", "It used to fell trees.", "Avalanche Clause", "Dwarf-forged, ogre-balanced, legally discouraged.", "The Argument", "Settles it.");
            W("paladin", "", "Squire's Pair", "Sword and shield, both borrowed.", "Dawnward Shield", "The shield is older than the vow painted on it.", "Noon Without Shadow", "It hums in the presence of excuses.");
            W("ranger", "", "Yew Longbow", "Smells of rain.", "Whisper Bow", "The string is one hair from something patient.", "Horizon's Rib", "Bent once, for a wager, by the sky.");
            W("mage", "", "Apprentice's Crescent", "The crystal is mostly glass.", "Ashwoven Staff", "The wood burned once and decided not to again.", "Conclusion", "The arithmetic, finished.");
            W("necromancer", "", "Harvest Scythe", "Wheat does not talk back.", "Chorister's Hook", "It keeps time.", "The Long Vowel", "What the dead say when they finally agree.");
            W("monk", "", "Prayer Wraps", "Washed a thousand times.", "River-Stone Knuckles", "Smoothed by someone's lifelong habit.", "Open Hand of Heaven", "The gentlest thing that ever broke a gate.");
            W("spellblade", "", "Duelist's Preface", "Light, quick, talkative.", "Footnote in Silver", "Every rune is a correction.", "Final Draft", "Steel and sorcery, no longer arguing.");
            W("druid", "druidstaff", "Green Branch", "Still putting out leaves.", "Elder Antler", "Shed, thanked for, and carved.", "First Tree's Finger", "It points. The forest looks.");
            V("x_nodachi0", "nodachi", 0, "Field Nodachi", "Made for cutting reeds, and whoever hid in them."); V("x_nodachi1", "nodachi", 1, "Long Dusk", "By the time it lands, it is evening.");
            V("x_great0", "greatsword", 0, "Gatekeeper's Slab", "It was a hinge."); V("x_great1", "greatsword", 1, "Stormbreak", "Skyreach steel. It leans into the wind.", perk: "break", perkText: "Attacks deal 15% more posture damage.");
            V("x_spear0", "spear", 0, "Levy Spear", "Issued to farmers. Returned by few."); V("x_spear1", "spear", 1, "Ninth Company", "Drilled ten thousand times a year.", perk: "break", perkText: "Attacks deal 15% more posture damage.");
            V("x_glaive0", "glaive", 1, "Rune Glaive", "The rune says: careful."); V("x_glaive1", "glaive", 2, "Ember Glaive", "Quenched in the wrong river.", perk: "burn", perkText: "Heavy attacks set foes alight.");
            V("x_maul0", "maul", 0, "Hearth Maul", "Makes nails nervous."); V("x_maul1", "maul", 1, "Ironheart Maul", "Bram's first honest mistake.", perk: "break", perkText: "Attacks deal 15% more posture damage.");
            V("x_fan0", "fan", 0, "Shrine Fan", "It has blessed four hundred weddings."); V("x_fan1", "fan", 2, "Red Moon Fan", "Folds the night in half.", perk: "chill", perkText: "Heavy attacks chill foes.");
            V("x_sickle0", "sickles", 0, "Reed Sickles", "Good for reeds. Good for ropes."); V("x_sickle1", "sickles", 1, "Twin Crescents", "The moon had a spare.", perk: "bleed", perkText: "Heavy attacks cause bleeding.");
            V("x_scythe1", "scythe", 2, "Matron's Hook", "Velvet grip. Nothing else about it is soft.", perk: "leech", perkText: "Ripostes and executions restore 8% health."); V("x_gauntlet1", "gauntlets", 1, "Tide-Worn Cestus", "The sea gave them back.", perk: "break", perkText: "Attacks deal 15% more posture damage.");
            V("x_oath", "katana", 3, "Oathkeeper", "Kaito carried it into the last war and could not put it down. He has put it down.", perk: "oath", perkText: "Perfect guards restore 6% health and hold your next strike's edge: +25% riposte damage.");
            // ---- the twelve peoples' own weapons, two each: see Heritage
            foreach (var h in Heritage.Forge)
            {
                string mo = $"h_{h.people}_{h.kind}"; var i = V(mo, h.fam, h.t, h.n, h.d, mo); i.people = h.people; i.art = mo; i.pace = h.pace; i.reach = h.reach; i.impact = h.impact; i.power *= h.power; i.price = h.t == 1 ? 250 : 520; string of = i.Fam.off == "" ? "" : i.Fam.off == "shield" ? $"h_{h.people}_shield" : mo, gl = Heritage.Glow(h.people); i.style = l => { l.weapon = mo; l.offhand = of; l.glow = gl; };
            }
            // ---- armour: sets of four pieces, each piece worn and seen on its own
            void G(string id, string n, string d, int t, int weight, string outfit, string alt, float g, float hp, string dye, string metal, string pieces, float spirit = 0, float mana = 0, float sta = 0, string gold = "")
            {
                var nm = pieces.Split('|'); string[] sl = { "torso", "arms", "legs", "feet" }; float[] sh = { .42f, .18f, .26f, .14f }; for (int k = 0; k < 4; k++) { int q = k; A(new Item { id = $"{id}_{sl[k][0]}", name = nm[k], desc = k == 0 ? d : $"Part of the {n}.", slot = sl[k], set = id, setName = n, weight = weight, tier = t, icon = "⛨", price = Mathf_(60 + t * 150, sh[k] * 1.6f), guard = g * sh[k], hp = hp * sh[k], spirit = spirit * sh[k], mana = mana * sh[k], sta = sta * sh[k], rarity = R[t], outfit = outfit, alt = alt, style = q == 0 ? l => { if (dye != "") l.cloth = dye; if (metal != "") l.metal = metal; if (gold != "") l.gold = gold; } : null }); }
            }
            static int Mathf_(float a, float b) => (int)System.Math.Round(a * b);
            foreach (var c in ClassDef.All) G("s_" + c.id, c.name + "'s Kit", "What you set out in. Mended in four different threads.", 0, c.id is "paladin" ? 2 : c.id is "samurai" or "berserker" or "spellblade" ? 1 : 0, c.outfit, "", c.id is "paladin" ? 3 : c.id is "samurai" or "berserker" or "spellblade" ? 2 : 1, 0, "", "", $"{c.name}'s Coat|{c.name}'s Sleeves|{c.name}'s Leggings|{c.name}'s Boots");
            G("a_village", "Lampkeeper's Travel Wear", "Moonveil indigo, lined for night watches.", 1, 0, "ren_a", "", 3, 14, "43455e,2f2b38,cabfae,2e2832,8a3b36", "9a9aa4", "Lampkeeper's Coat|Lampkeeper's Wraps|Lampkeeper's Hakama|Lampkeeper's Sandals", sta: 8);
            G("a_elf", "Verdant Watch Raiment", "Grown rather than sewn.", 1, 0, "ranger", "", 2.5f, 8, "4c6238,5d6e42,d8cbb4,4a3a30,b88a3c", "b0c8b0", "Leaf-Veined Mantle|Bracken Sleeves|Pathfinder's Skirts|Moss-Quiet Boots", 3, 14);
            G("a_reed", "Silver Reed Armour", "Lacquer over discipline.", 1, 1, "samurai", "", 5, 18, "2a5a7a,2c2c3a,c8c0b0,24303c,d08a30", "9a9aa8", "Silver Reed Cuirass|Silver Reed Sode|Silver Reed Kusazuri|Silver Reed Greaves", sta: 6);
            G("a_hob", "Vermilion Drill Armour", "Every buckle is where the manual says.", 2, 2, "general", "", 7, 26, "403a42,332e34,b8a890,3c3a44,a03a34", "7a7a84", "General's Cuirass|General's Pauldrons|General's Tassets|General's Sabatons");
            G("a_dwarf", "Hearthplate", "Still remembers the fire.", 2, 2, "warden", "", 8, 20, "4a3a34,34333c,c8b490,403c46,c08a34", "8a8a90", "Hearthplate|Forge Gauntlets|Hearth Tassets|Ironshod Boots");
            G("a_vamp", "Mourning Velvet", "The Estate's tailor bills by the century.", 2, 0, "priest", "", 4.5f, 14, "6e2438,4a2a34,e4d8cc,3a2a30,a02c34", "a8a8b4", "Mourning Velvet Bodice|Velvet Sleeves|Velvet Train|Velvet Heels", 6, 20);
            G("a_fox", "Red Moon Hunting Dress", "For the one night a year the foxes hunt.", 2, 1, "hunter", "", 5, 16, "9c2430,54262c,ecdfd2,34282e,a4242e", "a8a8b4", "Red Moon Jacket|Red Moon Bracers|Red Moon Skirts|Red Moon Boots", 3, 8, 8);
            G("a_storm", "Skyreach Scale", "Shed, not taken. The mountain checked.", 2, 2, "knight", "general", 8, 24, "3c3f58,2c2a36,c8c0bc,34333f,c0b4a4", "9a9ca6", "Skyreach Scale|Skyreach Vambraces|Skyreach Faulds|Skyreach Talons");
            G("a_bell", "Last Bell Vestments", "Everyone it was made for has worn it.", 2, 1, "hollow", "", 5, 14, "3a3c4c,5c6478,a8a4a4,44444f,a8a0a0", "84848e", "Bell-Warden's Mantle|Bell-Warden's Wraps|Bell-Warden's Robes|Bell-Warden's Greaves", 6, 18);
            G("a_star", "Choir-Woven Plate", "Sung into steel. It is slightly out of tune, on purpose.", 3, 1, "paladin", "", 9, 34, "3a4a80,33406e,eae0d4,dcd6d0,3a4a80", "dcd6d0", "Choir-Woven Cuirass|Choir-Woven Gauntlets|Choir-Woven Faulds|Choir-Woven Greaves", 7, 24, gold: "cc9c50");
            G("a_ash", "Oathbound Cinderplate", "The promise is stamped inside.", 3, 2, "infernal", "sentinel", 12, 46, "3a2a30,322c34,b88a50,3a3238,8a2028", "7a7480", "Cinderplate|Cinder Pauldrons|Cinder Tassets|Cinder Greaves", 3, 0, 14);
            // ---- headwear and accessories
            void K(string id, string n, string d, int price, int t, System.Action<Item> f) { var i = new Item { id = id, name = n, desc = d, slot = "acc", icon = "❖", price = price, tier = t, rarity = R[t] }; f(i); A(i); }
            K("c_owl", "Owl Netsuke", "Round, moon-faced, unimpressed. +18 health.", 60, 0, i => i.hp = 18); K("c_bell", "Unstruck Bell", "+22 focus.", 90, 1, i => i.mana = 22); K("c_knot", "Red Thread Knot", "+6% critical chance.", 140, 1, i => i.crit = .06f); K("c_stone", "Carrier's Stone", "An ogre's keepsake. +5 guard, +20 health.", 220, 2, i => { i.guard = 5; i.hp = 20; }); K("c_moth", "Moth in Amber", "Blows heal 4% of their damage.", 280, 2, i => i.leech = .04f); K("c_sun", "Splinter of the Old Moon", "+5 power, +5 resonance, +4% critical chance.", 520, 3, i => { i.power = 5; i.spirit = 5; i.crit = .04f; });
            K("c_reed", "Silver Reed Cord", "+14 stamina.", 80, 0, i => i.sta = 14); K("c_lantern", "Silent Lantern", "Lit by nothing. +4% critical chance, +2 power.", 180, 1, i => { i.crit = .04f; i.power = 2; }); K("c_petal", "Pressed Moonflower", "+4 resonance, +10 focus.", 160, 1, i => { i.spirit = 4; i.mana = 10; });
            void M(string id, string n, string d, int price, int t, int w, string hat, System.Action<Item> f) { var i = new Item { id = id, name = n, desc = d, slot = "head", weight = w, icon = "☗", price = price, tier = t, rarity = R[t], style = l => l.hat = hat }; f(i); A(i); }
            M("m_kasa", "Traveller's Kasa", "Woven shade. +10 stamina.", 50, 0, 0, "kasa", i => i.sta = 10); M("m_fox", "Festival Fox Mask", "Yuki finds it flattering. +3 resonance.", 120, 1, 0, "foxmask", i => i.spirit = 3); M("m_oni", "Glad Oni Mask", "Carved laughing. +3 power.", 120, 1, 0, "mask_oni", i => i.power = 3); M("m_wreath", "Evergreen Wreath", "Does not wilt. +12 focus, +8 health.", 110, 1, 0, "leaves", i => { i.mana = 12; i.hp = 8; }); M("m_kabuto", "Bannerless Kabuto", "The crest was removed with care. +5 guard.", 240, 2, 2, "kabuto2", i => i.guard = 5); M("m_hood", "Undertaker's Hood", "+4% critical chance, +2 guard.", 200, 2, 0, "hood2", i => { i.crit = .04f; i.guard = 2; }); M("m_moon", "Crescent Diadem", "+5 resonance, +8 focus.", 260, 2, 0, "moon", i => { i.spirit = 5; i.mana = 8; }); M("m_goggles", "Tinker's Goggles", "The left lens is optimistic. +3% critical chance.", 90, 0, 0, "goggles", i => i.crit = .03f);
        }
    }
}
