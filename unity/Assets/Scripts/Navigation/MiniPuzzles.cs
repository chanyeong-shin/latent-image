using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering.HighDefinition;

// The hands-on puzzles of 기획_마스터.md 3장 that one click could not carry (2026-11-24, 퍼즐_보강_2026-11-24.md):
// rewinding the film, mixing the chemicals, the pinhole's upside-down image, the two evidence boards, the enlarger's
// aperture and focus, the tape speed. A use in puzzles.json raises "mini_<name>"; the view glides to the object (or
// stays where the player stands for things held in the hand) and a panel like the safe dial opens beside it.
// Every control is hit-tested here against PlayInput's pointer, so a person and the scripted player (Dev/HumanPlaytest)
// press the same buttons at the same screen positions; Script(name) is that player's hands.
public class MiniPuzzles : MonoBehaviour
{
    public static MiniPuzzles Instance { get; private set; }
    public static bool Open => Instance != null && Instance.panel != null;
    public string Current => panel != null && panel.live ? panel.name : null;

    public InspectController insp;
    public PlayerWalker walker;
    GameFlow flow;
    Panel panel;
    bool walkFrozen;            // the panel came up over the walking view (holding the cylinder): walking is off
    float shake;
    readonly Dictionary<string, Rect> hits = new Dictionary<string, Rect>();   // control rects of the last OnGUI frame
    readonly Dictionary<string, int> fails = new Dictionary<string, int>();

    static Texture2D bg, edge, key, keyHot, keyOn, ink;

    void Awake()
    {
        Instance = this;
        if (insp == null) insp = GetComponent<InspectController>();
        if (walker == null) walker = GetComponent<PlayerWalker>();
        flow = GetComponent<GameFlow>();
    }

    void OnEnable() => GameState.Changed += OnFlag;
    void OnDisable() => GameState.Changed -= OnFlag;

    void OnFlag(string f)
    {
        if (f.StartsWith("mini_") && panel == null) StartCoroutine(OpenPanel(f.Substring(5)));
        if (f == "mix_used") foreach (var m in new[] { "mix_dev", "mix_stop", "mix_fix" }) GameState.Unset(m);
    }

    Panel Make(string name)
    {
        switch (name)
        {
            case "rewind": return new Rewind();
            case "mix": return new Mix();
            case "pinhole": return new Pinhole();
            case "board1": return new Board1();
            case "enlarger": return new Enlarger();
            case "tape": return new Tape();
            case "board2": return new Board2();
        }
        return null;
    }

    IEnumerator OpenPanel(string name)
    {
        var p = Make(name);
        if (p == null) yield break;
        if (!p.Ready()) yield break;
        panel = p;                                               // claim it at once (no double open)
        p.m = this; p.name = name;
        yield return null;                                       // InspectController.Click starts the glide after the use
        for (float t = 0; t < 1.5f && insp.Busy; t += Time.deltaTime) yield return null;
        walkFrozen = insp.Current == null;
        if (walkFrozen) { walker.enabled = false; insp.enabled = false; }
        else insp.LookFrozen = true;
        Cursor.lockState = CursorLockMode.None; Cursor.visible = true;
        shake = 0f;
        p.Begin();
        p.live = true;                                           // only now: Update must not see a half-open panel
    }

    public void Close()
    {
        if (panel == null) return;
        panel.End();
        panel = null;
        hits.Clear();
        insp.LookFrozen = false;
        if (walkFrozen) { walker.enabled = true; insp.enabled = true; walkFrozen = false; }
        if (insp.enabled) { Cursor.lockState = CursorLockMode.Locked; Cursor.visible = false; }
    }

    void Update()
    {
        if (panel == null || !panel.live) return;
        if (!walkFrozen && insp.Current == null && !insp.Busy) { Close(); return; }   // right click left the view
        if (walkFrozen && (PlayInput.GetMouseButtonDown(1) || PlayInput.GetKeyDown(KeyCode.Escape))) { Close(); return; }
        if (shake > 0) shake = Mathf.Max(0, shake - Time.deltaTime);
        panel.Tick();
    }

    // ---- what panels call
    bool Clicked(string id) => PlayInput.GetMouseButtonDown(0) && hits.TryGetValue(id, out var r) && r.Contains(PlayInput.GuiPointer);
    bool Over(string id) => hits.TryGetValue(id, out var r) && r.Contains(PlayInput.GuiPointer);
    void Say(string caption, float s = 2.5f) { if (flow != null) flow.Caption(caption, s); }
    void Shake() => shake = 0.4f;

    // a wrong try: the panel shakes; the second time a short line of his points at where the answer is
    void Wrong(string caption)
    {
        Shake();
        Say(caption, 2.5f);
        fails.TryGetValue(panel.name, out var n);
        fails[panel.name] = ++n;
        if (n >= 2) GameState.Raise("hint_" + panel.name);
    }

    void Solved(string flag, string caption, float leaveAfter = 1.8f)
    {
        if (!string.IsNullOrEmpty(caption)) Say(caption, 3.5f);
        GameState.Set(flag);
        StartCoroutine(CloseSoon(leaveAfter));
    }

    IEnumerator CloseSoon(float s)
    {
        var p = panel;
        if (p != null) p.solved = true;
        yield return new WaitForSeconds(s);
        if (panel != p) yield break;
        bool inView = !walkFrozen;
        Close();
        if (inView && insp.Current != null) insp.Leave();
    }

    // ---- drawing
    static Texture2D Solid(Color c) { var t = new Texture2D(1, 1); t.SetPixel(0, 0, c); t.Apply(); return t; }

    void EnsureSkin()
    {
        if (bg != null) return;
        bg = Solid(new Color(0.07f, 0.065f, 0.06f, 0.93f));
        edge = Solid(new Color(0.62f, 0.48f, 0.24f, 1f));
        key = Solid(new Color(0.16f, 0.15f, 0.14f, 1f));
        keyHot = Solid(new Color(0.30f, 0.25f, 0.17f, 1f));
        keyOn = Solid(new Color(0.55f, 0.42f, 0.2f, 1f));
        ink = Solid(new Color(0.75f, 0.12f, 0.1f, 1f));
    }

    GUIStyle Text(float H, float size, TextAnchor a = TextAnchor.MiddleCenter, Color? c = null, bool bold = false)
    {
        var s = new GUIStyle(GUI.skin.label) { alignment = a, fontSize = Mathf.Max(10, (int)(H / size)), wordWrap = true };
        if (bold) s.fontStyle = FontStyle.Bold;
        s.normal.textColor = c ?? new Color(0.92f, 0.86f, 0.74f);
        return s;
    }

    void Frame(Rect r, Texture2D fill)
    {
        GUI.DrawTexture(new Rect(r.x - 1, r.y - 1, r.width + 2, r.height + 2), edge);
        GUI.DrawTexture(r, fill);
    }

    // a button: registered for hit tests, lit when the pointer is over it or when `on`
    void Button(string id, Rect r, string label, float H, bool on = false, float size = 30f)
    {
        hits[id] = r;
        Frame(r, on ? keyOn : Over(id) ? keyHot : key);
        GUI.Label(r, label, Text(H, size, TextAnchor.MiddleCenter, on ? Color.black : (Color?)null, true));
    }

