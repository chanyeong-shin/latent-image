using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

// The whole game in order (docs/기획/기획_마스터.md 3장): title -> opening -> acts 1-4 -> ending A/B/C -> title.
// Puzzles themselves are data (Assets/Room/puzzles.json, uses gated by act flags); this script watches the flags,
// changes acts (light rig, latent-image transition, date card), runs the three choice events, the safe dial,
// the 3-frame negative and the endings. No dialogue: only object names, dates and small sound captions
// (stand-ins until there is audio, see docs/기획/구현_보충안.md).
public class GameFlow : MonoBehaviour
{
    public InspectController insp;
    public PlayerWalker walker;
    GameMenu menu;

    public int Act { get; private set; } = -1;
    public bool OverlayUp => titleOpen || (menu != null && menu.Paused) || flashWhite > 0.01f || (dateAlpha > 0.05f && !string.IsNullOrEmpty(dateCard)) || fadeBlack > 0.01f || negOpen || dialOpen || endingAlpha > 0 || MiniPuzzles.Open;          // -1 title, 0 opening, 1..4, 5 ending
    readonly Dictionary<int, char> choices = new Dictionary<int, char>();
    public bool TitleOpen => titleOpen;
    public string LastEnding => lastEnding;
    static string lastEnding = "";                     // remembered across replays (title changes after A / C)

    // overlay state
    string dateCard = "";
    float dateAlpha, fadeBlack, flashWhite, vignette, shake;
    readonly List<(string text, float until)> captions = new List<(string, float)>();
    bool titleOpen, dialOpen, negOpen;
    float dialShake;
    Texture2D dialBg, dialEdge, dialKey, dialKeyHot;
    string dialInput = "";
    string endingText = "";
    int openEvent;            // 1..3 while a choice event is running
    float eventEnds;
    Texture2D[] negTex, posTex;
    float negPhase;           // 0..1 negative -> positive
    Texture2D endingTex;
    float endingAlpha, viewfinderClose;

    // ================================================================== 3판 (2026-11-29)
    // The one switch between the two stories. true: the new flow (Flow3.cs + Resources/Story/steps3.json) runs the
    // game and everything of the old story in this file (Steps, OnFlag, choice events, dial, endings A/B/C) stays
    // asleep; this script is then only the frame Flow3 draws with (title, captions, lines, objective, fades, lamp,
    // head turn). false: the old 2판 game exactly as before. Nothing of the old flow was deleted.
    public static bool UseFlow3 = true;
    Flow3 flow3;

    // ---- what Flow3 uses of this script
    public enum LineKind { Mono, Thought, Named, Paper }
    struct QLine { public string text, who; public LineKind kind; public float sec; }
    readonly Queue<QLine> q3 = new Queue<QLine>();
    LineKind monoKind; string monoWho;
    public float Smear3;                                    // 0..1: the line on screen out of focus (a-03 '사..')
    public string Objective3;                               // the objective line at the top left (null: none)
    public string[] IntroCaptions3 = new string[3];         // a-05: radio, breath, the steel door
    public void Line3(LineKind kind, string text, string who = null, float seconds = 0f) =>
        q3.Enqueue(new QLine { text = text, who = who, kind = kind, sec = seconds });
    public bool LineBusy => q3.Count > 0 || monoQueue.Count > 0 || Time.time < monoUntil;
    public void DropQueued3() => q3.Clear();                // lines not yet on screen (the one showing finishes)
    public void ClearLines3() { q3.Clear(); monoQueue.Clear(); monoUntil = 0f; captions.Clear(); }
    public float FadeBlack { get => fadeBlack; set => fadeBlack = value; }
    public float FlashWhite { get => flashWhite; set => flashWhite = value; }
    public float Vignette { get => vignette; set => vignette = value; }
    public void Shake(float seconds) => shake = Mathf.Max(shake, seconds);
    public void Lamp(bool on) => SetLamp(on);
    public void Switches3() => Act0Switches();
    public Coroutine TurnHead(Vector3 target, float seconds) => StartCoroutine(TurnHeadTo(target, seconds));
    public IEnumerator Intro3() => Intro();
    public IEnumerator ShutDoor3() => ShutDoor();
    public static Transform RoomNode(string name) => FindRoom(name);
    public static Pickable PickableOf(string id) => FindPickable(id);
    public static void RigLight(string name, bool on) => SetRigLight(name, on);
    // 3판 j-05: the title room after an ending is one fixed framing (Room3.DressTitle sets it and adds its lights)
    public (Vector3 feet, Vector3 look)? TitleFixed3;
    public (Vector3 eye, Vector3 look, float fov)? TitleShot3;   // 2026-12-04 hope: the ending's last shot held (eye, not feet)
    public float TitleShot3FromY;
    // 2026-12-04 (user: "되살리고 밝기만 고정"): as the eye settles the bright print rises toward the vignette and the darker
    // lower wall comes in (the picture went 62 -> 58 in mean brightness); the exposure is raised by as much over the move
    public UnityEngine.Rendering.HighDefinition.ColorAdjustments TitleGrade3; public static float TitleSettleEv = 0.2f;
    public bool TitleNoWords;      // 2026-12-04 (user: 희망 타이틀은 마지막 장면 그대로, 글씨 없이 메뉴만): Room3.DressTitle sets it
    public Light AddTitleLight(LightType type, Vector3 pos, Color c, float lumen, Vector3? aim, float angle, float range, bool shadows) =>
        TitleLight(type, pos, c, lumen, aim, angle, range, shadows);

    void Awake()
    {
        if (insp == null) insp = GetComponent<InspectController>();
        if (walker == null) walker = GetComponent<PlayerWalker>();
        menu = GetComponent<GameMenu>();
        if (UseFlow3) { flow3 = GetComponent<Flow3>(); if (flow3 == null) flow3 = gameObject.AddComponent<Flow3>(); }
        // the hands-on puzzle panels (2026-11-24 퍼즐 보강) live on the player next to the flow
        if (GetComponent<MiniPuzzles>() == null) gameObject.AddComponent<MiniPuzzles>();
        if (GetComponent<MemoryScene>() == null) gameObject.AddComponent<MemoryScene>();   // 2026-11-28 memories
    }

    // ---- monologue (Resources/Story/monologue.json): short dry lines that keep the player oriented
    [System.Serializable] class MonoEntry { public string key; public string[] lines; }
    [System.Serializable] class MonoData { public MonoEntry[] entries; }
    Dictionary<string, string[]> mono;
    readonly HashSet<string> said = new HashSet<string>();
    readonly Queue<string> monoQueue = new Queue<string>();
    string monoLine = ""; float monoUntil, monoAlpha;

    void LoadMonologue()
    {
        mono = new Dictionary<string, string[]>();
        var ta = Resources.Load<TextAsset>("Story/monologue");
        if (ta == null) return;
        foreach (var e in JsonUtility.FromJson<MonoData>(ta.text).entries) mono[e.key] = e.lines;
    }

    void Say(string key)
    {
        if (mono == null || !mono.TryGetValue(key, out var lines) || !said.Add(key)) return;
        // 2026-11-24 audit: a queued line about the previous object came up while looking at the next one.
        // A new look line replaces whatever look lines are still waiting, and cuts the current one short.
        if (key.StartsWith("look:"))
        {
            monoQueue.Clear();
            if (Time.time < monoUntil) monoUntil = Time.time + 0.25f;
        }
        foreach (var l in lines) monoQueue.Enqueue(l);
    }

    void UpdateMonologue()
    {
        // 2026-11-28 (user: "자막 겹치는거 조심"): a memory scene has the bottom of the screen to itself; lines wait
        if (Time.time > monoUntil && monoQueue.Count > 0 && !MemoryScene.Playing)
        {
            monoLine = monoQueue.Dequeue();
            monoKind = LineKind.Mono; monoWho = null;
            monoUntil = Time.time + Mathf.Clamp(1.4f + monoLine.Length * 0.09f, 2.2f, 5f);
        }
        else if (Time.time > monoUntil && q3.Count > 0 && !MemoryScene.Playing)   // 3판: one line at a time, in order
        {
            var l = q3.Dequeue();
            monoLine = l.text; monoKind = l.kind; monoWho = l.who;
            monoUntil = Time.time + (l.sec > 0f ? l.sec : Mathf.Clamp(1.4f + monoLine.Length * 0.09f, 2.2f, 5f));
        }
        float target = Time.time < monoUntil && !MemoryScene.Playing ? 1f : 0f;
        monoAlpha = Mathf.MoveTowards(monoAlpha, target, Time.deltaTime * 3f);
    }

    // ---- what to do now (2026-11-24 v0.5 playtest: "뭘 해야 할지 안 알려줘서 뭐 어쩌라는지 모르겠음").
    // No quest text: when nothing has moved on for a while, he says in one dry line what he was about to do next.
    // The first step whose prerequisites are all set and whose goal is not yet set is the one he names.
    // Each step has three lines, from what to do, to where, to how; while he stays stuck the next one comes, and any
    // progress starts again from the first (user: "길을 못 찾으면 힌트를 혼잣말로 계속 알려주면 좋겠다").
    // 2026-11-26 (user: "게임을 어떻게 진행해야 하는지 모른다 ... 왼쪽 위에 목표를 표기하자"): each step also has a
    // short objective, shown at the top left (reference assets/concept/objective_2026-11-26/ref_*.png). The objective says
    // what; the lines he says while stuck start from where (lines[1]).
    static readonly (string[] after, string goal, string objective, string[] lines)[] Steps =
    {
        (new[] { "intro_done" }, "door_shut", "엄마가 하던 대로.. 문부터 닫기", new[] { "문부터 닫아야겠어.", "문 오른쪽.. 손잡이였지.", "문 오른쪽 손잡이였지.. 당겨서 닫자." }),
        (new[] { "door_shut" }, "lock_on", "정하기 전엔 못 나가게.. 문 잠그기", new[] { "다음은 잠금이었지.", "손잡이 위에 둥근 다이얼이 있었어.", "초록 바늘 타이머.. 돌려서 잠가야 해." }),
        (new[] { "lock_on" }, "lamp_on", "'사용 중' 불 켜기", new[] { "불을 켜야지.", "문 바로 위에 있었는데..", "고개를 들면 '사용 중' 표지가 있어. 저걸 켜야 해." }),
        (new[] { "lamp_on" }, "safelight_on", "마지막으로.. 안전등", new[] { "이제 안전등만 남았어.", "싱크대 쪽 벽 위였지.", "싱크대 위 작은 사각 등.. 저걸 켜면 돼." }),
        // 2026-11-28 B-2: the reason first (흐름_재설계 5장 1막); how is in the mother's memory at the camera
        (new[] { "act1" }, "film_rewound", "오늘 찍은 아빠 사진.. 필름 꺼내기", new[] { "필름부터 꺼내야겠어.", "책상 위 망원 카메라에 들어 있었지.", "엄마가 그랬지.. 밑에 단추 누르고 감으라고." }),
        // 2026-11-28 A-1: the objective comes out of the mother's voice in the dark (MemoryScene)
        (new[] { "film_rewound", "mem_a1" }, "tank_opened", "서랍 열쇠.. 탱크에 넣어 뒀었지", new[] { "서랍 열쇠가 필요해.", "엄마가 그랬지.. 중요한 건 현상 탱크에.", "싱크대 옆 둥근 현상 탱크.. 뚜껑을 돌려 열자." }),
        (new[] { "tank_opened" }, "desk_drawer_open", "책상 서랍 열기", new[] { "이 열쇠, 어디 쓰는 거였지..", "책상 서랍 열쇠였어.", "열쇠를 든 채로 책상 서랍에 대 보자." }),
        // 2026-11-28 father event rework: the photo under the door, then A-2 (MemoryScene), then the filter
        (new[] { "photo_returned" }, "mem_a2", "문 밑으로 들어온 사진..", new[] { "문 밑으로 뭔가 들어왔어.", "철문 앞 바닥이야.", "문 앞에 떨어진 사진.. 집어서 보자." }),
        (new[] { "choice1_done", "mem_a2" }, "act2", "잘라 낸 바깥을 보려면.. 불부터 바꾸기", new[] { "불빛을 바꿔야 해.", "엄마가 그랬지.. 주황으로 바꿔 보라고.", "서랍에서 나온 호박색 필터.. 싱크대 위 안전등에 끼우자." }),
        // 2026-11-28 B-3: the objective comes out of the memory at the sink (MemoryScene), in his words
        (new[] { "act2", "mem_b3" }, "trays_filled", "엄마가 섞던 대로.. 약품 만들기", new[] { "엄마가 섞던 대로 해 보자.", "실린더로.. 반반, 스무 칸에 한 칸, 다섯 칸에 한 칸이었지.", "병을 고르고 원액 한 칸에 물을 맞춰서.. 트레이에 붓자. 수세는 생수였어." }),
        (new[] { "trays_filled" }, "print_event", "집게 섞이지 않게.. 순서대로", new[] { "이제 집게 차례야.", "벽에 작업 순서표가 붙어 있었지.", "현상은 빨강, 정지는 노랑, 정착은 파랑.. 순서대로 옮기자." }),
        (new[] { "choice2_done", "mem_a3" }, "pinhole_seen", "기록을 다시 맞춰 보려면.. 도면함 열쇠", new[] { "도면함 열쇠.. 주름 속에 숨겼지.", "큰 카메라 주름 속을 들여다볼 게 필요해. 책상 위 수제 핀홀 카메라.", "핀홀 카메라 간유리를 돌리면 거꾸로 맺힌 상이 바로 설 거야." }),
        (new[] { "pinhole_seen" }, "bellows_searched", "큰 카메라 주름 속..", new[] { "구석의 대형 카메라가 마음에 걸려.", "주름상자 틈이었나..", "주름 사이를 건드려 보자. 열쇠가 비쳤었어." }),
        (new[] { "bellows_searched" }, "flat_file_open", "도면함 열기", new[] { "이 작은 열쇠도 쓸 데가 있을 텐데.", "남쪽 구석 도면함이었지.", "작은 열쇠를 들고 도면함에 대 보자." }),
        (new[] { "flat_file_open" }, "board1_done", "내 기록이 맞는지.. 사진과 시간표 맞추기", new[] { "계획 벽을 다시 봐야겠어.", "감시 사진이랑 시간표.. 맞춰 봐야 해.", "시간표에 적힌 장소를 사진에서 찾아서 빈칸에 넣자." }),
        (new[] { "act3", "mem_b4" }, "film_in_enlarger", "잘라 버린 조각.. 확대기에 올리기", new[] { "확대기로 봐야 할 게 있었어.", "잘린 필름 조각.. 확대기에 올려야지.", "작업대 위 필름 조각을 들고 확대기에 대자." }),
        (new[] { "film_in_enlarger" }, "enlarger_focused", "뒤에 뭐가 있었는지.. 초점 맞추기", new[] { "초점이 안 맞아..", "조리개였지. 심도를 깊게 해야 해.", "조리개를 조이고.. 초점은 뒤쪽으로." }),
        (new[] { "enlarger_focused", "mem_b5" }, "cassette4_spliced", "끊어 버린 상담 테이프.. 이어 붙이기", new[] { "끊어진 테이프가 있었지.", "카세트 ④.. 안락의자 위에 뒀었지.", "접합 키트는 확대기 옆이야.. 들고 카세트 ④에 대 보자." }),
        (new[] { "cassette4_spliced" }, "cassette4_heard", "그때 내가 뭐라고 했는지.. 들어 보기", new[] { "녹음기로 들어 봐야겠어.", "재생 속도가 이상했지..", "속도는 가운데, 표준 눈금이었어." }),
        (new[] { "cassette4_heard" }, "board2_done", "처음부터 순서대로.. 카드 놓기", new[] { "계획 벽을 다시 보자..", "카드 아래 연도가 적혀 있었지.", "2020년부터.. 오래된 날짜 순으로 놓자." }),
        (new[] { "board2_done", "mem_a5" }, "bulb_on", "이제 다 말랐어.. 큰 불 켜기", new[] { "불을 켜야겠어.", "방 가운데 천장이었지.", "천장에 매달린 전구 줄.. 당기면 켜져." }),
        (new[] { "act4", "mem_b6" }, "mirror_uncovered", "가려 둔 거울.. 걷어 보기", new[] { "거울.. 덮어 뒀었지.", "덮어 둔 천을 걷어 볼까.", "안락의자 쪽 벽, 천으로 덮인 거울이야." }),
        (new[] { "mirror_uncovered" }, "candle_lit", "촛농 아래.. 불 붙이기", new[] { "불이 필요해.", "라이터로 초를 녹여 볼까.", "라이터를 들고 타다 남은 초에 대자." }),
        (new[] { "candle_lit" }, "safe_open", "그날.. 네 자리", new[] { "금고를 열어야 해.", "번호는.. 그날 날짜였지.", "달력이 멈춘 달, 동그라미 친 날. 네 자리야." }),
        (new[] { "safe_open" }, "dawn", "그날 필름.. 라이트박스에", new[] { "그 필름.. 확인해야 해.", "3컷 네거티브, 라이트박스에 올려야지.", "금고에서 꺼낸 필름을 들고 라이트박스에 대자." }),
        (new[] { "dawn" }, "door_open", "문 열고 나가기", new[] { "이제 나가자.", "들어왔던 철문이야.", "철문 손잡이.. 잡고 열자." }),
        // the three choices (the things that can be done glow); placed after the steps they interrupt so they win
        (new[] { "choice1_open" }, "choice1_done", "문밖의 기척..", new[] { "누구지.. 문 앞에 누가 있어.", "커튼 뒤에 숨을까.. 아니면 뭐라도 해 둘까.", "액자.. 계획표.. 빛이 닿은 것들이야." }),
        (new[] { "choice2_open" }, "choice2_done", "떠오르는 사진을 어떻게 할지 정하기", new[] { "이 사진.. 어떡하지.", "건조줄에 걸어 둘까.. 라이트박스 불에 태워 버릴까.", "아니면.. 그냥 가라앉게 둘까." }),
        (new[] { "choice3_open" }, "choice3_done", "필름과 테이프 앞에서 마음 정하기", new[] { "정해야 해..", "필름 조각.. 접합 키트.. 카메라. 빛이 닿은 것들이야.", "하나를 들고.. 어디에 댈지 정하자." }),
    };
    // the objective now: the last step whose prerequisites are set and whose goal is not
    static string CurrentObjective()
    {
        for (int i = Steps.Length - 1; i >= 0; i--)
            if (!GameState.Has(Steps[i].goal) && Steps[i].after.All(GameState.Has)) return Steps[i].objective;
        return null;
    }
    float lastProgress; string nudgeGoal; int nudgeLevel;
    void UpdateNudge()
    {
        // 2026-11-26 blind agent (no hint in 4 minutes stuck): this reset the wait on every glide back from a close look.
        // A staged moment (or a glide) now only pauses the wait
        if (UseFlow3) return;                              // 3판: Flow3 does its own (45 s light, 75 s thought)
        if (titleOpen) { lastProgress = Time.time; return; }
        if (!walker.enabled && (insp == null || insp.Current == null)) { lastProgress += Time.deltaTime; return; }
        if (openEvent > 0 || MiniPuzzles.Open || dialOpen || negOpen || monoQueue.Count > 0 || Time.time < monoUntil) return;
        // the objective says what; the line says where, so it can come sooner than before (45 s)
        float wait = nudgeLevel == 0 ? (Act == 0 ? 20f : 30f) : (Act == 0 ? 20f : 30f);   // the opening answers sooner
        if (Time.time - lastProgress < wait) return;
        lastProgress = Time.time;
        for (int i = Steps.Length - 1; i >= 0; i--)
        {
            var st = Steps[i];
            if (GameState.Has(st.goal) || !st.after.All(GameState.Has)) continue;
            if (st.goal != nudgeGoal) { nudgeGoal = st.goal; nudgeLevel = 0; }
            monoQueue.Enqueue(st.lines[Mathf.Min(nudgeLevel + 1, st.lines.Length - 1)]);   // lines[0] is the objective's
            nudgeLevel++;
            break;
        }
    }

