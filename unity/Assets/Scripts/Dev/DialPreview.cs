using System.Collections;
using System.IO;
using UnityEngine;

// Dev (2026-11-24): open the safe dial in act 4 and capture it before and after typing 0, 5 (to see the dial turn).
// Play mode: DialPreview.Run() -> Assets/Screenshots/panels/dial_0.png, dial_1.png
public class DialPreview : MonoBehaviour
{
    public static bool Done;
    public static void Run() { Done = false; new GameObject("DialPreview").AddComponent<DialPreview>(); }

    IEnumerator Start()
    {
        var p = GameObject.Find("Player");
        var flow = p.GetComponent<GameFlow>();
        var insp = p.GetComponent<InspectController>();
        var bf = System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance;
        typeof(GameFlow).GetField("titleOpen", bf).SetValue(flow, false);
        typeof(GameFlow).GetField("fadeBlack", bf).SetValue(flow, 0f);
        foreach (var c in Camera.allCameras) c.targetTexture = null;
        var titleRig = GameObject.Find("TitleLights");
        if (titleRig != null) Destroy(titleRig);
        yield return new WaitForSeconds(0.5f);
        foreach (var f in new[] { "intro_done", "door_shut", "act1", "act2", "act3", "act4", "mirror_uncovered", "candle_lit" }) GameState.Set(f);
        ActRig.Set("Act3b_Bulb");
        flow.SetControl(true);
        insp.Click(GameObject.Find("HOT_P01_safe").GetComponent<Hotspot>());
        yield return new WaitForSeconds(2.5f);
        var dir = "Assets/Screenshots/panels";
        yield return new WaitForEndOfFrame();
        ScreenCapture.CaptureScreenshot(Path.Combine(dir, "dial_0.png"));
        yield return new WaitForSeconds(0.3f);
        PlayInput.Scripted = true;
        PlayInput.PressKey(KeyCode.Alpha0); yield return new WaitForSeconds(0.6f);
        PlayInput.PressKey(KeyCode.Alpha5); yield return new WaitForSeconds(1.0f);
        PlayInput.Scripted = false;
        yield return new WaitForEndOfFrame();
        ScreenCapture.CaptureScreenshot(Path.Combine(dir, "dial_1.png"));
        yield return null;
        Done = true;
        Destroy(gameObject);
    }
}