    void Picture(string id, Rect r, Texture t, bool on, string caption, float H)
    {
        hits[id] = r;
        GUI.DrawTexture(new Rect(r.x - 2, r.y - 2, r.width + 4, r.height + 4), on ? keyOn : Over(id) ? keyHot : edge);
        GUI.color = Color.white;
        GUI.DrawTexture(r, key);
        if (t != null) GUI.DrawTexture(r, t, ScaleMode.ScaleAndCrop);
        if (!string.IsNullOrEmpty(caption))
        {
            GUI.color = new Color(0, 0, 0, 0.65f);
            GUI.DrawTexture(new Rect(r.x, r.yMax - H * 0.03f, r.width, H * 0.03f), Texture2D.whiteTexture);
            GUI.color = Color.white;
            GUI.Label(new Rect(r.x, r.yMax - H * 0.03f, r.width, H * 0.03f), caption, Text(H, 60f));
        }
    }

    void OnGUI()
    {
        if (panel == null || !panel.live || GameFlow.HideOverlay) return;
        EnsureSkin();
        float W = Screen.width, H = Screen.height;
        var area = panel.Area(W, H);
        area.x += shake > 0 ? Mathf.Sin(Time.time * 70f) * H * 0.006f * (shake / 0.4f) : 0f;
        GUI.color = Color.white;
        GUI.DrawTexture(new Rect(area.x - 2, area.y - 2, area.width + 4, area.height + 4), edge);
        GUI.DrawTexture(area, bg);
        GUI.Label(new Rect(area.x, area.y + H * 0.008f, area.width, H * 0.05f), panel.Title, Text(H, 34f, TextAnchor.MiddleCenter, new Color(0.85f, 0.72f, 0.45f)));
        panel.Draw(area, W, H);
        GUI.color = Color.white;
        DrawCue(panel.Cue, H);
        DrawSteps(area, H);
    }

    static readonly Color Amber = new Color(1f, 0.72f, 0.3f);

    // the steps along the foot of the panel: done ones dimmed with a tick, the current one amber, the rest grey
    void DrawSteps(Rect area, float H)
    {
        var steps = panel.Steps;
        int now = panel.solved ? steps.Length : Mathf.Clamp(panel.Now, 0, steps.Length - 1);
        float y = area.yMax - H * 0.058f, h = H * 0.045f;
        GUI.color = new Color(0, 0, 0, 0.35f);
        GUI.DrawTexture(new Rect(area.x + 2, y - H * 0.004f, area.width - 4, h + H * 0.008f), Texture2D.whiteTexture);
        GUI.color = Color.white;
        var parts = new List<string>();
        for (int i = 0; i < steps.Length; i++)
        {
            string num = ((char)(0x2460 + i)).ToString();   // circled 1, 2, 3
            string col = i < now ? "#8a8278" : i == now ? "#ffb84d" : "#b8b0a4";
            string txt = i < now ? num + " " + steps[i] + " \u2713" : num + " " + steps[i];
            parts.Add(i == now ? "<color=" + col + "><b>" + txt + "</b></color>" : "<color=" + col + ">" + txt + "</color>");
        }
        var st = Text(H, steps.Length > 2 ? 50f : 46f, TextAnchor.MiddleLeft);
        st.richText = true;
        GUI.Label(new Rect(area.x + area.width * 0.03f, y, area.width * 0.8f, h), string.Join("   \u2192   ", parts), st);
        GUI.Label(new Rect(area.x, y, area.width * 0.97f, h), "우클릭: 그만두기", Text(H, 62f, TextAnchor.MiddleRight, new Color(0.6f, 0.57f, 0.52f)));
    }

    // a softly pulsing amber outline round each control to touch now, and a small arrow pointing at the first
    void DrawCue(string[] ids, float H)
    {
        if (ids == null || panel.solved) return;
        float a = 0.55f + 0.45f * Mathf.Sin(Time.unscaledTime * 4f);
        bool first = true;
        foreach (var id in ids)
        {
            if (!hits.TryGetValue(id, out var r)) continue;
            float t = Mathf.Max(2f, H * 0.003f), o = H * 0.006f;
            GUI.color = new Color(Amber.r, Amber.g, Amber.b, a);
            GUI.DrawTexture(new Rect(r.x - o, r.y - o, r.width + 2 * o, t), Texture2D.whiteTexture);
            GUI.DrawTexture(new Rect(r.x - o, r.yMax + o - t, r.width + 2 * o, t), Texture2D.whiteTexture);
            GUI.DrawTexture(new Rect(r.x - o, r.y - o, t, r.height + 2 * o), Texture2D.whiteTexture);
            GUI.DrawTexture(new Rect(r.xMax + o - t, r.y - o, t, r.height + 2 * o), Texture2D.whiteTexture);
            if (first)
            {
                float nudge = Mathf.Sin(Time.unscaledTime * 4f) * H * 0.004f;
                GUI.color = Color.white;
                GUI.Label(new Rect(r.x - o - H * 0.045f + nudge, r.center.y - H * 0.02f, H * 0.04f, H * 0.04f), "\u25B6",
                          Text(H, 30f, TextAnchor.MiddleRight, new Color(Amber.r, Amber.g, Amber.b, a), true));
                first = false;
            }
        }
        GUI.color = Color.white;
    }

    // ---- the scripted player's hands (HumanPlaytest / PlaythroughAudit): real pointer moves and clicks on the panel
    public static Vector2 ScreenPointOf(string id)
    {
        if (Instance == null || !Instance.hits.TryGetValue(id, out var r)) return new Vector2(-1, -1);
        return new Vector2(r.center.x, Screen.height - r.center.y);
    }

    public IEnumerator ClickControl(string id, float think = 0.35f)
    {
        for (float t = 0; t < 2f && !hits.ContainsKey(id); t += Time.deltaTime) yield return null;
        if (!hits.ContainsKey(id)) { Debug.LogWarning("MiniPuzzles: no control " + id); yield break; }
        PlayInput.SetPointer(ScreenPointOf(id));
        yield return new WaitForSeconds(think);
        PlayInput.Press(0);
        yield return null; yield return null;
    }

    public IEnumerator Script(string name)
    {
        for (float t = 0; t < 4f && (panel == null || panel.name != name); t += Time.deltaTime) yield return null;
        if (panel == null || panel.name != name) { Debug.LogWarning("MiniPuzzles: panel did not open " + name); yield break; }
        yield return new WaitForSeconds(0.8f);                   // reads the panel
        yield return panel.Script();
        for (float t = 0; t < 4f && panel != null; t += Time.deltaTime) yield return null;
    }

    // =========================================================================================== panels
    abstract class Panel
    {
        public MiniPuzzles m;
        public string name;
        public bool solved, live;
        public abstract string Title { get; }
        public abstract string Help { get; }
        public virtual bool Ready() => true;
        public virtual void Begin() { }
        public virtual void End() { }
        public abstract void Tick();
        public abstract void Draw(Rect a, float W, float H);
        public abstract IEnumerator Script();
        // default: a tall plate to the right of the object, like the safe dial
        public virtual Rect Area(float W, float H) => new Rect(W * 0.58f, H * 0.1f, W * 0.36f, H * 0.72f);
        // 2026-11-24 UI drafts (concept/ui_2026-11-24, read_s1; user: "퍼즐의 직관성과 사용법을 모르겠다"): the numbered
        // steps of the panel at its foot, the current one lit, and the control(s) to touch now outlined
        public virtual string[] Steps => new[] { Help };
        public virtual int Now => 0;
        public virtual string[] Cue => null;
    }

    static Texture2D Load(string res) => Resources.Load<Texture2D>("Story/puzzle/" + res);

