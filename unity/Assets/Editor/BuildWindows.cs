// Windows build for playtesting on other PCs (2026-11-23). Output outside the repo; the zip goes to a GitHub release.
// Menu Darkroom > Build Windows, or BuildWindows.Start() (runs on the next editor tick, writes build_result.txt).
using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

public static class BuildWindows
{
    public static string OutDir => Path.GetFullPath(Path.Combine(Application.dataPath, "../../../build_out/LatentImage"));

    [MenuItem("Darkroom/Build Windows")]
    public static void Start() => EditorApplication.delayCall += Run;
    public static void BatchBuild() => Run();   // -batchmode -executeMethod BuildWindows.BatchBuild -quit

    static void Run()
    {
        var result = Path.Combine(OutDir, "..", "build_result.txt");
        Directory.CreateDirectory(OutDir);
        if (File.Exists(result)) File.Delete(result);
        var opts = new BuildPlayerOptions
        {
            scenes = new[] { "Assets/Scenes/Darkroom.unity" },
            locationPathName = Path.Combine(OutDir, "LatentImage.exe"),
            target = BuildTarget.StandaloneWindows64,
            options = BuildOptions.None,
        };
        var report = BuildPipeline.BuildPlayer(opts);
        var s = report.summary;
        File.WriteAllText(result, $"{s.result} size={s.totalSize / 1e6:F0}MB time={s.totalTime} errors={s.totalErrors} warnings={s.totalWarnings}\n");
        Debug.Log("BuildWindows: " + s.result + " " + OutDir);
    }
}
