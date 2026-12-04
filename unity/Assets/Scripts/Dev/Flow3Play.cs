using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;

// Dev (2026-11-29): a scripted player for the 3판 flow (Flow3 + steps3.json). It plays through the player's own
// inputs (PlayInput: it stands where the dot really lands on the thing, presses the left button, holds and moves the
// mouse for the four hand movements), takes a Game-view picture at every act, and writes what was said to log.tsv.
// Pictures and log: Assets/Screenshots/flow3_v3/<run>/NN_<step>_<what>.png  (flow3/ holds the first runs on the old room)
//
//   Flow3Play.Run("A", "title; start; auto end")            play mode must be on; commands separated by ';'
//   Flow3Play.Busy / Flow3Play.Status                       still playing? / the last lines of the log
// Commands:
//   title                 wait for the title, take a picture
//   start                 the title's start (GameFlow.StartGame)
//   auto KEY              do whatever each act waits for until step KEY begins ("end": until an ending reloads the scene)
//   click ID              stand, aim, press on a thing            clicks ID N: N times, 1.5 s apart
//   fixfan                the real k-05 route: the dead switch (mother's note comes up), the dust cover, the breaker
//                         box (its door), the lever.   fixfan early: the lever before the cover first (it falls again)
//   wait S / shot NAME / esc / key F9 / scale X (Time.timeScale) / skipintro (a click during the stairs)
//   below V               wait until the intoxication is under V
//   opt NAME              crank=nobutton | wind=fast | focus=miss | noprint (ignore the option) for the next gestures
public class Flow3Play : MonoBehaviour
{
    static Flow3Play inst;
    public static bool Busy => inst != null && inst.busy;
    public static string Status => inst == null ? "not started" : string.Join("\n", inst.log.Skip(Mathf.Max(0, inst.log.Count - 25)));
    static string StatusFile => Application.isEditor ? "Temp/flow3play_status.txt" : Path.Combine(Application.persistentDataPath, "flow3play_status.txt");
    public static string Root = "Assets/Screenshots/flow3_v5/";      // test shots: set to "Temp/t/"

    bool busy;
    string dir, run;
    int shotN;
    float t0;
    readonly List<string> log = new List<string>();
    readonly HashSet<string> opts = new HashSet<string>();
    InspectController insp; PlayerWalker walker; GameFlow flow; GameMenu menu;
    Flow3 F => Flow3.Instance;

    public static string Run(string runName, string script)
    {
        if (!Application.isPlaying) return "enter play mode first";
        if (inst == null)
        {
            inst = new GameObject("Flow3Play").AddComponent<Flow3Play>();
            DontDestroyOnLoad(inst.gameObject);
        }
        if (inst.busy) return "busy";
        Application.runInBackground = true;
        Sfx.Played -= inst.OnSound; Sfx.Played += inst.OnSound;      // every sound goes into the log: which step played what
        PlayInput.Scripted = true;
        Flow3.HideDevHud = true;                                     // no dev line in the pictures
        if (inst.run != runName) { inst.run = runName; inst.shotN = 0; inst.log.Clear(); inst.t0 = Time.realtimeSinceStartup; }
        inst.dir = Root + runName;
        Directory.CreateDirectory(inst.dir);
        inst.StartCoroutine(inst.Play(script));
        return "started " + runName;
    }

    void OnSound(string name, float vol, bool mem, bool room)
    {
        if (name == "muffle" || dir == null) return;
        Note("sfx", name + "	" + vol.ToString("0.00"));
    }

    bool Grab()
    {
        var p = GameObject.Find("Player");
        if (p == null) return false;
        insp = p.GetComponent<InspectController>(); walker = p.GetComponent<PlayerWalker>(); flow = p.GetComponent<GameFlow>(); menu = p.GetComponent<GameMenu>();
        return insp != null;
    }

    void Note(string kind, string text)
    {
        string step = F != null && F.Running ? (F.TopKey != "" ? F.TopKey : F.StepKey) + "/" + F.ActIndex : "-";
        string l = $"{Time.realtimeSinceStartup - t0:0.0}\t{step}\t{(F != null ? F.Intox.ToString("0.00") : "")}\t{kind}\t{text}";
        log.Add(l);
        File.AppendAllText(Path.Combine(dir, "log.tsv"), l + "\n");
    }

