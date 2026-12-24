using System.Collections.Generic;
namespace EB
{
    /// The twelve named champions of the story bible, each in two looks (A and B on the concept sheets).
    /// cloth = main, second, light, lacquer/dark accent, cord.
    public static class Champion
    {
        static Look Ren() => new() { build = "masc", hair = "ren", weapon = "katana", face = 1, skin = "e2b592", hairCol = "26212b", eye = "7a4c2c", gold = "b8925a", metal = "9a9aa4" };
        static Look Syl() => new() { build = "fem", hair = "sylvara", hat = "leaves", ears = "elf", face = 8, skin = "f2d6c2", hairCol = "a8a4b4", eye = "8a7a4a", cloth = "4c6238,5d6e42,d8cbb4,4a3a30,b88a3c", leather = "52382c", gold = "c09a4c" };
        static Look Bram() => new() { build = "stout", hair = "topknot", beard = "braid", ears = "human", face = 13, skin = "e0a888", hairCol = "a8542a", eye = "6a4a30", leather = "5c3f30", gold = "b88a48", metal = "8a8a90" };
        static Look Nix() => new() { build = "small", hair = "spiky", ears = "goblin", face = 7, skin = "8c9a5e", hairCol = "a8a4a8", eye = "e8b820", slit = true, leather = "5a4236", gold = "b8925a", metal = "8a8a92" };
        static Look Kuro() => new() { build = "masc", hair = "topknot", beard = "goatee", ears = "elf", hat = "tusks", face = 12, height = 1.05f, width = 1.05f, skin = "a4604e", hairCol = "2c2428", eye = "e8a040", leather = "4a3a36", gold = "b8925a", metal = "7a7a84", horn = "e8dcc0" };
        static Look Gor() => new() { build = "brute", hair = "wild", beard = "short", ears = "short", horns = "oni", hat = "tusks", face = 14, skin = "7c839c", hairCol = "d0ccd0", eye = "e8c870", leather = "5a4236", gold = "a8885a", metal = "7a7a80", fur = "d6cab8,b0a08c", horn = "a89a84", mark = 5, markCol = "a8b4e0" };
        static Look Ser() => new() { build = "fem", hair = "seraphine", ears = "short", face = 9, skin = "f2dcd8", hairCol = "b8b0c0", eye = "c83038", slit = true, eyeGlow = .12f, gold = "c09450", metal = "a8a8b4", leather = "4a342e" };
        static Look Aku() => new() { build = "masc", hair = "swept", ears = "elf", horns = "demon", hat = "earrings", face = 12, skin = "845060", hairCol = "2a2028", eye = "ff4a28", slit = true, eyeGlow = .5f, horn = "4a3038", membrane = "a82a30", mark = 2, markCol = "c83a34", gold = "b08850", metal = "7a7480", leather = "3e3032", glow = "ff6a2a", height = 1.03f };
        static Look Aur() => new() { build = "fem", hair = "aurelia", ears = "human", hat = "plume+rays", wings = "feather", face = 10, skin = "f6dccc", hairCol = "d8b884", eye = "4a7ac0", eyeGlow = .05f, gold = "cc9c50", metal = "dcd6d0", feather = "ece6e2", leather = "6a5040", glow = "8fc8ff" };
        static Look Yuki() => new() { build = "fem", ears = "fox", tail = "fox3", face = 11, skin = "f6dccf", hairCol = "c4bcc8", eye = "c04038", fur = "efe6e4,b83a40", gold = "c09450", leather = "54392e", metal = "a8a8b4" };
        static Look Ryu() => new() { build = "masc", hair = "ryujin", ears = "elf", horns = "dragon", face = 1, skin = "d8a684", hairCol = "1f4048", eye = "e0a848", slit = true, scale = "2e6a78", horn = "d8c49c", mark = 3, markCol = "2f7a88", gold = "b89250", metal = "9a9ca6", leather = "4c3a34", fur = "e8e0dc,b8b0b4", height = 1.05f };
        static Look Kael() => new() { build = "masc", hair = "kael", ears = "human", face = 15, skin = "a8a3b0", hairCol = "a4a8bc", eye = "68d8f8", eyeGlow = .55f, gold = "86765e", metal = "84848e", leather = "463a3a", glow = "58d8f0", mark = 5, markCol = "7ac8dc" };
        static Look With(Look l, string outfit, string cloth, string weapon = null, string off = "", System.Action<Look> f = null) { l.outfit = outfit; if (cloth != null) l.cloth = cloth; if (weapon != null) l.weapon = weapon; l.offhand = off; f?.Invoke(l); return l; }
        public static readonly Dictionary<string, System.Func<Look>> Looks = new()
        {
            ["ren_a"] = () => With(Ren(), "ren_a", "43455e,2f2b38,cabfae,2e2832,8a3b36", null, "", l => l.extra = "pack"),
            ["ren_b"] = () => With(Ren(), "samurai", "4a2a34,332d38,b09a84,3e333a,8c2e38"),
            ["sylvara_a"] = () => With(Syl(), "ranger", null, "bow"),
            ["sylvara_b"] = () => With(Syl(), "druid", null, "druidstaff"),
            ["bram_a"] = () => With(Bram(), "smith", "4a3a34,3a3842,cfc2ae,4a3a34,c08430", "maul"),
            ["bram_b"] = () => With(Bram(), "warden", "4a3a34,34333c,c8b490,403c46,c08a34", "hammer", "shield", l => l.fur = "dcd4cc,b0a498"),
            ["nix_a"] = () => With(Nix(), "assassin", "3f5a60,3a343a,a8875a,4a3a34,3c6670", "dagger", "dagger", l => l.hat = "goggles"),
            ["nix_b"] = () => With(Nix(), "trapper", "6a5a48,3a343a,3c343a,4a3a34,b08a3c", "dagger", "dagger", l => l.hat = "foxmask+mouthwrap"),
            ["kurogane_a"] = () => With(Kuro(), "guard", "3c3840,352f36,cbbba8,3c3a44,a83c34"),
            ["kurogane_b"] = () => With(Kuro(), "general", "403a42,332e34,b8a890,3c3a44,a03a34", "spear"),
            ["gorath_a"] = () => With(Gor(), "berserker", "5a4e4a,7a6a58,b8a68c,4a4048,a03c38", "club"),
            ["gorath_b"] = () => With(Gor(), "sentinel", "3c3840,352f36,c8b8a8,403c48,9c3238", "greataxe"),
            ["seraphine_a"] = () => With(Ser(), "spellblade", "6e2438,3a2c34,e0d4cc,30262c,8a2430", "rapier", "", l => l.hat = "rose"),
            ["seraphine_b"] = () => With(Ser(), "priest", "6e2438,4a2a34,e4d8cc,3a2a30,a02c34", "scythe", "", l => l.hat = "moon"),
            ["akuma_a"] = () => With(Aku(), "prince", "2f2a30,3a343a,b88a50,2c262c,7a2430", "katana"),
            ["akuma_b"] = () => With(Aku(), "infernal", "3a2a30,322c34,b88a50,3a3238,8a2028", "glaive", "", l => l.horn = "6a5a60"),
            ["aurelia_a"] = () => With(Aur(), "mage", "3a4a80,33406e,eae0d4,b88a48,3a4a80", "spear"),
            ["aurelia_b"] = () => With(Aur(), "paladin", "3a4a80,33406e,eae0d4,dcd6d0,3a4a80", "sword", "shield"),
            ["yuki_a"] = () => With(Yuki(), "kimono", "9c2430,54262c,ecdfd2,3a2a30,a4242e", "fan", "", l => { l.hair = "hime"; l.hat = "flower"; }),
            ["yuki_b"] = () => With(Yuki(), "hunter", "9c2430,54262c,ecdfd2,34282e,a4242e", "sickle", "sickle", l => { l.hair = "ponytail"; l.hat = "ribbon"; }),
            ["ryujin_a"] = () => With(Ryu(), "monk", "2c5a60,2a4a50,ddd4ca,3a3a44,7a2c34", "spear"),
            ["ryujin_b"] = () => With(Ryu(), "knight", "3c3f58,2c2a36,c8c0bc,34333f,c0b4a4", "greatsword"),
            ["kael_a"] = () => With(Kael(), "necromancer", "3a3848,46507c,b0a8a4,3a3846,6a6470", "katana", "", l => l.hat = "hood2"),
            ["kael_b"] = () => With(Kael(), "hollow", "3a3c4c,5c6478,a8a4a4,44444f,a8a0a0", "glaive", "", l => { l.hat = "brokenhalo"; }),
        };
        public static Look Look(string id) => Looks[id]();
    }
}
