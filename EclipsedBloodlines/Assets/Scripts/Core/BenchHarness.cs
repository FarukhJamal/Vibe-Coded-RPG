using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;
namespace EB
{
    /// Measures real frame times in every region of a built player and photographs the actual screen. EB_ARGS "seconds shotfolder"
    public class BenchHarness : MonoBehaviour
    {
        IEnumerator Start()
        {
            var a = (System.Environment.GetEnvironmentVariable("EB_ARGS") ?? "6 .").Split(' '); Trace.On(); var G = Game.Boot(); Settings.S.full = false; Inp.Bot = true; UI.BotShow = true; Debug.Log($"[EB] {SystemInfo.graphicsDeviceName} {SystemInfo.processorType} {Screen.width}x{Screen.height} quality {Settings.S.quality}"); yield return new WaitUntil(() => UI.Top is TitleScreen); yield return new WaitForSecondsRealtime(3); yield return Snap(a, "title"); if (a[0] == "film") { yield return Film(); Application.Quit(); yield break; } QualitySettings.vSyncCount = 0; Application.targetFrameRate = -1;
            foreach (var id in Regions.All.Keys.Where(k => k != "mirror" && (a.Length < 3 || a[2].Split(',').Contains(k))).ToList())
            {
                var S = new SaveData { name = "Mitsu", race = "human", cls = "samurai", level = 10, region = id }; S.look = Looks.Make(S.Race, S.Class, true, 1); S.bloods.Add("human"); var r = Regions.All[id]; S.lamp = id + "/" + r.lamps[0].id; S.x = r.start.x; S.z = r.start.z; S.yaw = r.startYaw; Saves.Slot = 2; float t0 = Time.realtimeSinceStartup; G.Begin(S, false); yield return null; yield return new WaitUntil(() => G.mode == "play" && !G.Loading); float load = Time.realtimeSinceStartup - t0; yield return new WaitForSecondsRealtime(2); QualitySettings.vSyncCount = 0;
                var ft = new List<float>(); float T = float.Parse(a[0]); for (float t = 0; t < T; t += Time.unscaledDeltaTime) { Inp.botMove = Vector2.up; G.cam.yaw += Time.unscaledDeltaTime * 60; yield return null; ft.Add(Time.unscaledDeltaTime); } Inp.botMove = Vector2.zero; ft.Sort(); if (a.Length > 3) yield return Probe(); Debug.Log($"[EB] {id}: load {load:0.0}s  average {ft.Count / ft.Sum():0} fps  slowest 1% {1 / ft[(int)(ft.Count * .99f)]:0} fps  worst {ft[^1] * 1000:0} ms  memory {UnityEngine.Profiling.Profiler.GetTotalAllocatedMemoryLong() / 1048576} MB"); { var buf = new float[1024]; float pk = 0, sum = 0; int n = 0; for (float t = 0; t < 1.5f; t += Time.unscaledDeltaTime) { AudioListener.GetOutputData(buf, 0); foreach (var v in buf) { pk = Mathf.Max(pk, Mathf.Abs(v)); sum += v * v; n++; } yield return null; } Debug.Log($"[EB]   sound out: rms {Mathf.Sqrt(sum / n):0.0000} peak {pk:0.000}"); } G.cam.Snap(r.startYaw); yield return new WaitForSecondsRealtime(.4f); yield return Snap(a, id);
            }
            {
                // a crowd: twelve moving champions in one view, the heaviest load the characters can put on the game
                var P = G.P; var fwd = P.transform.forward; int i = 0, tris = 0; foreach (var id in Champion.Looks.Keys.Where(k => k.EndsWith("_b"))) { var r = CharacterRig.Create(Champion.Look(id)); float an = (i++ - 5.5f) * 9 * Mathf.Deg2Rad; var d = Quaternion.Euler(0, an * Mathf.Rad2Deg, 0) * fwd; r.transform.position = P.Pos + d * (5 + i % 3 * 1.6f); r.transform.rotation = Quaternion.LookRotation(-d); r.anim.Play("run"); tris += r.skin.sharedMesh.triangles.Length / 3; }
                G.cam.Snap(P.transform.eulerAngles.y); yield return new WaitForSecondsRealtime(2); var ft = new List<float>(); for (float t = 0; t < 6; t += Time.unscaledDeltaTime) { yield return null; ft.Add(Time.unscaledDeltaTime); } ft.Sort(); Debug.Log($"[EB] crowd of {i} champions, {tris / 1000}k triangles: average {ft.Count / ft.Sum():0} fps  slowest 1% {1 / ft[(int)(ft.Count * .99f)]:0} fps"); yield return Snap(a, "crowd");
            }
            Application.Quit();
        }
        /// a real-time reel: creation, walks, a fusion and three guardians, played by the test bot
        IEnumerator Film()
        {
            var G = Game.I; Debug.Log("[EB] film start"); var tap = FindAnyObjectByType<AudioListener>().gameObject.AddComponent<FilmTap>(); tap.folder = Path.GetFullPath("Logs"); yield return new WaitForSecondsRealtime(4); Saves.Slot = 2; G.NewGame(); yield return new WaitUntil(() => UI.Top is CreateScreen); yield return new WaitForSecondsRealtime(1.5f); var c = (CreateScreen)UI.Top; foreach (var (r, k, t) in new[] { ("kitsune", "mage", "People"), ("dragonkin", "spellblade", "Features"), ("celestial", "paladin", "Clothes"), ("vampire", "samurai", "Hair") }) { c.Race_(r); c.Class_(k); c.Go(t); yield return new WaitForSecondsRealtime(2.4f); }
            foreach (var (id, race, cls, form, foe, sec) in new[] { ("moonveil", "kitsune", "samurai", "", "", 9f), ("blossomwind", "elf", "ranger", "", "", 6f), ("ironheart", "dragonkin", "berserker", "", "", 6f), ("moonveil", "human", "paladin", "dawn", "", 0f), ("crimson", "vampire", "spellblade", "bloodoni", "g_regent", 14f), ("heights", "celestial", "mage", "", "", 6f), ("citadel", "demon", "samurai", "seraph", "g_sovereign", 16f) })
            {
                var S = new SaveData { name = "Mitsu", race = race, cls = cls, level = 14, region = id }; S.look = Looks.Make(S.Race, S.Class, true, 1); S.bloods.Add(race); var r = Regions.All[id]; S.lamp = id + "/" + r.lamps[0].id; S.x = r.start.x; S.z = r.start.z; S.yaw = r.startYaw; if (form != "" && foe != "") { S.fusions.Add(form); S.form = form; } G.Begin(S, false); yield return null; yield return new WaitUntil(() => G.mode == "play" && !G.Loading); yield return new WaitForSecondsRealtime(.8f);
                if (form != "" && foe == "") { G.P.Teleport(G.Clean(new Vector3(0, 0, 38))); G.P.transform.rotation = Quaternion.Euler(0, 180, 0); yield return G.Ritual(Fusion.Get(form)); yield return new WaitForSecondsRealtime(1); }
                else if (foe != "") { G.Do("fight:" + foe); yield return new WaitUntil(() => G.bossFoe && !G.bossFoe.asleep || G.P.dead); for (float t = 0; t < sec && !G.P.dead; t += Time.unscaledDeltaTime) { Bot.Drive(G.P); yield return null; Inp.EndFrame(); } Inp.botHeld.Clear(); }
                else { for (float t = 0; t < sec; t += Time.unscaledDeltaTime) { Inp.botMove = Vector2.up; Inp.botHeld.Add("sprint"); G.cam.yaw = Mathf.LerpAngle(G.cam.yaw, r.startYaw + Mathf.Sin(t * .8f) * 16, .05f); yield return null; Inp.EndFrame(); } } Inp.botMove = Vector2.zero; Inp.botHeld.Clear(); Inp.botDown.Clear();
            }
            tap.Finish(); Debug.Log("[EB] film end");
        }
        /// switches layers off one at a time to see what each costs
        IEnumerator Probe()
        {
            IEnumerator M(string n) { yield return new WaitForSecondsRealtime(.4f); int c = 0; float t = 0; while (t < 2) { yield return null; t += Time.unscaledDeltaTime; c++; Game.I.cam.yaw += Time.unscaledDeltaTime * 180; } Debug.Log($"[EB]   {n}: {t / c * 1000:0.0} ms"); }
            var all = FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None).Where(r => r.enabled).ToArray(); Debug.Log($"[EB]   renderers {all.Length} lights {FindObjectsByType<Light>(FindObjectsSortMode.None).Length}"); foreach (var g in all.GroupBy(r => r.sharedMaterial ? r.sharedMaterial.name : "none").OrderByDescending(g => g.Sum(r => (long)r.GetComponent<MeshFilter>().sharedMesh.vertexCount)).Take(14)) Debug.Log($"[EB]   {g.Key}: {g.Count()} renderers {g.Sum(r => (long)r.GetComponent<MeshFilter>().sharedMesh.vertexCount) / 1000}k verts"); yield return M("everything");
            foreach (var key in new[] { "leaf", "bloom", "petal", "water", "terrain" }) { var set = all.Where(r => r && r.sharedMaterials.Any(m => m && m.name.Contains(key))).ToArray(); foreach (var r in set) r.enabled = false; yield return M("without " + key + " " + set.Length); foreach (var r in set) if (r) r.enabled = true; }
            foreach (var r in all) if (r) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; yield return M("without shadow casters"); var gf = FindAnyObjectByType<GrassField>(); if (gf) gf.enabled = false; yield return M("and without grass"); foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.None)) if (l.type != LightType.Directional) l.enabled = false; yield return M("and without point lights"); UnityEngine.Rendering.Universal.CameraExtensions.GetUniversalAdditionalCameraData(Game.I.cam.cam).renderPostProcessing = false; yield return M("and without post"); foreach (var a in FindObjectsByType<ParticleSystem>(FindObjectsSortMode.None)) a.gameObject.SetActive(false); yield return M("and without particles"); foreach (var r in all) if (r) r.enabled = false; yield return M("and without world");
        }
        IEnumerator Snap(string[] a, string n) { if (a.Length < 2) yield break; var d = Path.GetFullPath(a[1]); Directory.CreateDirectory(d); ScreenCapture.CaptureScreenshot(Path.Combine(d, "build_" + n + ".png")); yield return null; yield return null; yield return new WaitForSecondsRealtime(.3f); }
    }
}
