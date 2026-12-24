using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace EB
{
    /// Story references plus "can you actually walk there" for every authored thing.
    public class CheckHarness : MonoBehaviour
    {
        IEnumerator Start()
        {
            Trace.On(); Debug.Log("[EB] check begins"); Application.SetStackTraceLogType(LogType.Log, StackTraceLogType.None); new GameObject("Atmosphere").AddComponent<Atmosphere>(); new GameObject("Fx").AddComponent<Fx>(); int bad = 0; void Bad(string s) { bad++; Debug.Log("[EB] PROBLEM " + s); } foreach (var e in Story.Validate()) Bad(e); Debug.Log($"[EB] story: {Story.Talk.Count} speakers, {Story.Talk.Values.Sum(t => t.nodes.Count)} nodes, {Story.Talk.Values.Sum(t => t.nodes.Sum(n => n.lines.Count + n.choices.Count))} lines, {Story.Quests.Count} quests, {Story.Lore.Count} texts");
            foreach (var r in Regions.All.Values)
            {
                float t0 = Time.realtimeSinceStartup; Debug.Log("[EB] building " + r.id); var w = r.Build(); Debug.Log("[EB] built"); float t1 = Time.realtimeSinceStartup; yield return null; if (r.id != "mirror") { foreach (var a in r.lamps) w.Put("checkpoint", a.x, a.z, a.yaw, 1, 0, 0); foreach (var a in r.spots) if (a.prefab != "") w.Put(a.prefab, a.x, a.z, a.yaw, a.scale, a.up, 0); var g = new Grid(w); var d = g.Flood(r.start, out _); int open = d.Count(v => v < 1e8f); void Want(string what, float x, float z, float rad) { bool hit = false; float b = 1e9f; int c = g.Cell(new Vector3(x, 0, z)); int R = Mathf.CeilToInt(rad); for (int j = -R; j <= R; j++) for (int i = -R; i <= R; i++) { int xx = c % g.n + i, zz = c / g.n + j; if (xx < 0 || zz < 0 || xx >= g.n || zz >= g.n || i * i + j * j > rad * rad) continue; int k = zz * g.n + xx; if (d[k] < 1e8f && Mathf.Abs(g.y[k] - w.H(x, z)) < 3) { hit = true; b = Mathf.Min(b, d[k]); } } if (!hit) Bad($"{r.id}: cannot reach {what} at {x},{z}"); }
                    var traps = g.Traps(r.start); if (traps.Count > 0) Debug.Log($"[EB] {r.id}: {traps.Count} hollows with no walk out: {string.Join(" ", traps.Take(8).Select(p => $"({p.at.x:0},{p.at.z:0})x{p.size}"))}");
                    foreach (var a in r.lamps) Want("lamp " + a.id, a.x, a.z, 2.6f); foreach (var a in r.npcs) Want("npc " + a.id, a.x, a.z, 2.4f); foreach (var a in r.spots) Want("spot " + a.id, a.x, a.z, 2.3f); foreach (var a in r.chests) Want("chest " + a.id, a.x, a.z, 2); foreach (var a in r.exits) Want("exit " + a.to, a.x, a.z, 3.6f); foreach (var a in r.arenas) Want("arena " + a.foe, a.x, a.z, 3); foreach (var a in r.camps) Want("camp " + a.id, a.x, a.z, 3);
                    Debug.Log($"[EB] {r.id}: build {t1 - t0:0.0}s, walkable {open} m2, {r.npcs.Count} npcs {r.camps.Count} camps {r.chests.Count} chests {r.spots.Count} spots"); }
                Destroy(w.root.gameObject); yield return null; yield return null;
            }
            Debug.Log($"[EB] check finished, {bad} problems");
#if UNITY_EDITOR
            UnityEditor.EditorApplication.Exit(bad > 0 ? 3 : 0);
#endif
        }
    }
}
