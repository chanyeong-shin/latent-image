using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;

// Plays one ending route the way a person does (2026-11-24), unlike PlaythroughAudit which teleports:
//  - real time (no time scale), all input through PlayInput: mouse deltas turn the head at a human speed, the
//    movement axis walks the CharacterController along a path around the furniture, clicks are button presses
//  - it walks to the nearest spot from which the crosshair can reach the target, turns to it, reads the hint, clicks;
//    an inspect view is read for a moment and left with the right button, like a player
//  - it watches and logs: stuck walking, aim that does not land, waits for control, missing flags, camera inside
//    geometry, frame hitches, every caption / monologue line / flag with its time
// Output: Assets/Screenshots/human/<route>/log.tsv, summary.txt, a frame every 3 s (tNNN.png) and event frames.
// Start in play mode: HumanPlaytest.Run('A').
public class HumanPlaytest : MonoBehaviour
{
    public static HumanPlaytest Instance;
    public bool Done { get; private set; }
    public string Route { get; private set; }

    InspectController insp;
    PlayerWalker walker;
    GameFlow flow;
    CharacterController cc;
    Transform head;
    string dir;
    float t0;
    int ev;
    readonly List<string> lines = new List<string>();
    readonly Dictionary<string, int> counts = new Dictionary<string, int>();

    const float TurnSpeed = 160f;     // deg/s, an unhurried mouse
    const float Sens = 2f;            // PlayerWalker.mouseSensitivity

    public static void Run(char route)
    {
        if (Instance != null && !Instance.Done) { Debug.LogWarning("HumanPlaytest already running"); return; }
        if (Instance != null) Destroy(Instance.gameObject);
        var go = new GameObject("HumanPlaytest");
        DontDestroyOnLoad(go);
        Instance = go.AddComponent<HumanPlaytest>();
        Instance.Route = route.ToString();
        Instance.StartCoroutine(Instance.Play(route));
    }

    void OnDestroy() { PlayInput.Scripted = false; GameState.Changed -= OnFlag; }

