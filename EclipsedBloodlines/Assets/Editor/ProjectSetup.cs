using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace EclipsedBloodlines.EditorTools
{
    /// Unattended project configuration. Run with:
    /// Unity.exe -batchmode -quit -projectPath ... -executeMethod EclipsedBloodlines.EditorTools.ProjectSetup.Configure
    public static class ProjectSetup
    {
        const string Dir = "Assets/Settings";

        public static void Configure()
        {
            PlayerSettings.companyName = "Eclipsed Bloodlines";
            PlayerSettings.productName = "Eclipsed Bloodlines";
            PlayerSettings.colorSpace = ColorSpace.Linear;
            PlayerSettings.runInBackground = true;
            PlayerSettings.defaultScreenWidth = 1920;
            PlayerSettings.defaultScreenHeight = 1080;
            PlayerSettings.fullScreenMode = FullScreenMode.FullScreenWindow;

            Directory.CreateDirectory(Dir);
            var renderer = AssetDatabase.LoadAssetAtPath<UniversalRendererData>(Dir + "/Renderer.asset");
            if (renderer == null)
            {
                renderer = ScriptableObject.CreateInstance<UniversalRendererData>();
                renderer.postProcessData = AssetDatabase.LoadAssetAtPath<PostProcessData>(
                    "Packages/com.unity.render-pipelines.universal/Runtime/Data/PostProcessData.asset");
                AssetDatabase.CreateAsset(renderer, Dir + "/Renderer.asset");
            }
            var urp = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(Dir + "/URP.asset");
            if (urp == null)
            {
                urp = UniversalRenderPipelineAsset.Create(renderer);
                AssetDatabase.CreateAsset(urp, Dir + "/URP.asset");
            }
            renderer.copyDepthMode = CopyDepthMode.AfterOpaques; EditorUtility.SetDirty(renderer);
            urp.supportsHDR = true;
            urp.msaaSampleCount = 4;
            urp.shadowDistance = 90f;
            urp.shadowCascadeCount = 3;
            urp.supportsCameraDepthTexture = true;
            urp.supportsCameraOpaqueTexture = true;
            var so = new SerializedObject(urp);
            Set(so, "m_MainLightShadowmapResolution", 2048);
            Set(so, "m_SoftShadowsSupported", 1);
            Set(so, "m_AdditionalLightsPerObjectLimit", 6);
            so.ApplyModifiedPropertiesWithoutUndo();

            GraphicsSettings.defaultRenderPipeline = urp;
            for (int i = 0; i < QualitySettings.names.Length; i++)
            {
                QualitySettings.SetQualityLevel(i, false);
                QualitySettings.renderPipeline = urp;
            }
            EditorUtility.SetDirty(urp);
            AssetDatabase.SaveAssets();
            Debug.Log("[EB] configured. pipeline=" + GraphicsSettings.currentRenderPipeline +
                      " gpu=" + SystemInfo.graphicsDeviceName + " postData=" + (renderer.postProcessData != null));
        }

        static void Set(SerializedObject so, string name, int value)
        {
            var p = so.FindProperty(name);
            if (p == null) { Debug.LogWarning("[EB] missing property " + name); return; }
            if (p.propertyType == SerializedPropertyType.Boolean) p.boolValue = value != 0; else p.intValue = value;
        }

        /// Proves that an unattended editor can render URP on the GPU and write an image.
        public static void SmokeTest()
        {
            EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects, NewSceneMode.Single);
            var g = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            g.GetComponent<Renderer>().sharedMaterial = new Material(Shader.Find("Universal Render Pipeline/Lit")) { color = new Color(.45f, .3f, .8f) };
            var cam = Camera.main;
            cam.transform.position = new Vector3(0, .6f, -3); cam.transform.LookAt(Vector3.zero);
            Capture(cam, 640, 360, "../Shots/smoke.png");
        }

        public static void Capture(Camera cam, int w, int h, string relative)
        {
            var path = Path.GetFullPath(Path.Combine(Application.dataPath, "..", relative));
            Directory.CreateDirectory(Path.GetDirectoryName(path));
            var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
            cam.targetTexture = rt;
            cam.Render();
            RenderTexture.active = rt;
            var tex = new Texture2D(w, h, TextureFormat.RGB24, false);
            tex.ReadPixels(new Rect(0, 0, w, h), 0, 0); tex.Apply();
            File.WriteAllBytes(path, tex.EncodeToPNG());
            cam.targetTexture = null; RenderTexture.active = null;
            Debug.Log("[EB] wrote " + path);
        }
    }
}
