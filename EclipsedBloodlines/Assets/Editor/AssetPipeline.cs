using System.Collections.Generic;
using System.IO;
using System.Linq;
using EB;
using UnityEditor;
using UnityEngine;

namespace EclipsedBloodlines.EditorTools
{
    public class ModelRules : AssetPostprocessor
    {
        void OnPreprocessModel()
        {
            if (!assetPath.StartsWith("Assets/Art/Models")) return; var m = (ModelImporter)assetImporter;
            m.materialImportMode = ModelImporterMaterialImportMode.ImportStandard; m.materialLocation = ModelImporterMaterialLocation.InPrefab;
            m.importNormals = ModelImporterNormals.Import; m.importTangents = ModelImporterTangents.None; m.isReadable = true; m.importBlendShapes = false; m.importCameras = false; m.importLights = false; m.meshCompression = ModelImporterMeshCompression.Off;
            bool an = assetPath.Contains("/Anim/"), ch = assetPath.Contains("/Char/char_") || assetPath.Contains("/beast"); m.importAnimation = an; m.animationType = an || ch ? ModelImporterAnimationType.Legacy : ModelImporterAnimationType.None; if (ch || an) { m.materialImportMode = ModelImporterMaterialImportMode.None; m.generateAnimations = ModelImporterGenerateAnimations.GenerateAnimations; } m.optimizeGameObjects = false; m.animationCompression = ModelImporterAnimationCompression.Off; m.maxBonesPerVertex = 4;
        }
        void OnPreprocessTexture()
        {
            if (assetPath.StartsWith("Assets/Resources/UI")) { var u = (TextureImporter)assetImporter; u.textureType = TextureImporterType.Default; u.npotScale = TextureImporterNPOTScale.None; u.alphaIsTransparency = true; u.mipmapEnabled = Path.GetFileName(assetPath).StartsWith("i_"); u.wrapMode = TextureWrapMode.Clamp; u.textureCompression = TextureImporterCompression.Uncompressed; u.sRGBTexture = true; return; }
            if (!assetPath.StartsWith("Assets/Art/Textures")) return; var t = (TextureImporter)assetImporter; var n = Path.GetFileNameWithoutExtension(assetPath);
            if (n == "patterns") { t.sRGBTexture = false; t.textureShape = TextureImporterShape.Texture2DArray; var ts = new TextureImporterSettings(); t.ReadTextureSettings(ts); ts.flipbookColumns = 6; ts.flipbookRows = 3; t.SetTextureSettings(ts); t.wrapMode = TextureWrapMode.Repeat; t.anisoLevel = 6; t.mipmapEnabled = true; t.maxTextureSize = 4096; t.npotScale = TextureImporterNPOTScale.None; t.textureCompression = TextureImporterCompression.CompressedHQ; return; }
            t.sRGBTexture = n != "noise" && n != "clouds" && n != "faces" && n != "marks"; if (n == "faces" || n == "marks") { t.maxTextureSize = 4096; t.textureCompression = TextureImporterCompression.CompressedHQ; t.wrapMode = TextureWrapMode.Clamp; t.anisoLevel = 4; t.alphaIsTransparency = false; t.mipmapEnabled = true; return; } t.wrapMode = n.StartsWith("leaf") || n == "grass" ? TextureWrapMode.Clamp : TextureWrapMode.Repeat; t.anisoLevel = 6; t.mipmapEnabled = true; t.maxTextureSize = 1024; t.alphaIsTransparency = false;
            if (n.StartsWith("leaf") || n == "grass") { t.mipMapsPreserveCoverage = true; t.alphaTestReferenceValue = .42f; }
            if (n == "noise" || n == "clouds") t.textureCompression = TextureImporterCompression.Uncompressed;
        }
    }

    public static class AssetPipeline
    {
        const string Mats = "Assets/Art/Materials", Prefabs = "Assets/Art/Prefabs";
        static Color C(string h, float k = 1) { ColorUtility.TryParseHtmlString("#" + h, out var c); return new Color(c.r * k, c.g * k, c.b * k, 1); }
        static Texture2D Tex(string n) => n == null ? null : AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Textures/" + n + ".png");
        static Material Make(string n, string shader)
        {
            var path = $"{Mats}/{n}.mat"; var sh = Shader.Find(shader); if (sh == null) throw new System.Exception("shader missing: " + shader);
            var m = AssetDatabase.LoadAssetAtPath<Material>(path); if (m == null) { m = new Material(sh); AssetDatabase.CreateAsset(m, path); } m.shader = sh; m.enableInstancing = true; return m;
        }
        static void Env(string n, string tex, float moss = 0, float spec = .08f, float gloss = 20, float uv = 1, Color? emit = null, bool tri = false, float pulse = 0, bool two = false, Color? tint = null)
        {
            var m = Make(n, "EB/Env"); m.SetTexture("_MainTex", Tex(tex)); m.SetFloat("_Moss", moss); m.SetFloat("_Spec", spec); m.SetFloat("_Gloss", gloss); m.SetFloat("_UV", uv); m.SetColor("_Emission", emit ?? Color.clear); m.SetFloat("_Triplanar", tri ? 1 : 0); m.SetFloat("_Pulse", pulse); m.SetFloat("_Cull", two ? 0 : 2); m.SetColor("_Tint", tint ?? Color.white); EditorUtility.SetDirty(m);
        }
        static void Leaf(string n, string tex, Color tint, Color deep, Color glow, float wind = 1, float hue = .3f)
        { var m = Make(n, "EB/Foliage"); m.SetTexture("_MainTex", Tex(tex)); m.SetColor("_Tint", tint); m.SetColor("_Deep", deep); m.SetColor("_Glow", glow); m.SetFloat("_Wind", wind); m.SetFloat("_Hue", hue); EditorUtility.SetDirty(m); }

