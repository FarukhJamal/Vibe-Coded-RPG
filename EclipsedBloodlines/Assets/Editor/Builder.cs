using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.SceneManagement;
using UnityEngine;
namespace EclipsedBloodlines.EditorTools
{
    /// Writes the one-object main scene and the Windows player.
    public static class Builder
    {
        const string ScenePath = "Assets/Scenes/Main.unity";
        [MenuItem("Eclipsed Bloodlines/Create Main Scene")]
        public static void MainScene()
        {
            Directory.CreateDirectory("Assets/Scenes"); var s = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); new GameObject("Boot").AddComponent<EB.Boot>(); EditorSceneManager.SaveScene(s, ScenePath); EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) }; Debug.Log("[EB] main scene written");
        }
        [MenuItem("Eclipsed Bloodlines/Build Windows Player")]
        public static void Windows()
        {
            MainScene(); PlayerSettings.bundleVersion = "1.0.0"; PlayerSettings.SplashScreen.show = false; PlayerSettings.resizableWindow = true;
            var icon = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/icon.png"); PlayerSettings.SetIcons(NamedBuildTarget.Unknown, new[] { icon }, IconKind.Any);
            var o = Path.GetFullPath("../Build/Windows/EclipsedBloodlines.exe"); Directory.CreateDirectory(Path.GetDirectoryName(o)); var r = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = new[] { ScenePath }, locationPathName = o, target = BuildTarget.StandaloneWindows64, options = BuildOptions.None });
            Debug.Log($"[EB] build {r.summary.result} errors {r.summary.totalErrors} warnings {r.summary.totalWarnings} size {r.summary.totalSize / 1048576} MB in {r.summary.totalTime.TotalSeconds:0}s"); foreach (var m in r.steps.SelectMany(q => q.messages).Where(q => q.type == LogType.Error).Take(10)) Debug.Log("[EB] build error " + m.content); if (Application.isBatchMode && r.summary.result != UnityEditor.Build.Reporting.BuildResult.Succeeded) EditorApplication.Exit(2);
        }
    }
}
