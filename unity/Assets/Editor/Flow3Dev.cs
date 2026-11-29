// Dev (2026-11-29): one call to look at a step of the 3판 flow remotely.
//   Flow3Dev.Go("d-01", -1f, "", "T", "wait 4; shot a; wait 3; shot b", "Temp/t/")
// sets the dev start (PlayerPrefs flow3_dev_*), enters play mode and, once playing, hands the script to Flow3Play
// (pictures in <root><run>/). Flow3Dev.Stop() leaves play mode.
using UnityEditor;
using UnityEngine;

[InitializeOnLoad]
public static class Flow3Dev
{
    static Flow3Dev() { EditorApplication.playModeStateChanged += Changed; }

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

    static void Changed(PlayModeStateChange c)
    {
        if (c != PlayModeStateChange.EnteredPlayMode) return;
        string script = SessionState.GetString("flow3dev_script", "");
        if (string.IsNullOrEmpty(script)) return;
        SessionState.EraseString("flow3dev_script");
        Flow3Play.Root = SessionState.GetString("flow3dev_root", "Temp/t/");
        Flow3.DevFast = SessionState.GetBool("flow3dev_fast", false);      // timers ten times faster
        Flow3Play.Run(SessionState.GetString("flow3dev_run", "T"), script);
    }
}