    void OnEnable() => GameState.Changed += OnFlag;
    void OnDisable() => GameState.Changed -= OnFlag;

    // 2026-11-28 polish (사용자 피드백 1, 4, 6): a ceiling skin that continues the walls' plaster and stains, and the
    // hand-written papers again in Nanum Pen Script with darker ink (assets/concept/polish_textures.py). The papers' meshes
    // come from the room model, so their textures are swapped here.
    void DressRoom()
    {
        var room = GameObject.Find("Room");
        var skin = Resources.Load<Texture2D>("Polish/ceiling_skin");
        if (skin != null && GameObject.Find("CeilingSkin") == null)
        {
            var q = GameObject.CreatePrimitive(PrimitiveType.Quad);
            q.name = "CeilingSkin";
            Destroy(q.GetComponent<Collider>());
            if (room != null) q.transform.SetParent(room.transform, true);
            q.transform.position = new Vector3(0f, 2.698f, 0f);
            q.transform.rotation = Quaternion.Euler(-90f, 0f, 0f);       // facing down into the room
            q.transform.localScale = new Vector3(4.5f, 6.0f, 1f);
            var ceil = GameObject.Find("R03_ceiling");
            var src = ceil != null ? ceil.GetComponent<Renderer>().sharedMaterial : null;
            var m = src != null ? new Material(src) : new Material(Shader.Find("HDRP/Lit"));
            m.SetTexture("_BaseColorMap", skin);
            m.SetTextureScale("_BaseColorMap", Vector2.one); m.SetTextureOffset("_BaseColorMap", Vector2.zero);
            q.GetComponent<Renderer>().sharedMaterial = m;
        }
        if (UseFlow3) return;      // 3판: the papers carry their own pictures (Editor/Room3Setup)
        foreach (var (obj, tex) in new[] { ("D11_process_chart", "D-11_process_chart"), ("R10_plan_today", "R-10_plan_today"),
                                           ("D13_timetable", "D-13_timetable"), ("D05_mirror_memo", "D-05_mirror_memo") })
        {
            var go = GameObject.Find(obj);
            var t = Resources.Load<Texture2D>("Polish/docs/" + tex);
            if (go == null || t == null) continue;
            foreach (var r in go.GetComponentsInChildren<Renderer>())
            {
                var m = new Material(r.sharedMaterial);
                if (m.HasProperty("baseColorTexture")) m.SetTexture("baseColorTexture", t);
                if (m.HasProperty("_BaseColorMap")) m.SetTexture("_BaseColorMap", t);
                r.sharedMaterial = m;
            }
        }
    }

    void Start()
    {
        DressRoom();
        LoadMonologue();
        negTex = Enumerable.Range(1, 3).Select(i => Resources.Load<Texture2D>($"Story/frame{i}_negative")).ToArray();
        posTex = Enumerable.Range(1, 3).Select(i => Resources.Load<Texture2D>($"Story/frame{i}_positive")).ToArray();
        BuildStandIns();
        AddReadFills();
        SwapDocs();
        TidyLabels();
        AddFloorLooks();
        // 2026-11-24 v0.5 playtest: the timer lock is a separate model, so it hung in the air in the doorway while the
        // intro holds the door open. It swings with the leaf now (the room is an imported prefab: done at run time).
        var doorLock = FindRoom("P25_inner_lock_timer"); var doorLeaf = FindRoom("R04_door_leaf");
        if (doorLock != null && doorLeaf != null) doorLock.SetParent(doorLeaf, true);
        ShowTitle();
        if (UseFlow3 && flow3 != null) flow3.OnTitle();
        StartCoroutine(PrewarmRigs());
        if (startOnLoad) StartGame();
    }

    // 2026-11-24 blind agent playtest (E5): in act 0 and 1 the floor and the shelves under the counters were black, the
    // agent found the paper safe only after 300 commands. A shadowless low fill in each rig (it switches with the act):
    // act 0 a faint cold spill like the stair light under the door, act 1 a low red bounce off the floor.
    void AddReadFills()
    {
        var root = GameObject.Find("Lights");
        if (root == null) return;
        void Fill(string rig, string name, Vector3 at, Color c, float lumen, float range)
        {
            var r = root.transform.Find(rig);
            if (r == null || r.Find(name) != null) return;
            var go = new GameObject(name);
            go.transform.SetParent(r, false);
            go.transform.position = at;
            var l = go.AddComponent<Light>();
            var hd = go.AddComponent<UnityEngine.Rendering.HighDefinition.HDAdditionalLightData>();
            l.type = LightType.Point; l.color = c; l.range = range; l.shadows = LightShadows.None;
            l.lightUnit = UnityEngine.Rendering.LightUnit.Lumen; l.intensity = lumen;
            hd.affectsVolumetric = false;
        }
        Fill("Act0_Darkness", "ReadFill0", new Vector3(-0.2f, 1.9f, -0.6f), new Color(0.56f, 0.7f, 0.78f), ReadFill0Lm, 6f);
        Fill("Act1_Red", "ReadFill1", new Vector3(0.2f, 0.45f, 0.1f), new Color(0.85f, 0.2f, 0.18f), ReadFill1Lm, 5f);
    }
    public static float ReadFill0Lm = 45f, ReadFill1Lm = 140f;

    // the opening's lamps before they are switched on (E6): the agent took the red glow of the 'in use' lamp and the
    // safelight's pilot for lights already on and never looked for their switches. The lamp's red only after lamp_on;
    // the pilot is a tiny point on the safelight, no wash on the wall.
    void Act0Switches()
    {
        SetLamp(GameState.Has("lamp_on"));
        var a0 = GameObject.Find("Lights")?.transform.Find("Act0_Darkness");
        if (a0 == null) return;
        var dialGlow = a0.Find("LockDialGlow")?.GetComponent<Light>();   // it glows on the lock, not in the open doorway
        if (dialGlow != null) dialGlow.enabled = GameState.Has("door_shut");
        var lamp = a0.Find("InUseLamp")?.GetComponent<Light>();
        if (lamp != null) lamp.enabled = GameState.Has("lamp_on");
        var pilot = a0.Find("SafelightPilot")?.GetComponent<Light>();
        // i2i draft assets/concept/opening_2026-11-24 safelight/read_s1: the housing reads as OFF. At 3 lm the pilot still
        // painted a red halo round it (the model itself has no glow), so it is a pinpoint now
        if (pilot != null) { pilot.intensity = 0.5f; pilot.range = 0.22f; }
        // (lamp read_s1): the unlit 'in use' sign above the door is readable in a little cold light
        if (a0.Find("LampRead") == null)
        {
            var go = new GameObject("LampRead");
            go.transform.SetParent(a0, false);
            go.transform.position = new Vector3(-0.6f, 1.85f, -2.55f);
            var l = go.AddComponent<Light>();
            var hd = go.AddComponent<UnityEngine.Rendering.HighDefinition.HDAdditionalLightData>();
            l.type = LightType.Point; l.color = new Color(0.62f, 0.74f, 0.82f); l.range = 1.3f; l.shadows = LightShadows.None;
            l.lightUnit = UnityEngine.Rendering.LightUnit.Lumen; l.intensity = 22f;
            hd.affectsVolumetric = false;
        }
    }

    // 2026-11-24 human playtest (H11): every act change hitched for 0.1 s+ the first time its light rig came on
    // (shadow maps, volumetrics). Each rig is switched on for a few frames behind black at load, then the title.
    IEnumerator PrewarmRigs()
    {
        var root = GameObject.Find("Lights");
        if (root == null) yield break;
        fadeBlack = 1f;
        // 2026-11-24 v0.5 playtest ("시작할 때 화면 깜빡임"): the black cover is drawn by OnGUI, which does not cover
        // the first frames, so the red / amber / green / white rigs flashed on screen. The camera renders into an
        // off-screen texture while the rigs warm up; the screen stays black.
        var cam = insp != null && insp.cam != null ? insp.cam : Camera.main;
        var rt = new RenderTexture(Mathf.Max(64, Screen.width / 4), Mathf.Max(64, Screen.height / 4), 24);
        var oldTarget = cam != null ? cam.targetTexture : null;
        if (cam != null) cam.targetTexture = rt;
        var first = ActRig.Current;
        foreach (Transform t in root.transform)
        {
            ActRig.Set(t.name);
            for (int i = 0; i < 3; i++) yield return null;
        }
        ActRig.Set(first);
        yield return null;
        if (cam != null) cam.targetTexture = oldTarget;
        rt.Release(); Destroy(rt);
        // 3판 a-01: no fade from black, the room comes up out of white paper (drawn in OnGUI from titleShownAt)
        if (UseFlow3) { fadeBlack = 0f; titleShownAt = Time.unscaledTime; yield break; }
        for (float k = 0; k < 1; k += Time.deltaTime / 0.4f) { fadeBlack = 1 - k; yield return null; }
        fadeBlack = 0f;
    }

    // ---- 3판 a-01 (확정_연출_체크리스트 a-01 시안 1, 시간표 r5_A.json): white printing paper -> over 4 s the room
    // comes up like a print in the developer -> 3.6 s the title darkens last (2 s) -> 4.4 s the sub-title -> 5.0 s
    // the three menu lines. 'Start': a red cast for 0.4 s, then down to black in 1.2 s (no shutter sound).
    float titleShownAt = float.MaxValue; bool starting3;
    public bool TitleMusicOn => titleOpen && !starting3;
    float TitleT => Time.unscaledTime - titleShownAt;
    // 2026-11-30 (user: "타이틀 선택했을 때 색감도 다름"): the 시안 lays its red (#ff3020, 0.5) with CSS multiply over
    // the night's blue cast, so the room turns a dim brown-red and stays readable (menu included) until the black.
    // A half-transparent red drawn over the screen washed it flat red instead. Measured on alt1_08.0s -> 10.3s the
    // mean colour goes R x2.15, G x0.98, B x0.65 on screen: a colour-filter multiply in post, ramped like the tint.
    // The filter works before tonemapping, so its numbers were fitted on the title screen until the shown mean
    // matched those ratios (2.15/0.98/0.65 as the filter itself gave R x6, G x0.4: a flat red).
    public float TitleMenuAlpha => !UseFlow3 ? 1f : starting3 ? 1f - fadeBlack : Mathf.Clamp01((TitleT - (TitleShot3.HasValue ? 6.6f : 5.0f)) / 0.8f);   // hope: after the camera has settled (3.4~6.4 s)
    IEnumerator Start3()
    {
        starting3 = true;
        var vgo = new GameObject("StartTint");
        var vol = vgo.AddComponent<UnityEngine.Rendering.Volume>();
        vol.isGlobal = true; vol.priority = 100f; vol.weight = 0f;
        var prof = ScriptableObject.CreateInstance<UnityEngine.Rendering.VolumeProfile>();
        var ca = prof.Add<UnityEngine.Rendering.HighDefinition.ColorAdjustments>(true);
        ca.colorFilter.Override(new Color(1.25f, 1.02f, 0.84f));
        vol.sharedProfile = prof;
        // 2026-11-30 대조: in the v6 runs this volume outlived the start (weight 1, the whole night tinted and its
        // exposure/saturation pinned to 0 over every other grade). Whatever cut the coroutine short, it cannot stay now
        Destroy(vgo, 1.9f);
        for (float t = 0; t < 1; t += Time.unscaledDeltaTime / 0.4f) { if (vol == null) break; vol.weight = t; yield return null; }
        if (vol != null) vol.weight = 1f;
        for (float t = 0; t < 1; t += Time.unscaledDeltaTime / 1.2f) { fadeBlack = t; yield return null; }
        fadeBlack = 1f; startRed = 0f; starting3 = false;
        if (vgo != null) Destroy(vgo);
        titleOpen = false;
        if (titleRig != null) Destroy(titleRig);
        foreach (var n in TitleOff) SetRigLight(n, true);
        CalmStairs();
        Act0Switches();
        flow3.Begin();
    }
    float startRed;

    // ------------------------------------------------------------------ title
    // 2026-11-24 title staging (docs/작업노트/타이틀_개선_2026-11-24.md): the title is the room itself, framed through the viewfinder.
    // Each variant was drafted from a layout guide with i2i (assets/concept/title_2026-11-24), staged in Blender
    // (blender.png there) and rebuilt here with title-only lights. After an ending the title stays changed until the
    // game is closed (lastEnding is static):
    //   ""  night before anything is switched on: a cold line under the steel door, two green points, silhouettes
    //   A   the empty room in cold grey light from the open door; no 'start' (GameMenu)
    //   B   morning leaking through the covered window onto the scorched bucket with the burnt plan in it
    //   C   lights off, cold teal dawn on the desk top where his belongings were left in a row
    // the stairwell bulb (outside, no shadows) also lit the west wall orange through it, and the sink timer's green
    // flooded the developer tray in the corner of the frame
    static readonly string[] TitleOff = { "LockNook", "InUseLamp", "SafelightPilot", "Timer", "stair_bulb" };
    static bool startOnLoad;          // 'start' from a dressed title reloads a clean room first
    GameObject titleRig;

    void ShowTitle()
    {
        Act = -1;
        titleOpen = true;
        ActRig.Set("Act0_Darkness");
        SetControl(false);
        if (titleRig != null) Destroy(titleRig);
        titleRig = new GameObject("TitleLights");
        // the warm light at the lock, the red 'in use' lamp and the safelight pilot belong to playing the opening:
        // left on under the title they washed the cold night red-orange (2026-11-24 title compare)
        foreach (var n in TitleOff) SetRigLight(n, false);
        if (startOnLoad) return;
        switch (lastEnding)
        {
            case "A":
                // 2026-11-25 re-compare with after_A/read_s2: the chair sat behind the title words and the room was
                // darker than the draft. The chair in the left third, the cold light from the door brighter
                walker.PlaceAndLook(new Vector3(-0.6f, 0f, -2.4f), new Vector3(0.87f, 0.4f, -0.28f));
                TitleLight(LightType.Spot, new Vector3(-0.6f, 2.2f, -2.9f), new Color(0.73f, 0.79f, 0.85f), 4200f, new Vector3(0.1f, 0f, 0.6f), 70f, 9f, true);
                TitleLight(LightType.Point, new Vector3(0f, 2.4f, 0.5f), new Color(0.62f, 0.69f, 0.77f), 650f, null, 0f, 9f, false);
                // 2026-11-25 recompare: the draft's chair throws a long hard shadow toward the viewer. A cold top light
                // just beyond the chair (F01 at 0, -0.05), seen from the camera
                TitleLight(LightType.Spot, new Vector3(0.4f, 2.0f, 1.9f), new Color(0.78f, 0.83f, 0.9f), 3600f, new Vector3(-0.1f, 0f, -0.6f), 50f, 7f, true);   // low and behind: a long shadow (above it was lost)
                break;
            case "B":
                // aimed a little right of the bucket: it sits in the left third, clear of the title words
                walker.PlaceAndLook(new Vector3(0.1f, 0f, 0.8f), new Vector3(-0.52f, 0.25f, 2.36f));
                DressBucket();
                // 2026-11-25 recompare (after_B/read_s1): the shafts of morning light were faint since the fog was turned
                // down for the stairs (2026-11-24). This one light scatters more in what fog there is
                var sun = TitleLight(LightType.Spot, new Vector3(-2.15f, 1.95f, 0.45f), new Color(1f, 0.82f, 0.6f), 3400f, new Vector3(-0.9f, 0f, 1.9f), 42f, 6f, true);
                sun.GetComponent<UnityEngine.Rendering.HighDefinition.HDAdditionalLightData>().volumetricDimmer = 8f;
                TitleLight(LightType.Point, new Vector3(-1.0f, 0.6f, 1.6f), new Color(1f, 0.72f, 0.5f), 25f, null, 0f, 1.5f, false);
                TitleLight(LightType.Point, new Vector3(0f, 2.4f, 1.0f), new Color(0.49f, 0.56f, 0.65f), 220f, null, 0f, 8f, false);
                Show("R06_window_leak", true);
                break;
            case "C":
                LayOutBelongings();
                // the desk in the left third (the words sat on the belongings when it was centred)
                walker.PlaceAndLook(new Vector3(-0.69f, 0f, -0.46f), new Vector3(-2.32f, 0.55f, -0.72f));
                TitleLight(LightType.Spot, new Vector3(-1.0f, 2.2f, -2.4f), new Color(0.42f, 0.66f, 0.72f), 2600f, new Vector3(-1.8f, 0.78f, -1.25f), 32f, 5f, true);
                TitleLight(LightType.Point, new Vector3(-1.2f, 1.6f, -0.6f), new Color(0.42f, 0.66f, 0.72f), 90f, null, 0f, 3f, false);
                break;
            default:
                StartCoroutine(TitleShots());
                // a faint cold night fill. (The cold light under the door spreading on the floor is gone: 2026-11-24
                // v0.5 playtest found light under the door odd, and in the game it is gone too.)
                TitleLight(LightType.Point, new Vector3(0f, 2.5f, 0f), new Color(0.36f, 0.45f, 0.56f), 900f, null, 0f, 8f, false);   // brighter mid-tones, as in the draft
                break;
        }
    }

