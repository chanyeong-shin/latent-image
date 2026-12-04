using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

// 3판 「그리운 밤」의 흐름 (2026-11-29, 적용_계획 0단계 + 2단계: 글과 깃발만으로 끝까지 이어지는 뼈대).
// What happens, in what order and with which words is data: Resources/Story/steps3.json (steps -> acts -> lines).
// This script only runs that table: it waits for the click / gesture / time an act asks for, shows its lines through
// GameFlow's existing drawing (thought, spoken line, named voice, caption, objective), keeps the intoxication value,
// decides the fork and the three endings, rewinds a step after three wrong actions in a row, and remembers the ending.
// GameFlow.UseFlow3 switches between this and the old 2판 flow; unity/적용_메모_3판.md explains the table.
public interface IFlowGesture
{
    void Begin(float arg);
    // dx, dy: pointer movement of this frame, held: the left button is down. Returns event names ("tick", "kink",
    // "button", "jam", "tear", "no"; several joined by ','), or null. A real prop can drive the same interface later.
    string Tick(float dx, float dy, bool held, float dt);
    float Progress { get; }     // 0..1 (focus: how sharp the picture is)
    bool Done { get; }
}

public class Flow3 : MonoBehaviour
{
    // ================================================================================================
    // 취함 수치 (한곳에서 고친다). 값 0..3, 화면에는 보이지 않는다.
    //  - 환풍기가 멈춘 채(b-04에서 차단기가 떨어진 뒤, k-05로 고치기 전)로는 시간과 단계에 따라 오른다.
    //    b-04부터 갈림길(h-02) 앞까지 15단계가 끝날 때마다 StepBump 0.13 = 1.95, 여기에 흐른 시간 x RisePerSecond
    //    (아무리 빨라도 타이머 70초를 포함해 4분쯤 = 0.36)이 더해져, 환풍기를 한 번도 고치지 않으면 갈림길에서
    //    2.0을 넘는다 = 첫 판은 대개 살해 엔딩. 느긋하게 10분 걸리면 2.85쯤.
    //  - 실수는 단계표의 wrong.intox 만큼 더 오른다(트레이 순서 건너뛰기 0.35).
    //  - 환풍기를 고치면 더 오르지 않고 FallPerSecond 로 내려간다(2.5 -> 2.0 에 약 15초, 3 -> 0 에 약 85초).
    //    이미 많이 취한 채(2 이상) 고쳤으면 절반 속도로 내려간다.
    // 2026-12-02 확정안 (user: "환풍기 점수제가 아니라 켰나 늦게 켰나 안 켰나로 나눔"): the route no longer reads this
    // number. Drunk = the fan stopped and is not mended (fixed before the two frames are torn: clear; after: 그대로
    // 살기; never: murder). The number only sets how strong the breath, the voices and the twisted thoughts are:
    // 0.16 for each step finished with the fan stopped (2.4 at the fork), nothing for time, nothing for mistakes.
    public const float ForkThreshold = 2.0f;     // the ringing in the ears and the "clear again" line still use it
    public const float RisePerSecond = 0f;
    public const float StepBump = 0.16f;
    public const float FallPerSecond = 0.035f;    // 사용자 결정(2026-11-29 "빨리 깨게 해"): 2.5 -> 2.0 에 약 15초
    public const float LateFixFallFactor = 1f;     // 늦게 고쳐도 같은 속도로 깬다
    public const float MaxIntox = 3f;
    public const int WrongsToRewind = 3;          // 같은 단계에서 이어서 틀린 횟수 (l-04)
    public const float NudgeGlowAt = 45f, NudgeThoughtAt = 75f;   // 막혔을 때 (l-03)
    // ================================================================================================

    public const string EndingKey = "flow3_last_ending";          // PlayerPrefs: "", "murder", "hope", "stay"
    public static Flow3 Instance { get; private set; }
    public static string LastEnding => PlayerPrefs.GetString(EndingKey, "");
    public static void ForgetEnding() { PlayerPrefs.DeleteKey(EndingKey); Debug.Log("Flow3: ending memory cleared (처음부터)"); }

    // ---- dev shortcut for remote checks (적용_메모_3판.md "원격 확인"): start at any step, forced state.
    // Set these statics from a dev script before the scene loads, or pass on the command line
    //   -flow3step h-02#3 -flow3intox 2.4 -flow3route clear|clear3|torn -flow3fast -flow3hud
    // or set PlayerPrefs "flow3_dev_step" / "flow3_dev_intox" / "flow3_dev_route" (read once, then deleted).
    public static string DevStart = "";      // step key: "b-01", "h-02#3", "j-02" ...
    public static float DevIntox = -1f;      // < 0: leave as it comes
    public static string DevRoute = "";      // after the fork: clear (one print), clear3 (three prints), torn
    public static bool DevFast;              // timers ten times faster
    public static string DevPlay = "";       // a Flow3Play script to run from the start (command line -flow3play)
    public static bool DevHud;               // one line of state at the top right (F6 in the editor)
    public static bool HideDevHud;           // captures and recordings: the dev keys work, the line is not drawn
    static bool devRead;

    // ------------------------------------------------------------------ table (JsonUtility)
    [Serializable] public class Line { public string k, t, key, sfx, fx, has, lacks, route, pos; public float w, sec, vol, size; public int min, below; public bool nw, shy; }      // nw: the next line does not wait for this one to leave
    // fx: what the wrong move does in the room (the wrong bottle is really poured); group: its lines, by name, from the step's groups
    [Serializable] public class Wrong { public string target, fx, group; public bool free; public float intox; public int skip; public Line[] lines; }
    [Serializable] public class Act
    {
        public string how, target, alt, to, objective, fx, skipFx, flag, lateFlag, note, view;      // view: (gesture) the framed shot while the hand works      // to: (count) the thing whose click ends the counting      // skipFx: instead of fx when a wrong move skipped ahead
        public float arg, within; public bool hold;
        public Line[] before, mid, after; public Wrong[] wrong;
        public string with; public float dil;      // (count) the second bottle (세정액) and how many of its marks go with one stock mark
    }
    [Serializable] public class Group { public string name; public Line[] lines; }
    [Serializable] public class Step { public string id, title, objective, ending; public int part; public bool sub; public Act[] acts; public Group[] groups; }
    [Serializable] public class Extra { public string id, target, needs, lacks, flag, fx, call, note; public bool repeat, hold; public float gaze; public Line[] lines; }      // hold: a framed moment (the camera is on what he mends)
    [Serializable] public class PaperLine { public string t, key; public bool red; }
    // shown: the paper is in the room with its own picture (read up close in its own colours, no words drawn over it)
    [Serializable] public class Paper { public string id, target, real; public bool shown; public PaperLine[] lines; }
    [Serializable] public class Label { public string id, label, needs, real; }
    [Serializable] public class Table { public string version, note; public Label[] labels; public string[] hide; public Step[] steps; public Extra[] extras; public Step[] rules; public Paper[] papers; }

    [NonSerialized] public Table table;
    public static string KeyOf(Step s) => s.part > 1 ? s.id + "#" + s.part : s.id;

    // ------------------------------------------------------------------ state
    class Ctx { public Step step; public Act act; public bool done, late, prompted, pouring; public int skip, nudge, count, count2; public float began, deadline; public IFlowGesture gesture; }
    class Snapshot { public List<string> flags; public float intox; public int levelSeen; public bool k03Done, lvl3Said; }
    // shy: it stops the moment the head turns to look for it (k-03). nag: one of the sentences that crowd in at the fork.
    class Voice { public string text, pos; public float until, size, from; public int slot, nag = -1; public bool shy; public Vector3 fwd; }
    int nagN;

    GameFlow flow; InspectController insp; PlayerWalker walker; GameMenu menu; Room3 room;
    bool soberDue, mistakeBusy; Ghost3 ghost;
    readonly List<Ctx> stack = new List<Ctx>();
    Ctx Top => stack.Count > 0 ? stack[stack.Count - 1] : null;
    readonly HashSet<string> hotIds = new HashSet<string>();
    readonly List<Voice> voices = new List<Voice>();
    readonly List<string> news = new List<string>();
    Snapshot snap;
    int stepIdx, levelSeen, wrongStreak, voiceSlot;
    float intox, lateFixFactor = 1f, paperUntil, gazeSince;
    readonly Dictionary<string, float> lastEv = new Dictionary<string, float>();
    bool devSkipWait;
    string jump, objective, gazeId;
    bool running, inEnding, holding, abort, objectiveOff, k03Done, lvl3Said, twistFlip, hurrySaid, focusing;
    Paper timedPaper;
    // extras that are playing now. 2026-11-29 first run: this was one flag, and while one extra's lines were up (the
    // vent's note takes 11 s) every other click on an extra was dropped without a sound: the second press on the
    // vent and the breaker did nothing. Now only the same extra cannot start twice at once.
    readonly HashSet<string> extrasOn = new HashSet<string>();
    bool extraBusy => extrasOn.Count > 0;
    public bool PaperUp => Time.time < paperUntil && timedPaper != null;     // a glanced paper is on screen (the aim mark steps aside)
    static Font pen;

    // real props can replace these later (a tray that is really rocked, a knob that is really turned)
    [NonSerialized] public IFlowGesture RockDriver = new RockGesture(), WindDriver = new WindGesture(), CrankDriver = new CrankGesture(), FocusDriver = new FocusGesture();

    public float Intox => intox;
    public int Level => Mathf.Clamp(Mathf.FloorToInt(intox), 0, 3);
    public bool Drunk => Has("fan_tripped") && !Has("fan_fixed");
    public string StepKey => running && stepIdx < table.steps.Length ? KeyOf(table.steps[stepIdx]) : "";

    // ---- read-only view for the scripted player (Dev/Flow3Play): what the flow is waiting for right now
    public bool Running => running;
    public bool Holding => holding;
    public bool ExtraBusy => extraBusy;
    public string TopKey => Top != null ? KeyOf(Top.step) : "";
    public int ActIndex => Top != null && Top.act != null && Top.step.acts != null ? Array.IndexOf(Top.step.acts, Top.act) : -1;
    public string WaitHow => Top != null && Top.act != null && !Top.done ? Top.act.how : "";
    public string WaitTarget => Top == null || Top.act == null || Top.done || !IsInput(Top.act.how) ? "" : Top.act.how == "count" ? CountNext(Top) : TargetOf(Top.act);
    // what a count waits for next if the marks are to come out right: the stock, then the 세정액, then the storage bottle
    string CountNext(Ctx c)
    {
        int need = Mathf.RoundToInt(c.act.arg);
        if (c.count < need) return TargetOf(c.act);
        if (!Empty(c.act.with) && c.count2 < Mathf.RoundToInt(need * c.act.dil)) return c.act.with;
        return c.act.to;
    }
    public bool Pouring => Top != null && Top.pouring;
    public int CountNow => Top != null ? Top.count * 100 + Top.count2 : 0;       // d-02: marks poured so far in a counting act (stock, 세정액)
    public bool GestureOn => Top != null && Top.gesture != null;
    public float GestureProgress => Top != null && Top.gesture != null ? Top.gesture.Progress : 0f;
    public string Objective => objective;
    public bool PromptDone => Top != null && Top.prompted;      // the lines before the act are over, the objective is up
    public int VoiceCount => voices.Count;
    public int NewsCount => news.Count;
    public bool PicUp => picTex != null && Time.time > picFrom + 0.3f && Time.time < picUntil;

    static bool Has(string f) => GameState.Has(f);
    static bool Empty(string s) => string.IsNullOrEmpty(s);
    static bool Match(string pattern, string id) =>
        !Empty(pattern) && (pattern == id || (pattern.EndsWith("*") && id.StartsWith(pattern.Substring(0, pattern.Length - 1))));
    static bool All(string list, bool want)   // "a,b": every flag set (want) / none set (!want)
    {
        if (Empty(list)) return true;
        foreach (var f in list.Split(',')) if (GameState.Has(f.Trim()) != want) return false;
        return true;
    }

    // ------------------------------------------------------------------ set-up
    void Awake()
    {
        Instance = this;
        flow = GetComponent<GameFlow>(); insp = GetComponent<InspectController>(); walker = GetComponent<PlayerWalker>(); menu = GetComponent<GameMenu>();
        room = GetComponent<Room3>(); if (room == null) room = gameObject.AddComponent<Room3>();      // the real props of the 3판 room
        ghost = GetComponent<Ghost3>(); if (ghost == null) ghost = gameObject.AddComponent<Ghost3>();  // k-01: the doubled picture
        ghost.eye = insp != null ? insp.cam : null;
        var ta = Resources.Load<TextAsset>("Story/steps3");
        table = ta != null ? JsonUtility.FromJson<Table>(ta.text) : new Table();
        if (ta == null) Debug.LogError("Flow3: Resources/Story/steps3.json not found");
        table.steps = table.steps ?? new Step[0]; table.extras = table.extras ?? new Extra[0]; table.rules = table.rules ?? new Step[0];
        table.papers = table.papers ?? new Paper[0]; table.labels = table.labels ?? new Label[0]; table.hide = table.hide ?? new string[0];
        ReadDevSwitches();
    }

    void Start()
    {
        foreach (var h in FindObjectsByType<Hotspot>(FindObjectsInactive.Include, FindObjectsSortMode.None)) hotIds.Add(h.id);
        HideOldProps();
        foreach (var s in table.steps)
            foreach (var a in s.acts ?? new Act[0])
                if (!Empty(a.target) && !hotIds.Contains(a.target))
                    Debug.LogWarning($"Flow3: step {KeyOf(s)} target {a.target} is not in the scene" + (Empty(a.alt) ? "" : $" -> {a.alt}"));
        // 2026-11-30 (user: "옵젝 아래에 설명이 비어 있는 경우 / 약병같이 각자의 이름이 중요한데 같은 경우"): a name tag
        // with no words, or one name on two things, is said in the log at start
        foreach (var l in table.labels.Where(l => Empty(l.label))) Debug.LogWarning("Flow3: empty name for " + l.id);
        foreach (var g in table.labels.Where(l => !Empty(l.label)).GroupBy(l => l.label).Where(g => g.Count() > 1))
            Debug.LogWarning($"Flow3: one name '{g.Key}' on {string.Join(", ", g.Select(l => l.id))}");
        // and a thing the player must touch to go on, with no objective at the top left
        foreach (var s in table.steps)
            foreach (var a in s.acts ?? new Act[0])
                if (IsInput(a.how) && Empty(a.objective) && Empty(s.objective))
                    Debug.LogWarning($"Flow3: step {KeyOf(s)} asks for {a.how} on {a.target} with no objective line");
        if (!Empty(DevStart)) StartCoroutine(DevAutoStart());
    }

    // 다 쓰지 않는 옛 이야기 소품 (steps3.json "hide", 적용_계획 X01~X14): 지우지 않고 실행 때 숨긴다.
    void HideOldProps()
    {
        var room = GameObject.Find("Room");
        if (room == null) return;
        int n = 0;
        foreach (var t in room.GetComponentsInChildren<Transform>(true))
        {
            if (!table.hide.Any(p => Match(p, t.name))) continue;
            foreach (var r in t.GetComponentsInChildren<Renderer>(true)) r.enabled = false;
            foreach (var c in t.GetComponentsInChildren<Collider>(true)) c.enabled = false;
            foreach (var l in t.GetComponentsInChildren<Light>(true)) l.enabled = false;
            var body = GameObject.Find("COL_" + t.name);        // the box that stopped the walker at this thing
            if (body != null) body.SetActive(false);
            n++;
        }
        foreach (var p in FindObjectsByType<Pickable>(FindObjectsInactive.Include, FindObjectsSortMode.None))
            if (table.hide.Any(x => Match(x, p.id))) p.SetVisible(false);
        Debug.Log($"Flow3: {n} old-story objects hidden");
    }

