using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace EB
{
    /// Sculpts a region from a handful of authored strokes: flats, paths, ponds, streams, then dresses it.
    public class WorldBuilder
    {
        struct Flat { public Vector2 p; public float r, h, f; public bool bare; }
        class Path { public Vector2[] p; public float w; public int kind; public float[] h; }
        class Water { public Vector2 p; public float r, level, depth, stretch, rot; public Vector2[] line; public float w; public float[] lv; }
        public readonly Transform root; public readonly float size; public readonly System.Random rng; public float hill = 1.5f, wall = 26, wallStart = .74f, seed;
        readonly List<Flat> flats = new(); readonly List<Path> paths = new(); readonly List<Water> waters = new(); readonly List<Vector3> taken = new();
        public Func<float, float, float, float> custom; public Func<float, float, float> dirt; int n; float[] hs; Color[] paint; public Mesh terrain; public Texture2D map;
        public readonly List<GameObject> lights = new(); public Region region;

        public WorldBuilder(string id, float size, int seed) { this.size = size; this.seed = seed * 13.37f; rng = new System.Random(seed); root = new GameObject("Region " + id).transform; }
        public float R(float a, float b) => a + (float)rng.NextDouble() * (b - a);
        // ---- strokes ----
        public void Level(float x, float z, float r, float h, float feather = 8, bool bare = false) => flats.Add(new Flat { p = new(x, z), r = r, h = h, f = feather, bare = bare });
        /// kind 0 cobble, 1 dirt. pts = x,z,h triples (h = NaN keeps the terrain height)
        public void Road(int kind, float w, params float[] p) { var k = new Path { w = w, kind = kind, p = new Vector2[p.Length / 3], h = new float[p.Length / 3] }; for (int i = 0; i < k.p.Length; i++) { k.p[i] = new(p[i * 3], p[i * 3 + 1]); k.h[i] = p[i * 3 + 2]; } Smooth(ref k.p, ref k.h); paths.Add(k); }
        public void Pond(float x, float z, float r, float level, float depth = 1.6f, float stretch = 1, float rot = 0) => waters.Add(new Water { p = new(x, z), r = r, level = level, depth = depth, stretch = stretch, rot = rot });
        public void Stream(float w, float depth, params float[] p) { var k = new Water { w = w, depth = depth, line = new Vector2[p.Length / 3], lv = new float[p.Length / 3] }; for (int i = 0; i < k.line.Length; i++) { k.line[i] = new(p[i * 3], p[i * 3 + 1]); k.lv[i] = p[i * 3 + 2]; } Smooth(ref k.line, ref k.lv); waters.Add(k); }
        static void Smooth(ref Vector2[] p, ref float[] h)
        {
            if (p.Length < 3) return; var o = new List<Vector2>(); var q = new List<float>(); int m = p.Length;
            for (int i = 0; i < m - 1; i++) for (int k = 0; k < 6; k++) { float t = k / 6f; Vector2 a = p[Mathf.Max(0, i - 1)], b = p[i], c = p[i + 1], d = p[Mathf.Min(m - 1, i + 2)]; o.Add(.5f * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t)); q.Add(Mathf.Lerp(h[i], h[i + 1], t * t * (3 - 2 * t))); }
            o.Add(p[m - 1]); q.Add(h[m - 1]); p = o.ToArray(); h = q.ToArray();
        }
        static float SS(float a, float b, float x) { x = Mathf.Clamp01((x - a) / (b - a)); return x * x * (3 - 2 * x); }
        float Noise(float x, float z, float s) => Mathf.PerlinNoise(x * s + seed + 100, z * s + seed * .7f + 100);
        static float Near(Vector2 q, Vector2[] l, out float t) { float best = 1e9f; t = 0; for (int i = 0; i < l.Length - 1; i++) { var a = l[i]; var d = l[i + 1] - a; float k = Mathf.Clamp01(Vector2.Dot(q - a, d) / Mathf.Max(d.sqrMagnitude, 1e-4f)); float e = (a + d * k - q).sqrMagnitude; if (e < best) { best = e; t = i + k; } } return Mathf.Sqrt(best); }
        static float At(float[] h, float t) { int i = Mathf.Min((int)t, h.Length - 1), j = Mathf.Min(i + 1, h.Length - 1); return Mathf.Lerp(h[i], h[j], t - i); }

        float Shape(float x, float z, out Color c)
        {
            var q = new Vector2(x, z); float half = size / 2, d = Mathf.Pow(Mathf.Pow(Mathf.Abs(x) / half, 2.6f) + Mathf.Pow(Mathf.Abs(z) / half, 2.6f), 1 / 2.6f), nn = Noise(x, z, .035f), n2 = Noise(x, z, .11f);
            float h = (nn - .45f) * hill * 2.2f + (n2 - .5f) * hill * .35f; float b = SS(wallStart, 1f, d + (Noise(x, z, .05f) - .5f) * .1f); h += b * wall * (.55f + nn * .8f);
            if (custom != null) h = custom(x, z, h); c = new Color(0, 0, 0, 0); float bare = 0;
            foreach (var f in flats) { float w = SS(f.r + f.f, f.r, (q - f.p).magnitude); h = Mathf.Lerp(h, f.h, w); if (f.bare) bare = Mathf.Max(bare, SS(f.r + 1, f.r - 1.5f, (q - f.p).magnitude)); }
            foreach (var p in paths) { float e = Near(q, p.p, out var t), ph = At(p.h, t); float w = SS(p.w * .5f + 3.5f, p.w * .5f, e); if (!float.IsNaN(ph)) h = Mathf.Lerp(h, ph, w); float k = SS(p.w * .5f + .9f, p.w * .5f - .9f, e); if (p.kind == 0) c.r = Mathf.Max(c.r, k); else c.g = Mathf.Max(c.g, k); }
            float carve = 0, carveTo = 0;
            foreach (var w in waters)
            {
                float e, lv, edge; if (w.line != null) { e = Near(q, w.line, out var t); lv = At(w.lv, t); edge = w.w * .5f; } else { var o = q - w.p; float cs = Mathf.Cos(w.rot * Mathf.Deg2Rad), sn = Mathf.Sin(w.rot * Mathf.Deg2Rad); o = new Vector2(o.x * cs + o.y * sn, (-o.x * sn + o.y * cs) / w.stretch); e = o.magnitude + (n2 - .5f) * 2.2f; lv = w.level; edge = w.r; }
                h = Mathf.Max(h, Mathf.Lerp(h, lv + .2f, SS(edge + 10, edge + 5, e))); float bank = SS(edge + 5, edge + .4f, e); h = Mathf.Lerp(h, Mathf.Clamp(h, lv + .1f, lv + .45f), bank); float inn = SS(edge + .5f, edge * .45f, e); if (inn > carve) { carve = inn; carveTo = lv - w.depth; } c.a = Mathf.Max(c.a, SS(edge + 1.3f, edge - .2f, e)); if (inn > .05f) { c.r *= 1 - inn; c.g = Mathf.Max(c.g, inn); }
            }
            if (carve > 0) h = Mathf.Lerp(h, carveTo, carve);
            if (region != null) foreach (var a in region.arenas) { if (!Floors.TryGetValue(a.foe, out var fl)) continue; bool laid = fl != "earth"; float e = (q - new Vector2(a.x, a.z)).magnitude, r = a.r * .93f + (laid ? 0 : (n2 - .5f) * 5 - 1.5f); float k = SS(r + 1.2f, r - 1.2f, e); if (laid) c.r = Mathf.Max(c.r, k); else c.g = Mathf.Max(c.g, k); }
            if (dirt != null) c.g = Mathf.Max(c.g, dirt(x, z)); c.g = Mathf.Max(c.g, bare * .0f); c.b = 0; if (bare > c.r) c.r = bare; return h;
        }

        /// authored content gets level footing and clear air before anything is scattered
        void Reserve()
        {
            if (region == null) return; float G(float x, float z) => Shape(x, z, out _); foreach (var a in region.arenas) { bool have = false; foreach (var f in flats) if ((f.p - new Vector2(a.x, a.z)).magnitude < 3 && f.r >= a.r * .8f) have = true; if (!have) Level(a.x, a.z, a.r * .95f, G(a.x, a.z), 7); Keep(a.x, a.z, a.r * .92f); } void F(float x, float z, float r, float k) { Level(x, z, r, G(x, z), r); Keep(x, z, k); }
            foreach (var c in region.camps) F(c.x, c.z, 4, 5); foreach (var n in region.npcs) Keep(n.x, n.z, 1.6f); foreach (var l in region.lamps) F(l.x, l.z, 2.2f, 3.4f); foreach (var c in region.chests) Keep(c.x, c.z, 1.7f); foreach (var s in region.spots) Keep(s.x, s.z, 1.8f); foreach (var e in region.exits) { var d = Quaternion.Euler(0, e.yaw, 0) * Vector3.back; for (int i = 0; i < 4; i++) Keep(e.x + d.x * i * 3, e.z + d.z * i * 3, 3); } Keep(region.start.x, region.start.z, 3);
        }
        public void Commit(float step = 1f)
        {
            Reserve();
            n = Mathf.RoundToInt(size / step) + 1; hs = new float[n * n]; paint = new Color[n * n]; var v = new Vector3[n * n]; for (int j = 0; j < n; j++) for (int i = 0; i < n; i++) { float x = -size / 2 + i * step, z = -size / 2 + j * step; int k = j * n + i; hs[k] = Shape(x, z, out paint[k]); v[k] = new(x, hs[k], z); }
            var tr = new int[(n - 1) * (n - 1) * 6]; int q = 0; for (int j = 0; j < n - 1; j++) for (int i = 0; i < n - 1; i++) { int k = j * n + i; tr[q++] = k; tr[q++] = k + n; tr[q++] = k + 1; tr[q++] = k + 1; tr[q++] = k + n; tr[q++] = k + n + 1; }
            terrain = new Mesh { name = "terrain", indexFormat = IndexFormat.UInt32, vertices = v, triangles = tr, colors = paint }; terrain.RecalculateNormals(); terrain.RecalculateBounds();
            var g = new GameObject("Terrain"); g.transform.SetParent(root); g.AddComponent<MeshFilter>().sharedMesh = terrain; g.AddComponent<MeshRenderer>().sharedMaterial = Catalog.Mat("terrain"); g.AddComponent<MeshCollider>().sharedMesh = terrain; g.isStatic = true;
            var nr = terrain.normals; map = new Texture2D(n, n, TextureFormat.RGBAFloat, false, true) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear }; var px = new Color[n * n];
            for (int k = 0; k < px.Length; k++) { var c = paint[k]; float den = (1 - SS(.15f, .5f, c.r)) * (1 - SS(.2f, .55f, c.g)) * (1 - SS(.3f, .8f, c.a)) * SS(.72f, .86f, nr[k].y); px[k] = new Color(hs[k] + 64, den, c.a, 0); }
            map.SetPixels(px); map.Apply(false); Shader.SetGlobalTexture("_EBHeightMap", map); float ts = size / (n - 1) * n; Shader.SetGlobalVector("_EBWorld", new Vector4(-size / 2 - ts / n * .5f, -size / 2 - ts / n * .5f, 1 / ts, 1));
            foreach (var w in waters) WaterMesh(w);
            if (region != null) foreach (var a in region.arenas) if (Floors.TryGetValue(a.foe, out var fl) && fl != "earth") Catalog.Spawn(fl, On(a.x, a.z, -.05f), a.yaw, a.r * .93f / 13.2f, root);
        }
        /// what each guardian's ground is laid with; the shogun's court is laid by hand in its own region
        static readonly Dictionary<string, string> Floors = new() { ["g_yuki"] = "earth", ["g_ren"] = "arena_moon", ["g_warden"] = "arena_ruin", ["g_shadow"] = "arena_ruin", ["g_kurogane"] = "arena_floor", ["g_commander"] = "earth", ["g_behemoth"] = "arena_iron", ["g_ancestor"] = "arena_ruin", ["g_regent"] = "arena_moon", ["g_arbiter"] = "arena_sun", ["g_sovereign"] = "arena_moon" };
        void WaterMesh(Water w)
        {
            var g = new GameObject("Water"); g.transform.SetParent(root); var m = new Mesh(); var v = new List<Vector3>(); var t = new List<int>(); var u = new List<Vector2>();
            if (w.line == null) { v.Add(new(w.p.x, w.level, w.p.y)); u.Add(Vector2.zero); for (int i = 0; i <= 40; i++) { float a = i / 40f * Mathf.PI * 2; var o = Quaternion.Euler(0, -w.rot, 0) * new Vector3(Mathf.Cos(a) * (w.r + 4.5f), 0, Mathf.Sin(a) * (w.r + 4.5f) * w.stretch); v.Add(v[0] + o); u.Add(new(o.x, o.z)); if (i > 0) { t.Add(0); t.Add(i + 1); t.Add(i); } } }
            else for (int i = 0; i < w.line.Length; i++) { var d = (w.line[Mathf.Min(i + 1, w.line.Length - 1)] - w.line[Mathf.Max(0, i - 1)]).normalized; var s = new Vector2(-d.y, d.x) * (w.w * .5f + 2.2f); var p = w.line[i]; v.Add(new(p.x - s.x, w.lv[i], p.y - s.y)); v.Add(new(p.x + s.x, w.lv[i], p.y + s.y)); u.Add(new(0, i)); u.Add(new(1, i)); if (i > 0) { int k = i * 2; t.AddRange(new[] { k - 2, k - 1, k, k, k - 1, k + 1 }); } }
            m.SetVertices(v); m.SetTriangles(t, 0); m.SetUVs(0, u); m.RecalculateNormals(); g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = Catalog.Mat("water"); r.shadowCastingMode = ShadowCastingMode.Off;
        }
        /// falling curtain of water from top to bottom with mist at its foot
        public void Waterfall(Vector3 top, Vector3 dir, float width, float drop)
        {
            dir = dir.normalized; var s = Vector3.Cross(Vector3.up, dir); var g = new GameObject("Waterfall"); g.transform.SetParent(root); var v = new List<Vector3>(); var u = new List<Vector2>(); var t = new List<int>(); const int k = 14;
            for (int i = 0; i <= k; i++) { float f = i / (float)k; float y = i < 3 ? 0 : -drop * Mathf.Pow((i - 2f) / (k - 2f), 1.35f); float o = -2.5f + 2.5f * Mathf.Min(1, i / 3f) + 1.9f * Mathf.Sqrt(Mathf.Max(0, (i - 2f) / (k - 2f))); for (int j = 0; j <= 6; j++) { float q = j / 6f * 2 - 1; v.Add(top + dir * (o + .5f * (1 - q * q)) + s * q * width * .5f * (1 + f * .15f) + Vector3.up * y); u.Add(new(j / 6f, f * drop)); if (i > 0 && j > 0) { int a = i * 7 + j; t.AddRange(new[] { a - 8, a - 1, a - 7, a - 7, a - 1, a }); } } }
            var m = new Mesh(); m.SetVertices(v); m.SetUVs(0, u); m.SetTriangles(t, 0); m.RecalculateNormals(); g.AddComponent<MeshFilter>().sharedMesh = m; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = Catalog.Mat("waterfall"); r.shadowCastingMode = ShadowCastingMode.Off; Ambient.Mist(root, top + dir * 2.6f + Vector3.down * drop, width);
        }

        public float H(float x, float z) { float s = size / (n - 1), a = Mathf.Clamp((x + size / 2) / s, 0, n - 1.001f), b = Mathf.Clamp((z + size / 2) / s, 0, n - 1.001f); int i = (int)a, j = (int)b; a -= i; b -= j; return Mathf.Lerp(Mathf.Lerp(hs[j * n + i], hs[j * n + i + 1], a), Mathf.Lerp(hs[(j + 1) * n + i], hs[(j + 1) * n + i + 1], a), b); }
        public Color Paint(float x, float z) { int i = Mathf.Clamp(Mathf.RoundToInt((x / size + .5f) * (n - 1)), 0, n - 1), j = Mathf.Clamp(Mathf.RoundToInt((z / size + .5f) * (n - 1)), 0, n - 1); return paint[j * n + i]; }
        public float Slope(float x, float z) { float e = 1.2f; return new Vector2(H(x + e, z) - H(x - e, z), H(x, z + e) - H(x, z - e)).magnitude / (2 * e); }
        public Vector3 On(float x, float z, float up = 0) => new(x, H(x, z) + up, z);
        public void Keep(float x, float z, float r) => taken.Add(new(x, z, r));
        public bool Free(float x, float z, float r) { foreach (var t in taken) { float dx = t.x - x, dz = t.y - z, s = t.z + r; if (dx * dx + dz * dz < s * s) return false; } return true; }

        public GameObject Put(string id, float x, float z, float yaw = 0, float scale = 1, float up = 0, float keep = -1) { var g = Catalog.Spawn(id, On(x, z, up), yaw, scale, root); if (keep < 0) { var b = Catalog.Prefab(id).GetComponentInChildren<MeshFilter>().sharedMesh.bounds.size; keep = Mathf.Max(b.x, b.z) * .5f * scale; } if (keep > 0) Keep(x, z, keep); return g; }
        public void Put(string id, params float[] xzys) { for (int i = 0; i + 3 < xzys.Length; i += 4) Put(id, xzys[i], xzys[i + 1], xzys[i + 2], xzys[i + 3]); }
        public void Scatter(string[] ids, int count, float gap, float s0, float s1, Func<float, float, bool> ok = null, float maxSlope = .5f, float rMax = .8f, float path = .12f, float sink = .05f)
        {
            float half = size / 2 * rMax; int made = 0; for (int k = 0; k < count * 14 && made < count; k++) { float x = R(-half, half), z = R(-half, half); if (ok != null && !ok(x, z)) continue; var c = Paint(x, z); if (c.r > path || c.g > path + .25f || c.a > .05f || Slope(x, z) > maxSlope || !Free(x, z, gap)) continue; float s = R(s0, s1); Catalog.Spawn(ids[rng.Next(ids.Length)], On(x, z, -sink * s), R(0, 360), s, root); Keep(x, z, gap); made++; }
        }
        /// dense tree line climbing the valley walls
        public void Forest(string[] ids, int count, float from = .7f, float to = .98f, float gap = 2.6f, float s0 = .9f, float s1 = 1.7f, Func<float, float, bool> ok = null)
        {
            int made = 0; for (int k = 0; k < count * 10 && made < count; k++) { float a = R(0, Mathf.PI * 2), r = R(from, to) * size / 2 * 1.06f, x = Mathf.Cos(a) * r, z = Mathf.Sin(a) * r; float m = Mathf.Pow(Mathf.Pow(Mathf.Abs(Mathf.Cos(a)), 2.6f) + Mathf.Pow(Mathf.Abs(Mathf.Sin(a)), 2.6f), -1 / 2.6f); x *= m; z *= m; if (Mathf.Abs(x) > size / 2 - 1 || Mathf.Abs(z) > size / 2 - 1 || (ok != null && !ok(x, z)) || !Free(x, z, gap)) continue; var c = Paint(x, z); if (c.r > .1f || c.g > .3f || c.a > .1f) continue; Catalog.Spawn(ids[rng.Next(ids.Length)], On(x, z, -.4f), R(0, 360), R(s0, s1), root); Keep(x, z, gap); made++; }
        }
        public Light Glow(Vector3 p, string hex, float range = 7, float power = 2.2f, bool flicker = true) { var g = new GameObject("Glow"); g.transform.SetParent(root); g.transform.position = p; var l = g.AddComponent<Light>(); l.type = LightType.Point; l.color = Atmosphere.Hex(hex); l.range = range; l.intensity = power; l.shadows = LightShadows.None; if (flicker) g.AddComponent<Flicker>(); lights.Add(g); return l; }
        /// lamps belong at the edge of a fighting ground, never inside it
        void Clear(ref float x, ref float z) { if (region != null) foreach (var a in region.arenas) { var o = new Vector2(x - a.x, z - a.z); if (o.magnitude < a.r * 1.04f) { o = (o.magnitude < .1f ? Vector2.right : o.normalized) * a.r * 1.04f; x = a.x + o.x; z = a.z + o.y; } } }
        public void Lantern(float x, float z, float yaw = 0, string hex = "ffb050") { Clear(ref x, ref z); Put("lantern_post", x, z, yaw, 1, 0, .5f); Glow(On(x, z) + Quaternion.Euler(0, yaw, 0) * new Vector3(-.62f, 2.1f, 0), hex); }
        public void BoxLantern(float x, float z, float yaw = 0, string hex = "ffb050") { Clear(ref x, ref z); Put("box_lantern", x, z, yaw, 1, -.05f, .6f); Glow(On(x, z, 1.1f), hex, 7, 2.4f); }
        /// walks a laid road (by order of laying) from one share of its length to another, calling back with place, heading and slope every so many metres
        public void Along(int road, float from, float to, float step, Action<Vector3, float, float> f)
        {
            var k = paths[road]; float len = 0, d = 0; for (int i = 1; i < k.p.Length; i++) len += (k.p[i] - k.p[i - 1]).magnitude; float next = from * len;
            for (int i = 1; i < k.p.Length; i++) { var a = k.p[i - 1]; var b = k.p[i]; float s = (b - a).magnitude; while (s > 0 && next <= d + s && next <= to * len) { var q = Vector2.Lerp(a, b, (next - d) / s); var v = (b - a) / s; float up = (H(q.x + v.x, q.y + v.y) - H(q.x - v.x, q.y - v.y)) * .5f; f(On(q.x, q.y), Mathf.Atan2(v.x, v.y) * Mathf.Rad2Deg, Mathf.Atan(up) * Mathf.Rad2Deg); next += step; } d += s; }
        }
        /// broad stone treads up a sloping road
        public void Steps(int road, float from, float to, float scale = 1) => Along(road, from, to, 1.35f, (p, yaw, up) => { var g = Put("step_slab", p.x, p.z, yaw + R(-7, 7) + (R(0, 1) > .5f ? 180 : 0), scale * R(.92f, 1.08f), .05f, 0); });
        /// rope-bound rail down one side of a road, following its slope
        public void Rail(int road, float from, float to, float side) => Along(road, from, to, 3.15f, (p, yaw, up) => { var r = Quaternion.Euler(0, yaw, 0); var o = r * Vector3.right * side; var g = Put("rope_rail", p.x + o.x, p.z + o.z, 0, 1, 0, 0); g.transform.rotation = r * Quaternion.Euler(-up, 0, 0) * Quaternion.Euler(0, 90, 0); });
        /// a roofed gate across a laid road
        public void GateOn(int road, float at, float scale = 1.2f) => Along(road, at, at + .03f, 9999, (p, yaw, up) => Put("gate_roofed", p.x, p.z, yaw, scale, 0, 0));
        /// box lanterns down a road, on alternating sides
        public void Lamps(int road, float from, float to, float step, float side, string hex = "ffb050") { int i = 0; Along(road, from, to, step, (p, yaw, up) => { var o = Quaternion.Euler(0, yaw, 0) * Vector3.right * side * (i++ % 2 == 0 ? 1 : -1); BoxLantern(p.x + o.x, p.z + o.z, yaw, hex); }); }
        /// the same prop on both sides of a road, facing it; braziers are lit
        public void Pairs(string id, int road, float from, float to, float step, float side, float scale = 1, string fire = null) => Along(road, from, to, step, (p, yaw, up) => { foreach (var s in new[] { -1f, 1 }) { var o = Quaternion.Euler(0, yaw, 0) * Vector3.right * side * s; float x = p.x + o.x, z = p.z + o.z; Clear(ref x, ref z); Put(id, x, z, id.StartsWith("banner") ? yaw + 180 : yaw - 90 * s, scale, 0, .8f); if (fire != null) Glow(On(x, z, 1.9f), fire, 11, 3); } });
        public void StoneLantern(float x, float z, float yaw = 0, string hex = "ffb050") { Clear(ref x, ref z); Put("stone_lantern", x, z, yaw, 1, 0, .5f); Glow(On(x, z, 1.4f), hex, 5, 1.8f); }
        public void Finish() { foreach (Transform t in root) if (t.childCount == 0 || t.GetComponentInChildren<MeshRenderer>()) foreach (var r in t.GetComponentsInChildren<MeshRenderer>()) { var b = r.bounds.size; r.gameObject.layer = Mathf.Max(b.x, b.y, b.z) < 2.6f ? 8 : 9; } root.gameObject.AddComponent<GrassField>(); }
    }
    public class Flicker : MonoBehaviour { Light l; float b, s; void Start() { l = GetComponent<Light>(); b = l.intensity; s = UnityEngine.Random.value * 99; } void Update() => l.intensity = b * (.82f + .28f * Mathf.PerlinNoise(s, Time.time * 2.6f)); }
}
