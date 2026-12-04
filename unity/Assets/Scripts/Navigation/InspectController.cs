using System.Collections;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;

// Free walk -> click an object -> the camera glides into that object's framed view (like a fixed shot),
// where the player can only look around a little. Right click / Esc glides back to where they stood.
// Carrying (2026-11-22): left click on a Pickable takes it in hand (it hangs in front of the camera and moves with
// the view); left click on a UseTarget with it uses it there (key -> drawer, filter -> safelight ...);
// right click puts it back where it was found. Same two buttons as inspecting.
public class InspectController : MonoBehaviour
{
    public PlayerWalker walker;
    public Camera cam;
    public float reach = 2.2f;          // how far away an object can be clicked from
    public float glideTime = 0.6f;
    public float lookSensitivity = 1.2f;
    [Tooltip("EV the view brightens by in an inspect view, like eyes adjusting, so puzzle targets stay readable in dark acts")]
    public float inspectBrighten = 1.0f;
    [Tooltip("Soft accent light from the viewer onto the object while inspecting (like the Blender stage accents): " +
             "lumen for an object 1 m away; scaled by distance squared so near and far objects get the same brightness")]
    public float accentLumenAt1m = 220f;
    [Tooltip("How much the accent keeps the act colour (1) vs neutral white (0)")]
    public float accentActTint = 0.6f;

    public Hotspot Current { get; private set; }
    public bool LookFrozen;             // set by GameFlow while the safe dial is up
    public Hotspot Aimed { get; private set; }
    public bool Busy { get; private set; }
    public Pickable Held { get; private set; }
    Transform holdPivot;
    Light handLight;    // short-range fill on the carried item only (range 0.6 m), act-tinted

    float walkFov;
    Vector3 backPos;
    Quaternion backRot;
    float yawOff, pitchOff;
    Volume eyeAdjust;   // extra global volume, weight 0 while walking, 1 while inspecting
    Light accent;       // soft spot from the camera, intensity 0 while walking

    void Awake()
    {
        if (cam == null) cam = Camera.main;
        if (walker == null) walker = GetComponent<PlayerWalker>();
        walkFov = cam.fieldOfView;
        BuildEyeAdjust();
        BuildAccent();
    }

    void BuildAccent()
    {
        var go = new GameObject("InspectAccent");
        go.transform.SetParent(cam.transform, false);
        go.transform.localPosition = new Vector3(0.15f, 0.25f, 0f);   // a little above and to the side: some modelling, no flat flash
        accent = go.AddComponent<Light>();
        if (go.GetComponent<HDAdditionalLightData>() == null) go.AddComponent<HDAdditionalLightData>();
        accent.type = LightType.Spot;
        accent.lightUnit = LightUnit.Lumen;
        accent.spotAngle = 95f;      // wide and soft: a 55 deg cone drew a hard circle on flat walls (2026-11-23 audit)
        accent.innerSpotAngle = 5f;
        accent.range = 4f;
        accent.shadows = LightShadows.Soft;
        accent.intensity = 0f;
        accent.enabled = false;
    }

