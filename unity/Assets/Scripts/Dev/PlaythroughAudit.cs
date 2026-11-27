using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;

// Plays the whole game through the REAL input path, for one ending route (A, B or C), and records every step:
// finds a floor spot the player can stand on from which the centre-of-screen ray hits the target, turns the
// head there, checks what the crosshair reports (InspectController.Aimed), clicks it with InspectController.Click
// (the same call a left click makes), waits for glides, takes a screenshot, and checks the expected flag.
// Report: Assets/Screenshots/audit/<route>/report.json + NN_step.png.  Start: PlaythroughAudit.Run('A') in play mode.
public class PlaythroughAudit : MonoBehaviour
{
    public static PlaythroughAudit Instance;
    public bool Done { get; private set; }
    public string Route { get; private set; }

    [System.Serializable] public class Step { public int n; public string what, target, item, expect, result, aimed, shot; public float standX, standZ, dist; }
    [System.Serializable] class Report { public string route; public List<Step> steps = new List<Step>(); public string flags; public string ending; }
    readonly Report report = new Report();

    InspectController insp;
    PlayerWalker walker;
    GameFlow flow;
    string dir;
    int n;

    public static void Run(char route)
    {
        // one audit at a time: a resent MCP command once started two that fought over the camera (2026-11-23)
        if (Instance != null && !Instance.Done) { Debug.LogWarning("PlaythroughAudit already running " + Instance.Route); return; }
        if (Instance != null) Destroy(Instance.gameObject);
        var go = new GameObject("PlaythroughAudit");
        DontDestroyOnLoad(go);   // the ending reloads the scene
        Instance = go.AddComponent<PlaythroughAudit>();
        Instance.Route = route.ToString();
        Instance.StartCoroutine(Instance.Play(route));
    }

