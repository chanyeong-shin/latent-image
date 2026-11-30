using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using UnityEngine;

// Dev (2026-11-28): stage act 2 straight from the title, walk up to the sink and record the B-3 memory frame by frame
// (Time.captureFramerate) with every sound it plays and when, so assets/concept/memory_b3_video.py can make a video with the
// sound for the user (who plays remotely). sharp: after the blurred one, also play the sharp replay.
public class MemoryCapture : MonoBehaviour
{
    public static bool Done { get; private set; }
    const int Fps = 30;
    string dir;
    readonly List<string> sounds = new List<string>();
    int frame;

    public static void Run(string outDir, bool sharp)
    {
        Done = false;
        var go = new GameObject("MemoryCapture");
        var c = go.AddComponent<MemoryCapture>();
        c.dir = outDir;
        c.StartCoroutine(c.Go(sharp));
    }

    // B-1 (2026-11-28): act 1, standing in the room facing the door; the memory is started directly (its trigger in
    // the game is decided after the storyboard is approved)
    public static void RunB1(string outDir) => RunAct1(outDir, "b1", null);

    // 2026-11-28 polish checks: put the game in an act (light rig and flags only), stand somewhere, look at something
    // or open a close look at a hotspot, and save the frame. views: "name|act|feetX,feetZ|lookX,lookY,lookZ|hotspotId"
    public static void Views(string outDir, string[] views)
    {
        Done = false;
        var go = new GameObject("MemoryCapture");
        var c = go.AddComponent<MemoryCapture>();
        c.dir = outDir;
        c.StartCoroutine(c.GoViews(views));
    }

    IEnumerator GoViews(string[] views)
    {
        Directory.CreateDirectory(dir);
        var p = GameObject.Find("Player");
        var flow = p.GetComponent<GameFlow>();
        var walker = p.GetComponent<PlayerWalker>();
        var insp = p.GetComponent<InspectController>();
        typeof(GameFlow).GetField("titleOpen", BindingFlags.NonPublic | BindingFlags.Instance).SetValue(flow, false);
        foreach (var f in new[] { "intro_done", "door_shut", "lock_on", "lamp_on", "safelight_on", "mem_b1", "mem_b2", "mem_a1", "mem_a2", "mem_b3", "mem_b4", "mem_b6" }) GameState.Set(f);
        string[] rigs = { "Act0_Darkness", "Act1_Red", "Act2_Amber", "Act3a_Green", "Act3b_Bulb" };
        foreach (var v in views)
        {
            var q = v.Split('|');
            int act = int.Parse(q[1]);
            ActRig.Set(rigs[act]);
            typeof(GameFlow).GetProperty("Act").SetValue(flow, act);
            var fe = q[2].Split(','); var lk = q[3].Split(',');
            if (insp.Current != null) { insp.ForceExit(); yield return null; }
            walker.enabled = true; insp.enabled = true;
            walker.PlaceAndLook(new Vector3(float.Parse(fe[0]), walker.transform.position.y, float.Parse(fe[1])), new Vector3(float.Parse(lk[0]), float.Parse(lk[1]), float.Parse(lk[2])));
            yield return new WaitForSeconds(0.6f);
            if (q.Length > 4 && q[4].Length > 0)
            {
                foreach (var h in FindObjectsByType<Hotspot>(FindObjectsSortMode.None)) if (h.id == q[4]) insp.Inspect(h);
                yield return new WaitForSeconds(1.4f);
            }
            yield return new WaitForEndOfFrame();
            ScreenCapture.CaptureScreenshot(Path.Combine(dir, q[0] + ".png"));
            yield return new WaitForSeconds(0.3f);
        }
        if (insp.Current != null) insp.ForceExit();
        File.WriteAllText(Path.Combine(dir, "done.txt"), "ok");
        Done = true;
    }

    // the father event (2026-11-28 rework): from opening the desk drawer to the photo under the door and A-2. The
    // choice is made by setting its flag (as the use would), the photo is looked at by opening its close view.
    public static void RunDoorEvent(string outDir, char choice)
    {
        Done = false;
        var go = new GameObject("MemoryCapture");
        var c = go.AddComponent<MemoryCapture>();
        c.dir = outDir;
        c.StartCoroutine(c.GoDoor(choice));
    }

