using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
namespace EB
{
    /// All combat visuals: shared particle emitters plus short-lived meshes.
    public class Fx : MonoBehaviour
    {
        public static Fx I; public static Func<float, float, float> Ground = (x, z) => 0; readonly Dictionary<int, ParticleSystem> ps = new(); static Mesh quad, disc, tube, arc;
        public const int Dot = 0, Petal = 1, Star = 3, Smoke = 4, Flame = 9; void Awake() { I = this; Meshes(); }
        public static Color C(string h, float k = 1, float a = 1) { var c = Atmosphere.Hex(h, k); c.a = a; return c; }
        static void Meshes()
        {
            quad = new Mesh { vertices = new[] { new Vector3(-1, 0, -1), new Vector3(1, 0, -1), new Vector3(-1, 0, 1), new Vector3(1, 0, 1) }, uv = new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(0, 1), new Vector2(1, 1) }, colors = new[] { Color.white, Color.white, Color.white, Color.white }, triangles = new[] { 0, 2, 1, 1, 2, 3 } };
            var v = new List<Vector3>(); var u = new List<Vector2>(); var t = new List<int>(); var c = new List<Color>(); for (int k = 0; k < 3; k++) { float a = k * Mathf.PI / 3; var d = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); int o = v.Count; v.Add(-d); v.Add(d); v.Add(-d + Vector3.up); v.Add(d + Vector3.up); u.Add(new(0, 0)); u.Add(new(1, 0)); u.Add(new(0, 1)); u.Add(new(1, 1)); for (int i = 0; i < 4; i++) c.Add(Color.white); t.AddRange(new[] { o, o + 2, o + 1, o + 1, o + 2, o + 3 }); } tube = new Mesh(); tube.SetVertices(v); tube.SetUVs(0, u); tube.SetColors(c); tube.SetTriangles(t, 0);
        }
        ParticleSystem Sys(int shape, bool add)
        {
            int k = shape * 2 + (add ? 1 : 0); if (ps.TryGetValue(k, out var p) && p) return p; var g = new GameObject("fx" + k); g.transform.SetParent(transform); p = g.AddComponent<ParticleSystem>(); p.Stop(); var m = p.main; m.loop = false; m.playOnAwake = false; m.maxParticles = 1600; m.simulationSpace = ParticleSystemSimulationSpace.World; m.startSpeed = 0; var e = p.emission; e.enabled = false; var s = p.shape; s.enabled = false; var co = p.colorOverLifetime; co.enabled = true; var gr = new Gradient(); gr.SetKeys(new[] { new GradientColorKey(Color.white, 0), new GradientColorKey(Color.white, 1) }, new[] { new GradientAlphaKey(1, 0), new GradientAlphaKey(.85f, .45f), new GradientAlphaKey(0, 1) }); co.color = gr;
            var sz = p.sizeOverLifetime; sz.enabled = true; sz.size = new ParticleSystem.MinMaxCurve(1, shape == Smoke ? AnimationCurve.EaseInOut(0, .45f, 1, 1.5f) : AnimationCurve.EaseInOut(0, 1, 1, .25f)); var lim = p.limitVelocityOverLifetime; lim.enabled = true; lim.dampen = .09f; lim.limit = .5f; var r = g.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = Ambient.Mat(shape, add, add ? Color.white * 2.4f : Color.white, .25f); r.shadowCastingMode = ShadowCastingMode.Off; if (shape == Star || shape == Dot) { } ps[k] = p; return p;
        }
        public static void Burst(Vector3 p, Color c, int n, float speed = 5, float size = .16f, int shape = 0, float life = .5f, Vector3? dir = null, float spread = 1, float rise = 0, bool add = true, float box = .1f)
        {
            if (!I) return; var s = I.Sys(shape, add); var e = new ParticleSystem.EmitParams(); for (int i = 0; i < n; i++) { var d = UnityEngine.Random.onUnitSphere * spread; if (dir.HasValue) d = (d * .8f + dir.Value * 1.2f); e.position = p + UnityEngine.Random.insideUnitSphere * box; e.velocity = d * speed * UnityEngine.Random.Range(.35f, 1.15f) + Vector3.up * rise; e.startSize = size * UnityEngine.Random.Range(.55f, 1.35f); e.startLifetime = life * UnityEngine.Random.Range(.6f, 1.25f); e.startColor = c; e.rotation = UnityEngine.Random.Range(0, 360); s.Emit(e, 1); }
        }
        // ---- one-shot meshes -----------------------------------------------------------------
        static (Transform t, Material m) Spawn(Mesh me, int shape, Color c, bool add = true, float soft = .3f) { var g = new GameObject("fxm"); g.transform.SetParent(I.transform); g.AddComponent<MeshFilter>().sharedMesh = me; var r = g.AddComponent<MeshRenderer>(); var m = Ambient.Mat(shape, add, c, soft); r.sharedMaterial = m; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; return (g.transform, m); }
        static void Life(Transform t, Material m, float time, Action<float> f, bool ownMesh = false) => I.StartCoroutine(Go(t, m, time, f, ownMesh));
        static IEnumerator Go(Transform t, Material m, float time, Action<float> f, bool own) { for (float k = 0; k < 1 && t; k += Time.deltaTime / time) { f(k); yield return null; } if (t) { if (own) Destroy(t.GetComponent<MeshFilter>().sharedMesh); Destroy(t.gameObject); } Destroy(m); }
        static float Out(float k) => 1 - (1 - k) * (1 - k) * (1 - k);
        public static void Ring(Vector3 p, Color c, float r, float time = .45f, float power = 2.2f) { if (!I) return; var (t, m) = Spawn(quad, 2, c * power, true, 0); t.position = p + Vector3.up * .12f; Life(t, m, time, k => { t.localScale = Vector3.one * Mathf.Lerp(r * .15f, r, Out(k)); var q = c * power; q.a = (1 - k) * (1 - k); m.SetColor("_Tint", q); }); }
        public static void Glyph(Vector3 p, Color c, float r, float time) { var (t, m) = Spawn(quad, 6, c, true, 0); t.position = p + Vector3.up * .08f; Life(t, m, time, k => { t.localScale = Vector3.one * r * Mathf.Min(1, k * 6); var q = c * 1.6f; q.a = Mathf.Min(1, (1 - k) * 3) * .8f; m.SetColor("_Tint", q); }); }
        public static void Slash(Vector3 p, Quaternion rot, float r, float deg, Color c, float time = .24f, float width = .34f)
        {
            if (!I) return; const int n = 22; var v = new Vector3[n * 2]; var u = new Vector2[n * 2]; var co = new Color[n * 2]; var tr = new int[(n - 1) * 6]; for (int i = 0; i < n; i++) { float k = i / (n - 1f), a = (k - .5f) * deg * Mathf.Deg2Rad; var d = new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a)); float w = width * Mathf.Sin(Mathf.Clamp01(k * 1.05f) * Mathf.PI * .9f + .1f); v[i * 2] = d * r; v[i * 2 + 1] = d * r * (1 - w); u[i * 2] = new(k, 0); u[i * 2 + 1] = new(k, 1); co[i * 2] = co[i * 2 + 1] = Color.white; if (i > 0) { int q = (i - 1) * 6, s = i * 2; tr[q] = s - 2; tr[q + 1] = s - 1; tr[q + 2] = s; tr[q + 3] = s; tr[q + 4] = s - 1; tr[q + 5] = s + 1; } }
            var me = new Mesh { vertices = v, uv = u, colors = co, triangles = tr }; var (t, m) = Spawn(me, 5, c * 2, true, .15f); t.position = p; t.rotation = rot; Life(t, m, time, k => { t.localScale = Vector3.one * Mathf.Lerp(.86f, 1.12f, Out(k)); var q = c * 2.2f; q.a = 1 - k * k; m.SetColor("_Tint", q); }, true);
        }
        public static void Pillar(Vector3 p, Color c, float r, float h, float time = .7f) { if (!I) return; var (t, m) = Spawn(tube, 7, c * 1.5f); t.position = p; Life(t, m, time, k => { float w = Mathf.Sin(Mathf.Min(1, k * 1.4f + .15f) * Mathf.PI); t.localScale = new Vector3(r * (.3f + .8f * w), h, r * (.3f + .8f * w)); var q = c * 1.5f; q.a = w * .75f; m.SetColor("_Tint", q); }); }
        public static void Beam(Vector3 a, Vector3 b, Color c, float w, float time = .5f) { if (!I) return; var (t, m) = Spawn(tube, 7, c * 3); t.position = a; t.rotation = Quaternion.FromToRotation(Vector3.up, b - a); float l = (b - a).magnitude * 1.5f; Life(t, m, time, k => { float s = Mathf.Sin(Mathf.Min(1, k * 1.2f + .2f) * Mathf.PI); t.localScale = new Vector3(w * s, l, w * s); var q = c * 3; q.a = s; m.SetColor("_Tint", q); }); }
        public static void Glow(Vector3 p, Color c, float range, float power, float time) { if (!I) return; var g = new GameObject("fxl"); g.transform.SetParent(I.transform); g.transform.position = p; var l = g.AddComponent<Light>(); l.type = LightType.Point; l.color = c; l.range = range; l.intensity = power; I.StartCoroutine(Fade(l, power, time)); }
        static IEnumerator Fade(Light l, float p, float t) { for (float k = 0; k < 1 && l; k += Time.deltaTime / t) { l.intensity = p * (1 - k); yield return null; } if (l) Destroy(l.gameObject); }
        /// Ground warning that follows the terrain. deg 360 = circle; width > 0 = lane of that half-width.
        public static Transform Warn(Vector3 p, Vector3 dir, float r, float deg, float time, float width = 0, bool friendly = false, Color? tint = null)
        {
            if (!I) return null; const int nr = 10; int na = width > 0 ? 6 : Mathf.Max(8, (int)(deg / 9)); var v = new List<Vector3>(); var u = new List<Vector2>(); var c = new List<Color>(); var t = new List<int>(); dir.y = 0; var rot = dir.sqrMagnitude > .01f ? Quaternion.LookRotation(dir) : Quaternion.identity;
            for (int i = 0; i <= nr; i++) for (int j = 0; j <= na; j++) { float f = i / (float)nr, g = j / (float)na; Vector3 o; if (width > 0) o = new Vector3((g * 2 - 1) * width, 0, f * r); else { float a = (g - .5f) * deg * Mathf.Deg2Rad; o = new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a)) * r * f; } o = p + rot * o; float gy = Ground(o.x, o.z); if (Mathf.Abs(gy - p.y) > 2.5f) gy = p.y; o.y = gy + .09f; v.Add(o); u.Add(new(f, deg >= 359 ? .5f : g)); c.Add(Color.white); if (i > 0 && j > 0) { int k = i * (na + 1) + j; t.AddRange(new[] { k - na - 2, k - 1, k - na - 1, k - na - 1, k - 1, k }); } }
            var me = new Mesh(); me.SetVertices(v); me.SetUVs(0, u); me.SetColors(c); me.SetTriangles(t, 0); var col = tint ?? (friendly ? new Color(.4f, .8f, 1.3f) : new Color(1.7f, .22f, .16f)); var (tr, m) = Spawn(me, 8, col, true, 0); Life(tr, m, time + .12f, k => { m.SetFloat("_Fill", Mathf.Clamp01(k * (time + .12f) / time)); var q = col; q.a = Mathf.Min(1, k * 9) * (k > .93f ? 1.8f : .8f); m.SetColor("_Tint", q); }, true); return tr;
        }
        public static GameObject Orb(Transform parent, Color c, float size, int shape = 0) { var g = new GameObject("orb"); g.transform.SetParent(parent, false); g.AddComponent<MeshFilter>().sharedMesh = Billboard(); var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = Ambient.Mat(shape, true, c * 3.2f, .1f); r.shadowCastingMode = ShadowCastingMode.Off; g.AddComponent<FaceCamera>(); g.transform.localScale = Vector3.one * size; return g; }
        static Mesh bb; static Mesh Billboard() { if (bb) return bb; bb = new Mesh { vertices = new[] { new Vector3(-1, -1, 0), new Vector3(1, -1, 0), new Vector3(-1, 1, 0), new Vector3(1, 1, 0) }, uv = quad.uv, colors = quad.colors, triangles = quad.triangles }; return bb; }
        public static void Hit(Vector3 p, Vector3 dir, Color c, bool heavy, bool crit)
        {
            Burst(p, Color.Lerp(c, Color.white, .4f), heavy ? 16 : 9, heavy ? 9 : 6.5f, heavy ? .13f : .1f, Star, .32f, dir, .9f); Burst(p, Color.Lerp(c, new Color(1, .75f, .45f), .4f), heavy ? 12 : 6, 5, .07f, Dot, .5f, dir, 1, 1.5f); var (t, m) = Spawn(Billboard(), Star, Color.white * 3, true, 0); t.position = p; t.gameObject.AddComponent<FaceCamera>().spin = UnityEngine.Random.Range(0, 90); float s = crit ? 1.5f : heavy ? 1.15f : .75f; Life(t, m, .13f, k => { t.localScale = Vector3.one * s * (1.1f - k * .8f); var q = Color.Lerp(Color.white, c, k) * 3; q.a = 1 - k; m.SetColor("_Tint", q); }); if (crit) Ring(p - Vector3.up * .8f, c, 1.8f, .3f);
        }
        static Mesh cone; /// a root that breaks the ground, stands a moment, and sinks
        public static void Thorn(Vector3 p, Color c, float h) { if (!I) return; if (!cone) { const int n = 7; var v = new List<Vector3>(); var t = new List<int>(); for (int k = 0; k < n; k++) { float a = k * 6.283f / n, b = (k + 1) * 6.283f / n; int o = v.Count; v.Add(new(Mathf.Cos(a) * .28f, 0, Mathf.Sin(a) * .28f)); v.Add(new(.22f, 1, .1f)); v.Add(new(Mathf.Cos(b) * .28f, 0, Mathf.Sin(b) * .28f)); t.AddRange(new[] { o, o + 1, o + 2 }); } cone = new Mesh { name = "thorn", vertices = v.ToArray(), triangles = t.ToArray(), colors = Enumerable.Repeat(Color.white, v.Count).ToArray() }; cone.RecalculateNormals(); } for (int q = 0; q < 2; q++) I.StartCoroutine(I.Root(p + Quaternion.Euler(0, UnityEngine.Random.Range(0, 360), 0) * Vector3.forward * .4f * q, c, h * UnityEngine.Random.Range(.8f, 1.25f))); Dust(p, 3, .6f); }
        System.Collections.IEnumerator Root(Vector3 p, Color c, float h) { var g = new GameObject("root"); g.transform.SetParent(transform); g.transform.rotation = Quaternion.Euler(UnityEngine.Random.Range(-16, 16), UnityEngine.Random.Range(0, 360), UnityEngine.Random.Range(-16, 16)); g.AddComponent<MeshFilter>().sharedMesh = cone; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = Catalog.Mat("stone"); var b = new MaterialPropertyBlock(); b.SetColor("_Tint", c); r.SetPropertyBlock(b); for (float t = 0; t < 1.1f; t += Time.deltaTime) { float k = t < .1f ? t / .1f : t > .75f ? 1 - (t - .75f) / .35f : 1; g.transform.position = p + Vector3.down * (1 - k) * h; g.transform.localScale = new Vector3(1, h, 1); yield return null; } Destroy(g); }
        public static void Dust(Vector3 p, int n = 5, float s = .5f) => Burst(p, new Color(.75f, .72f, .62f, .4f), n, 1.4f, s, Smoke, .6f, Vector3.up * .3f, 1, .3f, false, .2f);
        public static void Clear() { if (!I) return; I.StopAllCoroutines(); foreach (Transform t in I.transform) if (!t.GetComponent<ParticleSystem>()) Destroy(t.gameObject); }
    }
    public class FaceCamera : MonoBehaviour { public float spin; void LateUpdate() { var c = Camera.main; if (c) transform.rotation = Quaternion.LookRotation(transform.position - c.transform.position, c.transform.up) * Quaternion.Euler(0, 0, spin); } }
    /// ribbon that follows a blade between hilt and tip while active
    public class WeaponTrail : MonoBehaviour
    {
        public Transform hilt, tip; public bool on; public Color color = Color.white; readonly List<(Vector3 a, Vector3 b, float t)> pts = new(); Mesh m; Material mat; const float Life = .16f;
        void Start() { m = new Mesh(); m.MarkDynamic(); var g = new GameObject("trail"); g.transform.SetParent(Fx.I.transform); g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); mat = Ambient.Mat(5, true, color * 2, .05f); r.sharedMaterial = mat; r.shadowCastingMode = ShadowCastingMode.Off; go = g; }
        GameObject go; void OnDestroy() { if (go) Destroy(go); if (m) Destroy(m); if (mat) Destroy(mat); }
        void LateUpdate()
        {
            if (!m) return; float now = Time.time; if (on && hilt && tip) pts.Add((tip.position, hilt.position, now)); pts.RemoveAll(p => now - p.t > Life); m.Clear(); if (pts.Count < 3) return; mat.SetColor("_Tint", color * 2.1f); var P = new List<(Vector3 a, Vector3 b, float t)>(); for (int i = 0; i < pts.Count - 1; i++) { var p0 = pts[Mathf.Max(0, i - 1)]; var p1 = pts[i]; var p2 = pts[i + 1]; var p3 = pts[Mathf.Min(pts.Count - 1, i + 2)]; for (int k = 0; k < 4; k++) { float t = k / 4f; P.Add((Cat(p0.a, p1.a, p2.a, p3.a, t), Cat(p0.b, p1.b, p2.b, p3.b, t), Mathf.Lerp(p1.t, p2.t, t))); } } P.Add(pts[^1]);
            int n = P.Count; var v = new Vector3[n * 2]; var u = new Vector2[n * 2]; var c = new Color[n * 2]; var tr = new int[(n - 1) * 6]; for (int i = 0; i < n; i++) { float k = i / (n - 1f); v[i * 2] = P[i].a; v[i * 2 + 1] = P[i].b; u[i * 2] = new(.3f + k * .6f, .02f); u[i * 2 + 1] = new(.3f + k * .6f, 1); c[i * 2] = c[i * 2 + 1] = new Color(1, 1, 1, k * k); if (i > 0) { int q = (i - 1) * 6, s = i * 2; tr[q] = s - 2; tr[q + 1] = s - 1; tr[q + 2] = s; tr[q + 3] = s; tr[q + 4] = s - 1; tr[q + 5] = s + 1; } } m.vertices = v; m.uv = u; m.colors = c; m.triangles = tr; m.RecalculateBounds();
        }
        static Vector3 Cat(Vector3 a, Vector3 b, Vector3 c, Vector3 d, float t) => .5f * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
    }
    /// Hit-stop, slow motion and pause share one clock.
    public class Clock : MonoBehaviour
    {
        static float stop, slow, slowScale = 1; public static bool Paused; public static float Test = 1; public static void Stop(float t) => stop = Mathf.Max(stop, t); public static void Slow(float t, float s) { slow = t; slowScale = s; }
        void Update() { float dt = Mathf.Min(.05f, Time.unscaledDeltaTime); stop -= dt; slow -= dt; Time.timeScale = Paused ? 0 : (stop > 0 ? .04f : slow > 0 ? slowScale : 1) * Test; }
        void OnDestroy() => Time.timeScale = 1;
    }
}
