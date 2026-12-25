using System;
using System.Collections.Generic;
using UnityEngine;
namespace EB
{
    /// Palette slots written into vertex colour by the Blender character builder.
    public enum S { Skin, Skin2, Hair, HairTip, ClothA, ClothB, ClothC, Leather, Metal, Gold, White, Dark, Glow, Horn, Fur, FurTip, Membrane, Feather, Scale, Glow2, Wood, Blade, Cord, Lacquer, Face }

    /// A complete, serialisable description of how someone looks. CharacterRig turns it into one mesh.
    [Serializable]
    public class Look
    {
        public string build = "masc", outfit = "villager", hair = "short", beard = "", ears = "human", horns = "", hat = "", wings = "", tail = "", extra = "", gearT = "", gearA = "", gearL = "", gearF = "", weapon = "", offhand = "";
        public float height = 1, width = 1; public int face, mark = -1; public bool slit; public float eyeGlow;
        public string skin = "f3c9a8", hairCol = "3a2a3c", eye = "7a4ad8", markCol = "c8303a", cloth = "5a3a8c,2c2450,c8a24a,4a3050,b03a4a", glow = "8fd8ff", glow2 = "b080ff", fur = "f0e6d8,c86a3a", horn = "e8dcc0", scale = "4a8a7a", membrane = "6a3050", feather = "f4f4ff", leather = "6a4632", wood = "8a5a3a", metal = "b8bccc", gold = "e0b050", blade = "e4ecf8";
        public Look Clone() => (Look)MemberwiseClone();
    }

    public static class PaletteBuilder
    {
        public static Color Hex(string h) { ColorUtility.TryParseHtmlString("#" + h, out var c); return c; }
        public static Texture2D Build(Look l)
        {
            var c = new Color[25]; var cl = l.cloth.Split(','); var fu = l.fur.Split(','); void P(S s, Color v) => c[(int)s] = v; Color sk = Hex(l.skin), ha = Hex(l.hairCol);
            P(S.Skin, sk); P(S.Face, sk); P(S.Skin2, Color.Lerp(sk, new Color(.9f, .35f, .35f), .35f)); P(S.Hair, ha); P(S.HairTip, Color.Lerp(ha, Color.Lerp(Color.white, Hex(l.glow), .3f), .22f));
            P(S.ClothA, Hex(cl[0])); P(S.ClothB, Hex(cl[1])); P(S.ClothC, Hex(cl[2])); P(S.Lacquer, Hex(cl.Length > 3 ? cl[3] : cl[0])); P(S.Cord, Hex(cl.Length > 4 ? cl[4] : cl[2])); P(S.Leather, Hex(l.leather)); P(S.Metal, Hex(l.metal)); P(S.Gold, Hex(l.gold)); P(S.White, Hex("f2ece0")); P(S.Dark, Hex("2a2430")); P(S.Glow, Hex(l.glow)); P(S.Glow2, Hex(l.glow2)); P(S.Horn, Hex(l.horn)); P(S.Fur, Hex(fu[0])); P(S.FurTip, Hex(fu[1])); P(S.Membrane, Hex(l.membrane)); P(S.Feather, Hex(l.feather)); P(S.Scale, Hex(l.scale)); P(S.Wood, Hex(l.wood)); P(S.Blade, Hex(l.blade));
            var t = new Texture2D(32, 2, TextureFormat.RGBAHalf, false, true) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp }; var px = new Color[64];
            for (int i = 0; i < 25; i++) { px[i] = c[i].linear; float sp = 0, gl = .1f, em = 0, me = 0; switch ((S)i) { case S.Metal: sp = .7f; gl = .5f; me = .85f; break; case S.Gold: sp = .8f; gl = .45f; me = .8f; break; case S.Blade: sp = 1; gl = .8f; me = .9f; break; case S.Lacquer: sp = .5f; gl = .6f; me = .22f; break; case S.Horn: sp = .3f; gl = .5f; me = .1f; break; case S.Scale: sp = .45f; gl = .4f; me = .15f; break; case S.Leather: sp = .12f; gl = .2f; break; case S.Glow: em = 2.6f; break; case S.Glow2: em = 1.5f; break; case S.Feather: em = .12f; break; case S.Cord: sp = .1f; break; } px[32 + i] = new Color(sp, gl, em, me); }
            t.SetPixels(px); t.Apply(false); return t;
        }
    }
}
