using System.Collections;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;

// A remembered moment (흐름_재설계_기억중심 4장, docs/기획/제작명세/B3_엄마와트레이_제작명세_2026-11-26.md). Control and the view are
// taken away (the user's decision: "완전 고정"), the camera turns to a fixed framing, the safelight flickers and the
// ears ring, and black paper cutouts of the people stand in the room as still photo cuts with their words under them.
// Blurred the first time; after the player has done what the memory showed, the cut that was cut off comes back sharp
// with the rest of the line. The same machine is meant for the other memories; B-3 is the first one in the game.
public class MemoryScene : MonoBehaviour
{
    public static MemoryScene Instance { get; private set; }
    public static bool Playing { get; private set; }
    public static int Cut { get; private set; } = -1;          // the cut on screen now (-1 none), for the audit's captures
    public static bool SharpPending => Instance != null && Instance.sharpQueued != null;

    class CutDef
    {
        public string tex; public float sec; public string line; public string sfx;
        public string who;                                       // null: the scene's speaker
        public string sfxText;                                   // a sound line, shown when no one speaks in the cut
        public float black;                                      // the cut breaks off: this long in black, ears ringing
        public string endSfx, endSfxText;                        // a sound that swallows the end of the line (B-1)
        public float push;                                       // the plate stands this much further from the camera
    }
    class Def
    {
        public string id;
        public Vector3 camPos, camLook; public float fov;
        public Vector3 foot;                                     // the plate stands here, turned to the camera
        public float plateH;                                     // the canvas height in metres (figure 940 of 1024 px)
        public Vector3 backFrom, backTo; public float backLumen;
        public CutDef[] cuts;
        public string glowId, mutter;                            // after the blurred memory
        public int sharpCut = -1; public string sharpLine, sharpGlowId;
        public string texDir = "B3", who = "엄마";
        public bool black;                                       // form A (흐름 4장): the screen goes black, voice only
        public bool voice;                                       // only the voice: no black, no hold on the controls
        public string glow2;                                     // a second thing that glows at the end (B-5)
        public float doorAngle = float.NaN;                      // the steel door stands open in the memory
        public Color backColor = new Color(1f, 0.62f, 0.3f);
        public float saturation, exposure = 0.3f;
        public Color tint = new Color(1f, 0.88f, 0.68f);
    }

    // B-3 「엄마와 트레이」: the mother and 12-year-old Doyun at the developing trays (2-1, 2-2 of the spec)
    static readonly Def B3 = new Def
    {
        id = "b3",
        camPos = new Vector3(-0.55f, 1.55f, -0.55f), camLook = new Vector3(1.7f, 1.0f, 0.25f), fov = 58f,
        foot = new Vector3(1.0f, 0f, 0.3f),   // 1st in-game compare: at 1.3 they read smaller than the storyboard
        plateH = 1.62f * 1024f / 940f,
        backFrom = new Vector3(0.45f, 2.3f, 0.45f), backTo = new Vector3(2.25f, 1.15f, 0.5f), backLumen = 3000f,   // 2nd compare: aimed behind the mother (screen left, +z)
        cuts = new[]
        {
            new CutDef { tex = "cut1", sec = 1.2f, line = "현상액은.. 물이랑 반반..", sfx = null },
            new CutDef { tex = "cut2", sec = 1.4f, line = "정지액은 아주 묽게.. 스무 칸에 한 칸..", sfx = "pour" },
            new CutDef { tex = "cut3", sec = 1.8f, line = "정착액은.. 다섯 칸에.. 한 칸..", sfx = null },
            new CutDef { tex = "cut4", sec = 1.8f, line = "집게는 자기 트레이에만.. 섞이면 ……", sfx = null },
        },
        glowId = "P11_graduate", mutter = "…반반. 스무 칸. 다섯 칸.",
        sharpCut = 3, sharpLine = "..섞이면 사진 다 죽어. 잘했네, 다음엔 네가 해 봐.", sharpGlowId = "P10_tongs_1",
    };

    // B-1 「그 밤」: the father on the night of last year's anniversary (2025.5.7), 흐름_재설계 5장 1막. The steel door
    // stands open, the stairwell's light behind him. The blow is never shown: the cut breaks off at the raised hand
    // into black and the ringing (the ringing of every memory is from that night). His words are never heard whole.
    static readonly Def B1 = new Def
    {
        id = "b1", texDir = "B1", who = "아빠",
        camPos = new Vector3(-0.6f, 1.55f, -0.3f), camLook = new Vector3(-0.6f, 1.05f, -3.0f), fov = 58f,
        foot = new Vector3(-0.6f, 0f, -2.75f),
        plateH = 1.78f * 1024f / 940f,
        doorAngle = -100f,
        // the stairwell's light falling in through the door onto the floor where the frame and the calendar end up
        backFrom = new Vector3(-0.6f, 2.0f, -3.7f), backTo = new Vector3(-0.6f, 0.2f, -1.9f), backLumen = 1400f,
        backColor = new Color(1f, 0.86f, 0.7f),
        saturation = -30f, exposure = 0f, tint = new Color(0.94f, 0.93f, 0.95f),
        cuts = new[]
        {
            new CutDef { tex = "cut1", sec = 1.8f, line = "..오늘이 무슨 날인지 알기는 해?", sfx = "bottle" },
            new CutDef { tex = "cut2", sec = 0.6f, black = 1.3f },
            new CutDef { tex = "cut3", sec = 1.4f, sfx = "glass_break", sfxText = "[쨍그랑]" },
            new CutDef { tex = "cut4", sec = 1.3f, sfx = "paper_tear", sfxText = "[찌이익—]" },
            // user ("마지막 컷: 돌아서는 뒷모습"): his back, walking out; past the threshold into the stairwell's light so
            // the smaller figure reads as leaving (a silhouette's back and front look alike)
            new CutDef { tex = "cut5", sec = 2.4f, line = "네가.. 그날..", endSfx = "glass_break", endSfxText = "[병이 깨진다]", push = 0.55f },
        },
        glowId = "D17_calendar", mutter = "..작년 오늘. 5월 7일.",
    };

