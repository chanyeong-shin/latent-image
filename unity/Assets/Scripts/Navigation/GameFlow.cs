using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

// The whole game in order (기획_마스터.md 3장): title -> opening -> acts 1-4 -> ending A/B/C -> title.
// Puzzles themselves are data (Assets/Room/puzzles.json, uses gated by act flags); this script watches the flags,
// changes acts (light rig, latent-image transition, date card), runs the three choice events, the safe dial,
// the 3-frame negative and the endings. No dialogue: only object names, dates and small sound captions
// (stand-ins until there is audio, see 구현_보충안.md).
public class GameFlow : MonoBehaviour
{
    public InspectController insp;
    public PlayerWalker walker;

    public int Act { get; private set; } = -1;          // -1 title, 0 opening, 1..4, 5 ending
    readonly Dictionary<int, char> choices = new Dictionary<int, char>();
    static string lastEnding = "";                     // remembered across replays (title changes after A / C)

    // overlay state
    string dateCard = "";
    float dateAlpha, fadeBlack, flashWhite, vignette, shake;
    readonly List<(string text, float until)> captions = new List<(string, float)>();
    bool titleOpen, dialOpen, negOpen;
    string dialInput = "";
    string endingText = "";
    int openEvent;            // 1..3 while a choice event is running
    float eventEnds;
    Texture2D[] negTex, posTex;
    float negPhase;           // 0..1 negative -> positive

    void Awake()
    {
        if (insp == null) insp = GetComponent<InspectController>();
        if (walker == null) walker = GetComponent<PlayerWalker>();
    }

    void OnEnable() => GameState.Changed += OnFlag;
    void OnDisable() => GameState.Changed -= OnFlag;

    void Start()
    {
        negTex = Enumerable.Range(1, 3).Select(i => Resources.Load<Texture2D>($"Story/frame{i}_negative")).ToArray();
        posTex = Enumerable.Range(1, 3).Select(i => Resources.Load<Texture2D>($"Story/frame{i}_positive")).ToArray();
        BuildStandIns();
        ShowTitle();
    }

    // ------------------------------------------------------------------ title
    void ShowTitle()
    {
        Act = -1;
        titleOpen = true;
        ActRig.Set("Act0_Darkness");
        SetControl(false);
    }

    void StartGame()
    {
        titleOpen = false;
        Spawn("S01");
        StartCoroutine(EnterAct(0));
    }

    void Spawn(string id)
    {
        // opening at the steel door, looking into the dark room
        walker.PlaceAndLook(new Vector3(-0.45f, 0f, -2.45f), new Vector3(0f, 1.2f, 0f));
    }

