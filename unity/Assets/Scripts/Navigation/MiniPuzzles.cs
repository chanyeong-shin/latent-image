using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering.HighDefinition;

// The hands-on puzzles of docs/기획/기획_마스터.md 3장 that one click could not carry (2026-11-24, docs/작업노트/퍼즐_보강_2026-11-24.md):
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
    static Font pen;

    // 2026-11-24 generated panel art (user: "생성 이미지로 패널"): each panel is a close-up picture of the real thing
    // (assets/concept/panel_art_2026-11-24, drawn from a layout guide so its parts sit where the controls are), and the
    // controls are spots on that picture. N() maps the guide's fractions to the picture on screen.
    public Rect art;
    readonly Dictionary<string, Texture2D> arts = new Dictionary<string, Texture2D>();
    Rect N(float x0, float y0, float x1, float y1) => new Rect(art.x + x0 * art.width, art.y + y0 * art.height, (x1 - x0) * art.width, (y1 - y0) * art.height);
    static Rect SquareArea(float W, float H) => new Rect(W - H * 0.68f - W * 0.03f, H * 0.08f, H * 0.68f, H * 0.68f);
    static Rect WideArea(float W, float H) => new Rect(W / 2f - H * 0.53f, H * 0.08f, H * 1.06f, H * 0.707f);
    float lastTouch, opened; bool hinted;

    // a spot on the picture: hit-tested, a soft amber edge when the pointer is on it, a firm one when it is set
    void Hot(string id, Rect r, bool on = false)
    {
        hits[id] = r;
        bool over = Over(id);
        if (!over && !on) return;
        SoftUI.Light(r, on ? 0.32f : 0.2f);   // light falling on it, not a frame (2026-11-24: "테두리 짜치잖아")
    }

    // words written on the picture: dark ink on paper, or light letters with a shadow on dark parts
    void Ink(Rect r, string text, float H, float size, bool onPaper, TextAnchor anchor = TextAnchor.MiddleCenter, bool bold = false)
    {
        var st = Text(H, size, anchor, onPaper ? new Color(0.1f, 0.08f, 0.07f) : new Color(0.95f, 0.9f, 0.82f), bold);
        // 2026-11-28 (user feedback 6: "종이에는 글씨체 폰트"): words on paper in a pen hand (Nanum Pen Script, OFL)
        if (onPaper)
        {
            if (pen == null) pen = Resources.Load<Font>("Fonts/NanumPenScript-Regular");
            if (pen != null) { st.font = pen; st.fontStyle = FontStyle.Normal; st.fontSize = (int)(st.fontSize * 1.3f); }
        }
        if (!onPaper)
        {
            var sh = Text(H, size, anchor, new Color(0, 0, 0, 0.85f), bold);
            GUI.Label(new Rect(r.x + 1.5f, r.y + 1.5f, r.width, r.height), text, sh);
        }
        GUI.Label(r, text, st);
    }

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
        if (f.StartsWith("mini_") && panel == null && !gating) StartCoroutine(OpenPanel(f.Substring(5)));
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

    bool gating;   // a memory is playing before the panel (B-3 before the first mix)
    IEnumerator OpenPanel(string name)
    {
        // 2026-11-28 B-3: the mixing is what the mother showed. If the player reaches the bottles before the sink's
        // memory has played, it plays first, then the panel opens
        // (B-2 the same for the film camera's rewind, 2026-11-28)
        string mem = name == "mix" ? "b3" : name == "rewind" ? "b2" : name == "enlarger" ? "a4" : name == "tape" ? "v48" : null;
        if (mem != null && MemoryScene.Instance != null && !GameState.Has("mem_" + mem))
        {
            gating = true;
            for (float t = 0; t < 1.5f && insp.Busy; t += Time.deltaTime) yield return null;
            yield return MemoryScene.Instance.Play(mem, false);
            gating = false;
        }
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
        p.live = true; opened = lastTouch = Time.time; hinted = false;                                           // only now: Update must not see a half-open panel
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
        if (PlayInput.GetMouseButtonDown(0) || PlayInput.GetMouseButton(0)) lastTouch = Time.time;
        if (!hinted && !panel.solved && Time.time - opened > 25f && Time.time - lastTouch > 8f) { hinted = true; GameState.Raise("hint_" + panel.name); }
        panel.Tick();
    }

    // ---- what panels call
    bool Clicked(string id) => PlayInput.GetMouseButtonDown(0) && hits.TryGetValue(id, out var r) && r.Contains(PlayInput.GuiPointer);
    bool Over(string id) => hits.TryGetValue(id, out var r) && r.Contains(PlayInput.GuiPointer);
    // a [bracketed] text is a sound or action caption; anything else is his own line (2026-11-26)
    void Say(string caption, float s = 2.5f)
    {
        if (flow == null) return;
        if (caption.StartsWith("[")) flow.Caption(caption, s); else flow.Mutter(caption);
    }
    void Shake() => shake = 0.4f;

    // a wrong try: the panel shakes; the second time a short line of his points at where the answer is
    void Wrong(string caption)
    {
        Shake();
        fails.TryGetValue(panel.name, out var n);
        fails[panel.name] = ++n;
        // 2026-11-26 blind agent round 2: the hint waited behind the wrong line and came after the solve.
        // From the second miss the hint is the line (it says where the answer is)
        if (n >= 2) GameState.Raise("hint_" + panel.name);
        else Say(caption, 2.5f);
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
        // 2026-11-24 ("잡스러운 설명이 너무 많아", "사용법은 대놓고 알려주는 게 아니라 직관적이거나 힌트"): the panel is the
        // picture alone on a soft shadow. No title, no steps, no how-to; the glow on the part to touch comes only after
        // a while without progress, and later a line of his (hint_<panel>)
        SoftUI.Shade(area, 0.7f, H * 0.035f);
        if (panel.Art != null)
        {
            if (!arts.TryGetValue(panel.Art, out var tex)) arts[panel.Art] = tex = Resources.Load<Texture2D>("Story/puzzle/panel_" + panel.Art);
            art = area;
            if (tex != null) GUI.DrawTexture(art, tex, ScaleMode.StretchToFill);
        }
        panel.Draw(area, W, H);
        GUI.color = Color.white;
        if (Time.time - lastTouch > 8f) DrawCue(panel.Cue, H);
    }

    static readonly Color Amber = new Color(1f, 0.72f, 0.3f);

    // the steps along the foot of the panel: done ones dimmed with a tick, the current one amber, the rest grey
    void DrawSteps(Rect area, float H)
    {
        var steps = panel.Steps;
        int now = panel.solved ? steps.Length : Mathf.Clamp(panel.Now, 0, steps.Length - 1);
        float y = area.yMax - H * 0.058f, h = H * 0.045f;
        var parts = new List<string>();
        for (int i = 0; i < steps.Length; i++)
        {
            string num = ((char)(0x2460 + i)).ToString();   // circled 1, 2, 3
            string col = i < now ? "#8a8278" : i == now ? "#ffb84d" : "#b8b0a4";
            string txt = i < now ? num + " " + steps[i] + " \u2713" : num + " " + steps[i];
            parts.Add(i == now ? "<color=" + col + "><b>" + txt + "</b></color>" : "<color=" + col + ">" + txt + "</color>");
        }
        var st = Text(H, 44f, TextAnchor.MiddleCenter);
        st.richText = true; st.wordWrap = false;
        string line = string.Join("  →  ", parts);
        // one line across the panel: the words shrink to fit a narrow panel instead of wrapping over each other
        float avail = area.width * 0.96f;
        while (st.fontSize > H / 80f && st.CalcSize(new GUIContent(line)).x > avail) st.fontSize--;
        GUI.Label(new Rect(area.x + area.width * 0.02f, y, avail, h), line, st);
        // leaving goes to the title bar's right end
        GUI.Label(new Rect(area.x, area.y + H * 0.008f, area.width * 0.97f, H * 0.05f), "우클릭: 그만두기", Text(H, 64f, TextAnchor.MiddleRight, new Color(0.6f, 0.57f, 0.52f)));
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
            float o = H * 0.006f;
            SoftUI.Light(r, 0.12f + 0.2f * (a - 0.1f));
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
        // 2026-11-24 UI drafts (assets/concept/ui_2026-11-24, read_s1; user: "퍼즐의 직관성과 사용법을 모르겠다"): the numbered
        // steps of the panel at its foot, the current one lit, and the control(s) to touch now outlined
        public virtual string[] Steps => new[] { Help };
        public virtual string Art => null;
        public virtual int Now => 0;
        public virtual string[] Cue => null;
    }

    static Texture2D Load(string res) => Resources.Load<Texture2D>("Story/puzzle/" + res);

    // a self-lit picture in the room for the duration of a panel (2026-11-24 i2i drafts assets/concept/puzzle_2026-11-24: the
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
        public override string Art => "rewind";
        public override Rect Area(float W, float H) => SquareArea(W, H);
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
                if (against > 120f) { against = 0; m.Say("[크랭크가 헛돈다]", 2f); }
                return;
            }
            turned += d;
            if (!released && turned > 70f)
            {
                turned = 0f;
                m.Wrong("이대로 돌리면 끊어져..");
                return;
            }
            if (turned >= 1080f) m.Solved("film_rewound", "[필름이 끝까지 감기고 툭 풀린다]");
        }

        public override void Draw(Rect a, float W, float H)
        {
            // the camera's top plate (panel_rewind): counter window, release button, the rewind knob with its crank
            int left = Mathf.Max(0, 24 - Mathf.FloorToInt(turned / 45f));
            var counter = m.N(0.12f, 0.10f, 0.40f, 0.26f);
            m.Ink(counter, left.ToString("00"), H, 16f, false, TextAnchor.MiddleCenter, true);
            var rel = m.N(0.62f, 0.10f, 0.82f, 0.30f);
            m.Hot("release", rel, released);
            if (released) { GUI.color = new Color(0, 0, 0, 0.35f); GUI.DrawTexture(new Rect(rel.x + rel.width * 0.2f, rel.y + rel.height * 0.2f, rel.width * 0.6f, rel.height * 0.6f), Ring()); GUI.color = Color.white; }
            m.Ink(rel, "R", H, 22f, false, TextAnchor.MiddleCenter, true);
            crank = m.N(0.22f, 0.38f, 0.78f, 0.94f);
            m.hits["crank"] = crank;
            // the folded-out crank arm at its angle, a knob at its end
            float s = crank.width, ang = turned + 90f;
            var c = crank.center;
            var tip = c + new Vector2(Mathf.Cos(ang * Mathf.Deg2Rad), Mathf.Sin(ang * Mathf.Deg2Rad)) * s * 0.36f;
            DrawLine(c + new Vector2(2, 3), tip + new Vector2(2, 3), H * 0.016f, new Color(0, 0, 0, 0.5f));
            DrawLine(c, tip, H * 0.014f, new Color(0.82f, 0.82f, 0.8f));
            GUI.color = new Color(0.12f, 0.12f, 0.13f);
            GUI.DrawTexture(new Rect(tip.x - H * 0.02f, tip.y - H * 0.02f, H * 0.04f, H * 0.04f), Ring());
            GUI.color = new Color(0.85f, 0.85f, 0.82f);
            GUI.DrawTexture(new Rect(tip.x - H * 0.012f, tip.y - H * 0.012f, H * 0.024f, H * 0.024f), Texture2D.whiteTexture);
            GUI.color = Color.white;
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
        public override Rect Area(float W, float H) => WideArea(W, H);
        public override string Art => "mix";
        public override void Begin() => labels = Enumerable.Range(1, 4).Select(i => Load("bottle_" + i)).ToArray();

        public override void Tick()
        {
            if (solved) return;
            for (int i = 0; i < 4; i++)
                if (m.Clicked("bottle" + i))
                {
                    if (i == 3) { m.Say("수세는 생수를 그대로 쓰면 돼.", 2f); continue; }
                    chem = i; stock = 0; water = 0;
                }
            // 2026-11-26 user feedback 5: the measures moved before a bottle was chosen. Nothing moves until one is
            if (chem < 0)
            {
                foreach (var id in new[] { "stock+", "stock-", "water+", "water-", "water+5", "empty", "pour" })
                    if (m.Clicked(id)) { m.Say("약품 병부터 골라야지.", 2f); break; }
                return;
            }
            if (m.Clicked("stock+") && stock + water < 20) stock++;
            if (m.Clicked("stock-") && stock > 0) stock--;
            if (m.Clicked("water+") && stock + water < 20) water++;
            if (m.Clicked("water-") && water > 0) water--;
            if (m.Clicked("water+5")) water = Mathf.Min(water + 5, 20 - stock);   // 3rd blind agent: 19 single clicks for 1:19
            if (m.Clicked("empty")) { stock = 0; water = 0; }
            if (m.Clicked("pour"))
            {
                if (stock > 0 && water == stock * Water[chem])
                {
                    foreach (var f in Flags) GameState.Unset(f);
                    m.Solved(Flags[chem], $"[실린더에 {Names[chem]}액 {stock}:{water}]", 1.2f);
                }
                else { m.Wrong("라벨 비율이랑 달라.. 다시 하자."); stock = 0; water = 0; }
            }
        }

        public override void Draw(Rect a, float W, float H)
        {
            // the bench (panel_mix): three stock bottles and the water, the cylinder, a work card for the measures
            float[] bx0 = { 0.04f, 0.18f, 0.32f, 0.46f }, bx1 = { 0.16f, 0.30f, 0.44f, 0.56f };
            string[] tag = { "현상  1 : 1", "정지  1 : 19", "정착  1 : 4", "수세  물" };
            for (int i = 0; i < 4; i++)
            {
                var r = m.N(bx0[i], i == 3 ? 0.22f : 0.12f, bx1[i], 0.62f);
                m.Hot("bottle" + i, r, chem == i);
                // written on the bottle's own blank paper label in the picture (the water bottle: under it)
                var lab = i < 3 ? new Rect(r.x + r.width * 0.12f, r.y + r.height * 0.34f, r.width * 0.76f, r.height * 0.36f)
                                : new Rect(r.x - r.width * 0.2f, r.yMax + H * 0.004f, r.width * 1.4f, H * 0.032f);
                string[] nm = { "현상", "정지", "정착", "수세" }, ratio = { "1 : 1", "1 : 19", "1 : 4", "물" };
                if (i < 3)
                {
                    m.Ink(new Rect(lab.x, lab.y, lab.width, lab.height * 0.55f), nm[i], H, 40f, true, TextAnchor.LowerCenter, true);
                    m.Ink(new Rect(lab.x, lab.y + lab.height * 0.5f, lab.width, lab.height * 0.5f), ratio[i], H, 46f, true, TextAnchor.UpperCenter, false);
                }
                else m.Ink(lab, nm[i] + " · " + ratio[i], H, 50f, false);
            }
            // the cylinder's glass: stock darker at the bottom, water above, 20 marks
            var cyl = m.N(0.715f, 0.10f, 0.805f, 0.88f);
            float unit = cyl.height / 20f;
            GUI.color = new Color(0.45f, 0.28f, 0.1f, 0.85f);
            GUI.DrawTexture(new Rect(cyl.x, cyl.yMax - stock * unit, cyl.width, stock * unit), Texture2D.whiteTexture);
            GUI.color = new Color(0.6f, 0.72f, 0.78f, 0.55f);
            GUI.DrawTexture(new Rect(cyl.x, cyl.yMax - (stock + water) * unit, cyl.width, water * unit), Texture2D.whiteTexture);
            GUI.color = Color.white;
            // 2026-11-26 blind agent round 2: which bottle was picked did not show. The cylinder carries its name
            if (chem >= 0) m.Ink(new Rect(cyl.x - cyl.width * 0.4f, cyl.y + H * 0.03f, cyl.width * 1.8f, H * 0.045f), Names[chem] + "액", H, 40f, false);
            // (no words under the cylinder: the two layers in the glass show it)
            // the work card: stock and water with − / +, empty and pour (stamps on paper)
            var card = m.N(0.04f, 0.70f, 0.62f, 0.95f);
            float rowH = card.height * 0.42f, cx = card.x + card.width * 0.03f, bw = card.width * 0.085f;
            for (int k = 0; k < 2; k++)
            {
                float y = card.y + card.height * 0.06f + k * rowH;
                string id = k == 0 ? "stock" : "water";
                m.Ink(new Rect(cx, y, card.width * 0.14f, rowH), k == 0 ? "원액" : "물", H, 34f, true, TextAnchor.MiddleLeft, true);
                var minus = new Rect(cx + card.width * 0.14f, y + rowH * 0.12f, bw, rowH * 0.76f);
                var plus = new Rect(minus.xMax + bw * 1.1f, minus.y, bw, minus.height);
                m.Hot(id + "-", minus); m.Hot(id + "+", plus);
                m.Ink(minus, "\u2212", H, 26f, true, TextAnchor.MiddleCenter, true);
                m.Ink(new Rect(minus.xMax, minus.y, bw * 1.1f, minus.height), (k == 0 ? stock : water).ToString(), H, 28f, true, TextAnchor.MiddleCenter, true);
                m.Ink(plus, "+", H, 26f, true, TextAnchor.MiddleCenter, true);
                if (k == 1) { var p5 = new Rect(plus.xMax + bw * 0.3f, minus.y, bw * 1.2f, minus.height); m.Hot("water+5", p5); m.Ink(p5, "+5", H, 32f, true, TextAnchor.MiddleCenter, true); }
            }
            var empty = new Rect(card.x + card.width * 0.62f, card.y + card.height * 0.1f, card.width * 0.34f, card.height * 0.36f);
            var pour = new Rect(empty.x, empty.yMax + card.height * 0.08f, empty.width, empty.height);
            m.Hot("empty", empty); m.Hot("pour", pour);
            m.Ink(empty, "비우기", H, 34f, true, TextAnchor.MiddleCenter, false);
            GUI.color = new Color(0.55f, 0.12f, 0.08f, 0.85f);
            GUI.DrawTexture(new Rect(pour.x, pour.y, pour.width, Mathf.Max(2f, H * 0.003f)), Texture2D.whiteTexture);
            GUI.DrawTexture(new Rect(pour.x, pour.yMax - Mathf.Max(2f, H * 0.003f), pour.width, Mathf.Max(2f, H * 0.003f)), Texture2D.whiteTexture);
            GUI.color = Color.white;
            m.Ink(pour, "붓기", H, 30f, true, TextAnchor.MiddleCenter, true);
        }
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
        public override Rect Area(float W, float H) => SquareArea(W, H);
        public override string Art => "pinhole";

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
            if (upright > 0 && Time.time - upright > 0.9f) m.Solved("pinhole_seen", "[상을 바로 세우자, 대형 카메라 주름 사이에 열쇠가 비친다]", 3.2f);
        }

        public override void Draw(Rect a, float W, float H)
        {
            // the box's back (panel_pinhole): the ground glass in its frame, a brass knob each side below
            var glassR = m.N(0.19f, 0.13f, 0.81f, 0.67f);
            float h = Mathf.Min(glassR.height, glassR.width * 0.75f), w = h / 0.75f;
            var r = new Rect(glassR.center.x - w / 2, glassR.center.y - h / 2, w, h);
            var m0 = GUI.matrix;
            GUIUtility.RotateAroundPivot(rot, r.center);
            GUI.color = new Color(0.82f, 0.78f, 0.68f, 0.92f);                  // ground glass: dim, warm, a little flat
            if (rt != null) GUI.DrawTexture(r, rt, ScaleMode.StretchToFill);
            GUI.matrix = m0;
            GUI.color = new Color(1f, 1f, 1f, 0.2f);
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
            var l = m.N(0.12f, 0.76f, 0.34f, 0.96f); var rr = m.N(0.66f, 0.76f, 0.88f, 0.96f);
            m.Hot("left", l); m.Hot("right", rr);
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
        public override Rect Area(float W, float H) => WideArea(W, H);
        public override string Art => "board1";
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
                if (Enumerable.Range(0, 4).All(s => slot[s] == Answer[s])) m.Solved("board1_done", "[빨간 동그라미. 매일 같은 시간, 같은 자리]", 2.6f);
                else
                {
                    for (int s = 0; s < 4; s++) if (slot[s] != Answer[s]) slot[s] = -1;
                    m.Wrong("어딘가 안 맞아..");
                }
            }
        }

        public override void Draw(Rect a, float W, float H)
        {
            // the cork board (panel_board1): six prints pinned on the left, the timetable card with four empty boxes
            for (int i = 0; i < 6; i++)
            {
                float x0 = 0.05f + (i % 3) * 0.155f, y0 = 0.10f + (i / 3) * 0.38f;
                var r = m.N(x0 + 0.006f, y0 + 0.01f, x0 + 0.134f, y0 + 0.29f);
                bool used = slot.Contains(i);
                GUI.color = used ? new Color(1, 1, 1, 0.3f) : Color.white;
                if (photos != null && photos[i] != null) GUI.DrawTexture(r, photos[i], ScaleMode.ScaleAndCrop);
                GUI.color = Color.white;
                m.Hot("photo" + i, r, pick == i);
            }
            m.Ink(m.N(0.62f, 0.035f, 0.94f, 0.095f), "출퇴근 — 평일", H, 40f, true, TextAnchor.MiddleLeft, true);
            for (int s = 0; s < 4; s++)
            {
                float y0 = 0.10f + s * 0.215f;
                // written just above the card's pencil line (on it, it read as crossed out)
                m.Ink(m.N(0.585f, y0, 0.80f, y0 + 0.08f), Lines[s], H, 46f, true, TextAnchor.LowerLeft, true);
                var r = m.N(0.80f, y0, 0.94f, y0 + 0.17f);
                if (slot[s] >= 0 && photos != null) GUI.DrawTexture(r, photos[slot[s]], ScaleMode.ScaleAndCrop);
                m.Hot("slot" + s, r);
            }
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
        public override string[] Cue => f >= 4 ? new[] { "focus" } : new[] { "fring" };
        public override string Help => "조리개 클릭 · 초점 링 끌기 (← →)";
        public override Rect Area(float W, float H) => SquareArea(W, H);
        public override string Art => "enlarger";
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
            if (Level() == 0 && f == 5 && sharpSince < 0) { m.Say("심도가 얕아.. 뒤쪽 글씨가 뭉개지잖아.", 2f); sharpSince = -2; }
            if (!ok) { if (sharpSince > 0) sharpSince = -1; return; }
            if (sharpSince < 0) sharpSince = Time.time;
            if (Time.time - sharpSince > 1.2f) m.Solved("enlarger_focused", "[식탁 뒤쪽이 선명해진다. 깨진 컵, 병원 영수증 — 환자 서도윤]", 3.2f);
        }

        public override void Draw(Rect a, float W, float H)
        {
            // the easel with the projected print, the lens' aperture ring, the focus knob (panel_enlarger)
            var paper = m.N(0.14f, 0.09f, 0.86f, 0.43f);
            float ih = Mathf.Min(paper.height, paper.width / 1.5f), iw = ih * 1.5f;
            var img = new Rect(paper.center.x - iw / 2, paper.center.y - ih / 2, iw, ih);
            float k = Light[f];
            GUI.color = new Color(k, k, k, 1f);
            var t = levels != null ? levels[Level()] : null;
            if (t != null) GUI.DrawTexture(img, t, ScaleMode.ScaleAndCrop);
            GUI.color = Color.white;
            var ring = m.N(0.06f, 0.54f, 0.94f, 0.70f);
            m.hits["fring"] = ring;
            for (int i = 0; i < 6; i++)
            {
                var r = new Rect(ring.x + i * ring.width / 6f, ring.y, ring.width / 6f, ring.height);
                m.Hot("f" + i, r, f == i);
                m.Ink(r, F[i], H, 30f, false, TextAnchor.MiddleCenter, f == i);
            }
            var knob = m.N(0.06f, 0.78f, 0.94f, 0.92f);
            bar = new Rect(knob.x + knob.width * 0.04f, knob.center.y - H * 0.006f, knob.width * 0.92f, H * 0.012f);
            m.hits["focus"] = knob;
            float px = bar.x + focus * bar.width;
            // (no marker: the print getting sharp is the only feedback)
            GUI.color = Color.white;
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
        public override string[] Cue => playing > 0 ? null : picked ? new[] { "play" } : new[] { "speed" };
        bool picked;
        public override string Help => "속도 고르기 · 재생";
        public override bool Ready() => GameState.Has("cassette4_spliced");
        public override Rect Area(float W, float H) => SquareArea(W, H);
        public override string Art => "tape";
        Texture2D[] hubs; float reelAng;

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
                if (speed == 2) m.Say("[빠르게 감기는 기계음. 알아들을 수 없다]", 3f);
                if (speed == 0) m.Say("[늘어진 저음. 웅웅거리기만 한다]", 3f);
            }
            if (meter != null) meter.intensity = playing < 0 ? 0f : 6f + 5f * Mathf.PerlinNoise(Time.time * (speed == 1 ? 3f : 9f), 0.3f) * (speed == 1 && step == 2 ? 0.15f : 1f);
            if (playing < 0) return;
            float t = Time.time - playing;
            if (speed == 1)
            {
                if (step == 0) { m.Say("[상담사: \"그날 사진 이야기를 조금만 더 해볼까요?\"]", 3.2f); step = 1; }
                if (step == 1 && t > 3.2f) { m.Say("[긴 침묵. 테이프만 돌아간다]", 4.5f); step = 2; }
                if (step == 2 && t > 7.7f) { m.Say("[얕은 한숨 소리]", 1.8f); step = 3; }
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
            // the recorder's front (panel_tape): the cassette window with its two hubs, the speed switch, PLAY
            var win = m.N(0.12f, 0.08f, 0.88f, 0.46f);
            // the reels keep the angle they stopped at (they used to snap back when the tape ended)
            if (playing > 0 && Event.current.type == EventType.Repaint) reelAng += Time.deltaTime * (speed == 0 ? 90f : speed == 1 ? 180f : 360f);
            float spin = reelAng;
            // the picture's own two reel hubs, cut out (panel_tape_hubL/R) and turned in place: the old drawn spokes
            // sat off the hubs and looked pasted on (2026-11-24: "카세트 돌아가는 것도 이상함")
            if (hubs == null) hubs = new[] { Load("panel_tape_hubL"), Load("panel_tape_hubR") };
            float[] hx = { 0.322f, 0.674f };
            for (int i = 0; i < 2; i++)
            {
                var hr = m.N(hx[i] - 0.078f, 0.285f - 0.078f, hx[i] + 0.078f, 0.285f + 0.078f);
                var m0 = GUI.matrix;
                GUIUtility.RotateAroundPivot(spin, hr.center);
                if (hubs[i] != null) GUI.DrawTexture(hr, hubs[i], ScaleMode.StretchToFill);
                GUI.matrix = m0;
            }
            var sw = m.N(0.10f, 0.54f, 0.90f, 0.68f);
            m.hits["speed"] = sw;
            for (int i = 0; i < 3; i++)
            {
                var r = new Rect(sw.x + i * sw.width / 3f, sw.y, sw.width / 3f, sw.height);
                m.Hot("s" + i, r, speed == i);
                m.Ink(new Rect(r.x, sw.y - H * 0.034f, r.width, H * 0.032f), S[i], H, 34f, false, TextAnchor.MiddleCenter, speed == i);
            }
            var play = m.N(0.32f, 0.76f, 0.68f, 0.92f);
            m.Hot("play", play, playing > 0);
            m.Ink(play, playing > 0 ? "\u25A0" : "\u25B6", H, 30f, true, TextAnchor.MiddleCenter, true);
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
            new Card { tex = "cassette_1", title = "기록 1 · 파열음", date = "25. 05. 07" },   // 2026-11-28: the B-1 night (흐름 0장)
            new Card { tex = "cassette_2", title = "기록 2 · 2층 생활음", date = "25. 11" },
            new Card { tex = "cassette_3", title = "기록 3 · 침묵", date = "24. 08" },
            new Card { tex = "cassette_4", title = "기록 4 · 상담실", date = "21. 05. 14" },
            new Card { tex = "cassette_5", title = "기록 5 · 어머니", date = "20. 10" },
            new Card { tex = "graduation", title = "졸업사진", date = "21. 02" },
            new Card { tex = "test_strips", title = "테스트 스트립", date = "21. 04" },
        };
        static readonly int[] Answer = { 4, 5, 6, 3, 2, 0, 1 };   // oldest first: 20.10, 21.02, 21.04, 21.05.14, 24.08, 25.05.07, 25.11
        static readonly int[] Shown = { 2, 5, 0, 6, 3, 1, 4 };    // laid out mixed up
        readonly List<int> row = new List<int>();
        Texture2D[] tex;
        public override string Title => "계획 벽 — 시간 순서";
        public override string[] Steps => new[] { "카드 아래 날짜 보기", "가장 오래된 것부터 차례로 클릭" };
        public override int Now => row.Count > 0 ? 1 : 0;
        public override string Help => "오래된 것부터 차례로 클릭 · 놓인 칸 클릭: 거기부터 되돌리기";
        public override Rect Area(float W, float H) => WideArea(W, H);
        public override string Art => "board2";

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
                if (row.SequenceEqual(Answer)) m.Solved("board2_done", "[2020년부터 2026년까지, 하나의 선으로 이어진다]", 2.6f);
                else { row.Clear(); m.Wrong("순서가 안 맞아.."); }
            }
        }

        // a photo fills its card; a cassette label (wide) sits whole across the middle of the card instead of being
        // cropped to its blank centre (2026-11-25 recompare: the five cassette cards read as empty paper)
        static void DrawCard(Rect r, Texture t)
        {
            if (t.width > t.height * 1.5f) GUI.DrawTexture(new Rect(r.x + r.width * 0.04f, r.y, r.width * 0.92f, r.height), t, ScaleMode.ScaleToFit);
            else GUI.DrawTexture(r, t, ScaleMode.ScaleAndCrop);
        }

        public override void Draw(Rect a, float W, float H)
        {
            // the cork board (panel_board2): seven cards pinned in a row, the red string with seven empty boxes
            for (int k = 0; k < 7; k++)
            {
                int i = Shown[k];
                float x0 = 0.035f + k * 0.135f;
                var r = m.N(x0 + 0.005f, 0.09f, x0 + 0.115f, 0.33f);
                GUI.color = row.Contains(i) ? new Color(1, 1, 1, 0.3f) : Color.white;
                if (tex != null && tex[i] != null) DrawCard(r, tex[i]);
                GUI.color = Color.white;
                m.Hot("card" + i, m.N(x0, 0.08f, x0 + 0.12f, 0.40f));
                m.Ink(m.N(x0, 0.33f, x0 + 0.12f, 0.365f), Cards[i].date, H, 44f, true, TextAnchor.MiddleCenter, true);
                // the cassette label already says "기록 N"; under it only what it is (2026-11-25 recompare: "기록 2·2층
                // 생활음" ran past the card's edge)
                var t = Cards[i].title; int dot = t.IndexOf(" · ");
                m.Ink(m.N(x0 - 0.006f, 0.362f, x0 + 0.126f, 0.40f), dot >= 0 ? t.Substring(dot + 3) : t, H, 70f, true);
            }
            for (int s = 0; s < 7; s++)
            {
                float x0 = 0.035f + s * 0.135f;
                var r = m.N(x0 + 0.005f, 0.71f, x0 + 0.115f, 0.91f);
                if (s < row.Count && tex != null) DrawCard(r, tex[row[s]]);
                if (s < row.Count) m.Ink(new Rect(r.x, r.yMax - H * 0.03f, r.width, H * 0.03f), Cards[row[s]].date, H, 50f, false);
                if (s < row.Count) m.Hot("row" + s, r);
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