    // B-2 「엄마와 필름 되감기」: the mother and 10-year-old Doyun at the desk (시나리오_새흐름 1-2). Plays the first time
    // the player takes up the camera to rewind; after the rewind, cut 3 comes back sharp.
    static readonly Def B2 = new Def
    {
        id = "b2", texDir = "B2",
        camPos = new Vector3(0.5f, 1.55f, -1.0f), camLook = new Vector3(-1.9f, 1.0f, -1.3f), fov = 58f,
        foot = new Vector3(-1.2f, 0f, -1.25f),
        plateH = 1.62f * 1024f / 940f,
        // warm light on the desk and the wall behind them (the planning wall of today: the memory stands in front of it)
        backFrom = new Vector3(-0.2f, 2.4f, -1.2f), backTo = new Vector3(-2.2f, 1.0f, -1.3f), backLumen = 2600f,
        cuts = new[]
        {
            new CutDef { tex = "cut1", sec = 1.4f, line = "다 찍었으면.. 되감아야지." },
            new CutDef { tex = "cut2", sec = 1.8f, line = "밑에 단추 누르고.. 감아." },
            new CutDef { tex = "cut3", sec = 1.9f, line = "그냥 감으면.. 필름 찢어져.." },
        },
        glowId = "P18_film_camera", mutter = "…밑에 단추. 그리고 감기.",
        sharpCut = 2, sharpLine = "..그렇지. 손이 기억하네.", sharpGlowId = "P18_film_camera",
    };

    // A-1 (form A, a blackout): the mother's voice in the dark, where the key went (시나리오_새흐름 1-3). Plays a few
    // seconds after B-2's sharp replay, when the film is out and the drawer is next.
    static readonly Def A1 = new Def
    {
        id = "a1", black = true,
        cuts = new[]
        {
            new CutDef { sec = 1.4f, sfxText = "[탱크 뚜껑을 돌려 닫는 소리]", sfx = "tick" },
            new CutDef { sec = 2.2f, line = "중요한 건.. 현상 탱크에 넣어." },
            new CutDef { sec = 2.2f, line = "빛도 손도.. 못 들어가." },
        },
        glowId = "P12_dev_tank", mutter = "서랍 열쇠도.. 거기 넣어 뒀었지.",
    };

    // A-2 (blackout): after the photo from under the door, the mother on the red light (시나리오_새흐름 1-5)
    static readonly Def A2 = new Def
    {
        id = "a2", black = true,
        cuts = new[]
        {
            new CutDef { sec = 2.4f, line = "빨간 불에선.. 빨간 글씨가 안 보여." },
            new CutDef { sec = 2.0f, line = "주황으로.. 바꿔 봐." },
        },
        glowId = "F14_safelight", mutter = "주황.. 서랍에서 나온 필터.",
    };