    IEnumerator Play(string script)
    {
        busy = true;
        File.WriteAllText(StatusFile, "BUSY " + run);
        foreach (var raw in script.Split(';'))
        {
            var c = raw.Trim().Split(new[] { ' ' }, System.StringSplitOptions.RemoveEmptyEntries);
            if (c.Length == 0) continue;
            if (insp == null) { for (int i = 0; i < 600 && !Grab(); i++) yield return null; }
            Note("cmd", raw.Trim());
            switch (c[0])
            {
                case "title":
                    for (float t = 0; t < 20f && (flow == null || !flow.TitleOpen); t += Time.unscaledDeltaTime) { if (flow == null) Grab(); yield return null; }
                    // a-01: white paper -> the room (4 s) -> title (3.6 s) -> menu (5.0 s)
                    yield return new WaitForSecondsRealtime(0.8f); yield return Shot("title_paper");
                    yield return new WaitForSecondsRealtime(1.6f); yield return Shot("title_coming");
                    yield return new WaitForSecondsRealtime(2.2f); yield return Shot("title_words");
                    yield return new WaitForSecondsRealtime(2.6f);
                    Note("state", "title open " + (flow != null && flow.TitleOpen) + ", remembered ending '" + Flow3.LastEnding + "'");
                    yield return Shot("title");
                    break;
                case "start":
                    flow.StartGame();
                    yield return new WaitForSecondsRealtime(0.3f); yield return Shot("start_red");
                    for (float t = 0; t < 10f && (F == null || !F.Running); t += Time.unscaledDeltaTime) yield return null;
                    break;
                case "auto": yield return Auto(c.Length > 1 ? c[1] : "end"); break;
                case "click": yield return Click(c[1], true); break;
                case "scroll": yield return Scroll(c[1], c.Length > 2 ? int.Parse(c[2]) : 1); break;
                case "wheel":      // the wheel alone, wherever the eye is (2026-12-01: the first winding ignored it until the eye moved)
                    for (int i = 0; i < int.Parse(c[1]); i++) { PlayInput.SetScroll(1f); yield return null; yield return null; yield return new WaitForSeconds(0.3f); }
                    Note("wheel", "x" + c[1] + " count " + (F != null ? F.CountNow.ToString() : "-") + " gesture " + (F != null ? F.WaitHow : "-"));
                    break;
                case "clicks":
                    for (int i = 0; i < int.Parse(c[2]); i++) { yield return Click(c[1], true); yield return new WaitForSeconds(1.5f); yield return Shot("after_" + c[1] + "_" + (i + 1)); }
                    break;
                case "fixfan":
                    yield return Click("N03_fan_switch", true);
                    yield return new WaitForSeconds(3.2f); yield return Shot("fan_note");
                    yield return Quiet(14f);
                    if (c.Length > 1 && c[1] == "early")       // the wrong order: box, lever (falls again), then the cover
                    {
                        yield return Click("N04_breaker_box", true);
                        yield return new WaitForSeconds(1.2f); yield return Shot("breaker_open");
                        yield return Click("N04_breaker_box", true);
                        yield return new WaitForSeconds(2.2f); yield return Shot("breaker_fails");
                        yield return Quiet(12f);
                    }
                    yield return Click("N02_fan_cover", true);
                    yield return new WaitForSeconds(0.6f); yield return Shot("fan_cover_dust");
                    yield return new WaitForSeconds(1.6f); yield return Shot("fan_cover_off");
                    yield return Quiet(8f);
                    if (!GameState.Has("breaker_open"))
                    {
                        yield return Click("N04_breaker_box", true);
                        yield return new WaitForSeconds(1.2f); yield return Shot("breaker_open");
                    }
                    yield return Click("N04_breaker_box", true);
                    yield return new WaitForSeconds(2.5f); yield return Shot("breaker_up");
                    yield return LookAt("N01_fan", 1.3f);
                    yield return new WaitForSeconds(0.8f); yield return Shot("fan_turning");
                    yield return Quiet(12f);
                    Note("state", "fan_fixed " + GameState.Has("fan_fixed"));
                    break;
                case "look": yield return LookAt(c[1], c.Length > 2 ? float.Parse(c[2], System.Globalization.CultureInfo.InvariantCulture) : 1.2f); yield return Shot("look_" + c[1]); break;
                case "closeup":       // closeup NAME px,py,pz tx,ty,tz [fov]: a still from a camera of its own (no UI)
                    Room3Shots.Shoot(dir + "/closeups", $"{++shotN:000}_{c[1]}|{c[2]}|{c[3]}|{(c.Length > 4 ? c[4] : "40")}");
                    Note("shot", "closeups/" + c[1]);
                    break;
                case "watch":         // watch NAME px,py,pz tx,ty,tz [fov]: that still every 0.6 s until "unwatch"
                    watchView = $"|{c[2]}|{c[3]}|{(c.Length > 4 ? c[4] : "40")}"; watchName = c[1]; watchNext = 0f;
                    break;
                case "unwatch": watchView = null; break;
                case "ptr": PlayInput.SetPointer(new Vector2(float.Parse(c[1], System.Globalization.CultureInfo.InvariantCulture) * Screen.width, (1f - float.Parse(c[2], System.Globalization.CultureInfo.InvariantCulture)) * Screen.height)); break;      // ptr 0.33 0.52: the pointer, fractions from the top left
                case "settings": if (menu != null) menu.OpenSettings(); break;
                case "rwait": yield return new WaitForSecondsRealtime(float.Parse(c[1], System.Globalization.CultureInfo.InvariantCulture)); break;
                case "wait": yield return new WaitForSeconds(float.Parse(c[1], System.Globalization.CultureInfo.InvariantCulture)); break;
                case "shot": yield return Shot(c[1]); break;
                case "esc": PlayInput.PressEscape(); yield return null; yield return null; Note("state", "menu paused " + (menu != null && menu.Paused)); break;
                case "key": PlayInput.PressKey((KeyCode)System.Enum.Parse(typeof(KeyCode), c[1])); yield return null; yield return null; break;
                case "scale": Time.timeScale = float.Parse(c[1], System.Globalization.CultureInfo.InvariantCulture); break;
                case "skipintro":
                    for (float t = 0; t < 60f && F.TopKey != "a-05"; t += Time.deltaTime) yield return null;
                    yield return new WaitForSeconds(2.5f);
                    yield return Shot("intro_stairs");
                    PlayInput.Press(0); yield return null; yield return null;
                    Note("state", "clicked during the stairs");
                    break;
                case "below":
                    {
                        float v = float.Parse(c[1], System.Globalization.CultureInfo.InvariantCulture);
                        for (float t = 0; t < 900f && F.Intox >= v; t += Time.deltaTime) yield return null;
                        Note("state", "intox now " + F.Intox.ToString("0.00"));
                    }
                    break;
                case "opt": opts.Add(c[1]); break;
                default: Note("ERR", "unknown command " + c[0]); break;
            }
        }
        PlayInput.Hold(false);
        Note("cmd", "DONE");
        // 2026-12-05 (user: "조작안됨"): the script is through, so the mouse and keys are the person's again
        PlayInput.Scripted = false; PlayInput.Hold(false);
        File.WriteAllText(StatusFile, "DONE " + run);
        busy = false;
    }

