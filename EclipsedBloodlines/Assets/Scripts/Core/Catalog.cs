using System.Collections.Generic;
using UnityEngine;

namespace EB
{
    /// Every generated asset, indexed by name. Filled by the editor AssetPipeline.
    public class Catalog : ScriptableObject
    {
        public List<GameObject> prefabs = new();
        public List<Material> materials = new();
        public List<Texture2D> textures = new();
        public List<Shader> shaders = new();
        [System.Serializable] public class ClipRef { public string build, name; public AnimationClip clip; }
        public List<ClipRef> clips = new();

        static readonly string[] blooms = { "bloom_a", "bloom_a", "bloom_b", "bloom", "bloom_a" }; static Catalog inst; Dictionary<string, GameObject> pf; Dictionary<string, Material> live; Dictionary<string, Texture2D> tx;
        public static Catalog I { get { if (inst == null) { inst = Resources.Load<Catalog>("Catalog"); inst.Index(); } return inst; } }
        void Index()
        {
            pf = new(); live = new(); tx = new();
            foreach (var p in prefabs) if (p) pf[p.name] = p;
            foreach (var m in materials) if (m) live[m.name] = new Material(m) { name = m.name }; // runtime copies: regions re-tint them
            foreach (var t in textures) if (t) tx[t.name] = t;
        }
        public static Material Mat(string n) { if (I.live.TryGetValue(n, out var m)) return m; Debug.LogError("[EB] no material " + n); return I.live["stone"]; }
        public static Texture2D Tex(string n) => I.tx.TryGetValue(n, out var t) ? t : Texture2D.whiteTexture;
        public static bool Has(string n) => I.pf.ContainsKey(n);
        public static GameObject Prefab(string n) => I.pf.TryGetValue(n, out var p) ? p : null;
        public static GameObject Spawn(string n, Vector3 pos, float yaw = 0, float scale = 1, Transform parent = null)
        {
            var p = Prefab(n); if (p == null) { Debug.LogError("[EB] no prefab " + n); return new GameObject(n); }
            var g = Instantiate(p, pos, Quaternion.Euler(0, yaw, 0), parent); g.name = n; g.transform.localScale = Vector3.one * scale; string bloom = blooms[Mathf.Abs((int)(pos.x * 7.3f + pos.z * 3.1f)) % blooms.Length];
            foreach (var r in g.GetComponentsInChildren<Renderer>()) { var m = r.sharedMaterials; for (int i = 0; i < m.Length; i++) if (m[i] && I.live.TryGetValue(m[i].name == "bloom" ? bloom : m[i].name, out var l)) m[i] = l; r.sharedMaterials = m; }
            return g;
        }
    }
}