    // ---- 2026-11-28 the rest of the memories (user: "전체 다 해봐"), 흐름_재설계 5장 ----
    static readonly Color Neutral = new Color(0.94f, 0.93f, 0.95f);
    // A-0 (voice over the black of the intro, before the stairs)
    static readonly Def A0 = new Def
    {
        id = "a0", voice = true,
        cuts = new[]
        {
            new CutDef { sec = 1.4f, sfxText = "[셔터 내리는 소리]", sfx = "shutter" },
            new CutDef { sec = 2.8f, line = "들어오면 문부터 닫아. 빛 새면 다 망가져." },
            new CutDef { sec = 2.8f, line = "'사용 중' 불 켜고.. 안전등은 맨 나중." },
        },
    };
    // A-3 (blackout, act 2 after the print): where the flat file's key was hidden
    static readonly Def A3 = new Def
    {
        id = "a3", black = true,
        cuts = new[]
        {
            new CutDef { sec = 2.4f, line = "큰 카메라 주름 속은.. 아무도 안 봐." },
            new CutDef { sec = 2.2f, line = "엄마 비상금도 거기 있다?" },
            new CutDef { sec = 1.2f, sfxText = "[작게 웃는 소리]" },
        },
        glowId = "F11_large_format_camera", mutter = "주름 속.. 도면함 열쇠도 거기 숨겼었지.",
    };
    // B-4 (shadow, the father at the steel door in 2024; no words). After the negative turned positive on the light box
    static readonly Def B4 = new Def
    {
        id = "b4", texDir = "B4", who = "아빠",
        camPos = new Vector3(-0.6f, 1.55f, -0.3f), camLook = new Vector3(-0.6f, 1.05f, -3.0f), fov = 58f,
        foot = new Vector3(-0.6f, 0f, -2.75f), plateH = 1.78f * 1024f / 940f, doorAngle = -100f,
        backFrom = new Vector3(-0.6f, 2.0f, -3.7f), backTo = new Vector3(-0.6f, 0.2f, -1.9f), backLumen = 1400f,
        backColor = new Color(1f, 0.86f, 0.7f), saturation = -30f, exposure = 0f, tint = Neutral,
        cuts = new[]
        {
            new CutDef { tex = "cut1", sec = 2.4f, sfxText = "[문간에 멈춰 선다. 들어오지 않는다]" },
            new CutDef { tex = "cut2", sec = 2.0f, sfx = "bottle", sfxText = "[술병을 든 채 돌아선다]", push = 0.55f },
        },
        glowId = "FILM_cut_pieces", mutter = "그날 사진.. 내가 잘라 버린 조각들. 뭐가 찍혀 있었지.",
    };
    // A-4 (blackout, before the enlarger's focus panel)
    static readonly Def A4 = new Def
    {
        id = "a4", black = true,
        cuts = new[]
        {
            new CutDef { sec = 2.2f, line = "앞사람만 보지 말고.." },
            new CutDef { sec = 2.4f, line = "뒤까지 보려면.. 조여. 11까지." },
        },
        mutter = "11까지.. 조이라고 했지.",
    };
    // B-5 (shadow, the mother splicing tape in the armchair, Doyun 15, 2020.10). After the enlarger shows the receipt
    static readonly Def B5 = new Def
    {
        id = "b5", texDir = "B5",
        camPos = new Vector3(0.6f, 1.5f, 0.45f), camLook = new Vector3(-1.8f, 0.75f, 1.15f), fov = 58f,
        foot = new Vector3(-1.25f, 0f, 1.12f), plateH = 1.58f * 1024f / 940f,
        backFrom = new Vector3(-0.3f, 2.4f, 1.1f), backTo = new Vector3(-2.2f, 0.9f, 1.15f), backLumen = 2600f,
        cuts = new[]
        {
            new CutDef { tex = "cut1", sec = 1.6f, line = "끊어져도.. 버리지 마." },
            new CutDef { tex = "cut2", sec = 1.8f, line = "비스듬히 자르고.. 붙이면..", sfx = "paper" },
            new CutDef { tex = "cut3", sec = 1.8f, line = "또 나와.." },
        },
        glowId = "P02_cassette_3", glow2 = "P24_cassette_splicer", mutter = "접합 키트.. 확대기 옆에 있었지.",
        sharpCut = 2, sharpLine = "..봐, 또 나오지. 사람도 그래.", sharpGlowId = "P03_cassette_recorder",
    };
    // the one line that follows B-5, voice only, before the tape deck (흐름: "암전 없이 목소리만")
    static readonly Def V48 = new Def
    {
        id = "v48", voice = true,
        cuts = new[]
        {
            new CutDef { sec = 1.8f, line = "카세트는 4.8." },
            new CutDef { sec = 2.2f, line = "빠르면.. 다람쥐 목소리야." },
        },
    };
    // A-5 (blackout, after the planning wall's cards are in order)
    static readonly Def A5 = new Def
    {
        id = "a5", black = true,
        cuts = new[]
        {
            new CutDef { sec = 2.2f, line = "다 마르면.. 큰 불 켜도 돼." },
            new CutDef { sec = 2.2f, line = "그때는.. 봐도 괜찮아." },
        },
        glowId = "R08_bulb", mutter = "이제 다 말랐어..",
    };
    // B-6 (shadow, the father and Doyun 16 over the film strip at the workbench, 2021 after the funeral). Act 4 start
    static readonly Def B6 = new Def
    {
        id = "b6", texDir = "B6", who = "아빠",
        camPos = new Vector3(-0.4f, 1.55f, -0.7f), camLook = new Vector3(1.9f, 1.0f, -2.0f), fov = 58f,
        foot = new Vector3(1.05f, 0f, -1.85f), plateH = 1.78f * 1024f / 940f,
        backFrom = new Vector3(0.4f, 2.4f, -1.9f), backTo = new Vector3(2.25f, 1.1f, -1.9f), backLumen = 1800f,
        backColor = new Color(1f, 0.9f, 0.8f), saturation = -30f, exposure = 0f, tint = Neutral,
        cuts = new[]
        {
            new CutDef { tex = "cut1", sec = 1.8f, sfxText = "[필름 띠를 끌어안는다]" },
            new CutDef { tex = "cut2", sec = 2.0f, line = "그날 걸.." },
            new CutDef { tex = "cut3", sec = 2.2f, line = "..왜 아직 갖고 있어." },
        },
        glowId = "P01_safe", mutter = "그날 필름.. 금고에 넣었었지.",
    };
    // A-6 (voice only, in the 3-frame negative on the light box): the mother's last words in the game
    static readonly Def A6 = new Def
    {
        id = "a6", voice = true,
        cuts = new[] { new CutDef { sec = 2.6f, line = "셔터는.. 숨 내쉴 때." } },
    };

    GameFlow flow;
    InspectController insp;
    PlayerWalker walker;
    GameObject plateBlur, plateSharp, shadow;
    Material matBlur, matSharp, matShadow;
    Light back;
    Volume vol;
    string subWho, subLine, sfxLine; float subAlpha; bool blackout;
    string sharpQueued; float sharpAt;
    float nearSince = -1f, freeSince = -1f;

    void Awake()
    {
        Instance = this;
        flow = GetComponent<GameFlow>();
        insp = GetComponent<InspectController>();
        walker = GetComponent<PlayerWalker>();
        Playing = false; Cut = -1;
    }

    void OnEnable() => GameState.Changed += OnFlag;
    void OnDisable() => GameState.Changed -= OnFlag;