    // ------------------------------------------------------------------ what is said (for the log)
    static readonly System.Reflection.BindingFlags NP = System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance;
    string lastMono = "", lastObj = "", lastStep = "";
    int lastNews; float saidAt, lastSay; bool sayDue, autoOn;
    readonly HashSet<string> capsSeen = new HashSet<string>();
    readonly HashSet<object> voicesSeen = new HashSet<object>();
    bool picShot;
    string watchView, watchName; float watchNext; int watchN;
    void LateUpdate()
    {
        if (!busy || watchView == null || Time.time < watchNext) return;
        watchNext = Time.time + 0.6f;
        Room3Shots.Shoot(dir + "/watch", $"{watchName}_{++watchN:000}{watchView}", 640, 360, 1);
    }

    void Update()
    {
        if (!busy || flow == null || F == null) return;
        var monoF = typeof(GameFlow).GetField("monoLine", NP); var untilF = typeof(GameFlow).GetField("monoUntil", NP);
        var kindF = typeof(GameFlow).GetField("monoKind", NP); var whoF = typeof(GameFlow).GetField("monoWho", NP);
        if (monoF.GetValue(flow) is string ml && !string.IsNullOrEmpty(ml) && (float)untilF.GetValue(flow) > Time.time && ml + untilF.GetValue(flow) != lastMono)
        { lastMono = ml + untilF.GetValue(flow); saidAt = Time.time; sayDue = true; Note("line:" + kindF.GetValue(flow) + (whoF.GetValue(flow) is string w && w != null ? ":" + w : ""), ml); }
        if (typeof(GameFlow).GetField("captions", NP).GetValue(flow) is IEnumerable caps)
            foreach (var c in caps)
            {
                var t = c.GetType().GetField("Item1").GetValue(c) as string; var u = c.GetType().GetField("Item2").GetValue(c);
                if (!string.IsNullOrEmpty(t) && capsSeen.Add(t + "@" + u)) Note("caption", t);
            }
        if (typeof(Flow3).GetField("voices", NP).GetValue(F) is IEnumerable vs)
            foreach (var v in vs) if (voicesSeen.Add(v)) { saidAt = Time.time; sayDue = true; Note("voice", v.GetType().GetField("text").GetValue(v) as string); }
        if ((F.Objective ?? "") != lastObj) { lastObj = F.Objective ?? ""; Note("objective", lastObj); }
        if (F.NewsCount != lastNews) { lastNews = F.NewsCount; saidAt = Time.time; sayDue = true; Note("news", "lines " + lastNews); }
        if (sayDue && autoOn && Time.time - saidAt > 0.9f && Time.time - lastSay > 1.6f) { sayDue = false; lastSay = Time.time; StartCoroutine(Shot("say")); }
        if (F.StepKey != lastStep) { lastStep = F.StepKey; Note("STEP", lastStep); }
        if (F.PicUp && !picShot) { picShot = true; StartCoroutine(Shot("snapshot")); }
        if (!F.PicUp) picShot = false;
    }