    // a self-lit picture in the room for the duration of a panel (2026-11-24 i2i drafts concept/puzzle_2026-11-24: the
    // pinhole's image glows on its own ground glass, the enlarger's on the easel; not only inside the panel)
    static GameObject Glowing(string name, Vector3 pos, Quaternion rot, Vector2 size, Texture tex, float nits)
    {
        var q = GameObject.CreatePrimitive(PrimitiveType.Quad);
        Object.Destroy(q.GetComponent<Collider>());
        q.name = name;
        q.transform.SetPositionAndRotation(pos, rot);
        q.transform.localScale = new Vector3(size.x, size.y, 1f);
        var m = new Material(Shader.Find("HDRP/Lit"));
        m.SetColor("_BaseColor", Color.black);
        m.SetFloat("_Smoothness", 0.2f);
        m.EnableKeyword("_EMISSIVE_COLOR_MAP");
        m.SetTexture("_EmissiveColorMap", tex);
        m.SetColor("_EmissiveColor", Color.white * nits);
        q.GetComponent<Renderer>().material = m;
        q.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        return q;
    }

    static void SetGlow(GameObject q, Texture tex, float nits)
    {
        if (q == null) return;
        var m = q.GetComponent<Renderer>().material;
        m.SetTexture("_EmissiveColorMap", tex);
        m.SetColor("_EmissiveColor", Color.white * nits);
    }

    // ------------------------------------------------------------------ Q1 film rewind (P18, act 1)
    // The rewind release under the camera has to be pressed before the crank turns; cranking a locked spool pulls
    // the film taut ("it would tear") and the turn is lost. Three turns clockwise bring the roll back into the can.
    class Rewind : Panel
    {
        bool released, dragging;
        float turned, lastAngle, against;
        public override string Title => "필름 되감기";
        public override string[] Steps => new[] { "R 버튼 누르기", "크랭크를 시계 방향으로 세 바퀴" };
        public override int Now => released ? 1 : 0;
        public override string[] Cue => released ? new[] { "crank" } : new[] { "release" };
        public override string Help => "버튼 클릭 · 크랭크를 잡고 돌리기 (← →)";
        Rect crank;

        public override void Tick()
        {
            if (solved) return;
            if (m.Clicked("release")) { released = !released; m.Say(released ? "[딸깍, 되감기 버튼이 눌린다]" : "[버튼이 올라온다]", 1.5f); }
            float d = 0f;
            var p = PlayInput.GuiPointer;
            var c = crank.center;
            float ang = Mathf.Atan2(p.y - c.y, p.x - c.x) * Mathf.Rad2Deg;   // GUI y down: increasing = clockwise
            if (PlayInput.GetMouseButtonDown(0) && crank.width > 0 && Vector2.Distance(p, c) < crank.width * 0.75f) { dragging = true; lastAngle = ang; }
            if (!PlayInput.GetMouseButton(0)) dragging = false;
            if (dragging) { d = Mathf.DeltaAngle(lastAngle, ang); lastAngle = ang; }
            if (PlayInput.GetKeyDown(KeyCode.RightArrow) || PlayInput.GetKeyDown(KeyCode.E)) d += 30f;
            if (PlayInput.GetKeyDown(KeyCode.LeftArrow) || PlayInput.GetKeyDown(KeyCode.Q)) d -= 30f;
            if (d == 0f) return;
            if (d < 0)
            {
                against -= d;
                if (against > 120f) { against = 0; m.Say("[크랭크가 헛돈다. 화살표 반대 방향이다]", 2f); }
                return;
            }
            turned += d;
            if (!released && turned > 70f)
            {
                turned = 0f;
                m.Wrong("[필름이 팽팽하게 걸린다. 이대로 돌리면 끊어진다]");
                return;
            }
            if (turned >= 1080f) m.Solved("film_rewound", "[필름이 끝까지 감기고 툭 풀린다]");
        }

        public override void Draw(Rect a, float W, float H)
        {
            // the camera's base plate: frame counter window, the small release button, the crank
            int left = Mathf.Max(0, 24 - Mathf.FloorToInt(turned / 45f));
            var counter = new Rect(a.x + a.width * 0.1f, a.y + H * 0.08f, a.width * 0.3f, H * 0.07f);
            m.Frame(counter, key);
            GUI.Label(counter, left.ToString("00"), m.Text(H, 20f, TextAnchor.MiddleCenter, new Color(0.95f, 0.9f, 0.8f), true));
            GUI.Label(new Rect(counter.x, counter.yMax, counter.width, H * 0.03f), "남은 컷", m.Text(H, 55f));
            var rel = new Rect(a.x + a.width * 0.58f, a.y + H * 0.08f, a.width * 0.3f, H * 0.07f);
            m.Button("release", rel, released ? "R  눌림" : "R  되감기", H, released, 34f);
            float s = Mathf.Min(a.width * 0.62f, H * 0.36f);
            crank = new Rect(a.center.x - s / 2, a.y + H * 0.2f, s, s);
            m.hits["crank"] = crank;
            GUI.color = new Color(0.62f, 0.48f, 0.24f, 0.9f);
            GUI.DrawTexture(crank, Ring(), ScaleMode.StretchToFill);
            // the folding crank arm at its angle, and the arrow it must turn in
            float ang = turned + 90f;
            var c = crank.center;
            var tip = c + new Vector2(Mathf.Cos(ang * Mathf.Deg2Rad), Mathf.Sin(ang * Mathf.Deg2Rad)) * s * 0.38f;
            DrawLine(c, tip, H * 0.012f, new Color(0.85f, 0.8f, 0.7f));
            GUI.color = new Color(0.95f, 0.9f, 0.8f);
            GUI.DrawTexture(new Rect(tip.x - H * 0.018f, tip.y - H * 0.018f, H * 0.036f, H * 0.036f), Texture2D.whiteTexture);
            GUI.color = Color.white;
            GUI.Label(new Rect(crank.xMax - s * 0.1f, crank.y - H * 0.01f, s * 0.6f, H * 0.05f), "시계 방향 ▶", m.Text(H, 46f));
            GUI.Label(new Rect(a.x, crank.yMax + H * 0.005f, a.width, H * 0.035f), "필름은 감겨 있던 방향대로", m.Text(H, 52f, TextAnchor.MiddleCenter, new Color(0.7f, 0.66f, 0.6f)));
        }

        public override IEnumerator Script()
        {
            yield return m.ClickControl("release");
            yield return new WaitForSeconds(0.5f);
            // grab the crank knob and turn it three times clockwise, a quarter turn every ~0.15 s
            var c = crank.center;
            float r = crank.width * 0.38f;
            Vector2 At(float deg) { var g = c + new Vector2(Mathf.Cos(deg * Mathf.Deg2Rad), Mathf.Sin(deg * Mathf.Deg2Rad)) * r; return new Vector2(g.x, Screen.height - g.y); }
            float a0 = turned + 90f;
            PlayInput.SetPointer(At(a0));
            yield return null;
            PlayInput.Press(0); PlayInput.Hold(true);
            yield return null; yield return null;
            for (float d = 0; d <= 1110f && !solved; d += 15f)
            {
                PlayInput.SetPointer(At(a0 + d));
                yield return new WaitForSeconds(0.025f);
            }
            PlayInput.Hold(false);
        }
    }

