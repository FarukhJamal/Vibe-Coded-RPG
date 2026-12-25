using System.Collections;
using System.Linq;
using UnityEngine;
namespace EB
{
    /// EB_ARGS: "races" | "classes" | "fusions" | "clips a,b,c" | "outfits a,b" — renders character sheets into Shots/.
    public static class Looks
    {
        public static Look Make(Race r, ClassDef c, bool fem, int v = 0)
        {
            var l = new Look { build = fem ? r.buildF : r.buildM, height = fem ? r.hF : r.hM, width = fem ? r.wF : r.wM, outfit = c.outfit, weapon = c.weapon, offhand = c.offhand, skin = r.skins[v % r.skins.Length], hairCol = r.hairs[v % r.hairs.Length], eye = r.eyes[v % r.eyes.Length], ears = r.ears[0], horns = r.horns[0], tail = r.tails[0], wings = r.wings[0], hat = r.hats[0], face = r.faces[v % 3], mark = r.mark, markCol = r.markCol, slit = r.slit, eyeGlow = r.eyeGlow, scale = r.scale, membrane = r.membrane, glow = c.glow, glow2 = r.glow2, fur = r.fur, horn = r.horn, feather = r.feather, cloth = c.dyes[v % c.dyes.Length], hair = (fem ? new[] { "hime", "ponytail", "bob", "long", "twin", "braids", "buns", "swept" } : new[] { "short", "topknot", "spiky", "wild", "swept", "ponytail", "mohawk", "long" })[v % 8] }; if (!fem) l.beard = r.beards[0]; if (l.tail == "fox1") l.tail = "fox3"; l.tail = l.tail switch { "dragon" => "dragon1", "demon" => "demon1", _ => l.tail }; return l;
        }
    }
    public class LineupHarness : MonoBehaviour
    {
        IEnumerator Start()
        {
            Trace.Mute(); var a = (System.Environment.GetEnvironmentVariable("EB_ARGS") ?? "races").Split(' '); new GameObject("Atmosphere").AddComponent<Atmosphere>(); var cam = new GameObject("Cam").AddComponent<Camera>(); cam.allowHDR = true; UnityEngine.Rendering.Universal.CameraExtensions.GetUniversalAdditionalCameraData(cam).renderPostProcessing = true; Atmosphere.I.Apply(new Palette { fogStart = 60, sunYaw = 28, sunPitch = 36 }); var fl = GameObject.CreatePrimitive(PrimitiveType.Plane); fl.transform.localScale = Vector3.one * 6; fl.GetComponent<Renderer>().sharedMaterial = Catalog.Mat("plaster"); fl.GetComponent<MeshFilter>().mesh.colors = Enumerable.Repeat(new Color(.42f, .5f, .52f), 121).ToArray();
            var ls = new System.Collections.Generic.List<(Look l, string clip, float t)>(); int per = 6;
            if (a[0] == "races") { int i = 0; foreach (var r in Race.All) { ls.Add((Looks.Make(r, ClassDef.All[i % 10], false, i), "", 0)); ls.Add((Looks.Make(r, ClassDef.All[(i + 5) % 10], true, i + 1), "", 0)); i++; } per = 8; }
            if (a[0] == "heritage") { int i = 0; foreach (var it in Item.All.Values.Where(x => x.people != "")) { var l = Looks.Make(Race.Get(it.people), ClassDef.Get(it.Fam.adept[0]), i % 2 == 1, i); it.style(l); ls.Add((l, "idle_" + it.Fam.stance, .5f)); i++; } per = 6; }
            if (a[0] == "classes") { int i = 0; foreach (var c in ClassDef.All) { ls.Add((Looks.Make(Race.All[0], c, i % 2 == 1, i), "idle_" + c.stance, .5f)); i++; } per = 5; }
            if (a[0] == "fusions") { int i = 0; foreach (var f in Fusion.All) { var l = Looks.Make(Race.Get(f.a), ClassDef.All[i], i % 2 == 0, i); f.style(l); ls.Add((l, "idle_" + ClassDef.All[i].stance, .5f)); i++; } per = 5; }
            if (a[0] == "clips") foreach (var c in a[1].Split(',')) { var q = c.Split('@'); var k = ClassDef.All.FirstOrDefault(x => q[0].Contains(x.stance)) ?? ClassDef.All[0]; if (a.Length > 2) k = ClassDef.Get(a[2]); ls.Add((Looks.Make(Race.All[0], k, false, 0), q[0], q.Length > 1 ? float.Parse(q[1], System.Globalization.CultureInfo.InvariantCulture) : 0)); }
            if (a[0] == "outfits") foreach (var o in a[1].Split(',')) { var l = Looks.Make(Race.All[0], ClassDef.All[0], false, 0); l.outfit = o; l.weapon = ""; if (o is "hollow") { l.hat = "mask_hollow"; l.build = "masc"; } ls.Add((l, "", 0)); }
            if (a[0] == "beasts") { int i = 0; foreach (var (id, c) in new[] { ("wolf", "b_idle"), ("wolf", "b_run"), ("wolf", "b_pounce"), ("wolf_ash", "b_bite"), ("wisp", "") }) { var d = FoeDef.All[id]; Body b = d.kind == "wisp" ? WispRig.Create(d.look(), 1) : BeastRig.Create(d.look(), 1); b.transform.position = new Vector3((i - 2) * 1.9f, 0, 0); b.transform.rotation = Quaternion.Euler(0, 130, 0); if (c != "") { b.anim.Play(c); b.anim[c].time = .3f; b.anim[c].speed = 0; } i++; if (i == 1) foreach (var t in b.GetComponentsInChildren<Transform>().Take(6)) Debug.Log($"[EB] {t.name} parent {t.parent?.name} rot {t.localEulerAngles} pos {t.localPosition} scale {t.localScale}"); } cam.transform.position = new Vector3(0, 1.6f, -8); cam.transform.LookAt(new Vector3(0, .8f, 0)); cam.fieldOfView = 32; for (int k = 0; k < 40; k++) yield return null; ShotHarness.Save(cam, "beasts", 1800, 700); }
            if (a[0] == "foes") { foreach (var id in a[1].Split(',')) { var d = FoeDef.All[id]; ls.Add((d.look(), "idle_" + d.stance, .5f)); } per = 6; }
            if (a[0] == "concept")
            {
                Atmosphere.I.Apply(new Palette { sun = "fff4e4", sunPower = 1.35f, sky = "c8c4cc", equator = "a89c98", ground = "7a6c68", shade = "5a5266", fogStart = 200, fogDensity = 0, sunYaw = -28, sunPitch = 38, exposure = .05f, contrast = 6, saturation = 0, vignette = 0, bloom = .3f, ambient = .75f }); fl.SetActive(false); cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(.70f, .645f, .625f);
                foreach (var q in a[1].Split(',')) { var l = Champion.Look(q); var r = CharacterRig.Create(l); r.transform.rotation = Quaternion.Euler(0, 180 + (a.Length > 2 ? float.Parse(a[2]) : -24), 0); if (a.Length > 3) { r.anim.Play(a[3]); r.anim[a[3]].speed = 0; r.anim[a[3]].time = .4f; } for (int k = 0; k < 40; k++) yield return null; float h = r.B["head"].position.y; cam.fieldOfView = 18; cam.transform.position = new Vector3(0, h * .62f, -h * 4.3f); cam.transform.LookAt(new Vector3(0, h * .60f, 0)); ShotHarness.Save(cam, "c_" + q, 1000, 1300); cam.transform.position = new Vector3(0, h + .06f, -1.75f); cam.transform.LookAt(new Vector3(0, h + .02f, 0)); ShotHarness.Save(cam, "f_" + q, 1000, 1000); Debug.Log($"[EB] {q} tris {r.skin.sharedMesh.triangles.Length / 3}"); Destroy(r.gameObject); yield return null; }
            }
            int sheet = 0; for (int s = 0; s < ls.Count; s += per)
            {
                var gs = new System.Collections.Generic.List<GameObject>(); int n = Mathf.Min(per, ls.Count - s); float gap = a[0] == "races" ? 1.25f : 1.6f; for (int i = 0; i < n; i++) { var e = ls[s + i]; var r = CharacterRig.Create(e.l); r.transform.position = new Vector3((i - (n - 1) / 2f) * gap, 0, 0); r.transform.rotation = Quaternion.Euler(0, 180 + (a.Length > 3 ? float.Parse(a[3]) : 18), 0); gs.Add(r.gameObject); if (a.Length > 1 && a[1] == "carried") r.Sheathe(true); if (e.clip != "") { r.anim.Play(e.clip); r.anim[e.clip].time = e.t; r.anim[e.clip].speed = 0; } }
                cam.transform.position = new Vector3(0, 1.35f, -n * gap * .5f / Mathf.Tan(24 * Mathf.Deg2Rad) / 1.55f - .8f); cam.transform.LookAt(new Vector3(0, 1.0f, 0)); cam.fieldOfView = 30; for (int k = 0; k < 40; k++) yield return null; ShotHarness.Save(cam, $"char_{a[0]}_{sheet++}", 1800, 800); if (s == 0) Debug.Log($"[EB] tris {gs.Average(g => g.GetComponent<CharacterRig>().skin.sharedMesh.triangles.Length / 3)}"); foreach (var g in gs) Destroy(g); yield return null;
            }
            if (a[0] == "races") for (int i = 0; i < 12; i += 4) { for (int j = 0; j < 4; j++) { var r = CharacterRig.Create(Looks.Make(Race.All[i + j], ClassDef.All[(i + j) % 10], (i + j) % 2 == 0, i + j)); r.transform.rotation = Quaternion.Euler(0, 200, 0); yield return null; float h = r.B["head"].position.y; r.transform.position = new Vector3((j - 1.5f) * .62f, 1.6f - h, 0); r.name = "tmp"; } cam.transform.position = new Vector3(0, 1.72f, -3.0f); cam.transform.LookAt(new Vector3(0, 1.68f, 0)); cam.fieldOfView = 22; for (int k = 0; k < 30; k++) yield return null; ShotHarness.Save(cam, $"face_{i / 4}", 1800, 760); foreach (var r in FindObjectsByType<CharacterRig>(FindObjectsSortMode.None)) Destroy(r.gameObject); yield return null; }
#if UNITY_EDITOR
            UnityEditor.EditorApplication.Exit(0);
#endif
        }
    }
}
