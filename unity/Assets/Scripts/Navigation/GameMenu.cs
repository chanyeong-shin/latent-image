using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;

// Title menu, pause menu (Esc) and settings (2026-11-23, user: "per the plan there should be a title with a
// '게임 시작' menu"). 기획_마스터 5장: after ending A '게임 시작' disappears from the title.
// Settings (mouse sensitivity, brightness, volume) are kept in PlayerPrefs.
public class GameMenu : MonoBehaviour
{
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
        if (flow.TitleOpen) { page = Page.Main; return; }
        if (Paused) { if (page == Page.Settings) page = Page.Main; else Resume(); return; }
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
    void OnGUI()
    {
        if (GameFlow.HideOverlay) return;
        if (!flow.TitleOpen && !Paused) return;
        GUI.depth = -10;
        float W = Screen.width, H = Screen.height;
        if (Paused)
        {
            GUI.color = new Color(0, 0, 0, 0.72f);
            GUI.DrawTexture(new Rect(0, 0, W, H), Texture2D.whiteTexture);
            GUI.color = new Color(1, 1, 1, 0.5f);
            var head = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleCenter, fontSize = (int)(H / 30) };
            GUI.Label(new Rect(0, H * 0.26f, W, H * 0.06f), "일시정지", head);
        }
        GUI.color = Color.white;
        if (page == Page.Settings) { DrawSettings(W, H); return; }