    // an existing room object that had no click box (the vent): an invisible box on the Hotspot layer around it
    void MakeClickable(string node)
    {
        if (FindObjectsByType<Hotspot>(FindObjectsInactive.Include, FindObjectsSortMode.None).Any(h => h.id == node)) return;
        var t = GameFlow.RoomNode(node);
        var rs = t != null ? t.GetComponentsInChildren<Renderer>(true) : new Renderer[0];
        if (rs.Length == 0) { Debug.LogWarning("Flow3: no room object " + node + " to make clickable"); return; }
        var b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds);
        var root = GameObject.Find("Hotspots");
        var go = new GameObject("HOT_" + node);
        if (root != null) go.transform.SetParent(root.transform, false);
        go.transform.position = b.center;
        var hs = go.AddComponent<Hotspot>();
        hs.id = node; hs.label = node; hs.bounds = b; hs.hasInspect = false;
        var box = new GameObject("ClickBox");
        box.transform.SetParent(go.transform, false);
        int layer = LayerMask.NameToLayer("Hotspot");
        if (layer >= 0) box.layer = layer;
        box.AddComponent<BoxCollider>().size = b.size + Vector3.one * 0.06f;
        box.AddComponent<HotspotPart>().owner = hs;
    }

    // ------------------------------------------------------------------ title / ending memory
    // j-05: the title room after an ending: murder = the torn photo and film on the floor, hope = the framed photo
    // by the door in warm light, stay (or a first run) = the room as it always is. Room3 dresses it.
    public void OnTitle()
    {
        string e = LastEnding;
        string state = e == "murder" ? "바닥에 찢어진 사진과 필름" : e == "hope" ? "벽의 액자 + 아침빛" : "변화 없음";
        Debug.Log($"Flow3 title: last ending '{e}' -> 타이틀 방 상태: {state}");
        if (room != null) room.DressTitle(e);
    }

    IEnumerator Finish(string ending)
    {
        PlayerPrefs.SetString(EndingKey, ending);
        PlayerPrefs.Save();
        Debug.Log("Flow3: ending " + ending);
        flow.FadeBlack = 1f;
        yield return new WaitForSeconds(1.5f);
        running = false;
        GameState.Clear();
        UnityEngine.SceneManagement.SceneManager.LoadScene(UnityEngine.SceneManagement.SceneManager.GetActiveScene().name);
    }

    // ------------------------------------------------------------------ the run
    public void Begin()
    {
        if (running) return;
        Cursor.lockState = CursorLockMode.Locked; Cursor.visible = false;
        flow.TitleFixed3 = null; flow.TitleShot3 = null;
        if (room != null) room.Sync();          // whatever the title showed (torn photo, frame) is put away
        StartCoroutine(Run());
    }

    IEnumerator Run()
    {
        running = true;
        stepIdx = Mathf.Max(0, IndexOf(DevStart));
        if (stepIdx > 0) FastForward(stepIdx);
        DevStart = "";
        if (!Empty(DevPlay)) { Flow3Play.Root = Application.persistentDataPath + "/flow3play/"; Debug.Log("Flow3Play: " + Flow3Play.Run("cli", DevPlay)); DevPlay = ""; }
        while (stepIdx < table.steps.Length)
        {
            var s = table.steps[stepIdx];
            if (s.sub) { stepIdx++; continue; }
            inEnding = !Empty(s.ending) || s.id == "j-01";
            Capture();
            jump = null; wrongStreak = 0; hurrySaid = false; abort = false;
            Debug.Log($"Flow3: step {KeyOf(s)} ({s.title})  intox {intox:0.00}");
            yield return RunStep(s);
            if (abort) { yield return Rewind(s); continue; }
            if (!Empty(s.ending)) { yield return Finish(s.ending); yield break; }
            if (Has("fan_tripped") && !Has("fan_fixed") && !inEnding) { AddIntox(StepBump); Dizzy(); }
            stepIdx = jump != null ? Mathf.Max(0, IndexOf(jump)) : stepIdx + 1;
        }
        running = false;
    }

    int IndexOf(string key)
    {
        if (Empty(key)) return -1;
        for (int i = 0; i < table.steps.Length; i++) if (KeyOf(table.steps[i]) == key) return i;
        Debug.LogWarning("Flow3: no step " + key);
        return -1;
    }

    IEnumerator RunStep(Step s)
    {
        var c = new Ctx { step = s };
        stack.Add(c);
        var acts = s.acts ?? new Act[0];
        for (int i = 0; i < acts.Length && !abort; i++)
        {
            c.act = acts[i]; c.done = false; c.late = false; c.prompted = false; c.skip = 0; c.nudge = 0; c.gesture = null; c.count = 0; c.count2 = 0; c.pouring = false;
            yield return RunAct(c);
            if (c.skip > 1) i += c.skip - 1;       // a wrong move that still went on (skipped the stop bath)
        }
        stack.Remove(c);
    }

    static bool IsInput(string how) => how == "click" || how == "rock" || how == "wind" || how == "crank" || how == "focus" || how == "count";
    string TargetOf(Act a) => !Empty(a.target) && !hotIds.Contains(a.target) && !Empty(a.alt) ? a.alt : a.target;

    IEnumerator RunAct(Ctx c)
    {
        var a = c.act;
        string obj = !Empty(a.objective) ? a.objective : c.step.objective;
        objectiveOff = false;
        if (a.hold && !IsInput(a.how)) Hold(true);        // an act that waits for a click holds only after it
        if (IsInput(a.how))
        {
            if (a.how == "count") GameState.Set("mixing");      // the order sheet reads the line of the chemical being mixed
            var pre = StartCoroutine(Prompt(c, a.before, obj));
            c.began = Time.time;
            c.deadline = a.within > 0 ? Time.time + a.within : 0f;
            while (!c.done && !abort)
            {
                if (c.deadline > 0 && Time.time > c.deadline && !c.late) { c.late = true; GameState.Set(a.lateFlag); }
                if (c.gesture != null) GestureTick(c); else { WheelStart(c); Nudge(c); }
                yield return null;
            }
            StopCoroutine(pre);
            flow.DropQueued3();
            if (!abort)
            {
                if (a.hold) Hold(true);
                wrongStreak = 0;
                string fxs = c.skip > 1 && !Empty(a.skipFx) ? a.skipFx : a.fx;
                if (!Empty(fxs)) yield return Fx(fxs);
                GameState.Set(a.flag);
                yield return Play(a.after);
            }
        }
        else if (a.how == "intro")
        {
            var caps = (a.before ?? new Line[0]).Select(l => l.t).ToArray();
            for (int i = 0; i < 3; i++) flow.IntroCaptions3[i] = i < caps.Length ? caps[i] : null;
            SetObjective(null);
            yield return flow.Intro3();
            Cursor.lockState = CursorLockMode.Locked; Cursor.visible = false;
        }
        else if (a.how == "wait")       // real time passes; the player walks about (e-02: developer 40 s, fixer 30 s)
        {
            SetObjective(obj);
            float dur = a.arg * (DevFast ? 0.1f : 1f), nextTick = 0f; bool mid = false;
            devSkipWait = false;
            for (float t = 0; t < dur && !abort && !devSkipWait; t += Time.deltaTime)
            {
                timerOn = true;
                // 2026-12-04 (user: "실제로 6분이 아닌데 … 왼쪽 위에 남은 시간 보여주자 00:00 기다리기"): the time left,
                // on the objective line, counting down in place
                int left = Mathf.CeilToInt(a.arg * (1f - t / dur));
                SetObjective($"{left / 60:00}:{left % 60:00} 기다리기");
                if (room != null) room.TimerHand(a.arg * (1f - t / dur));      // e-02: the luminous hand comes round to the top
                if (!mid && t > dur * 0.5f) { mid = true; StartCoroutine(Play(a.mid)); }
                yield return null;
            }
            if (room != null) room.TimerHand(0f);
            timerOn = false;
            GameState.Set(a.flag);
            yield return Play(a.after);
        }
        else                            // "auto": nothing to do, the lines and effects go by
        {
            if (!Empty(a.fx)) yield return Fx(a.fx);
            // an act with nothing to say (only a decision, like after_bulb) leaves the objective as it is: the step's
            // own objective came back for a moment after "큰 불 켜기" was done
            if (objective != obj && (a.before != null || a.after != null)) SetObjective(obj);
            yield return Play(a.before);
            GameState.Set(a.flag);
            yield return Play(a.after);
        }
        if (a.hold) Hold(false);
    }

    // the thought first, then the objective at the top left (l-01: one line of words at a time)
    IEnumerator Prompt(Ctx c, Line[] before, string obj)
    {
        if (objective != obj) SetObjective(null);
        yield return Play(before);
        SetObjective(obj);
        c.prompted = true;
    }

    void SetObjective(string o) { objective = o; }

    // ------------------------------------------------------------------ lines
    // `drunk`: which of the two sets of route lines this run of lines uses. It is read once when the lines begin
    // (Play): in run A the value crossed 2.0 in the middle of the knock (h-03, 1.99 -> 2.03) and a line of the
    // clear set could have been followed by lines of the drunk set.
    bool Pass(Line l) => Pass(l, Drunk);
    bool Pass(Line l, bool drunk)
    {
        if (!All(l.has, true) || !All(l.lacks, false)) return false;
        if (l.route == "clear" && drunk) return false;
        if (l.route == "drunk" && !drunk) return false;
        if (Level < l.min) return false;
        if (l.below > 0 && Level >= l.below) return false;
        return true;
    }

    static bool Queued(string k) => k == "thought" || k == "mono" || k == "mom" || k == "dad" || k == "paper" || k == "nag";

    IEnumerator Play(Line[] lines)
    {
        if (lines == null) yield break;
        bool drunk = Drunk;
        foreach (var l in lines)
        {
            if (abort) yield break;
            if (!Pass(l, drunk)) continue;
            for (float t = 0; t < l.w && !abort; t += Time.deltaTime) yield return null;
            if (abort) yield break;
            if (!Empty(l.sfx)) PlaySfx(l.sfx, l.vol > 0 ? l.vol : 1f);
            if (!Empty(l.fx)) yield return Fx(l.fx);
            Show(l);
            if (Queued(l.k) && !l.nw) while (flow.LineBusy && !abort) yield return null;
        }
    }

    // a line's sounds: "a,b@0.6" plays b 0.6 s after a; "door:name" comes from outside the steel door
    static readonly Vector3 DoorOutside = new Vector3(-0.6f, 1.1f, -3.4f);
    void PlaySfx(string list, float vol)
    {
        foreach (var raw in list.Split(','))
        {
            string name = raw.Trim(); float delay = 0f, v = vol;
            int at = name.IndexOf('@'); if (at > 0) { delay = Num(name.Substring(at + 1), 0f); name = name.Substring(0, at); }
            int st = name.IndexOf('*'); if (st > 0) { v = vol * Num(name.Substring(st + 1), 1f); name = name.Substring(0, st); }
            Vector3? where = null;
            if (name.StartsWith("door:")) { name = name.Substring(5); where = DoorOutside; }
            if (delay > 0f) Sfx.PlayIn(delay, name, v, where);
            else if (where.HasValue) Sfx.PlayAt(name, where.Value, v);
            else Sfx.Play(name, v);
        }
    }
    // the sounds that go on, from the state of the night (so a rewind, a dev start and the pause all come out right)
    bool radioOn, hushed, timerOn, fanJustFixed; float fanLoopAt = -1f;
    public static float TitleMusicVol = 0.45f, RoomAmbVol = 0.3f, AfterKeepAlpha = 0.6f;
    float momQuietUntil, momGrayUntil;
    // 2026-12-04 (user: 희망 엔딩 "흑백 화면 되며 … 우리 만들었던 노래 중에 희망찬 노래 나오게 하고 타이틀까지 유지"):
    // from the breath after "볼 용기가 안 나…" the picture goes black and white and the song plays; the gray holds to the
    // end of the ending, the song on through the title until 'start'
    bool hopeGray, hopeWarm, wasTitle; static bool hopeSong; UnityEngine.Rendering.Volume gradeHope, gradeWarm;      // the song outlives the ending's flow object
    public static float HopeSongVol = 0.42f;
    public static readonly Color HopeWarmFilter = new Color(1f, 0.9f, 0.76f);   // also the hope title (Room3.DressTitle)
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void ResetHopeSong() => hopeSong = false;
    public static float MomGraySat = -100f, MomGrayVig = 0.5f, MomGrayEv = 0.15f;      // i-01 점검: 어둡게 한 방 + 흑백이 겹쳐 사진이 안 보였다 -> 밝기는 내리지 않는다

    // 2026-11-30 대조(차이_목록 G1·G2): the 시안 red room is dark with only the work surface glowing red and the walls
    // and corners falling to black (mean R 45~65 against the game's 90~117); its amber is a hazy sepia-khaki with dark
    // edges, not a clean orange. A grade per light rig in post: darker, a little less saturated, heavier vignette
    // (amber also pulled toward khaki). Weights follow the rig so a change of light carries its grade.
    // Fitted in the game on the b-03 framing (-0.35,1.5,0.35 -> 2.2,1.45,0.95), mean colour against the 시안 frames:
    // red  72,9,8 -> 45,5,4 at -0.25 EV (시안 b-03 alt5_10.6s 49,8,8); -0.1 so the tank close-up (e-02, 시안 65) is not too dark
    // amber 76,34,5 -> 49,27,14 (시안 d-01 alt1_05.0s 57,34,14: G/R .6, B/R .25)
    public static float RedEv = -0.1f, RedSat = 0f, RedContrast = 12f, RedVig = 0.45f;
    public static float AmberEv = 0.45f, AmberSat = -35f, AmberContrast = 6f, AmberVig = 0.45f;
    public static Color AmberFilter = new Color(1f, 1f, 0.85f);
    // the bare bulb (i-01, j-01, j-02, j-06): the 시안 frames differ (i-01 alt1_14.5s a bright cream wall, 118,99,75;
    // j-01 and j-02 a dark brown one, ~60,52,43); the game sat at ~117,101,76 everywhere. A milder darkening between the two
    // the game at ~117,101,76 (an evenly lit beige wall). Same treatment, toward a dark warm brown
    public static float BulbEv = -0.45f, BulbSat = -10f, BulbContrast = 8f, BulbVig = 0.45f;
    UnityEngine.Rendering.Volume gradeRed, gradeAmber, gradeBulb, gradeMom;
    UnityEngine.Rendering.Volume MakeGrade(string name)
    {
        var go = new GameObject(name);
        var v = go.AddComponent<UnityEngine.Rendering.Volume>();
        v.isGlobal = true; v.priority = 50f; v.weight = 0f;
        var p = ScriptableObject.CreateInstance<UnityEngine.Rendering.VolumeProfile>();
        p.Add<UnityEngine.Rendering.HighDefinition.ColorAdjustments>(false);    // only what SetGrade sets is overridden
        p.Add<UnityEngine.Rendering.HighDefinition.Vignette>(false);
        v.sharedProfile = p;
        return v;
    }
    void SetGrade(UnityEngine.Rendering.Volume v, float ev, float sat, float con, float vig, Color filter)
    {
        UnityEngine.Rendering.HighDefinition.ColorAdjustments ca; UnityEngine.Rendering.HighDefinition.Vignette vg;
        if (v.sharedProfile.TryGet(out ca))
        {
            ca.postExposure.Override(ev); ca.contrast.Override(con);
            if (sat != 0f) ca.saturation.Override(sat);
            if (filter != Color.white) ca.colorFilter.Override(filter);
        }
        if (v.sharedProfile.TryGet(out vg)) { vg.intensity.Override(vig); vg.smoothness.Override(0.45f); vg.color.Override(Color.black); }
    }
    void Grade()
    {
        if (gradeRed == null) gradeRed = MakeGrade("GradeRed");
        if (gradeAmber == null) gradeAmber = MakeGrade("GradeAmber");
        SetGrade(gradeRed, RedEv, RedSat, RedContrast, RedVig, Color.white);
        SetGrade(gradeAmber, AmberEv, AmberSat, AmberContrast, AmberVig, AmberFilter);
        if (gradeBulb == null) gradeBulb = MakeGrade("GradeBulb");
        SetGrade(gradeBulb, BulbEv, BulbSat, BulbContrast, BulbVig, Color.white);
        bool on = running && !flow.TitleMusicOn;
        string rig = ActRig.Current;
        float k = Time.unscaledDeltaTime / 0.6f;
        gradeRed.weight = Mathf.MoveTowards(gradeRed.weight, on && rig == "Act1_Red" ? 1f : 0f, k);
        gradeAmber.weight = Mathf.MoveTowards(gradeAmber.weight, on && rig == "Act2_Amber" ? 1f : 0f, k);
        gradeBulb.weight = Mathf.MoveTowards(gradeBulb.weight, on && rig == "Act3b_Bulb" ? 1f : 0f, k);
        if (gradeMom == null) { gradeMom = MakeGrade("GradeMom"); gradeMom.priority = 60f; }
        UnityEngine.Rendering.HighDefinition.ColorAdjustments mca; UnityEngine.Rendering.HighDefinition.Vignette mvg;
        if (gradeMom.sharedProfile.TryGet(out mca)) { mca.saturation.Override(MomGraySat); mca.postExposure.Override(MomGrayEv); }
        if (gradeMom.sharedProfile.TryGet(out mvg)) { mvg.intensity.Override(MomGrayVig); mvg.smoothness.Override(0.5f); mvg.color.Override(Color.black); }
        bool gray = Time.time < momGrayUntil;
        gradeMom.weight = Mathf.MoveTowards(gradeMom.weight, gray ? 1f : 0f, Time.unscaledDeltaTime / (gray ? 0.6f : 0.9f));
        if (gradeHope == null) { gradeHope = MakeGrade("GradeHope"); gradeHope.priority = 70f; }
        UnityEngine.Rendering.HighDefinition.ColorAdjustments hca;
        if (gradeHope.sharedProfile.TryGet(out hca)) hca.saturation.Override(-100f);
        if (flow.TitleMusicOn) hopeGray = false;
        gradeHope.weight = Mathf.MoveTowards(gradeHope.weight, hopeGray ? 1f : 0f, Time.unscaledDeltaTime / (hopeGray ? 3f : 1.5f));
        // (2026-12-04: a warm grade from her smile on was tried and taken back; the user kept the first version, the
        // cool dawn light on the frame when the door opens. hopeWarm is not set now)
        if (gradeWarm == null) { gradeWarm = MakeGrade("GradeWarm"); gradeWarm.priority = 71f; }
        SetGrade(gradeWarm, BulbEv, BulbSat, BulbContrast, BulbVig, HopeWarmFilter);
        gradeWarm.weight = Mathf.MoveTowards(gradeWarm.weight, hopeWarm ? 1f : 0f, Time.unscaledDeltaTime / 3f);
    }
    void Loops()
    {
        Sfx.Tick(Time.deltaTime);
        bool room = running && Has("door_shut");
        // the fan, once it is mended: it starts with fan_start, the steady loop comes in 1.3 s later over 0.8 s
        bool fan = room && Has("fan_fixed") && !(inEnding && flow.FadeBlack > 0.9f);
        if (fan && fanLoopAt < 0f) fanLoopAt = Time.time + (fanJustFixed ? 2.5f : 0f);      // fan_start comes 1.2 s after the lever, the loop 1.3 s into it
        fanJustFixed = false;
        if (!fan) fanLoopAt = -1f;
        // 2026-11-30 (user: "방에서 일상적인 소음이 계속 들리면 좋겠다 ... 그게 엄마 대사 때 확 조용해지고"): the house's
        // own low noise all through the night in the room; while the mother speaks it drops out at once (0.25 s, the
        // fan with it) and comes back slowly 1.2 s after her line
        bool momQuiet = Time.time < momQuietUntil;
        Sfx.Loop("room_amb_loop", room && !(inEnding && flow.FadeBlack > 0.9f) && !momQuiet ? RoomAmbVol : 0f, momQuiet ? 0.25f : 1.8f);
        Sfx.Loop("fan_loop", fan && Time.time >= fanLoopAt && !momQuiet ? 0.3f : 0f, momQuiet ? 0.25f : fan ? 0.8f : 0.4f);
        // his breath: one loop for each stage (none when clear), the ringing from stage 2 by how far gone he is
        int lv = room && !inEnding ? Level : 0;
        // 2026-11-30 (user: "찢어 버려 할 때 점점 헐떡이면 좋겠음 ... 찢고 헉헉 그만하고"): `pant` (fx pant:) swells the
        // heaviest breath over the voices even in the hush, and takes the others away; after the tear it stops
        for (int i = 1; i <= 3; i++)
        {
            float bv = lv == i && !hushed ? (i == 1 ? 0.22f : i == 2 ? 0.3f : 0.4f) : 0f;
            if (pant > 0.01f) bv = 0f;
            Sfx.Loop("breath_loop_" + i, bv, pantStopping ? 0.08f : pant > 0.01f ? 0.35f : 1.5f);
        }
        // pant_loop: breath_loop_3 made 12 dB louder (limited) for the climb to the tear
        Sfx.Loop("pant_loop", pant > 0.01f ? Mathf.Lerp(0.2f, 1f, pant) : 0f, pantStopping ? 0.08f : 0.35f);
        // (pantStopping: the moment everything stops at once before the tear: the ring goes as fast as the breath)
        Sfx.Loop("tinnitus_loop", Mathf.Max(room && !inEnding && !hushed && intox >= ForkThreshold ? Mathf.Lerp(0.1f, 0.3f, intox - 2f) : 0f, deafNow * 0.22f), pantStopping ? 0.08f : 1.2f);
        Sfx.Loop("timer_tick_loop", timerOn ? 0.3f : 0f, 0.1f);
        Sfx.Loop("radio_upstairs_loop", radioOn && running ? 0.22f : 0f, radioOn ? 0.6f : 0.03f);      // the slam cuts it dead
        // 2026-11-30 (user: "노래는 타이틀에만 나오게"): the piano (YuE2, 피아노 배경음 2판 타이틀 C) plays only while the
        // title is up; 'start' takes it down with the red cast and the black (1.2 s)
        Grade();
        bool title = flow.TitleMusicOn;
        if (wasTitle && !title) hopeSong = false;      // 'start': the hope song goes with the title
        wasTitle = title;
        Sfx.Loop("bgm_hope", hopeSong ? HopeSongVol : 0f, hopeSong ? 4f : 1.2f);
        Sfx.Loop("bgm_title", title && !hopeSong ? TitleMusicVol : 0f, title ? 2.5f : 1.2f);
    }

    void Show(Line l)
    {
        switch (l.k)
        {
            case "thought":
                float sec = l.sec;
                bool plain = l.t != "..." && !inEnding && Top != null && !Top.act.hold;
                // k-02 (취했을 때 꼬이는 생각, 기본안 2): at 3 a twisted thought passes for half a second before the
                // real one; at 2 the thoughts are shorter and "서둘러야 한다." follows once in a step
                if (plain && Level >= 3)
                {
                    twistFlip = !twistFlip;
                    foreach (var x in GroupOf("k-02", twistFlip ? "twist_a" : "twist_b")) flow.Line3(GameFlow.LineKind.Thought, x.t, null, x.sec);
                    if (!lvl3Said) { lvl3Said = true; StartCoroutine(Later(6f, GroupOf("k-02", "lvl3_once"))); }
                }
                if (plain && Level >= 2 && sec <= 0) sec = 1.4f;      // k-02 시안 2: the lines get short
                flow.Line3(GameFlow.LineKind.Thought, l.t, null, sec);
                if (plain && Level == 2 && !hurrySaid) { hurrySaid = true; foreach (var x in GroupOf("k-02", "lvl2")) flow.Line3(GameFlow.LineKind.Thought, x.t, null, x.sec); }
                break;
            case "mono": flow.Line3(GameFlow.LineKind.Mono, l.t, null, l.sec); break;
            case "mom":
                flow.Line3(GameFlow.LineKind.Named, l.t, "엄마", l.sec);
                momQuietUntil = Time.time + (l.sec > 0 ? l.sec : 3f) + 1.2f;
                // 2026-11-30 (user: "엄마 대사 연출 그냥 흑백으로 ... 티가 안 나서", 엄마 대사 연출 시안 4): the edges close in
                // and the colour drains while she speaks; back 1.4 s after her line. Not over a memory that already has
                // its own cut (the shadows at the sink keep their warm memory light)
                if (Empty(l.fx) || !l.fx.Contains("cut:")) momGrayUntil = Time.time + (l.sec > 0 ? l.sec : 3f) + 1.4f;
                break;
            case "dad": flow.Line3(GameFlow.LineKind.Named, l.t, "아빠", l.sec); break;
            case "paper": flow.Line3(GameFlow.LineKind.Paper, l.t, null, l.sec); break;
            case "sound": flow.Caption(l.t, l.sec > 0 ? l.sec : 3f); break;
            case "voice":
                voices.Add(new Voice { text = l.t, pos = l.pos, slot = voiceSlot++, size = l.size, shy = l.shy, from = Time.time, fwd = insp.cam.transform.forward,
                                       until = l.sec < 0 ? float.MaxValue : Time.time + (l.sec > 0 ? l.sec : 2f) });
                break;
            case "nag":
                // h-02 시안 4 + k-04: the scolding comes in the place and shape of his own thoughts, one sentence a
                // second, and each one stays behind on the screen, nearer the film than the last (they close in)
                flow.Line3(GameFlow.LineKind.Thought, l.t, null, l.sec > 0 ? l.sec : 1f);
                voices.Add(new Voice { text = l.t, slot = voiceSlot++, nag = nagN++, from = Time.time, until = float.MaxValue });
                break;
            case "news": news.Add(l.t); break;
            case "todo": Debug.Log("Flow3: " + l.t); break;
        }
    }

    IEnumerator Later(float seconds, Line[] lines, int minLevel = 0)
    {
        yield return new WaitForSeconds(seconds);
        // a rewind may have taken him back below the stage that called for these lines (the cut-off memory of stage 3)
        if (!inEnding && Level >= minLevel) yield return Play(lines);
    }

    Line[] GroupOf(Step s, string name)
    {
        var g = s != null && s.groups != null ? s.groups.FirstOrDefault(x => x.name == name) : null;
        return g != null && g.lines != null ? g.lines : new Line[0];
    }
    Line[] GroupOf(string ruleId, string name) => GroupOf(table.rules.FirstOrDefault(r => r.id == ruleId), name);

    // ------------------------------------------------------------------ effects named in the table
    IEnumerator Fx(string all)
    {
        foreach (var raw in all.Split(','))
        {
            var fx = raw.Trim();
            string arg = fx.Contains(":") ? fx.Substring(fx.IndexOf(':') + 1) : "";
            switch (fx.Split(':')[0])
            {
                case "black": yield return Fade(v => flow.FadeBlack = v, flow.FadeBlack, 1f, 0.6f); break;
                case "unblack": yield return Fade(v => flow.FadeBlack = v, flow.FadeBlack, 0f, 0.8f); break;
                case "flash": StartCoroutine(Fade(v => flow.FlashWhite = v, 1f, 0f, 0.9f)); break;
                case "blink": StartCoroutine(Blink()); break;
                case "dip":       // the film dries on the line: the room goes dark once and comes back
                    yield return Fade(v => flow.FadeBlack = v, 0f, 1f, 0.8f);
                    yield return new WaitForSeconds(1.2f);
                    yield return Fade(v => flow.FadeBlack = v, 1f, 0f, 0.8f);
                    break;
                case "shake": flow.Shake(0.35f); break;
                case "objective_off": objectiveOff = true; break;
                case "gray_on": hopeGray = true; break;
                case "gray_off": hopeGray = false; break;        // 2026-12-04 (user: "엄마 말 끝나고도 왜 계속 흑백임")
                case "song_on": hopeSong = true; break;
                case "voices_clear": voices.Clear(); nagN = 0; break;
                case "flag": GameState.Set(arg); break;
                case "unflag": GameState.Unset(arg); break;
                case "glow":          // glow:id[:lumen[:seconds]]
                    { var g = arg.Split(':'); flow.GlowOn(g[0], new Color(1f, 0.86f, 0.62f), g.Length > 1 ? Num(g[1], 60f) : 60f, g.Length > 2 ? Num(g[2], 3.5f) : 3.5f); }
                    break;
                case "look":
                    // 2026-11-30 (user: "사용 중 등 볼 때도 위로 올려 봤다가 다시 각도 바뀌는데 불필요한 이동"): with a framed
                    // shot in the same breath the head turned on its own first and the shot moved again after it.
                    // Then the head is set at once, unseen (the shot carries the eye), so after the shot it faces there
                    if (all.Contains("shot:") && !all.Contains("shot:off")) LookNow(arg); else LookAt(arg, 0f);
                    break;
                case "head_sag": LookAt(null, 0.45f); break;
                case "head_down": LookAt(null, 1.5f); break;
                case "paper": timedPaper = table.papers.FirstOrDefault(p => p.id == arg); paperUntil = Time.time + 8f; break;
                case "news_clear": news.Clear(); newsAt = new float[4]; break;
                case "still": yield return Still(); break;                // the picture now on screen is kept: the title dissolves out of it (j-05)
                case "crack": crackFrom = Time.time; crackRect = room != null ? room.PrintRect() : null; break;     // j-01: a white line runs down the photo (1.2 s)
                case "dawn": dawnFrom = Time.time; dawnUntil = Time.time + Num(arg, 7.6f); break;                  // j-03: dawn light at one side of the black
                case "ghost": ghostHold = Num(arg, 0f); break;            // endings: the doubled picture stays at this strength
                case "mem": yield return Mem(arg); break;                 // a memory begins / ends (d-01, i-01, l-03)
                case "cut": ShowCut(arg); break;                          // one shadow picture: res:x%:h%:seconds[:alpha[:fadeOut[:tag[:blink]]]]
                case "cut_fade": ghost.FadeCuts(null, Num(arg, 0.85f)); break;
                case "stand": yield return Stand(arg); break;
                case "dolly_stop": dollyGen++; break;
                case "pant": { var z = arg.Split(':'); StartCoroutine(Pant(Num(z[0], 1f), z.Length > 1 ? Num(z[1], 3f) : 3f)); } break;      // pant:0..1[:seconds]  his breath grows heavy (0: it stops)
                case "deafen": { var z = arg.Split(':'); StartCoroutine(Deafen(Num(z[0], 1f), z.Length > 1 ? Num(z[1], 1f) : 1f)); } break;   // deafen:0..1[:seconds]  every sound dulls (the ears close)
                case "dolly": { var z = arg.Split(':'); StartCoroutine(Dolly(Num(z[0], 70f), z.Length > 1 ? Num(z[1], 2.5f) : 2.5f)); } break;  // dolly:fov[:seconds]  the framed shot widens while it closes in
                case "shot": ShotTo(arg); break;                         // shot:px/py/pz:lx/ly/lz:fov[:seconds[:upx/upy/upz]] | shot:off[:seconds]  the framed view of the 시안
                case "soft": SoftOn(arg); break;                          // soft:node[:lumen] | soft:@x/y/z[:lumen]  the thing to touch now is softly bright until it is touched             // x/z:lookx/y/z[:seconds]  he steps there and looks
                case "dim": StartCoroutine(RigDim(Num(arg.Split(':')[0], 1f), arg.Contains(":") ? Num(arg.Split(':')[1], 0.4f) : 0.4f)); break;
                case "flicker": StartCoroutine(Flicker()); break;
                case "zoom":              // zoom:fov[:seconds]  the eye narrows on what it looks at (0: back to the walking view)
                    { var z = arg.Split(':'); StartCoroutine(Zoom(Num(z[0], 0f), z.Length > 1 ? Num(z[1], 0.8f) : 0.8f)); }
                    break;         // the safelight catches once
                case "warmflash": StartCoroutine(Fade(v => flow.FlashWhite = v, 0.85f, 0f, 0.5f)); break;
                case "pic":           // a-04: one snapshot stays on the black for 2.4 s (a frame of that day, still in the camera)
                    picTex = Resources.Load<Texture2D>("Story/Tex/" + arg); picFrom = Time.time + 0.2f; picUntil = picFrom + 2.4f;
                    break;
                case "rise":          // b-03: the light that was just switched on comes up over `arg` seconds
                    StartCoroutine(RigRise(float.TryParse(arg, System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var rs) ? rs : 3f, 0f));
                    break;
                case "blip":          // b-05: pressed too early, the safelight shows the sink wall dimly for 0.3 s and goes out
                    StartCoroutine(Blip());
                    break;
                case "lamp_breathe":      // b-02: the lamp over the door catches twice before it stays on (lamp_buzz_on: 0.02 / 0.24 / 0.52 s)
                    Sfx.Play("lamp_buzz_on", 0.4f);
                    yield return new WaitForSeconds(0.02f);
                    flow.Lamp(true); yield return new WaitForSeconds(0.12f); flow.Lamp(false); yield return new WaitForSeconds(0.10f);
                    flow.Lamp(true); yield return new WaitForSeconds(0.14f); flow.Lamp(false); yield return new WaitForSeconds(0.14f);
                    break;
                case "inspect":           // a paper is brought up close without a click (the note by the fan switch)
                    {
                        var h = FindObjectsByType<Hotspot>(FindObjectsSortMode.None).FirstOrDefault(x => x.id == arg);
                        if (h != null && insp.enabled && insp.Current == null && !insp.Busy) insp.Inspect(h);
                    }
                    break;
                case "radio": radioOn = arg == "1"; break;                   // the radio upstairs, heard through the open door / on the stairs
                case "hush": hushed = arg == "1"; break;                     // k-04: every sound of the room stops first
                case "door_shut":
                    SetObjective(null);
                    GameState.Set("door_shut");
                    yield return flow.ShutDoor3();
                    radioOn = false; Sfx.StopLoop("radio_upstairs_loop", 0.02f);     // 시안 b-01 11.85 s: the radio is cut off with the slam
                    flow.Switches3();
                    break;
                case "door_open": StartCoroutine(OpenDoor()); break;
                case "door_drift": StartCoroutine(DoorDrift()); break;       // b-01: the steel door swings to under its own weight and stops a hand's breadth open
                case "after_keep":        // e-01 시안 3: what the eye keeps of the lit bench when the light goes out (fades over 4 s)
                    // 2026-12-01: taken out (user: a purple something covered the screen while winding in the dark).
                    // The after-image camera rendered from the head, not the framing, and came out purple in the build.
                    break;
                case "after_off": ghost.AfterWant = 0f; ghost.AfterAlpha = 0f; break;
                case "smear":             // a-03: the line on screen goes out of focus (smear:amount:seconds)
                    { var z = arg.Split(':'); StartCoroutine(Fade(v => flow.Smear3 = v, flow.Smear3, Num(z[0], 0f), z.Length > 1 ? Num(z[1], 0.4f) : 0.4f)); }
                    break;
                case "row":               // l-02 시안 10: the line he is reading is lit on the paper (row:node:y0:y1, fractions from the top; row:off)
                    { var z = arg.Split(':'); rowNode = z.Length > 2 ? GameFlow.RoomNode(z[0]) : null; if (z.Length > 2) { rowA = Num(z[1], 0f); rowB = Num(z[2], 1f); rowFrom = Time.time; } }
                    break;
                case "lamp_on": case "safelight_on": case "amber": case "bulb": case "lights_off": case "lights_on": case "fan_trip": case "fan_on": case "camera_show":
                    StateFx(fx); break;
                case "fork":      // 15-8: the road is set by how drunk he is at this moment
                    GameState.Set(Drunk ? "fork_drunk" : "fork_clear");
                    Debug.Log($"Flow3: FORK intox {intox:0.00} -> {(Drunk ? "drunk (the two frames are torn)" : "clear")}");
                    break;
                case "after_bulb": if (Has("printed3")) jump = "j-02"; break;
                case "decide": jump = DecideAtDoor(); break;
                default:
                    {
                        var e = room != null ? room.Fx(fx) : null;      // "r:..." the real props (Room3)
                        if (e != null) yield return e; else Debug.LogWarning("Flow3: unknown fx " + fx);
                    }
                    break;
            }
        }
    }

    // effects that are only a change of state: also replayed at once when a dev start skips over them
    void StateFx(string fx)
    {
        switch (fx)
        {
            case "door_shut": GameState.Set("door_shut"); break;
            case "lamp_on": GameState.Set("lamp_on"); break;
            case "safelight_on": GameState.Set("safelight_on"); break;
            case "amber": GameState.Set("filter_amber"); break;
            case "bulb": GameState.Set("bulb_on"); break;
            case "lights_off": GameState.Set("lights_off"); break;
            case "lights_on": GameState.Unset("lights_off"); break;
            case "fan_trip": GameState.Set("fan_tripped"); break;      // from here the air gets worse
            case "fan_on":
                GameState.Set("fan_fixed");
                fanJustFixed = true; fanLoopAt = -1f;
                lateFixFactor = intox >= ForkThreshold ? LateFixFallFactor : 1f;
                soberDue = intox >= ForkThreshold;      // 15-10: one thought when the head clears (only a sign, decides nothing)
                break;
            case "camera_show": { var p = GameFlow.PickableOf("P18_film_camera"); if (p != null) p.SetVisible(true); } break;
            default: return;
        }
        ApplyLights();
    }

    // the light the flags ask for (also after a rewind and a dev start)
    void ApplyLights()
    {
        if (!Has("door_shut")) return;        // the stairs and the open door are the intro's
        string rig = Has("bulb_on") ? "Act3b_Bulb" : Has("lights_off") ? "Act0_Darkness" : Has("filter_amber") ? "Act2_Amber" : Has("safelight_on") ? "Act1_Red" : "Act0_Darkness";
        if (ActRig.Current != rig) ActRig.Set(rig);
        flow.Switches3();
        bool lamp = Has("lamp_on") && !Has("lights_off");     // e-01: the lamp over the door goes out with the safelight
        flow.Lamp(lamp);
        if (!lamp) GameFlow.RigLight("InUseLamp", false);
        // 2026-11-30 (e-01 대조, user "그렇게 고쳐"): in the full dark the green glow of the timer was the brightest thing on
        // screen; the 시안 has nothing but the after-image. It is out while the lights are off
        GameFlow.RigLight("Timer", !Has("lights_off"));
    }

    // j-06 / j-01: the moment the door is opened (15-10)
    string DecideAtDoor()
    {
        bool stay = !Has("film_torn") || Has("fan_fixed");   // 사용자 결정(2026-11-29): 찢은 뒤 환풍기를 고쳤으면 기다릴 필요 없이 그대로 살기. 맑아지는 것은 화면 연출일 뿐
        Debug.Log($"Flow3: DOOR torn {Has("film_torn")} fan fixed {Has("fan_fixed")} intox {intox:0.00} -> {(stay ? "stay" : "murder")}");
        return stay ? "j-06#2" : "j-01";
    }

    static float Num(string s, float def) => float.TryParse(s, System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var v) ? v : def;
    static Vector3 Vec(string s) { var a = s.Split('/'); return a.Length == 2 ? new Vector3(Num(a[0], 0), 0f, Num(a[1], 0)) : new Vector3(Num(a[0], 0), Num(a[1], 0), Num(a[2], 0)); }

    // ---- the lamps of the rigs, dimmed and raised together (their full values are read once)
    readonly Dictionary<Light, float> fullLm = new Dictionary<Light, float>();
    float rigK = 1f;
    void RigScale(float k)
    {
        var root = GameObject.Find("Lights"); if (root == null) return;
        if (fullLm.Count == 0) foreach (var l in root.GetComponentsInChildren<Light>(true)) fullLm[l] = l.intensity;
        rigK = k;
        foreach (var kv in fullLm) if (kv.Key != null && kv.Key.name != "InUseLamp") kv.Key.intensity = kv.Value * k;
    }
    IEnumerator RigDim(float to, float sec)
    {
        float from = rigK;
        for (float t = 0; t < 1; t += Time.deltaTime / Mathf.Max(0.01f, sec)) { RigScale(Mathf.Lerp(from, to, t)); yield return null; }
        RigScale(to);
    }
    // j-05 시안 4: the last picture of an ending is the first picture of the title
    public static Texture2D EndStill; public static float EndStillZoom = 1f;
    float crackFrom = -9f, dawnFrom = -99f, dawnUntil = -99f, ghostHold; Rect? crackRect;
    IEnumerator Still()
    {
        bool was = GameFlow.HideOverlay;
        GameFlow.HideOverlay = true;
        yield return new WaitForEndOfFrame();
        if (EndStill != null) Destroy(EndStill);
        EndStill = ScreenCapture.CaptureScreenshotAsTexture();
        if (EndStill != null) DontDestroyOnLoad(EndStill);
        GameFlow.HideOverlay = was;
        yield return null;
    }
    float baseFov, zoomGoal;
    IEnumerator Zoom(float fov, float sec)
    {
        if (baseFov <= 0f) baseFov = insp.cam.fieldOfView;
        float to = fov <= 0f ? baseFov : fov, from = insp.cam.fieldOfView;
        zoomGoal = to;
        for (float t = 0; t < 1 && zoomGoal == to; t += Time.deltaTime / Mathf.Max(0.01f, sec)) { insp.cam.fieldOfView = Mathf.Lerp(from, to, Mathf.SmoothStep(0, 1, t)); yield return null; }
        if (zoomGoal == to) insp.cam.fieldOfView = to;
    }
    IEnumerator Flicker()
    {
        float k = rigK;
        yield return RigDim(0.3f * k, 0.12f);
        yield return new WaitForSeconds(0.03f);
        yield return RigDim(k, 0.12f);
    }

    // d-01 시안 1: the safelight catches once, the room turns to the amber light she worked in and goes soft, a warm
    // glow stands where the shadows will be.
    bool memOn;
    IEnumerator Mem(string arg)
    {
        if (arg == "off")
        {
            if (!memOn) yield break;
            memOn = false;
            ghost.SoftWant = 0f; ghost.GlowWant = 0f;
            yield return RigDim(0.3f, 0.3f);
            ApplyLights();
            yield return RigDim(1f, 0.5f);
            yield break;
        }
        var p = arg.Split(':');
        yield return RigDim(0.3f, 0.12f);
        memOn = true;
        if (Has("door_shut") && !Has("bulb_on") && ActRig.Current != "Act2_Amber") ActRig.Set("Act2_Amber");
        ghost.SoftWant = 0.55f; ghost.GlowWant = 0.4f;
        ghost.GlowAt = new Vector2(p.Length > 1 ? Num(p[1], 30f) / 100f : 0.3f, 0.45f);
        yield return RigDim(1f, 0.5f);
    }
    void ShowCut(string arg)
    {
        var p = arg.Split(':');
        if (p.Length < 4) { Debug.LogWarning("Flow3: cut needs res:x:h:seconds (" + arg + ")"); return; }
        var c = ghost.Show(p[0], Num(p[1], 30f), Num(p[2], 90f), Num(p[3], 2f), p.Length > 4 ? Num(p[4], 1f) : 1f, p.Length > 5 ? Num(p[5], 0.35f) : 0.35f, p.Length > 6 ? p[6] : null, !holding || p.Length > 6);
        if (c != null && p.Length > 7) c.blink = Num(p[7], 0f);
    }
    IEnumerator Stand(string arg)
    {
        var p = arg.Split(':');
        if (p.Length < 2) yield break;
        if (insp.Current != null) insp.ForceExit();
        bool was = holding; Hold(true);
        var cam = insp.cam.transform;
        Vector3 p0 = walker.transform.position, p1 = Vec(p[0]), l0 = cam.position + cam.forward * 1.5f, l1 = Vec(p[1]);
        float sec = p.Length > 2 ? Num(p[2], 1f) : 1f;
        // 2026-11-30: from across the room the 0.5 s step slid him metres in a blink; the step takes the time its way needs
        var flat0 = Vector3.ProjectOnPlane(cam.forward, Vector3.up); var flat1 = Vector3.ProjectOnPlane(l1 - p1, Vector3.up);
        float turn = flat0.sqrMagnitude > 1e-4f && flat1.sqrMagnitude > 1e-4f ? Vector3.Angle(flat0, flat1) : 0f;
        sec = Mathf.Max(sec, Mathf.Min(2.2f, 0.35f + Vector3.Distance(p0, p1) * 0.6f + turn / 90f * 0.45f));
        for (float t = 0; t < 1; t += Time.deltaTime / sec)
        {
            float e = Mathf.SmoothStep(0, 1, t);
            walker.PlaceAndLookArc(p0, p1, l0, l1, e);
            yield return null;
        }
        walker.PlaceAndLook(p1, l1);
        if (!was) Hold(false);
    }

    // 2026-11-30 (user: "찢어 버려 할 때 귀가 먹먹해지면 좋겠음, 돌리 줌 되면서"): the ears close. A low-pass on the
    // listener dulls every sound (room, voices, the tear itself), a thin ring comes up under it; 0 opens them again.
    AudioLowPassFilter earLp; float deafNow; int deafGen;
    float pant; bool pantStopping; int pantGen, dollyGen;
    IEnumerator Pant(float to, float sec)
    {
        int gen = ++pantGen; float from = pant; pantStopping = to <= 0.01f;
        for (float t = 0; t < 1; t += Time.deltaTime / Mathf.Max(0.01f, sec))
        {
            if (gen != pantGen) yield break;
            pant = Mathf.Lerp(from, to, t);       // steadily heavier (linear: it keeps climbing to the tear)
            yield return null;
        }
        pant = to;
        if (pantStopping) { yield return new WaitForSeconds(0.6f); if (gen == pantGen) pantStopping = false; }
    }
    IEnumerator Deafen(float to, float sec)
    {
        var lis = FindAnyObjectByType<AudioListener>();
        if (lis == null) yield break;
        if (earLp == null) earLp = lis.GetComponent<AudioLowPassFilter>();
        if (earLp == null) earLp = lis.gameObject.AddComponent<AudioLowPassFilter>();
        earLp.enabled = true;
        int gen = ++deafGen; float from = deafNow;
        if (to > 0.5f && from < 0.5f) Sfx.Play("ear_muffle", 0.45f);      // the ring under it comes from Loops (deafNow)
        for (float t = 0; t < 1; t += Time.deltaTime / Mathf.Max(0.01f, sec))
        {
            if (gen != deafGen) yield break;
            SetDeaf(Mathf.Lerp(from, to, Mathf.SmoothStep(0, 1, t)));
            yield return null;
        }
        SetDeaf(to);
    }
    void SetDeaf(float k)
    {
        deafNow = Mathf.Clamp01(k);
        if (earLp == null) return;
        earLp.cutoffFrequency = Mathf.Lerp(22000f, 420f, Mathf.Sqrt(deafNow));
        earLp.lowpassResonanceQ = Mathf.Lerp(1f, 1.6f, deafNow);
        AudioListener.volume = Mathf.Lerp(1f, 0.7f, deafNow);
        if (deafNow <= 0.001f) earLp.enabled = false;
    }
    // the dolly zoom: the framed shot's field of view widens while the camera moves in on what it looks at so that thing
    // keeps its size and the room behind it stretches away (needs a framed shot; the head's own view is left alone)
    IEnumerator Dolly(float fovTo, float sec)
    {
        if (!shotOn || !shotLookSet) yield break;
        var cam = insp.cam; int gen = shotGen, dg = ++dollyGen;
        Vector3 look = shotLook, p0 = shotP; float f0 = cam.fieldOfView;
        Vector3 dir = (p0 - look); float d0 = dir.magnitude; if (d0 < 0.05f) yield break; dir /= d0;
        float k0 = Mathf.Tan(f0 * Mathf.Deg2Rad / 2f);
        zoomGoal = -1f;
        for (float t = 0; t < 1; t += Time.deltaTime / Mathf.Max(0.01f, sec))
        {
            if (gen != shotGen || !shotOn || dg != dollyGen) yield break;      // dolly_stop: it freezes where it is
            float f = Mathf.Lerp(f0, fovTo, Mathf.SmoothStep(0, 1, t));
            float d = d0 * k0 / Mathf.Tan(f * Mathf.Deg2Rad / 2f);
            shotP = look + dir * d; camP = shotP;          // no lag: the effect lives on the exact pairing of place and lens
            cam.fieldOfView = f;
            yield return null;
        }
    }

    static IEnumerator Fade(Action<float> set, float a, float b, float sec)
    {
        for (float t = 0; t < 1; t += Time.deltaTime / sec) { set(Mathf.Lerp(a, b, t)); yield return null; }
        set(b);
    }

    Texture2D picTex; float picFrom, picUntil;
    IEnumerator RigRise(float sec, float from)
    {
        var root = GameObject.Find("Lights"); var rig = root != null ? root.transform.Find(ActRig.Current ?? "") : null;
        if (rig == null) yield break;
        var ls = rig.GetComponentsInChildren<Light>(true); var full = ls.Select(l => l.intensity).ToArray();
        for (float t = 0; t < 1; t += Time.deltaTime / sec)
        {
            float k = Mathf.Lerp(from, 1f, Mathf.SmoothStep(0, 1, t));
            for (int i = 0; i < ls.Length; i++) if (ls[i] != null) ls[i].intensity = full[i] * k;
            yield return null;
        }
        for (int i = 0; i < ls.Length; i++) if (ls[i] != null) ls[i].intensity = full[i];
    }
    IEnumerator Blip()
    {
        var root = GameObject.Find("Lights"); var red = root != null ? root.transform.Find("Act1_Red") : null;
        if (red == null || red.gameObject.activeSelf) yield break;
        var ls = red.GetComponentsInChildren<Light>(true); var full = ls.Select(l => l.intensity).ToArray();
        for (int i = 0; i < ls.Length; i++) ls[i].intensity = full[i] * 0.22f;
        red.gameObject.SetActive(true);
        yield return new WaitForSeconds(0.3f);
        red.gameObject.SetActive(false);
        for (int i = 0; i < ls.Length; i++) ls[i].intensity = full[i];
    }

    IEnumerator Blink()
    {
        flow.FadeBlack = 1f;
        yield return new WaitForSeconds(0.3f);
        flow.FadeBlack = 0f;
    }

    IEnumerator DoorDrift()
    {
        var leaf = GameFlow.RoomNode("R04_door_leaf"); if (leaf == null || Has("door_shut")) yield break;
        float a0 = leaf.localEulerAngles.y; if (a0 > 180f) a0 -= 360f;
        // 시안 b-01 0.9 s: it closes over 1.6 s, faster as it comes, and stops short (the cloth on the floor): [툭]
        for (float t = 0; t < 1 && !Has("door_shut"); t += Time.deltaTime / 1.6f) { leaf.localRotation = Quaternion.Euler(0f, Mathf.Lerp(a0, 7f, t * t), 0f); yield return null; }
        if (!Has("door_shut")) leaf.localRotation = Quaternion.Euler(0f, 7f, 0f);
    }
    Transform rowNode; float rowA, rowB, rowFrom;

    IEnumerator OpenDoor()
    {
        var leaf = GameFlow.RoomNode("R04_door_leaf"); var seal = GameFlow.RoomNode("R04_door_seal");
        if (room != null) room.Unbolt();
        if (seal != null) seal.gameObject.SetActive(false);
        if (leaf == null) yield break;
        float a0 = leaf.localEulerAngles.y;
        // 2026-11-29 first run (j-06): he stands at the latch when it opens, the leaf swung into his face and filled
        // the screen. While it opens he steps back to where the intro left him, facing the doorway and the stairs.
        var cam = insp.cam.transform;
        Vector3 p0 = walker.transform.position, p1 = new Vector3(-0.6f, 0f, -1.65f);
        Vector3 l0 = cam.position + cam.forward * 1.5f, l1 = new Vector3(-0.6f, 1.4f, -3f);
        bool step = holding && insp.Current == null;
        for (float t = 0; t < 1; t += Time.deltaTime / 1.2f)
        {
            float e = Mathf.SmoothStep(0, 1, t);
            leaf.localRotation = Quaternion.Euler(0f, Mathf.LerpAngle(a0, 60f, e), 0f);
            if (step) walker.PlaceAndLookArc(p0, p1, l0, l1, e);
            yield return null;
        }
        leaf.localRotation = Quaternion.Euler(0f, 60f, 0f);
        if (step) walker.PlaceAndLook(p1, l1);
    }

    void LookNow(string node)
    {
        var t = GameFlow.RoomNode(node);
        var r = t != null ? t.GetComponentInChildren<Renderer>() : null;
        if (r == null) return;
        // hold the view where it is before the head turns under it: the shot that follows starts from here
        // 2026-11-30 (user: "서랍 열기 왜 이상한 곳을 봤다가 보는 거야"): camInit = false let the next LateUpdate take the
        // camera's place AFTER the head had turned under it, so the screen jumped to the turned head for a frame and
        // then swung back to the held view before the shot moved on. What is shown now starts from the held view itself.
        if (!shotOn) { var c = insp.cam.transform; shotP = c.position; shotR = c.rotation; shotOn = true; shotLeaving = false; shotRelease = false; camP = shotP; camR = shotR; camInit = true; swayK = 0f; }
        walker.PlaceAndLook(walker.transform.position, r.bounds.center);
    }

    // turn the head to a room object, or (node == null) let it drop by `down` metres at one metre ahead
    void LookAt(string node, float down)
    {
        if (insp.Current != null) return;      // reading something up close: the view stays
        var cam = insp.cam.transform;
        Vector3 target;
        if (node != null)
        {
            var t = GameFlow.RoomNode(node);
            var r = t != null ? t.GetComponentInChildren<Renderer>() : null;
            if (r == null) return;
            target = r.bounds.center;
        }
        else
        {
            var flat = Vector3.ProjectOnPlane(cam.forward, Vector3.up);
            if (flat.sqrMagnitude < 0.01f) flat = walker.transform.forward;
            target = cam.position + flat.normalized - Vector3.up * down;
        }
        flow.TurnHead(target, 0.8f);
    }

    void Hold(bool on)
    {
        holding = on;
        insp.enabled = !on;
        walker.enabled = !on && insp.Current == null;
    }

    // ------------------------------------------------------------------ clicks (from InspectController)
    public string LabelFor(Hotspot h)
    {
        if (h == null || !running) return null;
        var l = table.labels.FirstOrDefault(x => x.id == h.id);
        return l != null && All(l.needs, true) ? l.label : null;
    }

    // "" when a click on it does something now (it is framed in amber), null when not
    public string ActionFor(Hotspot h)
    {
        if (h == null || !running || holding || LabelFor(h) == null) return null;
        var c = Top;
        if (c != null && c.act != null && IsInput(c.act.how) && !c.done && c.gesture == null)
        {
            if (h.id == TargetOf(c.act)) return "";
            if (c.act.how == "count" && !Empty(c.act.with) && h.id == c.act.with) return "";
            if (c.act.how == "count" && h.id == c.act.to) return "";      // 2026-12-02: the storage bottle is always the way out
            if (c.act.wrong != null && c.act.wrong.Any(w => Match(w.target, h.id))) return "";
        }
        if (table.extras.Any(e => e.gaze <= 0 && Match(e.target, h.id) && Ok(e))) return "";
        return CanInspect(h) ? "" : null;
    }

    public bool CanInspect(Hotspot h) => h != null && h.hasInspect && table.papers.Any(p => p.target == h.id);

    bool Ok(Extra e) => All(e.needs, true) && All(e.lacks, false);

    // true: taken (InspectController does nothing more). false: it may still open a close look.
    public bool OnClick(Hotspot h)
    {
        if (!running || h == null || holding || mistakeBusy) return true;
        // 2026-12-05 (user: "주인공 말할 때 아래 뭔지는 보여도 클릭은 안 되게… 대사중에는 못하고 왼쪽 위에 목표가 뜨면 되게"):
        // while a line is on screen the label still shows, but a click does nothing (two moments no longer overlap)
        if (flow.LineBusy) return true;
        // 2026-12-05 (user: 문 닫자마자 '도윤이랑 약 타는 법'을 읽는 장면이 나옴 → "기억 전엔 못 누름"): the chart answers
        // only once the film is out and mother's memory of the ratios has come (d-01)
        if (h.id == "D11_process_chart" && !Has("film_out")) return true;
        var c = Top;
        // 2026-12-02 확정안 (user: "이미 한 약병을 또 클릭하면 이 약은 이미 완료했어 와 같이 뜨고 확대는 안 됐으면"):
        // a stock bottle whose chemical is already mixed answers with a thought, no close look
        int doneMix = DoneBottle(c, h.id);
        if (doneMix >= 0) { StartCoroutine(Play(GroupOf(table.steps.FirstOrDefault(s => s.id == "d-02"), "done_" + doneMix))); return true; }
        if (c != null && c.act != null && IsInput(c.act.how) && !c.done && c.gesture == null)
        {
            if (c.act.how == "count")
            {
                // d-02 시안 2: each press pours one mark from the bottle; the storage bottle ends it. Nothing says
                // whether the count was right.
                if (h.id == TargetOf(c.act)) { if (!c.pouring) StartCoroutine(PourOne(c, false)); return true; }
                if (!Empty(c.act.with) && h.id == c.act.with) { if (!c.pouring) StartCoroutine(PourOne(c, true)); return true; }
                // 2026-12-02 확정안 (user: "누르면 아직 약을 타지 않았다 와 같이 말이 나오고, 뭐라도 넣었으면 누를 수 있지만,
                // 잘못된 비율이어서 싱크대에 쏟을 때 잘못 계량했다"): the storage bottle can always be pressed
                if (h.id == c.act.to)
                {
                    if (c.pouring) return true;
                    if (c.count == 0 && c.count2 == 0) StartCoroutine(Play(GroupOf(c.step, "store_early")));
                    else StartCoroutine(PourEnd(c));
                    return true;
                }
                // (user: "공중에 약병이 있는 도중에 조색액 클릭하면 약병 옵젝이 겹침"): while a bottle is out over the
                // cylinder, the other bottles do not answer
                if (IsChemBottle(h.id) && (c.pouring || (room != null && room.BottleOut))) return true;
            }
            else if (h.id == TargetOf(c.act))
            {
                if (c.act.how == "click") c.done = true; else BeginGesture(c);
                return true;
            }
            var w = c.act.wrong != null ? c.act.wrong.FirstOrDefault(x => Match(x.target, h.id)) : null;
            if (w != null) { StartCoroutine(Mistake(c, w)); return true; }
        }
        var e = table.extras.FirstOrDefault(x => x.gaze <= 0 && Match(x.target, h.id) && Ok(x));
        if (e == null) return !CanInspect(h);
        if (!extrasOn.Contains(e.id) && (Empty(e.call) || !extraBusy)) StartCoroutine(RunExtra(e));
        return !CanInspect(h);
    }

    static bool IsChemBottle(string id) => id != null && (id.StartsWith("P08_chem_bottle_") || id.StartsWith("N15_storage_bottle_"));
    // the stock bottle of a chemical already mixed (0 developer, 1 stop, 2 fixer), or -1
    int DoneBottle(Ctx c, string id)
    {
        if (id == null || !id.StartsWith("P08_chem_bottle_")) return -1;
        var d02 = table.steps.FirstOrDefault(s => s.id == "d-02");
        if (d02 == null || d02.acts == null) return -1;
        int upTo = Has("chems_mixed") ? d02.acts.Length : c != null && c.step == d02 && c.act != null ? Array.IndexOf(d02.acts, c.act) : 0;
        for (int i = 0; i < upTo && i < d02.acts.Length; i++)
            if (d02.acts[i].how == "count" && d02.acts[i].target == id && int.TryParse(d02.acts[i].note, out int n)) return n;
        return -1;
    }
    static string ChemName(string note) => note == "0" ? "현상액" : note == "1" ? "정지액" : note == "2" ? "정착액" : "";

    IEnumerator PourOne(Ctx c, bool dil)
    {
        c.pouring = true;
        if (dil) c.count2++; else c.count++;
        string bottle = dil ? c.act.with.Substring(c.act.with.LastIndexOf('_') + 1) : c.act.note;
        var e = room != null ? room.Fx("r:pour_one:" + bottle) : null;      // switching bottles puts the other one back first
        if (e != null) yield return e;
        // 2026-11-30 (user: "약병 따르는 거 자체가 이해가 힘듦 어케 해야할지 직관적이지 못함"): he counts the marks
        // under his breath, and after the first mark the next bottle begins to glow softly, with a thought the first time.
        // 2026-12-01: stock first, then the 세정액 (the stock bottle goes back by itself), then the storage bottle.
        bool two = !Empty(c.act.with);
        flow.Caption(two ? (dil ? "세정액 " : "원액 ") + CountWord(dil ? c.count2 : c.count) : CountWord(c.count), 1.3f);
        if (!dil && c.count == 1)
        {
            flow.GlowOn(two ? c.act.with : c.act.to, new Color(1f, 0.82f, 0.55f), 30f, 6f);
            if (!pourHintSaid) { pourHintSaid = true; StartCoroutine(Play(GroupOf(c.step, "pour_first"))); }
        }
        if (dil && c.count2 == 1)
        {
            flow.GlowOn(c.act.to, new Color(1f, 0.82f, 0.55f), 30f, 6f);
            if (!dilHintSaid) { dilHintSaid = true; StartCoroutine(Play(GroupOf(c.step, "dil_first"))); }
        }
        c.pouring = false;
    }
    bool pourHintSaid, dilHintSaid;
    static readonly string[] Counts = { "한 칸", "두 칸", "세 칸", "네 칸", "다섯 칸", "여섯 칸", "일곱 칸", "여덟 칸", "아홉 칸", "열 칸" };
    static string CountWord(int n) => n >= 1 && n <= Counts.Length ? Counts[n - 1] : n + " 칸";
    IEnumerator PourEnd(Ctx c)
    {
        c.pouring = true;
        if (!Empty(c.act.with))
        {
            // 2026-12-01 (user: "비율 실패하면 다시"): the 세정액 must be `dil` marks for every stock mark. Right: into
            // the storage bottle. Wrong: down the sink, a thought, and the same chemical again from the start.
            bool ok = c.count2 == Mathf.RoundToInt(c.count * c.act.dil);
            Debug.Log($"Flow3: mixed bottle {c.act.note}: stock {c.count}, 세정액 {c.count2} (1:{c.act.dil})" + (ok ? "" : " -> wrong, again"));
            var fx = room != null ? room.Fx(ok ? "r:pour_done:" + c.act.note : "r:pour_fail") : null;
            if (fx != null) yield return fx;
            if (!ok)
            {
                c.count = 0; c.count2 = 0;
                c.pouring = false;      // the hands are free again while he says it (clicks were dropped for 2.5 s)
                yield return Play(GroupOf(c.step, "ratio_wrong"));
                yield break;
            }
            c.pouring = false;
            c.done = true;
            yield break;
        }
        int need = Mathf.RoundToInt(c.act.arg), over = c.count - need;
        if (c.act.note == "0") over = c.count - 6;                      // developer: water is twice the stock whatever the count; only an overfull cylinder is strong
        var e = room != null ? room.Fx("r:pour_done:" + c.act.note) : null;
        if (e != null) yield return e;
        Debug.Log($"Flow3: mixed bottle {c.act.note}: {c.count} marks (mother's {need})" + (over > 0 ? " -> too strong" : ""));
        if (over > 0)
        {
            // too strong: no word says so. The smell and the cough do (l-04), and the air gets worse faster.
            AddIntox(Mathf.Min(0.45f, 0.15f * over));
            GameState.Set("mix_strong");
            StartCoroutine(Play(GroupOf("l-04", "m1")));
        }
        c.pouring = false;
        c.done = true;
    }

    // things outside the step order: fixing the fan (k-05), the locked door, printing the other two frames
    IEnumerator RunExtra(Extra e)
    {
        extrasOn.Add(e.id);
        if (Empty(e.fx) || !e.fx.Contains("paper:")) paperUntil = 0f;      // the next thing is touched: the glanced paper goes
        GameState.Set(e.flag);
        bool held = e.hold && !holding;
        if (held) Hold(true);
        if (!Empty(e.fx)) yield return Fx(e.fx);
        yield return Play(e.lines);
        if (held) Hold(false);
        int i = IndexOf(e.call);
        if (i >= 0 && !abort)
        {
            string was = objective;
            yield return RunStep(table.steps[i]);
            SetObjective(was);
        }
        extrasOn.Remove(e.id);
    }

    // l-04: no word says "wrong". The body answers; three in a row in one step and the step is rewound.
    IEnumerator Mistake(Ctx c, Wrong w)
    {
        if (!w.free)
        {
            wrongStreak++;
            // 2026-12-02 확정안: a mistake no longer adds to the air (only the cough and the smell answer it)
            Debug.Log($"Flow3: wrong action {wrongStreak} in {KeyOf(c.step)}");
            if (wrongStreak >= WrongsToRewind && w.skip == 0) { abort = true; yield break; }
        }
        mistakeBusy = true;
        if (!Empty(w.fx)) yield return Fx(w.fx);
        mistakeBusy = false;
        // a named group of the step (the wrong bottle: smell, cough, and twenty seconds later the nose gone numb) runs
        // on its own so the hands are free meanwhile
        bool grouped = !Empty(w.group);
        if (grouped) StartCoroutine(Play(GroupOf(c.step, w.group)));
        yield return Play(w.lines);
        if (!w.free)
        {
            if (!grouped && (w.lines == null || w.lines.Length == 0)) yield return Play(GroupOf("l-04", "m1"));
            if (wrongStreak == 2) yield return Play(GroupOf("l-04", "m2"));
            yield return Play(GroupOf("l-04", "drunk"));
            if (Level >= 2 && !k03Done) { k03Done = true; yield return Play(GroupOf("k-03", "first_mistake")); }
        }
        if (w.skip > 0 && !abort) { c.skip = w.skip; c.done = true; }
    }

    // the step's material is gone (all paper spoilt, the mixed chemicals poured away, the film saw light):
    // call this from the prop logic when it exists; the step is rewound like after three wrong actions
    public void MaterialGone() { if (running && !inEnding) abort = true; }

    // ------------------------------------------------------------------ rewind (l-04, no game over)
    void Capture()
    {
        snap = new Snapshot { flags = new List<string>(GameState.All), intox = intox, levelSeen = levelSeen, k03Done = k03Done, lvl3Said = lvl3Said };
    }

    IEnumerator Rewind(Step s)
    {
        Debug.Log("Flow3: REWIND to the start of " + KeyOf(s));
        stack.Clear(); voices.Clear(); extrasOn.Clear(); focusing = false; timerOn = false; hushed = false;
        deafGen++; SetDeaf(0f); pantGen++; pant = 0f; pantStopping = false;
        ShotTo("off:0.3");
        flow.ClearLines3();
        foreach (var l in GroupOf("l-04", "rewind")) if (l.k == "sound") flow.Caption(l.t, l.sec > 0 ? l.sec : 2f);
        Hold(true);
        yield return new WaitForSeconds(1.2f);
        yield return Fade(v => flow.FlashWhite = v, 0f, 1f, 1.2f);      // the room bleaches like paper before the developer
        GameState.Clear();
        foreach (var f in snap.flags) GameState.Set(f);
        intox = snap.intox; levelSeen = snap.levelSeen; k03Done = snap.k03Done; lvl3Said = snap.lvl3Said;
        ApplyLights();
        RestoreObjects(snap);
        abort = false;
        yield return new WaitForSeconds(0.4f);
        yield return Fade(v => flow.FlashWhite = v, 1f, 0f, 2.6f);      // and comes up again, as it was when the step began
        Hold(false);
    }

    // every lasting state of a prop is a flag: Room3 puts the room back to what the restored flags say
    void RestoreObjects(Snapshot s)
    {
        mistakeBusy = false;
        if (room != null) room.Sync();
    }

    // ------------------------------------------------------------------ gestures (누른 채 좌우)
    void BeginGesture(Ctx c)
    {
        c.gesture = c.act.how == "rock" ? RockDriver : c.act.how == "wind" ? WindDriver : c.act.how == "crank" ? CrankDriver : FocusDriver;
        c.gesture.Begin(c.act.arg);
        focusing = c.act.how == "focus";
        Hold(true);
        if (room != null) room.GestureBegin(c.act.how, KeyOf(c.step));
        if (!Empty(c.act.view)) ShotTo(c.act.view);
        StartCoroutine(Play(GroupOf(c.step, "ev_start")));
    }

    // 2026-11-30 (user: "뭘 감는 액션은 스크롤로도"): a turning act (reel, crank, focus knob) also begins when the wheel
    // turns while the eye is on the thing, without the click first
    void WheelStart(Ctx c)
    {
        var how = c.act.how;
        if (how != "wind" && how != "crank" && how != "focus") return;
        if (holding || mistakeBusy || insp.Current != null) return;
        // 2026-12-01 (user: "카메라 찾아서 들었는데 왜 내려짐?"): the camera stays in the hands after its back is read
        // (c-02); its click box is off while held, so a press or the wheel starts the rewind on it
        if (room != null && room.Holds(TargetOf(c.act)) && (Mathf.Abs(PlayInput.Scroll) > 0.01f || PlayInput.GetMouseButtonDown(0))) { BeginGesture(c); GestureTick(c); return; }
        if (Mathf.Abs(PlayInput.Scroll) < 0.01f) return;
        // 2026-12-01 (user: "처음 필름 감을 때 휠 돌리다가 안 됨. 카메라 한 번 돌렸다 해야 됨"): with the framing held on
        // the tank the screen's centre lands on the open reel inside, which is not part of the tank's click box, so the
        // aim was nothing until the mouse moved the eye. An act that frames its thing takes the wheel without the aim.
        bool onIt = insp.Aimed != null && insp.Aimed.id == TargetOf(c.act);
        if (!onIt && (Empty(c.act.view) || !shotOn)) return;
        BeginGesture(c);
        GestureTick(c);          // the notch that started it counts too
    }
    // 2026-12-01 (user: "우클릭 누르면 확대 풀리는데 풀리면 안 되는 상황, 릴 돌리는 상황"): while the hands are on a
    // thing (a turn, a held moment) the right button does not step back from the view
    // 2026-12-01 (user: "필름 감는 거 아직도 이상함. 어케 해야 하는 거지?"): in the dark nothing showed how far the
    // film had gone; the objective line counts the notches while the film winds
    string WindProgress()
    {
        var c = Top;
        if (c == null || c.act == null || c.done || c.act.how != "wind" || objective == null) return "";
        int need = Mathf.Max(1, Mathf.RoundToInt(c.act.arg)), n = c.gesture != null ? Mathf.RoundToInt(c.gesture.Progress * need) : 0;
        return n > 0 ? $"  ({n}/{need})" : "";
    }
    public bool HandsBusy => running && (holding || mistakeBusy || (Top != null && Top.act != null && !Top.done && (Top.gesture != null || Top.act.how == "wind" || Top.act.how == "crank" || Top.act.how == "focus" || Top.act.how == "rock")));

    // the red rig switched on for the one frame the after-image camera needs (the room itself stays dark)
    void LitForAfterImage(bool on)
    {
        var root = GameObject.Find("Lights"); var red = root != null ? root.transform.Find(Has("filter_amber") ? "Act2_Amber" : "Act1_Red") : null;
        if (red != null) red.gameObject.SetActive(on);
    }

    void GestureTick(Ctx c)
    {
        string evs = c.gesture.Tick(PlayInput.GetAxis("Mouse X"), PlayInput.GetAxis("Mouse Y"), PlayInput.GetMouseButton(0), Time.deltaTime);
        if (!Empty(evs))
            foreach (var ev in evs.Split(','))
            {
                // each kind of answer at most once in a while: a quick hand made sixteen [끽] in two seconds and the
                // same thought was queued sixteen times (run B, e-01)
                float gap = ev == "tick" ? 0.9f : 2.5f;
                if (lastEv.TryGetValue(ev, out var last) && Time.time < last + gap) continue;
                lastEv[ev] = Time.time;
                if (room != null) room.GestureEvent(c.act.how, ev);
                if (c.act.how == "wind" && ghost != null)
                {
                    // e-01 시안 3: at each notch the after-image comes back for a moment (the reel and the tank where
                    // they are now), weaker each time; a kink and it is gone
                    // 2026-12-01 (user: "감을 때 보라색 무언가가 화면을 가림. 이상함"): the after-image camera saw the room
                    // from the head, not from the framing, and in the build its picture came out purple over the whole
                    // screen. The after-image is gone; the dark stays dark.
                    if (ev == "kink") { ghost.AfterAlpha = 0f; ghost.AfterWant = 0f; }
                }
                // 2026-12-02 (시안 wind-kink 2, user: "끼릭 하고 카메라 아래를 봤다가 다시 돌리는 게 이해가 안 됨"): no shake;
                // the [끽] and the thought come at once, ahead of the [드륵] captions waiting in line
                if (ev == "kink") flow.DropQueued3();
                StartCoroutine(Play(GroupOf(c.step, "ev_" + ev)));
            }
        if (!c.gesture.Done) return;
        StartCoroutine(Play(GroupOf(c.step, "ev_done")));
        c.gesture = null; focusing = false;
        Hold(false);
        c.done = true;
    }

    // ------------------------------------------------------------------ stuck (l-03)
    void Nudge(Ctx c)
    {
        if (holding || (menu != null && menu.Paused) || insp.Current != null) { c.began += Time.deltaTime; return; }
        float t = Time.time - c.began;
        // counting: once something is poured the stuck hand is shown the bottle that ends it
        string glowAt = c.act.how == "count" && !Empty(c.act.with) ? CountNext(c) : c.act.how == "count" && c.count > 0 && !Empty(c.act.to) ? c.act.to : TargetOf(c.act);
        if (c.nudge == 0 && t > NudgeGlowAt) { c.nudge = 1; flow.GlowOn(glowAt, new Color(1f, 0.72f, 0.42f), 40f, 8f); }
        if (c.nudge == 1 && t > NudgeThoughtAt)
        {
            c.nudge = 0; c.began = Time.time;
            var th = LastThought(c.act.before) ?? FirstThought(c.step);
            if (th != null) flow.Line3(GameFlow.LineKind.Thought, th.t);
        }
    }
    Line LastThought(Line[] ls) => ls == null ? null : ls.LastOrDefault(l => l.k == "thought" && Pass(l));
    Line FirstThought(Step s) => (s.acts ?? new Act[0]).SelectMany(a => a.before ?? new Line[0]).FirstOrDefault(l => l.k == "thought" && Pass(l));

    // ------------------------------------------------------------------ every frame
    void AddIntox(float v) { intox = Mathf.Clamp(intox + v, 0f, MaxIntox); }

    // 2026-12-02 확정안 (user: "화면 어지러워지는 연출 계속 나오지 않게, 주기적으로 잠깐 나오면서 숨 막히는 언급"; 시안
    // '일을 하나 끝낼 때마다 4초' + '도윤의 생각으로'): the screen is clear; each step finished with the fan stopped
    // brings the doubling and the dark edges for four seconds, with one of his thoughts about the air
    float dizzyUntil; int dizzyN;
    void Dizzy()
    {
        // not after the fork: from there on the voices and the endings carry it (a line about the air fell right on
        // the start of the self-blame scene, murder run 12-02)
        if (Level < 1 || Has("fork_clear") || Has("fork_drunk")) return;
        dizzyUntil = Time.time + 4f;
        var g = GroupOf("k-01", "dizzy");
        if (g.Length > 0 && !flow.LineBusy) flow.Line3(GameFlow.LineKind.Thought, g[dizzyN++ % g.Length].t, null, 2.4f);
    }
    bool DizzyNow => Time.time < dizzyUntil && Drunk;
    bool ForkDrunk => Has("fork_drunk") && !Has("fan_fixed");     // after '찢어 버려' the doubling stays, as before
    float storeGlowNext;

    void Update()
    {
        Loops();
        if (!running) return;
        flow.Objective3 = objectiveOff || inEnding ? null : objective + WindProgress();
        if (!inEnding && Has("fan_tripped"))
            AddIntox(Has("fan_fixed") ? -FallPerSecond * lateFixFactor * Time.deltaTime : RisePerSecond * Time.deltaTime);
        // d-02 (2026-12-02 확정안, 약병 시안 8): while a chemical is being mixed its storage bottle glows softly
        var tc = Top;
        if (tc != null && tc.act != null && tc.act.how == "count" && !tc.done && !Empty(tc.act.to) && Time.time > storeGlowNext)
        {
            flow.GlowOn(tc.act.to, new Color(1f, 0.82f, 0.55f), 18f, 4f);
            storeGlowNext = Time.time + 5.5f;
        }
        // k-01: each stage says itself once, the first time it is reached
        if (!inEnding && Level > levelSeen)
        {
            levelSeen = Level;
            Debug.Log($"Flow3: intoxication stage {levelSeen} ({intox:0.00}) at {StepKey}");
            StartCoroutine(Play(GroupOf("k-01", "lvl" + levelSeen)));
            if (levelSeen == 3 && !Has("fork_clear") && !Has("fork_drunk")) StartCoroutine(Later(4f, GroupOf(table.steps.FirstOrDefault(s => s.id == "d-01"), "recall3"), 3));
        }
        if (soberDue && intox < ForkThreshold && !inEnding)
        {
            soberDue = false;
            StartCoroutine(Play(GroupOf("k-01", "clear")));
        }
        // the screen: darker at the edges from stage 2 (the doubled picture of k-01 comes with the art pass);
        // while focusing, the edges open as the picture gets sharp
        // 2026-12-02 확정안: only during the four seconds after a step (and after '찢어 버려')
        float vig = DizzyNow || ForkDrunk ? (Level >= 3 ? 0.42f : 0.32f) : 0f;
        var top = Top;
        if (focusing && top != null && top.gesture != null) vig = Mathf.Max(vig, (1f - top.gesture.Progress) * 0.5f);
        flow.Vignette = inEnding ? 0f : Mathf.MoveTowards(flow.Vignette, vig, Time.deltaTime * 0.6f);
        // k-01: the picture doubles (it clears over about six seconds once the fan runs: k-05 18.8 s)
        if (ghost != null)
        {
            float want = inEnding ? ghostHold : ForkDrunk ? Mathf.Max(2.2f, intox) : DizzyNow ? Mathf.Max(2.2f, intox) : 0f;
            float rate = inEnding ? 1.5f : want > ghost.Amount ? 1.6f : 0.9f;
            ghost.Amount = Mathf.MoveTowards(ghost.Amount, want, Time.deltaTime * rate);
        }
        if (ghost != null)
        {
            // j-01 시안 2: the doubling is round the photo, the photo itself stays readable
            Rect? pr = inEnding && ghostHold > 0f && room != null ? room.PrintRect() : null;
            if (pr.HasValue) { var q = pr.Value; float mx = q.width * 0.04f; pr = Rect.MinMaxRect(q.xMin - mx, q.yMin - mx, q.xMax + mx, q.yMax + mx); }
            ghost.Hole = pr;
        }
        foreach (var v in voices) if (v.shy && Vector3.Angle(v.fwd, insp.cam.transform.forward) > 11f) v.until = Mathf.Min(v.until, Time.time + 0.08f);
        voices.RemoveAll(v => v.until < Time.time);
        // l-03: a safety rule is given only to who looks at the thing for a while
        var aimed = insp.enabled && insp.Current == null ? insp.Aimed : null;
        string id = aimed != null ? aimed.id : null;
        if (id != gazeId) { gazeId = id; gazeSince = Time.time; }
        else if (id != null && !extraBusy)
        {
            var e = table.extras.FirstOrDefault(x => x.gaze > 0 && Time.time - gazeSince > x.gaze && Match(x.target, id) && Ok(x));
            if (e != null) StartCoroutine(RunExtra(e));
        }
        DevKeys();
    }

    void LateUpdate()
    {
        // the pause menu gives control back when it closes; a held moment keeps it
        if (running && holding && (menu == null || !menu.Paused) && (walker.enabled || insp.enabled)) { walker.enabled = false; insp.enabled = false; }
        // 2026-11-30 (e-01): an act that names a view keeps that framing while it waits for the hand too, so the eye does
        // not wander off between "turn the light off" and the winding (the aim is the framing's centre: the tank)
        var top = Top;
        bool keepView = running && top != null && top.act != null && !top.done && !Empty(top.act.view) && (menu == null || !menu.Paused);
        if (keepView && (!shotOn || shotLeaving || shotRelease) && keptView != top.act) { keptView = top.act; ShotTo(top.act.view); }
        if (!keepView) keptView = null;
        if (shotOn)
        {
            // a framed shot belongs to a held moment: when the hands are free again the eye goes back to the head
            freeFor = holding || keepView || !running ? 0f : freeFor + Time.deltaTime;
            if (freeFor > 0.25f && !shotLeaving) ShotTo("off:0.5");
            // 2026-11-30 (user: "카메라 움직임이 딱딱딱 각이 살아있게 움직이는데 좀 자연스러우면"): the tweens below
            // start and stop dead and a new shot broke the old one mid-way. What is shown now follows the tween through
            // a soft lag (corners rounded, a change of mind carries on), and a held frame breathes a little like a
            // camera in the hand instead of standing still.
            var cam = insp.cam.transform;
            if (!camInit) { camP = cam.position; camR = cam.rotation; camInit = true; swayK = 0f; }
            Vector3 tp = shotP; Quaternion tr = shotR;
            if (shotRelease) { tp = walker.transform.TransformPoint(walker.HeadRestLocal); tr = walker.transform.rotation * walker.HeadRestLocalRot; }
            swayK = Mathf.MoveTowards(swayK, shotLeaving || shotRelease ? 0f : 1f, Time.deltaTime * 0.8f);
            if (swayK > 0f)
            {
                float tt = Time.time * 0.35f;
                tr *= Quaternion.Euler((Mathf.PerlinNoise(tt, 1.3f) - 0.5f) * SwayDeg * swayK, (Mathf.PerlinNoise(2.1f, tt) - 0.5f) * SwayDeg * swayK, (Mathf.PerlinNoise(tt, 5.7f) - 0.5f) * SwayDeg * 0.5f * swayK);
                tp += new Vector3(Mathf.PerlinNoise(tt * 0.8f, 9.1f) - 0.5f, Mathf.PerlinNoise(7.3f, tt * 0.8f) - 0.5f, 0f) * 0.006f * swayK;
            }
            float k = 1f - Mathf.Exp(-Time.deltaTime / CamLag);
            camP = Vector3.Lerp(camP, tp, k); camR = swayK > 0.01f ? Quaternion.Slerp(camR, tr, k) : Turn(camR, tr, k);
            cam.SetPositionAndRotation(camP, camR);
            if (shotRelease && (camP - tp).sqrMagnitude < 1e-6f && Quaternion.Angle(camR, tr) < 0.15f)
            {
                shotOn = false; shotLeaving = false; shotRelease = false; camInit = false;
                cam.localPosition = walker.HeadRestLocal; cam.localRotation = walker.HeadRestLocalRot; insp.cam.fieldOfView = baseFov;
            }
        }
        PlayerWalker.LookFrozen = shotOn;      // 2026-12-05: no mouse look while a framed shot holds or hands the view back
        AimGlow();
    }

    // ------------------------------------------------------------------ framed shots (구도: 시안의 프레임)
    // The 시안 frames what matters (the tray from above, the film filling the screen, the print on the line under the
    // bulb). The walking eye cannot stand there, so for those moments the camera leaves the head: it glides to a
    // place and a field of view given in the table and comes back to the head when the moment is over.
    bool shotOn, shotLeaving, shotRelease, camInit; Vector3 shotP, camP; Quaternion shotR, camR; int shotGen; float freeFor, swayK;
    // the pose on screen while a framed shot holds the eye (the aim uses it: InspectController.FindAimed)
    public bool ShotPose(out Vector3 p, out Quaternion r)
    {
        p = camP; r = camR;
        return shotOn && camInit && !shotRelease;
    }
    public static float CamLag = 0.16f, SwayDeg = 0.5f;
    Act keptView;
    public bool ShotOn => shotOn;
    public bool ViewHeld => keptView != null;
    void ShotTo(string arg)
    {
        var p = arg.Split(':');
        var cam = insp.cam;
        if (baseFov <= 0f) baseFov = cam.fieldOfView;
        if (!shotOn) { shotP = cam.transform.position; shotR = cam.transform.rotation; camP = shotP; camR = shotR; camInit = true; swayK = 0f; }
        if (p[0] != "off") shotRelease = false;
        if (p[0] == "off") { if (shotOn && !shotLeaving) StartCoroutine(ShotOff(p.Length > 1 ? Num(p[1], 0.8f) : 0.8f)); return; }
        if (p.Length < 2) return;
        if (insp.Current != null) insp.ForceExit();
        Vector3 pos = Vec(p[0]), look = Vec(p[1]);
        if (TraceShots) Debug.Log($"Flow3 SHOT_TO t={Time.time:0.00} step={TopKey} from={(shotOn ? shotP : cam.transform.position)} head={!shotOn || shotLeaving || shotRelease} to={pos} arg={arg}");
        float fov = p.Length > 2 ? Num(p[2], baseFov) : baseFov, sec = p.Length > 3 ? Num(p[3], 1f) : 1f;
        Vector3 up = p.Length > 4 ? Vec(p[4]) : Vector3.up;
        bool fromHead = !shotOn || shotLeaving || shotRelease;
        // 2026-12-01 (user: "연출 전에 카메라 약간 뒤로 갔다가 연출 진행됨"): the framings were set from about a metre off;
        // a player standing closer saw the camera back away first. From the head the camera now never goes farther from
        // the thing than the eye already is: same side, nearer, and the lens a little wider so the framing holds.
        if (fromHead && sec > 0.01f && p.Length <= 4)
        {
            Vector3 eye0 = cam.transform.position;
            float dNow = Vector3.Distance(eye0, look), dShot = Vector3.Distance(pos, look);
            if (dNow + 0.03f < dShot && dNow > 0.25f && Vector3.Angle(eye0 - look, pos - look) < 75f)
            {
                float fov0 = p.Length > 2 ? Num(p[2], baseFov) : baseFov; if (fov0 <= 0f) fov0 = baseFov;
                float wide = 2f * Mathf.Atan(Mathf.Tan(fov0 * 0.5f * Mathf.Deg2Rad) * dShot / dNow) * Mathf.Rad2Deg;
                pos = look + (pos - look).normalized * dNow;
                fov = Mathf.Min(Mathf.Max(fov0, baseFov), wide);
            }
        }
        shotOn = true; shotLeaving = false; freeFor = 0f;
        var rot = Quaternion.LookRotation(look - pos, up);
        shotLook = look; shotLookSet = true;
        fov = fov <= 0f ? baseFov : fov;
        // 2026-11-30 (user: "카메라가 연출대로 움직일 때 현재 플레이어가 보고 있는 위치에서 이상하게 움직이고 연출이
        // 시작됨"): the camera flew in a straight line from wherever the head was, looking wherever it looked, so it
        // swung round sideways, backwards or through a wall into the framing. Now, from the head: when the framing is far
        // or a wall/prop stands between, the eye closes for a moment and opens on the framing; otherwise the head first
        // turns to the thing (as a person would) and then leans in.
        if (sec > 0.01f)
        {
            Vector3 c0 = fromHead ? cam.transform.position : shotP;
            // 2026-12-01 (i-01, the bulb cord): a framing on the far side of the thing made the camera circle round it
            // with the gaze held on it, a 180-degree swing. Going round more than 100 degrees is a blink too.
            bool round = Vector3.Angle(c0 - look, pos - look) > ShotRoundDeg && Vector3.Distance(c0, pos) > 0.4f;
            if ((fromHead && (Vector3.Distance(c0, pos) > ShotCutDist || Blocked(c0, pos))) || round) { StartCoroutine(ShotCut(pos, rot, fov, ++shotGen)); return; }
        }
        // 2026-11-30 (user: "카메라가 순간이동하는 부분들도 있는 것 같던데"): many shots cross the room in 0.4~0.7 s, which
        // reads as a jump. A move takes at least as long as its distance and its turn need (a cut stays a cut: 0 s)
        if (sec > 0.01f) sec = Mathf.Max(sec, MoveTime(shotP, shotR, pos, rot));
        // 2026-12-01: from one framing to the next as well, the eye first turns to the new thing and then goes to it
        // holding on it (sliding the looked-at point across swung the gaze round at i-01 and d-03)
        bool level = up == Vector3.up;
        StartCoroutine(ShotTween(pos, rot, fov, sec, ++shotGen, fromHead || level ? look : (Vector3?)null, level ? look : (Vector3?)null));
    }
    public static float ShotCutDist = 2.6f, ShotRoundDeg = 100f;
    public static bool TraceShots;      // dev: log every framed shot and every return to the head
    Vector3 shotLook; bool shotLookSet;
    // anything solid between two points (the click boxes of the Hotspot layer and triggers do not count)
    static bool Blocked(Vector3 a, Vector3 b)
    {
        int hot = LayerMask.NameToLayer("Hotspot");
        int mask = Physics.DefaultRaycastLayers & ~(1 << 2) & (hot >= 0 ? ~(1 << hot) : ~0);
        var d = b - a; float len = d.magnitude;
        if (len < 0.05f) return false;
        // a sphere the size of a head, stopping short of the framing (it often sits right against the thing it frames)
        return Physics.SphereCast(a, 0.06f, d / len, out _, Mathf.Max(0f, len - 0.12f), mask, QueryTriggerInteraction.Ignore);
    }
    IEnumerator ShotTween(Vector3 p1, Quaternion r1, float fov, float sec, int gen, Vector3? turnTo = null, Vector3? lookTo = null)
    {
        var cam = insp.cam; Vector3 p0 = shotP; Quaternion r0 = shotR; float f0 = cam.fieldOfView;
        zoomGoal = -1f;
        if (turnTo.HasValue && (turnTo.Value - p0).sqrMagnitude > 1e-4f)
        {
            // first the head turns where it stands, to the thing the framing looks at
            var rl = Quaternion.LookRotation(turnTo.Value - p0, Vector3.up);
            float t1 = Mathf.Clamp(Quaternion.Angle(r0, rl) / 90f * 0.55f, 0f, 0.8f);
            for (float t = 0; t < 1 && t1 > 0.05f; t += Time.deltaTime / t1)
            {
                if (gen != shotGen) yield break;
                shotR = Turn(r0, rl, Mathf.SmoothStep(0, 1, t));
                yield return null;
            }
            if (gen != shotGen) yield break;
            r0 = shotR = rl;
            sec = Mathf.Max(0.35f, sec - t1 * 0.5f);
        }
        // 2026-12-01 (user: "이상한 곳으로 카메라 갔다가 상호작용되는 거 여러 곳"): place and gaze were blended each on
        // its own, so while the camera crossed the room its gaze swept over walls and corners (e-01: 52 degrees off the
        // way). Now the eye holds on a point that slides from what was in front to what the framing looks at.
        Vector3 L0 = Vector3.zero;
        if (lookTo.HasValue) L0 = p0 + (r0 * Vector3.forward) * Mathf.Clamp(Vector3.Distance(p0, lookTo.Value), 0.3f, 4f);
        for (float t = 0; t < 1 && sec > 0.01f; t += Time.deltaTime / sec)
        {
            if (gen != shotGen) yield break;
            float e = Mathf.SmoothStep(0, 1, t);
            shotP = Vector3.Lerp(p0, p1, e); cam.fieldOfView = Mathf.Lerp(f0, fov, e);
            shotR = Turn(r0, r1, e);
            if (lookTo.HasValue)
            {
                var d = Vector3.Lerp(L0, lookTo.Value, e) - shotP;
                if (d.sqrMagnitude > 0.01f && Mathf.Abs(Vector3.Dot(d.normalized, Vector3.up)) < 0.98f) shotR = Quaternion.LookRotation(d, Vector3.up);
            }
            yield return null;
        }
        if (gen != shotGen) yield break;
        shotP = p1; shotR = r1; cam.fieldOfView = fov;
    }
    // the eye closes for a blink and opens on the new view (a long way off, or something solid in between)
    IEnumerator ShotCut(Vector3 p1, Quaternion r1, float fov, int gen, bool toHead = false)
    {
        float b0 = flow.FadeBlack; zoomGoal = -1f;
        if (b0 < 0.95f)
            for (float t = 0; t < 1; t += Time.deltaTime / 0.2f)
            {
                if (gen != shotGen) { flow.FadeBlack = b0; yield break; }
                flow.FadeBlack = Mathf.Lerp(b0, 1f, t);
                yield return null;
            }
        if (gen != shotGen) { flow.FadeBlack = b0; yield break; }
        if (toHead) { p1 = walker.transform.TransformPoint(walker.HeadRestLocal); r1 = walker.transform.rotation * walker.HeadRestLocalRot; fov = baseFov; }
        shotP = p1; shotR = r1; camP = p1; camR = r1; camInit = true; insp.cam.fieldOfView = fov;
        insp.cam.transform.SetPositionAndRotation(p1, r1);
        if (toHead) shotRelease = true;
        yield return null;
        for (float t = 0; t < 1; t += Time.deltaTime / 0.3f)
        {
            if (gen != shotGen) { flow.FadeBlack = b0; yield break; }
            flow.FadeBlack = Mathf.Lerp(1f, b0, t);
            yield return null;
        }
        flow.FadeBlack = b0;
    }
    // 점검(2026-11-30, b-03): a straight slerp between two views tilts the horizon on the way (the lamp over the door
    // was seen leaning 30 degrees). The gaze turns and the up-vector turns, each on its own: level ends stay level between
    static Quaternion Turn(Quaternion a, Quaternion b, float e)
    {
        Vector3 f = Vector3.Slerp(a * Vector3.forward, b * Vector3.forward, e), u = Vector3.Slerp(a * Vector3.up, b * Vector3.up, e);
        if (Mathf.Abs(Vector3.Dot(f.normalized, Vector3.up)) < 0.985f && Mathf.Abs((a * Vector3.up).y) > 0.5f && Mathf.Abs((b * Vector3.up).y) > 0.5f) u = Vector3.up;
        return Vector3.Cross(f, u).sqrMagnitude < 1e-5f ? Quaternion.Slerp(a, b, e) : Quaternion.LookRotation(f, u);
    }
    public static float MoveBase = 0.5f, MovePerMetre = 0.45f, MovePer90 = 0.6f;
    static float MoveTime(Vector3 p0, Quaternion r0, Vector3 p1, Quaternion r1) =>
        Mathf.Min(2.4f, MoveBase + Vector3.Distance(p0, p1) * MovePerMetre + Quaternion.Angle(r0, r1) / 90f * MovePer90);
    IEnumerator ShotOff(float sec)
    {
        // 2026-11-30: coming back, the head faces what the framing showed (it had snapped back to wherever it looked
        // before the moment began, often the other way)
        if (TraceShots) Debug.Log($"Flow3 SHOT_OFF t={Time.time:0.00} step={TopKey} from={shotP}");
        bool holdLook = shotLookSet && insp.Current == null && !inEnding; Vector3 backLook = shotLook;
        if (holdLook) walker.PlaceAndLook(walker.transform.position, shotLook);
        shotLookSet = false;
        Vector3 hp = walker.transform.TransformPoint(walker.HeadRestLocal);
        if (sec > 0.01f && (Vector3.Distance(shotP, hp) > ShotCutDist || Blocked(shotP, hp)))
        {
            shotLeaving = true;
            yield return ShotCut(Vector3.zero, Quaternion.identity, baseFov, ++shotGen, true);
            yield break;
        }
        if (sec > 0.01f) sec = Mathf.Max(sec, MoveTime(shotP, shotR, hp, walker.transform.rotation * walker.HeadRestLocalRot));
        int gen = ++shotGen; shotLeaving = true;
        var cam = insp.cam; Vector3 p0 = shotP; Quaternion r0 = shotR; float f0 = cam.fieldOfView;
        zoomGoal = -1f;
        for (float t = 0; t < 1 && sec > 0.01f; t += Time.deltaTime / sec)
        {
            if (gen != shotGen) yield break;
            float e = Mathf.SmoothStep(0, 1, t);
            shotP = Vector3.Lerp(p0, walker.transform.TransformPoint(walker.HeadRestLocal), e);
            shotR = Turn(r0, walker.transform.rotation * walker.HeadRestLocalRot, e);
            // 2026-12-01: on the way back the eye stays on what was shown (the head faces it too), no sweep
            if (holdLook) { var d = backLook - shotP; if (d.sqrMagnitude > 0.01f && Mathf.Abs(Vector3.Dot(d.normalized, Vector3.up)) < 0.98f && e < 0.85f) shotR = Quaternion.Slerp(Quaternion.LookRotation(d, Vector3.up), shotR, Mathf.Max(0f, (e - 0.6f) / 0.25f)); }
            cam.fieldOfView = Mathf.Lerp(f0, baseFov, e);
            yield return null;
        }
        if (gen != shotGen) yield break;
        cam.fieldOfView = baseFov;
        shotRelease = true;          // LateUpdate lets the shown view catch up with the head, then hands it back
    }

    // ------------------------------------------------------------------ soft light instead of a frame
    // 시안: no box round the thing aimed at; what can be touched now is "은은하게 밝다". One small light follows the
    // aim (AimGlow); another stays on the thing the step waits for when the 시안 says so (SoftOn) and begins to
    // beat like a pulse when it is left alone.
    Light aimL, softL; float softLm, softFrom; Act softAct;
    static Light MakeGlow(string name)
    {
        var go = new GameObject(name);
        var l = go.AddComponent<Light>(); var hd = go.AddComponent<UnityEngine.Rendering.HighDefinition.HDAdditionalLightData>();
        l.type = LightType.Point; l.color = new Color(1f, 0.84f, 0.62f); l.range = 0.6f; l.shadows = LightShadows.None;
        l.lightUnit = UnityEngine.Rendering.LightUnit.Lumen; hd.affectsVolumetric = false; l.intensity = 0f; l.enabled = false;
        return l;
    }
    // how strong a hint light may be in the light the room is in now (a lumen in the dark is a lamp)
    float GlowScale() => !Has("door_shut") ? 0.5f : Has("bulb_on") ? 6f : Has("lights_off") || !Has("safelight_on") ? 0.12f : 1f;
    // 2026-11-30 (user: "포커싱될 때 환풍기나 이런 거 후레쉬같이 늦게 켜진다 ... 어쨌든 후레쉬 같아"): a lamp lit just in
    // front of whatever the eye rests on reads as a torch swept over the room. Off; the thing the step waits for keeps
    // its own soft light (SoftOn), and the aim keeps its name tag.
    public static float AimLumen = 0f;
    void AimGlow()
    {
        if (aimL == null) aimL = MakeGlow("AimGlow");
        var h = running && insp.enabled && insp.Current == null && !holding && (menu == null || !menu.Paused) ? insp.Aimed : null;
        bool usable = h != null && ActionFor(h) != null;
        float want = 0f;
        if (usable)
        {
            var b = h.bounds; var pk = h.GetComponent<Pickable>(); if (pk != null) b = pk.WorldBounds();
            var eye = insp.cam.transform.position;
            float size = Mathf.Max(0.06f, b.extents.magnitude);
            // from the side of the eye, just off the thing, so the thing itself lights up and little else does
            var at = b.center + (eye - b.center).normalized * Mathf.Min(size + 0.12f, Vector3.Distance(eye, b.center) * 0.5f);
            if (aimL.intensity < 0.01f) aimL.transform.position = at; else aimL.transform.position = Vector3.Lerp(aimL.transform.position, at, Time.deltaTime * 12f);
            aimL.range = Mathf.Clamp(size * 2.2f + 0.2f, 0.3f, 1.1f);
            want = AimLumen * GlowScale() * Mathf.Clamp(size / 0.15f, 0.5f, 2.5f);
        }
        aimL.intensity = Mathf.MoveTowards(aimL.intensity, want, Time.deltaTime * Mathf.Max(want, aimL.intensity, 0.2f) * 5f);
        aimL.enabled = aimL.intensity > 0.002f;
        // the thing the step waits for
        if (softL == null) return;
        var c = Top;
        bool on = softAct != null && c != null && c.act == softAct && !c.done && running && c.gesture == null;
        if (!on) softAct = null;
        float beat = Time.time - softFrom > 7f ? 1f + 0.55f * Mathf.Sin((Time.time - softFrom - 7f) * 2.6f) : 1f;      // left alone: it beats
        float sw = on ? softLm * GlowScale() * beat : 0f;
        softL.intensity = Mathf.MoveTowards(softL.intensity, sw, Time.deltaTime * Mathf.Max(sw, softL.intensity, 0.2f) * 2.5f);
        softL.enabled = softL.intensity > 0.002f;
    }
    void SoftOn(string arg)
    {
        var p = arg.Split(':');
        Vector3 at; float size = 0.15f;
        if (p[0].StartsWith("@")) at = Vec(p[0].Substring(1));
        else
        {
            var t = GameFlow.RoomNode(p[0]); var rs = t != null ? t.GetComponentsInChildren<Renderer>() : new Renderer[0];
            if (rs.Length == 0) return;
            var b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds);
            size = Mathf.Max(0.06f, b.extents.magnitude);
            var mid = new Vector3(0f, b.center.y + 0.3f, 0f);
            at = b.center + (mid - b.center).normalized * (size + 0.1f);
        }
        if (softL == null) softL = MakeGlow("SoftGlow");
        softL.transform.position = at; softL.range = Mathf.Clamp(size * 2.2f + 0.2f, 0.3f, 1.1f);
        softLm = p.Length > 1 ? Num(p[1], 4f) : 4f; softFrom = Time.time; softAct = Top != null ? Top.act : null;
    }

    // d-02 (2026-12-02 확정안, user: "약을 타고 보관병을 눌러야 한다는 것을 모를 가능성이 큼. 이때만 보관병 위에 알맞게 하고
    // 넣기를 옵젝 이름 넣는 것처럼 띄워줄 것"): over the storage bottle of the chemical being mixed, a name chip like the
    // aim's: "현상액 보관 병  담기"
    void DrawStoreTag(float W, float H)
    {
        var c = Top;
        if (c == null || c.act == null || c.act.how != "count" || c.done || Empty(c.act.to) || holding || insp.Current != null) return;
        if (insp.Aimed != null && insp.Aimed.id == c.act.to) return;      // the aim's own chip says it there
        var t = GameFlow.RoomNode(c.act.to);
        var r = t != null ? t.GetComponentInChildren<Renderer>() : null;
        if (r == null) return;
        var b = r.bounds;
        Vector3 sp = insp.cam.WorldToScreenPoint(b.center + Vector3.up * (b.extents.y + 0.035f));
        if (sp.z <= 0f) return;
        var st = new GUIStyle(GUI.skin.label) { fontSize = Mathf.RoundToInt(H / 40f), alignment = TextAnchor.MiddleCenter, richText = true, wordWrap = false };
        st.normal.textColor = Color.white;
        string text = ChemName(c.act.note) + " 보관 병  <color=#ffb84d>담기</color>";
        var size = st.CalcSize(new GUIContent(text));
        float pad = st.fontSize * 0.6f, ch = st.fontSize * 1.8f, cw = size.x + pad * 2;
        var chip = new Rect(Mathf.Clamp(sp.x - cw / 2f, 8f, W - cw - 8f), H - sp.y - ch, cw, ch);
        SoftUI.Shade(new Rect(chip.x + ch * 0.3f, chip.y + ch * 0.15f, chip.width - ch * 0.6f, ch * 0.7f), 0.6f, ch * 0.45f);
        GUI.color = new Color(1f, 1f, 1f, 0.95f);
        GUI.Label(chip, text, st);
        GUI.color = Color.white;
    }

    // ------------------------------------------------------------------ drawing: voices, papers, the article
    void OnGUI()
    {
        if (GameFlow.HideOverlay || !running) return;
        float W = Screen.width, H = Screen.height;
        GUI.depth = -5;
        if (pen == null) pen = Resources.Load<Font>("Fonts/NanumPenScript-Regular");
        DrawStoreTag(W, H);
        if (picTex != null && Time.time > picFrom && Time.time < picUntil + 0.45f)
        {
            // 시안 a-04 r2: 36 % of the width at (50 %, 43 %), tilted 2 degrees, in 0.05 s, out 0.45 s
            float pa = Time.time < picUntil ? Mathf.Clamp01((Time.time - picFrom) / 0.05f) : 1f - (Time.time - picUntil) / 0.45f;
            float pw = W * 0.36f, ph = pw * picTex.height / picTex.width;
            var m0 = GUI.matrix;
            GUIUtility.RotateAroundPivot(-2f, new Vector2(W * 0.5f, H * 0.43f));
            GUI.color = new Color(1, 1, 1, pa);
            GUI.DrawTexture(new Rect(W * 0.5f - pw / 2f, H * 0.43f - ph / 2f, pw, ph), picTex);
            GUI.matrix = m0; GUI.color = Color.white;
        }
        // a paper read up close, or one glanced at for a few seconds: its words (until the papers have their own pictures)
        Paper paper = insp.Current != null ? table.papers.FirstOrDefault(p => p.target == insp.Current.id) : Time.time < paperUntil ? timedPaper : null;
        if (paper != null && paper.lines != null && !paper.shown && !insp.Busy) DrawSheet(paper.lines.Select(l => (l.t, l.red)).ToList(), W, H, 0.5f);
        if (rowNode != null && insp.Current != null)
        {
            // the row being read: everything else on the paper sinks a little, the row stays
            var rr = rowNode.GetComponentInChildren<Renderer>();
            if (rr != null)
            {
                var b = rr.bounds; var cam = insp.cam; Vector3 mn = new Vector3(float.MaxValue, float.MaxValue), mx = new Vector3(float.MinValue, float.MinValue);
                for (int i = 0; i < 8; i++)
                {
                    var p = cam.WorldToScreenPoint(b.center + Vector3.Scale(b.extents, new Vector3((i & 1) == 0 ? -1 : 1, (i & 2) == 0 ? -1 : 1, (i & 4) == 0 ? -1 : 1)));
                    mn = Vector3.Min(mn, p); mx = Vector3.Max(mx, p);
                }
                float px = mn.x, pw = mx.x - mn.x, py = H - mx.y, ph = mx.y - mn.y, ra = 0.5f * Mathf.Clamp01((Time.time - rowFrom) / 0.35f);
                GUI.color = new Color(0, 0, 0, ra);
                GUI.DrawTexture(new Rect(px, py, pw, ph * rowA), Texture2D.whiteTexture);
                GUI.DrawTexture(new Rect(px, py + ph * rowB, pw, ph * (1f - rowB)), Texture2D.whiteTexture);
                GUI.color = Color.white;
            }
        }
        else if (rowNode != null && insp.Current == null && Time.time - rowFrom > 1f) rowNode = null;
        if (Time.time < dawnUntil)
        {
            // 시안 j-03 1.3 s: the door is opened; at one side of the black the blue of early morning spreads (2 s)
            if (dawnTex == null) dawnTex = SideGlow();
            float da = 0.5f * Mathf.Clamp01((Time.time - dawnFrom) / 2f) * Mathf.Clamp01((dawnUntil - Time.time) / 0.8f);
            GUI.color = new Color(0.21f, 0.31f, 0.48f, da);
            GUI.DrawTexture(new Rect(W * 0.5f, 0, W * 0.5f, H), dawnTex);
            GUI.color = Color.white;
        }
        if (news.Count > 0) DrawNewspaper(news.Count, W, H);
        if (crackRect.HasValue && Time.time - crackFrom < 1.35f)
        {
            // 시안 j-01 16.8 s: a white line from the top of the photo to its foot
            var cr = crackRect.Value; float ck = Mathf.Clamp01((Time.time - crackFrom) / 1.2f);
            // 구도 맞춤: a wide torn gap (dark, with white paper edges) as in the 시안, not a hair line
            float cx = cr.center.x - cr.width * 0.04f, lw = Mathf.Max(4f, cr.width * 0.028f);
            const int CN = 120;
            for (int i = 0; i < CN; i++)
            {
                float y0 = i / (float)CN; if (y0 > ck) break;
                // a slow zigzag (a few turns down the photo) with a little tremble, the gap widest in the middle
                float zig = Mathf.PingPong(i / 13f, 1f) * 2f - 1f;
                float jag = zig * cr.width * 0.035f + Mathf.Sin(i * 0.7f) * cr.width * 0.006f;
                float wv = lw * (0.35f + 0.65f * Mathf.Sin(y0 * Mathf.PI));
                float edge = Mathf.Max(1.5f, lw * 0.22f);
                var seg = new Rect(cx + jag - wv / 2f, cr.y + cr.height * y0, wv, cr.height / CN + 1f);
                GUI.color = new Color(0.98f, 0.97f, 0.93f, 1f);
                GUI.DrawTexture(new Rect(seg.x - edge, seg.y, seg.width + edge * 2f, seg.height), Texture2D.whiteTexture);
                GUI.color = new Color(0.03f, 0.02f, 0.02f, 1f);
                GUI.DrawTexture(seg, Texture2D.whiteTexture);
            }
            GUI.color = Color.white;
        }
        // the voice that is not there: small cold words at the edges, never in the place of his own lines
        var st = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleCenter, wordWrap = false, clipping = TextClipping.Overflow, fontStyle = FontStyle.Italic };
        foreach (var v in voices)
        {
            var p = VoicePos(v);
            st.fontSize = (int)(H / (v.pos == "center2" ? 15f : v.pos == "center" ? 20f : 36f));
            if (v.size > 0f) st.fontSize = (int)(H * v.size / 61.8f);          // size as in the 시안 (cqw on a 1280 x 618 stage)
            if (v.nag >= 0) { p = NagAt[v.nag % NagAt.Length]; st.fontSize = (int)(H / Mathf.Lerp(34f, 24f, v.nag / 5f)); }
            float jx = Mathf.Sin(Time.time * 23f + v.slot * 1.7f) * H * 0.0018f, jy = Mathf.Cos(Time.time * 19f + v.slot) * H * 0.0018f;
            var r = new Rect(p.x * W - W * 0.25f + jx, p.y * H - H * 0.04f + jy, W * 0.5f, H * 0.08f);
            // a dark edge all round: under the big light the pale words were lost on the bright wall (run A, j-01)
            GUI.color = new Color(0, 0, 0, 0.6f);
            for (int o = 0; o < 4; o++) GUI.Label(new Rect(r.x + (o < 2 ? -1.5f : 1.5f), r.y + (o % 2 == 0 ? -1.5f : 1.5f), r.width, r.height), v.text, st);
            GUI.color = new Color(0, 0, 0, 0.7f);
            GUI.Label(new Rect(r.x + 2, r.y + 2, r.width, r.height), v.text, st);
            GUI.color = new Color(0.8f, 0.86f, 0.93f, (v.pos != null && v.pos.StartsWith("center") ? 1f : v.nag >= 0 ? 0.62f : 0.82f) * Mathf.Clamp01((Time.time - v.from) / 0.25f));
            GUI.Label(r, v.text, st);
        }
        GUI.color = Color.white;
        if (DevHud && !HideDevHud)
        {
            var d = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.UpperRight, fontSize = (int)(H / 50) };
            var c = Top;
            string act = c != null && c.act != null ? $"{c.act.how} {TargetOf(c.act)}" : "-";
            GUI.Label(new Rect(W * 0.4f, 4, W * 0.6f - 8, H * 0.04f),
                $"[dev] {StepKey} | {act} | intox {intox:0.00} (L{Level}) | fan {(Has("fan_fixed") ? "fixed" : Has("fan_tripped") ? "off" : "untouched")} | {(Has("film_torn") ? "torn" : Has("printed3") ? "3 prints" : Has("fork_clear") ? "clear" : "before fork")} | last {LastEnding}", d);
        }
    }

    // the fork: six sentences, each nearer the middle (where the film is) than the one before
    static readonly Vector2[] NagAt =
    {
        new Vector2(0.15f, 0.2f), new Vector2(0.85f, 0.25f), new Vector2(0.19f, 0.66f), new Vector2(0.8f, 0.62f), new Vector2(0.31f, 0.36f), new Vector2(0.68f, 0.5f),
    };
    static readonly Vector2[] Corners =
    {
        new Vector2(0.2f, 0.82f), new Vector2(0.8f, 0.2f), new Vector2(0.22f, 0.24f), new Vector2(0.78f, 0.7f),
        new Vector2(0.5f, 0.14f), new Vector2(0.16f, 0.52f), new Vector2(0.84f, 0.46f), new Vector2(0.4f, 0.64f),
    };
    static Vector2 VoicePos(Voice v)
    {
        if (v.pos != null && v.pos.Contains("/")) { var a = v.pos.Split('/'); return new Vector2(Num(a[0], 50f) / 100f, Num(a[1], 50f) / 100f); }
        switch (v.pos)
        {
            // k-03 시안 2: from behind his shoulder, the words hang half cut off at the edge of the screen
            case "right": return new Vector2(0.965f, 0.42f + (v.slot % 3) * 0.08f);
            case "left": return new Vector2(0.035f, 0.64f);
            case "center": return new Vector2(0.5f, 0.42f);
            case "center2": return new Vector2(0.5f, 0.5f);
            case "join": return new Vector2(0.69f, 0.765f);      // j-01: the last one sits on his own line, as one sentence
            case "near": return new Vector2(0.72f, 0.66f);      // beside his own line (j-01: the voice ends his sentences)
        }
        return Corners[v.slot % Corners.Length];
    }

    static Texture2D dawnTex, newsTex;
    static Texture2D SideGlow()
    {
        var tx = new Texture2D(64, 1, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
        for (int x = 0; x < 64; x++) tx.SetPixel(x, 0, new Color(1, 1, 1, Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((x - 10) / 30f))));
        tx.Apply();
        return tx;
    }
    // j-03 시안 3: the newspaper (T11, the paper itself) lies on the black and its lines come one at a time: the date,
    // the headline, the two paragraphs. A line not yet there is covered with blank paper taken from the same sheet.
    float[] newsAt = new float[4];
    void DrawNewspaper(int shown, float W, float H)
    {
        if (newsTex == null) newsTex = Resources.Load<Texture2D>("Story/Tex/T11_newspaper");
        if (newsTex == null) return;
        float side = H * 0.86f; var r = new Rect((W - side) / 2f, (H - side) / 2f, side, side);
        var m0 = GUI.matrix;
        GUIUtility.RotateAroundPivot(-1.5f, new Vector2(W / 2f, H / 2f));
        if (newsAt[0] <= 0f) newsAt[0] = Time.time;
        // 2026-12-04 (user: "자택에서 부자 숨진 채 발견에서도 한번 떴다가 사라졌다가 다시 천천히 나옴"): the sheet used to fade in
        // by its own alpha with the blank covers at the same alpha on top, and half-clear cover over half-clear sheet let
        // the headline show through for a moment. Now sheet and covers are drawn whole and the black on top fades away.
        float sheetIn = Mathf.Clamp01((Time.time - newsAt[0]) / 0.6f);
        GUI.color = Color.white;
        GUI.DrawTexture(r, newsTex);
        // rows of the sheet (fractions of its height) for: date, headline, first paragraph, second paragraph
        var rows = new[] { new Vector2(0.100f, 0.142f), new Vector2(0.200f, 0.392f), new Vector2(0.400f, 0.492f), new Vector2(0.498f, 0.545f) };
        var cols = new[] { new Vector2(0.055f, 0.32f), new Vector2(0.055f, 0.745f), new Vector2(0.055f, 0.745f), new Vector2(0.055f, 0.745f) };
        for (int i = 0; i < rows.Length; i++)
        {
            if (i < shown && newsAt[i] <= 0f) newsAt[i] = Time.time;
            float cover = i < shown ? 1f - Mathf.Clamp01((Time.time - newsAt[i]) / 0.6f) : 1f;
            if (i == 0) cover = 0f;
            if (cover <= 0.002f) continue;
            GUI.color = new Color(1, 1, 1, cover);
            var dst = new Rect(r.x + r.width * cols[i].x, r.y + r.height * rows[i].x, r.width * (cols[i].y - cols[i].x), r.height * (rows[i].y - rows[i].x));
            GUI.DrawTextureWithTexCoords(dst, newsTex, new Rect(0.07f, 1f - 0.592f, 0.66f, 0.026f));      // the blank strip under the article
        }
        if (sheetIn < 1f)
        {
            GUI.color = new Color(0, 0, 0, 1f - sheetIn);
            GUI.DrawTexture(new Rect(r.x - 4f, r.y - 4f, r.width + 8f, r.height + 8f), Texture2D.whiteTexture);
        }
        GUI.matrix = m0; GUI.color = Color.white;
    }

    static void DrawSheet(List<(string text, bool red)> lines, float W, float H, float width)
    {
        var st = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.UpperCenter, wordWrap = true, fontSize = (int)(H / 24) };
        if (pen != null) st.font = pen;
        float w = W * width, x = (W - w) / 2f, total = 0f;
        var hs = lines.Select(l => st.CalcHeight(new GUIContent(l.text), w) + H * 0.008f).ToList();
        foreach (var h in hs) total += h;
        float y = Mathf.Max(H * 0.06f, (H * 0.8f - total) / 2f);
        // a dark plate that really covers what is behind: the old chart's own writing showed through the words
        // (run B, d-04). Until the papers have their own pictures.
        float pad = H * 0.045f;
        var plate = new Rect(x - pad, y - pad, w + pad * 2f, total + pad * 2f);
        SoftUI.Shade(plate, 0.9f, H * 0.03f);
        SoftUI.Shade(plate, 0.8f, H * 0.03f);
        for (int i = 0; i < lines.Count; i++)
        {
            GUI.color = lines[i].red ? new Color(0.98f, 0.5f, 0.42f, 0.98f) : new Color(0.95f, 0.9f, 0.78f, 0.98f);
            GUI.Label(new Rect(x, y, w, hs[i]), lines[i].text, st);
            y += hs[i];
        }
        GUI.color = Color.white;
    }

    // ------------------------------------------------------------------ dev
    static void ReadDevSwitches()
    {
        if (devRead) return;
        devRead = true;
        var args = Environment.GetCommandLineArgs();
        for (int i = 0; i < args.Length; i++)
        {
            if (args[i] == "-flow3step" && i + 1 < args.Length) DevStart = args[i + 1];
            if (args[i] == "-flow3intox" && i + 1 < args.Length && float.TryParse(args[i + 1], System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var v)) DevIntox = v;
            if (args[i] == "-flow3route" && i + 1 < args.Length) DevRoute = args[i + 1];
            if (args[i] == "-flow3fast") DevFast = true;
            if (args[i] == "-flow3hud") DevHud = true;
            // 2026-12-02: the scripted player in a built game (checks that only show in a build): -flow3play "wait 3; shot a"
            if (args[i] == "-flow3play" && i + 1 < args.Length) DevPlay = args[i + 1];
        }
        if (PlayerPrefs.HasKey("flow3_dev_step"))
        {
            DevStart = PlayerPrefs.GetString("flow3_dev_step", "");
            DevIntox = PlayerPrefs.GetFloat("flow3_dev_intox", -1f);
            DevRoute = PlayerPrefs.GetString("flow3_dev_route", "");
            foreach (var k in new[] { "flow3_dev_step", "flow3_dev_intox", "flow3_dev_route" }) PlayerPrefs.DeleteKey(k);
            PlayerPrefs.Save();
        }
        if (!string.IsNullOrEmpty(DevStart)) DevHud = true;
    }

    // call from a dev script: Flow3.StartAt("h-02#3", 2.4f, "") then load / start the scene
    public static void StartAt(string stepKey, float forcedIntox = -1f, string route = "")
    {
        DevStart = stepKey; DevIntox = forcedIntox; DevRoute = route; DevHud = true;
    }

    IEnumerator DevAutoStart()
    {
        yield return new WaitForSeconds(2f);      // the light rigs warm up behind black first (GameFlow.PrewarmRigs)
        if (flow.TitleOpen) flow.StartGame();
    }

    // the state the room would be in when the step at `idx` begins, without playing what comes before it
    void FastForward(int idx)
    {
        int firstEnd = Array.FindIndex(table.steps, s => s.id.StartsWith("j-"));
        int forkIdx = IndexOf("h-02#3");
        int n = firstEnd >= 0 ? Mathf.Min(idx, firstEnd) : idx;
        GameState.Clear();            // a dev start is a fresh night (flags of an earlier dev start stayed: the fan was "fixed" already)
        GameState.Set("intro_done");
        for (int i = 0; i < n; i++)
        {
            var s = table.steps[i];
            if (s.sub) continue;
            foreach (var a in s.acts ?? new Act[0])
            {
                if (!Empty(a.fx)) foreach (var f in a.fx.Split(',')) { StateFx(f.Trim()); if (room != null) room.Skip(f.Trim()); }
                GameState.Set(a.flag);
                foreach (var l in (a.before ?? new Line[0]).Concat(a.after ?? new Line[0]))
                    if (!Empty(l.fx) && room != null && Empty(l.has) && Empty(l.lacks)) foreach (var f in l.fx.Split(',')) room.Skip(f.Trim());
            }
            if (Has("fan_tripped")) intox += StepBump;
        }
        string key = KeyOf(table.steps[idx]);
        if (forkIdx >= 0 && idx > forkIdx)
        {
            string route = !Empty(DevRoute) ? DevRoute : key == "j-02" ? "clear3" : key == "j-01" || key == "j-03" || DevIntox >= ForkThreshold ? "torn" : "clear";
            if (route == "torn") { GameState.Set("fork_drunk"); GameState.Set("film_torn"); }
            else { GameState.Set("fork_clear"); if (route == "clear3") { GameState.Set("printed3"); GameState.Set("prints23_done"); } }
        }
        if (DevIntox >= 0f) intox = DevIntox;
        intox = Mathf.Clamp(intox, 0f, MaxIntox);
        levelSeen = Level;                        // the stage lines of what was skipped are not said
        if (room != null) room.Sync();            // the props as the skipped steps would have left them
        var leaf = GameFlow.RoomNode("R04_door_leaf"); var seal = GameFlow.RoomNode("R04_door_seal");
        bool shut = Has("door_shut");
        if (leaf != null) leaf.localRotation = Quaternion.Euler(0f, shut ? 0f : 80f, 0f);
        if (seal != null) seal.gameObject.SetActive(shut);
        if (shut) walker.PlaceAndLook(new Vector3(0.2f, 0f, -0.6f), new Vector3(2.1f, 1.3f, 0f));
        else { ActRig.Set("Act0_Darkness"); walker.PlaceAndLook(new Vector3(-0.6f, 0f, -1.65f), new Vector3(-0.6f, 1.4f, -3f)); }
        ApplyLights();
        flow.Switches3();
        flow.FadeBlack = 0f;
        flow.SetControl(true);
        Debug.Log($"Flow3: DEV start at {key}, intox {intox:0.00}, flags [{string.Join(",", GameState.All)}]");
    }

    void DevKeys()
    {
        if (!Application.isEditor && !Debug.isDebugBuild && !DevHud) return;
        if (PlayInput.GetKeyDown(KeyCode.F6)) DevHud = !DevHud;
        if (!DevHud) return;
        var c = Top;
        if (PlayInput.GetKeyDown(KeyCode.F7) && c != null && c.act.how == "wait") devSkipWait = true;      // the timer rings now
        if (PlayInput.GetKeyDown(KeyCode.F7) && c != null && IsInput(c.act.how))      // finish what the step waits for
        {
            if (c.gesture != null) { c.gesture = null; focusing = false; Hold(false); }
            c.done = true;
        }
        if (PlayInput.GetKeyDown(KeyCode.F8)) { intox = intox < 1f ? 1.2f : intox < 2f ? 2.3f : intox < 3f ? 3f : 0f; levelSeen = Mathf.Min(levelSeen, Level); }
        if (PlayInput.GetKeyDown(KeyCode.F9)) { if (Has("fan_fixed")) GameState.Unset("fan_fixed"); else { GameState.Set("fan_tripped"); GameState.Set("fan_cover_off"); GameState.Set("breaker_open"); StateFx("fan_on"); if (room != null) room.Sync(); } }
    }
}

