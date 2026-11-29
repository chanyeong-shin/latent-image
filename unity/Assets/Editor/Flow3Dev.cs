// Dev (2026-11-29): one call to look at a step of the 3판 flow remotely.
//   Flow3Dev.Go("d-01", -1f, "", "T", "wait 4; shot a; wait 3; shot b", "Temp/t/")
// sets the dev start (PlayerPrefs flow3_dev_*), enters play mode and, once playing, hands the script to Flow3Play
// (pictures in <root><run>/). Flow3Dev.Stop() leaves play mode.
using UnityEditor;
using UnityEngine;

[InitializeOnLoad]
public static class Flow3Dev
{
    static Flow3Dev() { EditorApplication.playModeStateChanged += Changed; if (SessionState.GetString("flow3dev_pending", "") != "") EditorApplication.update += Pump; }

    public static string Go(string step, float intox, string route, string run, string script, string root = "Temp/t/", bool fast = false)
    {
        if (EditorApplication.isPlaying) return "already playing: Flow3Dev.Stop() first";
        if (!string.IsNullOrEmpty(step))
        {
            PlayerPrefs.SetString("flow3_dev_step", step);
            PlayerPrefs.SetFloat("flow3_dev_intox", intox);
            PlayerPrefs.SetString("flow3_dev_route", route ?? "");
            PlayerPrefs.Save();
        }
        SessionState.SetString("flow3dev_run", run);
        SessionState.SetString("flow3dev_script", script);
        SessionState.SetString("flow3dev_root", root);
        SessionState.SetBool("flow3dev_fast", fast);
        EditorApplication.isPlaying = true;
        return "entering play: " + step + " / " + run;
    }

    public static string Stop() { EditorApplication.isPlaying = false; return "stopping"; }

    // one call for a try: leave play mode, take in changed scripts and tables, then Go. Temp/flow3play_status.txt
    // says "DONE <run>" when the script is through, or "FAIL compile".
    public static string Again(string step, float intox, string route, string run, string script, string root = "Temp/t/", bool fast = false)
    {
        SessionState.SetString("flow3dev_pending", string.Join("", step, intox.ToString(System.Globalization.CultureInfo.InvariantCulture), route ?? "", run, script, root, fast ? "1" : "0"));
        SessionState.SetFloat("flow3dev_at", -1f);
        System.IO.File.WriteAllText("Temp/flow3play_status.txt", "QUEUED " + run);
        if (EditorApplication.isPlaying) EditorApplication.isPlaying = false;
        EditorApplication.update -= Pump; EditorApplication.update += Pump;
        return "queued " + step + " / " + run;
    }
    static void Pump()
    {
        string p = SessionState.GetString("flow3dev_pending", "");
        if (p == "") { EditorApplication.update -= Pump; return; }
        if (EditorApplication.isPlayingOrWillChangePlaymode || EditorApplication.isCompiling || EditorApplication.isUpdating) return;
        float at = SessionState.GetFloat("flow3dev_at", -1f);
        if (at < 0f) { SessionState.SetFloat("flow3dev_at", (float)EditorApplication.timeSinceStartup); AssetDatabase.Refresh(); return; }
        if (EditorApplication.timeSinceStartup - at < 1.5f) return;
        SessionState.EraseString("flow3dev_pending");
        EditorApplication.update -= Pump;
        if (EditorUtility.scriptCompilationFailed) { System.IO.File.WriteAllText("Temp/flow3play_status.txt", "FAIL compile"); return; }
        var a = p.Split('');
        Go(a[0], float.Parse(a[1], System.Globalization.CultureInfo.InvariantCulture), a[2], a[3], a[4], a[5], a[6] == "1");
    }

    static void Changed(PlayModeStateChange c)
    {
        if (c != PlayModeStateChange.EnteredPlayMode) return;
        string script = SessionState.GetString("flow3dev_script", "");
        if (string.IsNullOrEmpty(script)) return;
        SessionState.EraseString("flow3dev_script");
        Flow3Play.Root = SessionState.GetString("flow3dev_root", "Temp/t/");
        Flow3.DevFast = SessionState.GetBool("flow3dev_fast", false);      // timers ten times faster
        Flow3Rec.StartIfArmed();
        Flow3Play.Run(SessionState.GetString("flow3dev_run", "T"), script);
    }
}
