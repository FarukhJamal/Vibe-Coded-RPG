using System.Collections;
using System.IO;
using UnityEngine;
namespace EB
{
    /// Renders region vistas to PNG. EB_ARGS="vista moonveil moonveil_out"
    public class ShotHarness : MonoBehaviour
    {
        public static string Dir => Path.GetFullPath(Path.Combine(Application.dataPath, "../../Shots"));
        public static void Save(Camera cam, string name, int w = 1600, int h = 900)
        {
            Directory.CreateDirectory(Dir); var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; var old = cam.targetTexture; cam.targetTexture = rt; var gf = FindAnyObjectByType<GrassField>(); if (gf) gf.Draw(cam); cam.Render(); RenderTexture.active = rt; var t = new Texture2D(w, h, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, w, h), 0, 0); t.Apply(); File.WriteAllBytes(Path.Combine(Dir, name + ".png"), t.EncodeToPNG()); cam.targetTexture = old; RenderTexture.active = null; rt.Release(); Debug.Log("[EB] shot " + name);
        }
        IEnumerator Start()
        {
            Trace.Mute(); var a = (System.Environment.GetEnvironmentVariable("EB_ARGS") ?? "vista moonveil").Split(' '); new GameObject("Atmosphere").AddComponent<Atmosphere>(); var cam = new GameObject("Cam") { tag = "MainCamera" }.AddComponent<Camera>(); cam.allowHDR = true; cam.farClipPlane = 420; UnityEngine.Rendering.Universal.CameraExtensions.GetUniversalAdditionalCameraData(cam).renderPostProcessing = true; var ad = UnityEngine.Rendering.Universal.CameraExtensions.GetUniversalAdditionalCameraData(cam); ad.requiresDepthOption = UnityEngine.Rendering.Universal.CameraOverrideOption.On; ad.requiresColorOption = UnityEngine.Rendering.Universal.CameraOverrideOption.On;
            foreach (var id in a[1].Split(','))
            {
                var t = Time.realtimeSinceStartup; var r = Regions.All[id]; var w = r.Build(); Debug.Log($"[EB] built {id} in {Time.realtimeSinceStartup - t:0.00}s, {w.root.childCount} objects"); int i = 0;
                foreach (var v in r.vistas) { cam.transform.position = new Vector3(v.pos.x, w.H(v.pos.x, v.pos.z) + v.pos.y, v.pos.z); cam.transform.LookAt(new Vector3(v.look.x, w.H(v.look.x, v.look.z) + v.look.y, v.look.z)); cam.fieldOfView = v.fov; for (int k = 0; k < 40; k++) yield return null; Save(cam, $"{id}_{i++}"); }
                Destroy(w.root.gameObject); yield return null;
            }
#if UNITY_EDITOR
            UnityEditor.EditorApplication.Exit(0);
#else
            Application.Quit();
#endif
        }
    }
}