// ---------------------------------------------------------------------------------------------------------------
// The four hand movements in their simplest working form. All are "hold the left button and move the mouse".
// Mouse units are those of the "Mouse X" / "Mouse Y" axes (about 0.1 per pixel).

// a tray (or the film tank) rocked from side to side: the picture comes up only while it is rocked
public class RockGesture : IFlowGesture
{
    public const float SecondsForAll = 8f;        // arg 1 = this long of rocking; arg 0.6 = 60 % of it
    // 2026-11-29 (first real run): a mouse reports whole pixels 125-1000 times a second and the game draws 60-170
    // frames, so many frames of a moving hand carry no movement at all. "Moving" therefore lasts Coast seconds after
    // the last pixel, and a turn of the hand is counted only after Swing units (2 cm) back from the far point.
    public const float Coast = 0.12f, Swing = 2f;
    float need, done, still, pos, far; int dir;
    public float Progress => need <= 0 ? 1f : Mathf.Clamp01(done / need);
    public bool Done => done >= need;
    public void Begin(float arg) { need = Mathf.Max(0.1f, arg) * SecondsForAll; done = 0; dir = 0; still = 1f; pos = far = 0; }
    public string Tick(float dx, float dy, bool held, float dt)
    {
        still = Mathf.Abs(dx) >= 0.02f ? 0f : still + dt;
        if (!held || still > Coast) return null;               // stop and it stops (no penalty)
        done += dt;
        pos += dx;
        if (dir == 0) { dir = dx > 0 ? 1 : -1; far = pos; return "tick"; }
        if (dir > 0) far = Mathf.Max(far, pos); else far = Mathf.Min(far, pos);
        if ((far - pos) * dir < Swing) return null;
        dir = -dir; far = pos;
        return "tick";                                         // the liquid laps at each turn of the hand
    }
}

