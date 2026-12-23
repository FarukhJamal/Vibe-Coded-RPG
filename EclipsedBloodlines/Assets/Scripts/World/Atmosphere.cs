using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace EB
{
    /// A region's complete painted mood.
    public class Palette
    {
        public string sun = "fff0c8", shade = "2a5570", sky = "86cfc4", equator = "6aa89c", ground = "5a7a5c", fog = "2f8f84", fogSun = "a8f5c8";
        public string top = "0f4470", mid = "35a096", low = "bff5cf", cloud = "f4ffe8", cloudDark = "4f9a9a", moon = "fff4cf";
        public string grassA = "1d6a4c", grassB = "4f9c4c", grassTip = "a4cf72", moss = "a8d060", roof = "6433c4", leaf = "4aa65a", leafDeep = "0c4f55", leafGlow = "8fd43f", path = "a9b5ad", dirt = "8a6a4a", rock = "8a9a98", water = "3fb8b0", waterDeep = "0a4a66", petal = "ffb3cf", petalDeep = "d0609c";
        public string flowerA = "e8322e", flowerB = "ffd23f", wood = "ffffff", plaster = "ffffff", stone = "ffffff", crystal = "8fd8ff";
        public float sunPower = 1.55f, ambient = .62f, fogDensity = .0105f, fogStart = 20, fogFall = .055f, fogMax = .93f, fogGlow = 5, sunYaw = 48, sunPitch = 33, cover = .62f, stars = 0, eclipse = 0, moonSize = .07f, moonYaw = 20, moonPitch = 30, moonPower = 1.1f;
        public float exposure = .12f, contrast = 12, saturation = 7, bloom = .85f, wind = 1f, vignette = .24f; public string filter = "ffffff";
        public Vector2 grassSize = new(.42f, .036f); public string motes = "firefly"; public string moteColor = "d8ff9a"; public bool petals;
    }

    public class Atmosphere : MonoBehaviour
    {
        public static Atmosphere I; public Light sun; Volume vol; Bloom bloom; ColorAdjustments col; Vignette vig; ChromaticAberration chroma; DepthOfField dof; public Palette P;
        float dmg, flash;
        public static Color Hex(string h, float k = 1) { ColorUtility.TryParseHtmlString("#" + h, out var c); return new Color(c.r * k, c.g * k, c.b * k, 1); }
        static Vector4 Lin(string h, float a = 1, float k = 1) { var c = Hex(h).linear; return new Vector4(c.r * k, c.g * k, c.b * k, a); }

        void Awake()
        {
            I = this; sun = new GameObject("Sun").AddComponent<Light>(); sun.transform.SetParent(transform); sun.type = LightType.Directional; sun.shadows = LightShadows.Soft; sun.shadowStrength = 1; sun.shadowBias = .6f; sun.shadowNormalBias = .4f; RenderSettings.sun = sun;
            vol = gameObject.AddComponent<Volume>(); vol.isGlobal = true; var p = ScriptableObject.CreateInstance<VolumeProfile>(); vol.profile = p;
            bloom = p.Add<Bloom>(true); bloom.threshold.value = .95f; bloom.scatter.value = .68f; bloom.highQualityFiltering.value = true;
            p.Add<Tonemapping>(true).mode.value = TonemappingMode.Neutral; col = p.Add<ColorAdjustments>(true); vig = p.Add<Vignette>(true); vig.smoothness.value = .5f; chroma = p.Add<ChromaticAberration>(true); chroma.intensity.value = 0;
            dof = p.Add<DepthOfField>(true); dof.mode.value = DepthOfFieldMode.Off; Shader.SetGlobalTexture("_EBNoise", Catalog.Tex("noise"));
        }

        public void Apply(Palette p)
        {
            P = p; sun.color = Hex(p.sun); sun.intensity = p.sunPower; sun.transform.rotation = Quaternion.Euler(p.sunPitch, p.sunYaw, 0);
            RenderSettings.fog = false; RenderSettings.ambientMode = AmbientMode.Trilight; RenderSettings.ambientSkyColor = Hex(p.sky, p.ambient); RenderSettings.ambientEquatorColor = Hex(p.equator, p.ambient); RenderSettings.ambientGroundColor = Hex(p.ground, p.ambient); RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom;
            Shader.SetGlobalVector("_EBFogColor", Lin(p.fog, p.fogDensity)); Shader.SetGlobalVector("_EBFogSun", Lin(p.fogSun, p.fogGlow)); Shader.SetGlobalVector("_EBFogParams", new Vector4(p.fogStart, p.fogFall, 0, p.fogMax)); Shader.SetGlobalVector("_EBShadowTint", Lin(p.shade));
            Shader.SetGlobalVector("_EBAmbSky", Lin(p.sky, 1, p.ambient)); Shader.SetGlobalVector("_EBAmbMid", Lin(p.equator, 1, p.ambient)); Shader.SetGlobalVector("_EBAmbLow", Lin(p.ground, 1, p.ambient));
            Shader.SetGlobalVector("_EBGrassA", Lin(p.grassA)); Shader.SetGlobalVector("_EBGrassB", Lin(p.grassB)); Shader.SetGlobalVector("_EBGrassTip", Lin(p.grassTip)); Shader.SetGlobalVector("_EBMossTint", Lin(p.moss, 1, 1.5f)); Shader.SetGlobalVector("_EBWind", new Vector4(.8f, .6f, p.wind, 1)); Shader.SetGlobalVector("_EBPlayer", new Vector4(0, -999, 0, .9f));
            var s = Catalog.Mat("sky"); s.SetColor("_Top", Hex(p.top)); s.SetColor("_Mid", Hex(p.mid)); s.SetColor("_Low", Hex(p.low)); s.SetColor("_Cloud", Hex(p.cloud)); s.SetColor("_CloudDark", Hex(p.cloudDark)); s.SetColor("_Moon", Hex(p.moon, p.moonPower)); s.SetFloat("_Cover", p.cover); s.SetFloat("_Stars", p.stars); s.SetFloat("_Eclipse", p.eclipse); s.SetFloat("_MoonSize", p.moonSize);
            s.SetVector("_MoonDir", Quaternion.Euler(-p.moonPitch, p.moonYaw, 0) * Vector3.forward); RenderSettings.skybox = s;
            void T(string m, string prop, string hex, float k = 1) => Catalog.Mat(m).SetColor(prop, Hex(hex, k));
            T("roof", "_Tint", p.roof, 1.25f); T("wood", "_Tint", p.wood); T("plaster", "_Tint", p.plaster); T("stone", "_Tint", p.stone); T("rock", "_Tint", p.rock, 1.35f); T("crystal", "_Tint", p.crystal); Catalog.Mat("crystal").SetColor("_Emission", Hex(p.crystal, 1.7f));
            T("leaf_broad", "_Tint", p.leaf, 1.08f); T("leaf_broad", "_Deep", p.leafDeep); T("leaf_broad", "_Glow", p.leafGlow); T("bloom_a", "_Tint", p.flowerA); T("bloom_b", "_Tint", p.flowerB); T("leaf_petal", "_Tint", p.petal, 1.05f); T("leaf_petal", "_Deep", p.petalDeep); T("banner", "_Tint", p.roof, 1.1f); T("terrain", "_PathTint", p.path); T("terrain", "_DirtTint", p.dirt); T("terrain", "_RockTint", p.rock);
            foreach (var w in new[] { "water", "waterfall" }) { var c = Hex(p.water); c.a = .35f; Catalog.Mat(w).SetColor("_Shallow", c); c = Hex(p.waterDeep); c.a = .92f; Catalog.Mat(w).SetColor("_Deep", c); Catalog.Mat(w).SetColor("_Sky", Color.Lerp(Hex(p.low), Hex(p.mid), .5f)); }
            var g = Catalog.Mat("grassfield"); g.SetFloat("_Height", p.grassSize.x); g.SetFloat("_Width", p.grassSize.y);
            bloom.intensity.value = p.bloom; bloom.tint.value = Color.Lerp(Color.white, Hex(p.fogSun), .25f); col.postExposure.value = p.exposure; col.contrast.value = p.contrast; col.saturation.value = p.saturation; col.colorFilter.value = Hex(p.filter); vig.intensity.value = p.vignette; vig.color.value = new Color(.02f, .02f, .07f);
        }
        public void Hurt() => dmg = 1; public void Flash(float f = 1) => flash = f;
        public void Focus(bool on, float dist = 3) { dof.mode.value = on ? DepthOfFieldMode.Gaussian : DepthOfFieldMode.Off; dof.gaussianStart.value = dist + 3; dof.gaussianEnd.value = dist + 22; }
        void Update()
        {
            if (P == null) return; dmg = Mathf.MoveTowards(dmg, 0, Time.unscaledDeltaTime * 2); flash = Mathf.MoveTowards(flash, 0, Time.unscaledDeltaTime * 1.6f);
            vig.intensity.value = P.vignette + dmg * .22f; vig.color.value = Color.Lerp(new Color(.02f, .02f, .07f), new Color(.6f, .02f, .06f), dmg); chroma.intensity.value = dmg * .35f + flash * .5f; col.postExposure.value = P.exposure + flash * 1.6f;
        }
    }
}