    static Texture2D ringTex;
    static Texture2D Ring()
    {
        if (ringTex != null) return ringTex;
        const int n = 128;
        ringTex = new Texture2D(n, n, TextureFormat.RGBA32, false);
        for (int y = 0; y < n; y++)
            for (int x = 0; x < n; x++)
            {
                float d = Vector2.Distance(new Vector2(x + 0.5f, y + 0.5f), new Vector2(n / 2f, n / 2f)) / (n / 2f);
                float a = d < 0.92f && d > 0.84f ? 1f : d < 0.84f ? 0.18f : 0f;
                ringTex.SetPixel(x, y, new Color(1, 1, 1, a));
            }
        ringTex.Apply();
        return ringTex;
    }

    static void DrawLine(Vector2 a, Vector2 b, float w, Color c)
    {
        var m0 = GUI.matrix;
        float ang = Mathf.Atan2(b.y - a.y, b.x - a.x) * Mathf.Rad2Deg;
        GUIUtility.RotateAroundPivot(ang, a);
        GUI.color = c;
        GUI.DrawTexture(new Rect(a.x, a.y - w / 2, Vector2.Distance(a, b), w), Texture2D.whiteTexture);
        GUI.matrix = m0;
        GUI.color = Color.white;
    }

    // ------------------------------------------------------------------ Q3 mixing (cylinder at the chemical shelf, act 2)
    // The labels on the bottles (D-09) give each bath's dilution: developer 1:1, stop 1:19, fixer 1:4. Pick the bottle,
    // measure stock and water into the 20-part cylinder, pour. The cylinder then holds that bath until a tray takes it.
    class Mix : Panel
    {
        int chem = -1, stock, water;
        static readonly string[] Names = { "현상", "정지", "정착", "수세" };
        static readonly int[] Water = { 1, 19, 4 };
        static readonly string[] Flags = { "mix_dev", "mix_stop", "mix_fix" };
        Texture2D[] labels;
        public override string Title => "계량 실린더 — 희석";
        public override string[] Steps => new[] { "약품 병 고르기", "라벨 비율대로 원액·물 맞추기", "붓기" };
        public override int Now => chem < 0 ? 0 : stock > 0 && water == stock * Water[chem] ? 2 : 1;
        public override string[] Cue => Now == 0 ? new[] { "bottle0", "bottle1", "bottle2" } : Now == 1 ? new[] { stock == 0 ? "stock+" : "water+" } : new[] { "pour" };
        public override string Help => "병 고르기 · 원액/물 눈금 · 붓기";
        public override Rect Area(float W, float H) => new Rect(W * 0.18f, H * 0.08f, W * 0.64f, H * 0.74f);
        public override void Begin() => labels = Enumerable.Range(1, 4).Select(i => Load("bottle_" + i)).ToArray();

        public override void Tick()
        {
            if (solved) return;
            for (int i = 0; i < 4; i++)
                if (m.Clicked("bottle" + i))
                {
                    if (i == 3) { m.Say("[수세는 생수병 물을 그대로 쓴다]", 2f); continue; }
                    chem = i; stock = 0; water = 0;
                }
            if (m.Clicked("stock+") && stock + water < 20) stock++;
            if (m.Clicked("stock-") && stock > 0) stock--;
            if (m.Clicked("water+") && stock + water < 20) water++;
            if (m.Clicked("water-") && water > 0) water--;
            if (m.Clicked("water+5")) water = Mathf.Min(water + 5, 20 - stock);   // 3rd blind agent: 19 single clicks for 1:19
            if (m.Clicked("empty")) { stock = 0; water = 0; }
            if (m.Clicked("pour"))
            {
                if (chem < 0) { m.Say("[먼저 약품 병을 고른다]", 2f); return; }
                if (stock > 0 && water == stock * Water[chem])
                {
                    foreach (var f in Flags) GameState.Unset(f);
                    m.Solved(Flags[chem], $"[실린더에 {Names[chem]}액 {stock}:{water}]", 1.2f);
                }
                else { m.Wrong("[라벨에 적힌 비율과 다르다. 실린더를 비운다]"); stock = 0; water = 0; }
            }
        }

        public override void Draw(Rect a, float W, float H)
        {
            float lw = a.width * 0.13f, lh = lw * 1.45f, gap = a.width * 0.02f;
            for (int i = 0; i < 4; i++)
            {
                var r = new Rect(a.x + gap * 2 + i * (lw + gap), a.y + H * 0.08f, lw, lh);
                m.Picture("bottle" + i, r, labels != null ? labels[i] : null, chem == i, null, H);
            }
            // the cylinder: 20 marks, stock darker at the bottom, water above
            var cyl = new Rect(a.x + a.width * 0.72f, a.y + H * 0.08f, a.width * 0.1f, a.height * 0.66f);
            m.Frame(cyl, key);
            float unit = cyl.height / 20f;
            GUI.color = new Color(0.45f, 0.3f, 0.12f, 0.95f);
            GUI.DrawTexture(new Rect(cyl.x + 2, cyl.yMax - stock * unit, cyl.width - 4, stock * unit), Texture2D.whiteTexture);
            GUI.color = new Color(0.55f, 0.62f, 0.66f, 0.8f);
            GUI.DrawTexture(new Rect(cyl.x + 2, cyl.yMax - (stock + water) * unit, cyl.width - 4, water * unit), Texture2D.whiteTexture);
            GUI.color = new Color(0.85f, 0.8f, 0.7f, 0.7f);
            for (int i = 1; i < 20; i++)
                GUI.DrawTexture(new Rect(cyl.x, cyl.yMax - i * unit, cyl.width * (i % 5 == 0 ? 0.45f : 0.25f), 1), Texture2D.whiteTexture);
            GUI.color = Color.white;
            var big = m.Text(H, 22f, TextAnchor.MiddleCenter, new Color(0.95f, 0.9f, 0.8f), true);
            float bx = a.x + gap * 2, by = a.y + H * 0.08f + lh + H * 0.05f, bw = a.width * 0.09f, bh = H * 0.065f;
            GUI.Label(new Rect(bx, by, a.width * 0.16f, bh), "원액", big);
            m.Button("stock-", new Rect(bx + a.width * 0.16f, by, bw, bh), "−", H);
            GUI.Label(new Rect(bx + a.width * 0.16f + bw, by, bw * 1.2f, bh), stock.ToString(), big);
            m.Button("stock+", new Rect(bx + a.width * 0.16f + bw * 2.2f, by, bw, bh), "+", H);
            by += bh + H * 0.02f;
            GUI.Label(new Rect(bx, by, a.width * 0.16f, bh), "물", big);
            m.Button("water-", new Rect(bx + a.width * 0.16f, by, bw, bh), "−", H);
            GUI.Label(new Rect(bx + a.width * 0.16f + bw, by, bw * 1.2f, bh), water.ToString(), big);
            m.Button("water+", new Rect(bx + a.width * 0.16f + bw * 2.2f, by, bw, bh), "+", H);
            m.Button("water+5", new Rect(bx + a.width * 0.16f + bw * 3.3f, by, bw * 1.1f, bh), "+5", H);
            by += bh + H * 0.04f;
            m.Button("empty", new Rect(bx, by, a.width * 0.2f, bh), "비우기", H, false, 36f);
            m.Button("pour", new Rect(bx + a.width * 0.24f, by, a.width * 0.26f, bh), "붓기", H, false, 30f);
            GUI.Label(new Rect(cyl.x - a.width * 0.05f, cyl.yMax + H * 0.005f, cyl.width + a.width * 0.1f, H * 0.035f),
                      chem >= 0 ? Names[chem] + "  " + stock + " : " + water : "—", m.Text(H, 46f));
        }

