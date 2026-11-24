using System.Collections;
using System.IO;
using UnityEngine;

// Dev (2026-11-24): capture the plain title over time: the words developing (0.4, 1.2, 2.4, 4 s) and the frames the
// camera takes after each shutter (8, 15, 22, 29 s). Play mode, right after entering: TitleCapture.Run()
// -> Assets/Screenshots/title_shots/t_<seconds>.png
public class TitleCapture : MonoBehaviour
{
    public static bool Done;
    public static void Run() { Done = false; new GameObject("TitleCapture").AddComponent<TitleCapture>(); }

    IEnumerator Start()
    {
        Application.runInBackground = true;
        var dir = "Assets/Screenshots/title_shots";
        Directory.CreateDirectory(dir);
        foreach (var f in Directory.GetFiles(dir, "*.png")) File.Delete(f);
        var flow = GameObject.Find("Player").GetComponent<GameFlow>();
        // the editor keeps statics between play sessions: an earlier audit's ending would show its own title
        var bf = System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static;
        typeof(GameFlow).GetField("lastEnding", bf).SetValue(null, "");
        typeof(GameFlow).GetMethod("ShowTitle", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance).Invoke(flow, null);
        typeof(GameFlow).GetField("fadeBlack", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance).SetValue(flow, 0f);
        foreach (var c in Camera.allCameras) c.targetTexture = null;
        var since = typeof(GameFlow).GetField("titleSince", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
        while ((float)since.GetValue(flow) <= 0f) yield return null;
        float t0 = (float)since.GetValue(flow);
        foreach (var at in new[] { 0.4f, 1.2f, 2.4f, 4f, 8f, 15f, 22f, 29f })
        {
            while (Time.unscaledTime - t0 < at) yield return null;
            yield return new WaitForEndOfFrame();
            ScreenCapture.CaptureScreenshot($"{dir}/t_{at:00.0}.png");
            yield return null;
        }
        Done = true;
        Destroy(gameObject);
    }
}