// the film wound onto the reel in the dark: one notch for each change of direction; too quick and the film kinks
public class WindGesture : IFlowGesture
{
    // 2026-11-29 (first real run): the turn was read from the sign of one frame's movement with 0.6 units (6 pixels)
    // of travel, so one pixel of hand tremor counted as a notch or a kink. Now the hand's place is followed: a turn
    // is a move back by Back units (1 cm) from the far point, and it is a notch only if the stroke before it was
    // MinStroke units (3 cm) long. Two notches closer than MinInterval: too quick, the film kinks.
    public const float MinStroke = 3f, Back = 1f, MinInterval = 0.22f;
    int need, count, dir; float pos, far, from, sinceNotch;
    public float Progress => need <= 0 ? 1f : Mathf.Clamp01((float)count / need);
    public bool Done => count >= need;
    public void Begin(float arg) { need = Mathf.Max(1, Mathf.RoundToInt(arg)); count = 0; dir = 0; pos = far = from = 0; sinceNotch = 1f; wheel = 0f; }
    float wheel;
    public string Tick(float dx, float dy, bool held, float dt)
    {
        sinceNotch += dt;
        // 2026-11-30 (user: "뭘 감는 액션은 스크롤로도"): the wheel winds too, one notch of film per wheel notch; a wheel
        // spun faster than the film can take only loses the extra notches (it does not kink: a wheel flick is quick by nature)
        // 2026-12-01 (user: "필름 감는 거 아직도 이상함"): a notch closer than 0.22 s to the last was thrown away, so a
        // natural spin lost most of its notches and the reel seemed not to answer. Every wheel notch now counts (kept
        // over to the next frames when several come at once); only the drag can still kink.
        float sc = Mathf.Abs(PlayInput.Scroll);
        if (sc > 0.01f || wheel >= 1f)
        {
            wheel = Mathf.Min(4f, wheel + sc);
            if (wheel >= 0.99f && sinceNotch >= 0.08f) { wheel -= 1f; if (wheel < 0f) wheel = 0f; sinceNotch = 0f; count++; return "tick"; }
            return null;
        }
        if (!held || Mathf.Abs(dx) < 0.02f) return null;
        pos += dx;
        if (dir == 0) { dir = dx > 0 ? 1 : -1; from = far = pos - dx; }
        if (dir > 0) far = Mathf.Max(far, pos); else far = Mathf.Min(far, pos);
        if ((far - pos) * dir < Back) return null;             // still going the same way (or only trembling)
        bool longEnough = Mathf.Abs(far - from) >= MinStroke;
        dir = -dir; from = far; far = pos;
        if (!longEnough) return null;
        if (sinceNotch < MinInterval) { sinceNotch = 0f; return "kink"; }
        sinceNotch = 0f; count++;
        return "tick";
    }
}