    float a2At = -1f;
    void OnFlag(string f)
    {
        if (GameFlow.UseFlow3) return;   // 3판: the old memories do not start by themselves (Flow3 runs the story)
        // A-2: looking at the photo from under the door. His two lines first, then the memory
        if (f == "look:PHOTO_mother" && GameState.Has("photo_returned") && !GameState.Has("mem_a2") && a2At < 0f)
        {
            flow.Mutter("왜 이제 와서..");
            flow.Mutter("그날 아빠는.. 뭘 하고 있었던 거야.");
            a2At = Time.time + 6.5f;
        }
        // 2-2: all three baths made (and the water tray) -> the cut that was cut off comes back sharp
        if (f == "trays_filled" && GameState.Has("mem_b3") && !GameState.Has("mem_b3_sharp")) { sharpQueued = "b3"; sharpAt = Time.time + 2.6f; }
        if (f == "film_rewound" && GameState.Has("mem_b2") && !GameState.Has("mem_b2_sharp")) { sharpQueued = "b2"; sharpAt = Time.time + 2.0f; }
        if (f == "cassette4_spliced" && GameState.Has("mem_b5") && !GameState.Has("mem_b5_sharp")) { sharpQueued = "b5"; sharpAt = Time.time + 2.6f; }
        // 2026-11-28 the rest (흐름_재설계 5장)
        if (f == "choice2_done") { flow.Mutter("매일 같은 시간.. 내가 찍은 게 다 맞긴 해?"); Due("a3", 5.5f); }
        if (f == "neg_pos_compared") Due("b4", 5.5f);
        if (f == "enlarger_focused") { flow.Mutter("상담.. 그때 녹음한 테이프가 있었지. 끊어 버렸는데."); Due("b5", 6.5f); }
        if (f == "board2_done") Due("a5", 3.5f);
    }

    bool ControlFree => walker.enabled && insp.enabled && insp.Current == null && !insp.Busy && !MiniPuzzles.Open && !flow.OverlayUp;

    void Update()
    {
        if (Playing || flow == null || GameFlow.UseFlow3) return;
        if (a2At > 0f && Time.time > a2At && !insp.Busy && !MiniPuzzles.Open && !flow.OverlayUp) { a2At = -1f; StartCoroutine(Play("a2", false)); }
        foreach (var kv in due)
            if (Time.time > kv.Value && !insp.Busy && !MiniPuzzles.Open && !flow.OverlayUp)
            {
                var id = kv.Key;
                due.Remove(id);
                var d = Find(id);
                // a shadow memory turns the view: from a close look, step back out first
                if (!d.black && !d.voice && insp.Current != null) { if (insp.enabled) insp.Leave(); due[id] = Time.time + 0.8f; return; }
                StartCoroutine(Play(id, false));
                return;
            }
        // B-6: act 4, the room in the bare bulb's light, a moment after it is his again
        if (flow.Act == 4 && !GameState.Has("mem_b6"))
        {
            bool free = ControlFree;
            freeSince = free ? (freeSince < 0 ? Time.time : freeSince) : -1f;
            if (freeSince > 0 && Time.time - freeSince > 2.5f) { freeSince = -1f; StartCoroutine(Play("b6", false)); }
        }
        // B-1: act 1, once the room is his again and he has had the planning wall in front of him for a while
        // (EnterAct turns his head to it). Before the film (B-2) so the two memories have play between them.
        // A-1: a few seconds after B-2's sharp replay (the film is out; the drawer is next)
        if (flow.Act == 1 && GameState.Has("mem_b2_sharp") && !GameState.Has("mem_a1") && GameState.Has("mem_b1"))
        {
            bool free = ControlFree;
            freeSince = free ? (freeSince < 0 ? Time.time : freeSince) : -1f;
            if (freeSince > 0 && Time.time - freeSince > 4f) { freeSince = -1f; StartCoroutine(Play("a1", false)); }
        }
        if (flow.Act == 1 && !GameState.Has("mem_b1"))
        {
            bool free = ControlFree;
            freeSince = free ? (freeSince < 0 ? Time.time : freeSince) : -1f;
            if (freeSince > 0 && Time.time - freeSince > 6f) { freeSince = -1f; StartCoroutine(Play("b1", false)); }
        }
        // the first time the player comes up to the sink in act 2 (within 1.2 m of its front, a moment there)
        if (flow.Act == 2 && !GameState.Has("mem_b3"))
        {
            bool free = ControlFree;
            freeSince = free ? (freeSince < 0 ? Time.time : freeSince) : -1f;
            var p = transform.position;
            float dz = Mathf.Max(0f, Mathf.Abs(p.z) - 1f), dx = Mathf.Max(0f, 1.53f - p.x);
            bool near = Mathf.Sqrt(dx * dx + dz * dz) < 1.2f;
            nearSince = near && free ? (nearSince < 0 ? Time.time : nearSince) : -1f;
            if (nearSince > 0 && Time.time - nearSince > 0.6f && Time.time - freeSince > 1.2f) StartCoroutine(Play("b3", false));
        }
        if (sharpQueued != null && Time.time > sharpAt && !insp.Busy && !MiniPuzzles.Open && !flow.OverlayUp)
        {
            if (insp.Current != null) { if (insp.enabled) insp.Leave(); return; }   // back from the close look first
            if (!walker.enabled) return;
            var sharpQueued0 = sharpQueued;
            sharpQueued = null;
            StartCoroutine(Play(sharpQueued0, true));
        }
    }