        // which bath the scripted player mixes next: the first tray still empty that needs the cylinder
        public override IEnumerator Script()
        {
            int c = !GameState.Has("tray0_filled") ? 0 : !GameState.Has("tray1_filled") ? 1 : 2;
            yield return m.ClickControl("bottle" + c, 0.9f);           // reads the label
            yield return m.ClickControl("stock+");
            for (int i = 0; i < Water[c]; i++) yield return m.ClickControl("water+", 0.12f);
            yield return m.ClickControl("pour", 0.5f);
        }
    }

    // ------------------------------------------------------------------ Q5 pinhole (P26, act 2)
    // The home-made pinhole camera's ground glass shows what is in front of it, upside down (the sketch's crossing
    // arrows). Turned the right way up, something glints between the folds of the large-format camera's bellows.
    class Pinhole : Panel
    {
        Camera cam;
        RenderTexture rt;
        int rot = 180;
        float upright = -1;
        Vector2 glint;
        public override string Title => "핀홀 카메라 — 간유리";
        public override string[] Steps => new[] { "◀ ▶ 로 간유리 돌리기", "상이 바로 서면 끝" };
        public override string[] Cue => new[] { "right", "left" };
        public override string Help => "간유리를 돌려 보기";
        public override Rect Area(float W, float H) => new Rect(W * 0.62f, H * 0.1f, W * 0.33f, H * 0.62f);

        public override void Begin()
        {
            var kit = GameObject.Find("HOT_P26_diy_camera_kit");
            var target = GameObject.Find("HOT_F11_large_format_camera");
            if (kit == null || target == null) return;
            var tb = target.GetComponent<Hotspot>().bounds;
            var go = new GameObject("PinholeCam");
            cam = go.AddComponent<Camera>();
            go.AddComponent<HDAdditionalCameraData>();
            var from = kit.transform.position + Vector3.up * 0.12f;
            go.transform.SetPositionAndRotation(from, Quaternion.LookRotation(tb.center - from));
            cam.fieldOfView = 42f;
            cam.nearClipPlane = 0.05f;
            rt = new RenderTexture(640, 480, 24);
            cam.targetTexture = rt;
            // the ground glass on the face of the box that looks at the player
            var hs = kit.GetComponent<Hotspot>();
            var kb = hs.bounds;
            var toEye = hs.inspectPosition - kb.center; toEye.y = 0; toEye.Normalize();
            float depth = Mathf.Abs(toEye.x) > Mathf.Abs(toEye.z) ? kb.extents.x : kb.extents.z;
            float side = Mathf.Min(kb.size.y, Mathf.Abs(toEye.x) > Mathf.Abs(toEye.z) ? kb.size.z : kb.size.x) * 0.5f;
            glass = Glowing("PinholeGlass", kb.center + toEye * (depth + 0.004f), Quaternion.LookRotation(-toEye), new Vector2(side * 4f / 3f, side), rt, 4f);
            var v = cam.WorldToViewportPoint(tb.center + Vector3.up * tb.extents.y * 0.1f);
            glint = new Vector2(v.x, 1f - v.y);
        }

        GameObject glass;

        public override void End()
        {
            if (cam != null) Object.Destroy(cam.gameObject);
            if (glass != null) Object.Destroy(glass);
            if (rt != null) rt.Release();
        }

        public override void Tick()
        {
            if (solved) return;
            if (m.Clicked("left")) rot = (rot + 270) % 360;
            if (m.Clicked("right")) rot = (rot + 90) % 360;
            if (rot == 0 && upright < 0) upright = Time.time;
            if (rot != 0) upright = -1;
            if (glass != null)
            {
                var e = glass.transform.eulerAngles;
                glass.transform.rotation = Quaternion.LookRotation(glass.transform.forward) * Quaternion.Euler(0, 0, rot);
            }
            if (upright > 0 && Time.time - upright > 0.9f) m.Solved("pinhole_seen", "[상을 바로 세우니 벨로우즈 주름 사이에서 뭔가 반짝인다]", 2.4f);
        }

        public override void Draw(Rect a, float W, float H)
        {
            float h = Mathf.Min(a.width * 0.86f * 0.75f, a.height * 0.58f), w = h / 0.75f;
            var r = new Rect(a.center.x - w / 2, a.y + H * 0.07f, w, h);
            GUI.DrawTexture(new Rect(r.x - 3, r.y - 3, r.width + 6, r.height + 6), edge);
            var m0 = GUI.matrix;
            GUIUtility.RotateAroundPivot(rot, r.center);
            // ground glass: dim, a little warm and grainy
            GUI.color = new Color(0.78f, 0.74f, 0.66f, 1f);
            if (rt != null) GUI.DrawTexture(r, rt, ScaleMode.StretchToFill);
            GUI.matrix = m0;
            GUI.color = new Color(1f, 1f, 1f, 0.25f);
            GUI.DrawTexture(new Rect(r.center.x - 0.5f, r.y, 1, r.height), Texture2D.whiteTexture);
            GUI.DrawTexture(new Rect(r.x, r.center.y - 0.5f, r.width, 1), Texture2D.whiteTexture);
            if (rot == 0 && upright > 0)
            {
                float k = Mathf.Clamp01((Time.time - upright) * 2f) * (0.6f + 0.4f * Mathf.Sin(Time.time * 9f));
                var g = new Vector2(r.x + glint.x * r.width, r.y + glint.y * r.height);
                GUI.color = new Color(1f, 0.92f, 0.7f, k);
                GUI.DrawTexture(new Rect(g.x - H * 0.02f, g.y - H * 0.02f, H * 0.04f, H * 0.04f), Ring());
            }
            GUI.color = Color.white;
            float bw = a.width * 0.36f, bh = H * 0.065f, by = r.yMax + H * 0.025f;
            m.Button("left", new Rect(a.center.x - bw - a.width * 0.02f, by, bw, bh), "◀ 돌리기", H, false, 40f);
            m.Button("right", new Rect(a.center.x + a.width * 0.02f, by, bw, bh), "돌리기 ▶", H, false, 40f);
        }

        public override IEnumerator Script()
        {
            yield return new WaitForSeconds(0.8f);                   // stares at the upside-down room
            yield return m.ClickControl("right", 0.6f);
            yield return m.ClickControl("right", 0.6f);
            yield return new WaitForSeconds(1.5f);
        }
    }

    // ------------------------------------------------------------------ Q6 board 1 (planning wall, end of act 2)
    // Four of the six surveillance photos go next to the father's timetable lines (D-13): home, bus stop, office,
    // convenience store. The other two are of no fixed place. When it holds, the red rings on the contact sheet read
    // "7 — 같은 시간": every day the same time, the same place.
    class Board1 : Panel
    {
        Texture2D[] photos;
        readonly int[] slot = { -1, -1, -1, -1 };
        int pick = -1;
        static readonly string[] Lines = { "07:40  집 출발", "07:52  정류장 버스", "08:30  회사 도착", "19:30  편의점 — 술" };
        static readonly int[] Answer = { 2, 0, 4, 3 };            // surv_3 gate, surv_1 bus stop, surv_5 office, surv_4 store
        public override string Title => "계획 벽 — 시간표와 사진";
        public override string[] Steps => new[] { "왼쪽 사진 하나 고르기", "그 장소의 시간 칸에 놓기" };
        public override int Now => pick < 0 ? 0 : 1;
        public override string[] Cue
        {
            get
            {
                if (pick >= 0) { for (int k = 0; k < 4; k++) if (slot[k] < 0) return new[] { "slot" + k }; return null; }
                for (int k = 0; k < 6; k++) if (!slot.Contains(k)) return new[] { "photo" + k };
                return null;
            }
        }
        public override string Help => "사진 고르기 → 시간표 칸 클릭";
        public override Rect Area(float W, float H) => new Rect(W * 0.06f, H * 0.06f, W * 0.88f, H * 0.76f);
        public override void Begin() => photos = Enumerable.Range(1, 6).Select(i => Load("surv_" + i)).ToArray();

