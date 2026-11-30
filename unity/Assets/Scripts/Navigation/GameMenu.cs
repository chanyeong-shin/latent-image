using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;

// Title menu, pause menu (Esc) and settings (2026-11-23, user: "per the plan there should be a title with a
// '게임 시작' menu"). 기획_마스터 5장: after ending A '게임 시작' disappears from the title.
// Settings (mouse sensitivity, brightness, volume) are kept in PlayerPrefs.
public class GameMenu : MonoBehaviour
{
    public static float MenuTop = 0.66f;      // the first title line's centre (was 0.58 before the title block)
    public GameFlow flow;
    public PlayerWalker walker;
    public InspectController insp;

    public bool Paused { get; private set; }
    public bool InSettings => page == Page.Settings;
    enum Page { Main, Settings }
    Page page = Page.Main;
    int hover = -1;

    float sens, bright, vol;
    Volume brightVol;
    Exposure brightExp;
    float baseEv = 4.2f;

    void Awake()
    {
        if (flow == null) flow = GetComponent<GameFlow>();
        if (walker == null) walker = GetComponent<PlayerWalker>();
        if (insp == null) insp = GetComponent<InspectController>();
        sens = PlayerPrefs.GetFloat("opt_sensitivity", 2f);
        bright = PlayerPrefs.GetFloat("opt_brightness", 0f);
        vol = PlayerPrefs.GetFloat("opt_volume", 1f);
        foreach (var v in FindObjectsByType<Volume>(FindObjectsSortMode.None))
            if (v.isGlobal && v.sharedProfile != null && v.sharedProfile.TryGet<Exposure>(out var e) && e.fixedExposure.overrideState)
                baseEv = e.fixedExposure.value;
        var go = new GameObject("BrightnessVolume");
        go.transform.SetParent(transform, false);
        brightVol = go.AddComponent<Volume>();
        brightVol.isGlobal = true;
        brightVol.priority = 5f;        // under the inspect eye-adjust (10), which adds its own +1 EV on top
        var prof = ScriptableObject.CreateInstance<VolumeProfile>();
        brightExp = prof.Add<Exposure>(true);
        brightExp.mode.Override(ExposureMode.Fixed);
        brightVol.profile = prof;
        Apply();
    }

    void Apply()
    {
        walker.mouseSensitivity = sens;
        brightExp.fixedExposure.Override(baseEv - bright);   // lower EV = brighter picture
        AudioListener.volume = vol;
        PlayerPrefs.SetFloat("opt_sensitivity", sens);
        PlayerPrefs.SetFloat("opt_brightness", bright);
        PlayerPrefs.SetFloat("opt_volume", vol);
    }

    void Update()
    {
        if (!PlayInput.GetKeyDown(KeyCode.Escape)) return;
        if (flow.TitleOpen) { page = Page.Main; activeRow = -1; return; }
        if (Paused) { Resume(); return; }
        // Esc leaves an inspect view first (InspectController); only while walking freely does it pause
        if (insp.enabled && insp.Current == null && !insp.Busy && !flow.OverlayUp) Pause();
        // 3판 (2026-11-29 first run): Flow3 holds the controls for up to 40 s at a time (prologue on black, the film
        // on the light box, the fork, the endings) and Esc did nothing there. The menu opens in a held moment too;
        // time stands still under it and Flow3 takes the controls back when it closes (Flow3.LateUpdate).
        else if (GameFlow.UseFlow3 && Flow3.Instance != null && Flow3.Instance.Holding && insp.Current == null && !insp.Busy) Pause();
    }

    void Pause()
    {
        Paused = true;
        page = Page.Main;
        Time.timeScale = 0f;
        flow.SetControl(false);
    }

    void Resume()
    {
        Paused = false;
        Time.timeScale = 1f;
        flow.SetControl(true);
    }

    void Quit()
    {
#if UNITY_EDITOR
        UnityEditor.EditorApplication.isPlaying = false;
#else
        Application.Quit();
#endif
    }