    void SetControl(bool on)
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
        ActRig.Set(Rig[act]);
        GameState.Set("act" + act);
        dateCard = Date[act];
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
        if (act == 0) Caption("[환풍기가 낮게 돈다]", 4f);
    }

    void OnFlag(string f)
    {
        switch (f)
        {
            // opening: lock the door, light the 'in use' lamp, switch on the safelight
            case "lock_on": case "lamp_on": case "safelight_on":
                if (f == "lamp_on") SetLamp(true);
                if (Act == 0 && GameState.Has("lock_on") && GameState.Has("lamp_on") && GameState.Has("safelight_on"))
                    StartCoroutine(EnterAct(1));
                break;
            case "desk_drawer_open":
                if (Act == 1) StartCoroutine(DoorEvent());
                break;
            case "filter_amber":
                if (Act == 1) StartCoroutine(AfterEvent(1, () => StartCoroutine(EnterAct(2))));
                break;
            case "tray3_filled": case "tray0_tongs": case "tray1_tongs": case "tray2_tongs":
            case "tray0_filled": case "tray1_filled": case "tray2_filled":
                if (Act == 2 && !GameState.Has("print_event") && TraysReady()) StartCoroutine(PrintEvent());
                break;
            case "board1_done":
                if (Act == 2) StartCoroutine(AfterEvent(2, () => StartCoroutine(EnterAct(3))));
                break;
            case "bulb_on":
                ActRig.Set("Act3b_Bulb");
                Caption("[딸깍]", 1.5f);
                if (Act == 3) StartCoroutine(ChoiceThree());
                break;
            case "safe_dial":
                if (!GameState.Has("safe_open")) { dialOpen = true; dialInput = ""; SetControl(false); }
                break;
            case "negatives_seen":
                StartCoroutine(Negatives());
                break;
            case "door_open":
                if (Act == 4) StartCoroutine(Ending());
                break;
            case "mirror_uncovered":
                Caption("[천이 미끄러져 내린다]", 2f);
                break;
            case "candle_lit":
                Caption("[촛농 속에 숫자가 비친다: 0 5 0 7]", 5f);
                break;
        }
        if (f.StartsWith("choice") && f.Length == 9) Choose(f[6] - '0', f[8]);
    }

    bool TraysReady() =>
        new[] { "tray0_filled", "tray1_filled", "tray2_filled", "tray3_filled", "tray0_tongs", "tray1_tongs", "tray2_tongs" }
            .All(GameState.Has);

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
    }

    void Choose(int n, char c)
    {
        if (choices.ContainsKey(n)) return;
        choices[n] = c;
        if (openEvent == n) openEvent = 0;
        Debug.Log($"GameFlow: choice {n} = {c}");
        switch (n * 10 + (c - 'A'))
        {
            case 10: Caption("[낮고 날카로운 현이 길게 당겨진다]", 4f); StopHandle(); break;
            case 11: Caption("[손잡이가 멈춘다 · 계단을 올라가는 발소리]", 5f); StopHandle(); RaiseFrame(); break;
            case 12: Caption("[거친 숨 · 타이머 소리가 손바닥에 묻힌다]", 5f); StartCoroutine(Hide()); break;
            case 20: Caption("[치익]", 2f); TintPrint(Color.black); break;
            case 21: Caption("[물방울이 떨어진다]", 4f); break;
            case 22: Caption("[인화지가 액체 아래로 가라앉는다]", 4f); TintPrint(new Color(0.08f, 0.07f, 0.05f)); break;
            case 30: Caption("[백열등 아래 묵직한 저음]", 4f); break;
            case 31: Caption("[찢긴 금 너머로 벽 가득 비친다]", 4f); Show("PROJ_family", true); break;
            case 32: Caption("[빈 셔터 · 철컥]", 2f); ActRig.Set("Act3a_Green"); break;
        }
        GameState.Set($"choice{n}_done");   // the other two actions stop working
        if (n == 3) StartCoroutine(AfterEvent(3, () => StartCoroutine(EnterAct(4))));
    }

    void Update()
    {
        if (openEvent > 0 && Time.time > eventEnds)
        {
            int n = openEvent;
            openEvent = 0;
            GameState.Set($"choice{n}_C");   // froze: did nothing
        }
        if (titleOpen && Input.GetMouseButtonDown(0) && lastEnding != "A") StartGame();
        if (titleOpen && Input.GetKeyDown(KeyCode.F5)) lastEnding = "";   // dev: undo ending A's locked title
        captions.RemoveAll(c => c.until < Time.time);
        if (shake > 0)
        {
            shake = Mathf.Max(0, shake - Time.deltaTime);
            insp.cam.transform.localPosition += Random.insideUnitSphere * 0.002f;
        }
    }

    IEnumerator DoorEvent()
    {
        yield return new WaitForSeconds(4f);
        Caption("[천장 위 · 계단을 내려오는 발소리]", 4f);
        yield return new WaitForSeconds(4f);
        Caption("[철문 손잡이가 돌아간다]", 5f);
        OpenEvent(1, 20f);
        var handle = FindRoom("R04_door_handle");
        var rest = handle != null ? handle.localRotation : Quaternion.identity;
        while (openEvent == 1)
        {
            if (handle != null) handle.localRotation = rest * Quaternion.Euler(0, 0, Mathf.Sin(Time.time * 9f) * 18f);
            shake = 0.1f;
            vignette = Mathf.MoveTowards(vignette, 0.35f, Time.deltaTime);
            yield return null;
        }
        if (handle != null) handle.localRotation = rest;
        if (!choices.TryGetValue(1, out var c) || c != 'C') vignette = 0;
    }

    void StopHandle() { }

    void RaiseFrame()
    {
        var f = FindRoom("P06_photo_frame_broken");
        if (f != null) f.rotation = Quaternion.Euler(0, f.eulerAngles.y, 0) * Quaternion.Euler(-80, 0, 0);
    }

    IEnumerator Hide()
    {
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
        Caption("[트레이 속에서 상이 떠오른다]", 4f);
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

    void TintPrint(Color c)
    {
        var p = FindRoom("PRINT_surfacing");
        if (p == null) return;
        foreach (var r in p.GetComponentsInChildren<Renderer>()) r.material.SetColor("_BaseColor", c);
    }

    IEnumerator ChoiceThree()
    {
        yield return new WaitForSeconds(1.5f);
        Caption("[찢긴 필름 조각 · 녹음기의 긴 침묵]", 4f);
        OpenEvent(3, 0f);   // no timer: the player decides
    }

    // ------------------------------------------------------------------ act 4: safe, negatives
    void TryDial()
    {
        if (!dialOpen) return;   // only while the dial is up (the audit could type into a closed dial)
        if (dialInput == "0507")
        {
            dialOpen = false;
            SetControl(true);
            GameState.Set("safe_open");
            Caption("[철컥 · 금고 문이 열린다]", 3f);
            var neg = FindPickable("NEG_three_frames");
            if (neg != null) neg.SetVisible(true);
        }
        else { Caption("[다이얼이 헛돈다]", 1.5f); dialInput = ""; }
    }

    IEnumerator Negatives()
    {
        negOpen = true;
        negPhase = 0;
        captions.Clear();
        SetControl(false);
        yield return new WaitForSeconds(3f);     // the uncut strip as a negative on the light box
        for (float t = 0; t < 1; t += Time.deltaTime / 2.5f) { negPhase = t; yield return null; }   // reads as positive
        negPhase = 1;
        yield return new WaitForSeconds(4f);     // the scratch between frame 1 and 2, and silence
        negOpen = false;
        SetControl(true);
        ActRig.Set("Act4_Dawn");                 // the timer lock releases, dawn through the ajar door
        GameState.Set("dawn");
        Caption("[타이머 잠금이 풀린다]", 3f);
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
        SetControl(false);
        var e = Tendency();
        lastEnding = e.ToString();
        if (e == 'B')
        {
            Caption("[계획표가 양동이 속에서 탄다]", 4f);
            yield return new WaitForSeconds(3f);
        }
        if (e == 'C')
        {
            Caption("[카메라 · 신분증 · 약병을 책상 위에 나란히 놓는다]", 4f);
            for (float t = 0; t < 1; t += Time.deltaTime / 4f) { vignette = t; yield return null; }
        }
        for (float t = 0; t < 1; t += Time.deltaTime / 2f) { fadeBlack = t; yield return null; }
        fadeBlack = 1;
        endingText = e == 'A' ? "속보\n자택에서 50대 남성 숨진 채 발견 · 용의자 도주"
                   : e == 'B' ? "[똑 · 똑]"
                   : "";
        yield return new WaitForSeconds(e == 'C' ? 2f : 6f);
        // back to the title in a fresh room (every carried item, flag and light back to the start)
        GameState.Clear();
        UnityEngine.SceneManagement.SceneManager.LoadScene(UnityEngine.SceneManagement.SceneManager.GetActiveScene().buildIndex >= 0
            ? UnityEngine.SceneManagement.SceneManager.GetActiveScene().name : "Darkroom");
    }

    // ------------------------------------------------------------------ stand-in objects (see 구현_보충안.md)
    void BuildStandIns()
    {
        // stand-in objects are created by the editor setup (SetupFreeWalk); here only what shows up later is hidden
        Show("D05_mirror_memo", false);   // revealed when the mirror cloth comes off (act 4)
        Show("PROJ_family", false);       // the wall projection of choice 3 B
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
            l.range = 2f;
            l.intensity = 40f;
        }
        l.enabled = on;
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

    void Caption(string text, float seconds) => captions.Add((text, Time.time + seconds));

    // ------------------------------------------------------------------ overlay
    void OnGUI()
    {
        float W = Screen.width, H = Screen.height;
        var big = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleCenter, fontSize = (int)(H / 14), fontStyle = FontStyle.Bold };
        var mid = new GUIStyle(big) { fontSize = (int)(H / 28), fontStyle = FontStyle.Normal };
        var small = new GUIStyle(mid) { fontSize = (int)(H / 42), fontStyle = FontStyle.Italic };

        if (vignette > 0) DrawVignette(W, H, vignette);
        if (flashWhite > 0) { GUI.color = new Color(1, 1, 1, flashWhite); GUI.DrawTexture(new Rect(0, 0, W, H), Texture2D.whiteTexture); }
        if (fadeBlack > 0) { GUI.color = new Color(0, 0, 0, fadeBlack); GUI.DrawTexture(new Rect(0, 0, W, H), Texture2D.whiteTexture); }

        if (titleOpen)
        {
            GUI.color = new Color(0, 0, 0, 0.55f);
            GUI.DrawTexture(new Rect(0, 0, W, H), Texture2D.whiteTexture);
            DrawViewfinder(W, H);
            GUI.color = new Color(1, 1, 1, 0.9f);
            GUI.Label(new Rect(0, H * 0.32f, W, H * 0.12f), "잠상", big);
            GUI.Label(new Rect(0, H * 0.44f, W, H * 0.06f), "닫힌 방의 기억", mid);
            GUI.color = new Color(1, 1, 1, 0.6f);
            GUI.Label(new Rect(0, H * 0.18f, W, H * 0.05f), "2026 · 05 · 07", small);
            if (lastEnding != "A") GUI.Label(new Rect(0, H * 0.66f, W, H * 0.05f), "클릭하여 시작", mid);
        }
        if (dateAlpha > 0)
        {
            GUI.color = new Color(1, 1, 1, dateAlpha * 0.85f);
            GUI.Label(new Rect(0, H * 0.4f, W, H * 0.12f), dateCard, big);
        }
        if (!string.IsNullOrEmpty(endingText))
        {
            GUI.color = new Color(1, 1, 1, 0.9f);
            GUI.Label(new Rect(0, H * 0.4f, W, H * 0.2f), endingText, mid);
        }
        if (dialOpen)
        {
            GUI.color = new Color(0, 0, 0, 0.6f);
            GUI.DrawTexture(new Rect(W * 0.35f, H * 0.3f, W * 0.3f, H * 0.4f), Texture2D.whiteTexture);
            GUI.color = Color.white;
            GUI.Label(new Rect(W * 0.35f, H * 0.32f, W * 0.3f, H * 0.08f), dialInput.PadRight(4, '·'), big);
            for (int d = 0; d < 10; d++)
            {
                var r = new Rect(W * 0.37f + (d % 5) * W * 0.053f, H * 0.45f + (d / 5) * H * 0.09f, W * 0.048f, H * 0.075f);
                if (GUI.Button(r, d.ToString(), mid) && dialInput.Length < 4) { dialInput += d; if (dialInput.Length == 4) TryDial(); }
            }
            if (GUI.Button(new Rect(W * 0.45f, H * 0.64f, W * 0.1f, H * 0.04f), "닫기")) { dialOpen = false; SetControl(true); }
        }
        if (negOpen) DrawNegatives(W, H, negTex, posTex, negPhase);

        GUI.color = new Color(1, 1, 1, 0.75f);
        float y = H * 0.82f;
        foreach (var c in captions) { GUI.Label(new Rect(0, y, W, H * 0.04f), c.text, small); y += H * 0.04f; }
        GUI.color = Color.white;
    }

    static void DrawVignette(float W, float H, float k)
    {
        GUI.color = new Color(0, 0, 0, Mathf.Clamp01(k * 1.2f));
        float bw = W * 0.5f * k, bh = H * 0.5f * k;
        GUI.DrawTexture(new Rect(0, 0, W, bh), Texture2D.whiteTexture);
        GUI.DrawTexture(new Rect(0, H - bh, W, bh), Texture2D.whiteTexture);
        GUI.DrawTexture(new Rect(0, 0, bw, H), Texture2D.whiteTexture);
        GUI.DrawTexture(new Rect(W - bw, 0, bw, H), Texture2D.whiteTexture);
    }

    static void DrawViewfinder(float W, float H)
    {
        GUI.color = new Color(1, 1, 1, 0.7f);
        float m = H * 0.08f, L = H * 0.08f, t = 2f;
        foreach (var (x, y, sx, sy) in new[] { (m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1) })
        {
            GUI.DrawTexture(new Rect(sx > 0 ? x : x - L, sy > 0 ? y : y - t, L, t), Texture2D.whiteTexture);
            GUI.DrawTexture(new Rect(sx > 0 ? x : x - t, sy > 0 ? y : y - L, t, L), Texture2D.whiteTexture);
        }
        GUI.DrawTexture(new Rect(W / 2 - 12, H / 2, 24, 1), Texture2D.whiteTexture);
        GUI.DrawTexture(new Rect(W / 2, H / 2 - 12, 1, 24), Texture2D.whiteTexture);
    }

    // the 3-frame strip from the safe (documents/photos/frame1-3): first as the orange negative on the light box,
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
