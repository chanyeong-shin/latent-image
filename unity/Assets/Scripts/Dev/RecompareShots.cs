using System.Collections;
using System.IO;
using UnityEngine;

// Dev (2026-11-25): quick re-shots for the reference re-compare without a whole audit run. Play mode:
//   RecompareShots.TitleAfter("A")   the title after an ending        -> Assets/Screenshots/recompare/title_after_A.png
//   RecompareShots.Bulb()            pulling the bulb cord in act 3   -> bulb_0.png (the click), bulb_1.png (2.5 s later)
//   RecompareShots.Tongs()           act 2 tongs under the sink       -> tongs.png
public class RecompareShots : MonoBehaviour
{
    public static bool Done;
    const string Dir = "Assets/Screenshots/recompare";
    const System.Reflection.BindingFlags Inst = System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance;
    const System.Reflection.BindingFlags Stat = System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static;

    public static void TitleAfter(string e) => Begin().StartCoroutine(Begin().DoTitle(e));
    public static void Bulb() { var r = Begin(); r.StartCoroutine(r.DoBulb()); }
    public static void Tongs() { var r = Begin(); r.StartCoroutine(r.DoTongs()); }
    // any view: "name|x|z|tx|ty|tz" (feet on the floor at x,z looking at the point) -> name.png, under the bare bulb
    public static void Looks(string[] lines) { var r = Begin(); r.StartCoroutine(r.DoLooks(lines)); }

    IEnumerator DoLooks(string[] lines)
    {
        // the door stays open as after the intro (its jambs and the stairwell show only then); bare bulb light to see
        Into(0, new[] { "intro_done" });
        ActRig.Set("Act3b_Bulb");
        foreach (var l in lines)
        {
            var f = l.Split('|'); float F(int i) => float.Parse(f[i], System.Globalization.CultureInfo.InvariantCulture);
            Walker.PlaceAndLook(new Vector3(F(1), 0f, F(2)), new Vector3(F(3), F(4), F(5)));
            yield return new WaitForSeconds(1.2f);
            ActRig.Set("Act3b_Bulb");   // the opening's dark rig comes back on with act 0
            Walker.PlaceAndLook(Walker.transform.position, new Vector3(F(3), F(4), F(5)));
            yield return new WaitForSeconds(0.3f);
            yield return Shot(f[0]);
        }
        Done = true;
    }

    static RecompareShots inst;
    static RecompareShots Begin()
    {
        Done = false;
        if (inst == null) inst = new GameObject("RecompareShots").AddComponent<RecompareShots>();
        Directory.CreateDirectory(Dir);
        return inst;
    }

    GameFlow Flow => GameObject.Find("Player").GetComponent<GameFlow>();
    PlayerWalker Walker => GameObject.Find("Player").GetComponent<PlayerWalker>();

    void Clean(GameFlow f)
    {
        typeof(GameFlow).GetField("fadeBlack", Inst).SetValue(f, 0f);
        foreach (var c in Camera.allCameras) c.targetTexture = null;
    }

    IEnumerator Shot(string name)
    {
        yield return new WaitForEndOfFrame();
        ScreenCapture.CaptureScreenshot(Dir + "/" + name + ".png");
        yield return null;
    }

    IEnumerator DoTitle(string e)
    {
        var f = Flow;
        typeof(GameFlow).GetField("lastEnding", Stat).SetValue(null, e);
        f.StopAllCoroutines();                                       // the plain title's shutter cycle
        typeof(GameFlow).GetMethod("ShowTitle", Inst).Invoke(f, null);
        Clean(f);
        yield return new WaitForSecondsRealtime(2.5f);
        Clean(f);
        typeof(GameFlow).GetField("printAlpha", Inst).SetValue(f, 0f);
        yield return Shot("title_after_" + e);
        Done = true;
    }

    void Into(int act, string[] flags)
    {
        var f = Flow;
        typeof(GameFlow).GetField("titleOpen", Inst).SetValue(f, false);
        var titleRig = GameObject.Find("TitleLights");
        if (titleRig != null) Destroy(titleRig);
        foreach (var g in flags) GameState.Set(g);
        f.GetType().GetProperty("Act")?.SetValue(f, act);
        Clean(f);
        f.SetControl(true);
    }

    static Vector3 Centre(string id)
    {
        var t = GameObject.Find("Room").transform.Find(id);
        var rs = t.GetComponentsInChildren<Renderer>();
        var b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds);
        return b.center;
    }

    IEnumerator DoBulb()
    {
        Into(3, new[] { "intro_done", "door_shut", "lock_on", "lamp_on", "safelight_on", "act1", "act2", "act3", "board2_done" });
        ActRig.Set("Act3a_Green");
        var bulb = Centre("R08_bulb");
        Walker.PlaceAndLook(new Vector3(0.1f, 0f, -0.9f), bulb);   // the audit's stand for the cord
        yield return new WaitForSeconds(1.5f);
        GameState.Raise("bulb_on");
        yield return new WaitForSeconds(0.15f);
        yield return Shot("bulb_0");
        yield return new WaitForSeconds(2.5f);
        yield return Shot("bulb_1");
        Done = true;
    }

    IEnumerator DoTongs()
    {
        Into(2, new[] { "intro_done", "door_shut", "lock_on", "lamp_on", "safelight_on", "act1", "act2",
                        "tray0_filled", "tray1_filled", "tray2_filled", "tray3_filled" });
        ActRig.Set("Act2_Amber");
        typeof(GameFlow).GetMethod("TongsLight", Inst).Invoke(Flow, new object[] { true });
        var t = Centre("P10_tongs_1");
        // the audit's stand for the tongs (report C, step "aim P10_tongs_0")
        Walker.PlaceAndLook(new Vector3(0.9f, 0f, 0.0f), t);
        yield return new WaitForSeconds(1.5f);
        Walker.PlaceAndLook(Walker.transform.position, t);
        yield return new WaitForSeconds(0.3f);
        yield return Shot("tongs");
        Done = true;
    }
}
