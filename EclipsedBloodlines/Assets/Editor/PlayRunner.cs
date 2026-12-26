using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
namespace EclipsedBloodlines.EditorTools
{
    /// Enters play mode unattended (no -quit); the harness exits the editor itself.
    public static class PlayRunner
    {
        static void Run<T>() where T : Component { EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); new GameObject("Harness").AddComponent<T>(); EditorApplication.EnterPlaymode(); }
        public static void Sizes() { foreach (var p in EB.Catalog.I.prefabs) { if (!p || p.name.StartsWith("char_")) continue; var b = p.GetComponentInChildren<MeshFilter>(); if (b) { var e = b.sharedMesh.bounds; Debug.Log($"[EB] {p.name} {e.size.x:0.0}x{e.size.z:0.0}x{e.size.y:0.0} c {e.center.x:0.0},{e.center.z:0.0}"); } } }
        public static void Check() => Run<EB.CheckHarness>();
        public static void Ren() => Run<EB.RenHarness>();
        public static void Heritage() => Run<EB.HeritageHarness>();
        public static void Campaign() => Run<EB.CampaignHarness>();
        public static void Lineup() => Run<EB.LineupHarness>();
        public static void Tour() => Run<EB.TourHarness>();
        public static void Arena() => Run<EB.ArenaHarness>();
        public static void Shots() { EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); new GameObject("Harness").AddComponent<EB.ShotHarness>(); EditorApplication.EnterPlaymode(); }
    }
}