    static Def Find(string id)
    {
        switch (id)
        {
            case "a0": return A0; case "a1": return A1; case "a2": return A2; case "a3": return A3; case "a4": return A4;
            case "a5": return A5; case "a6": return A6; case "v48": return V48;
            case "b1": return B1; case "b2": return B2; case "b4": return B4; case "b5": return B5; case "b6": return B6;
        }
        return B3;
    }

    // a memory that comes a few seconds after a flag, when nothing else holds the screen
    readonly System.Collections.Generic.Dictionary<string, float> due = new System.Collections.Generic.Dictionary<string, float>();
    void Due(string id, float seconds) { if (!GameState.Has("mem_" + id) && !due.ContainsKey(id)) due[id] = Time.time + seconds; }

    // ------------------------------------------------------------------ the scene
    public IEnumerator Play(string id, bool sharp)
    {
        if (Playing) yield break;
        var d = Find(id);
        if (d.black || d.voice) { yield return PlayBlack(d); yield break; }
        Playing = true;
        GameState.Set(sharp ? "mem_" + d.id + "_sharp" : "mem_" + d.id);
        // take control; remember the view and what was on (a memory can start from a close look, holding something)
        bool wOn = walker.enabled, iOn = insp.enabled;
        var lockWas = Cursor.lockState; bool visWas = Cursor.visible;
        bool heldShown = insp.Current == null;                  // a close look already hides the hand
        walker.enabled = false; insp.enabled = false;
        insp.ShowHeld(false);
        var cam = insp.cam;
        var p0 = cam.transform.position; var r0 = cam.transform.rotation; float f0 = cam.fieldOfView;
        var lp0 = cam.transform.localPosition; var lr0 = cam.transform.localRotation;
        var toRot = Quaternion.LookRotation(d.camLook - d.camPos);

        Build(d);
        // 0.0: turn to the framing (0.5 s) while the safelight flickers twice
        StartCoroutine(Flicker());
        Sfx.Play("tick", 0.8f);
        StartCoroutine(Glide(cam, p0, r0, f0, d.camPos, toRot, d.fov, 0.5f));
        var leaf = !float.IsNaN(d.doorAngle) ? GameObject.Find("R04_door_leaf") : null;
        var seal = leaf != null ? GameObject.Find("R04_door_seal") : null;
        var leafRot = leaf != null ? leaf.transform.localRotation : Quaternion.identity;
        bool sealOn = seal != null && seal.activeSelf;
        if (leaf != null) StartCoroutine(Fade(0f, 1f, 1.2f, k => leaf.transform.localRotation = Quaternion.Slerp(leafRot, Quaternion.Euler(0f, d.doorAngle, 0f), Mathf.SmoothStep(0, 1, k))));
        if (seal != null) seal.SetActive(false);
        if (!sharp)
        {
            yield return new WaitForSeconds(0.4f);
            // 0.4-1.2: the memory comes up (volume, backlight), the present goes dull, the ears ring
            Sfx.Play("tinnitus", 1f);
            sfxLine = "[삐— 귀가 울린다]";
            StartCoroutine(Fade(0f, 1f, 0.8f, k => { SetMood(k, d); Sfx.Muffle = k; }));
            yield return new WaitForSeconds(0.8f);
            // 1.2: the voice first, the room still empty (the ringing's line goes as the words come: never both)
            sfxLine = null;
            Say(d.cuts[0].who ?? d.who, d.cuts[0].line);
            yield return new WaitForSeconds(0.8f);
            for (int i = 0; i < d.cuts.Length; i++)
            {
                var c = d.cuts[i];
                ShowCut(d.texDir, c.tex, false, c.push);
                Cut = i;
                Sfx.Play("shutter", 0.9f, true);
                if (c.sfx != null) Sfx.Play(c.sfx, 0.7f, true);
                if (i > 0) Say(c.who ?? d.who, c.line);
                // one line at the foot at a time: a sound line only when no one speaks
                sfxLine = string.IsNullOrEmpty(c.line) ? c.sfxText : null;
                if (c.endSfx != null)
                {
                    yield return new WaitForSeconds(c.sec - 0.7f);
                    Sfx.Play(c.endSfx, 0.85f, true);
                    subLine = null; sfxLine = c.endSfxText;          // the rest of his words lost under it
                    yield return new WaitForSeconds(0.7f);
                }
                else yield return new WaitForSeconds(c.sec);
                if (c.black > 0f)
                {
                    // the cut breaks off: black, and the ringing (this is where it comes from)
                    blackout = true; subLine = null; sfxLine = "[삐————]";
                    Sfx.Play("tinnitus", 1f);
                    yield return new WaitForSeconds(c.black);
                    blackout = false; sfxLine = null;
                }
            }
            sfxLine = null;
        }
        else
        {
            // 2-2: no ear ringing (the ringing has lifted: the memory is clear now)
            yield return new WaitForSeconds(0.3f);
            StartCoroutine(Fade(0f, 1f, 0.5f, k => { SetMood(k, d); Sfx.Muffle = k * 0.5f; }));
            yield return new WaitForSeconds(0.4f);
            var c = d.cuts[d.sharpCut];
            ShowCut(d.texDir, c.tex, false);
            Cut = d.sharpCut;
            Sfx.Play("shutter", 1f, false);
            Say(c.who ?? d.who, d.sharpLine);
            yield return new WaitForSeconds(0.4f);
            yield return Fade(0f, 1f, 0.3f, k => SetSharp(k));
            yield return new WaitForSeconds(2.4f);
        }
        // the shadow folds away like paper (0.2 s)
        Sfx.Play("paper", 0.8f);
        subLine = null;
        yield return Fade(1f, 0f, 0.2f, k => FoldPlates(k));
        Cut = -1;
        // back to the present
        StartCoroutine(Fade(1f, 0f, 0.8f, k => { SetMood(k, d); Sfx.Muffle = sharp ? k * 0.5f : k; }));
        if (leaf != null) { var open = leaf.transform.localRotation; StartCoroutine(Fade(0f, 1f, 0.6f, k => leaf.transform.localRotation = Quaternion.Slerp(open, leafRot, k))); }
        yield return new WaitForSeconds(0.3f);
        // walking: come back facing the thing the memory points at, so its glow is seen (1st test run came back
        // facing the safelight and the cylinder's glow was behind the player)
        string glow = sharp ? d.sharpGlowId : d.glowId;
        var glowGo = GameObject.Find(glow);
        var gr = glowGo != null ? glowGo.GetComponentInChildren<Renderer>() : null;
        bool held = insp.Held != null && insp.Held.id == glow;
        var backRot = r0;
        // look a little under it: the glowing thing sits above the middle, clear of the line he says at the foot
        // (1st compare: its name label and his line nearly touched; B-2: 0.22 m put the desk drawer in the middle)
        var lookAt = gr != null ? gr.bounds.center - Vector3.up * 0.12f : Vector3.zero;
        if (wOn && gr != null && !held) backRot = Quaternion.LookRotation(lookAt - p0);
        yield return Glide(cam, d.camPos, toRot, d.fov, p0, backRot, f0, 0.5f);
        cam.transform.localPosition = lp0; cam.fieldOfView = f0;
        if (backRot != r0) walker.PlaceAndLook(walker.transform.position, lookAt);
        else cam.transform.localRotation = lr0;
        Clear();
        if (leaf != null) leaf.transform.localRotation = leafRot;
        if (seal != null) seal.SetActive(sealOn);
        // the thing the memory points at glows (not when it is already in the hand)
        if (!held) flow.GlowOn(glow, new Color(1f, 0.86f, 0.62f), 60f, 3.5f);
        if (!sharp && d.glow2 != null) flow.GlowOn(d.glow2, new Color(1f, 0.86f, 0.62f), 60f, 4.5f);
        Sfx.Play("glass_ting", 0.6f);
        yield return new WaitForSeconds(0.4f);
        insp.ShowHeld(heldShown);
        walker.enabled = wOn; insp.enabled = iOn;
        if (wOn) walker.SyncLookFromHead();
        Cursor.lockState = lockWas; Cursor.visible = visWas;
        Playing = false;
        if (!sharp) flow.Mutter(d.mutter);                       // after the memory has let go of the screen's foot
    }