        public static void Materials()
        {
            Directory.CreateDirectory(Mats); AssetDatabase.Refresh();
            Env("roof", "tile", .22f, .55f, 18, 1.2f, tint: C("7a4bd0", 1.25f)); Env("wood", "wood", .05f, .12f, 16, 1.6f); Env("plaster", "plaster", 0, .03f); Env("stone", "stone", .42f, .1f, 20, 1.2f); Env("gold", "stone", 0, 1.9f, 26, 1, C("a06010", .35f));
            Env("window", "tile", 0, 1.1f, 60, 1, C("20407a", .5f)); Env("paper", "plaster", 0, 0, 8, 1, new Color(3.1f, 1.75f, .62f, 1)); Env("cloth", "tile", 0, .05f, 10, 1, two: true); Env("thatch", "thatch", .3f, .04f, 10, 1.3f); Env("lacquer", "tile", .05f, .7f, 34);
            Env("marble", "plaster", .12f, .35f, 40); Env("glow", null, 0, 0, 8, 1, new Color(4, 4, 4, 1), pulse: .8f); Env("metal", "stone", .05f, 1.1f, 24, 1.4f); Env("rock", "rock", .85f, .08f, 14, 1, tri: true); Env("bark", "bark", .3f, .05f, 10, 1);
            Env("bamboo", "wood", 0, .4f, 30, 1); Env("bone", "plaster", .3f, .15f, 14, 1); Env("wax", null, 0, .2f); Env("crystal", "tile", 0, 1.8f, 40, 1, new Color(.5f, 1.5f, 2.6f, 1), pulse: .6f, tint: C("8fd8ff")); Env("moonwater", "clouds", 0, 1.4f, 60, .4f, new Color(.6f, 1.5f, 2.6f, 1), pulse: .5f);
            Leaf("leaf_broad", "leaf_broad", C("5fbf62", 1.05f), C("0d5a55"), C("8fd43f")); Leaf("leaf_petal", "leaf_petal", C("ffb3cf", 1.05f), C("a8487f"), C("ff9ac0"), 1, .12f); Leaf("leaf_maple", "leaf_maple", C("f0572e"), C("8a1c3c"), C("ff8a2a"), 1, .4f); Leaf("leaf_needle", "leaf_needle", C("3f9a72"), C("0a4650"), C("6fc060"), .5f); Leaf("leaf_bamboo", "leaf_bamboo", C("93cc55"), C("2f7a4c"), C("c8f050")); 
            Leaf("petal", null, C("ffffff"), C("999999"), C("707070"), .8f, 0); Leaf("bloom_a", null, C("e8322e"), C("a01838"), C("ff5040"), .8f, 0); Leaf("bloom_b", null, C("ffd23f"), C("c08020"), C("ffd040"), .8f, 0); Leaf("bloom", null, C("ffffff"), C("b0a0c0"), C("909090"), .8f, 0); Leaf("banner", "banner", C("6a35c8"), C("4a2090"), C("7040d0"), 1.2f, 0); Leaf("grass", "grass", C("ffffff"), C("88aa66"), C("a0b040"));
            var t = Make("terrain", "EB/Terrain"); t.SetTexture("_Grass", Tex("g_grass")); t.SetTexture("_Path", Tex("g_cobble")); t.SetTexture("_Dirt", Tex("g_dirt")); t.SetTexture("_Rock", Tex("rock")); EditorUtility.SetDirty(t);
            Make("grassfield", "EB/Grass"); Make("water", "EB/Water"); Make("waterfall", "EB/Water").SetFloat("_Fall", 1); Make("sky", "EB/Sky").SetTexture("_Clouds", Tex("clouds"));
            var ch = Make("toon", "EB/Toon"); ch.SetTexture("_Face", Tex("faces")); ch.SetTexture("_Marks", Tex("marks")); ch.SetTexture("_Pat", AssetDatabase.LoadAssetAtPath<Texture2DArray>("Assets/Art/Textures/patterns.png")); EditorUtility.SetDirty(ch);
            AssetDatabase.SaveAssets();
        }