    // ------------------------------------------------------------------ pictures
    IEnumerator Shot(string what)
    {
        string step = F != null && F.Running ? (F.TopKey != "" ? F.TopKey : F.StepKey) : "x";
        string file = $"{++shotN:000}_{step.Replace('#', 'p')}_{what}.jpg";      // v5: jpg (quality 85) to keep the commits small
        yield return new WaitForEndOfFrame();
        var tx = ScreenCapture.CaptureScreenshotAsTexture();
        if (tx != null) { File.WriteAllBytes(Path.Combine(dir, file), tx.EncodeToJPG(85)); Destroy(tx); }
        yield return null;
        Note("shot", file);
    }

    // wait until nothing is being said (or `max` seconds)
    IEnumerator Quiet(float max)
    {
        for (float t = 0; t < max && flow != null && (flow.LineBusy || (F != null && F.ExtraBusy && F.WaitTarget == "")); t += Time.deltaTime) yield return null;
    }

    // ------------------------------------------------------------------ standing and aiming (as PlaythroughAudit does)
    static Hotspot Hot(string id) => FindObjectsByType<Hotspot>(FindObjectsSortMode.None).FirstOrDefault(h => h.id == id);

    bool FindStand(Hotspot h, out Vector3 feet, out Vector3 look, out float dist)
    {
        feet = look = Vector3.zero; dist = 0;
        var b = h.bounds;
        var parts = FindObjectsByType<HotspotPart>(FindObjectsSortMode.None).Where(q => q.owner == h).ToList();
        var rs = parts.Select(q => q.GetComponent<Renderer>()).Where(r => r != null).ToList();
        if (rs.Count > 0) { b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds); }
        else { var cs = parts.Select(q => q.GetComponent<Collider>()).Where(c => c != null && c.enabled).ToList(); if (cs.Count > 0) { b = cs[0].bounds; foreach (var c in cs) b.Encapsulate(c.bounds); } }
        var cc = walker.GetComponent<CharacterController>();
        bool was = cc.enabled; cc.enabled = false;
        Physics.SyncTransforms();
        float eyeH = walker.head.localPosition.y, best = float.MaxValue, maxUp = Mathf.Sin(walker.pitchLimit * Mathf.Deg2Rad);
        var targets = new[] { b.center, b.center + Vector3.up * b.extents.y * 0.5f, b.center - Vector3.up * b.extents.y * 0.4f };
        var reach = Walkable();
        for (float x = -2.0f; x <= 2.0f; x += 0.1f)
            for (float z = -2.8f; z <= 2.8f; z += 0.1f)
            {
                var f = new Vector3(x, 0, z);
                if (!reach.Contains((Mathf.RoundToInt(x * 10), Mathf.RoundToInt(z * 10)))) continue;
                var eye = f + Vector3.up * eyeH;
                foreach (var t in targets)
                {
                    var d = t - eye;
                    if (d.magnitude > insp.reach - 0.1f || Mathf.Abs(d.normalized.y) > maxUp) continue;
                    if (InspectController.Aim(new Ray(eye, d.normalized), insp.reach) != h) continue;
                    float score = Mathf.Abs(d.magnitude - 1.2f) + Mathf.Max(0, Mathf.Abs(d.normalized.y) - 0.85f) * 3f;
                    if (score < best) { best = score; feet = f; look = t; dist = d.magnitude; }
                }
            }
        cc.enabled = was;
        return best < float.MaxValue;
    }

    // floor cells (10 cm) the body fits on and can walk to from where the game puts him after the door is shut
    HashSet<(int, int)> Walkable()
    {
        bool Free(int i, int k)
        {
            var f = new Vector3(i / 10f, 0, k / 10f);
            return !Physics.CheckCapsule(f + Vector3.up * 0.43f, f + Vector3.up * 1.48f, 0.22f, ~0, QueryTriggerInteraction.Ignore);
        }
        var seen = new HashSet<(int, int)>();
        var q = new Queue<(int, int)>();
        foreach (var s0 in new[] { (-6, -16), (0, 5), (0, 10), (0, -10) }) if (Free(s0.Item1, s0.Item2)) { q.Enqueue(s0); seen.Add(s0); break; }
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
    public static int WalkableCells() { if (inst == null || inst.walker == null) return -1; var cc = inst.walker.GetComponent<CharacterController>(); bool was = cc.enabled; cc.enabled = false; Physics.SyncTransforms(); int n = inst.Walkable().Count; cc.enabled = was; return n; }

    // stand `dist` metres from a room node on the side of the middle of the room and look at it (no click)
    IEnumerator LookAt(string node, float dist)
    {
        for (int i = 0; i < 600 && (insp.Busy || !walker.enabled || (F != null && F.ShotOn)); i++) yield return null;
        var t = GameFlow.RoomNode(node);
        var rs = t != null ? t.GetComponentsInChildren<Renderer>() : new Renderer[0];
        if (rs.Length == 0) { Note("FAIL", "look: no node " + node); yield break; }
        var b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds);
        var dir = new Vector3(-b.center.x, 0f, -b.center.z).normalized;
        var feet = new Vector3(b.center.x, 0f, b.center.z) + dir * dist;
        var cc = walker.GetComponent<CharacterController>(); bool was = cc.enabled; cc.enabled = false;
        Physics.SyncTransforms();
        var reach = Walkable();
        cc.enabled = was;
        (int, int) best = (0, 0); float bd = float.MaxValue;
        foreach (var cell in reach) { float d = (new Vector3(cell.Item1 / 10f, 0, cell.Item2 / 10f) - feet).sqrMagnitude; if (d < bd) { bd = d; best = cell; } }
        walker.PlaceAndLook(new Vector3(best.Item1 / 10f, 0f, best.Item2 / 10f), b.center);
        yield return null; yield return null;
        walker.PlaceAndLook(walker.transform.position, b.center);
        yield return null; yield return null;
    }

    // stand, aim, (picture), press. Returns through `clicked`.
    bool clicked;
    // scroll ID N: aim at the thing like a click, then turn the wheel N notches 0.3 s apart (2026-11-30: winding by wheel)
    IEnumerator Scroll(string id, int n)
    {
        yield return Click(id, true, false);
        for (int i = 0; i < n; i++) { PlayInput.SetScroll(1f); yield return null; yield return null; yield return new WaitForSeconds(0.3f); }
        Note("scroll", $"{id} x{n}");
    }

    IEnumerator Click(string id, bool shot, bool press = true)
    {
        clicked = false;
        if (insp.Current != null) { PlayInput.Press(0); yield return null; yield return null; for (int i = 0; i < 300 && (insp.Busy || insp.Current != null); i++) yield return null; }
        // a framed shot is still gliding back to the head: the dot is not where the head points yet
        // 2026-12-04 (user: "트레이를 또 안흔듦"): in a full run the framing of the step before (h-01's tray, d-04's tank)
        // is still on when the next act starts, so Flow3 never marks it as the act's held view; the bot waited the whole
        // 1200 frames (~40 s) for that mark. A framing that already has the target under the dot is the player's to press.
        var h = Hot(id);
        if (h == null) { Note("FAIL", "no hotspot " + id); yield break; }
        float aimWait = Time.time;
        for (int i = 0; i < 1200 && (insp.Busy || !insp.enabled || !walker.enabled || (F != null && F.ShotOn && !F.ViewHeld && insp.Aimed != h)); i++) yield return null;
        if (Time.time - aimWait > 6f) Note("IDLE", $"waited {Time.time - aimWait:0.0} s for the framing before aiming at {id}");
        if (F != null && (F.ViewHeld || (F.ShotOn && insp.Aimed == h)))
        {
            // the act holds its own framing (e-01): the dot is the framing's centre, press there as a player would
            // 2026-11-30: a framing now turns the head first, then glides (up to ~3 s from across the room)
            for (float t = 0; t < 4f && insp.Aimed != h; t += Time.deltaTime) yield return null;
            Note("aim", $"{id} in the held view -> aimed {(insp.Aimed != null ? insp.Aimed.id : "none")}");
            if (insp.Aimed != h) { Note("FAIL", "aim mismatch in held view " + id); yield return Shot("aimfail_" + id); yield break; }
            if (shot) { yield return new WaitForSeconds(0.35f); yield return Shot("aim_" + id); }
            if (!press) yield break;
            PlayInput.Press(0);
            yield return null; yield return null;
            clicked = true;
            yield break;
        }
        if (!FindStand(h, out var feet, out var look, out var dist)) { Note("FAIL", "no standing spot from which " + id + " can be aimed at"); yield return Shot("nostand_" + id); yield break; }
        walker.PlaceAndLook(feet, look);
        yield return null; yield return null;
        walker.PlaceAndLook(walker.transform.position, look);
        yield return null; yield return null; yield return null;
        string aimed = insp.Aimed != null ? insp.Aimed.id : "none";
        string label = insp.Aimed != null && F != null ? F.LabelFor(insp.Aimed) : null;
        Note("aim", $"{id} from ({feet.x:0.0},{feet.z:0.0}) dist {dist:0.00} pitch {-Mathf.Asin((look - (feet + Vector3.up * walker.head.localPosition.y)).normalized.y) * Mathf.Rad2Deg:0} -> aimed {aimed} label '{label}' action {(F != null && insp.Aimed != null && F.ActionFor(insp.Aimed) != null)}");
        if (insp.Aimed != h) { Note("FAIL", "aim mismatch " + id + " -> " + aimed); yield return Shot("aimfail_" + id); yield break; }
        if (shot) { yield return new WaitForSeconds(0.35f); yield return Shot("aim_" + id); }
        if (!press) yield break;
        PlayInput.Press(0);
        yield return null; yield return null;
        clicked = true;
    }

    // ------------------------------------------------------------------ playing by the table
    Vector3? waitFrom; float waitYaw, waitBegan;
    // 2026-12-04 (user, from the video: "기다릴 때 막 이상하게 움직임. 그냥 돌아다닐 수는 없나"): during a timer the scripted
    // player used to walk forward, stop, walk backward and turn back and forth every 3 s. Now it walks like a person
    // killing time: to a few things in the room in turn, stops before each, turns to look at it a while, then moves on.
    readonly List<Vector3> wStand = new List<Vector3>(), wLook = new List<Vector3>();
    int wi; float wArrived = -1f, wmx;
    void WanderPlan()
    {
        wStand.Clear(); wLook.Clear(); wi = 0; wArrived = -1f; wmx = 0f;
        var cc = walker.GetComponent<CharacterController>(); bool was = cc.enabled; cc.enabled = false;
        Physics.SyncTransforms(); var reach = Walkable(); cc.enabled = was;
        foreach (var node in new[] { "F05_enlarger", "N01_fan", "P07_dev_tray_0" })
        {
            var t = GameFlow.RoomNode(node); var rs = t != null ? t.GetComponentsInChildren<Renderer>() : new Renderer[0];
            if (rs.Length == 0 || reach.Count == 0) continue;
            var b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds);
            var dir = new Vector3(-b.center.x, 0f, -b.center.z).normalized;
            var feet = new Vector3(b.center.x, 0f, b.center.z) + dir * 1.0f;
            (int, int) best = (0, 0); float bd = float.MaxValue;
            foreach (var cell in reach) { float d = (new Vector3(cell.Item1 / 10f, 0, cell.Item2 / 10f) - feet).sqrMagnitude; if (d < bd) { bd = d; best = cell; } }
            wStand.Add(new Vector3(best.Item1 / 10f, 0f, best.Item2 / 10f)); wLook.Add(b.center);
        }
        Note("timer", $"wander between {wStand.Count} places");
    }
    void Wander()
    {
        float yaw = walker.transform.eulerAngles.y;
        if (wStand.Count == 0) { wmx = Mathf.Lerp(wmx, Mathf.Sin((Time.time - waitBegan) * 0.5f) * 0.12f, 0.05f); PlayInput.Set(wmx, 0, 0, 0); return; }
        Vector3 p = walker.transform.position, to = wStand[wi] - p; to.y = 0f;
        float want, fwd = 0f;
        if (wArrived < 0f && to.magnitude > 0.2f)
        {
            float d = Mathf.DeltaAngle(yaw, Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg);
            want = Mathf.Clamp(d * 0.03f, -0.5f, 0.5f);
            if (Mathf.Abs(d) < 25f) fwd = Mathf.Clamp01(to.magnitude / 0.4f) * 0.8f + 0.2f;
        }
        else
        {
            if (wArrived < 0f) wArrived = Time.time;
            var lk = wLook[wi] - p; lk.y = 0f;
            float d = Mathf.DeltaAngle(yaw, Mathf.Atan2(lk.x, lk.z) * Mathf.Rad2Deg);
            want = Mathf.Clamp(d * 0.02f, -0.3f, 0.3f) + Mathf.Sin((Time.time - wArrived) * 0.8f) * 0.05f;      // a slow look around it
            if (Time.time - wArrived > 4f) { wi = (wi + 1) % wStand.Count; wArrived = -1f; }
        }
        wmx = Mathf.Lerp(wmx, want, 0.08f);          // no snapping: the head eases into a turn
        // the eyes ahead while walking (he had aimed down at the timer and walked looking at the floor), on the thing while looking at it
        float pitch = walker.HeadRestLocalRot.eulerAngles.x; if (pitch > 180f) pitch -= 360f;
        float pitchWant = 8f;
        if (wArrived >= 0f) { var e = wLook[wi] - walker.head.position; pitchWant = Mathf.Clamp(-Mathf.Atan2(e.y, new Vector2(e.x, e.z).magnitude) * Mathf.Rad2Deg, -10f, 35f); }
        float my = Mathf.Clamp((pitch - pitchWant) * 0.02f, -0.25f, 0.25f);
        PlayInput.Set(wmx, my, 0, fwd);
    }
    IEnumerator Auto(string until)
    {
        float lastShot = Time.time, stuck = Time.time, idleFrom = -1f; bool idleSaid = false;
        autoOn = true;
        string lastSig = "";
        int tries = 0;
        while (true)
        {
            if (F == null || insp == null) { Grab(); yield return null; if (until == "end" && flow != null && flow.TitleOpen) break; continue; }
            if (until == "end" ? (!F.Running && flow.TitleOpen) : F.StepKey == until) break;
            if (!F.Running) { yield return null; continue; }
            string sig = F.TopKey + "/" + F.ActIndex + "/" + F.WaitHow + "/" + F.CountNow;
            if (sig != lastSig) { lastSig = sig; stuck = Time.time; tries = 0; }
            string tgt = F.WaitTarget;
            // 2026-12-04 (user: "방금 안 흔든 이유 ... 비슷한 문제 재발하지 말게"): a held view (the framed tray, the reel) is
            // still the player's to act in once the objective is up; the bot sat out ~41 s each time waiting for the hold
            bool canAct = tgt != "" && !(flow != null && flow.LineBusy) && (!F.Holding || F.PromptDone) && !F.GestureOn && !F.Pouring && !insp.Busy && insp.enabled && (menu == null || !menu.Paused);
            // watchdog: the objective is up and there is something to do, yet nothing is done for long: say so in the log
            if (tgt != "" && F.PromptDone && !canAct && !F.GestureOn && !F.Pouring)
            {
                if (idleFrom < 0f) idleFrom = Time.time;
                else if (Time.time - idleFrom > 6f && !idleSaid) { idleSaid = true; Note("IDLE", $"objective up {Time.time - idleFrom:0.0} s but not acting: holding {F.Holding} inspBusy {insp.Busy} insp {insp.enabled} paused {(menu != null && menu.Paused)} at {sig}"); }
            }
            else { idleFrom = -1f; idleSaid = false; }
            if (!canAct)
            {
                // timers and the stairs: a picture every few seconds (lines get theirs a second after they come up)
                if (Time.time - lastShot > (F.WaitHow == "wait" ? 9f : 3f) && (F.WaitHow == "wait" || F.WaitHow == "intro"))
                { lastShot = Time.time; yield return Shot(F.WaitHow == "wait" ? "timer" : "stairs"); }
                // a held moment (a framed shot, an ending): a picture every 2.5 s besides those the lines get
                if (F.Holding && F.WaitHow != "wait" && F.WaitHow != "intro" && Time.time - lastShot > 2.5f && Time.time - lastSay > 1.2f) { lastShot = Time.time; yield return Shot("hold"); }
                // while a timer runs the room is his: walk and look about (and say where he got to)
                if (F.WaitHow == "wait")
                {
                    if (waitFrom == null) { waitFrom = walker.transform.position; waitYaw = walker.transform.eulerAngles.y; waitBegan = Time.time; Note("timer", $"began, control walker {walker.enabled} insp {insp.enabled}"); WanderPlan(); }
                    Wander();
                }
                if (F.WaitHow != "wait" && waitFrom != null)
                {
                    Note("timer", $"ended after {Time.time - waitBegan:0.0} s; walked {Vector3.Distance(waitFrom.Value, walker.transform.position):0.00} m from start, turned {Mathf.DeltaAngle(waitYaw, walker.transform.eulerAngles.y):0} deg at the end");
                    waitFrom = null;
                }
                if (Time.time - stuck > 150f) { Note("FAIL", "nothing happened for 150 s at " + sig); yield return Shot("stuck"); break; }
                yield return null;
                continue;
            }
            if (waitFrom != null) { Note("timer", $"ended after {Time.time - waitBegan:0.0} s; walked {Vector3.Distance(waitFrom.Value, walker.transform.position):0.00} m from start"); waitFrom = null; }
            // a person reads the line first, then acts when the objective is up
            for (float t = 0; t < 25f && F != null && F.Running && !F.PromptDone && F.TopKey + "/" + F.ActIndex + "/" + F.WaitHow + "/" + F.CountNow == sig; t += Time.deltaTime) yield return null;
            yield return Quiet(20f);
            yield return new WaitForSeconds(0.8f);
            if (F == null || !F.Running || F.TopKey + "/" + F.ActIndex + "/" + F.WaitHow + "/" + F.CountNow != sig) continue;
            string how = F.WaitHow;
            // 2026-12-01: the camera stays in the hands from c-02 (its click box is off): press where the eye is
            var r3 = FindAnyObjectByType<Room3>();
            if (how != "click" && how != "count" && r3 != null && r3.Holds(tgt))
            {
                PlayInput.Press(0); yield return null; yield return null;
                if (F.GestureOn) { Note("held", "pressed on the held " + tgt); yield return Gesture(how); yield return new WaitForSeconds(1.0f); continue; }
            }
            yield return Click(tgt, true);
            lastShot = Time.time;
            if (!clicked)
            {
                if (++tries >= 2) { Note("FAIL", "could not click " + tgt + " -> F7"); PlayInput.PressKey(KeyCode.F6); yield return null; yield return null; PlayInput.PressKey(KeyCode.F7); yield return null; yield return null; }
                continue;
            }
            if (how != "click" && how != "count")
            {
                yield return null;
                if (!F.GestureOn) { Note("FAIL", "gesture did not begin on " + tgt); if (++tries >= 3) break; continue; }
                yield return Gesture(how);
            }
            for (int i = 0; i < 90 && F != null && F.Running && F.TopKey + "/" + F.ActIndex + "/" + F.WaitHow + "/" + F.CountNow == sig; i++) yield return null;
            if (F != null && F.Running && F.TopKey + "/" + F.ActIndex + "/" + F.WaitHow + "/" + F.CountNow == sig && ++tries >= 3) { Note("FAIL", "click on " + tgt + " did nothing"); yield return Shot("noeffect"); break; }
            yield return new WaitForSeconds(1.0f);
            if (F != null && F.Running) { yield return Shot("did_" + tgt); lastShot = Time.time; }
        }
        autoOn = false;
        Note("state", "auto reached " + until + (F != null ? " at " + F.StepKey : ""));
    }

    // the hand movements with mouse deltas a person makes (axis units: about 0.1 per pixel, 60 frames a second)
    float nextBurst;
    IEnumerator Gesture(string how)
    {
        float began = Time.time; int frames = 0; float units = 0;
        // a hand speed in pixels a second -> this frame's axis value (0.1 per pixel), whatever the frame rate
        void Move(float pxPerSecX, float pxPerSecY) { float dx = pxPerSecX * 0.1f * Time.deltaTime, dy = pxPerSecY * 0.1f * Time.deltaTime; PlayInput.Set(dx, dy, 0, 0); units += Mathf.Abs(dx) + Mathf.Abs(dy); frames++; }
        if ((how == "wind" || how == "crank") && opts.Contains("wheel"))
        {
            // 2026-11-30: the turning acts by the mouse wheel alone (no button held): a notch every 0.3 s
            PlayInput.Hold(false);
            int notches = 0; bool shot = false;
            while (F != null && F.GestureOn && Time.time - began < 60f)
            {
                PlayInput.SetScroll(1f); notches++; frames++;
                yield return null; yield return null;
                if (!shot && F.GestureProgress > 0.5f) { shot = true; yield return Shot("wheel_" + how); }
                yield return new WaitForSeconds(0.3f);
            }
            Note("gesture", $"{how} by wheel: {notches} notches, {Time.time - began:0.0} s, still on {F != null && F.GestureOn}");
            yield break;
        }
        PlayInput.Hold(true);
        if (how == "rock" || how == "wind")
        {
            // rock: an easy sway, 30 cm of mouse each way twice a second. wind: the same, slower (or "wind=fast": 5 turns a second first)
            float half = how == "rock" ? 0.3f : 0.35f, speed = how == "rock" ? 700f : 500f, next = 0; int dir = 1; bool shot = false;
            bool fast = how == "wind" && opts.Remove("wind=fast");
            while (F != null && F.GestureOn && Time.time - began < 60f)
            {
                float h = fast && Time.time - began < 2f ? 0.12f : half;
                if (Time.time >= next) { dir = -dir; next = Time.time + h; }
                Move(dir * speed, 0);
                if (!shot && F.GestureProgress > 0.5f) { shot = true; yield return Shot("gesture_" + how); }
                if (opts.Contains("burst") && Time.time > nextBurst) { nextBurst = Time.time + 0.9f; yield return Shot("burst_" + how); }
                yield return null;
            }
        }
        else if (how == "crank")
        {
            bool noButton = opts.Remove("crank=nobutton"); bool shot = false;
            if (!noButton) for (float t = 0; t < 0.25f; t += Time.deltaTime) { Move(0, 400f); yield return null; }      // 100 px up: the button underneath (2026-12-05: up, not down)
            // 2026-12-05: the crank turns by the wheel only (a sideways drag does nothing): let go, then a notch every 0.1 s
            PlayInput.Hold(false); PlayInput.Set(0, 0, 0, 0);
            yield return new WaitForSeconds(0.4f);
            if (!noButton) { yield return Shot("crank_button"); yield return Quiet(6f); yield return new WaitForSeconds(0.3f); }   // read "단추가 눌렸다…" first
            while (F != null && F.GestureOn && Time.time - began < 60f)
            {
                PlayInput.SetScroll(1f); frames++; yield return null; yield return null;
                yield return new WaitForSeconds(0.1f);
                if (!shot && F.GestureProgress > 0.5f) { shot = true; yield return Shot("gesture_crank"); }
                yield return null;
            }
        }
        else if (how == "focus")
        {
            if (opts.Remove("focus=miss"))        // a press without turning first: "아직 흐리다"
            {
                PlayInput.Hold(false); yield return new WaitForSeconds(0.5f);
                PlayInput.Hold(true); yield return null; yield return null; yield return null; PlayInput.Hold(false);
                yield return new WaitForSeconds(1.5f); yield return Shot("focus_miss");
                yield return Quiet(6f);
                PlayInput.Hold(true);
            }
            float bestP = 0f;
            for (int i = 0; i < 600 && F != null && F.GestureOn; i++)
            {
                float p = F.GestureProgress;
                if (p < bestP - 0.001f) break;            // it began to blur again: a person stops here
                bestP = p;
                Move(250f, 0); yield return null;
            }
            PlayInput.Hold(false);
            Note("gesture", $"focus sharpness {F.GestureProgress:0.00} after {units:0.0} units");
            yield return new WaitForSeconds(0.5f);
            yield return Shot("gesture_focus");
            PlayInput.Hold(true); yield return null; yield return null; yield return null; PlayInput.Hold(false);   // a press without dragging: confirm
            for (int i = 0; i < 30 && F != null && F.GestureOn; i++) yield return null;
        }
        PlayInput.Hold(false);
        Note("gesture", $"{how} {(F != null && F.GestureOn ? "NOT finished" : "finished")} in {Time.time - began:0.0} s, {frames} frames, {units:0} axis units (~{units * 10:0} px)");
    }
}