    // form A: the room stays where it is and goes black; the ringing, then the voice; the light comes back and the thing
    // the voice spoke of glows. No camera move (the player keeps the view he had).
    IEnumerator PlayBlack(Def d)
    {
        Playing = true;
        GameState.Set("mem_" + d.id);
        bool hold = !d.voice;                                   // a voice alone leaves the controls as they are
        bool wOn = walker.enabled, iOn = insp.enabled;
        var lockWas = Cursor.lockState; bool visWas = Cursor.visible;
        if (hold) { walker.enabled = false; insp.enabled = false; }
        if (!d.voice)
        {
            StartCoroutine(Flicker());
            Sfx.Play("tick", 0.8f);
            yield return new WaitForSeconds(0.3f);
            Sfx.Play("tinnitus", 0.8f);
            sfxLine = "[삐— 귀가 울린다]";
            yield return Fade(0f, 1f, 0.6f, k => { blackAlpha = k; Sfx.Muffle = k; });
            sfxLine = null;
            yield return new WaitForSeconds(0.3f);
        }
        else yield return Fade(0f, 1f, 0.4f, k => Sfx.Muffle = k * 0.6f);
        for (int i = 0; i < d.cuts.Length; i++)
        {
            var c = d.cuts[i];
            Cut = i;
            if (c.sfx != null) Sfx.Play(c.sfx, 0.7f, true);
            Say(c.who ?? d.who, c.line);
            sfxLine = string.IsNullOrEmpty(c.line) ? c.sfxText : null;
            yield return new WaitForSeconds(c.sec);
        }
        subLine = null; sfxLine = null; Cut = -1;
        // while it is black, the head turns to what the voice spoke of (1st run came back facing the desk and the
        // tank's glow by the sink was out of sight)
        var g = d.glowId != null ? GameObject.Find(d.glowId) : null;
        var gr = g != null ? g.GetComponentInChildren<Renderer>() : null;
        if (hold && wOn && gr != null) walker.PlaceAndLook(walker.transform.position, gr.bounds.center - Vector3.up * 0.12f);
        if (!d.voice) yield return Fade(1f, 0f, 0.7f, k => { blackAlpha = k; Sfx.Muffle = k; });
        else yield return Fade(0.6f, 0f, 0.4f, k => Sfx.Muffle = k);
        if (d.glowId != null) { flow.GlowOn(d.glowId, new Color(1f, 0.86f, 0.62f), 60f, 3.5f); Sfx.Play("glass_ting", 0.6f); }
        if (hold)
        {
            walker.enabled = wOn; insp.enabled = iOn;
            if (wOn) walker.SyncLookFromHead();
            Cursor.lockState = lockWas; Cursor.visible = visWas;
        }
        Playing = false;
        if (d.mutter != null) flow.Mutter(d.mutter);
    }

    float blackAlpha;