        static readonly HashSet<string> NoCollide = new() { "bush", "bush_flower", "flowers", "fern", "lilypads", "mushrooms", "slabs", "rice", "lantern_hang", "banner", "leaf_litter", "petal_litter", "lotus", "banner_moon", "arena_floor", "arena_moon", "arena_sun", "arena_iron", "arena_ruin", "court_floor", "step_slab" };
        static readonly Dictionary<string, float> Trunk = new() { ["tree_a"] = .45f, ["tree_b"] = .5f, ["tree_c"] = .35f, ["tree_far"] = .5f, ["cherry_a"] = .45f, ["cherry_b"] = .4f, ["maple"] = .4f, ["pine"] = .45f, ["dead_tree"] = .5f, ["bamboo"] = .9f, ["giant_tree"] = 2.4f, ["maple_great"] = .8f, ["cherry_great"] = .8f, ["oak_great"] = .85f };

        public static void PrefabsFromModels()
        {
            Directory.CreateDirectory(Prefabs); var mats = AssetDatabase.FindAssets("t:Material", new[] { Mats }).Select(g => AssetDatabase.LoadAssetAtPath<Material>(AssetDatabase.GUIDToAssetPath(g))).ToDictionary(m => m.name);
            foreach (var f in Directory.GetFiles("Assets/Art/Models/Env", "*.fbx"))
            {
                var path = f.Replace('\\', '/'); var n = Path.GetFileNameWithoutExtension(path); var src = AssetDatabase.LoadAssetAtPath<GameObject>(path); if (src == null) { Debug.LogError("[EB] import failed " + path); continue; }
                var g = Object.Instantiate(src); g.name = n;
                foreach (var r in g.GetComponentsInChildren<MeshRenderer>())
                {
                    var ms = r.sharedMaterials; for (int i = 0; i < ms.Length; i++) { var k = ms[i] ? ms[i].name.Replace(" (Instance)", "") : ""; if (mats.TryGetValue(k, out var m)) ms[i] = m; else Debug.LogError($"[EB] {n}: no material '{k}'"); }
                    r.sharedMaterials = ms; if (NoCollide.Contains(n) && n is not ("banner" or "lantern_hang") || n == "tree_far") r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                    if (Trunk.TryGetValue(n, out var rad)) { var c = r.gameObject.AddComponent<CapsuleCollider>(); c.radius = rad; c.height = 6; c.center = new Vector3(0, 2.5f, 0); }
                    else if (!NoCollide.Contains(n)) r.gameObject.AddComponent<MeshCollider>().sharedMesh = r.GetComponent<MeshFilter>().sharedMesh;
                }
                PrefabUtility.SaveAsPrefabAsset(g, $"{Prefabs}/{n}.prefab"); Object.DestroyImmediate(g);
            }
        }

        public static void BuildCatalog()
        {
            var c = AssetDatabase.LoadAssetAtPath<Catalog>("Assets/Resources/Catalog.asset"); if (c == null) { c = ScriptableObject.CreateInstance<Catalog>(); AssetDatabase.CreateAsset(c, "Assets/Resources/Catalog.asset"); }
            List<T> All<T>(string filter, params string[] dirs) where T : Object => AssetDatabase.FindAssets(filter, dirs.Where(AssetDatabase.IsValidFolder).ToArray()).Select(g => AssetDatabase.LoadAssetAtPath<T>(AssetDatabase.GUIDToAssetPath(g))).Where(x => x).ToList();
            c.prefabs = All<GameObject>("t:Prefab", Prefabs); if (AssetDatabase.IsValidFolder("Assets/Art/Models/Char")) c.prefabs.AddRange(All<GameObject>("t:Model", "Assets/Art/Models/Char"));
            c.clips = new(); if (AssetDatabase.IsValidFolder("Assets/Art/Models/Anim")) foreach (var f in Directory.GetFiles("Assets/Art/Models/Anim", "*.fbx")) { var path = f.Replace('\\', '/'); var b = Path.GetFileNameWithoutExtension(path).Replace("anim_", ""); foreach (var a in AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>()) if (!a.name.StartsWith("__")) c.clips.Add(new Catalog.ClipRef { build = b, name = a.name.Contains("|") ? a.name.Substring(a.name.LastIndexOf('|') + 1) : a.name, clip = a }); }
            Debug.Log($"[EB] clips {c.clips.Count}");
            c.materials = All<Material>("t:Material", Mats); c.textures = All<Texture2D>("t:Texture2D", "Assets/Art/Textures"); c.shaders = All<Shader>("t:Shader", "Assets/Shaders");
            EditorUtility.SetDirty(c); AssetDatabase.SaveAssets(); Debug.Log($"[EB] catalog: {c.prefabs.Count} prefabs, {c.materials.Count} materials, {c.textures.Count} textures, {c.shaders.Count} shaders");
        }
        [MenuItem("Eclipsed Bloodlines/Rebuild all assets")]
        public static void BuildAll()
        {
            ProjectSetup.Configure(); AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); Materials(); PrefabsFromModels(); BuildCatalog();
            var b = AssetDatabase.LoadAssetAtPath<GameObject>(Prefabs + "/house_small.prefab").GetComponentInChildren<MeshFilter>(); var mb = b.sharedMesh.bounds; Debug.Log($"[EB] house bounds {mb.center} {mb.size} rot {b.transform.localEulerAngles} scale {b.transform.lossyScale} colours {b.sharedMesh.colors.Length}");
        }
    }
}