    // 2026-11-24 (user: "찰칵 찰칵 하면서 실제 사진기로 방을 찍는 느낌, 원래 타이틀에서 너무 벗어나지 않게"): on the
    // plain title the camera keeps taking pictures of the room. Each "찰칵" is the SLR's mirror blackout (the
    // finder goes black for a moment; the game's own empty shutter in act 3 C uses the same 0.08 s) and the next
    // frame is another framing of the room; between shots the hand holding the camera sways a little.
    // 2026-11-30 (user: "타이틀 뒷배경이 레퍼런스와 구도가 다름"): the a-01 시안 1 the user picked is one fixed
    // framing taken from the door side (audit 86_shot_bulb_on): the armchair low in the left third, the large-format
    // camera on its tripod just right of centre, the flat file and the sink counter on the right, the drying line
    // across the top. The old four-framing cycle (door, planning wall, enlarger, armchair) is gone; only the sway stays.
    static readonly (Vector3 feet, Vector3 look)[] TitleFrames =
    {
        (new Vector3(-0.15f, 0f, -1.3f), new Vector3(-0.15f, 0.75f, 2.6f)),   // the camera clear of the menu words, right of them
    };
    // 2026-11-30 (user: "메인 타이틀 아무 데나 보여주지 말고 게임에서 의미 있는 곳들을 보여주고, 카메라 움직이는 것도
    // 지금은 자연스럽게 안 움직임"): the one framing from the door side swayed on two sines and was put back to its
    // start every 5.5 s (a small jump each time). Now the title walks through the places of the story, one slow push-in
    // each (eased in and out, no sway), the room dipping into the dark between them like an eye closing: mother's
    // process chart and notes over the sink, the trays where the picture comes up, the enlarger, the drying line under
    // the bulb, the desk whose drawer keeps that day's camera, and the steel door. The thing sits in the right third
    // (the title words are in the middle).
    static readonly (Vector3 from, Vector3 to, Vector3 subject)[] TitleMoments =
    {
        (new Vector3(1.00f, 1.55f, 0.95f), new Vector3(1.38f, 1.47f, 0.80f), new Vector3(2.25f, 1.36f, 0.48f)),    // 엄마의 순서표와 쪽지
        (new Vector3(1.05f, 1.62f, 1.45f), new Vector3(1.32f, 1.44f, 1.22f), new Vector3(1.86f, 0.93f, 0.62f)),    // 현상 트레이와 집게
        (new Vector3(0.70f, 1.58f, -1.45f), new Vector3(1.02f, 1.50f, -1.72f), new Vector3(1.90f, 1.30f, -2.40f)), // 확대기
        (new Vector3(1.55f, 1.62f, 1.10f), new Vector3(1.25f, 1.66f, 0.80f), new Vector3(-0.30f, 1.98f, -0.60f)),  // 전구 아래 건조줄 (멀리서 낮은 각도로: 가까이 올려 보면 천장 얼룩만 찼다)
        (new Vector3(-0.55f, 1.45f, -0.20f), new Vector3(-0.90f, 1.32f, -0.55f), new Vector3(-1.93f, 0.72f, -1.30f)), // 카메라가 든 책상 서랍
        (new Vector3(0.15f, 1.50f, -1.05f), new Vector3(-0.05f, 1.45f, -1.55f), new Vector3(-0.70f, 1.20f, -2.98f)),  // 철문
    };
    // 2026-11-30 (user: "타이틀에서 보여주는 게 너무 자주 바뀌지 않으면 좋겠음"): 8.5 s -> 18 s a place, the dark between slower
    public static float TitleHold = 18f, TitleDipSec = 1.4f, TitleThird = 0.2f;
    float titleDip;
    // where to aim so `subject` sits right of the middle (TitleThird of the half-width, roughly)
    static Quaternion AimRightThird(Vector3 pos, Vector3 subject, float fovDeg, float aspect)
    {
        var d = subject - pos;
        var right = Vector3.Cross(Vector3.up, d).normalized;
        float halfW = Mathf.Tan(fovDeg * Mathf.Deg2Rad / 2f) * aspect * d.magnitude;
        return Quaternion.LookRotation(subject - right * halfW * TitleThird * 2f - pos, Vector3.up);
    }
    IEnumerator TitleShots()
    {
        titleSince = Time.unscaledTime;
        int k = 0; printAlpha = 0f;
        var cam = walker.head; var c = cam.GetComponent<Camera>();
        float t0 = Time.time; bool first = true;
        while (titleOpen && string.IsNullOrEmpty(lastEnding))
        {
            if (TitleShot3.HasValue)
            {
                var f = TitleShot3.Value; float tt = Time.time - t0;
                // it opens where the ending's last picture was taken, so that picture melts in without a double, then the
                // eye settles a little lower as the menu comes up
                float dy = (TitleShot3FromY - f.eye.y) * (1f - Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((TitleT - 3.4f) / 3f)));
                f.eye.y += dy; f.look.y += dy;
                if (TitleGrade3 != null && Mathf.Abs(TitleShot3FromY - f.eye.y + dy) > 1e-4f)
                    TitleGrade3.postExposure.Override(Flow3.BulbEv + TitleSettleEv * (1f - dy / (TitleShot3FromY - (f.eye.y - dy))));
                var drift = new Vector3(0f, Mathf.Sin(tt * 0.17f + 1f) * 0.004f, Mathf.Sin(tt * 0.21f) * 0.006f);
                // through the walker (its Update turns the body every frame): feet under the eye, the head raised or
                // lowered to the eye, then pitched at the look point
                walker.PlaceAndLook(new Vector3(f.eye.x, 0f, f.eye.z), f.look + drift);
                cam.localPosition = walker.HeadRestLocal; cam.localPosition += Vector3.up * (f.eye.y - cam.position.y);
                var dl = f.look + drift - f.eye;
                cam.localRotation = Quaternion.Euler(-Mathf.Atan2(dl.y, new Vector2(dl.x, dl.z).magnitude) * Mathf.Rad2Deg, 0f, 0f);
                if (c != null) c.fieldOfView = f.fov;
                titleDip = 0f;
                yield return null;
                continue;
            }
            if (TitleFixed3.HasValue)
            {
                // an ending's room (or the brightness preview): its one framing, breathing slowly and continuously
                var f = TitleFixed3.Value; float tt = Time.time - t0;
                var drift = new Vector3(Mathf.Sin(tt * 0.21f) * 0.012f, Mathf.Sin(tt * 0.17f + 1f) * 0.008f, 0f);
                cam.localPosition = walker.HeadRestLocal;          // the moments below move the head itself; back on the body
                walker.PlaceAndLook(f.feet, f.look + drift);
                titleDip = 0f;
                yield return null;
                continue;
            }
            var m = TitleMoments[k];
            for (float t = 0; t < TitleHold && titleOpen && !TitleFixed3.HasValue && !TitleShot3.HasValue; t += Time.deltaTime)
            {
                float e = Mathf.SmoothStep(0f, 1f, t / TitleHold);
                var p = Vector3.Lerp(m.from, m.to, e);
                // 2026-11-30 (user: "타이틀에서 카메라 약간씩 움직이는 연출 없앴어?"): the hand holding the camera comes back,
                // slow and continuous (noise on the running clock, never reset between places)
                float ht = (Time.time - t0) * 0.32f;
                var hand = new Vector3(Mathf.PerlinNoise(ht, 3.1f) - 0.5f, Mathf.PerlinNoise(7.7f, ht) - 0.5f, 0f) * 0.016f;
                var rot = AimRightThird(p, m.subject, c != null ? c.fieldOfView : 60f, c != null ? c.aspect : 16f / 9f);
                rot *= Quaternion.Euler((Mathf.PerlinNoise(ht * 0.8f, 11.3f) - 0.5f) * 0.9f, (Mathf.PerlinNoise(5.9f, ht * 0.8f) - 0.5f) * 1.1f, (Mathf.PerlinNoise(ht * 0.6f, 2.2f) - 0.5f) * 0.5f);
                cam.SetPositionAndRotation(p + rot * hand, rot);
                // the dark comes up over the last TitleDipSec and goes again over the first (not at the very first shot)
                float inA = first ? 0f : 1f - Mathf.Clamp01(t / TitleDipSec);
                float outA = Mathf.Clamp01((t - (TitleHold - TitleDipSec)) / TitleDipSec);
                titleDip = Mathf.SmoothStep(0f, 1f, Mathf.Max(inA, outA));
                yield return null;
            }
            k = (k + 1) % TitleMoments.Length; first = false;
        }
        titleDip = 0f;
        // the game takes the head back where the walking eye belongs
        cam.localPosition = walker.HeadRestLocal; cam.localRotation = walker.HeadRestLocalRot;
    }

    // a-02 시안 1: while the brightness row is under the pointer the title shows the game's first picture: the dark
    // room seen from just inside the open steel door, lit only by the stairwell
    (Vector3 feet, Vector3 look)? previewWas; bool previewOn;
    public void TitlePreviewDoor(bool on)
    {
        if (on == previewOn || !titleOpen && on) return;
        previewOn = on;
        var leaf = RoomNode("R04_door_leaf"); var seal = RoomNode("R04_door_seal");
        if (on) { previewWas = TitleFixed3; TitleFixed3 = (new Vector3(-0.2f, 0f, -0.9f), new Vector3(-0.75f, 1.2f, -3f)); }
        else TitleFixed3 = previewWas;
        if (titleRig != null) titleRig.SetActive(!on);
        SetRigLight("stair_bulb", on);
        if (leaf != null) leaf.localRotation = Quaternion.Euler(0f, on ? 80f : 0f, 0f);
        if (seal != null) seal.gameObject.SetActive(!on);
    }

    Light TitleLight(LightType type, Vector3 pos, Color c, float lumen, Vector3? aim, float angle, float range, bool shadows)
    {
        var go = new GameObject("title_light");
        go.transform.SetParent(titleRig.transform, false);
        go.transform.position = pos;
        if (aim.HasValue) go.transform.rotation = Quaternion.LookRotation(aim.Value - pos);
        var l = go.AddComponent<Light>();
        var hd = go.AddComponent<UnityEngine.Rendering.HighDefinition.HDAdditionalLightData>();
        l.type = type; l.color = c; l.range = range;
        l.lightUnit = UnityEngine.Rendering.LightUnit.Lumen;
        l.intensity = lumen;
        if (type == LightType.Spot) { l.spotAngle = angle; l.innerSpotAngle = angle * 0.45f; }
        l.shadows = shadows ? LightShadows.Soft : LightShadows.None;
        return l;
    }

    static void SetRigLight(string name, bool on)
    {
        foreach (var l in FindObjectsByType<Light>(FindObjectsInactive.Include, FindObjectsSortMode.None))
            if (l.name == name) l.enabled = on;
    }

    // ending B's trace for the title: the plan sheet lies scorched in the bucket, the fire long out
    void DressBucket()
    {
        var bucket = GameObject.Find("HOT_F17_bucket");
        var plan = FindRoom("R10_plan_today");
        if (bucket == null || plan == null) return;
        var bb = bucket.GetComponent<UseTarget>().WorldBounds();
        plan.SetPositionAndRotation(new Vector3(bb.center.x, bb.max.y - 0.05f, bb.center.z), Quaternion.Euler(80f, 20f, 0f));
        foreach (var r in plan.GetComponentsInChildren<Renderer>())
            r.material.SetColor("_BaseColor", new Color(0.12f, 0.1f, 0.08f));
    }

    // stand somewhere in front of a thing and look at it (ending shots, title)
    void LookFrom(Transform t, float dist)
    {
        if (t == null) return;
        var b = new Bounds(t.position, Vector3.zero);
        foreach (var r in t.GetComponentsInChildren<Renderer>()) if (b.size == Vector3.zero) b = r.bounds; else b.Encapsulate(r.bounds);
        var dir = new Vector3(-b.center.x, 0f, -b.center.z).normalized;   // towards the middle of the room
        var feet = new Vector3(b.center.x, 0f, b.center.z) + dir * dist;
        feet.x = Mathf.Clamp(feet.x, -1.9f, 1.9f); feet.z = Mathf.Clamp(feet.z, -2.6f, 2.6f);
        walker.PlaceAndLook(feet, b.center);
    }

    void LayOutBelongings()
    {
        var desk = FindRoom("F02_desk");
        if (desk == null) return;
        var db = new Bounds(desk.position, Vector3.zero);
        foreach (var r in desk.GetComponentsInChildren<Renderer>()) if (db.size == Vector3.zero) db = r.bounds; else db.Encapsulate(r.bounds);
        var ids = new[] { "P18_film_camera", "P26_diy_camera_kit", "D01_id_card", "P19_pill_bottle" };
        float z0 = db.min.z + 0.18f, step = (db.size.z - 0.36f) / 3f;
        // clear the front strip of the desk top first: whatever else stands there moves back
        for (int i = 0; i < ids.Length; i++)
        {
            var p = FindPickable(ids[i]);
            if (p == null) continue;
            p.SetVisible(true);
            var b = p.WorldBounds();
            var target = new Vector3(db.max.x - 0.16f, db.max.y + 0.002f, z0 + step * i);
            var d = target - new Vector3(b.center.x, b.min.y, b.center.z);
            foreach (var part in p.parts) { part.position += d; part.rotation = Quaternion.Euler(0f, part.eulerAngles.y, 0f); }
        }
    }

    public void StartGame()
    {
        // a title dressed by an ending (moved belongings, burnt plan) is not the room the game starts in: reload clean
        if (!string.IsNullOrEmpty(lastEnding) && !startOnLoad)
        {
            startOnLoad = true;
            GameState.Clear();
            UnityEngine.SceneManagement.SceneManager.LoadScene(UnityEngine.SceneManagement.SceneManager.GetActiveScene().name);
            return;
        }
        startOnLoad = false;
        if (UseFlow3) { if (!starting3) StartCoroutine(Start3()); return; }
        titleOpen = false;
        if (titleRig != null) Destroy(titleRig);
        foreach (var n in TitleOff) SetRigLight(n, true);
        CalmStairs();
        Act0Switches();
        if (UseFlow3) { flow3.Begin(); return; }           // 3판: prologue -> stairs (Intro3) -> the step table
        StartCoroutine(Intro());
    }

    // 2026-11-24 v0.5 playtest ("처음 복도에서 그림자가 깜빡거려"): the stair bulb came back at 450 lm when the game
    // started, the whole stairwell went white, and both stair lights lit the low-resolution volumetric fog, which
    // shimmers as the head moves. A night stair: a dim bulb, no fog lighting from the stairs.
    static void CalmStairs()
    {
        foreach (var n in new[] { "stair_bulb", "dawn_window_light" })
        {
            var t = FindRoom(n);
            var l = t != null ? t.GetComponent<Light>() : null;
            if (l == null) continue;
            if (n == "stair_bulb") l.intensity = Mathf.Min(l.intensity, 120f);
            var hd = l.GetComponent<UnityEngine.Rendering.HighDefinition.HDAdditionalLightData>();
            if (hd != null) hd.affectsVolumetric = false;
        }
    }

    // ------------------------------------------------------------------ intro (기획_마스터 0장)
    // From the viewfinder title: he comes down the stairs from the father's floor at night, opens the steel door,
    // steps into the darkroom and the door shuts behind him. Then the opening (lock, lamp, safelight) is his.
    // Left click skips. No voice-over (plan: 주인공 대사·독백 전면 제거); only lines set in INTRO_LINES, if any.
    public static string[] IntroLines = new string[0];
    Light introStairLight; Color introStairColor; float introStairI;

    IEnumerator ShutDoor()
    {
        var leaf = FindRoom("R04_door_leaf");
        var seal = FindRoom("R04_door_seal");
        float a0 = leaf != null ? leaf.localEulerAngles.y : 0f;
        if (a0 > 180f) a0 -= 360f;
        // 2026-11-30: the door is no longer swung nearly shut first (b-01 door_drift is gone), so it comes from wide open
        // in one pull: a little longer for the heavy leaf, faster as it comes
        float dur = Mathf.Abs(a0) > 30f ? 0.85f : 0.6f;
        for (float t = 0; t < 1; t += Time.deltaTime / dur)
        {
            if (leaf != null) leaf.localRotation = Quaternion.Euler(0f, Mathf.Lerp(a0, 0f, t * t), 0f);
            yield return null;
        }
        if (leaf != null) leaf.localRotation = Quaternion.identity;
        if (seal != null) seal.gameObject.SetActive(true);
        Sfx.Play(UseFlow3 ? "door_slam_3" : "door_slam", UseFlow3 ? 0.75f : 1f);
        if (introStairLight != null) { introStairLight.color = introStairColor; introStairLight.intensity = introStairI; }
        if (!UseFlow3) Caption("[쾅]", 1.5f);              // 3판 b-01: no caption on the slam
        shake = 0.25f;
    }
    IEnumerator Intro()
    {
        SetControl(false);
        ActRig.Set("Act0_Darkness");
        var leaf = FindRoom("R04_door_leaf");
        var seal = FindRoom("R04_door_seal");
        var stairLight = FindRoom("dawn_window_light");
        Light sl = stairLight != null ? stairLight.GetComponent<Light>() : null;
        Color slc = sl != null ? sl.color : Color.white; float sli = sl != null ? sl.intensity : 0;
        if (sl != null) { sl.color = new Color(1f, 0.78f, 0.5f); sl.intensity = 35f; }   // a weak stair bulb at night
        // the shutter closes on the title, opens on the stairs (3판: the prologue already left the screen black)
        if (fadeBlack < 1f) for (float t = 0; t < 1; t += Time.deltaTime / 0.25f) { fadeBlack = t; yield return null; }
        fadeBlack = 1;
        var keys = new[] {   // feet position, look-at (Unity coords): down the stairs, onto the landing, to the door
            (new Vector3(1.7f, 1.26f, -3.75f), new Vector3(-0.6f, 0.8f, -3.75f)),     // on the 7th step
            (new Vector3(0.45f, 0.36f, -3.75f), new Vector3(-0.6f, 1.0f, -3.2f)),     // the 2nd step
            (new Vector3(-0.6f, 0f, -3.65f), new Vector3(-0.6f, 1.05f, -3.0f)),
        };
        int k0 = UseFlow3 ? 1 : 0;                         // 3판 a-05: only the last steps of the stairs
        walker.PlaceAndLook(keys[k0].Item1, keys[k0].Item2);
        if (!UseFlow3)
        {
        // 2026-11-28 intro (흐름_재설계 5장 인트로): the date on black - the title print's date, her anniversary - then
        // her voice (A-0): what this room asks of whoever comes in. The steps the opening then asks for are hers.
        dateCard = "2026. 5. 7";
        for (float t = 0; t < 1; t += Time.deltaTime / 0.8f) { dateAlpha = t; yield return null; }
        yield return new WaitForSeconds(1.6f);
        for (float t = 0; t < 1; t += Time.deltaTime / 0.8f) { dateAlpha = 1 - t; yield return null; }
        dateAlpha = 0; dateCard = "";
        var mem = GetComponent<MemoryScene>();
        if (mem != null) yield return mem.Play("a0", false);
        yield return new WaitForSeconds(0.6f);
        Caption("[2층에서 작게 들리는 TV 소리]", 4f);
        }
        else if (!string.IsNullOrEmpty(IntroCaptions3[0])) Caption(IntroCaptions3[0], 4f);
        for (float t = 0; t < 1; t += Time.deltaTime / 0.8f) { fadeBlack = 1 - t; yield return null; }
        fadeBlack = 0;
        bool skip = false;
        Say("intro_start");
        for (int k = k0; k + 1 < keys.Length && !skip; k++)
        {
            for (float t = 0; t < 1 && !skip; t += Time.deltaTime / 2.2f)
            {
                float e = Mathf.SmoothStep(0, 1, t);
                var feet = Vector3.Lerp(keys[k].Item1, keys[k + 1].Item1, e);
                feet.y += Mathf.Abs(Mathf.Sin(t * Mathf.PI * 4f)) * 0.015f;   // steps
                walker.PlaceAndLookArc(feet, feet, keys[k].Item2, keys[k + 1].Item2, e);
                skip = PlayInput.GetMouseButtonDown(0);
                yield return null;
            }
        }
        if (!skip)
        {
            if (UseFlow3)
            {
                if (!string.IsNullOrEmpty(IntroCaptions3[1])) { Caption(IntroCaptions3[1], 1.6f); Sfx.Play("breath_out", 0.45f); }   // a breath at the door
                yield return new WaitForSeconds(2.0f);
                if (!string.IsNullOrEmpty(IntroCaptions3[2])) Caption(IntroCaptions3[2], 2.5f);
                Sfx.Play(UseFlow3 ? "door_open_heavy" : "lever_lock", UseFlow3 ? 0.55f : 0.7f);
            }
            else Caption("[무거운 철문 여는 소리]", 2.5f);
            if (seal != null) seal.gameObject.SetActive(false);
            for (float t = 0; t < 1; t += Time.deltaTime / 1.2f)
            {
                if (leaf != null) leaf.localRotation = Quaternion.Euler(0f, Mathf.Lerp(0f, 80f, Mathf.SmoothStep(0, 1, t)), 0f);
                yield return null;
            }
            // 2026-11-24 v0.5 playtest: he used to stop 0.65 m from the door looking down, the open leaf filled the
            // screen and read as a closed door ("문부터 닫자" made no sense). Stop further in at eye level so the open
            // doorway and the stair light behind it are in the frame.
            var inside = new Vector3(-0.6f, 0f, -1.65f);
            for (float t = 0; t < 1 && !skip; t += Time.deltaTime / 1.8f)
            {
                walker.PlaceAndLook(Vector3.Lerp(keys[2].Item1, inside, Mathf.SmoothStep(0, 1, t)), new Vector3(0f, 1.2f, 0.5f));
                skip = PlayInput.GetMouseButtonDown(0);
                yield return null;
            }
            // turn back to the open door: shutting it is the player's own act (plan 7장 오프닝 조작)
            for (float t = 0; t < 1 && !skip; t += Time.deltaTime / 1.0f)
            {
                walker.PlaceAndLookArc(inside, inside, new Vector3(0f, 1.2f, 0.5f), new Vector3(-0.6f, 1.4f, -3f), Mathf.SmoothStep(0, 1, t));
                yield return null;
            }
        }
        if (leaf != null) leaf.localRotation = Quaternion.Euler(0f, 80f, 0f);
        if (seal != null) seal.gameObject.SetActive(false);
        walker.PlaceAndLook(new Vector3(-0.6f, 0f, -1.65f), new Vector3(-0.6f, 1.4f, -3f));
        introStairLight = sl; introStairColor = slc; introStairI = sli;
        if (UseFlow3)                                      // 3판: no closing line, no act card; Flow3 goes on with b-01
        {
            Act = 0;
            GameState.Set("intro_done");
            SetControl(true);
            yield break;
        }
        Mutter("오늘이야.. 여기서 정하고 올라가.");
        GameState.Set("intro_done");
        StartCoroutine(EnterAct(0));
    }

    void Spawn(string id)
    {
        // opening at the steel door, looking into the dark room
        walker.PlaceAndLook(new Vector3(-0.45f, 0f, -2.45f), new Vector3(0f, 1.2f, 0f));
    }

    // pause menu 'back to title': a fresh room, the ending tendencies of this run are dropped
    public void BackToTitle()
    {
        GameState.Clear();
        UnityEngine.SceneManagement.SceneManager.LoadScene(UnityEngine.SceneManagement.SceneManager.GetActiveScene().name);
    }

    public void SetControl(bool on)
    {
        walker.enabled = on;
        insp.enabled = on;
        Cursor.lockState = on ? CursorLockMode.Locked : CursorLockMode.None;
        Cursor.visible = !on;
    }

    // ------------------------------------------------------------------ acts
    static readonly string[] Rig = { "Act0_Darkness", "Act1_Red", "Act2_Amber", "Act3a_Green", "Act3b_Bulb" };
    static readonly string[] Date = { "", "2026", "2025", "2024 — 2021", "2021. 05. 07" };

    IEnumerator EnterAct(int act)
    {
        SetControl(false);
        if (act > 0)
        {
            // latent image: the room washes out to white paper and the picture comes back
            for (float t = 0; t < 1; t += Time.deltaTime / 0.6f) { flashWhite = t; yield return null; }
            flashWhite = 1;
        }
        Act = act;
        // 3막 C turned the bulb off: he pulls the cord again as the room comes back (before act 4's first line)
        if (act == 4 && choices.TryGetValue(3, out var c3) && c3 == 'C') Caption("[다시 전구 줄을 당긴다]", 2.5f);
        ActRig.Set(Rig[act]);
        GameState.Set("act" + act);
        dateCard = Date[act];
        // 2026-11-25 recompare (opening_2026-11-24/act1): the red came up on a close, flat wall by the safelight. Under
        // the white the head turns to the room and the planning wall his first line speaks of
        if (act == 1) { var board = Centre("R10_planning_board"); if (board.HasValue) walker.PlaceAndLook(walker.transform.position, board.Value); }
        // the tongs' colours are the answer of act 2 and were lost in the amber under the sink: a small, plain light
        // there for the act (reference fix_2026-11-24/act2_tongs)
        if (act == 2) TongsLight(true);
        if (act == 3) TongsLight(false);
        if (act > 0)
        {
            yield return new WaitForSeconds(0.3f);
            for (float t = 0; t < 1; t += Time.deltaTime / 1.6f) { flashWhite = 1 - t; dateAlpha = Mathf.Min(1, t * 2); yield return null; }
            flashWhite = 0;
        }
        SetControl(true);
        yield return new WaitForSeconds(2.0f);
        for (float t = 0; t < 1; t += Time.deltaTime / 1.0f) { dateAlpha = 1 - t; yield return null; }
        dateAlpha = 0;
        if (act == 0) Caption("[환풍기 도는 소리]", 4f);
        Sfx.RoomTone(true);
    }

    void OnFlag(string f)
    {
        if (UseFlow3) return;                              // 3판: the old story's reactions stay asleep
        // only real progress restarts the hints (looking around or a wrong use is not progress)
        if (!f.StartsWith("look:") && !f.StartsWith("hint_") && f != "wrong_use" && f != "board2_early")
        {
            lastProgress = Time.time; nudgeLevel = 0;
            monoQueue.Clear();   // a line still waiting is about what was just done (round 2: a hint came after the solve)
        }
        if (!negOpen) Say(f);
        switch (f)
        {
            case "door_shut":
                StartCoroutine(ShutDoor());
                Act0Switches();
                break;
            // opening: lock the door, light the 'in use' lamp, switch on the safelight
            case "lock_on": case "lamp_on": case "safelight_on":
                // 2026-11-24 blind agent playtest (E6): each switch answers, and the lamp's red is not there before it
                if (f == "lock_on") Caption("[딸깍, 120분 타이머가 돌아간다]", 3f);
                if (f == "lamp_on") { SetLamp(true); Caption("[문 위 '사용 중' 등에 빨간 불이 켜진다]", 3f); }
                Act0Switches();
                if (Act == 0 && GameState.Has("lock_on") && GameState.Has("lamp_on") && GameState.Has("safelight_on"))
                    StartCoroutine(EnterAct(1));
                break;
            case "desk_drawer_open":
                Caption("[철컥, 서랍이 열린다]", 2.5f);
                if (Act == 1) StartCoroutine(DoorEvent());
                break;
            case "tank_opened":
                // 2026-11-25 (fix list 2): the key sat on the lid behind the tank and could hardly be aimed at; he
                // takes it as the lid comes off
                Caption("[탱크 뚜껑을 돌려 연다. 황동 열쇠가 들어 있다]", 3f);
                StartCoroutine(Later(0.4f, () => { var key = FindPickable("P04_key"); if (key != null && insp.Held == null) insp.TakeInHand(key); }));
                break;
            // 5. what each cassette says in the recorder (it used to go in without a sound)
            case "tape_1": Caption("[쾅. 유리 깨지는 소리. 거친 숨소리, 발소리가 계단을 오른다]", 5f); break;
            case "tape_2": Caption("[2층의 발소리, TV 소리, 문 닫히는 소리]", 4.5f); break;
            case "tape_3": Caption("[긴 침묵. 이따금 의자 끄는 소리와 한숨]", 4.5f); break;
            case "tape_4_broken": Caption("[테이프가 끊겨 감기지 않는다]", 3f); break;
            case "tape_5": Caption("[\"셔터는 숨 내쉴 때.\" 웃음소리, 셔터 소리]", 5f); break;
            case "chem_hint":
                Mutter("원액이네.. 계량 실린더가 있어야 덜지.");
                break;
            case "filter_amber":
                Caption("[딸깍, 호박색 필터를 끼운다]", 2.5f);
                if (Act == 1) StartCoroutine(AfterEvent(1, () => StartCoroutine(EnterAct(2))));
                break;
            case "tray3_filled": case "tray0_tongs": case "tray1_tongs": case "tray2_tongs":
            case "tray0_filled": case "tray1_filled": case "tray2_filled":
                // 3rd blind agent: after the fourth tray nothing said what came next (it stopped there)
                if (f.EndsWith("_filled") && Enumerable.Range(0, 4).All(k => GameState.Has($"tray{k}_filled"))) GameState.Set("trays_filled");
                if (Act == 2 && !GameState.Has("print_event") && TraysReady()) StartCoroutine(PrintEvent());
                break;
            case "trays_filled": Caption("[트레이가 모두 채워졌다]", 2.5f); break;
            case "bellows_searched": Caption("[주름 사이에서 작은 열쇠가 떨어진다]", 3f); break;
            case "flat_file_open": Caption("[철컥, 도면함이 열린다]", 2.5f); break;
            case "neg_pos_compared": Caption("[반전된 그림자 너머, 문고리를 잡은 채 멈춰 선 뒷모습이 보인다]", 5f); break;
            case "film_in_enlarger": Caption("[확대기 이젤에 필름 조각을 올린다. 초점이 맞지 않는다]", 3.5f); break;
            case "cassette4_spliced": Caption("[끊어진 테이프를 이어 붙인다]", 2.5f); break;
            case "board2_early": Mutter("아직 안 본 기록이 남았어."); break;
            case "board1_done":
                // 2026-11-24 퍼즐 보강: the board's answer (red rings, "7 — 같은 시간") is read before act 3 comes
                if (Act == 2) StartCoroutine(AfterEvent(2, () => StartCoroutine(Later(3.5f, () => StartCoroutine(EnterAct(3))))));
                break;
            case "bulb_on":
                ActRig.Set("Act3b_Bulb");
                Caption("[딸깍, 방 전체에 환한 백열등이 켜진다]", 3f);
                // 2026-11-25 recompare (fix_2026-11-24/act3_bulb_room): he looked up at the cord and the first sight of
                // the lit room was a white ceiling. The eyes come down to the room, level, the way he was facing
                {
                    var cam = insp.cam.transform;
                    var flat = Vector3.ProjectOnPlane(cam.forward, Vector3.up);
                    if (flat.sqrMagnitude < 0.01f) flat = walker.transform.forward;
                    var eye = cam.position;
                    StartCoroutine(Later(0.4f, () => StartCoroutine(TurnHeadTo(new Vector3(eye.x, 1.05f, eye.z) + flat.normalized * 3f, 1.3f))));
                }
                if (Act == 3) StartCoroutine(ChoiceThree());
                break;
            case "safe_dial":
                if (!GameState.Has("safe_open") && !dialOpen) StartCoroutine(OpenDial());
                break;
            case "negatives_seen":
                StartCoroutine(Negatives());
                break;
            case "door_open":
                if (Act == 4) StartCoroutine(Ending());
                break;
            case "wrong_use":   // 2026-11-24 blind agent playtest
                Mutter(WrongLines[wrongN++ % WrongLines.Length]);
                break;
            case "tongs_wrong":   // a tray takes only the tongs of its colour (process chart D-11), 2026-11-24
                Mutter("다른 약품 묻은 집게잖아.. 섞이면 얼룩져.");
                break;
            case "mirror_uncovered":
                Caption("[검은 천이 흘러내린다. 유리 중앙은 거칠게 긁혀 있다]", 4f);
                SwapMemo();
                break;
            case "candle_lit":
                // 2026-11-24 퍼즐 보강 (Q10): the number is no longer handed over. The wax shows the word, the
                // calendar (May 2021, the 7th ringed), the bottle labels (05 / 07) and the mirror memo hold the rest.
                Caption("[촛농이 녹으며 아래 글씨가 비친다. '그날']", 5f);
                break;
            case "liquid_wrong":
                Mutter("이 트레이 약이 아니야.");
                break;
            case "tongs_order":
                Mutter("순서가 틀렸어.. 순서표를 다시 보자.");
                break;
        }
        if (f.StartsWith("choice") && f.Length == 9) Choose(f[6] - '0', f[8]);
    }

    bool TraysReady() =>
        new[] { "tray0_filled", "tray1_filled", "tray2_filled", "tray3_filled", "tray0_tongs", "tray1_tongs", "tray2_tongs" }
            .All(GameState.Has);

    IEnumerator Later(float seconds, System.Action next)
    {
        yield return new WaitForSeconds(seconds);
        next();
    }

    IEnumerator AfterEvent(int ev, System.Action next)
    {
        while (openEvent == ev) yield return null;     // let a running choice finish first
        next();
    }

    // ------------------------------------------------------------------ choice events
    void OpenEvent(int n, float seconds)
    {
        openEvent = n;
        eventEnds = seconds > 0 ? Time.time + seconds : float.MaxValue;
        GameState.Set("choice" + n + "_open");
        StartCoroutine(EventLines(n));
    }

    // 2026-11-26 blind agent round 2: a choice ran out (15-20 s) before the 30 s hint, so he never said a word and
    // the moment passed as if nothing had been asked. While it is open he thinks aloud: the options, in his words.
    IEnumerator EventLines(int n)
    {
        var st = Steps.First(s => s.goal == $"choice{n}_done");
        yield return new WaitForSeconds(4f);
        if (openEvent == n) Mutter(st.lines[1]);
        yield return new WaitForSeconds(6f);
        if (openEvent == n) Mutter(st.lines[2]);
    }

    void Choose(int n, char c)
    {
        if (choices.ContainsKey(n)) return;
        choices[n] = c;
        if (openEvent == n) openEvent = 0;
        Debug.Log($"GameFlow: choice {n} = {c}");
        switch (n * 10 + (c - 'A'))
        {
            case 10: Caption("[칼끝으로 계획표의 오늘 날짜를 깊이 긋는다]", 3f); Caption("[낮은 현악기 소리가 길게 이어진다]", 4f); StopHandle(); break;
            case 11: Caption("[깨진 액자를 바닥에 조용히 바로 세운다]", 3f); Caption("[손잡이가 멈춘다]", 3f); StopHandle(); RaiseFrame(); GlowOn("P06_photo_frame_broken", new Color(1f, 0.55f, 0.48f), 40f, 8f); break;
            case 12: Caption("[거친 숨소리. 손으로 타이머 소리를 막는다]", 5f); StartCoroutine(Hide()); break;
            case 20: Caption("[치익, 백색광에 인화지가 검게 타 버린다]", 3f); StartCoroutine(BurnPrint()); break;
            case 21: Caption("[젖은 인화지에서 물방울 떨어지는 소리]", 4f); GlowOn("PRINT_surfacing", new Color(1f, 0.72f, 0.42f), 30f, 8f); break;
            case 22: Caption("[인화지가 어두운 약품 속으로 가라앉는다]", 4f); TintPrint(new Color(0.08f, 0.07f, 0.05f)); break;
            case 30: Caption("[백열등 아래로 낮고 묵직한 저음이 깔린다]", 4f); break;
            case 31: Caption("[찢어진 금 너머로 옛 가족의 모습이 벽 가득 비친다]", 4.5f); Show("PROJ_family", true); break;
            case 32: StartCoroutine(EmptyShutter()); break;
        }
        GameState.Set($"choice{n}_done");   // the other two actions stop working
        if (n == 1) StartCoroutine(PhotoUnderDoor(c));
        // 2026-11-24 human playtest: act 4 flashed in the same frame as choice 3, so its result (the cut plan, the
        // family on the wall, the empty shutter) was never seen. Four seconds to take it in first.
        if (n == 3) StartCoroutine(AfterEvent(3, () => StartCoroutine(Later(4f, () => StartCoroutine(EnterAct(4))))));
    }

    void Update()
    {
        if (openEvent > 0 && Time.time > eventEnds)
        {
            int n = openEvent;
            openEvent = 0;
            GameState.Set($"choice{n}_C");   // froze: did nothing
        }
        if (titleOpen && PlayInput.GetKeyDown(KeyCode.F5)) lastEnding = "";   // dev: undo ending A's locked title
        UpdateDial();
        captions.RemoveAll(c => c.until < Time.time);
        UpdateNudge();
        UpdateMonologue();
        UpdateObjective();
        if (shake > 0)
        {
            shake = Mathf.Max(0, shake - Time.deltaTime);
            insp.cam.transform.localPosition += Random.insideUnitSphere * 0.002f;
        }
    }

    // 2026-11-28 rework (흐름_재설계 6장, user feedback "아버지 출현 이벤트는 뭐가 뭔지 모르겠음"): it used to pass as
    // two captions and a moving handle. Now in order: steps above, steps down the stairs (heard from the door), the
    // feet's shadow under the door, three knocks, the lever alone goes down and is caught by the timer lock, his
    // "…아빠.", and only then the choice. At the end a photo comes in under the door (PhotoUnderDoor).
    static readonly Vector3 DoorOutside = new Vector3(-0.6f, 1.1f, -3.4f);
    IEnumerator DoorEvent()
    {
        yield return new WaitForSeconds(4f);
        Sfx.PlayAt("steps_above", new Vector3(-0.6f, 2.9f, -1.6f), 0.9f);
        Caption("[천장 위, 발소리]", 3f);
        yield return new WaitForSeconds(3f);
        Sfx.PlayAt("steps_stairs", new Vector3(-0.6f, 1.6f, -4.2f), 1f);
        Caption("[계단을 내려오는 발소리. 점점 가까워진다]", 3.4f);
        yield return new WaitForSeconds(2.6f);
        var handle = FindRoom("R04_door_handle");
        // the lever model turns on its own spindle; the old handle's pivot sat on the door hinge (2026-11-24)
        var lever = FindRoom("R04_handle_lever");
        if (lever != null) handle = lever;
        var rest = handle != null ? handle.localRotation : Quaternion.identity;
        // 2026-11-24 audit: the player was looking at the desk and never saw the handle move. The head turns to the
        // door (the player keeps control afterwards), and a cold line of stair light under the door flickers with
        // the shadow of feet on the other side.
        var hr = handle != null ? handle.GetComponentInChildren<Renderer>() : null;
        if (hr != null)
        {
            if (insp.Current != null) insp.ForceExit();   // reading something: look up from it
            // 2026-11-28: a little left of the handle, so the aim mark does not sit on the lever it is about to watch
            StartCoroutine(TurnHeadTo(hr.bounds.center + new Vector3(-0.3f, -0.05f, 0f), 0.9f));
        }
        var slit = new GameObject("DoorEventSlit");
        var sl = slit.AddComponent<Light>();
        slit.AddComponent<UnityEngine.Rendering.HighDefinition.HDAdditionalLightData>();
        sl.type = LightType.Spot; sl.spotAngle = 120f; sl.innerSpotAngle = 90f; sl.range = 2.2f;
        sl.color = new Color(0.62f, 0.76f, 0.86f); sl.shadows = LightShadows.None;
        var dpos = hr != null ? hr.bounds.center : new Vector3(-0.9f, 1f, -2.95f);
        slit.transform.position = new Vector3(dpos.x + 0.35f, 0.02f, -2.97f);
        slit.transform.rotation = Quaternion.LookRotation(new Vector3(0f, -0.05f, 1f));
        // 2026-11-25 recompare (fix_2026-11-24/act1_door_event): from the desk the door was a dark shape; the moving
        // lever takes a little of the room's red
        GameObject glint = null;
        if (hr != null)
        {
            glint = new GameObject("DoorEventGlint");
            var gl = glint.AddComponent<Light>();
            var ghd = glint.AddComponent<UnityEngine.Rendering.HighDefinition.HDAdditionalLightData>();
            gl.type = LightType.Point; gl.color = new Color(1f, 0.25f, 0.2f); gl.range = 0.7f; gl.shadows = LightShadows.None;
            gl.lightUnit = UnityEngine.Rendering.LightUnit.Lumen; gl.intensity = 30f; ghd.affectsVolumetric = false;
            var inward = new Vector3(-hr.bounds.center.x, 0, -hr.bounds.center.z).normalized;
            glint.transform.position = hr.bounds.center + inward * 0.3f + Vector3.up * 0.1f;
        }
        // he stands at the door: the feet's shadow in the stair light under it
        for (float t = 0; t < 1.2f; t += Time.deltaTime) { sl.intensity = 70f * (0.55f + 0.45f * Mathf.PerlinNoise(Time.time * 2.3f, 0.7f)); yield return null; }
        Sfx.PlayAt("knock", DoorOutside, 1f);
        Caption("[똑, 똑, 똑]", 2f);
        for (float t = 0; t < 1.9f; t += Time.deltaTime) { sl.intensity = 70f * (0.55f + 0.45f * Mathf.PerlinNoise(Time.time * 2.3f, 0.7f)); yield return null; }
        // the lever alone goes down and is caught by the timer lock (user feedback 3: the whole handle used to turn)
        yield return PressLever(handle, lever != null, rest);
        Caption("[타이머 잠금에 걸려 덜컥 막힌다]", 2.5f);
        yield return new WaitForSeconds(1.0f);
        Mutter("…아빠.");
        yield return new WaitForSeconds(2.2f);
        Mutter("잠가 둬서 다행이야.. 뭐라도 해야 해.");
        OpenEvent(1, 20f);
        // 2026-11-25 (fix list 1): in both agent runs the event passed as a cut scene. The three things that can be
        // done now take a soft light while it lasts (the knife and today's plan, the broken frame, the curtain)
        foreach (var id in new[] { "TOOL_knife", "R10_plan_today", "P06_photo_frame_broken", "R07_curtain_fold_3" })
            GlowOn(id, new Color(1f, 0.6f, 0.45f), 22f, 18f);
        float nextTry = Time.time + 5f;
        while (openEvent == 1)
        {
            // now and then he tries the lever again
            if (Time.time > nextTry) { nextTry = Time.time + 6f; StartCoroutine(PressLever(handle, lever != null, rest)); }
            sl.intensity = 70f * (0.55f + 0.45f * Mathf.PerlinNoise(Time.time * 2.3f, 0.7f));   // feet moving outside (2026-11-25: 30 was lost at a distance)
            vignette = Mathf.MoveTowards(vignette, 0.35f, Time.deltaTime);
            yield return null;
        }
        Destroy(slit);
        if (glint != null) Destroy(glint);
        if (handle != null) handle.localRotation = rest;
        if (!choices.TryGetValue(1, out var c) || c != 'C') vignette = 0;
    }

    void StopHandle() { }

    // the lever goes down, catches on the timer lock with a clunk, and comes back up
    IEnumerator PressLever(Transform handle, bool isLever, Quaternion rest)
    {
        if (handle == null) yield break;
        Sfx.PlayAt("lever_lock", DoorOutside + new Vector3(0f, 0f, 0.5f), 1f);
        var axis = isLever ? new Vector3(0, 0, -1) : new Vector3(0, 0, 1);
        for (float t = 0; t < 1; t += Time.deltaTime / 0.4f) { handle.localRotation = rest * Quaternion.Euler(axis * 32f * Mathf.SmoothStep(0, 1, t)); yield return null; }
        shake = 0.12f;
        for (float t = 0; t < 1; t += Time.deltaTime / 0.15f) { handle.localRotation = rest * Quaternion.Euler(axis * (32f - 4f * Mathf.Sin(t * Mathf.PI))); yield return null; }
        yield return new WaitForSeconds(0.5f);
        for (float t = 0; t < 1; t += Time.deltaTime / 0.5f) { handle.localRotation = rest * Quaternion.Euler(axis * 32f * (1 - Mathf.SmoothStep(0, 1, t))); yield return null; }
        handle.localRotation = rest;
    }

    // the end of the event, whatever was chosen: the photo the father took from the frame on the B-1 night (the
    // mother in front of her studio) is pushed in under the door; then his steps go. No words: why he gives it back
    // is never said (기획 원칙). Looking at it brings his two lines and the A-2 memory (MemoryScene).
    IEnumerator PhotoUnderDoor(char c)
    {
        // B lights the raised frame for 8 s: the photo comes after it, or the frame's glow hid it (1st in-game run)
        yield return new WaitForSeconds(c == 'A' ? 4f : c == 'B' ? 7f : 2.5f);
        for (float t = 0; t < 15f && !walker.enabled && insp.Current == null; t += Time.deltaTime) yield return null;   // back out from behind the curtain
        // named like the room's own clickables (HOT_<id> holding the Hotspot, the mesh under Room): the audit finds it
        // and GlowOn (FindRoom) lights it (1st run: neither did)
        var go = new GameObject("HOT_PHOTO_mother");
        var roomRoot = GameObject.Find("Room");
        if (roomRoot != null) go.transform.SetParent(roomRoot.transform, true);
        var hs = go.AddComponent<Hotspot>();
        hs.id = "PHOTO_mother"; hs.label = "문 밑으로 들어온 사진";
        var q = GameObject.CreatePrimitive(PrimitiveType.Quad);
        q.name = "PHOTO_mother"; q.layer = LayerMask.NameToLayer("Hotspot");
        q.transform.SetParent(go.transform, false);
        Destroy(q.GetComponent<Collider>());
        q.AddComponent<MeshCollider>();
        q.AddComponent<HotspotPart>().owner = hs;
        q.GetComponent<MeshRenderer>().sharedMaterial = Resources.Load<Material>("Memory/photo_mother");
        q.transform.localScale = new Vector3(0.15f, 0.1f, 1f);
        q.transform.localRotation = Quaternion.Euler(90f, 180f, 0f);   // face up, the picture upright seen from the room
        var from = new Vector3(-0.55f, 0.004f, -3.12f); var to = new Vector3(-0.5f, 0.004f, -2.72f);
        go.transform.position = from;
        go.transform.rotation = Quaternion.Euler(0f, 8f, 0f);
        Sfx.PlayAt("paper_slide", new Vector3(-0.55f, 0.1f, -3.0f), 1f);
        Caption("[문 밑으로 종이가 밀려 들어오는 소리]", 2.5f);
        if (walker.enabled) StartCoroutine(TurnHeadTo(to, 0.8f));
        for (float t = 0; t < 1; t += Time.deltaTime / 1.1f) { go.transform.position = Vector3.Lerp(from, to, 1 - (1 - t) * (1 - t)); yield return null; }
        go.transform.position = to;
        hs.inspectPosition = to + new Vector3(0f, 0.42f, 0.16f);
        hs.inspectLookAt = to;
        hs.inspectFov = 38f;
        hs.bounds = q.GetComponent<Renderer>().bounds;
        GlowOn("PHOTO_mother", new Color(1f, 0.86f, 0.7f), 45f, 6f);
        GameState.Set("photo_returned");
        yield return new WaitForSeconds(1.6f);
        Sfx.PlayAt("steps_away", new Vector3(-0.6f, 1.6f, -4.2f), 0.9f);
        Caption(c == 'A' ? "[한참 머물던 발소리가 계단을 올라간다]" : "[계단을 올라가는 발소리]", 3f);
    }

    // 2026-11-24 human playtest (H10): the raised frame and the hung print were right but read as dark shapes in the
    // act's dim light. A small soft light comes up on the result for a few seconds, from the room side.
    public void GlowOn(string id, Color c, float lumen, float seconds)
    {
        var t = FindRoom(id);
        var r = t != null ? t.GetComponentInChildren<Renderer>() : null;
        if (r != null) StartCoroutine(Glow(r.bounds.center, c, lumen, seconds));
    }

    IEnumerator Glow(Vector3 at, Color c, float lumen, float seconds)
    {
        var go = new GameObject("ChoiceGlow");
        var dir = new Vector3(-at.x, 0f, -at.z).normalized;            // toward the middle of the room
        go.transform.position = at + dir * 0.35f + Vector3.up * 0.25f;
        var l = go.AddComponent<Light>();
        var hd = go.AddComponent<UnityEngine.Rendering.HighDefinition.HDAdditionalLightData>();
        l.type = LightType.Point; l.color = c; l.range = 1.0f; l.shadows = LightShadows.None;
        l.lightUnit = UnityEngine.Rendering.LightUnit.Lumen;
        hd.affectsVolumetric = false;
        for (float t = 0; t < 1; t += Time.deltaTime / 0.6f) { l.intensity = lumen * t; yield return null; }
        yield return new WaitForSeconds(seconds);
        for (float t = 0; t < 1; t += Time.deltaTime / 1.5f) { l.intensity = lumen * (1 - t); yield return null; }
        Destroy(go);
    }

    void RaiseFrame()
    {
        var f = FindRoom("P06_photo_frame_broken");
        // 2026-11-24 audit: the frame lies flat at x=-90, so the old -80 only tilted it 10 deg and it still read as lying
        // down. Now it stands on its bottom edge, leaning back a little, photo toward the room (+z).
        if (f == null) return;
        var r = f.GetComponentInChildren<Renderer>();
        float h = r != null ? Mathf.Max(r.bounds.size.x, r.bounds.size.z) * 0.88f : 0.36f;   // its height once upright
        float y0 = r != null ? r.bounds.min.y : f.position.y;
        f.rotation = Quaternion.Euler(-12f, f.eulerAngles.y, 0);
        f.position = new Vector3(f.position.x, y0 + h * 0.5f * Mathf.Cos(12f * Mathf.Deg2Rad) + 0.005f, f.position.z);
    }

    // 1막 C: he slips behind the blackout curtain and watches the door through the gap (2026-11-23 audit: the old
    // version only darkened the screen where he stood)
    IEnumerator Hide()
    {
        var curtain = FindRoom("R07_curtain_fold_3");
        if (curtain != null)
        {
            SetControl(false);
            walker.enabled = false;
            var cam = insp.cam.transform;
            var b = curtain.GetComponentInChildren<Renderer>().bounds;
            var door = FindRoom("R04_door_handle");
            var hr = door != null ? door.GetComponentInChildren<Renderer>() : null;   // the handle's pivot is not on the handle
            var look = hr != null ? hr.bounds.center : new Vector3(-0.6f, 1.05f, -3f);
            var p0 = cam.position; var r0 = cam.rotation;
            // pressed against the curtain, peeking past its edge at the door (inside the folds was pitch black)
            var cb = b;
            foreach (var t2 in curtain.parent.GetComponentsInChildren<Renderer>())
                if (t2.name.StartsWith("R07_curtain_fold") || t2.transform.parent.name.StartsWith("R07_curtain_fold")) cb.Encapsulate(t2.bounds);
            var p1 = new Vector3(cb.max.x - 0.08f, 1.42f, cb.max.z + 0.16f);
            var r1 = Quaternion.LookRotation(look - p1);
            for (float t = 0; t < 1; t += Time.deltaTime / 0.5f)
            {
                cam.SetPositionAndRotation(Vector3.Lerp(p0, p1, Mathf.SmoothStep(0, 1, t)), Quaternion.Slerp(r0, r1, Mathf.SmoothStep(0, 1, t)));
                vignette = Mathf.Lerp(0.2f, 0.42f, t);
                yield return null;
            }
            yield return new WaitForSeconds(6f);
            for (float t = 0; t < 1; t += Time.deltaTime / 0.6f)
            {
                cam.SetPositionAndRotation(Vector3.Lerp(p1, p0, Mathf.SmoothStep(0, 1, t)), Quaternion.Slerp(r1, r0, Mathf.SmoothStep(0, 1, t)));
                vignette = Mathf.Lerp(0.42f, 0f, t);
                yield return null;
            }
            cam.localPosition = new Vector3(0f, cam.localPosition.y, 0f);
            vignette = 0;
            walker.SyncLookFromHead();
            SetControl(true);
            yield break;
        }
        for (float t = 0; t < 1; t += Time.deltaTime / 0.5f) { vignette = Mathf.Lerp(0.35f, 0.8f, t); yield return null; }
        yield return new WaitForSeconds(5f);
        for (float t = 0; t < 1; t += Time.deltaTime / 2f) { vignette = Mathf.Lerp(0.8f, 0f, t); yield return null; }
        vignette = 0;
    }

    IEnumerator PrintEvent()
    {
        GameState.Set("print_event");
        Show("PRINT_surfacing", true);
        // the print floats just under the developer surface (it lay on the tray floor, hidden by the liquid)
        var trayHot = GameObject.Find("HOT_P07_dev_tray_0");
        var liquid = trayHot != null ? trayHot.transform.Find("Liquid") : null;
        var pr = FindPickable("PRINT_surfacing");
        if (liquid != null && pr != null)
            foreach (var part in pr.parts) part.position = new Vector3(part.position.x, liquid.position.y + 0.003f, part.position.z);
        Caption("[트레이 속에서 잘려 나간 프레임 바깥의 상이 떠오른다]", 4.5f);
        // 2026-11-24 audit: the key moment of act 2 happened wherever the player happened to look (the shot showed
        // the whole sink from afar). Lean over the developer tray, close, while the image comes up.
        LookFrom(trayHot != null ? trayHot.transform : null, 0.7f);
        OpenEvent(2, 15f);
        var print = FindRoom("PRINT_surfacing");
        var r = print != null ? print.GetComponentInChildren<Renderer>() : null;
        for (float t = 0; t < 15f && openEvent == 2; t += Time.deltaTime)
        {
            if (r != null && !choices.ContainsKey(2)) r.material.SetColor("_BaseColor", Color.Lerp(new Color(0.9f, 0.88f, 0.84f), Color.white, t / 15f));
            if (r != null && !choices.ContainsKey(2)) r.material.SetFloat("_Reveal", t / 15f);
            yield return null;
        }
    }

    // 2막 A: he holds the print under the light box glare: it fogs and goes black in front of him
    IEnumerator BurnPrint()
    {
        var p = FindRoom("PRINT_surfacing");
        if (p == null) yield break;
        var r = p.GetComponentInChildren<Renderer>();
        LookFrom(GameObject.Find("HOT_P07_dev_tray_0")?.transform, 0.9f);
        var m = r.material;
        var c0 = m.GetColor("_BaseColor");
        for (float t = 0; t < 1; t += Time.deltaTime / 2.5f)
        {
            m.SetColor("_BaseColor", Color.Lerp(c0, new Color(0.03f, 0.025f, 0.02f), Mathf.SmoothStep(0, 1, t)));
            yield return null;
        }
    }

    // 3막 C: the empty shutter at the scratched mirror, then the bulb goes off again
    IEnumerator EmptyShutter()
    {
        Caption("[철컥, 빈 셔터 소리]", 2f);
        for (float t = 0; t < 1; t += Time.deltaTime / 0.08f) { fadeBlack = 1; yield return null; }   // the shutter blinks shut
        fadeBlack = 0;
        yield return new WaitForSeconds(1.2f);
        // he pulls the cord: back to the green dark for the beat before act 4. Act 4 itself is lit by the bulb again
        // (EnterAct, with its own caption), so the light changes once each way (2026-11-24: the old version switched
        // to green after act 4 had started and back 4.5 s later, two identical clicks that read as nothing)
        if (Act < 4) { Caption("[딸깍, 전구가 꺼진다]", 1.5f); ActRig.Set("Act3a_Green"); }
    }

    Vector3? Centre(string id)
    {
        var t = FindRoom(id);
        var rs = t != null ? t.GetComponentsInChildren<Renderer>() : null;
        if (rs == null || rs.Length == 0) return null;
        var b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds);
        return b.center;
    }

    GameObject tongsLight;
    void TongsLight(bool on)
    {
        if (!on) { if (tongsLight != null) Destroy(tongsLight); tongsLight = null; return; }
        if (tongsLight != null) return;
        var c = Centre("P10_tongs_1") ?? Centre("P10_tongs_0");
        if (!c.HasValue) return;
        tongsLight = new GameObject("TongsLight");
        var l = tongsLight.AddComponent<Light>();
        var hd = tongsLight.AddComponent<UnityEngine.Rendering.HighDefinition.HDAdditionalLightData>();
        l.type = LightType.Point; l.color = new Color(1f, 0.97f, 0.94f); l.range = 1.2f; l.shadows = LightShadows.None;
        l.lightUnit = UnityEngine.Rendering.LightUnit.Lumen; l.intensity = 20f; hd.affectsVolumetric = false;   // more light only washed the grips to pastel; the grips themselves are deeper now (P10_tongs_tip_*.mat, recompare 2-5)
        var inward = new Vector3(-c.Value.x, 0, -c.Value.z).normalized;
        tongsLight.transform.position = c.Value + inward * 0.55f + Vector3.up * 0.3f;
    }

    // smooth head turn toward a point, used when something happens out of view (door handle)
    // 2026-11-30 (user: camera moves "딱딱딱"): the look point was slid along a straight line at 2 m, so the head turned
    // unevenly (fast in the middle, a jerk when the target was near), and two turns at once fought each other. Now the
    // direction itself is turned at an even angular pace with soft ends, and a new turn replaces the old one.
    int turnGen;
    IEnumerator TurnHeadTo(Vector3 target, float seconds)
    {
        int gen = ++turnGen;
        var cam = insp.cam.transform;
        Vector3 eye = cam.position, d0 = cam.forward, d1 = (target - eye).normalized;
        seconds = Mathf.Max(seconds, Mathf.Lerp(0.7f, 1.4f, Vector3.Angle(d0, d1) / 120f));
        for (float t = 0; t < 1; t += Time.deltaTime / seconds)
        {
            if (gen != turnGen) yield break;
            float e = t * t * t * (t * (t * 6f - 15f) + 10f);
            walker.PlaceAndLook(walker.transform.position, eye + Vector3.Slerp(d0, d1, e) * 2f);
            yield return null;
        }
        if (gen == turnGen) walker.PlaceAndLook(walker.transform.position, target);
    }

    void TintPrint(Color c)
    {
        var p = FindRoom("PRINT_surfacing");
        if (p == null) return;
        foreach (var r in p.GetComponentsInChildren<Renderer>()) r.material.SetColor("_BaseColor", c);
    }

    IEnumerator ChoiceThree()
    {
        yield return new WaitForSeconds(1.5f);
        Caption("[책상 위에 찢긴 필름 조각과 녹음기가 놓여 있다]", 4.5f);
        OpenEvent(3, 0f);   // no timer: the player decides
    }

    // ------------------------------------------------------------------ act 4: safe, negatives
    // 2026-11-24 human playtest: the click on the safe started the dial at once and took control away, so the
    // inspect view never came and the panel floated over whatever the player happened to see. Now the view glides
    // to the safe first and the dial sits beside it; digits by mouse or number keys, right click / Esc to stop.
    IEnumerator OpenDial()
    {
        yield return null;                                       // InspectController.Click starts the glide after the use
        for (float t = 0; t < 1.5f && (insp.Busy || insp.Current == null); t += Time.deltaTime) yield return null;
        if (GameState.Has("safe_open")) yield break;
        dialOpen = true; dialInput = ""; dialShake = 0f;
        insp.LookFrozen = true;
        Cursor.lockState = CursorLockMode.None; Cursor.visible = true;
    }

    void CloseDial()
    {
        dialOpen = false;
        insp.LookFrozen = false;
        if (insp.enabled) { Cursor.lockState = CursorLockMode.Locked; Cursor.visible = false; }
    }

    void DialDigit(int d)
    {
        if (!dialOpen || dialInput.Length >= 4) return;
        dialInput += d;
        dialTarget = -d * 36f;                                  // the dial turns that number to the top mark
        Caption("[딸깍]", 0.6f);
        if (dialInput.Length == 4) TryDial();
    }

    void UpdateDial()
    {
        if (!dialOpen) return;
        if (insp.Current == null && !insp.Busy) { CloseDial(); return; }   // he looked away (right click)
        for (int d = 0; d < 10; d++)
            if (PlayInput.GetKeyDown(KeyCode.Alpha0 + d) || PlayInput.GetKeyDown(KeyCode.Keypad0 + d)) DialDigit(d);
        if (PlayInput.GetKeyDown(KeyCode.Backspace) && dialInput.Length > 0) dialInput = dialInput.Substring(0, dialInput.Length - 1);
        if (dialShake > 0) dialShake = Mathf.Max(0, dialShake - Time.deltaTime);
        dialAngle = Mathf.MoveTowardsAngle(dialAngle, dialTarget, Time.deltaTime * 540f);
    }
    float dialAngle, dialTarget;
    Texture2D dialArt, dialDisc;

    void TryDial()
    {
        if (!dialOpen) return;   // only while the dial is up (the audit could type into a closed dial)
        if (dialInput == "0507")
        {
            CloseDial();
            GameState.Set("safe_open");
            Caption("[철컥, 금고 문이 열린다]", 3f);
            var neg = FindPickable("NEG_three_frames");
            if (neg != null) neg.SetVisible(true);
            StartCoroutine(LeaveSoon(1.6f));                   // he sees the strip on the safe, then steps back
        }
        else
        {
            Caption("[다이얼이 헛돈다]", 1.5f); dialInput = ""; dialShake = 0.4f;
            if (++dialFails == 2) GameState.Raise("hint_safe");
        }
    }

    int dialFails;
    int wrongN;
    static readonly string[] WrongLines = { "여기 쓰는 게 아닌데.", "아무 반응이 없네.", "이건 안 맞아." };

    // the pencil memo on the mirror frame used to end in the number itself (05 · 07); it points at the day now
    // script v2 (2026-11-25): the process chart (④ 수세: 물만 붓고 집게 사용 금지) and the third-person note
    // (new wording) are baked into room_layout.glb, so the new prints replace them at run time
    static void SwapDocs()
    {
        if (UseFlow3) return;      // 3판: T04 is on the board already
        // 2026-11-28: the pen-hand versions (assets/concept/polish_textures.py; the old ones lost their yellow and pale words under amber)
        foreach (var (id, res) in new[] { ("D11_process_chart", "Polish/docs/D-11_process_chart"), ("D15_third_person_note", "Polish/docs/D-15_third_person_note") })
        {
            var t = Resources.Load<Texture2D>(res); var o = FindRoom(id);
            if (t == null || o == null) continue;
            foreach (var r in o.GetComponentsInChildren<Renderer>(true))
                foreach (var n in new[] { "_BaseColorMap", "baseColorTexture", "_MainTex" })
                    if (r.material.HasProperty(n)) r.material.SetTexture(n, t);
        }
    }

    // script v2 (2026-11-25): the broken bottle and the apron on the floor by the door get name tags and can be
    // looked at. Added at run time like the other v2 changes (the scene's hotspots come from nav_data via SetupFreeWalk)
    // 2026-11-26 blind agent: labels with notes in brackets read like developer memos ("안락의자(담요 아래 쪽지)"), and
    // that note could not be read in the armchair's wide close-up
    static void TidyLabels()
    {
        var names = new System.Collections.Generic.Dictionary<string, string> {
            { "F07_armchair", "안락의자" }, { "F14_safelight", "안전등" }, { "F11_large_format_camera", "대형 카메라" },
            { "P02_cassette_3", "카세트 ④ 상담실" }, { "P23_safelight_filters", "호박색 필터" } };
        foreach (var h in FindObjectsByType<Hotspot>(FindObjectsInactive.Include, FindObjectsSortMode.None))
        {
            if (names.TryGetValue(h.id, out var n)) h.label = n;
            var pk = h.GetComponent<Pickable>(); if (pk != null && names.TryGetValue(h.id, out n)) pk.label = n;
            if (h.id == "F07_armchair")
            {
                var note = FindRoom("D15_third_person_note");
                if (note != null)
                {
                    // 2026-11-26 blind agent round 2: the note read mirrored (its x scale was -0.1) and sideways.
                    // Un-mirror it and look from the side its lines run along, with cassette ④ in the same frame.
                    var ls = note.transform.localScale;
                    note.transform.localScale = new Vector3(Mathf.Abs(ls.x), ls.y, ls.z);
                    var c = note.GetComponentInChildren<Renderer>().bounds.center + new Vector3(-0.015f, 0f, -0.07f);
                    h.inspectLookAt = c; h.inspectPosition = c + new Vector3(0f, 0.42f, 0.2f); h.inspectFov = 40f;
                }
            }
        }
    }

    static void AddFloorLooks()
    {
        foreach (var (id, label) in new[] { ("C08_broken_bottle", "깨진 술병"), ("C09_apron", "구겨진 앞치마") })
        {
            var o = FindRoom(id);
            if (o == null || o.GetComponentInChildren<HotspotPart>(true) != null) continue;
            var rs = o.GetComponentsInChildren<Renderer>(true);
            if (rs.Length == 0) continue;
            var b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds);
            var go = new GameObject("HOT_" + id);
            go.transform.position = b.center;
            var hs = go.AddComponent<Hotspot>();
            hs.id = id; hs.label = label; hs.bounds = b; hs.hasInspect = true;
            hs.inspectLookAt = b.center;
            hs.inspectPosition = b.center + new Vector3(0f, 0.75f, 0.38f);
            hs.inspectFov = Mathf.Max(b.size.x, b.size.z) > 0.4f ? 50f : 39.8f;
            foreach (var mf in o.GetComponentsInChildren<MeshFilter>(true))
            {
                if (mf.GetComponent<Collider>() == null) mf.gameObject.AddComponent<MeshCollider>().sharedMesh = mf.sharedMesh;
                mf.gameObject.layer = 8;
                mf.gameObject.AddComponent<HotspotPart>().owner = hs;
            }
        }
    }

    static void SwapMemo()
    {
        var t = Resources.Load<Texture2D>("Story/puzzle/mirror_memo");
        var memo = FindRoom("D05_mirror_memo");
        if (t == null || memo == null) return;
        foreach (var r in memo.GetComponentsInChildren<Renderer>(true))
        {
            r.material.SetTexture("_BaseColorMap", t);
            if (r.material.HasProperty("_MainTex")) r.material.SetTexture("_MainTex", t);
        }
    }

    IEnumerator LeaveSoon(float s)
    {
        yield return new WaitForSeconds(s);
        if (insp.Current != null) insp.Leave();
    }

    IEnumerator Negatives()
    {
        negOpen = true;
        negPhase = 0;
        captions.Clear();
        SetControl(false);
        // 2026-11-24 human playtest: 9.5 s without control felt long; 6.7 s now
        // A-6: frame 1, the mother's voice only - her last words in the game (same voice as cassette ⑤)
        var memA6 = GetComponent<MemoryScene>();
        if (memA6 != null) StartCoroutine(memA6.Play("a6", false));
        yield return new WaitForSeconds(2.2f);   // the uncut strip as a negative on the light box
        for (float t = 0; t < 1; t += Time.deltaTime / 2.0f) { negPhase = t; yield return null; }   // reads as positive
        negPhase = 1;
        yield return new WaitForSeconds(3.0f);   // the scratch between frame 1 and 2, three seconds of silence (script v2 2026-11-25)
        negOpen = false;
        SetControl(true);
        ActRig.Set("Act4_Dawn");                 // the timer lock releases, dawn through the ajar door
        GameState.Set("dawn");
        Caption("[딸깍, 120분 타이머가 다 되어 잠금이 풀린다]", 4f);
    }

    // ------------------------------------------------------------------ endings
    char Tendency()
    {
        var count = new Dictionary<char, int> { ['A'] = 0, ['B'] = 0, ['C'] = 0 };
        foreach (var c in choices.Values) count[c]++;
        int best = count.Values.Max();
        // tie: the latest choice among the tied ones decides
        for (int n = 3; n >= 1; n--)
            if (choices.TryGetValue(n, out var c) && count[c] == best) return c;
        return 'C';
    }

    IEnumerator Ending()
    {
        Act = 5;
        insp.ForceExit();
        SetControl(false);
        var e = Tendency();
        lastEnding = e.ToString();
        if (e == 'A')
        {
            // he leaves the plan on the wall and goes up the stairs; the door swings shut behind the viewer
            LookFrom(FindRoom("R04_door_leaf"), 1.4f);
            Caption("[계단 올라가는 발소리]", 4f);
            yield return new WaitForSeconds(3.5f);
        }
        if (e == 'B')
        {
            // the plan sheet goes into the scorched bucket and burns (plan 5장 엔딩 B)
            var bucket = GameObject.Find("HOT_F17_bucket");
            var plan = FindRoom("R10_plan_today");
            if (bucket != null && plan != null)
            {
                var bb = bucket.GetComponent<UseTarget>().WorldBounds();
                plan.SetPositionAndRotation(new Vector3(bb.center.x, bb.max.y - 0.06f, bb.center.z), Quaternion.Euler(80f, 20f, 0f));
                bucket.GetComponent<UseTarget>().AddFire();
                LookFrom(bucket.transform, 1.2f);
            }
            Caption("[종이가 오그라들며 타는 소리]", 4f);
            yield return new WaitForSeconds(4.5f);
        }
        if (e == 'C')
        {
            // camera, pinhole camera, ID card and pill bottle laid out squarely on the desk
            // 2026-11-24 human playtest: all four appeared at once and the scene cut away after 4.5 s. They are
            // put down one at a time now, with a beat on the finished row.
            LayOutBelongings();
            LookFrom(FindRoom("F02_desk"), 1.3f);
            var row = new[] { "P18_film_camera", "P26_diy_camera_kit", "D01_id_card", "P19_pill_bottle" }
                .Select(FindPickable).Where(x => x != null).ToList();
            foreach (var x in row) x.SetVisible(false);
            yield return new WaitForSeconds(1.0f);
            foreach (var x in row) { x.SetVisible(true); Caption("[탁]", 0.8f); yield return new WaitForSeconds(1.3f); }
            yield return new WaitForSeconds(2.5f);
        }
        for (float t = 0; t < 1; t += Time.deltaTime / 1.5f) { fadeBlack = t; yield return null; }
        fadeBlack = 1;
        endingTex = Resources.Load<Texture2D>(e == 'A' ? "Story/ending_A_news" : e == 'B' ? "Story/ending_B_knock" : "Story/ending_C_dawn");
        for (float t = 0; t < 1; t += Time.deltaTime / 1.5f) { endingAlpha = t; yield return null; }
        endingAlpha = 1;
        if (e == 'B') { yield return new WaitForSeconds(2f); endingText = "[똑, 똑]"; yield return new WaitForSeconds(1.5f); endingText = ""; yield return new WaitForSeconds(2.5f); }
        if (e == 'A') yield return new WaitForSeconds(5f);
        if (e == 'C')
        {
            yield return new WaitForSeconds(2f);
            for (float t = 0; t < 1; t += Time.deltaTime / 3f) { viewfinderClose = t; yield return null; }   // the frame closes
            viewfinderClose = 1;
            yield return new WaitForSeconds(1f);
        }
        endingAlpha = 0; endingTex = null;
        // back to the title in a fresh room (every carried item, flag and light back to the start)
        GameState.Clear();
        UnityEngine.SceneManagement.SceneManager.LoadScene(UnityEngine.SceneManagement.SceneManager.GetActiveScene().buildIndex >= 0
            ? UnityEngine.SceneManagement.SceneManager.GetActiveScene().name : "Darkroom");
    }

    // ------------------------------------------------------------------ stand-in objects (see docs/기획/구현_보충안.md)
    void BuildStandIns()
    {
        // stand-in objects are created by the editor setup (SetupFreeWalk); here only what shows up later is hidden
        Show("D05_mirror_memo", false);   // revealed when the mirror cloth comes off (act 4)
        Show("PROJ_family", false);       // the wall projection of choice 3 B
        Show("MIRROR_bare", false);       // the scratched mirror under the cloth (act 4)
    }

    void SetLamp(bool on)
    {
        var lamp = FindRoom("F15_in_use_lamp");
        if (lamp == null) return;
        var l = lamp.GetComponentInChildren<Light>();
        if (l == null)
        {
            var go = new GameObject("lamp_light");
            go.transform.SetParent(lamp, false);
            var b = new Bounds(lamp.position, Vector3.zero);
            foreach (var r in lamp.GetComponentsInChildren<Renderer>()) b.Encapsulate(r.bounds);
            go.transform.position = b.center + Vector3.forward * 0.15f;
            l = go.AddComponent<Light>();
            go.AddComponent<UnityEngine.Rendering.HighDefinition.HDAdditionalLightData>();
            l.type = LightType.Point;
            l.color = new Color(1f, 0.16f, 0.1f);
            l.range = 1.6f;
            l.intensity = 4f;   // was 40: drowned the green of act 3 in red (2026-11-23 audit)
        }
        l.enabled = on;
        // the lettering glows while the lamp is on; off, it still reads as dull printed letters (2026-11-24 playtest:
        // a blank red box over the door said nothing about what it was)
        var text = lamp.Find("F15_in_use_text");
        if (text != null)
        {
            var r = text.GetComponent<Renderer>();
            r.enabled = true;
            var mpb = new MaterialPropertyBlock();
            r.GetPropertyBlock(mpb);
            if (on) mpb.Clear(); else mpb.SetColor("_UnlitColor", new Color(0.13f, 0.11f, 0.1f, 0.9f));
            r.SetPropertyBlock(mpb);
        }
    }

    static Transform FindRoom(string name)
    {
        var room = GameObject.Find("Room");
        return room == null ? null : room.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == name);
    }

    static Pickable FindPickable(string id) =>
        FindObjectsByType<Pickable>(FindObjectsInactive.Include, FindObjectsSortMode.None).FirstOrDefault(p => p.id == id);

    static void Show(string id, bool on)
    {
        var p = FindPickable(id);
        if (p != null) { p.SetVisible(on); return; }
        var t = FindRoom(id);
        if (t != null) foreach (var r in t.GetComponentsInChildren<Renderer>(true)) r.enabled = on;
    }

    public void Caption(string text, float seconds) => captions.Add((text, Time.time + seconds));
    // 2026-11-26: his own judgements ("이 트레이 약이 아니야.") are spoken lines in the monologue place, not [captions]
    public void Mutter(string line)
    {
        if (line == monoLine && Time.time < monoUntil) return;   // the same line again (a second wrong click)
        if (monoQueue.Contains(line) || monoQueue.Count > 1) return;
        monoQueue.Enqueue(line);
    }

    // ------------------------------------------------------------------ overlay
    public static bool HideOverlay;   // dev captures: the frame without any UI (composition guides for image drafts)

    void OnGUI()
    {
        if (HideOverlay) return;
        float W = Screen.width, H = Screen.height;
        var big = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleCenter, fontSize = (int)(H / 14), fontStyle = FontStyle.Bold };
        var mid = new GUIStyle(big) { fontSize = (int)(H / 28), fontStyle = FontStyle.Normal };
        var small = new GUIStyle(mid) { fontSize = (int)(H / 42), fontStyle = FontStyle.Italic };

        if (vignette > 0) DrawVignette(W, H, vignette);
        if (flashWhite > 0) { GUI.color = new Color(1, 1, 1, flashWhite); GUI.DrawTexture(new Rect(0, 0, W, H), Texture2D.whiteTexture); }
        if (fadeBlack > 0) { GUI.color = new Color(0, 0, 0, fadeBlack); GUI.DrawTexture(new Rect(0, 0, W, H), Texture2D.whiteTexture); }

        if (titleOpen)
        {
            // the room is the title: no full-screen dim (it was 55 % black over every title, 2026-11-24); a soft
            // dark patch behind the words only
            if (titleShade == null) titleShade = RadialShade(128);
            float tt = UseFlow3 ? TitleT : 99f;
            if (UseFlow3)
            {
                // the white paper the room develops out of (warm white, as paper is)
                float white = 1f - Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(tt / 4f));
                if (TitleShot3.HasValue)
                {
                    // 2026-12-04 hope (user: 찰칵 뒤 멈춘 장면 빼기): out of the black straight into the title room, no frozen picture
                    if (Flow3.EndStill != null) { Destroy(Flow3.EndStill); Flow3.EndStill = null; }
                    white = 0f;
                    float bk = 1f - Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((tt - 0.3f) / 2.2f));
                    if (bk > 0.002f) { GUI.color = new Color(0f, 0f, 0f, bk); GUI.DrawTexture(new Rect(0, 0, W, H), Texture2D.whiteTexture); }
                }
                else if (Flow3.EndStill != null)
                {
                    // 시안 j-05 4: no black, no white paper: the ending's last picture (1.4 s) melts into the title room (2 s)
                    white = 0f;
                    float sa = 1f - Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((tt - 1.4f) / 2.0f));
                    if (sa <= 0.002f) { Destroy(Flow3.EndStill); Flow3.EndStill = null; }
                    else
                    {
                        float zk = Mathf.Lerp(1f, 1.12f, Mathf.Clamp01((tt - 1.4f) / 2.0f));
                        GUI.color = new Color(0, 0, 0, sa); GUI.DrawTexture(new Rect(0, 0, W, H), Texture2D.whiteTexture);
                        GUI.color = new Color(1, 1, 1, sa * Mathf.Clamp01(tt / 0.5f));
                        GUI.DrawTexture(new Rect(-W * (zk - 1f) / 2f, -H * (zk - 1f) / 2f, W * zk, H * zk), Flow3.EndStill, ScaleMode.StretchToFill, false);
                    }
                }
                if (white > 0.002f) { GUI.color = new Color(0.97f, 0.96f, 0.93f, white); GUI.DrawTexture(new Rect(0, 0, W, H), Texture2D.whiteTexture); }
                if (startRed > 0f) { GUI.color = new Color(1f, 0.19f, 0.125f, startRed); GUI.DrawTexture(new Rect(0, 0, W, H), Texture2D.whiteTexture); }
                if (titleDip > 0.002f) { GUI.color = new Color(0f, 0f, 0f, titleDip); GUI.DrawTexture(new Rect(0, 0, W, H), Texture2D.whiteTexture); }   // under the words
            }
            // the dark patch behind the title words; the hope title has no words (2026-12-04, user: "메뉴생길때 왜 약간 어두워지지")
            if (!TitleShot3.HasValue)
            {
                GUI.color = new Color(0, 0, 0, UseFlow3 ? 0.5f * Mathf.Clamp01((tt - 3.2f) / 0.6f) : 0.62f);
                GUI.DrawTexture(new Rect(W * 0.3f, H * 0.1f, W * 0.4f, H * 0.78f), titleShade);
            }
            // 2026-11-24: back to the original title (the user: "원래 타이틀 화면에서 너무 벗어나지 않게"); the
            // film strip / finder scale tries are gone. What is new: the camera takes pictures of the room
            // (TitleShots: shutter blackouts and new framings) and the words develop like a print in the tray
            if (!UseFlow3) DrawViewfinder(W, H, false);     // 3판 시안 a-01 has no finder corners
            if (menu == null || !menu.InSettings)
            {
                // reference: a print in the developer: nothing, then a soft low-contrast image that darkens and
                // sharpens over a few seconds (here light words on the dark room). Grain and a little halation stay.
                // reference assets/concept/title_photo_2026-11-24/title_in_photo/plan_s1: the shot comes out as a black-and-
                // white print with a white border, the title written by hand on the border ("사진 속 글씨")
                // 2026-11-26: back to the plain words in the game's own font (no print, no handwriting)
                {
                    // 2026-11-28 (user: "타이틀 화면 너무 대충 만든 느낌"): the two words spaced out like a print's
                    // caption, the sub-title smaller and lighter (2026-11-29, user: the thin amber rule under the title is gone)
                    var t1 = new GUIStyle(big) { fontSize = (int)(H / 11), fontStyle = FontStyle.Normal };
                    var t2 = new GUIStyle(mid) { fontSize = (int)(H / 34) };
                    float a1 = Mathf.Clamp01((tt - 3.6f) / 2.0f), a2 = Mathf.Clamp01((tt - 4.4f) / 1.2f);
                    if (starting3) { a1 *= 1f - fadeBlack; a2 *= 1f - fadeBlack; }
                    // 2026-11-30 (user picked 시안 2 of assets/concept/title_font_2026-11-30, the teammate's title look:
                    // thick 검은고딕 letters, cracked white): 잠상 small on top, '닫힌 방의 / 기억' large, lower than the
                    // 시안 ("너무 위에 있음"), no rules beside 기억. One picture with its shadow (title_block.png).
                    if (titleBlock == null) titleBlock = Resources.Load<Texture2D>("UI/title_block");
                    if (TitleNoWords) { }        // hope: the ending's last shot without words, the menu under the frame
                    else if (titleBlock != null)
                    {
                        float bh = H * TitleBlockH, bw = bh * titleBlock.width / titleBlock.height;
                        GUI.color = new Color(1f, 1f, 1f, a1);
                        GUI.DrawTexture(new Rect((W - bw) / 2f, H * TitleBlockTop, bw, bh), titleBlock);
                        GUI.color = Color.white;
                    }
                    else
                    {
                        float ty = UseFlow3 ? H * 0.205f : H * 0.29f, sy = UseFlow3 ? H * 0.365f : H * 0.445f;     // 시안: title at 27 %, sub-title at 39 %
                        GUI.color = new Color(0, 0, 0, 0.55f * a1);
                        GUI.Label(new Rect(3, ty + 3, W, H * 0.13f), "잠   상", t1);
                        GUI.color = new Color(0.91f, 0.886f, 0.84f, a1);
                        GUI.Label(new Rect(0, ty, W, H * 0.13f), "잠   상", t1);
                        GUI.color = new Color(0.91f, 0.886f, 0.84f, 0.8f * a2);
                        GUI.Label(new Rect(0, sy, W, H * 0.05f), "닫 힌  방 의  기 억", t2);
                        GUI.color = Color.white;
                    }
                }
            }
        }
        if (dateAlpha > 0)
        {
            GUI.color = new Color(1, 1, 1, dateAlpha * 0.85f);
            GUI.Label(new Rect(0, H * 0.4f, W, H * 0.12f), dateCard, big);
        }

        if (dialOpen) DrawDial(W, H);
        if (negOpen) DrawNegatives(W, H, negTex, posTex, negPhase);
        if (endingTex != null && endingAlpha > 0)
        {
            GUI.color = new Color(1, 1, 1, endingAlpha);
            GUI.DrawTexture(new Rect(0, 0, W, H), endingTex, ScaleMode.ScaleToFit);
            if (viewfinderClose > 0) DrawVignette(W, H, viewfinderClose);
            GUI.color = Color.white;
            if (!string.IsNullOrEmpty(endingText)) GUI.Label(new Rect(0, H * 0.85f, W, H * 0.08f), endingText, mid);
        }

        // 2026-11-24 audit: in an inspect view the object fills the middle of the screen and the lines sat on top of
        // the text being read (timer dial, plan sheet, light box): move them to the bottom band then, over a soft bar.
        bool inspecting = insp != null && insp.Current != null;
        DrawObjective(W, H);
        // with a puzzle panel up the line goes under the panel (2026-11-24: it ran over the foot of the wide panels)
        // 2026-11-30 대조 G5: the 시안 lines sit low (about 88~90% of its frame) on a dark box that only hugs the words;
        // here they were at 73.5% on a band 90% of the screen wide, over the middle of the scene
        float monoY = MiniPuzzles.Open ? H * 0.875f : inspecting ? H * 0.855f : H * 0.84f;
        if (monoAlpha > 0.01f && !string.IsNullOrEmpty(monoLine) && !negOpen && endingAlpha <= 0)
        {
            // long lines (the hints) wrap onto a second line inside a box tall enough for two (2026-11-24 playtest:
            // the second line of a long line was cut off under a one-line box)
            var ms = new GUIStyle(mid) { fontSize = (int)(H / 30), wordWrap = true, alignment = TextAnchor.UpperCenter };
            // second pass against the HUD draft (hud_cmp1.jpg): a subtitle band behind the line in every view, sized
            // to the line (the words were lost over a lit tray)
            // 3판 l-01: the kinds of words differ in shape only, with what was already here. His spoken line: the band.
            // A thought: no band, thinner and cooler. Mother / father: the band and the name. Paper: the pen hand.
            string shownLine = monoLine, shadowLine = monoLine;
            var ink = new Color(0.96f, 0.94f, 0.9f, monoAlpha);
            bool band = true;
            if (monoKind == LineKind.Thought) { band = false; ms.fontSize = (int)(H / 33); ink = new Color(0.82f, 0.86f, 0.9f, monoAlpha * 0.92f); }
            else if (monoKind == LineKind.Named && !string.IsNullOrEmpty(monoWho))
            {
                // 2026-12-04 (user: "엄마 자막 나올때 뒤에 검은 게 없네 주인공 자막처럼 ... 고쳐야해"): her line has the band too
                // (2026-11-30 엄마 대사 시안 4 had left it out)
                shownLine = "<color=#ffb84d>" + monoWho + "</color>   " + monoLine;
                shadowLine = monoWho + "   " + monoLine;
            }
            else if (monoKind == LineKind.Paper)
            {
                band = false;
                if (penFont == null) penFont = Resources.Load<Font>("Fonts/NanumPenScript-Regular");
                if (penFont != null) { ms.font = penFont; ms.fontSize = (int)(H / 22); }
                ink = new Color(0.95f, 0.88f, 0.72f, monoAlpha);
            }
            float th = ms.CalcHeight(new GUIContent(shadowLine), W * 0.8f);
            if (subBand == null) subBand = BandTex();
            if (band)
            {
                GUI.color = new Color(0, 0, 0, monoAlpha * 0.6f);
                float bw = Mathf.Min(W * 0.9f, ms.CalcSize(new GUIContent(shadowLine)).x + H * 0.16f);
                GUI.DrawTexture(new Rect((W - bw) / 2f, monoY - H * 0.012f, bw, th + H * 0.024f), subBand);
            }
            GUI.color = new Color(0, 0, 0, monoAlpha * 0.6f);
            GUI.Label(new Rect(W * 0.1f + 2, monoY + 2, W * 0.8f, H * 0.12f), shadowLine, ms);
            if (Smear3 > 0.01f)
            {
                // out of focus: the words drawn many times a little apart, each faint
                var sm = new GUIStyle(ms) { richText = true };
                float so = H * 0.0075f * Smear3;
                GUI.color = new Color(ink.r, ink.g, ink.b, ink.a * Mathf.Lerp(0.5f, 0.16f, Smear3));
                for (int si = 0; si < 8; si++)
                {
                    float ang = si * Mathf.PI / 4f;
                    GUI.Label(new Rect(W * 0.1f + Mathf.Cos(ang) * so * (1f + si % 2), monoY + Mathf.Sin(ang) * so * 0.6f, W * 0.8f, H * 0.12f), shownLine, sm);
                }
                ink.a *= Mathf.Lerp(1f, 0.25f, Smear3);
            }
            GUI.color = ink;
            GUI.Label(new Rect(W * 0.1f, monoY, W * 0.8f, H * 0.12f), shownLine, new GUIStyle(ms) { richText = true });
        }
        float y = MiniPuzzles.Open ? H * 0.94f : H * 0.915f;     // under the line (it moved down to 84%, 2026-11-30)
        small.wordWrap = true;
        small.fontSize = (int)(H / 38);
        // 2026-11-25 audit A: two captions close together (a cassette, then the tank) ran off the foot of the screen in
        // an inspect view. The newest ones that fit are shown, the oldest dropped first, and never below the edge.
        var shown = captions.Count > 2 ? captions.GetRange(captions.Count - 2, 2) : new List<(string text, float until)>(captions);
        if (MemoryScene.Playing) shown.Clear();   // the memory draws its own sound line above its words (no overlap)
        System.Func<string, Vector2> Measure = t =>
        {
            float w = Mathf.Min(small.CalcSize(new GUIContent(t)).x + H * 0.03f, W * 0.8f);
            return new Vector2(w, Mathf.Max(H * 0.036f, small.CalcHeight(new GUIContent(t), w) + 4));
        };
        float total = 0; foreach (var c in shown) total += Measure(c.text).y + H * 0.006f;
        while (shown.Count > 1 && y + total > H * 0.99f) { total -= Measure(shown[0].text).y + H * 0.006f; shown.RemoveAt(0); }
        y = Mathf.Min(y, H * 0.99f - total);
        foreach (var c in shown)
        {
            // each caption on its own small dark plate, brighter words (they were faint italics over the scene)
            var m = Measure(c.text);
            float cw = m.x, ch = m.y;
            SoftUI.Shade(new Rect(W / 2 - cw / 2 + ch * 0.3f, y + ch * 0.15f, cw - ch * 0.6f, ch * 0.7f), 0.5f, ch * 0.4f);
            GUI.color = new Color(1, 0.95f, 0.88f, 0.9f);
            GUI.Label(new Rect(W / 2 - cw / 2, y, cw, ch), c.text, small); y += ch + H * 0.006f;
        }
        GUI.color = Color.white;
    }

    // ---- the objective at the top left (2026-11-26, reference assets/concept/objective_2026-11-26/ref_*.png): a short line
    // on a soft dark plate with the focus frame's amber mark. A new objective fades the old one out, then comes in
    // with the mark bright for a moment so the change is noticed.
    string objShown; float objAlpha, objFlash;
    public static float ObjNudge = 0f;
    void UpdateObjective()
    {
        var want = UseFlow3 ? (titleOpen ? null : Objective3)
                 : titleOpen || !GameState.Has("intro_done") || MemoryScene.Playing ? null : CurrentObjective();
        float dt = Time.unscaledDeltaTime;
        // 2026-12-02 확정안: only the "(3/8)" at the end changed: the number changes in place, no fade and no flash
        if (want != null && objShown != null && want != objShown && ObjBase(want) == ObjBase(objShown)) objShown = want;
        if (want != objShown)
        {
            objAlpha = Mathf.MoveTowards(objAlpha, 0f, dt * 4f);
            if (objAlpha <= 0f) { objShown = want; objFlash = want != null ? 1f : 0f; }
        }
        else if (objShown != null) objAlpha = Mathf.MoveTowards(objAlpha, 1f, dt * 2.5f);
        objFlash = Mathf.MoveTowards(objFlash, 0f, dt * 0.5f);
    }

    static readonly System.Text.RegularExpressions.Regex ObjCount = new System.Text.RegularExpressions.Regex(@"\s*\(\d+/\d+\)$");
    static readonly System.Text.RegularExpressions.Regex ObjClock = new System.Text.RegularExpressions.Regex(@"^\d+:\d\d\s*");
    static string ObjBase(string s) => ObjClock.Replace(ObjCount.Replace(s, ""), "");      // a countdown ("00:39 기다리기") also changes in place

    void DrawObjective(float W, float H)
    {
        if (objShown == null || objAlpha <= 0.01f || OverlayUp) return;
        // 2026-11-30 (user: "왼쪽 위 글씨가 정렬이 안 됨, 노란색 선과"): the text was laid from the top of its box and
        // sat ~0.15 line lower than the mark. Both are centred on one line now: the text MiddleLeft in a box of the
        // line's height, the mark on that box's middle, as tall as the letters (ObjNudge: fine vertical trim, in lines).
        var st = new GUIStyle(GUI.skin.label) { fontSize = (int)(H / 36), alignment = TextAnchor.MiddleLeft, wordWrap = false, clipping = TextClipping.Overflow, padding = new RectOffset(0, 0, 0, 0), margin = new RectOffset(0, 0, 0, 0) };
        st.normal.textColor = Color.white;   // the skin's grey made it dimmer than the reference (cmp_ref_vs_game.png)
        float fs = st.fontSize, x0 = H * 0.04f, y0 = H * 0.045f;
        var tsz = st.CalcSize(new GUIContent(objShown));
        float tw = tsz.x, lh = tsz.y, mid = y0 + lh / 2f;
        SoftUI.Shade(new Rect(x0 - fs * 0.2f, mid - fs * 0.8f, tw + fs * 1.6f, fs * 1.6f), 0.7f * objAlpha, fs * 0.6f);
        // the amber mark, brighter and a little longer just after a change
        GUI.color = new Color(1f, 0.72f, 0.3f, objAlpha * (0.85f + 0.15f * objFlash));
        float mh = fs * (0.95f + 0.25f * objFlash);
        GUI.DrawTexture(new Rect(x0, mid - mh / 2f, Mathf.Max(3f, H * 0.005f), mh), Texture2D.whiteTexture);
        float ty = mid - lh / 2f + ObjNudge * fs;
        GUI.color = new Color(0, 0, 0, 0.6f * objAlpha);
        GUI.Label(new Rect(x0 + fs * 0.65f + 1, ty + 1, tw + 4, lh), objShown, st);
        GUI.color = new Color(0.96f, 0.94f, 0.9f, objAlpha);
        GUI.Label(new Rect(x0 + fs * 0.65f, ty, tw + 4, lh), objShown, st);
        GUI.color = Color.white;
    }

    // a horizontal band, solid in the middle and fading at both ends (subtitles)
    static Font penFont;
    static Texture2D titleBlock;
    public static float TitleBlockTop = 0.1f, TitleBlockH = 0.46f;
    static Texture2D subBand;
    static Texture2D BandTex()
    {
        var t = new Texture2D(128, 1, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
        for (int x = 0; x < 128; x++) { float k = 1f - Mathf.Abs(x / 127f * 2f - 1f); t.SetPixel(x, 0, new Color(1, 1, 1, Mathf.SmoothStep(0, 1, Mathf.Clamp01(k * 2.2f)))); }
        t.Apply();
        return t;
    }

    static Texture2D vigTex;

    // soft oval darkness closing in like a viewfinder (2026-11-23 audit: the old one was a hard rectangle)
    Texture2D titleShade;
    static Texture2D RadialShade(int n)
    {
        var t = new Texture2D(n, n, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
        for (int y = 0; y < n; y++)
            for (int x = 0; x < n; x++)
            {
                float dx = (x + 0.5f) / n * 2f - 1f, dy = (y + 0.5f) / n * 2f - 1f;
                float a = Mathf.Clamp01(1f - Mathf.Sqrt(dx * dx + dy * dy));
                t.SetPixel(x, y, new Color(1, 1, 1, a * a * (3f - 2f * a)));
            }
        t.Apply();
        return t;
    }

    static Texture2D Solid(Color c) { var t = new Texture2D(1, 1); t.SetPixel(0, 0, c); t.Apply(); return t; }

    // the dial panel: a dark steel plate with brass edges to the right of the safe (the safe stays visible on the
    // left of the inspect view), four number wheels and a keypad; clicks or number keys, Backspace, right click leaves
    void DrawDial(float W, float H)
    {
        // 2026-11-24: the dial is the safe's own front (panel_dial, a straight render of the P01 model: reference =
        // the safe in the room, "레퍼런스 없이 하면 이상해진다"). Its brass dial has ten cells round the rim: click a
        // cell and the dial turns that number to the top mark; four numbers and the handle is tried. Number keys too.
        if (dialArt == null) { dialArt = Resources.Load<Texture2D>("Story/puzzle/panel_dial"); dialDisc = Resources.Load<Texture2D>("Story/puzzle/panel_dial_disc"); }
        float shakeX = dialShake > 0 ? Mathf.Sin(Time.time * 70f) * H * 0.006f * (dialShake / 0.4f) : 0f;
        var area = new Rect(W - H * 0.68f - W * 0.03f + shakeX, H * 0.08f, H * 0.68f, H * 0.68f);
        SoftUI.Shade(area, 0.7f, H * 0.035f);
        GUI.color = Color.white;
        if (dialArt != null) GUI.DrawTexture(area, dialArt, ScaleMode.StretchToFill);
        Rect N(float x0, float y0, float x1, float y1) => new Rect(area.x + x0 * area.width, area.y + y0 * area.height, (x1 - x0) * area.width, (y1 - y0) * area.height);
        var disc = N(0.302f, 0.307f, 0.702f, 0.707f);
        var c = disc.center;
        var m0 = GUI.matrix;
        GUIUtility.RotateAroundPivot(dialAngle, c);
        if (dialDisc != null) GUI.DrawTexture(disc, dialDisc, ScaleMode.StretchToFill);
        GUI.matrix = m0;
        // the numbers on the cells, turning with the dial; the cells are the buttons
        var num = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleCenter, fontSize = (int)(H / 34), fontStyle = FontStyle.Bold };
        float rr = disc.width * 0.405f, cell = disc.width * 0.17f;
        for (int d = 0; d < 10; d++)
        {
            float an = (-90f + d * 36f + dialAngle) * Mathf.Deg2Rad;
            var p = c + new Vector2(Mathf.Cos(an), Mathf.Sin(an)) * rr;
            var r = new Rect(p.x - cell / 2, p.y - cell / 2, cell, cell);
            if (r.Contains(Event.current.mousePosition)) SoftUI.Light(r, 0.25f);
            num.normal.textColor = new Color(0.2f, 0.14f, 0.05f, 0.95f);   // dark, as if engraved in the brass
            GUI.Label(r, d.ToString(), num);
            if (GUI.Button(r, GUIContent.none, GUIStyle.none)) DialDigit(d);
        }
        // the fixed mark above the dial that a number is turned to
        var mark = new GUIStyle(num) { fontSize = (int)(H / 40) };
        mark.normal.textColor = new Color(0.85f, 0.8f, 0.7f, 0.9f);
        GUI.Label(new Rect(c.x - H * 0.02f, disc.y - H * 0.034f, H * 0.04f, H * 0.03f), "\u25BC", mark);
        // how many numbers are set: small marks under the dial
        for (int i = 0; i < 4; i++)
        {
            float x = c.x + (i - 1.5f) * H * 0.022f, y = disc.yMax + H * 0.022f, sz = H * 0.01f;
            GUI.color = i < dialInput.Length ? new Color(0.95f, 0.88f, 0.7f, 0.95f) : new Color(0.95f, 0.88f, 0.7f, 0.25f);
            GUI.DrawTexture(new Rect(x - sz / 2, y - sz / 2, sz, sz), Texture2D.whiteTexture);
        }
        GUI.color = Color.white;
    }

    static void DrawVignette(float W, float H, float k)
    {
        if (vigTex == null)
        {
            const int S = 256;
            vigTex = new Texture2D(S, S, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
            for (int y = 0; y < S; y++)
                for (int x = 0; x < S; x++)
                {
                    float dx = (x + 0.5f) / S * 2 - 1, dy = (y + 0.5f) / S * 2 - 1;
                    float rr = Mathf.Sqrt(dx * dx + dy * dy);
                    vigTex.SetPixel(x, y, new Color(0, 0, 0, Mathf.SmoothStep(0f, 1f, (rr - 0.55f) / 0.45f)));
                }
            vigTex.Apply();
        }
        k = Mathf.Clamp01(k);
        // the clear oval shrinks from bigger than the screen to nothing
        float s = Mathf.Lerp(2.2f, 0.0f, k);
        float w = W * s, h = H * s;
        var r = new Rect((W - w) / 2, (H - h) / 2, w, h);
        GUI.color = Color.white;
        if (w > 1) GUI.DrawTexture(r, vigTex);
        GUI.color = Color.black;
        GUI.DrawTexture(new Rect(0, 0, W, Mathf.Max(0, r.y + 1)), Texture2D.whiteTexture);
        GUI.DrawTexture(new Rect(0, r.yMax - 1, W, Mathf.Max(0, H - r.yMax + 1)), Texture2D.whiteTexture);
        GUI.DrawTexture(new Rect(0, 0, Mathf.Max(0, r.x + 1), H), Texture2D.whiteTexture);
        GUI.DrawTexture(new Rect(r.xMax - 1, 0, Mathf.Max(0, W - r.xMax + 1), H), Texture2D.whiteTexture);
        if (w <= 1) GUI.DrawTexture(new Rect(0, 0, W, H), Texture2D.whiteTexture);
    }

    // 2026-11-24 (user: "타이틀은 레퍼런스 제대로 찾거나 만들어서"): the title is the view through his SLR's finder,
    // built only from what a real one shows (reference: Wikimedia Commons "File:Nikon FE viewfinder.jpg", CC BY-SA
    // 3.0, assets/concept/title_viewfinder_2026-11-24): black surround with softly rounded frame corners, the shutter-speed
    // scale down the left with the meter needle and the green set mark, the aperture number in a small window at the
    // top, the split-image circle with its microprism collar in the middle. Nothing the reference does not have
    // (the film strip, date imprint and light leak of the first try are gone).
    float titleSince, printAlpha, wordsAlpha;
    public float PrintAlpha => titleOpen ? printAlpha : 0f;   // the menu shades itself over a print
    Texture2D printTex, printWords, printDate;
    RenderTexture printRT;

    // the frame just taken, as a faded colour print (was black-and-white until 2026-11-25)
    void TakePrint()
    {
        var cam = insp != null && insp.cam != null ? insp.cam : Camera.main;
        if (cam == null) return;
        if (printRT == null) printRT = new RenderTexture(960, 540, 24);
        var old = cam.targetTexture;
        cam.targetTexture = printRT; cam.Render(); cam.targetTexture = old;
        RenderTexture.active = printRT;
        if (printTex == null) printTex = new Texture2D(960, 540, TextureFormat.RGB24, false);
        printTex.ReadPixels(new Rect(0, 0, 960, 540), 0, 0);
        RenderTexture.active = null;
        var px = printTex.GetPixels32();
        // the night room is lit blue-green; the print is balanced back toward neutral first (as a printer filters a
        // colour print), so the fade below turns it warm instead of leaving a cold cyan picture
        double sr = 0, sg = 0, sb = 0;
        for (int i = 0; i < px.Length; i += 7) { sr += px[i].r; sg += px[i].g; sb += px[i].b; }
        double sm = (sr + sg + sb) / 3.0 + 1e-3;
        float wr = Mathf.Lerp(1f, (float)(sm / (sr + 1e-3)), 0.8f), wg = Mathf.Lerp(1f, (float)(sm / (sg + 1e-3)), 0.8f),
              wb = Mathf.Lerp(1f, (float)(sm / (sb + 1e-3)), 0.8f);
        for (int i = 0; i < px.Length; i++)
        {
            px[i] = new Color32((byte)Mathf.Min(255f, px[i].r * wr), (byte)Mathf.Min(255f, px[i].g * wg), (byte)Mathf.Min(255f, px[i].b * wb), 255);
            float r0 = px[i].r / 255f, g0 = px[i].g / 255f, b0 = px[i].b / 255f;
            float y0 = 0.3f * r0 + 0.59f * g0 + 0.11f * b0;
            // printed up like the reference's darkroom print: the night room lifted to mid tones, highlights white
            float g = Mathf.Pow(Mathf.Clamp01(y0 * 3.6f), 0.85f);
            g = g * g * (3f - 2f * g) * 0.96f + 0.03f;
            // a faded colour print (user 2026-11-25 "컬러인화 해보자"): the frame's own colours at that lifted
            // brightness, softened, the paper gone warm and the blacks lifted as an old print's are
            float k = y0 > 0.0005f ? g / y0 : 0f;
            float r = r0 * k, gg = g0 * k, b = b0 * k;
            const float sat = 0.6f;
            r = g + (r - g) * sat; gg = g + (gg - g) * sat; b = g + (b - g) * sat;
            // the cyan dye of an old print fades first: warm, a little magenta, blacks lifted to brown
            r = Mathf.Clamp01(r * 1.08f + 0.05f); gg = Mathf.Clamp01(gg * 0.97f + 0.035f); b = Mathf.Clamp01(b * 0.8f + 0.03f);
            px[i] = new Color32((byte)(r * 255f), (byte)(gg * 255f), (byte)(b * 255f), 255);
        }
        printTex.SetPixels32(px); printTex.Apply();
    }

    // the shot fills the screen as a print (reference title_in_photo/plan_s1): white border round the picture, a deeper
    // margin at the foot where the title is written a moment after the picture comes out (user: "사진 찍은 게 화면
    // 전체가 되게, 제목은 사진 찍으면 생기고 좀 보여주고")
    void DrawTitlePrint(float W, float H, float a)
    {
        if (printWords == null) printWords = Resources.Load<Texture2D>("Story/title_print_words");
        float side = H * 0.035f, bottom = H * 0.13f;
        GUI.color = new Color(0.92f, 0.9f, 0.85f, a);
        GUI.DrawTexture(new Rect(0, 0, W, H), Texture2D.whiteTexture);
        GUI.color = new Color(1, 1, 1, a);
        GUI.DrawTexture(new Rect(side, side, W - side * 2, H - side - bottom), printTex, ScaleMode.ScaleAndCrop);
        if (printWords != null && wordsAlpha > 0.01f)
        {
            // the title in white china marker on the picture itself, in the middle above the menu (user: "제목은 중앙쪽")
            // as photographers mark prints and contact sheets; the date small on the border
            float th = H * 0.27f, tw = th * printWords.width / (float)printWords.height;
            // burned in under the words, as a printer darkens part of a print, so the white marker reads
            SoftUI.Shade(new Rect(W / 2f - tw * 0.45f, H * 0.23f, tw * 0.9f, th * 0.85f), 0.5f * a * wordsAlpha, H * 0.12f);
            GUI.color = new Color(1, 1, 1, a * wordsAlpha);
            GUI.DrawTexture(new Rect(W / 2f - tw / 2f, H * 0.2f, tw, th), printWords, ScaleMode.ScaleToFit);
            if (printDate == null) printDate = Resources.Load<Texture2D>("Story/title_print_date");
            if (printDate != null)
            {
                float dh = bottom * 0.45f, dw = dh * printDate.width / (float)printDate.height;
                GUI.DrawTexture(new Rect(W - side - dw - H * 0.02f, H - bottom + (bottom - dh) * 0.5f, dw, dh), printDate, ScaleMode.ScaleToFit);
            }
        }
        GUI.color = Color.white;
    }
    static Texture2D wordGrain;
    // light words drawn as if printed: soft spread copies fade as it sharpens, a warm halation, grain on top
    static void DevelopedLabel(Rect r, string text, GUIStyle st, float dev, float H)
    {
        if (dev <= 0.001f) return;
        float blur = (1f - dev) * H * 0.012f;
        var c0 = GUI.color;
        // halation: the bright letters bleed a little warm light into the dark around them
        GUI.color = new Color(1f, 0.78f, 0.6f, 0.09f * dev);
        for (int i = 0; i < 8; i++)
        {
            float an = i * Mathf.PI / 4f, d = H * 0.004f + blur;
            GUI.Label(new Rect(r.x + Mathf.Cos(an) * d, r.y + Mathf.Sin(an) * d, r.width, r.height), text, st);
        }
        // the image itself: low contrast and soft at first, then dense and sharp
        GUI.color = new Color(0.95f, 0.93f, 0.88f, 0.9f * dev * dev);
        GUI.Label(r, text, st);
        if (wordGrain == null)
        {
            const int N = 128;
            wordGrain = new Texture2D(N, N, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Bilinear };
            var rnd = new System.Random(11);
            for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) { float g = (float)rnd.NextDouble(); wordGrain.SetPixel(x, y, new Color(0, 0, 0, g * g * 0.9f)); }
            wordGrain.Apply();
        }
        // grain over the words' band (it eats into the letters like silver grain)
        var tr = new Rect(r.x + r.width * 0.3f, r.y, r.width * 0.4f, r.height);
        GUI.color = new Color(1, 1, 1, 0.35f * dev);
        GUI.DrawTextureWithTexCoords(tr, wordGrain, new Rect(Random.value, Random.value, tr.width / (H * 0.12f), tr.height / (H * 0.12f)));
        GUI.color = c0;
    }

    static Texture2D vfCorner, vfRing;
    static Rect ViewfinderPicture(float W, float H)
    {
        float h = H * 0.84f, w = Mathf.Min(W * 0.78f, h * 1.5f);
        return new Rect(W / 2f - w / 2f + W * 0.02f, H * 0.09f, w, h);
    }
    static void DrawViewfinderTitle(float W, float H)
    {
        if (vfCorner == null)
        {
            const int N = 64;   // a quarter circle mask: black outside the rounded corner
            vfCorner = new Texture2D(N, N, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                {
                    float d = Mathf.Sqrt((N - x - 0.5f) * (N - x - 0.5f) + (y + 0.5f) * (y + 0.5f));   // centre at (N, 0): bottom-right in GUI
                    vfCorner.SetPixel(x, y, new Color(0, 0, 0, Mathf.Clamp01(d - (N - 1.5f))));
                }
            vfCorner.Apply();
            const int R = 256;  // the microprism collar: a ring of fine dots
            vfRing = new Texture2D(R, R, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
            var rnd = new System.Random(3);
            for (int y = 0; y < R; y++)
                for (int x = 0; x < R; x++)
                {
                    float dx = (x + 0.5f) / R * 2 - 1, dy = (y + 0.5f) / R * 2 - 1, d = Mathf.Sqrt(dx * dx + dy * dy);
                    float ring = d > 0.56f && d < 0.98f ? 0.03f + 0.05f * (float)rnd.NextDouble() : 0f;
                    float edge = Mathf.Abs(d - 0.56f) < 0.007f || Mathf.Abs(d - 0.98f) < 0.006f ? 0.38f : 0f;
                    float split = d < 0.56f && Mathf.Abs(dy) < 0.005f ? 0.3f : 0f;           // the split line
                    vfRing.SetPixel(x, y, new Color(0.85f, 0.85f, 0.82f, Mathf.Max(ring, Mathf.Max(edge, split))));
                }
            vfRing.Apply();
        }
        var pic = ViewfinderPicture(W, H);
        // the black surround
        GUI.color = Color.black;
        GUI.DrawTexture(new Rect(0, 0, W, pic.y), Texture2D.whiteTexture);
        GUI.DrawTexture(new Rect(0, pic.yMax, W, H - pic.yMax), Texture2D.whiteTexture);
        GUI.DrawTexture(new Rect(0, pic.y, pic.x, pic.height), Texture2D.whiteTexture);
        GUI.DrawTexture(new Rect(pic.xMax, pic.y, W - pic.xMax, pic.height), Texture2D.whiteTexture);
        // softly rounded frame corners
        float cr = H * 0.025f;
        GUI.color = Color.white;
        GUI.DrawTextureWithTexCoords(new Rect(pic.x, pic.y, cr, cr), vfCorner, new Rect(0, 1, 1, -1));            // top-left (flipped)
        GUI.DrawTextureWithTexCoords(new Rect(pic.xMax - cr, pic.y, cr, cr), vfCorner, new Rect(1, 1, -1, -1));
        GUI.DrawTextureWithTexCoords(new Rect(pic.x, pic.yMax - cr, cr, cr), vfCorner, new Rect(0, 0, 1, 1));
        GUI.DrawTextureWithTexCoords(new Rect(pic.xMax - cr, pic.yMax - cr, cr, cr), vfCorner, new Rect(1, 0, -1, 1));
        // split-image circle and microprism collar in the middle
        float rs = H * 0.2f;
        GUI.DrawTexture(new Rect(pic.center.x - rs / 2, pic.center.y - rs / 2, rs, rs), vfRing);
        // the shutter-speed scale on the picture's left edge: white figures on black, the A in a red disc, a
        // white rule along the picture side, the green set mark, the black meter needle crossing it at a slant
        string[] sp = { "A", "1000", "500", "250", "125", "60", "30", "15", "8", "4", "2", "1", "M", "B" };
        var st = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleCenter, fontSize = (int)(H / 56), fontStyle = FontStyle.Bold, clipping = TextClipping.Overflow };
        float sw = H * 0.034f, sx = pic.x - sw * 0.35f, sy0 = pic.y + pic.height * 0.24f, step = pic.height * 0.046f;
        GUI.color = new Color(0.02f, 0.02f, 0.02f, 0.92f);
        GUI.DrawTexture(new Rect(sx, sy0 - step * 0.6f, sw, step * sp.Length + step * 0.2f), Texture2D.whiteTexture);
        GUI.color = new Color(0.9f, 0.9f, 0.88f, 0.8f);
        GUI.DrawTexture(new Rect(sx + sw, sy0 - step * 0.6f, Mathf.Max(1f, H * 0.0015f), step * sp.Length + step * 0.2f), Texture2D.whiteTexture);
        GUI.color = new Color(0.75f, 0.12f, 0.1f, 0.95f);
        GUI.DrawTexture(new Rect(sx + sw * 0.15f, sy0 - step * 0.45f, sw * 0.7f, step * 0.9f), SoftDisc());
        GUI.color = Color.white;
        for (int i = 0; i < sp.Length; i++)
        {
            st.normal.textColor = new Color(0.93f, 0.92f, 0.88f, 0.92f);
            GUI.Label(new Rect(sx, sy0 + i * step - step / 2, sw, step), sp[i], st);
        }
        GUI.color = new Color(0.25f, 0.72f, 0.35f, 0.95f);                      // set speed (green), at 30
        GUI.DrawTexture(new Rect(sx + sw * 0.55f, sy0 + 6 * step - step * 0.16f, sw * 0.9f, step * 0.32f), Texture2D.whiteTexture);
        GUI.color = Color.white;
        DrawLine(new Vector2(sx - sw * 0.2f, sy0 + 4.3f * step), new Vector2(sx + sw * 1.5f, sy0 + 3.2f * step), H * 0.004f, new Color(0.02f, 0.02f, 0.02f, 1f));
        // the aperture window above the picture: a lit blue-grey window, the figure big and soft
        var win = new Rect(pic.center.x - H * 0.042f, pic.y - H * 0.066f, H * 0.084f, H * 0.058f);
        GUI.color = new Color(0.3f, 0.36f, 0.5f, 0.35f);
        GUI.DrawTexture(new Rect(win.x - win.width * 0.25f, win.y - win.height * 0.3f, win.width * 1.5f, win.height * 1.6f), SoftDisc());
        GUI.color = new Color(0.22f, 0.27f, 0.36f, 1f);
        GUI.DrawTexture(win, Texture2D.whiteTexture);
        var ap = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleCenter, fontSize = (int)(H / 26), fontStyle = FontStyle.Bold };
        ap.normal.textColor = new Color(0.8f, 0.85f, 0.95f, 0.55f);
        GUI.color = Color.white;
        GUI.Label(new Rect(win.x + 1, win.y + 1, win.width, win.height), "2.8", ap);
        ap.normal.textColor = new Color(0.88f, 0.92f, 1f, 0.75f);
        GUI.Label(win, "2.8", ap);
    }
    static void DrawLine(Vector2 a, Vector2 b, float w, Color c)
    {
        var m0 = GUI.matrix;
        GUIUtility.RotateAroundPivot(Mathf.Atan2(b.y - a.y, b.x - a.x) * Mathf.Rad2Deg, a);
        GUI.color = c;
        GUI.DrawTexture(new Rect(a.x, a.y - w / 2, Vector2.Distance(a, b), w), Texture2D.whiteTexture);
        GUI.matrix = m0;
        GUI.color = Color.white;
    }
    static Texture2D softDisc;
    static Texture2D SoftDisc()
    {
        if (softDisc != null) return softDisc;
        const int N = 64;
        softDisc = new Texture2D(N, N, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
        for (int y = 0; y < N; y++)
            for (int x = 0; x < N; x++)
            {
                float dx = (x + 0.5f) / N * 2 - 1, dy = (y + 0.5f) / N * 2 - 1;
                softDisc.SetPixel(x, y, new Color(1, 1, 1, Mathf.Clamp01((1f - Mathf.Sqrt(dx * dx + dy * dy)) * 6f)));
            }
        softDisc.Apply();
        return softDisc;
    }

    static void DrawViewfinder(float W, float H, bool cross = true)
    {
        GUI.color = new Color(1, 1, 1, 0.7f);
        float m = H * 0.08f, L = H * 0.08f, t = 2f;
        foreach (var (x, y, sx, sy) in new[] { (m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1) })
        {
            GUI.DrawTexture(new Rect(sx > 0 ? x : x - L, sy > 0 ? y : y - t, L, t), Texture2D.whiteTexture);
            GUI.DrawTexture(new Rect(sx > 0 ? x : x - t, sy > 0 ? y : y - L, t, L), Texture2D.whiteTexture);
        }
        if (!cross) return;
        GUI.DrawTexture(new Rect(W / 2 - 12, H / 2, 24, 1), Texture2D.whiteTexture);
        GUI.DrawTexture(new Rect(W / 2, H / 2 - 12, 1, 24), Texture2D.whiteTexture);
    }

    // the 3-frame strip from the safe (assets/documents/photos/frame1-3): first as the orange negative on the light box,
    // then it reads as positive. Film base around the frames, the scratch between frame 1 and 2.
    static void DrawNegatives(float W, float H, Texture2D[] neg, Texture2D[] pos, float k)
    {
        GUI.color = Color.black;
        GUI.DrawTexture(new Rect(0, 0, W, H), Texture2D.whiteTexture);
        float fw = W * 0.26f, fh = fw * 0.66f, y = H * 0.5f - fh / 2;
        GUI.color = Color.Lerp(new Color(0.55f, 0.33f, 0.18f), new Color(0.08f, 0.07f, 0.06f), k);
        GUI.DrawTexture(new Rect(W * 0.05f, y - fh * 0.18f, W * 0.9f, fh * 1.36f), Texture2D.whiteTexture);
        for (int i = 0; i < 3; i++)
        {
            var r = new Rect(W * 0.08f + i * (fw + W * 0.03f), y, fw, fh);
            GUI.color = new Color(1, 1, 1, 1 - k);
            if (neg != null && neg[i] != null) GUI.DrawTexture(r, neg[i], ScaleMode.ScaleAndCrop);
            GUI.color = new Color(1, 1, 1, k);
            if (pos != null && pos[i] != null) GUI.DrawTexture(r, pos[i], ScaleMode.ScaleAndCrop);
        }
        // the small scratch between frame 1 and 2 where the scissors stopped
        GUI.color = new Color(0.95f, 0.9f, 0.8f);
        GUI.DrawTexture(new Rect(W * 0.08f + fw + W * 0.012f, y + fh * 0.1f, 2, fh * 0.25f), Texture2D.whiteTexture);
        GUI.color = Color.white;
    }
}