    // ------------------------------------------------------------------ drawing
    // 3판 a-02 (시안 1). Title: '설정' opens three rows over the dimmed room; on the '밝기' row the room behind is the
    // game's first picture (the dark room seen from the steel door) and the dim lifts, so the brightness is set by
    // looking at it. '음량' ticks at each step, as loud as that step. In the game Esc opens only the right third:
    // the same three rows and 계속하기 / 타이틀로 / 종료; the left stays the stopped game. One amber dot, left of the
    // row or word under the pointer. No explaining lines, no numbers, no frames.
    void OnGUI()
    {
        if (GameFlow.HideOverlay) return;
        bool want = flow.TitleOpen && page == Page.Settings && activeRow == 1;
        if (want != doorPreview) { doorPreview = want; flow.TitlePreviewDoor(want); }
        if (!flow.TitleOpen && !Paused) return;
        GUI.depth = -10;
        float W = Screen.width, H = Screen.height;
        if (Event.current.type == EventType.Repaint) { hoverNow = -1; }
        if (Paused) { DrawPause(W, H); return; }
        GUI.color = Color.white;
        if (page == Page.Settings) { DrawSettings(W, H); return; }

        var items = new System.Collections.Generic.List<(string label, System.Action act)>();
        if (flow.LastEnding != "A") items.Add(("게임 시작", () => flow.StartGame()));
        items.Add(("설정", () => page = Page.Settings));
        items.Add(("종료", Quit));
        // 3판 a-01: the three lines at 58 / 66 / 74 % of the height, coming up at 5.0 s
        bool t3 = GameFlow.UseFlow3;
        menuAlpha = flow.TitleMenuAlpha;
        if (menuAlpha <= 0.01f) return;
        // 2026-11-30: the new title block (title_block.png) fills the upper half; the menu sits lower under it
        float step = t3 ? H * 0.08f : H * 0.065f, y0 = t3 ? H * MenuTop - step / 2f : H * 0.6f;
        // over the light print of the title the white words need a soft dark ground (2026-11-24)
        if (flow.PrintAlpha > 0.01f) SoftUI.Shade(new Rect(W * 0.42f, y0 + step * 0.1f, W * 0.16f, step * (items.Count - 0.2f)), 0.55f * flow.PrintAlpha, H * 0.04f);
        for (int i = 0; i < items.Count; i++)
            if (MenuItem(new Rect(W * 0.35f, y0 + i * step, W * 0.3f, step), items[i].label, i)) items[i].act();
    }