    // ------------------------------------------------------------------ pieces
    void Build(Def d)
    {
        var face = d.foot - d.camPos; face.y = 0f;
        var rot = Quaternion.LookRotation(face.normalized);
        matBlur = new Material(Resources.Load<Material>("Memory/cutout"));
        matSharp = new Material(matBlur);
        plateBlur = MakeQuad("MemoryPlate", matBlur, d.foot, rot, Vector3.zero);
        plateSharp = MakeQuad("MemoryPlateSharp", matSharp, d.foot - face.normalized * 0.002f, rot, Vector3.zero);
        matSharp.SetColor("_UnlitColor", new Color(1, 1, 1, 0));
        matSharp.renderQueue = matBlur.renderQueue + 1;          // the sharp one is drawn over the blurred one
        matShadow = new Material(Resources.Load<Material>("Memory/floor_shadow"));
        matShadow.SetColor("_UnlitColor", new Color(1, 1, 1, 0.85f));
        shadow = MakeQuad("MemoryShadow", matShadow, d.foot + Vector3.up * 0.004f, rot * Quaternion.Euler(90f, 0f, 0f), Vector3.zero);
        plateH = d.plateH;
        plateFoot = d.foot; faceDir = face.normalized;
        // the backlight: a warm spot on the wall and counter behind the people (a black cutout reads only against light)
        var go = new GameObject("MemoryBacklight");
        go.transform.position = d.backFrom;
        go.transform.rotation = Quaternion.LookRotation(d.backTo - d.backFrom);
        back = go.AddComponent<Light>();
        var hd = go.AddComponent<HDAdditionalLightData>();
        back.type = LightType.Spot; back.spotAngle = 80f; back.innerSpotAngle = 5f; back.range = 6f;
        back.color = d.backColor; back.shadows = LightShadows.None;
        back.lightUnit = LightUnit.Lumen; back.intensity = 0f; hd.affectsVolumetric = false;
        backLumen = d.backLumen;
        // the memory's look: the edges close in, a little colour drains (no full-screen blur: it reads as a fault)
        var vgo = new GameObject("MemoryVolume");
        vol = vgo.AddComponent<Volume>();
        vol.isGlobal = true; vol.priority = 20f; vol.weight = 0f;
        var prof = ScriptableObject.CreateInstance<VolumeProfile>();
        var vg = prof.Add<Vignette>(true);
        vg.intensity.Override(0.45f); vg.smoothness.Override(0.65f); vg.color.Override(Color.black);
        var ca = prof.Add<ColorAdjustments>(true);
        // 2nd compare with the storyboard: -35 saturation drained the amber and the room read cool and pink. The memory
        // is now warmer than the present (a warm colour filter), with the saturation kept
        ca.saturation.Override(d.saturation);
        ca.colorFilter.Override(d.tint);   // B-3 3rd compare: 0.82/0.58 went too red, now (1, 0.88, 0.68)
        ca.postExposure.Override(d.exposure);
        vol.profile = prof;
    }

    float plateH, backLumen;
    Vector3 plateFoot, faceDir;

    GameObject MakeQuad(string name, Material m, Vector3 at, Quaternion rot, Vector3 scale)
    {
        var q = GameObject.CreatePrimitive(PrimitiveType.Quad);
        q.name = name;
        Destroy(q.GetComponent<Collider>());
        var r = q.GetComponent<MeshRenderer>();
        r.sharedMaterial = m;
        r.shadowCastingMode = ShadowCastingMode.Off;
        r.receiveShadows = false;
        q.transform.SetPositionAndRotation(at, rot);
        q.transform.localScale = scale;
        return q;
    }

    void ShowCut(string dir, string tex, bool sharpToo, float push = 0f)
    {
        var tb = Resources.Load<Texture2D>("Memory/" + dir + "/" + tex + "_blur");
        var ts = Resources.Load<Texture2D>("Memory/" + dir + "/" + tex + "_sharp");
        matBlur.SetTexture("_UnlitColorMap", tb);
        matSharp.SetTexture("_UnlitColorMap", ts);
        matBlur.SetColor("_UnlitColor", Color.white);
        float w = plateH * tb.width / tb.height;
        const float foot = 16f / 1024f;                          // the feet stand 16 px above the canvas edge
        int k = 0;
        foreach (var p in new[] { plateBlur, plateSharp })
        {
            p.transform.localScale = new Vector3(w, plateH, 1f);
            var pos = plateFoot + faceDir * (push - 0.002f * k++); pos.y = plateH * (0.5f - foot); p.transform.position = pos;
        }
        shadow.transform.position = plateFoot + faceDir * push + Vector3.up * 0.004f;
        shadow.transform.localScale = new Vector3(w * 0.75f, 0.42f, 1f);
        SetSharp(sharpToo ? 1f : 0f);
    }

    void SetSharp(float k)
    {
        if (matSharp != null) matSharp.SetColor("_UnlitColor", new Color(1, 1, 1, k));
        // the blurred one stays solid under the sharp one until it is fully there (1st run: both half see-through)
        if (matBlur != null) matBlur.SetColor("_UnlitColor", new Color(1, 1, 1, k >= 1f ? 0f : 1f));
    }

    void FoldPlates(float k)
    {
        float w = Mathf.Max(0.0001f, baseW() * k);
        foreach (var p in new[] { plateBlur, plateSharp })
            if (p != null) p.transform.localScale = new Vector3(w, plateH, 1f);
        if (matShadow != null) matShadow.SetColor("_UnlitColor", new Color(1, 1, 1, 0.85f * k));
    }

