using System.Collections.Generic;
namespace EB
{
    public enum Kind { Cone, Nova, Bolt, Volley, Dash, Leap, Buff, Heal, Summon, Zone, Beam, Drain, Blink, Rain }
    /// One data-driven technique. The combat layer interprets the numbers; nothing here is code.
    public class Ability
    {
        public string id, name, desc, clip = "cast_fwd", fx = "arc", color = "8fd8ff", color2 = "ffffff", buff = "", status = "", summon = ""; public Kind kind; public float mana, stamina, cd = 8, pow = 1.5f, range = 3, radius = 2.5f, time = 0, heal = 0, stagger = 20, speed = 1; public int count = 1; public int level = 1; public bool magic, unblock; public float tele;
        public static readonly Dictionary<string, Ability> All = new();
        public static Ability Make(string id, string name, Kind k, string clip, string color, float pow, System.Action<Ability> f = null) { var a = new Ability { id = id, name = name, kind = k, clip = clip, color = color, pow = pow }; f?.Invoke(a); return a; }
        static Ability A(string id, string name, Kind k, string clip, string color, float pow, float cost, float cd, string desc, System.Action<Ability> f = null) { var a = new Ability { id = id, name = name, kind = k, clip = clip, color = color, pow = pow, mana = cost, cd = cd, desc = desc }; f?.Invoke(a); All[id] = a; return a; }
        static Ability()
        {
            // ---- class techniques -------------------------------------------------------------
            A("sam1", "Moonlit Draw", Kind.Dash, "iai", "a8d8ff", 2.4f, 18, 7, "Sheathe, breathe, and cross the field in one cut.", a => { a.range = 7; a.radius = 2; a.stagger = 35; });
            A("sam2", "Crescent Wave", Kind.Bolt, "kat_2", "8fc0ff", 1.8f, 22, 9, "Throw the arc of your blade forward; it passes through every foe.", a => { a.fx = "crescent"; a.range = 14; a.radius = 1.6f; a.speed = 15; a.level = 3; });
            A("sam3", "Still Water Stance", Kind.Buff, "buff", "d8f0ff", 0, 30, 26, "For 12s every parry and critical strike restores stamina, and critical chance rises.", a => { a.buff = "crit"; a.time = 12; a.level = 6; });
            A("ass1", "Shadow Step", Kind.Blink, "dual_h", "a060ff", 2.1f, 16, 6, "Vanish and reappear behind your target with a guaranteed critical.", a => { a.range = 11; a.status = "bleed"; });
            A("ass2", "Fan of Needles", Kind.Volley, "throw", "d0a0ff", .7f, 18, 8, "Seven poisoned needles in a wide fan.", a => { a.count = 7; a.range = 11; a.speed = 20; a.status = "poison"; a.fx = "needle"; a.level = 3; });
            A("ass3", "Veil of Smoke", Kind.Buff, "cast_ground", "7050a0", 0, 28, 24, "Foes lose sight of you for 6s; the next strike deals triple damage.", a => { a.buff = "veil"; a.time = 6; a.level = 6; });
            A("ber1", "Reaping Whirl", Kind.Nova, "spin", "ff7a3a", 2.6f, 0, 8, "Spin with the full weight of your axe.", a => { a.stamina = 28; a.radius = 3.6f; a.count = 3; a.stagger = 14; });
            A("ber2", "Skyfall", Kind.Leap, "leap", "ff9a4a", 2.8f, 0, 11, "Leap and bring the ground up to meet them.", a => { a.stamina = 30; a.range = 6; a.radius = 3.4f; a.stagger = 50; a.level = 3; });
            A("ber3", "Red Hunger", Kind.Buff, "buff", "ff3030", 0, 20, 28, "12s of rage: +35% damage and strikes heal you, but you take more harm.", a => { a.buff = "rage"; a.time = 12; a.level = 6; });
            A("pal1", "Dawn Bash", Kind.Cone, "shield_3", "ffe08a", 1.9f, 14, 7, "Drive your shield forward in a burst of light that staggers.", a => { a.range = 3.6f; a.stagger = 60; });
            A("pal2", "Oathlight", Kind.Heal, "cast_up", "fff0b0", 0, 34, 18, "Mend a third of your wounds and cleanse ailments.", a => { a.heal = .34f; a.level = 3; });
            A("pal3", "Verdict of Noon", Kind.Rain, "cast_up", "ffd860", 2.4f, 40, 20, "Pillars of light fall on every foe nearby.", a => { a.magic = true; a.radius = 9; a.count = 6; a.fx = "pillar"; a.level = 6; });
            A("ran1", "Splitshot", Kind.Volley, "bow_1", "a0f070", .95f, 14, 6, "Three arrows on one string.", a => { a.count = 3; a.range = 26; a.speed = 30; a.fx = "arrow"; });
            A("ran2", "Hawk's Eye", Kind.Bolt, "bow_h", "e0ff90", 3.4f, 24, 11, "A single drawn shot that pierces everything.", a => { a.range = 34; a.speed = 44; a.radius = .8f; a.fx = "arrow"; a.stagger = 40; a.level = 3; });
            A("ran3", "Rain of Pinions", Kind.Rain, "bow_h", "90e060", 2.2f, 36, 20, "Loose skyward; the forest answers.", a => { a.count = 12; a.radius = 5; a.range = 12; a.fx = "arrowrain"; a.level = 6; });
            A("mag1", "Comet Spark", Kind.Bolt, "staff_1", "7ac8ff", 2.3f, 16, 4, "A dense star that bursts on impact.", a => { a.magic = true; a.range = 22; a.speed = 17; a.radius = 2.4f; a.fx = "comet"; });
            A("mag2", "Frost Garden", Kind.Nova, "cast_ground", "a8f0ff", 1.9f, 28, 11, "Ice flowers bloom around you, slowing all they touch.", a => { a.magic = true; a.radius = 5; a.status = "chill"; a.fx = "ice"; a.level = 3; });
            A("mag3", "Falling Heaven", Kind.Rain, "staff_h", "ff9a5a", 3.6f, 46, 22, "Call down burning stars on your target.", a => { a.magic = true; a.count = 9; a.radius = 5.5f; a.range = 14; a.status = "burn"; a.fx = "meteor"; a.level = 6; });
            A("nec1", "Soul Reap", Kind.Drain, "great_1", "70ffb0", 1.9f, 14, 6, "A sweeping cut that drinks the life it spills.", a => { a.range = 3.8f; a.heal = .5f; a.magic = true; });
            A("nec2", "Raise the Faithful", Kind.Summon, "cast_ground", "80ffc0", 0, 34, 20, "Two hollow bearers fight for you for 25s.", a => { a.count = 2; a.time = 25; a.summon = "ally_hollow"; a.level = 3; });
            A("nec3", "Grave Tide", Kind.Zone, "staff_h", "40d090", 3f, 40, 20, "The ground opens; the dead hold your foes fast.", a => { a.magic = true; a.radius = 5; a.range = 9; a.time = 6; a.status = "chill"; a.fx = "grave"; a.level = 6; });
            A("mon1", "Hundred Petals", Kind.Cone, "flurry", "ffd070", 2.8f, 0, 7, "A storm of palms too quick to count.", a => { a.stamina = 24; a.range = 2.8f; a.count = 7; a.stagger = 8; });
            A("mon2", "Mountain Palm", Kind.Bolt, "fist_h", "ffb040", 2.2f, 18, 9, "Push the air itself; the shock travels.", a => { a.range = 9; a.speed = 18; a.radius = 1.7f; a.stagger = 60; a.fx = "palm"; a.level = 3; });
            A("mon3", "Inner Lotus", Kind.Heal, "buff", "ffe0b0", 0, 26, 22, "Breathe. Heal a quarter and gain swiftness for 10s.", a => { a.heal = .25f; a.buff = "haste"; a.time = 10; a.level = 6; });
            A("spe1", "Rune Lunge", Kind.Dash, "rap_1", "60e0ff", 2f, 16, 5, "Pierce forward trailing runes that burst behind you.", a => { a.range = 6; a.radius = 1.8f; a.magic = true; });
            A("spe2", "Prism Blades", Kind.Volley, "cast_fwd", "c080ff", .8f, 26, 10, "Five spectral blades seek your target.", a => { a.magic = true; a.count = 5; a.range = 20; a.speed = 15; a.fx = "blade"; a.level = 3; });
            A("spe3", "Stormweave", Kind.Buff, "buff", "80c0ff", 0, 32, 24, "For 14s every strike calls a spark of lightning.", a => { a.buff = "storm"; a.time = 14; a.level = 6; });
            A("dru1", "Bramble Burst", Kind.Zone, "cast_ground", "80d850", 2f, 18, 7, "Thorns erupt beneath your target and hold them.", a => { a.magic = true; a.radius = 3; a.range = 11; a.time = 2.5f; a.status = "chill"; a.fx = "thorn"; });
            A("dru2", "Spring Rain", Kind.Heal, "cast_up", "b0ffa0", 0, 30, 18, "Warm rain heals you over 10s.", a => { a.heal = .12f; a.buff = "regen"; a.time = 10; a.level = 3; });
            A("dru3", "Call of the Elder Wolf", Kind.Summon, "staff_h", "a0e080", 0, 40, 26, "A spirit wolf hunts beside you for 30s.", a => { a.count = 1; a.time = 30; a.summon = "ally_wolf"; a.level = 6; });
            // ---- racial gifts --------------------------------------------------------------------
            A("r_human", "Second Dawn", Kind.Heal, "buff", "ffe0a0", 0, 20, 40, "Heal a quarter and strengthen every attribute for 12s.", a => { a.heal = .25f; a.buff = "resolve"; a.time = 12; });
            A("r_elf", "Song of Leaves", Kind.Rain, "cast_up", "90f0a0", 1.7f, 20, 24, "Razor leaves fall in a wide circle.", a => { a.magic = true; a.count = 10; a.radius = 6; a.fx = "leaf"; });
            A("r_dwarf", "Hearthstone Skin", Kind.Buff, "buff", "ffb060", 0, 18, 34, "Stone plates halve the harm you take for 9s.", a => { a.buff = "stone"; a.time = 9; });
            A("r_goblin", "Firepot", Kind.Bolt, "throw", "ffa030", 1.9f, 14, 12, "A clay pot of something you should not sniff.", a => { a.range = 12; a.speed = 12; a.radius = 3; a.status = "burn"; a.fx = "pot"; });
            A("r_hobgoblin", "War Cry", Kind.Buff, "buff", "ff6a4a", 0, 16, 32, "Foes nearby falter; your blows land harder for 10s.", a => { a.buff = "warcry"; a.time = 10; a.radius = 8; });
            A("r_ogre", "Earthbreaker", Kind.Nova, "slam", "e0a060", 2.5f, 18, 18, "Both fists, one crater.", a => { a.radius = 5; a.stagger = 90; a.fx = "quake"; });
            A("r_vampire", "Crimson Tithe", Kind.Drain, "cast_fwd", "ff2a4a", 1.8f, 16, 16, "Draw blood from every foe before you.", a => { a.magic = true; a.range = 7; a.heal = .8f; });
            A("r_demon", "Cinder Vow", Kind.Cone, "cast_fwd", "ff6020", 2.3f, 20, 16, "Breathe the fire you were promised to.", a => { a.magic = true; a.range = 6.5f; a.status = "burn"; a.fx = "fire"; });
            A("r_celestial", "Starfall Grace", Kind.Rain, "cast_up", "fff0c0", 2f, 22, 24, "Light descends, mending you as it strikes.", a => { a.magic = true; a.count = 7; a.radius = 6; a.heal = .1f; a.fx = "pillar"; });
            A("r_kitsune", "Foxfire Dance", Kind.Volley, "cast_fwd", "60c0ff", .75f, 18, 14, "Six ghostly flames hunt your foes while a false self holds their eyes.", a => { a.magic = true; a.count = 6; a.range = 20; a.speed = 11; a.fx = "foxfire"; });
            A("r_dragonkin", "Dragon's Breath", Kind.Cone, "cast_fwd", "50e0d0", 2.6f, 24, 18, "A gout of storm-blue flame.", a => { a.magic = true; a.range = 8; a.count = 3; a.fx = "fire"; });
            A("r_revenant", "Refuse the Grave", Kind.Buff, "buff", "90b0ff", 0, 20, 45, "Wash away every ailment. For 8s you cannot fall below one breath of life.", a => { a.buff = "undying"; a.time = 8; });
            // ---- fusion techniques --------------------------------------------------------------------
            A("f_seraph1", "Twilight Judgement", Kind.Rain, "cast_up", "ffb0ff", 4f, 30, 16, "Light and shadow fall together.", a => { a.magic = true; a.count = 12; a.radius = 8; a.fx = "pillar"; a.color2 = "8030ff"; });
            A("f_phantom1", "Red Mist Waltz", Kind.Blink, "dual_4", "ff3060", 3f, 22, 6, "Dissolve into mist and reform mid-cut, thrice.", a => { a.count = 3; a.range = 13; a.status = "bleed"; });
            A("f_titan1", "Mountain-Severing Cut", Kind.Cone, "great_3", "ffc060", 4.6f, 24, 13, "One stroke. The ridge remembers.", a => { a.range = 9; a.stagger = 100; a.fx = "quake"; });
            A("f_oni1", "Blood Moon Slam", Kind.Leap, "leap", "ff2030", 4.4f, 26, 13, "Fall like a red star and drink the crater.", a => { a.range = 8; a.radius = 5; a.heal = .5f; a.stagger = 80; });
            A("f_kitsune1", "Scarlet Foxfire", Kind.Volley, "cast_fwd", "ff3a5a", .95f, 24, 11, "Nine blood-bright flames that drain what they burn.", a => { a.magic = true; a.count = 9; a.range = 22; a.speed = 13; a.heal = .3f; a.fx = "foxfire"; });
            A("f_dragononi1", "Tyrant's Roar", Kind.Cone, "buff", "ff8030", 4.2f, 28, 14, "Fire enough for two bloodlines.", a => { a.magic = true; a.range = 11; a.count = 4; a.fx = "fire"; a.status = "burn"; a.stagger = 50; });
            A("f_sylvan1", "Choir of Lost Leaves", Kind.Zone, "cast_up", "90ffd0", 4f, 28, 15, "A ghost forest grows and withers in a breath.", a => { a.magic = true; a.radius = 6; a.range = 10; a.time = 6; a.fx = "leaf"; a.status = "chill"; });
            A("f_dawn1", "First Light", Kind.Beam, "staff_h", "fff0a0", 4.4f, 30, 14, "A lance of morning that burns a line across the world.", a => { a.magic = true; a.range = 18; a.radius = 1.4f; a.heal = .15f; });
            A("f_forge1", "Heart of the Furnace", Kind.Nova, "slam", "ff7020", 4.4f, 28, 14, "Open the forge inside you.", a => { a.magic = true; a.radius = 7; a.status = "burn"; a.fx = "fire"; a.stagger = 70; });
            A("f_astral1", "Constellation Breath", Kind.Beam, "cast_fwd", "a0c0ff", 4.6f, 30, 15, "Exhale the night sky.", a => { a.magic = true; a.range = 20; a.radius = 1.8f; a.status = "chill"; });
        }
    }
}