// rewinding the film in the camera (c-03): drag down turns the camera over and presses the button underneath, drag
// sideways turns the crank. Without the button the crank catches at 240 degrees; forced on for 0.8 s the film tears
// (event "tear" -> flag film_cracked) and then winds loose. Either way the film comes out.
public class CrankGesture : IFlowGesture
{
    public const float DegPerUnit = 12f, FlipTravel = 5f, JamAt = 240f, TearAfter = 0.8f;
    float need, angle, down, jam, nextTick; bool button, jammed, torn;
    public float Progress => need <= 0 ? 1f : Mathf.Clamp01(angle / need);
    public bool Done => angle >= need;
    public void Begin(float arg) { need = Mathf.Max(0.25f, arg) * 360f; angle = down = jam = 0; nextTick = 180f; button = jammed = torn = false; }
    public const float WheelDeg = 40f;        // one wheel notch turns the crank this far (2026-11-30: the wheel turns it too)
    public string Tick(float dx, float dy, bool held, float dt)
    {
        float wheelTurn = Mathf.Abs(PlayInput.Scroll) * WheelDeg;
        if (!held && wheelTurn <= 0f) return null;
        string ev = null;
        if (held && !button && !torn)
        {
            down += Mathf.Max(0f, dy);      // 2026-12-05 (user: "아래로 끌기보다 위로 올리는게 더 익숙해"): an upward drag
            if (down >= FlipTravel) { button = true; ev = "button"; }
        }
        // 2026-12-05 (user: "좌우는 돌아가게 해놔서 조작이 이상하네 … 버튼 누르고도 좌우 되게 하지 말자"): a sideways drag no
        // longer turns the crank at all; the wheel turns it (before the button it still catches and, kept on, tears)
        float turn = wheelTurn;
        if (turn <= 0.2f) return ev;
        if (!button && !torn && angle + turn >= JamAt)
        {
            angle = JamAt;
            if (!jammed) { jammed = true; return "jam"; }
            jam += dt;
            if (jam >= TearAfter) { torn = true; return "tear"; }
            return ev;
        }
        angle += turn;
        if (angle >= nextTick) { nextTick += 180f; ev = ev == null ? "tick" : ev + ",tick"; }
        return ev;
    }
}