        public override void Tick()
        {
            if (solved) return;
            for (int i = 0; i < 6; i++) if (m.Clicked("photo" + i)) pick = pick == i ? -1 : i;
            for (int s = 0; s < 4; s++)
                if (m.Clicked("slot" + s))
                {
                    if (pick >= 0) { for (int k = 0; k < 4; k++) if (slot[k] == pick) slot[k] = -1; slot[s] = pick; pick = -1; }
                    else slot[s] = -1;
                }
            if (slot.All(x => x >= 0))
            {
                if (Enumerable.Range(0, 4).All(s => slot[s] == Answer[s])) m.Solved("board1_done", "[빨간 동그라미. 7일, 같은 시간]", 2.6f);
                else
                {
                    for (int s = 0; s < 4; s++) if (slot[s] != Answer[s]) slot[s] = -1;
                    m.Wrong("[안 맞는 칸이 있다]");
                }
            }
        }

        public override void Draw(Rect a, float W, float H)
        {
            float pw = a.width * 0.14f, ph = pw * 0.68f, gx = a.width * 0.015f;
            for (int i = 0; i < 6; i++)
            {
                var r = new Rect(a.x + a.width * 0.04f + (i % 3) * (pw + gx), a.y + H * 0.08f + (i / 3) * (ph + H * 0.05f), pw, ph);
                bool used = slot.Contains(i);
                GUI.color = used ? new Color(1, 1, 1, 0.35f) : Color.white;
                m.Picture("photo" + i, r, photos?[i], pick == i, null, H);
            }
            GUI.color = Color.white;
            float sx = a.x + a.width * 0.52f;
            float sh = Mathf.Min(a.width * 0.2f * 0.62f, (a.height - H * 0.16f - 3 * H * 0.015f) / 4f), sw = sh / 0.62f;
            var lab = m.Text(H, 34f, TextAnchor.MiddleLeft, new Color(0.92f, 0.86f, 0.74f));
            for (int s = 0; s < 4; s++)
            {
                float y = a.y + H * 0.08f + s * (sh + H * 0.015f);
                GUI.Label(new Rect(sx, y, a.width * 0.2f, sh), Lines[s], lab);
                var r = new Rect(sx + a.width * 0.21f, y, sw, sh);
                m.Picture("slot" + s, r, slot[s] >= 0 ? photos?[slot[s]] : null, false, null, H);
            }
            GUI.Label(new Rect(a.x + a.width * 0.04f, a.y + H * 0.08f + 2 * (ph + H * 0.05f), a.width * 0.45f, H * 0.12f),
                      "출퇴근 — 평일 (아버지)", m.Text(H, 40f, TextAnchor.UpperLeft, new Color(0.7f, 0.66f, 0.6f)));
        }

        public override IEnumerator Script()
        {
            for (int s = 0; s < 4; s++)
            {
                yield return m.ClickControl("photo" + Answer[s], 0.9f);
                yield return m.ClickControl("slot" + s, 0.5f);
            }
            yield return new WaitForSeconds(0.5f);
        }
    }

    // ------------------------------------------------------------------ Q7 enlarger (F05, act 3)
    // The pieced film on the easel: wide open (f/2.8) only a thin slice is sharp; stopped down to f/11 and focused to
    // the back of the table, the hospital receipt and the memo behind the cup become readable. f/16 is too dark.
    class Enlarger : Panel
    {
        Texture2D[] levels;
        int f;
        float focus = 0.12f, sharpSince = -1;
        static readonly string[] F = { "2.8", "4", "5.6", "8", "11", "16" };
        static readonly int[] DofMin = { 3, 2, 2, 1, 0, 0 };
        static readonly float[] Tol = { 0.02f, 0.03f, 0.04f, 0.06f, 0.09f, 0.11f };
        static readonly float[] Light = { 1f, 1f, 0.97f, 0.92f, 0.85f, 0.38f };
        const float Target = 0.64f;
        public override string Title => "확대기 — 조리개와 초점";
        public override string[] Steps => new[] { "조리개 조이기 (숫자가 클수록 조임)", "초점 링을 끌어 선명하게" };
        public override int Now => f >= 4 ? 1 : 0;
        public override string[] Cue => f >= 4 ? new[] { "focus" } : new[] { "f5", "f4", "f3" };
        public override string Help => "조리개 클릭 · 초점 링 끌기 (← →)";
        public override Rect Area(float W, float H) => new Rect(W * 0.6f, H * 0.06f, W * 0.36f, H * 0.76f);
        GameObject easel, beam;

        public override void Begin()
        {
            levels = Enumerable.Range(0, 6).Select(i => Load("table_" + i)).ToArray();
            var hot = GameObject.Find("HOT_F05_enlarger");
            if (hot == null) return;
            var b = hot.GetComponent<Hotspot>().bounds;
            var toEye = hot.GetComponent<Hotspot>().inspectPosition - b.center; toEye.y = 0; toEye.Normalize();
            // the baseboard: the bottom of the enlarger, a little toward the viewer from the column
            var at = new Vector3(b.center.x, b.min.y + 0.03f, b.center.z) + toEye * Mathf.Min(b.extents.x, b.extents.z) * 0.15f;
            // lie on the baseboard's real top (a ray down from under the head)
            foreach (var h in Physics.RaycastAll(new Vector3(at.x, b.min.y + 0.12f, at.z), Vector3.down, 0.3f, ~0, QueryTriggerInteraction.Ignore)
                                     .OrderBy(h => h.distance))
            {
                var part = h.collider.GetComponent<HotspotPart>();
                if (part != null && part.owner == hot.GetComponent<Hotspot>()) { at.y = h.point.y + 0.004f; break; }
            }
            easel = Glowing("EnlargerEasel", at, Quaternion.LookRotation(Vector3.down, toEye), new Vector2(0.27f, 0.18f), levels[Level()], 2.5f);
            beam = new GameObject("EnlargerBeam");
            beam.transform.SetPositionAndRotation(new Vector3(at.x, b.max.y - 0.25f, at.z), Quaternion.LookRotation(Vector3.down));
            var l = beam.AddComponent<Light>();
            beam.AddComponent<HDAdditionalLightData>();
            l.type = LightType.Spot; l.color = new Color(1f, 0.98f, 0.94f); l.spotAngle = 38f; l.innerSpotAngle = 20f; l.range = 1.6f;
            l.lightUnit = UnityEngine.Rendering.LightUnit.Lumen; l.intensity = 260f; l.shadows = LightShadows.None;
        }

        public override void End()
        {
            if (easel != null) Object.Destroy(easel);
            if (beam != null) Object.Destroy(beam);
        }

        int shownLevel = -1, shownF = -1;

        int Level()
        {
            float err = Mathf.Max(0f, Mathf.Abs(focus - Target) - Tol[f]);
            return Mathf.Clamp(Mathf.RoundToInt(Mathf.Max(err * 28f, DofMin[f])), 0, 5);
        }

        Rect bar;