    IEnumerator GoDoor(char choice)
    {
        Directory.CreateDirectory(dir);
        foreach (var f in Directory.GetFiles(dir, "*.png")) File.Delete(f);
        var p = GameObject.Find("Player");
        var flow = p.GetComponent<GameFlow>();
        var walker = p.GetComponent<PlayerWalker>();
        var insp = p.GetComponent<InspectController>();
        typeof(GameFlow).GetField("titleOpen", BindingFlags.NonPublic | BindingFlags.Instance).SetValue(flow, false);
        foreach (var f in new[] { "intro_done", "door_shut", "lock_on", "lamp_on", "safelight_on", "mem_b1", "mem_b2", "mem_b2_sharp", "mem_a1", "film_rewound", "tank_opened" }) GameState.Set(f);
        var enter = (IEnumerator)typeof(GameFlow).GetMethod("EnterAct", BindingFlags.NonPublic | BindingFlags.Instance).Invoke(flow, new object[] { 1 });
        flow.StartCoroutine(enter);
        yield return new WaitForSeconds(5f);
        walker.PlaceAndLook(new Vector3(-1.0f, walker.transform.position.y, -1.1f), new Vector3(-1.9f, 0.6f, -1.3f));   // at the desk
        yield return new WaitForSeconds(1f);
        Sfx.Played += OnSound;
        Time.captureFramerate = Fps;
        frame = 0;
        StartCoroutine(Record());
        yield return new WaitForSeconds(0.5f);
        GameState.Set("desk_drawer_open");
        for (float t = 0; t < 30f && !GameState.Has("choice1_open"); t += Time.deltaTime) yield return null;
        yield return new WaitForSeconds(5f);
        GameState.Set("choice1_" + choice);
        for (float t = 0; t < 25f && !GameState.Has("photo_returned"); t += Time.deltaTime) yield return null;
        yield return new WaitForSeconds(3.5f);
        Hotspot photo = null;
        foreach (var h in FindObjectsByType<Hotspot>(FindObjectsSortMode.None)) if (h.id == "PHOTO_mother") photo = h;
        if (photo != null) insp.Inspect(photo);
        for (float t = 0; t < 12f && !MemoryScene.Playing; t += Time.deltaTime) yield return null;
        while (MemoryScene.Playing) yield return null;
        yield return new WaitForSeconds(3f);
        recording = false;
        Time.captureFramerate = 0;
        Sfx.Played -= OnSound;
        File.WriteAllLines(Path.Combine(dir, "sounds.txt"), sounds);
        Done = true;
    }

    // an act-1 memory played directly; doneFlag (e.g. "film_rewound") then sets off its sharp replay
    public static void RunAct1(string outDir, string id, string doneFlag)
    {
        Done = false;
        var go = new GameObject("MemoryCapture");
        var c = go.AddComponent<MemoryCapture>();
        c.dir = outDir;
        c.StartCoroutine(c.GoAct1(id, doneFlag));
    }

