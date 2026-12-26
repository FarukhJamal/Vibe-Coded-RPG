using System.IO;
using System.Linq;
using EB;
using UnityEditor;
using UnityEngine;
namespace EclipsedBloodlines.EditorTools
{
    /// Import rules, materials and prefab of the approved Ren (Assets/Art/Ren).
    public class RenRules : AssetPostprocessor
    {
        const string Dir = "Assets/Art/Ren/";
        void OnPreprocessModel()
        {
            if (!assetPath.StartsWith(Dir)) return; var m = (ModelImporter)assetImporter; bool an = assetPath.EndsWith("Moves.fbx"); m.materialImportMode = ModelImporterMaterialImportMode.ImportStandard; m.materialLocation = ModelImporterMaterialLocation.InPrefab; m.importNormals = ModelImporterNormals.Import; m.importTangents = ModelImporterTangents.CalculateMikk;
            m.importBlendShapes = false; m.importCameras = false; m.importLights = false; m.importAnimation = an; m.animationType = ModelImporterAnimationType.Legacy; m.generateAnimations = ModelImporterGenerateAnimations.GenerateAnimations; m.optimizeGameObjects = false; m.animationCompression = ModelImporterAnimationCompression.KeyframeReduction; m.animationRotationError = .05f; m.animationPositionError = .05f; m.maxBonesPerVertex = 4; m.meshCompression = ModelImporterMeshCompression.Off;
        }
        void OnPreprocessTexture()
        {
            if (!assetPath.StartsWith(Dir)) return; var t = (TextureImporter)assetImporter; bool nor = assetPath.Contains("_Normal"), mask = assetPath.Contains("_Mask"); t.textureType = nor ? TextureImporterType.NormalMap : TextureImporterType.Default; t.sRGBTexture = !nor && !mask; t.maxTextureSize = 4096; t.mipmapEnabled = true; t.anisoLevel = 6; t.textureCompression = TextureImporterCompression.CompressedHQ; t.alphaIsTransparency = assetPath.Contains("Cornea"); t.wrapMode = TextureWrapMode.Clamp;
        }
    }
    public static class RenPipeline
    {
        const string Dir = "Assets/Art/Ren/";
        static Texture2D T(string n) => AssetDatabase.LoadAssetAtPath<Texture2D>(Dir + n + ".png");
        static Material Mat(string n, System.Action<Material> set)
        {
            var p = Dir + n + ".mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(p); if (!m) { m = new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(m, p); } m.shader = Shader.Find("Universal Render Pipeline/Lit"); set(m); EditorUtility.SetDirty(m); return m;
        }
        static void Skin(Material m, string part, float normal = 1) { m.SetTexture("_BaseMap", T($"Ren_{part}_Color")); m.SetTexture("_BumpMap", T($"Ren_{part}_Normal")); m.SetFloat("_BumpScale", normal); m.EnableKeyword("_NORMALMAP"); m.SetTexture("_MetallicGlossMap", T($"Ren_{part}_Mask")); m.EnableKeyword("_METALLICSPECGLOSSMAP"); m.SetFloat("_Smoothness", 1); m.SetFloat("_Cull", 0); m.doubleSidedGI = true; Matt(m); }
        static void Matt(Material m) { m.SetFloat("_EnvironmentReflections", 0); m.EnableKeyword("_ENVIRONMENTREFLECTIONS_OFF"); } // cloth and hair must not mirror the sky
        public static void Build()
        {
            AssetDatabase.Refresh(); foreach (var f in Directory.GetFiles(Dir).Where(f => !f.EndsWith(".meta") && (f.EndsWith(".fbx") || f.EndsWith(".png")))) AssetDatabase.ImportAsset(f.Replace('\\', '/'), ImportAssetOptions.ForceUpdate);
            var body = Mat("Ren_Body", m => Skin(m, "Body")); var face = Mat("Ren_Face", m => Skin(m, "Face")); var hair = Mat("Ren_Hair", m => Skin(m, "Hair")); var eye = Mat("Ren_Eye", m => { Skin(m, "Eye"); m.SetFloat("_Cull", 2); m.SetFloat("_EnvironmentReflections", 1); m.DisableKeyword("_ENVIRONMENTREFLECTIONS_OFF"); });
            var lash = Mat("Ren_Lash", m => { m.SetColor("_BaseColor", new Color(.03f, .02f, .025f)); m.SetFloat("_Smoothness", .2f); m.SetFloat("_Cull", 0); }); var lining = Mat("Ren_Lining", m => { m.SetColor("_BaseColor", new Color(.251f, .22f, .243f)); m.SetFloat("_Smoothness", 0); m.SetFloat("_SpecularHighlights", 0); m.EnableKeyword("_SPECULARHIGHLIGHTS_OFF"); m.SetFloat("_EnvironmentReflections", 0); m.EnableKeyword("_ENVIRONMENTREFLECTIONS_OFF"); m.SetFloat("_Cull", 0); });
            var cornea = Mat("Ren_Cornea", m => { m.SetTexture("_BaseMap", T("Ren_Cornea")); m.shader = Shader.Find("Universal Render Pipeline/Unlit"); m.SetFloat("_Surface", 1); m.SetFloat("_Blend", 0); m.SetFloat("_SrcBlend", 5); m.SetFloat("_DstBlend", 10); m.SetFloat("_ZWrite", 0); m.SetOverrideTag("RenderType", "Transparent"); m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT"); m.renderQueue = 3000; });
            var all = new[] { body, face, hair, eye, lash, lining, cornea }; var go = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(Dir + "Ren.fbx")); PrefabUtility.UnpackPrefabInstance(go, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction); go.name = "Ren"; int tris = 0;
            foreach (var r in go.GetComponentsInChildren<SkinnedMeshRenderer>()) { r.sharedMaterials = r.sharedMaterials.Select(m => all.FirstOrDefault(a => m && a.name == m.name) ?? body).ToArray(); r.updateWhenOffscreen = true; r.quality = SkinQuality.Bone4; tris += r.sharedMesh.triangles.Length / 3; Debug.Log($"[EB] ren part {r.name}: {string.Join(",", r.sharedMaterials.Select(m => m.name))}, {r.bones.Length} bones"); }
            foreach (var x in go.GetComponentsInChildren<Animation>()) Object.DestroyImmediate(x); var an = go.transform.Find("Rig").gameObject.AddComponent<Animation>(); /* the clips are written from the skeleton down */ an.playAutomatically = false; var moves = AssetDatabase.LoadAllAssetsAtPath(Dir + "Ren_Moves.fbx").OfType<AnimationClip>().Where(c => !c.name.StartsWith("__")).OrderBy(c => c.name).ToArray(); int n = moves.Length;
            var cl = go.AddComponent<RenCloth>(); cl.moves = moves; cl.data = AssetDatabase.LoadAssetAtPath<TextAsset>(Dir + "Ren_Cloth.json"); PrefabUtility.SaveAsPrefabAsset(go, Dir + "Ren.prefab"); Debug.Log($"[EB] ren prefab: {tris} triangles, {n} moves, height {go.GetComponentsInChildren<SkinnedMeshRenderer>().Max(r => r.bounds.max.y):0.000}, scale {go.transform.lossyScale.y:0.###}"); Object.DestroyImmediate(go); AssetDatabase.SaveAssets();
        }
    }
}