    float baseW()
    {
        var t = matBlur != null ? matBlur.GetTexture("_UnlitColorMap") : null;
        return t != null ? plateH * t.width / t.height : 1f;
    }

    void SetMood(float k, Def d)
    {
        if (vol != null) vol.weight = k;
        if (back != null) back.intensity = backLumen * k;
    }

    void Clear()
    {
        foreach (var g in new[] { plateBlur, plateSharp, shadow }) if (g != null) Destroy(g);
        if (back != null) Destroy(back.gameObject);
        if (vol != null) { Destroy(vol.profile); Destroy(vol.gameObject); }
        if (matBlur != null) Destroy(matBlur);
        if (matSharp != null) Destroy(matSharp);
        if (matShadow != null) Destroy(matShadow);
        Sfx.Muffle = 0f;
    }

    void Say(string who, string line) { subWho = who; subLine = line; }

    IEnumerator Flicker()
    {
        var root = GameObject.Find("Lights");
        Light sl = null;
        if (root != null) foreach (var l in root.GetComponentsInChildren<Light>()) if (l.name == "Safelight") { sl = l; break; }
        if (sl == null) yield break;
        float i0 = sl.intensity;
        float[] beats = { 0.07f, 0.1f, 0.06f, 0.2f };          // off, on, off, on
        for (int k = 0; k < beats.Length; k++)
        {
            sl.intensity = k % 2 == 0 ? i0 * 0.08f : i0;
            if (k % 2 == 0) Sfx.Play("tick", 0.5f);
            yield return new WaitForSeconds(beats[k]);
        }
        sl.intensity = i0;
    }

    static IEnumerator Glide(Camera cam, Vector3 p0, Quaternion r0, float f0, Vector3 p1, Quaternion r1, float f1, float sec)
    {
        for (float t = 0; t < 1; t += Time.deltaTime / sec)
        {
            float s = Mathf.SmoothStep(0, 1, t);
            cam.transform.SetPositionAndRotation(Vector3.Lerp(p0, p1, s), Quaternion.Slerp(r0, r1, s));
            cam.fieldOfView = Mathf.Lerp(f0, f1, s);
            yield return null;
        }
        cam.transform.SetPositionAndRotation(p1, r1);
        cam.fieldOfView = f1;
    }

    static IEnumerator Fade(float a, float b, float sec, System.Action<float> set)
    {
        for (float t = 0; t < 1; t += Time.deltaTime / sec) { set(Mathf.Lerp(a, b, t)); yield return null; }
        set(b);
    }

    // ------------------------------------------------------------------ words
    static Texture2D band;
    string lastWho, lastLine;
    void OnGUI()
    {
        if (!Playing || GameFlow.HideOverlay) return;
        GUI.depth = -10;   // over GameFlow's own overlay (the intro's black, the negatives on the light box)
        subAlpha = Mathf.MoveTowards(subAlpha, string.IsNullOrEmpty(subLine) ? 0f : 1f, Time.unscaledDeltaTime * 4f);
        float W = Screen.width, H = Screen.height;
        float ba = blackout ? 1f : blackAlpha;
        if (ba > 0f) { GUI.color = new Color(0, 0, 0, ba); GUI.DrawTexture(new Rect(0, 0, W, H), Texture2D.whiteTexture); GUI.color = Color.white; }
        if (!string.IsNullOrEmpty(sfxLine) && string.IsNullOrEmpty(subLine))
        {
            // a sound line in the same place as the words would be (they never show together)
            var ss = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleCenter, fontSize = (int)(H / 34) };
            GUI.color = new Color(0, 0, 0, 0.8f);
            GUI.Label(new Rect(2, H * 0.84f + 2, W, H * 0.08f), sfxLine, ss);
            GUI.color = new Color(0.85f, 0.82f, 0.76f, 0.9f);
            GUI.Label(new Rect(0, H * 0.84f, W, H * 0.08f), sfxLine, ss);
            GUI.color = Color.white;
        }
        if (subAlpha <= 0.01f) return;
        var st = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleCenter, fontSize = (int)(H / 26), wordWrap = true, richText = true };
        if (!string.IsNullOrEmpty(subLine)) { lastWho = subWho; lastLine = subLine; }
        if (!string.IsNullOrEmpty(sfxLine) && string.IsNullOrEmpty(subLine)) return;   // the sound line has the place
        string text = $"<color=#c9a77a>{lastWho}</color>    {lastLine}";
        var r = new Rect(W * 0.08f, H * 0.84f, W * 0.84f, H * 0.08f);
        if (band == null)
        {
            band = new Texture2D(64, 1);
            for (int x = 0; x < 64; x++) band.SetPixel(x, 0, new Color(0, 0, 0, Mathf.Sin(Mathf.PI * x / 63f)));
            band.Apply();
        }
        GUI.color = new Color(0, 0, 0, 0.55f * subAlpha);
        GUI.DrawTexture(new Rect(W * 0.12f, r.y, W * 0.76f, r.height), band);
        GUI.color = new Color(0, 0, 0, 0.8f * subAlpha);
        GUI.Label(new Rect(r.x + 2, r.y + 2, r.width, r.height), StripColor(text), st);
        GUI.color = new Color(0.95f, 0.91f, 0.84f, subAlpha);
        GUI.Label(r, text, st);
        GUI.color = Color.white;
    }

    static string StripColor(string s) => s.Replace("<color=#c9a77a>", "").Replace("</color>", "");
}
