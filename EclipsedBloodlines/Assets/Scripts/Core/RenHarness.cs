#if UNITY_EDITOR
using System.Collections;
using System.IO;
using System.Linq;
using UnityEngine;
namespace EB
{
    /// Films Ren's prefab and checks his cloth. EB_ARGS="folder|yaw[>yaw],height,distance[,fov]|clip[*times] clip ...|every nth frame|weapon or -"
    public class RenHarness : MonoBehaviour
    {
        const string Dir = "Assets/Art/Ren/Ren.prefab"; int bad; void Want(bool ok, string s) { if (!ok && bad++ < 60) Debug.Log("[EB] PROBLEM " + s); }
        IEnumerator Start()
        {
            Trace.On(); Application.SetStackTraceLogType(LogType.Log, StackTraceLogType.None); QualitySettings.vSyncCount = 0; Time.captureDeltaTime = 1 / 30f; var a = (System.Environment.GetEnvironmentVariable("EB_ARGS") ?? "test|30,1,4|idle|1|-").Split('|'); var v = a[1].Split(','); float yaw0 = float.Parse(v[0].Split('>')[0]), yaw1 = float.Parse(v[0].Split('>')[^1]), hy = float.Parse(v[1]), dist = float.Parse(v[2]), fov = v.Length > 3 ? float.Parse(v[3]) : 30; int nth = int.Parse(a[3]);
            var cam = new GameObject("Cam") { tag = "MainCamera" }.AddComponent<Camera>(); cam.fieldOfView = fov; cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(.62f, .64f, .69f); cam.nearClipPlane = .05f; RenderSettings.fog = false;
            Light L(Vector3 e, float i, Color c, bool sh) { var l = new GameObject("Light").AddComponent<Light>(); l.type = LightType.Directional; l.transform.eulerAngles = e; l.intensity = i; l.color = c; l.shadows = sh ? LightShadows.Soft : LightShadows.None; return l; }
            L(new Vector3(42, 205, 0), 1.15f, new Color(1, .97f, .93f), true); L(new Vector3(18, 20, 0), .35f, new Color(.75f, .85f, 1), false); RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat; RenderSettings.ambientLight = new Color(.30f, .31f, .35f);
            var gr = GameObject.CreatePrimitive(PrimitiveType.Plane); gr.transform.localScale = Vector3.one * 12; var gm = new Material(Shader.Find("Universal Render Pipeline/Lit")); var gt = new Texture2D(64, 64) { filterMode = FilterMode.Trilinear, anisoLevel = 8 }; for (int y = 0; y < 64; y++) for (int x = 0; x < 64; x++) gt.SetPixel(x, y, x < 2 || y < 2 ? new Color(.36f, .37f, .41f) : new Color(.52f, .53f, .57f)); gt.Apply(); gm.mainTexture = gt; gm.mainTextureScale = Vector2.one * 120; gm.SetFloat("_Smoothness", .1f); gr.GetComponent<Renderer>().sharedMaterial = gm;
            var go = Instantiate(UnityEditor.AssetDatabase.LoadAssetAtPath<GameObject>(Dir)); var an = go.GetComponentInChildren<Animation>(); var cl = go.GetComponent<RenCloth>(); Want(cl.moves.All(m => m) && an["idle"] && an["kat_1"], "moves missing"); if (bad > 0) UnityEditor.EditorApplication.Exit(3); Transform hold = null;
            if (a[4] != "-") { var src = Catalog.Prefab("heritage").GetComponentsInChildren<MeshFilter>(true).First(m => m.name == a[4]); hold = new GameObject("weapon").transform; var g = new GameObject(a[4]); g.transform.SetParent(hold, false); g.transform.localRotation = src.transform.localRotation; g.transform.localScale = src.transform.lossyScale; g.AddComponent<MeshFilter>().sharedMesh = src.sharedMesh; var m2 = new Material(Catalog.Mat("toon")); m2.SetTexture("_Pal", Heritage.Palette(Heritage.People(a[4]))); g.AddComponent<MeshRenderer>().sharedMaterial = m2; }
            var clips = (a[2] == "all" ? string.Join(" ", cl.moves.Select(m => m.name[(m.name.LastIndexOf('|') + 1)..]).Where(n => Body.Info.ContainsKey(n))) : a[2]).Split(' ').Select(c => c.Split('*')).ToArray(); var dir = Path.GetFullPath(Path.Combine(Application.dataPath, "../../Work/Ren/unity", a[0])); if (nth > 0) { Directory.CreateDirectory(dir); foreach (var f in Directory.GetFiles(dir, "*.png")) File.Delete(f); }
            float total = clips.Sum(c => Body.Info[c[0]].len * (c.Length > 1 ? float.Parse(c[1]) : 1)), t = 0; int fr = 0; an.Play(clips[0][0]); var at = Vector3.zero; bool first = true; var rt = new RenderTexture(Env("EB_W", 960), Env("EB_H", 1080), 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 8 }; var tex = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false); var smr = go.GetComponentsInChildren<SkinnedMeshRenderer>(); var sw = new System.Diagnostics.Stopwatch(); cl.enabled = false; yield return null; double worst = 0; float deep = 0, longest = 0; string where0 = ""; int over = 0;
            foreach (var c in clips)
            {
                var inf = Body.Info[c[0]]; float len = inf.len * (c.Length > 1 ? float.Parse(c[1]) : 1); if (!first) { an[c[0]].time = 0; an.CrossFade(c[0], .10f); } first = false; int n = Mathf.Max(1, Mathf.RoundToInt(len * 30)); float speed = inf.loop ? inf.spd : inf.move / inf.len; var way = c[0] == "strafe_l" ? Vector3.left : c[0] == "strafe_r" ? Vector3.right : c[0] == "walk_b" ? Vector3.back : Vector3.forward;
                for (int i = 0; i < n; i++, fr++, t += 1 / 30f)
                {
                    at += go.transform.rotation * way * speed / 30f; go.transform.position = at; yield return null; sw.Restart(); cl.Tick(); sw.Stop(); if (fr > 30) worst += sw.Elapsed.TotalMilliseconds; var (gap, bend, where) = cl.Check(); if (gap > deep) { deep = gap; where0 = $"{c[0]} {where}"; } if (gap > .01f) over++; longest = Mathf.Max(longest, cl.Stretch()); Want(gap < .035f, $"{c[0]} frame {i}: {where} {gap * 1000:0} mm inside the trousers"); Want(!float.IsNaN(gap + bend), $"{c[0]} not a number");
                    if (hold) { var gp = cl.Grip("R"); hold.SetPositionAndRotation(gp.at, gp.turn); }
                    if (nth > 0 && fr % nth == 0) { float y = Mathf.Lerp(yaw0, yaw1, t / total) * Mathf.Deg2Rad; var look = at + Vector3.up * hy; cam.transform.position = look + new Vector3(Mathf.Sin(y) * dist, dist * .06f, Mathf.Cos(y) * dist); cam.transform.LookAt(look); cam.targetTexture = rt; cam.Render(); RenderTexture.active = rt; tex.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0); File.WriteAllBytes($"{dir}/{fr:0000}.png", tex.EncodeToPNG()); RenderTexture.active = null; }
                }
            }
            Debug.Log($"[EB] ren {a[0]}: {fr} frames, cloth {worst / Mathf.Max(1, fr - 31):0.000} ms a frame, {bad} problems, {clips.Length} moves, deepest {deep * 1000:0} mm ({where0}), {over} frames over 10 mm, joint length error {longest * 1000:0.00} mm"); UnityEditor.EditorApplication.Exit(bad > 0 ? 3 : 0);
        }
        static int Env(string n, int d) => int.TryParse(System.Environment.GetEnvironmentVariable(n), out var v) ? v : d;
    }
}
#endif