    // colour of the strongest light that is currently on, so the accent belongs to the act's mood
    Color ActColour()
    {
        Light best = null;
        foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.None))
            if (l != accent && l.isActiveAndEnabled && (best == null || l.intensity > best.intensity)) best = l;
        var c = best != null ? best.color : Color.white;
        return Color.Lerp(Color.white, c, accentActTint);
    }

    void BuildEyeAdjust()
    {
        float baseEv = 4.2f;
        foreach (var v in FindObjectsByType<Volume>(FindObjectsSortMode.None))
            if (v.isGlobal && v.sharedProfile != null && v.sharedProfile.TryGet<Exposure>(out var e) && e.fixedExposure.overrideState)
                baseEv = e.fixedExposure.value;
        var go = new GameObject("InspectEyeAdjust");
        go.transform.SetParent(transform, false);
        eyeAdjust = go.AddComponent<Volume>();
        eyeAdjust.isGlobal = true;
        eyeAdjust.priority = 10f;
        eyeAdjust.weight = 0f;
        var prof = ScriptableObject.CreateInstance<VolumeProfile>();
        var exp = prof.Add<Exposure>(true);
        exp.mode.Override(ExposureMode.Fixed);
        exp.fixedExposure.Override(baseEv - inspectBrighten);
        eyeAdjust.profile = prof;
    }

    void Update()
    {
        if (Busy) return;
        if (Current == null)
        {
            Aimed = FindAimed();
            if (PlayInput.GetMouseButtonDown(0)) Click(Aimed);
            else if (PlayInput.GetMouseButtonDown(1) && Held != null) PutBack();
            return;
        }
        // a panel is up over this view (the safe dial): the mouse is for its buttons, right click / Esc still leaves
        if (LookFrozen)
        {
            if ((PlayInput.GetMouseButtonDown(1) || PlayInput.GetKeyDown(KeyCode.Escape)) && !(Flow3.Instance != null && Flow3.Instance.HandsBusy)) Leave();
            return;
        }
        // 3판 l-02: any click steps back from a close look, and nothing else is used from inside it
        if (GameFlow.UseFlow3 && PlayInput.GetMouseButtonDown(0)) { Leave(); return; }
        // limited look inside the framed view
        yawOff = Mathf.Clamp(yawOff + PlayInput.GetAxis("Mouse X") * lookSensitivity, -Current.yawLimit, Current.yawLimit);
        pitchOff = Mathf.Clamp(pitchOff - PlayInput.GetAxis("Mouse Y") * lookSensitivity, -Current.pitchLimit, Current.pitchLimit);
        cam.transform.rotation = Current.InspectRotation * Quaternion.Euler(pitchOff, yawOff, 0f);
        Aimed = FindAimed();
        if (PlayInput.GetMouseButtonDown(0) && Aimed != null && Aimed != Current) ClickInInspect(Aimed);
        else if ((PlayInput.GetMouseButtonDown(1) || PlayInput.GetKeyDown(KeyCode.Escape)) && !(Flow3.Instance != null && Flow3.Instance.HandsBusy)) Leave();
    }

    // ---- carrying ----------------------------------------------------------------------------------------
    // what a left click on `a` would do right now (also the HUD hint); null = nothing
    public string ActionFor(Hotspot a, out UseTarget target, out UseTarget.Use use, out Pickable pick)
    {
        target = null; use = null; pick = null;
        if (a == null) return null;
        // 3판: the old carry-and-use rules (puzzles.json) do not answer; Flow3 says what can be touched now
        if (GameFlow.UseFlow3) return Flow3.Instance != null ? Flow3.Instance.ActionFor(a) : null;
        target = a.GetComponent<UseTarget>();
        if (Held != null)
        {
            use = target != null ? target.Find(Held) : null;
            return use != null ? (string.IsNullOrEmpty(use.hint) ? "사용" : use.hint) : null;
        }
        use = target != null ? target.Find(null) : null;
        // empty hand: the same word for every object, so the label does not give the puzzle away (2026-11-23 audit)
        // 2026-11-24 blind agent playtest: the opening's own steps (shut the door, lock, lamp, safelight) and the way
        // out say what they do (puzzles.json "hint"); puzzles still say only "살펴보기"
        if (use != null) return string.IsNullOrEmpty(use.hint) ? "살펴보기" : use.hint;
        pick = a.GetComponent<Pickable>();
        // things are only taken up from the act they belong to (the agent carried act 3's film pieces from act 0)
        if (pick != null && pick.Visible && !pick.Gone && GameState.Has(pick.needs)) return "집기";
        pick = null;
        return CloseUp(a) ? "살펴보기" : null;
    }

    // 2026-11-26 (user: "확대는 꼭 필요할 때만"; list and reasons in docs/작업노트/확대_목록_2026-11-26.md): no close-up for switches and
    // the door, nor for things with nothing to read or find up close. They still do what they do (open the tank, take
    // the key); with nothing to do they are only named, not clickable.
    static readonly string[] NoCloseUp = {
        "R04_door_handle", "P25_inner_lock_timer", "F15_in_use_lamp", "F14_safelight", "R08_bulb",
        "F01_chair", "F02_desk", "F10_flat_file", "F13_backdrop_roll", "F17_bucket", "P07_dev_tray_1", "P09_timer",
        "P11_graduate", "P12_dev_tank", "P13_paper_safe", "P24_cassette_splicer", "R07_curtain_fold_3",
        "C08_broken_bottle", "C09_apron" };
    // 2026-11-26 blind agent: puzzle things looked at before their act ("확대해도 할 수 있는 것이 없었다": pinhole kit,
    // light box, large camera, safe, board) promised a clue that was not there. They come close only while something
    // can be done with an empty hand; before that they are only named.
    static readonly string[] PuzzleOnly = {
        "P26_diy_camera_kit", "P14_light_box", "F11_large_format_camera", "P01_safe", "R10_planning_board",
        "F05_enlarger", "P18_film_camera", "F16_covered_mirror" };
    public static bool CloseUp(Hotspot h)
    {
        if (h == null || !h.hasInspect || System.Array.IndexOf(NoCloseUp, h.id) >= 0) return false;
        if (System.Array.IndexOf(PuzzleOnly, h.id) < 0) return true;
        var t = h.GetComponent<UseTarget>();
        return t != null && t.Find(null) != null;
    }
    // locked things say so when clicked (the agent clicked the desk drawer and flat file and nothing happened)
    static readonly (string id, string until, string line)[] Locked =
    {
        ("F02_desk", "desk_drawer_open", "잠겨 있어.. 열쇠가 있어야 해."),
        ("F10_flat_file", "flat_file_open", "사슬에 자물쇠까지.. 열쇠가 필요해."),
        ("P01_safe", "safe_open", "번호를 모르겠어.. 아직은."),
    };

    public void Click(Hotspot a)
    {
        if (GameFlow.UseFlow3)
        {
            // 3판: every click goes to the step table first. What it does not take can still be read up close
            // (the papers Flow3 knows); nothing of the old story answers.
            var f3 = Flow3.Instance;
            if (a == null || f3 == null || f3.OnClick(a)) return;
            if (enabled && !Busy && f3.CanInspect(a)) Inspect(a);
            return;
        }
        if (ActionFor(a, out var target, out var use, out var pick) == null)
        {
            // a carried thing that does nothing here: say so (blind agent playtest: silence taught nothing)
            if (Held != null && a != null) GameState.Raise("wrong_use");
            else if (a != null)
                foreach (var l in Locked)
                    if (l.id == a.id && !GameState.Has(l.until)) GetComponent<GameFlow>()?.Mutter(l.line);
            return;
        }
        bool zoom = CloseUp(a);   // decided before the use: a once-use is done after it (the camera's rewind panel)
        if (pick != null) { TakeInHand(pick); return; }
        if (use != null)
        {
            var item = Held;
            if (target.Apply(use, item) && item != null) DropFromHand();
            if (item != null || !a.hasInspect) return;   // used an item: stay walking
            // a choice (hide behind the curtain, raise the frame...) is staged by GameFlow: no inspect view on top
            if (System.Array.Exists(use.effects, e => e.StartsWith("choice"))) return;
            // a switch or the door (shut the door, lock, lamp, safelight, the bulb cord): nothing to read up close, the
            // view stays where it is (user 2026-11-26: "불 키거나 문 닫거나 이런 게 확대 안 되게")
        }
        if (!zoom) return;   // a switch, the door, or nothing to see up close: the view stays
        // the use may have started a staged moment that took control (the steel door starts the ending):
        // then no inspect view on top of it (this was why ending B showed the door instead of the burning bucket)
        if (!enabled) return;
        if (a.hasInspect && Held == null) Inspect(a);   // empty-hand use (open the tank) also shows it up close
    }

    void ClickInInspect(Hotspot a)
    {
        if (ActionFor(a, out var target, out var use, out var pick) == null) return;
        if (pick != null) { TakeInHand(pick); SetHeldVisible(false); return; }
        if (use != null)
        {
            var item = Held;
            if (target.Apply(use, item) && item != null) DropFromHand();
        }
    }

    public void TakeInHand(Pickable p)
    {
        if (Held != null) return;
        Held = p;
        holdPivot = p.PickUp(cam.transform);
        var size = p.WorldBounds().size;
        float ext = Mathf.Max(size.x, size.y, size.z);
        float show = Mathf.Max(1f, 0.12f / Mathf.Max(ext, 0.01f));   // shown at least 12 cm big in the hand
        holdPivot.localScale = Vector3.one * show;
        ext *= show;
        // lower right of the view, far enough that long things (cylinder, memo) still fit
        // small things (key) close and big enough to read, long things (cylinder) further and lower
        holdPivot.localPosition = new Vector3(0.12f + ext * 0.25f, -0.1f - ext * 0.35f, 0.28f + ext * 1.1f);
        holdPivot.localRotation = Quaternion.Euler(12f, -20f, 0f);
        if (handLight == null)
        {
            var go = new GameObject("HandLight");
            go.transform.SetParent(cam.transform, false);
            handLight = go.AddComponent<Light>();
            go.AddComponent<HDAdditionalLightData>();
            handLight.type = LightType.Point;
            handLight.lightUnit = LightUnit.Lumen;
            handLight.range = 0.6f;
            handLight.shadows = LightShadows.None;
        }
        handLight.transform.localPosition = holdPivot.localPosition + new Vector3(-0.1f, 0.12f, -0.15f);
        handLight.color = ActColour();
        handLight.intensity = 25f;
        handLight.enabled = true;
    }

    public void PutBack()
    {
        if (Held == null) return;
        Held.ReturnToOrigin();
        DropFromHand();
    }

    void DropFromHand()
    {
        Held = null;
        holdPivot = null;
        if (handLight != null) handLight.enabled = false;
    }

    public void ShowHeld(bool v) => SetHeldVisible(v);   // a memory scene hides what is in the hand
    void SetHeldVisible(bool v)
    {
        if (holdPivot != null) holdPivot.gameObject.SetActive(v);
        if (handLight != null) handLight.enabled = v && Held != null;
    }

    // what the centre of the screen points at: the first clickable mesh hit
    // (the player's body boxes sit on Ignore Raycast and are skipped)
    // 2026-12-02: while a framed shot holds the eye (e-01: the tank from above), the picture comes from Flow3's
    // LateUpdate, after this Update. Aiming from the camera here used the head's pose of this frame, not the framing
    // on screen: the dot on the tank picked the storage bottle or nothing. Aim from what is on screen.
    Hotspot FindAimed()
    {
        if (GameFlow.UseFlow3 && Flow3.Instance != null && Flow3.Instance.ShotPose(out var sp, out var sr))
            return Aim(new Ray(sp, sr * Vector3.forward), reach);
        return Aim(new Ray(cam.transform.position, cam.transform.forward), reach);
    }

    public static Hotspot Aim(Ray ray, float reach)
    {
        Hotspot primary = null;
        float pd = reach;
        if (Physics.Raycast(ray, out var hit, reach, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore))
        {
            var part = hit.collider.GetComponent<HotspotPart>();
            primary = part != null ? part.owner : null;
            pd = hit.distance;
        }
        // aim assist for small things (tongs, key, door handle): the 2-pixel dot rarely lands exactly on a 1 cm
        // object. A small clickable within 3.5 cm of the ray wins over the big surface it lies on, unless it is
        // clearly behind that surface. (found by the playthrough audit 2026-11-23: tongs in the trays, the key on the
        // floor and the door handle could not be clicked)
        float primarySize = float.MaxValue;
        if (primary != null)
        {
            var ppk = primary.GetComponent<Pickable>();
            var ps = ppk != null ? ppk.WorldBounds().size : primary.bounds.size;
            primarySize = Mathf.Max(ps.x, ps.y, ps.z);
        }
        Hotspot best = null;
        float bd = float.MaxValue;
        foreach (var h in Physics.SphereCastAll(ray, 0.035f, reach, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore))
        {
            var part = h.collider.GetComponent<HotspotPart>();
            if (part == null || part.owner == null || part.owner == primary) continue;
            var o = part.owner;
            var pk = o.GetComponent<Pickable>();
            if (pk != null && (!pk.Visible || pk.Gone)) continue;
            // 3판: only a small thing that can be used right now pulls the aim to itself. The tongs lying across each
            // tray took every click meant for the tray (2026-11-29, new room).
            if (GameFlow.UseFlow3 && Flow3.Instance != null && Flow3.Instance.Running && Flow3.Instance.ActionFor(o) == null) continue;
            var size = pk != null ? pk.WorldBounds().size : o.bounds.size;
            float ext = Mathf.Max(size.x, size.y, size.z);
            // only a small thing lying on/against something big (tongs in a tray, key on the floor, handle on the
            // door). Next to another small object (recorder beside the camera) the dot decides alone.
            if (ext > 0.25f || primarySize < 0.3f) continue;
            if (h.distance > pd + 0.12f) continue;
            if (h.distance < bd) { bd = h.distance; best = o; }
        }
        return best != null ? best : primary;
    }

    int inspectCount;
    public void Inspect(Hotspot h)
    {
        if (Busy || h == null) return;
        inspectCount++;
        backPos = cam.transform.position;
        backRot = cam.transform.rotation;
        walker.enabled = false;
        SetHeldVisible(false);
        Current = h;
        GameState.Raise("look:" + h.id);   // first look at a thing can prompt a line of monologue
        accent.color = ActColour();
        accent.enabled = true;
        accent.transform.LookAt(h.inspectLookAt);
        yawOff = pitchOff = 0f;
        StartCoroutine(Glide(h.inspectPosition, h.InspectRotation, h.inspectFov, 1f, null));
    }

    // drop out of an inspect view at once (a staged moment takes the camera: endings). 2026-11-23: the door handle's
    // inspect view stayed on screen through ending B, hiding the burning bucket.
    public void ForceExit()
    {
        StopAllCoroutines();
        Busy = false;
        Current = null;
        cam.transform.localPosition = new Vector3(0f, 1.6f, 0f);
        cam.transform.localRotation = Quaternion.identity;
        cam.fieldOfView = walkFov;
        eyeAdjust.weight = 0f;
        accent.intensity = 0f; accent.enabled = false;
        SetHeldVisible(true);
    }

    public void Leave()
    {
        if (Busy || Current == null) return;
        Current = null;
        StartCoroutine(Glide(backPos, backRot, walkFov, 0f, () =>
        {
            cam.transform.localPosition = new Vector3(0f, cam.transform.localPosition.y, 0f);
            walker.SyncLookFromHead();
            walker.enabled = true;
            SetHeldVisible(true);
        }));
    }

    IEnumerator Glide(Vector3 toPos, Quaternion toRot, float toFov, float toAdjust, System.Action done)
    {
        Busy = true;
        float a0 = eyeAdjust.weight, l0 = accent.intensity, l1 = 0f;
        // 3판 (l-02): up close the room stays as dim as it is; only the paper shows in its own colours (Room3)
        if (GameFlow.UseFlow3) toAdjust = 0f;
        if (toAdjust > 0f && Current != null)
        {
            var d = Vector3.Distance(toPos, Current.inspectLookAt);
            l1 = accentLumenAt1m * Mathf.Max(0.1f, d * d);   // checked 2026-11-22: safe at 1.36 m readable at ~400 lm in act 1
        }
        Vector3 p0 = cam.transform.position;
        Quaternion r0 = cam.transform.rotation;
        float f0 = cam.fieldOfView;
        for (float t = 0f; t < 1f; t += Time.deltaTime / glideTime)
        {
            float s = Mathf.SmoothStep(0f, 1f, t);
            cam.transform.SetPositionAndRotation(Vector3.Lerp(p0, toPos, s), Quaternion.Slerp(r0, toRot, s));
            cam.fieldOfView = Mathf.Lerp(f0, toFov, s);
            eyeAdjust.weight = Mathf.Lerp(a0, toAdjust, s);
            accent.intensity = Mathf.Lerp(l0, l1, s);
            if (Current != null) accent.transform.LookAt(Current.inspectLookAt);
            yield return null;
        }
        cam.transform.SetPositionAndRotation(toPos, toRot);
        cam.fieldOfView = toFov;
        eyeAdjust.weight = toAdjust;
        accent.intensity = l1;
        accent.enabled = l1 > 0f;
        Busy = false;
        done?.Invoke();
    }

    // minimal HUD: a dot, and the object name when one can be clicked
    void OnGUI()
    {
        if (GameFlow.HideOverlay) return;
        var c = new Vector2(Screen.width / 2f, Screen.height / 2f);
        // 2026-11-24 v0.5 playtest ("잘린 글씨"): the boxes were a fixed 500 x 30 px while the font grows with the
        // screen, so at 1440p the label was cut at the top and bottom and long ones broke out of the box. Sized to the
        // screen now, on one line.
        var style = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleCenter, fontSize = Mathf.Max(14, Screen.height / 40), wordWrap = false, clipping = TextClipping.Overflow };
        float lh = style.fontSize * 1.9f, lw = Screen.width * 0.9f;
        if (Busy) return;
        if (GameFlow.UseFlow3 && Flow3.Instance != null && Flow3.Instance.PaperUp) return;   // a glanced paper's words are up: no mark or name under them
        var flow = GetComponent<GameFlow>();
        if (flow != null && flow.OverlayUp) return;   // no hints over act transitions, date cards and endings
        var act = ActionFor(Aimed, out _, out _, out _);
        // carrying something: no hint about where it fits (it is a puzzle, user 2026-11-22). Every object shows
        // just its name, the same way, whether the held item works on it or not; only clicking tells.
        if (Held != null && Aimed != null) act = "";
        // 3판: names come from the step table (the bolt, the fan switch ...); things the new story does not use have
        // no name and no frame at all
        string label3 = GameFlow.UseFlow3 && Aimed != null && Flow3.Instance != null ? Flow3.Instance.LabelFor(Aimed) : null;
        bool named = Aimed != null && (!GameFlow.UseFlow3 || label3 != null);
        // 2026-12-05 (user: c-03 "책상 서랍" 이름표가 쪽지 글자와 겹침): the camera in the hands has its click box off, so the
        // aim went through it to the drawer behind. While something is held up to the eye, what is behind it has no name.
        if (GameFlow.UseFlow3 && Room3.Instance != null && Room3.Instance.HandsFull) named = false;
        if (Current == null || (Aimed != null && Aimed != Current))
        {
            GUI.color = new Color(1f, 1f, 1f, act != null ? 0.9f : 0.35f);
            if (Current == null) GUI.DrawTexture(new Rect(c.x - 2, c.y - 2, 4, 4), Texture2D.whiteTexture);
            // 3판 (2026-11-29 구도 맞춤): no brackets round the thing (사각 테두리 금지); it brightens softly instead (Flow3.AimGlow)
            Rect? frame = named && Current == null ? DrawFocusFrame(Aimed, act != null, !GameFlow.UseFlow3) : null;
            if (named)
            {
                // the name, and the verb only when it is not just looking (2026-11-24: no "[좌클릭]", fewer words)
                string name = label3 ?? Aimed.label;
                string text = !string.IsNullOrEmpty(act) && act != "살펴보기" ? name + "  <color=#ffb84d>" + act + "</color>" : name;
                // second pass against the HUD draft (hud_cmp1.jpg): plain words over a lit tray could not be read.
                // The tag is a dark chip under the focus frame now, an amber bar at its edge.
                var cs = new GUIStyle(style) { richText = true };
                var size = cs.CalcSize(new GUIContent(text));
                float pad = style.fontSize * 0.6f, ch = style.fontSize * 1.8f, cw = size.x + pad * 2;
                float cy = c.y + style.fontSize * 0.9f;   // on the object, just under the aim point (third pass: under the frame it met the subtitle band)
                // 2026-11-25 recompare (act2_tongs): on a small object the tag sat over the very part to read (the
                // tongs' coloured grips). Under the focus frame when that still clears the line band, else as before
                if (frame.HasValue && frame.Value.yMax + style.fontSize * 0.3f + ch < Screen.height * 0.70f)
                    cy = Mathf.Max(cy, frame.Value.yMax + style.fontSize * 0.3f);
                var chip = new Rect(Mathf.Clamp(c.x - cw / 2, 8, Screen.width - cw - 8), cy, cw, ch);
                float alpha = act != null ? 1f : 0.55f;
                SoftUI.Shade(new Rect(chip.x + chip.height * 0.3f, chip.y + chip.height * 0.15f, chip.width - chip.height * 0.6f, chip.height * 0.7f), 0.6f * alpha, chip.height * 0.45f);
                GUI.color = new Color(1f, 1f, 1f, 0.95f * alpha);
                GUI.Label(chip, text, cs);
            }
        }
        GUI.color = new Color(1f, 1f, 1f, 0.55f);
        if (GameFlow.UseFlow3) { GUI.color = Color.white; return; }   // 3판: no words about how to operate anything
        if (Current != null && inspectCount <= 3) GUI.Label(new Rect(c.x - lw / 2, Screen.height - lh * 1.4f, lw, lh), "우클릭: 돌아가기", style);   // the first few times only
        else if (Held != null) DrawHeldChip(style);
    }

    // 2026-11-24 UI drafts (assets/concept/ui_2026-11-24/hud, read_s1): the aimed thing is framed by a camera's focus
    // brackets instead of nothing, so it is clear which object the label means; amber when it can be used now
    static readonly Color FocusAmber = new Color(1f, 0.72f, 0.3f);
    Rect? DrawFocusFrame(Hotspot h, bool usable, bool draw = true)
    {
        var b = h.bounds;
        var pk = h.GetComponent<Pickable>();
        if (pk != null) b = pk.WorldBounds();
        if (b.size == Vector3.zero || cam == null) return null;
        float x0 = float.MaxValue, y0 = float.MaxValue, x1 = float.MinValue, y1 = float.MinValue;
        for (int i = 0; i < 8; i++)
        {
            var w = b.center + Vector3.Scale(b.extents, new Vector3((i & 1) == 0 ? -1 : 1, (i & 2) == 0 ? -1 : 1, (i & 4) == 0 ? -1 : 1));
            var sp = cam.WorldToScreenPoint(w);
            if (sp.z < 0.05f) return null;
            x0 = Mathf.Min(x0, sp.x); x1 = Mathf.Max(x1, sp.x); y0 = Mathf.Min(y0, sp.y); y1 = Mathf.Max(y1, sp.y);
        }
        float H = Screen.height, W = Screen.width;
        var r = Rect.MinMaxRect(x0, H - y1, x1, H - y0);
        // keep it readable: not smaller than a thumb, not larger than most of the screen, centred on what it frames
        float minS = H * 0.07f, maxW = W * 0.6f, maxH = H * 0.6f;
        var cen = r.center;
        r.width = Mathf.Clamp(r.width, minS, maxW); r.height = Mathf.Clamp(r.height, minS, maxH); r.center = cen;
        if (!draw) return r;
        float L = Mathf.Min(r.width, r.height) * 0.22f, t = Mathf.Max(2f, H * 0.0022f);
        var col = usable ? FocusAmber : Color.white;
        GUI.color = new Color(col.r, col.g, col.b, usable ? 0.85f : 0.45f);
        foreach (var (x, y, sx, sy) in new[] { (r.xMin, r.yMin, 1, 1), (r.xMax, r.yMin, -1, 1), (r.xMin, r.yMax, 1, -1), (r.xMax, r.yMax, -1, -1) })
        {
            GUI.DrawTexture(new Rect(sx > 0 ? x : x - L, sy > 0 ? y : y - t, L, t), Texture2D.whiteTexture);
            GUI.DrawTexture(new Rect(sx > 0 ? x : x - t, sy > 0 ? y : y - L, t, L), Texture2D.whiteTexture);
        }
        GUI.color = Color.white;
        return r;
    }

    // what is in the hand: a small chip at the bottom left, like a frame on the edge of a contact sheet
    void DrawHeldChip(GUIStyle baseStyle)
    {
        float H = Screen.height;
        var st = new GUIStyle(baseStyle) { alignment = TextAnchor.MiddleLeft, richText = true };
        string text = Held.label;   // what is in the hand; putting it back is the same right click as everywhere
        float w = st.CalcSize(new GUIContent(text)).x + H * 0.04f, h = st.fontSize * 2.1f;
        var r = new Rect(H * 0.04f, H - h - H * 0.04f, w, h);
        SoftUI.Shade(new Rect(r.x + r.height * 0.3f, r.y + r.height * 0.15f, r.width - r.height * 0.3f, r.height * 0.7f), 0.55f, r.height * 0.45f);
        GUI.color = new Color(1f, 1f, 1f, 0.9f);
        GUI.Label(new Rect(r.x + H * 0.02f, r.y, r.width, r.height), text, st);
        GUI.color = Color.white;
    }
}
