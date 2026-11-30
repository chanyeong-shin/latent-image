using System.Collections;
using System.IO;
using UnityEngine;

// Dev (2026-11-24 퍼즐 보강): jump straight to one hands-on panel in its act's light and capture it, before and after
// its scripted solution, to compare against the i2i drafts in assets/concept/puzzle_2026-11-24 without a whole playthrough.
// Play mode: PanelPreview.Run("enlarger") -> Assets/Screenshots/panels/<name>_0.png, _1.png
public class PanelPreview : MonoBehaviour
{
    public static bool Done;
    string panel;

    static readonly (string panel, string hot, string rig, string[] flags)[] Setups =
    {
        ("rewind", "P18_film_camera", "Act1_Red", new[] { "intro_done", "door_shut", "act1" }),
        ("mix", null, "Act2_Amber", new[] { "intro_done", "door_shut", "act1", "act2" }),   // opened over the walking view
        ("pinhole", "P26_diy_camera_kit", "Act2_Amber", new[] { "intro_done", "door_shut", "act1", "act2" }),
        ("board1", "R10_planning_board", "Act2_Amber", new[] { "intro_done", "door_shut", "act1", "act2", "flat_file_open" }),
        ("enlarger", "F05_enlarger", "Act3a_Green", new[] { "intro_done", "door_shut", "act1", "act2", "act3", "film_in_enlarger" }),
        ("tape", "P03_cassette_recorder", "Act3a_Green", new[] { "intro_done", "door_shut", "act1", "act2", "act3", "cassette4_spliced" }),
        ("board2", "R10_planning_board", "Act3a_Green", new[] { "intro_done", "door_shut", "act1", "act2", "act3", "film_in_enlarger", "board1_done", "enlarger_focused", "cassette4_heard" }),
    };

    // every panel one after another, then the walking HUD (2026-11-24 re-compare rounds)
    public static void RunAll() => new GameObject("PanelPreviewAll").AddComponent<PanelPreviewAll>();

    public static void Run(string name)
    {
        Done = false;
        new GameObject("PanelPreview").AddComponent<PanelPreview>().panel = name;
    }

    IEnumerator Start()
    {
        var setup = System.Array.Find(Setups, s => s.panel == panel);
        var p = GameObject.Find("Player");
        var flow = p.GetComponent<GameFlow>();
        var insp = p.GetComponent<InspectController>();
        typeof(GameFlow).GetField("titleOpen", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance).SetValue(flow, false);
        var titleRig = GameObject.Find("TitleLights");
        if (titleRig != null) Destroy(titleRig);
        yield return new WaitForSeconds(1f);
        foreach (var f in setup.flags) GameState.Set(f);
        ActRig.Set(setup.rig);
        flow.SetControl(true);
        yield return new WaitForSeconds(0.5f);
        if (setup.hot == null) GameState.Raise("mini_" + panel);
        else insp.Click(GameObject.Find("HOT_" + setup.hot).GetComponent<Hotspot>());
        for (float t = 0; t < 4f && MiniPuzzles.Instance.Current != panel; t += Time.deltaTime) yield return null;
        yield return new WaitForSeconds(1.2f);
        var dir = "Assets/Screenshots/panels";
        Directory.CreateDirectory(dir);
        yield return new WaitForEndOfFrame();
        ScreenCapture.CaptureScreenshot(Path.Combine(dir, panel + "_0.png"));
        yield return null;
        PlayInput.Scripted = true;
        var run = StartCoroutine(MiniPuzzles.Instance.Script(panel));
        // the moment just before it closes: the solved state
        for (float t = 0; t < 30f && !GameState.Has(Solves(panel)); t += Time.deltaTime) yield return null;
        yield return new WaitForSeconds(0.5f);
        yield return new WaitForEndOfFrame();
        ScreenCapture.CaptureScreenshot(Path.Combine(dir, panel + "_1.png"));
        yield return run;
        PlayInput.Scripted = false;
        Done = true;
    }

    static string Solves(string p) => p == "mix" ? "mix_dev" : p == "rewind" ? "film_rewound" : p == "pinhole" ? "pinhole_seen" : p == "board1" ? "board1_done"
        : p == "enlarger" ? "enlarger_focused" : p == "tape" ? "cassette4_heard" : "board2_done";
}

public class PanelPreviewAll : MonoBehaviour
{
    public static bool Done;
    IEnumerator Start()
    {
        Done = false;
        foreach (var n in new[] { "rewind", "mix", "pinhole", "board1", "enlarger", "tape", "board2" })
        {
            PanelPreview.Run(n);
            yield return null;
            for (float t = 0; t < 60f && !PanelPreview.Done; t += Time.unscaledDeltaTime) yield return null;
            yield return new WaitForSeconds(2.5f);
        }
        HudPreview.Run();
        for (float t = 0; t < 20f && !HudPreview.Done; t += Time.unscaledDeltaTime) yield return null;
        Done = true;
        Destroy(gameObject);
    }
}