        var items = new System.Collections.Generic.List<(string label, System.Action act)>();
        if (flow.TitleOpen)
        {
            if (flow.LastEnding != "A") items.Add(("게임 시작", () => flow.StartGame()));
            items.Add(("설정", () => page = Page.Settings));
            items.Add(("종료", Quit));
        }
        else
        {
            items.Add(("계속하기", Resume));
            items.Add(("설정", () => page = Page.Settings));
            items.Add(("타이틀로", () => { Time.timeScale = 1f; Paused = false; flow.BackToTitle(); }));
            items.Add(("종료", Quit));
        }
        // 3판 a-01: the three lines at 58 / 66 / 74 % of the height, coming up at 5.0 s
        bool t3 = flow.TitleOpen && GameFlow.UseFlow3;
        menuAlpha = flow.TitleOpen ? flow.TitleMenuAlpha : 1f;
        if (menuAlpha <= 0.01f) return;
        float step = t3 ? H * 0.08f : H * 0.065f, y0 = t3 ? H * 0.58f - step / 2f : flow.TitleOpen ? H * 0.6f : H * 0.38f;
        // over the light print of the title the white words need a soft dark ground (2026-11-24)
        if (flow.PrintAlpha > 0.01f) SoftUI.Shade(new Rect(W * 0.42f, y0 + step * 0.1f, W * 0.16f, step * (items.Count - 0.2f)), 0.55f * flow.PrintAlpha, H * 0.04f);
        for (int i = 0; i < items.Count; i++)
            if (MenuItem(new Rect(W * 0.35f, y0 + i * step, W * 0.3f, step), items[i].label, i)) items[i].act();
    }

    float menuAlpha = 1f;
    bool MenuItem(Rect r, string text, int idx)
    {
        bool over = r.Contains(Event.current.mousePosition);
        if (over && Event.current.type == EventType.Repaint) hover = idx;
        var st = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleCenter, fontSize = (int)(Screen.height / 32) };
        // 2026-11-28 (user: "타이틀 화면 너무 대충 만든 느낌.. - 글씨 - 이게 문제"): no dashes. The item under the pointer
        // brightens and a small amber dot - the safelight's colour - stands to its left
        GUI.color = over ? new Color(1f, 0.96f, 0.9f, menuAlpha) : new Color(1, 1, 1, 0.5f * menuAlpha);
        GUI.Label(r, text, st);
        if (over)
        {
            float tw = st.CalcSize(new GUIContent(text)).x, dot = st.fontSize * 0.32f;
            GUI.color = new Color(1f, 0.7f, 0.28f, 0.95f * menuAlpha);
            GUI.DrawTexture(new Rect(r.center.x - tw / 2f - dot * 3.2f, r.center.y - dot / 2f, dot, dot), DotTex());
        }
        GUI.color = Color.white;
        return over && menuAlpha > 0.6f && Event.current.type == EventType.MouseUp && Event.current.button == 0 && Use();
    }

    static bool Use() { Event.current.Use(); return true; }

    static Texture2D dotTex;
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

    void DrawSettings(float W, float H)
    {
        if (flow.TitleOpen)
        {
            GUI.color = new Color(0, 0, 0, 0.6f);
            GUI.DrawTexture(new Rect(0, 0, W, H), Texture2D.whiteTexture);
        }
        var lab = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleLeft, fontSize = (int)(H / 36) };
        var head = new GUIStyle(lab) { alignment = TextAnchor.MiddleCenter, fontSize = (int)(H / 26) };
        GUI.color = new Color(1, 1, 1, 0.85f);
        GUI.Label(new Rect(0, H * 0.24f, W, H * 0.07f), "설정", head);
        float x = W * 0.3f, w = W * 0.4f, y = H * 0.36f, rowH = H * 0.08f;
        float before = sens + bright + vol;
        sens = Row("마우스 감도", sens, 0.5f, 5f, sens.ToString("0.0"), x, y, w, lab); y += rowH;
        bright = Row("밝기", bright, -1f, 1.5f, (bright >= 0 ? "+" : "") + bright.ToString("0.0"), x, y, w, lab); y += rowH;
        vol = Row("음량", vol, 0f, 1f, Mathf.RoundToInt(vol * 100) + "%", x, y, w, lab); y += rowH;
        if (!Mathf.Approximately(before, sens + bright + vol)) Apply();
        if (GameFlow.UseFlow3)
        {
            // 3판 (시나리오 15-10): the ending he reached stays after the game is closed; '처음부터' forgets it and
            // starts in a fresh room. Asked once more before it is done (the second press does it). No explaining line.
            if (MenuItem(new Rect(W * 0.35f, y, W * 0.3f, H * 0.065f), resetAsked ? "처음부터?" : "처음부터", 98))
            {
                if (!resetAsked) resetAsked = true;
                else
                {
                    resetAsked = false;
                    Flow3.ForgetEnding();
                    PlayerPrefs.Save();
                    Time.timeScale = 1f; Paused = false; page = Page.Main;
                    flow.BackToTitle();
                    return;
                }
            }
        }
        else
        {
            GUI.color = new Color(1, 1, 1, 0.45f);
            var hint = new GUIStyle(lab) { alignment = TextAnchor.MiddleCenter, fontSize = (int)(H / 46) };
            GUI.Label(new Rect(0, y, W, H * 0.05f), "밝기: 화면이 어두워 물건이 안 보일 때만 올리세요", hint);
        }
        GUI.color = Color.white;
        if (MenuItem(new Rect(W * 0.35f, y + H * 0.08f, W * 0.3f, H * 0.065f), "돌아가기", 99)) { PlayerPrefs.Save(); resetAsked = false; page = Page.Main; }
    }
    bool resetAsked;

    static float Row(string name, float v, float lo, float hi, string shown, float x, float y, float w, GUIStyle lab)
    {
        GUI.color = new Color(1, 1, 1, 0.8f);
        float rh = lab.fontSize * 1.9f;   // was 30 px: cut the words at 1440p (2026-11-24 playtest)
        GUI.Label(new Rect(x, y, w * 0.32f, rh), name, lab);
        GUI.Label(new Rect(x + w * 0.86f, y, w * 0.14f, rh), shown, lab);
        // a visible track: the default slider is almost invisible on the dark title
        GUI.color = new Color(1, 1, 1, 0.35f);
        GUI.DrawTexture(new Rect(x + w * 0.32f, y + rh / 2, w * 0.5f, 2), Texture2D.whiteTexture);
        GUI.color = new Color(1, 1, 1, 0.9f);
        GUI.DrawTexture(new Rect(x + w * 0.32f, y + rh / 2, w * 0.5f * Mathf.InverseLerp(lo, hi, v), 2), Texture2D.whiteTexture);
        GUI.color = Color.white;
        return GUI.HorizontalSlider(new Rect(x + w * 0.32f, y + rh / 2 - 9, w * 0.5f, 20), v, lo, hi);
    }
}
