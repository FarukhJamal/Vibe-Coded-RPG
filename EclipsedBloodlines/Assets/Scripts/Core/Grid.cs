using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace EB
{
    /// Walkable grid over a region: used by the reachability check and by the campaign bot, never by the game itself.
    public class Grid
    {
        public const float C = 1f; public readonly int n; readonly float half; public readonly float[] y; public readonly bool[] ok; readonly WorldBuilder w;
        public Grid(WorldBuilder w)
        {
            this.w = w; half = w.size * .5f - 5; n = Mathf.CeilToInt(half * 2 / C); y = new float[n * n]; ok = new bool[n * n]; Physics.SyncTransforms(); const int M = 1 << 9; var buf = new Collider[8]; for (int j = 0; j < n; j++) for (int i = 0; i < n; i++)
            {
                var p = At(i, j); float g = w.H(p.x, p.z), top = g; if (Physics.Raycast(new Vector3(p.x, g + 2.6f, p.z), Vector3.down, out var h, 3, M, QueryTriggerInteraction.Ignore) && h.point.y > g && h.normal.y > .62f) top = h.point.y; y[j * n + i] = top; int k = Physics.OverlapCapsuleNonAlloc(new Vector3(p.x, top + .85f, p.z), new Vector3(p.x, top + 1.45f, p.z), .32f, buf, M, QueryTriggerInteraction.Ignore); bool hit = false; for (int q = 0; q < k; q++) if (buf[q].GetComponentInParent<CharacterRig>() == null && !buf[q].name.StartsWith("npc ")) hit = true; ok[j * n + i] = !hit;
            }
        }
        public Vector3 At(int i, int j) => new(-half + (i + .5f) * C, 0, -half + (j + .5f) * C); public Vector3 Pos(int k) { var p = At(k % n, k / n); p.y = y[k]; return p; }
        public int Cell(Vector3 p) => Mathf.Clamp((int)((p.z + half) / C), 0, n - 1) * n + Mathf.Clamp((int)((p.x + half) / C), 0, n - 1);
        bool Step(int a, int b, bool diag) { float d = y[b] - y[a]; return ok[b] && d < (diag ? 1.25f : .95f) && d > -2.4f; }
        static readonly (int, int)[] D = { (1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1) };
        int Near(int c) { if (ok[c]) return c; for (int r = 1; r < 5; r++) for (int j = -r; j <= r; j++) for (int i = -r; i <= r; i++) { int x = c % n + i, z = c / n + j; if (x >= 0 && z >= 0 && x < n && z < n && ok[z * n + x]) return z * n + x; } return c; }
        /// distances from a point to everywhere
        public float[] Flood(Vector3 from, out int[] prev, int stop = -1)
        {
            var dist = new float[n * n]; Array.Fill(dist, 1e9f); prev = new int[n * n]; Array.Fill(prev, -1); var pq = new SortedSet<(float, int)>(); int s = Near(Cell(from)); dist[s] = 0; pq.Add((0, s)); while (pq.Count > 0) { var (d, c) = pq.Min; pq.Remove(pq.Min); if (c == stop) break; int x = c % n, z = c / n; for (int q = 0; q < 8; q++) { int i = x + D[q].Item1, j = z + D[q].Item2; if (i < 0 || j < 0 || i >= n || j >= n) continue; int b = j * n + i; if (!Step(c, b, q > 3)) continue; if (q > 3 && (!ok[z * n + i] || !ok[j * n + x])) continue; float tight = 0; for (int e = 0; e < 4; e++) { int ii = i + D[e].Item1, jj = j + D[e].Item2; if (ii < 0 || jj < 0 || ii >= n || jj >= n || !ok[jj * n + ii]) tight += .8f; } float v = d + (q > 3 ? 1.414f : 1) + Mathf.Abs(y[b] - y[c]) * .8f + tight; if (v < dist[b] - 1e-4f) { if (dist[b] < 1e8f) pq.Remove((dist[b], b)); dist[b] = v; prev[b] = c; pq.Add((v, b)); } } } return dist;
        }
        /// places you can get into from the start and cannot walk back out of
        public List<(Vector3 at, int size)> Traps(Vector3 start)
        {
            var d = Flood(start, out _); var back = new bool[n * n]; var qu = new Queue<int>(); int s = Near(Cell(start)); back[s] = true; qu.Enqueue(s); while (qu.Count > 0) { int c = qu.Dequeue(), x = c % n, z = c / n; for (int q = 0; q < 8; q++) { int i = x + D[q].Item1, j = z + D[q].Item2; if (i < 0 || j < 0 || i >= n || j >= n) continue; int b = j * n + i; if (back[b] || !ok[b] || !Step(b, c, q > 3) || q > 3 && (!ok[z * n + i] || !ok[j * n + x])) continue; back[b] = true; qu.Enqueue(b); } }
            var l = new List<(Vector3, int)>(); var seen = new bool[n * n]; for (int k = 0; k < n * n; k++) { if (seen[k] || back[k] || d[k] > 1e8f) continue; int m = 0; Vector3 sum = Vector3.zero; seen[k] = true; qu.Enqueue(k); while (qu.Count > 0) { int c = qu.Dequeue(), x = c % n, z = c / n; m++; sum += Pos(c); for (int q = 0; q < 8; q++) { int i = x + D[q].Item1, j = z + D[q].Item2; if (i < 0 || j < 0 || i >= n || j >= n) continue; int b = j * n + i; if (seen[b] || back[b] || d[b] > 1e8f) continue; seen[b] = true; qu.Enqueue(b); } } if (m >= 4) l.Add((sum / m, m)); } return l.OrderByDescending(x => x.Item2).ToList();
        }
        public List<Vector3> Path(Vector3 a, Vector3 b, float r) { var d = Flood(a, out var prev); int best = -1; float bd = 1e9f; int R = Mathf.CeilToInt(r); int t = Cell(b); for (int j = -R; j <= R; j++) for (int i = -R; i <= R; i++) { int x = t % n + i, z = t / n + j; if (x < 0 || z < 0 || x >= n || z >= n) continue; int c = z * n + x; float m = Mathf.Sqrt(i * i + j * j); if (m > r || d[c] > 1e8f) continue; float v = d[c] + m * 3; if (v < bd) { bd = v; best = c; } } if (best < 0) return null; var l = new List<Vector3>(); for (int c = best; c >= 0; c = prev[c]) l.Add(Pos(c)); l.Reverse(); return l; }
    }
    /// [EB] lines straight to disk, so a hang still tells us where it was
    /// Every automated test starts here. Tests are silent unless EB_SOUND=1 is set; the game itself is not affected.
    public static class Trace { public static void Mute() { if (Environment.GetEnvironmentVariable("EB_SOUND") != "1") AudioListener.volume = 0; } public static void On() { Mute(); var f = Environment.GetEnvironmentVariable("EB_TRACE"); if (string.IsNullOrEmpty(f)) return; System.IO.File.WriteAllText(f, ""); Application.logMessageReceived += (m, s, t) => { if (m.StartsWith("[EB]") || t == LogType.Exception || t == LogType.Error) System.IO.File.AppendAllText(f, m + (t == LogType.Exception ? " " + string.Join(" < ", s.Split('\n').Where(x => x.Contains("EB.")).Take(4)) : "") + "\n"); }; } }
}
