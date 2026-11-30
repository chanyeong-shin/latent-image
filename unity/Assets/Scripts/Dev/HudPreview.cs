using System.Collections;
using System.IO;
using UnityEngine;

// Dev (2026-11-24): the walking HUD in the same moment as the UI draft assets/concept/ui_2026-11-24/hud (act 2, red tongs
// in hand, aiming at the developer tray, a line of monologue and a caption), to compare the two side by side.
// Play mode: HudPreview.Run() -> Assets/Screenshots/panels/hud.png
public class HudPreview : MonoBehaviour
{
    public static bool Done;

    public static void Run()
    {
        Done = false;
        new GameObject("HudPreview").AddComponent<HudPreview>();
    }

    IEnumerator Start()
    {
        var p = GameObject.Find("Player");
        var flow = p.GetComponent<GameFlow>();
        var insp = p.GetComponent<InspectController>();
        var walker = p.GetComponent<PlayerWalker>();
        typeof(GameFlow).GetField("titleOpen", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance).SetValue(flow, false);
        typeof(GameFlow).GetField("fadeBlack", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance).SetValue(flow, 0f);
        foreach (var c in Camera.allCameras) c.targetTexture = null;
        var titleRig = GameObject.Find("TitleLights");
        if (titleRig != null) Destroy(titleRig);
        yield return new WaitForSeconds(0.5f);
        foreach (var f in new[] { "intro_done", "door_shut", "lock_on", "lamp_on", "safelight_on", "act1", "act2",
                                  "tray0_filled", "tray1_filled", "tray2_filled", "tray3_filled" })
            GameState.Set(f);
        ActRig.Set("Act2_Amber");
        flow.SetControl(true);
        var tray = GameObject.Find("HOT_P07_dev_tray_0").GetComponent<Hotspot>();
        var toEye = tray.inspectPosition - tray.bounds.center; toEye.y = 0; toEye.Normalize();
        var feet = tray.bounds.center + toEye * 0.85f; feet.y = 0f;
        walker.PlaceAndLook(feet, tray.bounds.center);
        var tongs = GameObject.Find("HOT_P10_tongs_0").GetComponent<Pickable>();
        insp.TakeInHand(tongs);
        flow.Caption("[실린더에 정착액 1:4]", 6f);
        yield return new WaitForSeconds(2.5f);
        var dir = "Assets/Screenshots/panels";
        Directory.CreateDirectory(dir);
        yield return new WaitForEndOfFrame();
        ScreenCapture.CaptureScreenshot(Path.Combine(dir, "hud.png"));
        yield return null;
        Done = true;
        Destroy(gameObject);
    }
}