// the enlarger's focus knob: drag to turn (both ways), the picture is sharp only near one place; a press without
// dragging confirms. Sharp there: done. Not sharp: event "no" (a thought), try again, no penalty.
public class FocusGesture : IFlowGesture
{
    public const float Target = 0.62f, Window = 0.06f, PerUnit = 0.012f, WheelStep = 0.025f;
    float value, moved, since; bool wasHeld, armed, done;
    public float Progress => 1f - Mathf.Clamp01(Mathf.Abs(value - Target) / 0.5f);
    public bool Done => done;
    public void Begin(float arg) { value = 0.15f; moved = 0; since = 0; wasHeld = true; armed = false; done = false; }
    public string Tick(float dx, float dy, bool held, float dt)
    {
        since += dt;
        string ev = null;
        value = Mathf.Clamp01(value + PlayInput.Scroll * WheelStep);     // 2026-11-30: the knob turns with the wheel too
        if (held)
        {
            if (!wasHeld) moved = 0f;
            value = Mathf.Clamp01(value + dx * PerUnit);
            moved += Mathf.Abs(dx);
        }
        else
        {
            if (wasHeld && armed && moved < 0.5f)              // a press that did not drag: confirm
            {
                if (Mathf.Abs(value - Target) <= Window) done = true; else ev = "no";
            }
            if (since > 0.3f) armed = true;                    // the click that began the gesture is not a confirm
        }
        wasHeld = held;
        return ev;
    }
}