    IEnumerator Play(char r)
    {
        var p = GameObject.Find("Player");
        insp = p.GetComponent<InspectController>();
        walker = p.GetComponent<PlayerWalker>();
        flow = p.GetComponent<GameFlow>();
        report.route = r.ToString();
        dir = "Assets/Screenshots/audit/" + r;
        Directory.CreateDirectory(dir);
        foreach (var f in Directory.GetFiles(dir, "*.png", SearchOption.AllDirectories)) File.Delete(f);

        yield return Shot("title");
        flow.StartGame();
        yield return new WaitForSeconds(4.5f);
        yield return Shot("intro_date");                        // 2026-11-28: the date card, then A-0 over black
        for (float t = 0; t < 20f && !MemoryScene.Playing; t += Time.deltaTime) yield return null;
        yield return new WaitForSeconds(2.5f);
        yield return Shot("intro_a0");
        for (float t = 0; t < 20f && MemoryScene.Playing; t += Time.deltaTime) yield return null;
        yield return new WaitForSeconds(2.5f);
        yield return Shot("intro_stairs");
        for (float t = 0; t < 30f && !GameState.Has("intro_done"); t += Time.deltaTime) yield return null;
        yield return new WaitForSeconds(1f);
        yield return Shot("intro_inside");

        // ---- 0. opening: the player shuts the steel door, then lock, lamp, safelight
        yield return Click("R04_door_handle", "door_shut");
        yield return Shot("opening");
        yield return Click("P25_inner_lock_timer", "lock_on");
        yield return Click("F15_in_use_lamp", "lamp_on");
        yield return Click("F14_safelight", "safelight_on");
        yield return new WaitForSeconds(4.5f);
        yield return Shot("act1_start");
        yield return Memory("b1", false);   // 2026-11-28 B-1: the father's night, a few seconds into act 1
        // ---- 1
        yield return Click("R10_planning_board", null);
        yield return Click("D07_cropped", null);
        yield return Click("R10_plan_today", null);
        yield return Click("D13_timetable", null);
        yield return Mini("P18_film_camera", "rewind", "film_rewound");   // 2026-11-24 퍼즐 보강 Q1
        yield return Memory("b2", true);   // 2026-11-28 B-2 played before the panel; after the rewind its cut 3 comes back sharp
        yield return Memory("a1", false);  // A-1, the voice in the dark: where the drawer key is
        yield return Use("P02_cassette_0", "P03_cassette_recorder", "cassette_in_recorder");
        yield return Click("P12_dev_tank", "tank_opened");
        yield return Use("P04_key", "F02_desk", "desk_drawer_open");
        if (r == 'A') yield return Pick("TOOL_knife");         // be ready before the footsteps come
        yield return new WaitForSeconds(12f);                 // 2026-11-28 rework: steps above, down the stairs, knock
        yield return Shot("door_event");                       // the lever caught by the timer lock
        for (float t = 0; t < 15f && !GameState.Has("choice1_open"); t += Time.deltaTime) yield return null;   // "…아빠." first, then the choice
        yield return Shot("door_event_choice");
        if (r == 'A') yield return UseHeld("R10_plan_today", "choice1_A");
        if (r == 'B') yield return Click("P06_photo_frame_broken", "choice1_B");
        if (r == 'C') yield return Click("R07_curtain_fold_3", "choice1_C");
        yield return new WaitForSeconds(2f);
        yield return Shot("after_choice1");
        // 2026-11-28: the photo under the door, then A-2 (the objective for the filter comes after it)
        for (float t = 0; t < 20f && !GameState.Has("photo_returned"); t += Time.deltaTime) yield return null;
        yield return Shot("photo_under_door");
        yield return Click("PHOTO_mother", null, leave: false);
        yield return Memory("a2", false);
        if (insp.Current != null) { insp.Leave(); yield return WaitIdle(); }
        yield return Use("P23_safelight_filters", "F14_safelight", "filter_amber");
        yield return new WaitForSeconds(4.5f);
        yield return Shot("act2_start");
        // ---- 2
        // 2026-11-28 B-3: the memory at the sink (the player is by the sink after the filter; it plays on its own)
        yield return Memory("b3", false);
        // Q3: the cylinder is filled at the chemical bottles by dilution, one bath at a time
        yield return MixInto("P07_dev_tray_0", "tray0_filled");
        yield return MixInto("P07_dev_tray_1", "tray1_filled");
        yield return MixInto("P07_dev_tray_2", "tray2_filled");
        yield return Use("C03_water_bottle", "P07_dev_tray_3", "tray3_filled");
        yield return Memory("b3", true);   // all baths made: the cut that was cut off comes back sharp
        yield return Use("P10_tongs_0", "P07_dev_tray_0", "tray0_tongs");
        yield return Use("P10_tongs_1", "P07_dev_tray_1", "tray1_tongs");
        yield return Use("P10_tongs_2", "P07_dev_tray_2", "print_event");
        // the game itself now leans over the developer tray when the image surfaces (GameFlow.PrintEvent,
        // 2026-11-24): do not re-place the player here, the shot must show what the game shows
        yield return new WaitForSeconds(4f);
        yield return Shot("print_rising");
        if (r == 'A') yield return Click("P14_light_box", "choice2_A");
        if (r == 'B') yield return Use("PRINT_surfacing", "R09_drying_line_0", "choice2_B");
        if (r == 'C') yield return new WaitForSeconds(13f);
        else yield return new WaitForSeconds(3f);   // the burn (A) darkens over 2.5 s
        yield return Shot("after_choice2");
        yield return Memory("a3", false);   // 2026-11-28: where the flat file's key was hidden
        yield return Mini("P26_diy_camera_kit", "pinhole", "pinhole_seen");
        yield return Click("F11_large_format_camera", "bellows_searched");
        yield return Use("P04_key_2", "F10_flat_file", "flat_file_open");
        yield return Mini("R10_planning_board", "board1", "board1_done");
        yield return new WaitForSeconds(4.5f);
        yield return Shot("act3_start");
        // ---- 3
        yield return Click("P14_light_box", "neg_pos_compared");
        yield return Memory("b4", false);   // the father at the door, 2024
        yield return Use("FILM_cut_pieces", "F05_enlarger", "film_in_enlarger");
        yield return Mini("F05_enlarger", "enlarger", "enlarger_focused");   // A-4 plays before the panel
        yield return Memory("b5", false);   // the mother splicing tape
        yield return Use("P24_cassette_splicer", "P02_cassette_3", "cassette4_spliced");
        yield return Memory("b5", true);
        yield return Mini("P03_cassette_recorder", "tape", "cassette4_heard");
        yield return Mini("R10_planning_board", "board2", "board2_done");
        yield return Memory("a5", false);
        yield return Click("R08_bulb", "bulb_on");
        yield return new WaitForSeconds(2f);
        yield return Shot("bulb_on");
        if (r == 'A') yield return Use("FILM_cut_pieces", "R10_plan_today", "choice3_A");
        if (r == 'B') yield return Use("P24_cassette_splicer", "F05_enlarger", "choice3_B");
        if (r == 'C') yield return Use("P18_film_camera", "F16_covered_mirror", "choice3_C");
        yield return new WaitForSeconds(1.5f);
        yield return Shot("after_choice3");
        yield return new WaitForSeconds(4.5f);
        yield return Shot("act4_start");
        yield return Memory("b6", false);   // the father and Doyun over the film
        // ---- 4
        yield return Click("F16_covered_mirror", "mirror_uncovered");
        yield return Use("P05_lighter", "P21_candle", "candle_lit");
        yield return Click("P01_safe", null, leave: false);   // the dial is up inside the safe's view (2026-11-24)
        yield return new WaitForSeconds(0.6f);
        yield return Shot("safe_dial");
        foreach (var d in "0507") { PlayInput.Scripted = true; PlayInput.PressKey(KeyCode.Alpha0 + (d - '0')); yield return null; yield return null; }
        PlayInput.Scripted = false;
        yield return new WaitForSeconds(2.2f);
        yield return new WaitForSeconds(1f);
        Note("dial 0507", "", "safe_open");
        yield return Use("NEG_three_frames", "P14_light_box", "negatives_seen");
        yield return new WaitForSeconds(4f);
        yield return Shot("negatives");
        yield return new WaitForSeconds(6f);
        yield return Shot("dawn");
        yield return Click("R04_door_handle", "door_open");
        report.flags = string.Join(",", GameState.All);
        report.ending = typeof(GameFlow).GetField("lastEnding", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static).GetValue(null) as string;
        File.WriteAllText(dir + "/report.json", JsonUtility.ToJson(report, true));
        for (int i = 0; i < 6; i++) { yield return new WaitForSeconds(1.5f); yield return Capture($"{++n:00}_shot_ending_{i}.png"); }
        yield return new WaitForSeconds(9f);   // ending B runs ~14 s; the title must be up (2026-11-24)
        yield return Capture($"{++n:00}_shot_title_after.png");
        Done = true;
    }