        public override void Tick()
        {
            if (solved) return;
            for (int i = 0; i < 6; i++) if (m.Clicked("f" + i)) f = i;
            if (Level() != shownLevel || f != shownF)
            {
                shownLevel = Level(); shownF = f;
                if (levels != null) SetGlow(easel, levels[shownLevel], 2.5f * Light[f]);
                if (beam != null) beam.GetComponent<Light>().intensity = 260f * Light[f];
            }
            if (PlayInput.GetMouseButton(0) && bar.width > 0)
            {
                var p = PlayInput.GuiPointer;
                if (p.y > bar.y - bar.height && p.y < bar.yMax + bar.height && p.x > bar.x - 10 && p.x < bar.xMax + 10)
                    focus = Mathf.Clamp01((p.x - bar.x) / bar.width);
            }
            if (PlayInput.GetKeyDown(KeyCode.RightArrow)) focus = Mathf.Clamp01(focus + 0.04f);
            if (PlayInput.GetKeyDown(KeyCode.LeftArrow)) focus = Mathf.Clamp01(focus - 0.04f);
            bool ok = Level() == 0 && f == 4;
            if (Level() == 0 && f == 5 && sharpSince < 0) { m.Say("[너무 어둡다. 글씨가 안 보인다]", 2f); sharpSince = -2; }
            if (!ok) { if (sharpSince > 0) sharpSince = -1; return; }
            if (sharpSince < 0) sharpSince = Time.time;
            if (Time.time - sharpSince > 1.2f) m.Solved("enlarger_focused", "[식탁 뒤쪽이 선명해진다. 깨진 컵, 병원 영수증, 메모]", 3.2f);
        }

        public override void Draw(Rect a, float W, float H)
        {
            // a close look at the easel (the proof on the baseboard in the room is the same picture)
            float ih = Mathf.Min(a.width * 0.9f / 1.5f, a.height * 0.4f), iw = ih * 1.5f;
            var img = new Rect(a.center.x - iw / 2f, a.y + H * 0.065f, iw, ih);
            GUI.DrawTexture(new Rect(img.x - 3, img.y - 3, img.width + 6, img.height + 6), edge);
            float k = Light[f];
            GUI.color = new Color(k, k, k, 1f);
            var t = levels != null ? levels[Level()] : null;
            if (t != null) GUI.DrawTexture(img, t, ScaleMode.ScaleAndCrop);
            GUI.color = Color.white;
            float cx = a.x + a.width * 0.05f, cw = a.width * 0.9f, bh = H * 0.05f;
            float fy = img.yMax + H * 0.015f;
            GUI.Label(new Rect(cx, fy, cw, H * 0.035f), "조리개", m.Text(H, 42f));
            for (int i = 0; i < 6; i++)
                m.Button("f" + i, new Rect(cx + (i % 3) * (cw / 3 + 1), fy + H * 0.04f + (i / 3) * (bh + 4), cw / 3 - 2, bh), "f/" + F[i], H, f == i, 40f);
            float by = fy + H * 0.04f + 2 * (bh + 4) + H * 0.01f;
            GUI.Label(new Rect(cx, by, cw, H * 0.035f), "초점 링", m.Text(H, 42f));
            bar = new Rect(cx, by + H * 0.05f, cw, H * 0.018f);
            m.hits["focus"] = new Rect(bar.x, bar.y - bar.height * 2, bar.width, bar.height * 5);
            m.Frame(bar, key);
            GUI.color = new Color(0.62f, 0.48f, 0.24f);
            GUI.DrawTexture(new Rect(bar.x + focus * bar.width - H * 0.012f, bar.y - H * 0.015f, H * 0.024f, bar.height + H * 0.03f), Texture2D.whiteTexture);
            GUI.color = Color.white;
            GUI.Label(new Rect(cx, bar.yMax + H * 0.012f, cw, H * 0.03f), "앞                    뒤", m.Text(H, 52f));
        }

        public override IEnumerator Script()
        {
            yield return m.ClickControl("f4", 0.8f);
            // drag the ring from where it is toward the back, a little past, then back (a person overshoots)
            var r = bar;
            Vector2 P(float u) => new Vector2(r.x + u * r.width, Screen.height - r.center.y);
            PlayInput.SetPointer(P(focus));
            yield return new WaitForSeconds(0.3f);
            PlayInput.Press(0); PlayInput.Hold(true);
            yield return null;
            for (float u = focus; u < Target + 0.12f; u += 0.02f) { PlayInput.SetPointer(P(u)); yield return new WaitForSeconds(0.05f); }
            for (float u = Target + 0.12f; u > Target; u -= 0.02f) { PlayInput.SetPointer(P(u)); yield return new WaitForSeconds(0.08f); }
            PlayInput.SetPointer(P(Target));
            yield return null;
            PlayInput.Hold(false);
            yield return new WaitForSeconds(2f);
        }
    }

    // ------------------------------------------------------------------ Q8 tape speed (recorder P03, act 3)
    // The spliced cassette ④ only says what it says at the right speed: too fast a shrill shouting, too slow a drone.
    // At 4.8 cm/s a few rough words, then a long silence and a sigh.
    class Tape : Panel
    {
        int speed = 2;
        float playing = -1, playEnd;
        int step;
        static readonly string[] S = { "2.4", "4.8", "9.5" };
        public override string Title => "카세트 녹음기 — 속도";
        public override string[] Steps => new[] { "재생 속도 고르기", "▶ 재생으로 들어 보기", "말이 들리는 속도 찾기" };
        public override int Now => playing > 0 ? 2 : picked ? 1 : 0;
        public override string[] Cue => playing > 0 ? null : picked ? new[] { "play" } : new[] { "s0", "s1", "s2" };
        bool picked;
        public override string Help => "속도 고르기 · 재생";
        public override bool Ready() => GameState.Has("cassette4_spliced");

        // the level meter's small warm glow on the recorder while the tape runs (i2i draft tape/film_s1)
        Light meter;
        public override void Begin()
        {
            var hot = GameObject.Find("HOT_P03_cassette_recorder");
            if (hot == null) return;
            var hs = hot.GetComponent<Hotspot>();
            var toEye = hs.inspectPosition - hs.bounds.center; toEye.y = 0; toEye.Normalize();
            var go = new GameObject("RecorderMeter");
            go.transform.position = hs.bounds.center + toEye * (hs.bounds.extents.magnitude * 0.6f);
            meter = go.AddComponent<Light>();
            go.AddComponent<HDAdditionalLightData>();
            meter.type = LightType.Point; meter.color = new Color(1f, 0.62f, 0.3f); meter.range = 0.5f;
            meter.lightUnit = UnityEngine.Rendering.LightUnit.Lumen; meter.intensity = 0f; meter.shadows = LightShadows.None;
        }
        public override void End() { if (meter != null) Object.Destroy(meter.gameObject); }

