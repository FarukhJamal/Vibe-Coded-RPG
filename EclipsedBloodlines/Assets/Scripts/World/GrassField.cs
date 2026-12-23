using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
namespace EB
{
    /// Draws instanced patches of blades around the camera; all planting happens in EB/Grass.
    public class GrassField : MonoBehaviour
    {
        const float Cell = 5; public static float Density = 1; Mesh near, mid, far; Material mat; readonly List<Matrix4x4> a = new(), b = new(), c = new(); readonly Plane[] pl = new Plane[6];
        static Mesh Patch(int blades, int seg, float widen, int seed)
        {
            var r = new System.Random(seed); var v = new List<Vector3>(); var u = new List<Vector2>(); var k = new List<Vector2>(); var t = new List<int>(); int g = Mathf.CeilToInt(Mathf.Sqrt(blades));
            for (int i = 0; i < g; i++) for (int j = 0; j < g; j++)
                { var p = new Vector3((i + (float)r.NextDouble()) / g * Cell, 0, (j + (float)r.NextDouble()) / g * Cell); var q = new Vector2((float)r.NextDouble() * 6.283f, (float)r.NextDouble()); int s = v.Count; for (int e = 0; e < seg; e++) { float y = e / (float)seg; v.Add(p); v.Add(p); u.Add(new(-widen, y)); u.Add(new(widen, y)); k.Add(q); k.Add(q); } v.Add(p); u.Add(new(0, 1)); k.Add(q); for (int e = 0; e < seg - 1; e++) { int o = s + e * 2; t.AddRange(new[] { o, o + 2, o + 1, o + 1, o + 2, o + 3 }); } int l = s + (seg - 1) * 2; t.AddRange(new[] { l, l + 2, l + 1 }); }
            var m = new Mesh { indexFormat = IndexFormat.UInt32 }; m.SetVertices(v); m.SetUVs(0, u); m.SetUVs(1, k); m.SetTriangles(t, 0); m.bounds = new Bounds(new Vector3(Cell / 2, 0, Cell / 2), new Vector3(Cell + 2, 200, Cell + 2)); return m;
        }
        void Start() { mat = Catalog.Mat("grassfield"); near = Patch((int)(1500 * Density), 3, 1, 1); mid = Patch((int)(700 * Density), 2, 1.35f, 2); far = Patch((int)(260 * Density), 1, 2.1f, 3); }
        void LateUpdate() { var cam = Camera.main; if (cam) Draw(cam); }
        public void Draw(Camera cam)
        {
            if (near == null) Start(); a.Clear(); b.Clear(); c.Clear(); var o = cam.transform.position; GeometryUtility.CalculateFrustumPlanes(cam, pl); int R = 13, cx = Mathf.FloorToInt(o.x / Cell), cz = Mathf.FloorToInt(o.z / Cell);
            for (int i = -R; i <= R; i++) for (int j = -R; j <= R; j++)
                { var p = new Vector3((cx + i) * Cell, 0, (cz + j) * Cell); float d = new Vector2(p.x + Cell / 2 - o.x, p.z + Cell / 2 - o.z).magnitude; if (d > 64 || !GeometryUtility.TestPlanesAABB(pl, new Bounds(p + new Vector3(Cell / 2, 10, Cell / 2), new Vector3(Cell + 1, 60, Cell + 1)))) continue; (d < 16 ? a : d < 34 ? b : c).Add(Matrix4x4.Translate(p)); }
            var rp = new RenderParams(mat) { worldBounds = new Bounds(o, Vector3.one * 300), shadowCastingMode = ShadowCastingMode.Off, receiveShadows = true, camera = cam }; if (a.Count > 0) Graphics.RenderMeshInstanced(rp, near, 0, a); if (b.Count > 0) Graphics.RenderMeshInstanced(rp, mid, 0, b); if (c.Count > 0) Graphics.RenderMeshInstanced(rp, far, 0, c);
        }
    }
}