    // ------------------------------------------------------------------ route (same order as PlaythroughAudit)
    IEnumerator Play(char r)
    {
        var p = GameObject.Find("Player");
        insp = p.GetComponent<InspectController>();
        walker = p.GetComponent<PlayerWalker>();
        flow = p.GetComponent<GameFlow>();
        cc = p.GetComponent<CharacterController>();
        head = walker.head;
        dir = "Assets/Screenshots/human/" + r;
        Directory.CreateDirectory(dir);
        foreach (var f in Directory.GetFiles(dir)) File.Delete(f);
        PlayInput.Scripted = true;
        GameState.Changed += OnFlag;
        t0 = Time.time;
        StartCoroutine(Watch());
        StartCoroutine(Periodic());

        yield return new WaitForSeconds(2f);   // looks at the title
        Log("note", "title: '게임 시작' is an OnGUI button a script cannot press: StartGame() called directly");
        flow.StartGame();
        yield return WaitControl(40f);
        yield return Shot("inside");

        yield return Click("R04_door_handle", "door_shut");
        yield return Click("P25_inner_lock_timer", "lock_on");
        yield return Click("F15_in_use_lamp", "lamp_on");
        yield return Click("F14_safelight", "safelight_on");
        yield return Idle(4.5f);
        yield return Shot("act1_start");
        yield return Click("R10_planning_board", null);
        yield return Click("D07_cropped", null);
        yield return Click("R10_plan_today", null);
        yield return Click("D13_timetable", null);
        yield return Mini("P18_film_camera", "rewind", "film_rewound");   // 2026-11-24 퍼즐 보강
        yield return Use("P02_cassette_0", "P03_cassette_recorder", "cassette_in_recorder");
        yield return Click("P12_dev_tank", "tank_opened");
        yield return Use("P04_key", "F02_desk", "desk_drawer_open");
        if (r == 'A') yield return Pick("TOOL_knife");
        // a player does not stand still: wait for the footsteps by looking round the room
        float wait = Time.time + 20f;
        while (!GameState.Has("choice1_open") && Time.time < wait) yield return Glance(1.5f);
        Log("event", GameState.Has("choice1_open") ? "choice 1 open (handle turning)" : "choice 1 never opened");
        yield return Shot("door_event");
        float openAt = Time.time;
        if (r == 'A') yield return UseHeld("R10_plan_today", "choice1_A");
        if (r == 'B') yield return Click("P06_photo_frame_broken", "choice1_B");
        if (r == 'C') yield return Click("R07_curtain_fold_3", "choice1_C");
        Log("timing", $"choice 1 reached in {Time.time - openAt:0.0} s of the 20 s window");
        yield return Idle(2f);
        yield return Shot("after_choice1");
        yield return Use("P23_safelight_filters", "F14_safelight", "filter_amber");
        yield return Idle(4.5f);
        yield return Shot("act2_start");
        yield return MixInto("P07_dev_tray_0", "tray0_filled");
        yield return MixInto("P07_dev_tray_1", "tray1_filled");
        yield return MixInto("P07_dev_tray_2", "tray2_filled");
        yield return Use("C03_water_bottle", "P07_dev_tray_3", "tray3_filled");
        yield return Use("P10_tongs_0", "P07_dev_tray_0", "tray0_tongs");
        yield return Use("P10_tongs_1", "P07_dev_tray_1", "tray1_tongs");
        yield return Use("P10_tongs_2", "P07_dev_tray_2", "print_event");
        yield return Idle(4f);
        yield return Shot("print_rising");
        openAt = Time.time;
        if (r == 'A') yield return Click("P14_light_box", "choice2_A");
        if (r == 'B') yield return Use("PRINT_surfacing", "R09_drying_line_0", "choice2_B");
        if (r == 'C') yield return Idle(13f);
        else { Log("timing", $"choice 2 reached in {Time.time - openAt:0.0} s"); yield return Idle(3f); }
        yield return Shot("after_choice2");
        yield return Mini("P26_diy_camera_kit", "pinhole", "pinhole_seen");
        yield return Click("F11_large_format_camera", "bellows_searched");
        yield return Use("P04_key_2", "F10_flat_file", "flat_file_open");
        yield return Mini("R10_planning_board", "board1", "board1_done");
        yield return Idle(4.5f);
        yield return Shot("act3_start");
        yield return Click("P14_light_box", "neg_pos_compared");
        yield return Use("FILM_cut_pieces", "F05_enlarger", "film_in_enlarger");
        yield return Mini("F05_enlarger", "enlarger", "enlarger_focused");
        yield return Use("P24_cassette_splicer", "P02_cassette_3", "cassette4_spliced");
        yield return Mini("P03_cassette_recorder", "tape", "cassette4_heard");
        yield return Mini("R10_planning_board", "board2", "board2_done");
        yield return Click("R08_bulb", "bulb_on");
        yield return Idle(2f);
        yield return Shot("bulb_on");
        openAt = Time.time;
        if (r == 'A') yield return Use("FILM_cut_pieces", "R10_plan_today", "choice3_A");
        if (r == 'B') yield return Use("P24_cassette_splicer", "F05_enlarger", "choice3_B");
        if (r == 'C') yield return Use("P18_film_camera", "F16_covered_mirror", "choice3_C");
        Log("timing", $"choice 3 reached in {Time.time - openAt:0.0} s");
        yield return Idle(1.5f);
        yield return Shot("after_choice3");
        yield return Idle(4.5f);
        yield return Shot("act4_start");
        yield return Click("F16_covered_mirror", "mirror_uncovered");
        yield return Use("P05_lighter", "P21_candle", "candle_lit");
        yield return Click("P01_safe", null, leave: false);
        yield return Shot("safe_dial");
        // the dial takes number keys too (2026-11-24): typed like a player, one digit at a time
        var dialF = typeof(GameFlow).GetField("dialOpen", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
        for (float w = 0; w < 3f && !(bool)dialF.GetValue(flow); w += Time.deltaTime) yield return null;
        if (!(bool)dialF.GetValue(flow)) Log("NO DIAL", "the safe dial did not open after clicking the safe");
        yield return new WaitForSeconds(1.2f);                 // reads the panel
        foreach (var d in "0507") { PlayInput.PressKey(KeyCode.Alpha0 + (d - '0')); yield return new WaitForSeconds(0.7f); }
        yield return Idle(1.5f);
        if (!GameState.Has("safe_open")) Log("FLAG MISSING", "safe_open after 0507");
        if (insp.Current != null) yield return LeaveInspect();
        yield return Use("NEG_three_frames", "P14_light_box", "negatives_seen");
        yield return Idle(4f);
        yield return Shot("negatives");
        yield return Idle(6f);
        yield return Shot("dawn");
        yield return Click("R04_door_handle", "door_open", leave: false);
        for (int i = 0; i < 12; i++) { yield return new WaitForSeconds(2f); yield return Shot("ending_" + i); }
        Finish();
    }

    void Finish()
    {
        var ending = typeof(GameFlow).GetField("lastEnding", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static).GetValue(null) as string;
        Log("end", "ending " + ending + ", flags " + string.Join(",", GameState.All));
        File.WriteAllLines(dir + "/log.tsv", lines);
        File.WriteAllLines(dir + "/summary.txt", new[] { $"route {Route}  ending {ending}  play time {Time.time - t0:0} s" }
            .Concat(counts.OrderByDescending(k => k.Value).Select(k => $"{k.Key}\t{k.Value}")));
        PlayInput.Scripted = false;
        Done = true;
    }

    // ------------------------------------------------------------------ actions
    IEnumerator Click(string id, string expect, bool leave = true)
    {
        yield return Approach(id);
        if (!aimOk) yield break;
        PlayInput.Press(0);
        yield return null; yield return null;
        if (expect == "door_open") yield break;      // the ending takes over: control does not come back
        yield return WaitControl(30f);
        if (insp.Current != null)
        {
            yield return new WaitForSeconds(2.5f);       // reads what is in front of him
            yield return Shot("view_" + id);
            if (leave) yield return LeaveInspect();
        }
        else yield return new WaitForSeconds(0.8f);
        if (!string.IsNullOrEmpty(expect) && !GameState.Has(expect) && expect != "door_open") Log("FLAG MISSING", $"{expect} after clicking {id}");
    }

    IEnumerator Pick(string item)
    {
        yield return Approach(item);
        if (!aimOk) yield break;
        PlayInput.Press(0);
        yield return null; yield return null;
        yield return WaitControl(10f);
        yield return new WaitForSeconds(0.6f);
        if (insp.Held == null || insp.Held.id != item) Log("PICK FAILED", $"{item} (hand: {(insp.Held != null ? insp.Held.id : "empty")})");
    }

    IEnumerator UseHeld(string target, string expect)
    {
        if (insp.Held == null) { Log("SKIP", $"use on {target}: nothing in hand"); yield break; }
        var item = insp.Held.id;
        yield return Approach(target);
        if (!aimOk) { PlayInput.Press(1); yield return null; yield break; }
        PlayInput.Press(0);
        yield return null; yield return null;
        yield return WaitControl(30f);
        yield return new WaitForSeconds(0.8f);
        if (!string.IsNullOrEmpty(expect) && !GameState.Has(expect)) Log("FLAG MISSING", $"{expect} after using {item} on {target}");
        if (insp.Held != null) { Log("STILL HOLDING", $"{insp.Held.id} after use on {target}: put back"); PlayInput.Press(1); yield return null; yield return null; }
        if (insp.Current != null) yield return LeaveInspect();
    }

    IEnumerator Use(string item, string target, string expect)
    {
        // already in the hand (the brass key comes straight into it when the tank opens, 2026-11-25)
        if (insp.Held == null || insp.Held.id != item) yield return Pick(item);
        if (insp.Held == null) { Log("SKIP", $"use {item} on {target}: pick failed"); yield break; }
        yield return UseHeld(target, expect);
    }

    // a hands-on panel: click the thing, then work the panel's buttons with the pointer (MiniPuzzles.Script)
    IEnumerator Mini(string id, string panel, string expect)
    {
        yield return Click(id, null, leave: false);
        yield return Panel(panel, expect);
        if (insp.Current != null) yield return LeaveInspect();
    }

    IEnumerator Panel(string panel, string expect)
    {
        float s = Time.time;
        for (float t = 0; t < 3f && MiniPuzzles.Instance.Current != panel; t += Time.deltaTime) yield return null;
        if (MiniPuzzles.Instance.Current != panel) { Log("NO PANEL", panel + " did not open"); yield break; }
        yield return Shot("panel_" + panel);
        yield return MiniPuzzles.Instance.Script(panel);
        if (!string.IsNullOrEmpty(expect) && !GameState.Has(expect)) Log("FLAG MISSING", $"{expect} after panel {panel}");
        for (float t = 0; t < 4f && MiniPuzzles.Open; t += Time.deltaTime) yield return null;
        Log("panel", $"{panel} solved in {Time.time - s:0.0} s");
    }

    IEnumerator MixInto(string tray, string expect)
    {
        yield return Pick("P11_graduate");
        if (insp.Held == null) yield break;
        yield return Approach("C04_chem_jug");
        if (!aimOk) { PlayInput.Press(1); yield return null; yield break; }
        PlayInput.Press(0);
        yield return null; yield return null;
        yield return Panel("mix", null);
        yield return UseHeld(tray, expect);
    }

    bool aimOk;

    // walk to a spot the target can be reached from (nearest to where he stands), turn to it, check the crosshair
    IEnumerator Approach(string id)
    {
        aimOk = false;
        yield return WaitControl(60f);
        if (insp.Current != null) yield return LeaveInspect();
        var h = Hot(id);
        if (h == null) { Log("NO HOTSPOT", id); yield break; }
        float start = Time.time;
        if (!FindStand(h, out var feet, out var look)) { Log("NO SPOT", id + ": nowhere to stand to reach it"); yield break; }
        yield return WalkTo(feet);
        yield return WaitControl(30f);
        yield return LookAt(look);
        yield return new WaitForSeconds(0.4f);           // reads the hint under the crosshair
        if (insp.Aimed != h)
        {
            var first = insp.Aimed != null ? insp.Aimed.id : "nothing";
            // a person nudges the mouse around the object until the label shows up
            var b = h.bounds;
            var tries = new[] { b.center, b.center + Vector3.up * b.extents.y * 0.6f, b.center - Vector3.up * b.extents.y * 0.5f,
                                b.center + Vector3.right * b.extents.x * 0.5f, b.center - Vector3.right * b.extents.x * 0.5f };
            foreach (var t in tries)
            {
                yield return LookAt(t);
                yield return new WaitForSeconds(0.25f);
                if (insp.Aimed == h) break;
            }
            Log(insp.Aimed == h ? "AIM FIDDLY" : "AIM FAILED", $"{id}: crosshair first showed {first}");
        }
        aimOk = insp.Aimed == h;
        Log("step", $"{id} reached in {Time.time - start:0.0} s, {(aimOk ? "aimed" : "NOT aimed")}, hand {(insp.Held != null ? insp.Held.id : "-")}");
        if (aimOk) yield return Shot("aim_" + id);
    }

    IEnumerator LeaveInspect()
    {
        PlayInput.Press(1);
        yield return null; yield return null;
        yield return WaitControl(10f);
        if (insp.Current != null) Log("STUCK IN VIEW", insp.Current.id + " did not close on right click");
    }

    // looks around the room for a while (idle player)
    IEnumerator Glance(float seconds)
    {
        var yaw = walker.transform.eulerAngles.y + Random.Range(-70f, 70f);
        var dirv = Quaternion.Euler(Random.Range(-15f, 20f), yaw, 0) * Vector3.forward;
        yield return LookAt(head.position + dirv * 2f);
        yield return new WaitForSeconds(Mathf.Max(0, seconds - 0.5f));
    }

    IEnumerator Idle(float seconds)
    {
        float end = Time.time + seconds;
        while (Time.time < end) yield return null;
    }

    IEnumerator WaitControl(float max)
    {
        float s = Time.time;
        while ((insp.Busy || !insp.enabled || (!walker.enabled && insp.Current == null)) && Time.time - s < max) yield return null;
        if (Time.time - s >= max) Log("NO CONTROL", $"waited {max} s for control");
        else if (Time.time - s > 6f) Log("long wait", $"no control for {Time.time - s:0.0} s");
    }

    // ------------------------------------------------------------------ movement
    IEnumerator LookAt(Vector3 point)
    {
        float s = Time.time;
        while (Time.time - s < 3f)
        {
            if (!walker.enabled) { yield return null; continue; }
            var d = point - head.position;
            float wantYaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg;
            float wantPitch = -Mathf.Atan2(d.y, new Vector2(d.x, d.z).magnitude) * Mathf.Rad2Deg;
            float dy = Mathf.DeltaAngle(walker.transform.eulerAngles.y, wantYaw);
            float dp = wantPitch - Pitch();
            if (Mathf.Abs(dy) < 0.6f && Mathf.Abs(dp) < 0.6f) break;
            // eases in like a hand on a mouse: fast far away, slow near the target
            float step = TurnSpeed * Time.deltaTime;
            float ty = Mathf.Clamp(dy * Mathf.Min(1f, 9f * Time.deltaTime) + Mathf.Sign(dy) * 0.05f, -step, step);
            float tp = Mathf.Clamp(dp * Mathf.Min(1f, 9f * Time.deltaTime) + Mathf.Sign(dp) * 0.05f, -step, step);
            PlayInput.Set(ty / Sens, -tp / Sens, 0, 0);
            yield return null;
        }
    }

    float Pitch() { var a = head.localEulerAngles.x; return a > 180 ? a - 360 : a; }

    IEnumerator WalkTo(Vector3 goal)
    {
        goal.y = 0;
        var path = FindPath(Flat(walker.transform.position), goal);
        if (path == null)
        {
            Log("NO PATH", $"to ({goal.x:0.0},{goal.z:0.0}) from ({walker.transform.position.x:0.0},{walker.transform.position.z:0.0}): placed there");
            walker.PlaceAndLook(goal, goal + walker.transform.forward + Vector3.up * 1.5f);
            yield break;
        }
        float totalStart = Time.time;
        foreach (var wp in path)
        {
            float lastCheck = Time.time; var lastPos = walker.transform.position; bool stuckLogged = false;
            float legStart = Time.time;
            while (Vector3.Distance(Flat(walker.transform.position), wp) > 0.1f)
            {
                if (!walker.enabled) { yield return null; legStart += Time.deltaTime; continue; }
                var d = wp - Flat(walker.transform.position);
                float wantYaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg;
                float dy = Mathf.DeltaAngle(walker.transform.eulerAngles.y, wantYaw);
                float step = TurnSpeed * Time.deltaTime;
                float ty = Mathf.Clamp(dy, -step, step);
                float tp = Mathf.Clamp(12f - Pitch(), -step * 0.5f, step * 0.5f);   // eyes a little down while walking
                float fwd = Mathf.Abs(dy) < 30f ? Mathf.Clamp01(d.magnitude / 0.3f + 0.3f) : 0f;
                float side = 0f;
                if (Time.time - lastCheck > 1.2f)
                {
                    if (Vector3.Distance(walker.transform.position, lastPos) < 0.06f && fwd > 0)
                    {
                        if (!stuckLogged) { Log("STUCK", $"walking near ({walker.transform.position.x:0.00},{walker.transform.position.z:0.00}) toward ({wp.x:0.00},{wp.z:0.00})"); stuckLogged = true; }
                    }
                    lastCheck = Time.time; lastPos = walker.transform.position;
                }
                if (stuckLogged) side = Mathf.Sin(Time.time * 3f);     // wiggles sideways like a player sliding off an edge
                if (Time.time - legStart > 10f)
                {
                    Log("STUCK HARD", $"could not reach ({wp.x:0.00},{wp.z:0.00}) in 10 s: placed there");
                    walker.PlaceAndLook(wp, head.position + walker.transform.forward);
                    break;
                }
                PlayInput.Set(ty / Sens, -tp / Sens, side, fwd);
                yield return null;
            }
        }
        float took = Time.time - totalStart;
        count("walk seconds", Mathf.RoundToInt(took));
    }

    static Vector3 Flat(Vector3 v) => new Vector3(v.x, 0, v.z);

    // A* on a 10 cm grid of spots the body fits in, then straightened where the straight line is clear
    const float Cell = 0.1f, X0 = -2.2f, X1 = 2.2f, Z0 = -2.95f, Z1 = 2.95f;
    static int NX => Mathf.RoundToInt((X1 - X0) / Cell) + 1;
    static int NZ => Mathf.RoundToInt((Z1 - Z0) / Cell) + 1;
    static (int, int) C(Vector3 v) => (Mathf.Clamp(Mathf.RoundToInt((v.x - X0) / Cell), 0, NX - 1), Mathf.Clamp(Mathf.RoundToInt((v.z - Z0) / Cell), 0, NZ - 1));

    bool[,] FreeGrid()
    {
        int nx = NX, nz = NZ;
        var free = new bool[nx, nz];
        bool was = cc.enabled; cc.enabled = false; Physics.SyncTransforms();
        float rad = cc.radius + 0.01f;
        for (int i = 0; i < nx; i++)
            for (int k = 0; k < nz; k++)
            {
                var f = new Vector3(X0 + i * Cell, 0, Z0 + k * Cell);
                free[i, k] = !Physics.CheckCapsule(f + Vector3.up * (rad + 0.2f), f + Vector3.up * 1.48f, rad, ~0, QueryTriggerInteraction.Ignore);
            }
        cc.enabled = was;
        return free;
    }

    // cells the body can walk to from where it stands (pockets closed off by furniture are not)
    bool[,] Reachable()
    {
        var free = FreeGrid();
        int nx = NX, nz = NZ;
        var r = new bool[nx, nz];
        var s = Nearest(free, C(walker.transform.position), nx, nz);
        if (s.Item1 < 0) return r;
        var q = new Queue<(int, int)>(); q.Enqueue(s); r[s.Item1, s.Item2] = true;
        while (q.Count > 0)
        {
            var c = q.Dequeue();
            for (int dx = -1; dx <= 1; dx++)
                for (int dz = -1; dz <= 1; dz++)
                {
                    int x = c.Item1 + dx, z = c.Item2 + dz;
                    if (x < 0 || z < 0 || x >= nx || z >= nz || r[x, z] || !free[x, z]) continue;
                    if (dx != 0 && dz != 0 && (!free[c.Item1 + dx, c.Item2] || !free[c.Item1, c.Item2 + dz])) continue;
                    r[x, z] = true; q.Enqueue((x, z));
                }
        }
        return r;
    }

    List<Vector3> FindPath(Vector3 from, Vector3 to)
    {
        computeFrame = Time.frameCount;
        int nx = NX, nz = NZ;
        var free = FreeGrid();
        Vector3 P((int, int) c) => new Vector3(X0 + c.Item1 * Cell, 0, Z0 + c.Item2 * Cell);
        var s = Nearest(free, C(from), nx, nz); var g = Nearest(free, C(to), nx, nz);
        if (s.Item1 < 0 || g.Item1 < 0) return null;
        var open = new SortedSet<(float, int, int, int)>();
        var cost = new Dictionary<(int, int), float> { [s] = 0 };
        var prev = new Dictionary<(int, int), (int, int)>();
        int uid = 0;
        open.Add((0, uid++, s.Item1, s.Item2));
        bool found = false;
        while (open.Count > 0)
        {
            var cur = open.Min; open.Remove(cur);
            var c = (cur.Item3, cur.Item4);
            if (c == g) { found = true; break; }
            for (int dx = -1; dx <= 1; dx++)
                for (int dz = -1; dz <= 1; dz++)
                {
                    if (dx == 0 && dz == 0) continue;
                    var n = (c.Item1 + dx, c.Item2 + dz);
                    if (n.Item1 < 0 || n.Item2 < 0 || n.Item1 >= nx || n.Item2 >= nz || !free[n.Item1, n.Item2]) continue;
                    if (dx != 0 && dz != 0 && (!free[c.Item1 + dx, c.Item2] || !free[c.Item1, c.Item2 + dz])) continue;
                    float nc = cost[c] + (dx != 0 && dz != 0 ? 1.414f : 1f);
                    if (cost.TryGetValue(n, out var old) && old <= nc) continue;
                    cost[n] = nc; prev[n] = c;
                    float hh = Vector2.Distance(new Vector2(n.Item1, n.Item2), new Vector2(g.Item1, g.Item2));
                    open.Add((nc + hh, uid++, n.Item1, n.Item2));
                }
        }
        if (!found) return null;
        var cells = new List<(int, int)> { g };
        while (cells[cells.Count - 1] != s) cells.Add(prev[cells[cells.Count - 1]]);
        cells.Reverse();
        // straighten
        var pts = new List<Vector3>();
        int a = 0;
        while (a < cells.Count - 1)
        {
            int b = cells.Count - 1;
            while (b > a + 1 && !Clear(free, cells[a], cells[b])) b--;
            pts.Add(P(cells[b])); a = b;
        }
        if (pts.Count > 0) pts[pts.Count - 1] = to;   // the exact spot found for the target
        return pts;
    }

    static bool Clear(bool[,] free, (int, int) a, (int, int) b)
    {
        int steps = Mathf.CeilToInt(Vector2.Distance(new Vector2(a.Item1, a.Item2), new Vector2(b.Item1, b.Item2)) * 2);
        for (int i = 0; i <= steps; i++)
        {
            float t = steps == 0 ? 0 : (float)i / steps;
            int x = Mathf.RoundToInt(Mathf.Lerp(a.Item1, b.Item1, t)), z = Mathf.RoundToInt(Mathf.Lerp(a.Item2, b.Item2, t));
            if (!free[x, z]) return false;
        }
        return true;
    }

    static (int, int) Nearest(bool[,] free, (int, int) c, int nx, int nz)
    {
        for (int r = 0; r < 8; r++)
            for (int i = -r; i <= r; i++)
                for (int k = -r; k <= r; k++)
                {
                    int x = c.Item1 + i, z = c.Item2 + k;
                    if (x >= 0 && z >= 0 && x < nx && z < nz && free[x, z]) return (x, z);
                }
        return (-1, -1);
    }

    // a floor spot from which the crosshair lands on the target: prefers 0.8-1.6 m away and close to where he is
    int computeFrame = -10;

    bool FindStand(Hotspot h, out Vector3 feet, out Vector3 look)
    {
        computeFrame = Time.frameCount;
        feet = look = Vector3.zero;
        var b = h.bounds;
        var parts = FindObjectsByType<HotspotPart>(FindObjectsSortMode.None).Where(q => q.owner == h)
            .Select(q => q.GetComponent<Renderer>()).Where(r => r != null).ToList();
        if (parts.Count > 0) { b = parts[0].bounds; foreach (var r in parts) b.Encapsulate(r.bounds); }
        bool was = cc.enabled; cc.enabled = false; Physics.SyncTransforms();
        var me = Flat(walker.transform.position);
        cc.enabled = was;
        var reach = Reachable();
        cc.enabled = false; Physics.SyncTransforms();
        int unreachable = 0;
        float best = float.MaxValue;
        var targets = new[] { b.center, b.center + Vector3.up * b.extents.y * 0.5f, b.center - Vector3.up * b.extents.y * 0.4f };
        float rad = cc.radius + 0.01f;
        for (float x = -2.0f; x <= 2.0f; x += 0.1f)
            for (float z = -2.8f; z <= 2.8f; z += 0.1f)
            {
                var f = new Vector3(x, 0, z);
                if (Physics.CheckCapsule(f + Vector3.up * (rad + 0.2f), f + Vector3.up * 1.48f, rad, ~0, QueryTriggerInteraction.Ignore)) continue;
                var eye = f + Vector3.up * 1.6f;
                foreach (var t in targets)
                {
                    var d = t - eye;
                    if (d.magnitude > 2.1f) continue;
                    if (InspectController.Aim(new Ray(eye, d.normalized), 2.2f) != h) continue;
                    var cf = C(f);
                    if (!reach[cf.Item1, cf.Item2]) { unreachable++; continue; }
                    float score = Mathf.Abs(d.magnitude - 1.2f) + Mathf.Max(0, -d.normalized.y - 0.85f) * 3f + Vector3.Distance(f, me) * 0.35f;
                    if (score < best) { best = score; feet = f; look = t; }
                }
            }
        cc.enabled = was;
        if (best == float.MaxValue && unreachable > 0) Log("UNREACHABLE", $"{h.id}: it can only be clicked from spots the body cannot walk to");
        return best < float.MaxValue;
    }

    static Hotspot Hot(string id) { var g = GameObject.Find("HOT_" + id); return g != null ? g.GetComponent<Hotspot>() : null; }

    void Dial(char d)
    {
        var f = typeof(GameFlow).GetField("dialInput", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
        var s = (string)f.GetValue(flow) + d;
        f.SetValue(flow, s);
        if (s.Length == 4) typeof(GameFlow).GetMethod("TryDial", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance).Invoke(flow, null);
    }

    // ------------------------------------------------------------------ watching
    void OnFlag(string f) => Log("flag", f);

    void Log(string kind, string msg)
    {
        lines.Add($"{Time.time - t0:000.0}\t{kind}\t{msg}");
        if (kind != "flag" && kind != "caption" && kind != "mono" && kind != "step") count(kind, 1);
        if (kind == kind.ToUpperInvariant()) StartCoroutine(Shot("E_" + kind.Replace(' ', '_')));
    }

    void count(string k, int n) { counts.TryGetValue(k, out var v); counts[k] = v + n; }

    IEnumerator Watch()
    {
        var capF = typeof(GameFlow).GetField("captions", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
        var monoF = typeof(GameFlow).GetField("monoLine", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
        var seen = new HashSet<string>();
        string lastMono = "";
        bool inside = false;
        var mask = ~LayerMask.GetMask("Hotspot");
        while (!Done)
        {
            if (flow == null) { yield return null; continue; }
            var caps = capF.GetValue(flow) as List<(string text, float until)>;
            if (caps != null)
            {
                foreach (var c in caps) if (seen.Add(c.text + c.until.ToString("0.0"))) Log("caption", c.text);
            }
            var m = monoF.GetValue(flow) as string;
            if (!string.IsNullOrEmpty(m) && m != lastMono) { Log("mono", m); lastMono = m; }
            // frames where this tool itself ran its path / stand-spot search are not the game's hitches
            if (Time.deltaTime > 0.1f && Time.time - t0 > 3f && Time.frameCount - computeFrame > 1) { count("hitch >100ms", 1); lines.Add($"{Time.time - t0:000.0}	hitch	{Time.deltaTime * 1000f:0} ms, act {flow.Act}, rig {ActRig.Current}"); }
            var cam = insp != null ? insp.cam : null;
            if (cam != null && walker.enabled)
            {
                var hits = Physics.OverlapSphere(cam.transform.position, 0.08f, mask, QueryTriggerInteraction.Ignore)
                    .Where(c => c.transform.root.name != "Player").ToArray();
                bool now = hits.Length > 0;
                if (now && !inside) Log("CAMERA IN GEOMETRY", string.Join(",", hits.Select(c => c.name).Take(3)));
                inside = now;
            }
            yield return null;
        }
    }

    IEnumerator Periodic()
    {
        while (!Done)
        {
            yield return new WaitForSeconds(3f);
            yield return Capture($"t{Time.time - t0:0000}.png");
        }
    }

    IEnumerator Shot(string name) => Capture($"e{++ev:000}_{Time.time - t0:0000}_{name}.png");

    IEnumerator Capture(string file)
    {
        yield return new WaitForEndOfFrame();
        ScreenCapture.CaptureScreenshot(Path.Combine(dir, file));
    }
}