        public override void Tick()
        {
            if (solved) return;
            for (int i = 0; i < 3; i++) if (m.Clicked("s" + i) && playing < 0) { speed = i; picked = true; }
            if (m.Clicked("play") && playing < 0)
            {
                playing = Time.time; step = 0;
                playEnd = speed == 1 ? 9.5f : 3f;
                if (speed == 2) m.Say("[빨라진 고함 소리. 알아들을 수 없다]", 3f);
                if (speed == 0) m.Say("[늘어진 저음. 웅웅거리기만 한다]", 3f);
            }
            if (meter != null) meter.intensity = playing < 0 ? 0f : 6f + 5f * Mathf.PerlinNoise(Time.time * (speed == 1 ? 3f : 9f), 0.3f) * (speed == 1 && step == 2 ? 0.15f : 1f);
            if (playing < 0) return;
            float t = Time.time - playing;
            if (speed == 1)
            {
                if (step == 0) { m.Say("[거친 목소리 몇 마디]", 2.2f); step = 1; }
                if (step == 1 && t > 2.2f) { m.Say("[긴 침묵. 테이프만 돌아간다]", 4.5f); step = 2; }
                if (step == 2 && t > 6.8f) { m.Say("[한숨]", 2f); step = 3; }
            }
            if (t > playEnd)
            {
                playing = -1;
                if (speed == 1) m.Solved("cassette4_heard", "[딸깍, 테이프가 끝난다]", 1.5f);
                else m.Wrong("[딸깍, 테이프를 되감는다]");
            }
        }

        public override void Draw(Rect a, float W, float H)
        {
            // the two reels turning, speed with the playback rate
            float rs = a.width * 0.28f;
            float spin = playing > 0 ? (Time.time - playing) * (speed == 0 ? 90f : speed == 1 ? 180f : 360f) : 0f;
            for (int i = 0; i < 2; i++)
            {
                var c = new Vector2(a.x + a.width * (0.3f + 0.4f * i), a.y + H * 0.2f);
                GUI.color = new Color(0.62f, 0.48f, 0.24f, 0.9f);
                GUI.DrawTexture(new Rect(c.x - rs / 2, c.y - rs / 2, rs, rs), Ring());
                var tip = c + new Vector2(Mathf.Cos(spin * Mathf.Deg2Rad), Mathf.Sin(spin * Mathf.Deg2Rad)) * rs * 0.4f;
                DrawLine(c, tip, H * 0.008f, new Color(0.85f, 0.8f, 0.7f));
            }
            GUI.color = Color.white;
            GUI.Label(new Rect(a.x, a.y + H * 0.31f, a.width, H * 0.04f), "카세트 ④ 상담실 (이어 붙임)", m.Text(H, 44f));
            float bw = a.width * 0.26f, bh = H * 0.07f, y = a.y + H * 0.38f;
            for (int i = 0; i < 3; i++)
                m.Button("s" + i, new Rect(a.x + a.width * 0.06f + i * (bw + a.width * 0.04f), y, bw, bh), S[i] + " cm/s", H, speed == i, 40f);
            m.Button("play", new Rect(a.center.x - bw * 0.7f, y + bh + H * 0.04f, bw * 1.4f, bh), playing > 0 ? "■  재생 중" : "▶  재생", H, playing > 0, 32f);
        }

        public override IEnumerator Script()
        {
            // a person tries the speed it is set to first, hears it is wrong, then goes down a step
            yield return m.ClickControl("play", 0.6f);
            for (float t = 0; t < 5f && playing > 0; t += Time.deltaTime) yield return null;
            yield return m.ClickControl("s1", 0.8f);
            yield return m.ClickControl("play", 0.4f);
            for (float t = 0; t < 12f && !solved; t += Time.deltaTime) yield return null;
        }
    }

    // ------------------------------------------------------------------ Q9 board 2 (planning wall, act 3)
    // Five cassettes, the graduation photo and the test strip of his mother's portrait, laid out from the oldest: the
    // way back down the years the acts came up (2026 → 2021) followed forward again. Only after the enlarger and the
    // tape: what they showed belongs in it.
    class Board2 : Panel
    {
        struct Card { public string tex, title, date; }
        static readonly Card[] Cards =
        {
            new Card { tex = "cassette_1", title = "기록 1 · 파열음", date = "26. 05. 07" },
            new Card { tex = "cassette_2", title = "기록 2 · 2층 생활음", date = "25. 11" },
            new Card { tex = "cassette_3", title = "기록 3 · 침묵", date = "24. 08" },
            new Card { tex = "cassette_4", title = "기록 4 · 상담실", date = "21. 05. 14" },
            new Card { tex = "cassette_5", title = "기록 5 · 어머니", date = "20. 10" },
            new Card { tex = "graduation", title = "졸업사진", date = "24. 02" },
            new Card { tex = "test_strips", title = "테스트 스트립", date = "21. 04" },
        };
        static readonly int[] Answer = { 4, 6, 3, 5, 2, 1, 0 };   // oldest first
        static readonly int[] Shown = { 2, 5, 0, 6, 3, 1, 4 };    // laid out mixed up
        readonly List<int> row = new List<int>();
        Texture2D[] tex;
        public override string Title => "계획 벽 — 시간 순서";
        public override string[] Steps => new[] { "카드 아래 날짜 보기", "가장 오래된 것부터 차례로 클릭" };
        public override int Now => row.Count > 0 ? 1 : 0;
        public override string Help => "오래된 것부터 차례로 클릭 · 놓인 칸 클릭: 거기부터 되돌리기";
        public override Rect Area(float W, float H) => new Rect(W * 0.04f, H * 0.06f, W * 0.92f, H * 0.76f);

        public override bool Ready()
        {
            if (GameState.Has("enlarger_focused") && GameState.Has("cassette4_heard")) return true;
            GameState.Raise("board2_early");
            return false;
        }

        public override void Begin() => tex = Cards.Select(c => Load(c.tex)).ToArray();

        public override void Tick()
        {
            if (solved) return;
            for (int i = 0; i < Cards.Length; i++)
                if (m.Clicked("card" + i) && !row.Contains(i)) row.Add(i);
            for (int s = 0; s < row.Count; s++)
                if (m.Clicked("row" + s)) { row.RemoveRange(s, row.Count - s); break; }
            if (row.Count == Cards.Length)
            {
                if (row.SequenceEqual(Answer)) m.Solved("board2_done", "[2020년부터 2026년까지, 한 줄로 이어진다]", 2.6f);
                else { row.Clear(); m.Wrong("[순서가 틀렸다. 처음부터 다시]"); }
            }
        }

        public override void Draw(Rect a, float W, float H)
        {
            float cw = a.width * 0.12f, ch = cw * 0.75f, g = a.width * 0.012f;
            float x0 = a.x + (a.width - 7 * cw - 6 * g) / 2f;
            var small = m.Text(H, 54f);
            for (int k = 0; k < 7; k++)
            {
                int i = Shown[k];
                var r = new Rect(x0 + k * (cw + g), a.y + H * 0.09f, cw, ch);
                GUI.color = row.Contains(i) ? new Color(1, 1, 1, 0.3f) : Color.white;
                m.Picture("card" + i, r, tex?[i], false, Cards[i].date, H);
                GUI.Label(new Rect(r.x - g / 2, r.yMax + 2, cw + g, H * 0.04f), Cards[i].title, small);
            }
            GUI.color = Color.white;
            float ry = a.y + H * 0.09f + ch + H * 0.12f;
            GUI.Label(new Rect(a.x, ry - H * 0.05f, a.width, H * 0.04f), "오래된 것  →  최근", m.Text(H, 40f));
            for (int s = 0; s < 7; s++)
            {
                var r = new Rect(x0 + s * (cw + g), ry, cw, ch);
                if (s < row.Count) m.Picture("row" + s, r, tex?[row[s]], false, Cards[row[s]].date, H);
                else m.Frame(r, key);
            }
        }

        public override IEnumerator Script()
        {
            yield return new WaitForSeconds(1.5f);                    // reads the dates
            foreach (var i in Answer) yield return m.ClickControl("card" + i, 0.7f);
            yield return new WaitForSeconds(0.5f);
        }
    }
}