    IEnumerator GoAct1(string id, string doneFlag)
    {
        Directory.CreateDirectory(dir);
        foreach (var f in Directory.GetFiles(dir, "*.png")) File.Delete(f);
        var p = GameObject.Find("Player");
        var flow = p.GetComponent<GameFlow>();
        var walker = p.GetComponent<PlayerWalker>();
        typeof(GameFlow).GetField("titleOpen", BindingFlags.NonPublic | BindingFlags.Instance).SetValue(flow, false);
        foreach (var f in new[] { "intro_done", "door_shut", "lock_on", "lamp_on", "safelight_on" }) GameState.Set(f);
        if (id != "b1") GameState.Set("mem_b1");   // B-1 would start on its own six seconds into act 1
        var enter = (IEnumerator)typeof(GameFlow).GetMethod("EnterAct", BindingFlags.NonPublic | BindingFlags.Instance).Invoke(flow, new object[] { 1 });
        flow.StartCoroutine(enter);
        yield return new WaitForSeconds(5f);
        walker.PlaceAndLook(new Vector3(-0.9f, walker.transform.position.y, -0.6f), new Vector3(-2.2f, 1.6f, -1.3f));   // at the planning wall
        yield return new WaitForSeconds(1f);
        Sfx.Played += OnSound;
        Time.captureFramerate = Fps;
        frame = 0;
        StartCoroutine(Record());
        yield return new WaitForSeconds(1f);
        var mem = p.GetComponent<MemoryScene>();
        mem.StartCoroutine(mem.Play(id, false));
        yield return null;
        while (MemoryScene.Playing) yield return null;
        yield return new WaitForSeconds(3f);
        if (doneFlag != null)
        {
            GameState.Set(doneFlag);
            for (float t = 0; t < 8f && !MemoryScene.Playing; t += Time.deltaTime) yield return null;
            while (MemoryScene.Playing) yield return null;
            yield return new WaitForSeconds(2.5f);
            // a memory that follows on its own (A-1 after B-2's sharp replay)
            for (float t = 0; t < 7f && !MemoryScene.Playing; t += Time.deltaTime) yield return null;
            while (MemoryScene.Playing) yield return null;
            yield return new WaitForSeconds(2.5f);
        }
        recording = false;
        Time.captureFramerate = 0;
        Sfx.Played -= OnSound;
        File.WriteAllLines(Path.Combine(dir, "sounds.txt"), sounds);
        Done = true;
    }

    IEnumerator Go(bool sharp)
    {
        Directory.CreateDirectory(dir);
        foreach (var f in Directory.GetFiles(dir, "*.png")) File.Delete(f);
        var p = GameObject.Find("Player");
        var flow = p.GetComponent<GameFlow>();
        var walker = p.GetComponent<PlayerWalker>();
        typeof(GameFlow).GetField("titleOpen", BindingFlags.NonPublic | BindingFlags.Instance).SetValue(flow, false);
        foreach (var f in new[] { "intro_done", "door_shut", "lock_on", "lamp_on", "safelight_on", "act1", "choice1_done" }) GameState.Set(f);
        var enter = (IEnumerator)typeof(GameFlow).GetMethod("EnterAct", BindingFlags.NonPublic | BindingFlags.Instance).Invoke(flow, new object[] { 2 });
        flow.StartCoroutine(enter);
        yield return new WaitForSeconds(5f);
        // stand back from the sink (outside the 1.2 m), facing it, then step in: the memory starts on its own
        walker.PlaceAndLook(new Vector3(-0.6f, walker.transform.position.y, 0.3f), new Vector3(1.9f, 1.0f, 0.3f));
        yield return new WaitForSeconds(1f);
        Sfx.Played += OnSound;
        Time.captureFramerate = Fps;
        frame = 0;
        StartCoroutine(Record());
        for (int i = 0; i < 45; i++) { walker.PlaceAndLook(walker.transform.position + new Vector3(0.025f, 0, 0), new Vector3(1.9f, 1.0f, 0.3f)); yield return null; }
        for (float t = 0; t < 6f && !MemoryScene.Playing; t += Time.deltaTime) yield return null;
        while (MemoryScene.Playing) yield return null;
        yield return new WaitForSeconds(2.5f);
        if (sharp)
        {
            foreach (var f in new[] { "tray0_filled", "tray1_filled", "tray2_filled", "tray3_filled" }) GameState.Set(f);   // -> trays_filled
            for (float t = 0; t < 8f && !MemoryScene.Playing; t += Time.deltaTime) yield return null;
            while (MemoryScene.Playing) yield return null;
            yield return new WaitForSeconds(2.5f);
        }
        recording = false;
        Time.captureFramerate = 0;
        Sfx.Played -= OnSound;
        File.WriteAllLines(Path.Combine(dir, "sounds.txt"), sounds);
        Done = true;
    }

    bool recording = true;
    IEnumerator Record()
    {
        while (recording)
        {
            yield return new WaitForEndOfFrame();
            ScreenCapture.CaptureScreenshot(Path.Combine(dir, $"f{frame:0000}.png"));
            frame++;
        }
    }

    void OnSound(string name, float vol, bool inMemory, bool room)
    {
        sounds.Add($"{frame / (float)Fps:0.000}\t{name}\t{vol:0.00}\t{(inMemory ? 1 : 0)}\t{(room ? 1 : 0)}");
    }
}