    // ------------------------------------------------------------------ helpers
    void Note(string what, string target, string expect, string result = null)
    {
        var ok = string.IsNullOrEmpty(expect) || GameState.Has(expect);
        report.steps.Add(new Step { n = ++n, what = what, target = target, expect = expect, result = result ?? (ok ? "ok" : "FLAG MISSING") });
    }

    void Dial(char d)
    {
        var f = typeof(GameFlow).GetField("dialInput", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
        var s = (string)f.GetValue(flow) + d;
        f.SetValue(flow, s);
        if (s.Length == 4) typeof(GameFlow).GetMethod("TryDial", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance).Invoke(flow, null);
    }

    static Hotspot Hot(string id) { var g = GameObject.Find("HOT_" + id); return g != null ? g.GetComponent<Hotspot>() : null; }

    // a floor spot from which the crosshair lands on the target (prefers 0.8-1.6 m away)
    bool FindStand(Hotspot h, out Vector3 feet, out Vector3 look, out float dist)
    {
        feet = look = Vector3.zero; dist = 0;
        // live bounds of the clickable meshes (the door handle moves when the door opens in act 4); hidden meshes count
        // too: the old handle is hidden behind the lever model (2026-11-24) but still carries the click
        var b = h.bounds;
        var parts = FindObjectsByType<HotspotPart>(FindObjectsSortMode.None).Where(q => q.owner == h)
            .Select(q => q.GetComponent<Renderer>()).Where(r => r != null).ToList();
        if (parts.Count > 0) { b = parts[0].bounds; foreach (var r in parts) b.Encapsulate(r.bounds); }
        var cc = walker.GetComponent<CharacterController>();
        bool was = cc.enabled; cc.enabled = false;
        Physics.SyncTransforms();
        float best = float.MaxValue;
        var targets = new[] { b.center, b.center + Vector3.up * b.extents.y * 0.5f, b.center - Vector3.up * b.extents.y * 0.4f };
        var reach = Walkable();
        for (float x = -2.0f; x <= 2.0f; x += 0.1f)
            for (float z = -2.8f; z <= 2.8f; z += 0.1f)
            {
                var f = new Vector3(x, 0, z);
                if (!reach.Contains((Mathf.RoundToInt(x * 10), Mathf.RoundToInt(z * 10)))) continue;
                var eye = f + Vector3.up * 1.6f;
                foreach (var t in targets)
                {
                    var d = t - eye;
                    if (d.magnitude > 2.1f) continue;
                    if (InspectController.Aim(new Ray(eye, d.normalized), 2.2f) != h) continue;
                    float score = Mathf.Abs(d.magnitude - 1.2f) + Mathf.Max(0, -d.normalized.y - 0.85f) * 3f;   // not straight down
                    if (score < best) { best = score; feet = f; look = t; dist = d.magnitude; }
                }
            }
        cc.enabled = was;
        return best < float.MaxValue;
    }

    // floor cells (10 cm, keys x*10,z*10) the body fits on and can walk to from the middle of the room
    HashSet<(int, int)> Walkable()
    {
        bool Free(int i, int k)
        {
            var f = new Vector3(i / 10f, 0, k / 10f);
            return !Physics.CheckCapsule(f + Vector3.up * 0.43f, f + Vector3.up * 1.48f, 0.22f, ~0, QueryTriggerInteraction.Ignore);
        }
        var seen = new HashSet<(int, int)>();
        var q = new Queue<(int, int)>();
        foreach (var s0 in new[] { (0, 5), (0, 10), (-6, -23), (0, -10) }) if (Free(s0.Item1, s0.Item2)) { q.Enqueue(s0); seen.Add(s0); break; }
        while (q.Count > 0)
        {
            var c = q.Dequeue();
            foreach (var d in new[] { (1, 0), (-1, 0), (0, 1), (0, -1) })
            {
                var n = (c.Item1 + d.Item1, c.Item2 + d.Item2);
                if (n.Item1 < -22 || n.Item1 > 22 || n.Item2 < -29 || n.Item2 > 29 || seen.Contains(n) || !Free(n.Item1, n.Item2)) continue;
                seen.Add(n); q.Enqueue(n);
            }
        }
        return seen;
    }

    IEnumerator WaitIdle()
    {
        for (float t = 0; t < 30f && MemoryScene.Playing; t += Time.unscaledDeltaTime) yield return null;
        // also wait while a staged moment has taken control away (hiding behind the curtain, act changes)
        for (int i = 0; i < 1200 && (insp.Busy || !insp.enabled || !walker.enabled && insp.Current == null); i++) yield return null;
        yield return null;
    }

    IEnumerator Aim(string id, Step s)
    {
        var h = Hot(id);
        if (h == null) { s.result = "NO HOTSPOT"; yield break; }
        if (!FindStand(h, out var feet, out var look, out var dist)) { s.result = "NO STANDING SPOT"; yield break; }
        walker.PlaceAndLook(feet, look);
        s.standX = feet.x; s.standZ = feet.z; s.dist = dist;
        yield return null; yield return null;
        walker.PlaceAndLook(walker.transform.position, look);   // the body may settle a few mm: look again
        yield return null; yield return null;
        s.aimed = insp.Aimed != null ? insp.Aimed.id : "none";
        if (insp.Aimed != h) s.result = "AIM MISMATCH";
    }

    IEnumerator Click(string id, string expect, bool leave = true)
    {
        yield return WaitIdle();
        if (insp.Current != null) { insp.Leave(); yield return WaitIdle(); }
        var s = new Step { n = ++n, what = "click", target = id, expect = expect };
        report.steps.Add(s);
        yield return Aim(id, s);
        if (s.result != null) { yield return ShotFor(s); yield break; }
        yield return Capture($"{n:00}_aim_{id}.png");   // what the player sees just before clicking: can it be told apart?
        insp.Click(insp.Aimed);
        if (expect == "door_open")   // the ending takes over and later reloads the scene: record and stop waiting
        {
            yield return null;
            s.result = GameState.Has(expect) ? "ok" : "FLAG MISSING";
            yield break;
        }
        yield return WaitIdle();
        yield return new WaitForSeconds(0.4f);
        yield return ShotFor(s);
        s.result = string.IsNullOrEmpty(expect) || GameState.Has(expect) ? "ok" : "FLAG MISSING";
        if (leave && insp.Current != null) { insp.Leave(); yield return WaitIdle(); }
    }

    IEnumerator Pick(string item)
    {
        yield return WaitIdle();
        if (insp.Current != null) { insp.Leave(); yield return WaitIdle(); }
        var s = new Step { n = ++n, what = "pick", target = item, item = item };
        report.steps.Add(s);
        yield return Aim(item, s);
        if (s.result != null) { yield return ShotFor(s); yield break; }
        yield return Capture($"{n:00}_aim_{item}.png");
        insp.Click(insp.Aimed);
        yield return WaitIdle();
        s.result = insp.Held != null && insp.Held.id == item ? "ok" : "NOT IN HAND (" + (insp.Held != null ? insp.Held.id : "empty") + ")";
        if (insp.Current != null) { insp.Leave(); yield return WaitIdle(); }
    }

    IEnumerator UseHeld(string target, string expect)
    {
        yield return WaitIdle();
        var s = new Step { n = ++n, what = "use", target = target, item = insp.Held != null ? insp.Held.id : "", expect = expect };
        report.steps.Add(s);
        yield return Aim(target, s);
        if (s.result == null) yield return ShotFor(s);        // what the player sees just before clicking (item in hand)
        if (s.result != null) { if (insp.Held != null) insp.PutBack(); yield break; }
        insp.Click(insp.Aimed);
        yield return WaitIdle();
        yield return new WaitForSeconds(0.4f);
        s.result = string.IsNullOrEmpty(expect) || GameState.Has(expect) ? "ok" : "FLAG MISSING";
        if (insp.Held != null) { s.result += " (still holding " + insp.Held.id + ")"; insp.PutBack(); }
        if (insp.Current != null) { insp.Leave(); yield return WaitIdle(); }
    }

    IEnumerator Use(string item, string target, string expect)
    {
        // already in the hand (the brass key comes straight into it when the tank opens, 2026-11-25)
        if (insp.Held == null || insp.Held.id != item) yield return Pick(item);
        if (insp.Held == null) { report.steps.Add(new Step { n = ++n, what = "use", target = target, item = item, expect = expect, result = "SKIPPED (pick failed)" }); yield break; }
        yield return UseHeld(target, expect);
    }

    // a hands-on panel (MiniPuzzles): click the object, then the scripted hands press the panel's real buttons
    IEnumerator Mini(string id, string panel, string expect)
    {
        yield return Click(id, null, leave: false);
        yield return SolvePanel(panel, expect);
        if (insp.Current != null) { insp.Leave(); yield return WaitIdle(); }
    }

    IEnumerator SolvePanel(string panel, string expect)
    {
        var s = new Step { n = ++n, what = "panel", target = panel, expect = expect };
        report.steps.Add(s);
        for (float t = 0; t < 3f && MiniPuzzles.Instance.Current != panel; t += Time.deltaTime) { if (MemoryScene.Playing) t = 0f; yield return null; }   // a memory may play first (B-2, B-3)
        if (MiniPuzzles.Instance.Current != panel) { s.result = "PANEL NOT OPEN"; yield break; }
        yield return new WaitForSeconds(0.6f);
        yield return Capture($"{n:00}_panel_{panel}.png");
        PlayInput.Scripted = true;
        yield return MiniPuzzles.Instance.Script(panel);
        PlayInput.Scripted = false;
        yield return new WaitForSeconds(0.3f);
        s.shot = $"{n:00}_panel_{panel}_done.png";
        yield return Capture(s.shot);
        s.result = GameState.Has(expect) ? "ok" : "FLAG MISSING";
        for (float t = 0; t < 4f && MiniPuzzles.Open; t += Time.deltaTime) yield return null;
    }

    // a memory scene (MemoryScene): wait for it to start on its own (or walk to the sink), shoot every cut, wait it out
    IEnumerator Memory(string id, bool sharp)
    {
        var s = new Step { n = ++n, what = "memory", target = id + (sharp ? "_sharp" : ""), expect = "mem_" + id + (sharp ? "_sharp" : "") };
        report.steps.Add(s);
        if (insp.Current != null) { insp.Leave(); }
        float t0 = Time.time;
        while (!MemoryScene.Playing && !GameState.Has(s.expect) && Time.time - t0 < 10f)
        {
            if (id == "b3" && !sharp && Time.time - t0 > 3f && walker.enabled) walker.PlaceAndLook(new Vector3(0.9f, walker.transform.position.y, 0.2f), new Vector3(1.9f, 1.0f, 0.3f));
            yield return null;
        }
        if (!MemoryScene.Playing) { s.result = GameState.Has(s.expect) ? "ok (played before this step)" : "DID NOT START"; yield break; }
        int last = -2; float tStart = Time.time;
        while (MemoryScene.Playing && Time.time - tStart < 20f)
        {
            if (MemoryScene.Cut != last && MemoryScene.Cut >= 0)
            {
                last = MemoryScene.Cut;
                yield return new WaitForSeconds(sharp ? 1.0f : 0.5f);   // the sharp one crossfades from blur in 0.7 s
                yield return Capture($"{n:00}_memory_{id}{(sharp ? "_sharp" : "")}_cut{last + 1}.png");
            }
            yield return null;
        }
        s.result = GameState.Has(s.expect) && !MemoryScene.Playing ? "ok" : "STUCK";
        yield return new WaitForSeconds(0.5f);
        yield return Capture($"{n:00}_memory_{id}{(sharp ? "_sharp" : "")}_after.png");
    }

    // pick the cylinder, mix at the bottles, carry it to the tray
    IEnumerator MixInto(string tray, string expect)
    {
        yield return Pick("P11_graduate");
        var s = new Step { n = ++n, what = "use", target = "C04_chem_jug", item = "P11_graduate", expect = "mini_mix" };
        report.steps.Add(s);
        yield return Aim("C04_chem_jug", s);
        if (s.result != null) { yield return ShotFor(s); if (insp.Held != null) insp.PutBack(); yield break; }
        insp.Click(insp.Aimed);
        s.result = "ok";
        yield return SolvePanel("mix", null);
        yield return UseHeld(tray, expect);
    }

    IEnumerator Look(string id)
    {
        var h = Hot(id);
        if (h != null && FindStand(h, out var feet, out var look, out _)) walker.PlaceAndLook(feet, look);
        yield return null;
    }

    IEnumerator ShotFor(Step s)
    {
        s.shot = $"{n:00}_{s.what}_{s.target}.png";
        yield return Capture(s.shot);
    }

    IEnumerator Shot(string name)
    {
        var s = new Step { n = ++n, what = "shot", target = name, result = "ok", shot = $"{n:00}_shot_{name}.png" };
        report.steps.Add(s);
        yield return Capture(s.shot);
    }

    // Every capture also gets a composition guide in guide/: the same frame with HDRP's albedo debug view (no
    // lighting, flat material colours). Image generation then works from the layout, not from the failed lighting.
    IEnumerator Capture(string file)
    {
        yield return new WaitForEndOfFrame();
        ScreenCapture.CaptureScreenshot(Path.Combine(dir, file));
        yield return null;
        if (!Guides) yield break;
        Directory.CreateDirectory(Path.Combine(dir, "guide"));
        SetAlbedo(true);
        GameFlow.HideOverlay = true;        // composition guides for i2i drafts: the room only, no panel or captions
        yield return null; yield return null;
        yield return new WaitForEndOfFrame();
        ScreenCapture.CaptureScreenshot(Path.Combine(dir, "guide", file));
        yield return null;
        GameFlow.HideOverlay = false;
        SetAlbedo(false);
        yield return null;
    }

    public static bool Guides = true;

    // A staged view for target images (2026-11-24): set the act light rig, put the player at feet looking at look,
    // then capture the frame and its albedo guide into Assets/Screenshots/fix/<name>.png (+ guide/).
    // the title screen as the game shows it for each remembered ending ("" = first start, A, B, C): the scene is
    // reloaded like after an ending, then three frames: with UI, without UI, and the albedo layout guide without UI.
    // Assets/Screenshots/title/<name>.png, <name>_noui.png, guide/<name>.png (2026-11-24 title staging)
    public static void Titles(string[] endings = null)
    {
        var go = new GameObject("AuditTitles");
        DontDestroyOnLoad(go);
        var v = go.AddComponent<PlaythroughAudit>();
        v.dir = "Assets/Screenshots/title";
        Directory.CreateDirectory(v.dir);
        Directory.CreateDirectory(v.dir + "/guide");
        v.StartCoroutine(v.RunTitles(endings ?? new[] { "", "A", "B", "C" }));
    }

    IEnumerator RunTitles(string[] endings)
    {
        var f = typeof(GameFlow).GetField("lastEnding", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static);
        foreach (var e in endings)
        {
            f.SetValue(null, e);
            GameState.Clear();
            UnityEngine.SceneManagement.SceneManager.LoadScene(UnityEngine.SceneManagement.SceneManager.GetActiveScene().name);
            yield return new WaitForSeconds(3.0f);
            var name = e == "" ? "title_base" : "title_after_" + e;
            yield return new WaitForEndOfFrame();
            ScreenCapture.CaptureScreenshot(Path.Combine(dir, name + ".png"));
            yield return null;
            GameFlow.HideOverlay = true;
            yield return null; yield return null;
            yield return new WaitForEndOfFrame();
            ScreenCapture.CaptureScreenshot(Path.Combine(dir, name + "_noui.png"));
            yield return null;
            SetAlbedo(true);
            yield return null; yield return null;
            yield return new WaitForEndOfFrame();
            ScreenCapture.CaptureScreenshot(Path.Combine(dir, "guide", name + ".png"));
            yield return null;
            SetAlbedo(false);
            GameFlow.HideOverlay = false;
            yield return null;
        }
        f.SetValue(null, "");
        Debug.Log("PlaythroughAudit.Titles: done");
        Destroy(gameObject);
    }

    public static void View(string name, string act, Vector3 feet, Vector3 look)
    {
        var go = new GameObject("AuditView_" + name);
        var v = go.AddComponent<PlaythroughAudit>();
        v.dir = "Assets/Screenshots/fix";
        Directory.CreateDirectory(v.dir);
        v.StartCoroutine(v.StageView(name, act, feet, look));
    }

    // several views in a row: lines "name|act|standX|standZ|hotspotId" (re-shooting failed audit frames from the
    // same spot at the same target after a fix)
    public static void Views(string[] lines)
    {
        var go = new GameObject("AuditViews");
        var v = go.AddComponent<PlaythroughAudit>();
        v.dir = "Assets/Screenshots/fix";
        Directory.CreateDirectory(v.dir);
        v.StartCoroutine(v.RunViews(lines));
    }

    IEnumerator RunViews(string[] lines)
    {
        foreach (var line in lines)
        {
            var f = line.Split('|');
            if (f.Length < 5) continue;
            var h = Hot(f[4]);
            if (h == null) continue;
            var b = h.bounds;
            var parts = FindObjectsByType<HotspotPart>(FindObjectsSortMode.None).Where(q => q.owner == h)
                .Select(q => q.GetComponent<Renderer>()).Where(r => r != null).ToList();
            if (parts.Count > 0) { b = parts[0].bounds; foreach (var r in parts) b.Encapsulate(r.bounds); }
            var feet = new Vector3(float.Parse(f[2], System.Globalization.CultureInfo.InvariantCulture), 0f,
                                   float.Parse(f[3], System.Globalization.CultureInfo.InvariantCulture));
            yield return StageView(f[0], f[1], feet, b.center, false);
        }
        Done = true;
        Destroy(gameObject);
    }

    IEnumerator StageView(string name, string act, Vector3 feet, Vector3 look) => StageView(name, act, feet, look, true);

    IEnumerator StageView(string name, string act, Vector3 feet, Vector3 look, bool destroy)
    {
        var p = GameObject.Find("Player");
        walker = p.GetComponent<PlayerWalker>();
        if (!string.IsNullOrEmpty(act)) ActRig.Set(act);
        walker.PlaceAndLook(feet, look);
        yield return new WaitForSeconds(1.0f);
        walker.PlaceAndLook(walker.transform.position, look);
        yield return new WaitForSeconds(0.5f);
        yield return Capture(name + ".png");
        if (destroy) Destroy(gameObject);
    }

    static void SetAlbedo(bool on)
    {
        const System.Reflection.BindingFlags any = System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static;
        var pipe = typeof(UnityEngine.Rendering.HighDefinition.HDRenderPipeline).GetProperty("currentPipeline", any)?.GetValue(null);
        if (pipe == null) return;
        var dds = pipe.GetType().GetProperty("debugDisplaySettings", System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance)?.GetValue(pipe);
        dds?.GetType().GetMethod("SetDebugViewCommonMaterialProperty")?.Invoke(dds, new object[] {
            on ? UnityEngine.Rendering.HighDefinition.Attributes.MaterialSharedProperty.Albedo
               : UnityEngine.Rendering.HighDefinition.Attributes.MaterialSharedProperty.None });
    }
}