    static Vector2 Ptr => PlayInput.Scripted ? PlayInput.GuiPointer : Event.current.mousePosition;      // the scripted player points too
    public void OpenSettings() { page = Page.Settings; }
    float menuAlpha = 1f;
    int hoverNow = -1, activeRow = -1, litRow = 0;
    Page litPage;
    bool doorPreview;
    bool MenuItem(Rect r, string text, int idx, float size = 0f)
    {
        bool over = r.Contains(Ptr);
        if (over && Event.current.type == EventType.Repaint) { hover = idx; hoverNow = idx; }
        // 2026-11-30 대조 a-01: in the 시안 one row is always the chosen one (bright, with the dot), '게임 시작' first,
        // and the pair moves with the pointer. Lit only under the pointer, the menu had no current row at all
        if (over) litRow = idx;
        if (page != litPage) { litPage = page; litRow = 0; }
        bool lit = over || idx == litRow;
        var st = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleCenter, fontSize = (int)(size > 0f ? size : Screen.height / 32f) };
        // 2026-11-28 (user: "타이틀 화면 너무 대충 만든 느낌.. - 글씨 - 이게 문제"): no dashes. The item under the pointer
        // brightens and a small amber dot - the safelight's colour - stands to its left
        GUI.color = lit ? new Color(1f, 0.96f, 0.9f, menuAlpha) : new Color(1, 1, 1, 0.5f * menuAlpha);
        GUI.Label(r, text, st);
        if (lit)
        {
            float tw = st.CalcSize(new GUIContent(text)).x, dot = st.fontSize * 0.32f;
            GUI.color = new Color(1f, 0.7f, 0.28f, 0.95f * menuAlpha);
            GUI.DrawTexture(new Rect(r.center.x - tw / 2f - dot * 3.2f, r.center.y - dot / 2f, dot, dot), DotTex());
        }
        GUI.color = Color.white;
        return over && menuAlpha > 0.6f && Event.current.type == EventType.MouseUp && Event.current.button == 0 && Use();
    }

    static bool Use() { Event.current.Use(); return true; }

    static Texture2D dotTex, sideTex;
    static Texture2D DotTex()
    {
        if (dotTex != null) return dotTex;
        const int n = 32;
        dotTex = new Texture2D(n, n);
        for (int y = 0; y < n; y++)
            for (int x = 0; x < n; x++)
            {
                float d = Vector2.Distance(new Vector2(x + 0.5f, y + 0.5f), new Vector2(n / 2f, n / 2f)) / (n / 2f);
                dotTex.SetPixel(x, y, new Color(1, 1, 1, Mathf.Clamp01((1f - d) * 6f)));
            }
        dotTex.Apply();
        return dotTex;
    }

    // the three rows. cx: where the names are centred, tx..tx+tw: the track (fractions of the width), ys: their heights
    void Rows(float W, float H, float cx, float tx, float tw, float y0, float dy, float fs)
    {
        float before = sens + bright + vol;
        int row = -1;
        sens = Row(0, "마우스 감도", sens, 0.5f, 5f, W, H, cx, tx, tw, y0, fs, ref row);
        bright = Row(1, "밝기", bright, -1f, 1.5f, W, H, cx, tx, tw, y0 + dy, fs, ref row);
        float v0 = vol;
        vol = Mathf.Round(Row(2, "음량", vol, 0f, 1f, W, H, cx, tx, tw, y0 + dy * 2f, fs, ref row) * 12f) / 12f;      // twelve steps
        if (Event.current.type == EventType.Repaint) activeRow = row;
        if (!Mathf.Approximately(before, sens + bright + vol)) Apply();
        if (!Mathf.Approximately(v0, vol)) Sfx.Play("ui_blip", 0.6f);            // 시안 5.6 s: a tick at each step, as loud as the step
    }

    float Row(int idx, string name, float v, float lo, float hi, float W, float H, float cx, float tx, float tw, float y, float fs, ref int row)
    {
        var lab = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleCenter, fontSize = (int)fs };
        var hit = new Rect(W * (cx - 0.09f), H * y - fs * 1.1f, W * (tx + tw - cx + 0.11f), fs * 2.2f);
        bool over = hit.Contains(Ptr) || GUIUtility.hotControl != 0 && activeRow == idx;
        if (over) row = idx;
        GUI.color = new Color(0.91f, 0.886f, 0.84f, over ? 1f : 0.5f);
        GUI.Label(new Rect(W * cx - W * 0.1f, H * y - fs, W * 0.2f, fs * 2f), name, lab);
        if (over)
        {
            float nw = lab.CalcSize(new GUIContent(name)).x, dot = fs * 0.32f;
            GUI.color = new Color(1f, 0.7f, 0.28f, 0.95f);
            GUI.DrawTexture(new Rect(W * cx - nw / 2f - dot * 3.2f, H * y - dot / 2f, dot, dot), DotTex());
        }
        var track = new Rect(W * tx, H * y - 1f, W * tw, Mathf.Max(2f, H * 0.004f));
        GUI.color = new Color(0.91f, 0.886f, 0.84f, 0.35f);
        GUI.DrawTexture(track, Texture2D.whiteTexture);
        float k = Mathf.InverseLerp(lo, hi, v), kn = fs * 0.62f;
        GUI.color = over ? new Color(1f, 0.945f, 0.84f, 1f) : new Color(0.91f, 0.886f, 0.84f, 0.6f);
        GUI.DrawTexture(new Rect(track.x + track.width * k - kn / 2f, H * y - kn / 2f, kn, kn), DotTex());
        GUI.color = Color.white;
        return GUI.HorizontalSlider(new Rect(track.x, H * y - fs, track.width, fs * 2f), v, lo, hi, GUIStyle.none, GUIStyle.none);
    }

    void DrawSettings(float W, float H)
    {
        // on the brightness row the dim lifts so the room behind (the first picture of the game) can be judged
        dim = Mathf.MoveTowards(dim, activeRow == 1 ? 0.12f : 0.6f, Time.unscaledDeltaTime * 2f);
        GUI.color = new Color(0, 0, 0, dim);
        GUI.DrawTexture(new Rect(0, 0, W, H), Texture2D.whiteTexture);
        var head = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleCenter, fontSize = (int)(H * 2.8f / 61.8f) };
        GUI.color = new Color(0.91f, 0.886f, 0.84f, 1f);
        GUI.Label(new Rect(0, H * 0.24f - H * 0.04f, W, H * 0.08f), "설정", head);
        Rows(W, H, 0.33f, 0.45f, 0.25f, 0.40f, 0.12f, H * 2.0f / 61.8f);
        if (GameFlow.UseFlow3)
        {
            // 시나리오 15-10: the ending he reached stays after the game is closed; '처음부터' forgets it and starts in
            // a fresh room. Asked once more before it is done (the second press does it). No explaining line.
            if (MenuItem(new Rect(W * 0.4f, H * 0.73f - H * 0.03f, W * 0.2f, H * 0.06f), resetAsked ? "처음부터?" : "처음부터", 98, H * 1.7f / 61.8f))
            {
                if (!resetAsked) resetAsked = true;
                else
                {
                    resetAsked = false;
                    Flow3.ForgetEnding();
                    PlayerPrefs.Save();
                    Time.timeScale = 1f; Paused = false; page = Page.Main; activeRow = -1;
                    flow.BackToTitle();
                    return;
                }
            }
        }
        if (MenuItem(new Rect(W * 0.4f, H * 0.82f - H * 0.03f, W * 0.2f, H * 0.06f), "돌아가기", 99, H * 2.0f / 61.8f)) { PlayerPrefs.Save(); resetAsked = false; page = Page.Main; activeRow = -1; }
    }
    bool resetAsked; float dim = 0.6f;

    // the game stopped: the right third only (시안 9.2 s). The left is the picture as it was.
    void DrawPause(float W, float H)
    {
        if (sideTex == null)
        {
            sideTex = new Texture2D(64, 1, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
            for (int x = 0; x < 64; x++) sideTex.SetPixel(x, 0, new Color(0, 0, 0, Mathf.Clamp01(x / 63f / 0.32f)));
            sideTex.Apply();
        }
        GUI.color = new Color(1, 1, 1, 0.95f);
        GUI.DrawTexture(new Rect(W * 0.52f, 0, W * 0.48f, H), sideTex);
        menuAlpha = 1f;
        var head = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleCenter, fontSize = (int)(H * 2.6f / 61.8f) };
        GUI.color = new Color(0.91f, 0.886f, 0.84f, 1f);
        GUI.Label(new Rect(W * 0.64f, H * 0.16f - H * 0.04f, W * 0.36f, H * 0.08f), "설정", head);
        Rows(W, H, 0.72f, 0.79f, 0.16f, 0.30f, 0.10f, H * 1.8f / 61.8f);
        float fs = H * 2.0f / 61.8f;
        if (MenuItem(new Rect(W * 0.72f, H * 0.66f - H * 0.035f, W * 0.2f, H * 0.07f), "계속하기", 10, fs)) { PlayerPrefs.Save(); Resume(); }
        if (MenuItem(new Rect(W * 0.72f, H * 0.74f - H * 0.035f, W * 0.2f, H * 0.07f), "타이틀로", 11, fs)) { PlayerPrefs.Save(); Time.timeScale = 1f; Paused = false; flow.BackToTitle(); }
        if (MenuItem(new Rect(W * 0.72f, H * 0.82f - H * 0.035f, W * 0.2f, H * 0.07f), "종료", 12, fs)) Quit();
    }
}
