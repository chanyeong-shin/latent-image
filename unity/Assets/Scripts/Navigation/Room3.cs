using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering.HighDefinition;

// 3판 방의 물건들 (2026-11-29). Flow3 says WHAT happens (steps3.json); this script moves the real props of
// room_layout_3판.glb: the bolt, the fan and its switch, the breaker, the drawer and the camera in it, the tank,
// bottles and cylinder, the safelight filter, the enlarger (carrier, focus, the picture on the easel), trays, tongs
// and the print, the drying line, the pull cord, the torn film and photo, the frame.
//  - Every lasting state is a GameState flag, and ApplyFlags() can put the whole room into the state the flags say
//    (dev start in the middle, rewind after three wrong moves, the title room). Animations end in that same pose.
//  - Fx("r:name[:arg]") is called from the step table. Motion values come from assets/models/room/3판_노드표.md; each sign
//    was checked by looking (the table's X-rotation signs were the other way round in Unity, see FlipX).
//  - While a paper is read up close it shows in its own colours (emissive picture) though the room stays dim red.
public class Room3 : MonoBehaviour
{
    public static Room3 Instance { get; private set; }

    // ---- tuning (checked in the game view)
    public static float ReadGlow = 1.25f;           // emissive strength of a paper read up close (exposure weight 0)
    public static float ReadBase = 0.02f;           // its lit colour goes down to this, so the red light does not tint it
    public static float BreakerDoorOpen = -115f;    // localEulerAngles.y of the breaker door when open (table said +120)
    public static float BackDoorOpen = 110f;        // camera back
    public static float EaselFrameUp = -55f;        // easel frame lifted
    public static Vector3 TongsShift = new Vector3(0.14f, 0.02f, -0.175f);
    public static float PrintYaw = 0f;            // the print in a tray: the top of its picture to the wall (read from above, standing at the sink)
    public static float ProjGlow = 0.42f;           // the enlarger's picture on the easel
    public static Vector3 HoldBack = new Vector3(0.0f, -0.04f, 0.125f);     // close: the tape tag (5 x 1.8 cm) has to be read    // the camera held up, its back to the eyes
    public static Vector3 HoldCrank = new Vector3(0.02f, -0.06f, 0.24f);

    struct Pose { public Transform parent; public Vector3 p, s; public Quaternion r; public bool on; }
    Transform room;
    readonly Dictionary<string, Transform> nodes = new Dictionary<string, Transform>();
    readonly Dictionary<Transform, Pose> rest = new Dictionary<Transform, Pose>();
    readonly Dictionary<Transform, Pose> restWorld = new Dictionary<Transform, Pose>();
    readonly HashSet<string> warned = new HashSet<string>();
    GameFlow gf; InspectController insp; PlayerWalker walker; Flow3 flow;
    MaterialPropertyBlock mpb;

    static bool Has(string f) => GameState.Has(f);

    void Awake()
    {
        Instance = this;
        gf = GetComponent<GameFlow>(); insp = GetComponent<InspectController>(); walker = GetComponent<PlayerWalker>(); flow = GetComponent<Flow3>();
        mpb = new MaterialPropertyBlock();
        var r = GameObject.Find("Room");
        if (r == null) return;
        room = r.transform;
        // 구도 맞춤 (시안 i-01 / j-01 / j-02: the print hangs under the bulb, three side by side fill the view). The clips
        // were 0.3 to 1.2 m off to one side of the bulb and faced away from it. They hang in the middle of the line
        // now and face the door side, so that seen from there the bare bulb stands just over them.
        float[] lineX = { 0f, -0.24f, 0.24f };
        for (int k = 0; k < 3; k++)
            foreach (var t in room.GetComponentsInChildren<Transform>(true))
                if (t.name == "N13_print_line_" + k + "__hidden")
                {
                    t.position = new Vector3(lineX[k], 1.8545f + 0.054f * lineX[k] * lineX[k], t.position.z);
                    t.rotation = Quaternion.Euler(0f, 180f, 0f) * t.rotation;
                }
        foreach (var t in room.GetComponentsInChildren<Transform>(true))
        {
            if (!nodes.ContainsKey(t.name)) nodes[t.name] = t;
            rest[t] = new Pose { parent = t.parent, p = t.localPosition, r = t.localRotation, s = t.localScale, on = t.gameObject.activeSelf };
            restWorld[t] = new Pose { p = t.position, r = t.rotation };
        }
        LoadPictures();
        // the papers in the trays and on the easel carried their (landscape) picture along the short side: seen from
        // above it lay on its side and was squeezed. The picture's top goes to the wall, its width along the long side.
        foreach (var n in PrintNode) FixUV(T(n), Vector3.back, Vector3.right);
        FixUV(T("N13_print_easel__hidden"), EaselRight, EaselUp);
        // each pair of tongs rocks with its tray
        // 구도 맞춤 (시안 h-02): seen from above the tongs lay across the print. They rest across the far corner of the rim.
        for (int i = 0; i < 4; i++) { var tg = T("P10_tongs_" + i); var tr = T("P07_dev_tray_" + i); if (tg != null && tr != null) { tg.position += TongsShift; tg.SetParent(tr, true); } }
        foreach (var t in new[] { "P10_tongs_0", "P10_tongs_1", "P10_tongs_2", "P10_tongs_3" })
        { var x = T(t); if (x != null) rest[x] = new Pose { parent = x.parent, p = x.localPosition, r = x.localRotation, s = x.localScale, on = true }; }
        ApplyFlags();
    }

    public static Vector3 EaselRight = Vector3.back, EaselUp = Vector3.right;
    // a flat paper's picture laid so that its right and its top point along these world directions
    static void FixUV(Transform t, Vector3 right, Vector3 up)
    {
        var mf = t != null ? t.GetComponent<MeshFilter>() : null;
        if (mf == null || mf.sharedMesh == null) return;
        var m = Instantiate(mf.sharedMesh); var vs = m.vertices; var uv = new Vector2[vs.Length];
        Vector3 Axis(Vector3 world)
        {
            var l = t.InverseTransformDirection(world); Vector3 best = Vector3.right; float bd = -2f;
            foreach (var a in new[] { Vector3.right, Vector3.left, Vector3.up, Vector3.down, Vector3.forward, Vector3.back }) { float d = Vector3.Dot(a, l); if (d > bd) { bd = d; best = a; } }
            return best;
        }
        Vector3 ar = Axis(right), au = Axis(up);
        float r0 = float.MaxValue, r1 = float.MinValue, u0 = float.MaxValue, u1 = float.MinValue;
        foreach (var v in vs) { float a = Vector3.Dot(v, ar), b = Vector3.Dot(v, au); r0 = Mathf.Min(r0, a); r1 = Mathf.Max(r1, a); u0 = Mathf.Min(u0, b); u1 = Mathf.Max(u1, b); }
        for (int i = 0; i < vs.Length; i++) uv[i] = new Vector2(Mathf.InverseLerp(r0, r1, Vector3.Dot(vs[i], ar)), Mathf.InverseLerp(u0, u1, Vector3.Dot(vs[i], au)));
        m.uv = uv; mf.sharedMesh = m;
    }

    Transform T(string name)
    {
        if (nodes.TryGetValue(name, out var t) && t != null) return t;
        if (warned.Add(name)) Debug.LogWarning("Room3: no node " + name);
        return null;
    }
    void On(string name, bool on)
    {
        var t = T(name); if (t == null || t.gameObject.activeSelf == on) return;
        t.gameObject.SetActive(on);
    }
    void Rest(Transform t)
    {
        if (t == null || !rest.TryGetValue(t, out var p)) return;
        if (t.parent != p.parent) t.SetParent(p.parent, false);
        t.localPosition = p.p; t.localRotation = p.r; t.localScale = p.s;
    }
    Vector3 RestPos(string name) { var t = T(name); return t != null ? restWorld[t].p : Vector3.zero; }
    // the nodes this script moves or shows (the door leaf, lights and the rest of the room are GameFlow's)
    static bool Mine(string n) =>
        n.StartsWith("N") || n.StartsWith("T") || n.StartsWith("P") || n.StartsWith("F02_desk__") || n.StartsWith("F05_enlarger__")
        || n.StartsWith("F14_safelight__") || n == "R08_bulb__pull_cord";
    static float Signed(float a) => a > 180f ? a - 360f : a;
    // a lever exported at +a degrees about its X: its other position is -a
    void FlipX(Transform t, bool other)
    {
        if (t == null) return;
        var e = rest[t].r.eulerAngles;
        t.localRotation = Quaternion.Euler(other ? -Signed(e.x) : Signed(e.x), e.y, e.z);
    }
    static Bounds BoundsOf(Transform t)
    {
        var rs = t.GetComponentsInChildren<Renderer>(true);
        if (rs.Length == 0) return new Bounds(t.position, Vector3.zero);
        var b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds);
        return b;
    }
    static IEnumerator Tw(float sec, Action<float> f)
    {
        for (float t = 0; t < 1f; t += Time.deltaTime / Mathf.Max(0.01f, sec)) { f(Mathf.SmoothStep(0f, 1f, t)); yield return null; }
        f(1f);
    }

    // ------------------------------------------------------------------ pictures
    Texture2D[] dev = new Texture2D[6];
    Texture2D blank, t1, t2, t3, t2eyes, t3smile;
    Texture2D[][] wash = new Texture2D[2][];        // frames 2 and 3 coming up (made from the picture and the blank paper)
    Texture2D negative;
    RenderTexture[] blur;

    void LoadPictures()
    {
        for (int i = 0; i < 6; i++) dev[i] = Resources.Load<Texture2D>("Story/Tex/T12_dev_" + i);
        blank = Resources.Load<Texture2D>("Story/Tex/T12_print_blank");
        t1 = Resources.Load<Texture2D>("Story/Tex/T01_frame1"); t2 = Resources.Load<Texture2D>("Story/Tex/T02_frame2"); t3 = Resources.Load<Texture2D>("Story/Tex/T03_frame3");
        t2eyes = Resources.Load<Texture2D>("Story/Tex/T02_frame2_eyes"); t3smile = Resources.Load<Texture2D>("Story/Tex/T03_frame3_smile");
    }

    // the marks his mistakes and his first try leave on the first print (T13): the white crack of a film torn in the
    // camera (c-03), and the edge that did not come up ("한쪽이 덜 나왔어"). Mixed once for each picture.
    readonly Dictionary<string, Texture2D> flawed = new Dictionary<string, Texture2D>();
    Texture Flaw(Texture tex)
    {
        var src = tex as Texture2D;
        bool late = src == t1 || src == dev[5] || src == dev[4] || src == dev[3];
        if (src == null || !late) return tex;
        bool crack = Has("film_cracked");
        string key = src.name + (crack ? "+crack" : "");
        if (flawed.TryGetValue(key, out var done) && done != null) return done;
        var stain = Resources.Load<Texture2D>("Story/Tex/T13_stain_edge"); var ck = crack ? Resources.Load<Texture2D>("Story/Tex/T13_film_crack") : null;
        if (stain == null && ck == null) return tex;
        int w = src.width, h = src.height;
        var rt = RenderTexture.GetTemporary(w, h, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
        var old = RenderTexture.active; RenderTexture.active = rt;
        GL.PushMatrix(); GL.LoadPixelMatrix(0, w, h, 0);
        Graphics.DrawTexture(new Rect(0, 0, w, h), src);
        if (stain != null && src != dev[3]) Graphics.DrawTexture(new Rect(0, 0, w, h), stain);
        if (ck != null) Graphics.DrawTexture(new Rect(0, 0, w, h), ck);
        GL.PopMatrix();
        var o = new Texture2D(w, h, TextureFormat.RGBA32, true, false);
        o.ReadPixels(new Rect(0, 0, w, h), 0, 0); o.Apply(true); o.wrapMode = TextureWrapMode.Clamp; o.name = key;
        RenderTexture.active = old; RenderTexture.ReleaseTemporary(rt);
        flawed[key] = o;
        return o;
    }

    void SetPicture(Transform t, Texture tex)
    {
        tex = Flaw(tex);
        var r = t != null ? t.GetComponent<Renderer>() : null;
        if (r == null || tex == null) return;
        r.GetPropertyBlock(mpb);
        mpb.SetTexture("_BaseColorMap", tex); mpb.SetTexture("_EmissiveColorMap", tex);
        r.SetPropertyBlock(mpb);
    }

    // frames 2 and 3 have no drawn stages: four steps from blank paper to the picture, mixed once on first use
    Texture2D Wash(int which, float k)
    {
        if (wash[which] == null)
        {
            wash[which] = new Texture2D[4];
            var src = which == 0 ? t2 : t3;
            var rt = RenderTexture.GetTemporary(src.width / 2, src.height / 2, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
            var rb = RenderTexture.GetTemporary(src.width / 2, src.height / 2, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
            Graphics.Blit(src, rt); Graphics.Blit(blank, rb);
            var a = Read(rt); var b = Read(rb);
            RenderTexture.ReleaseTemporary(rt); RenderTexture.ReleaseTemporary(rb);
            var pa = a.GetPixels32(); var pb = b.GetPixels32();
            for (int s = 0; s < 4; s++)
            {
                float w = new[] { 0f, 0.3f, 0.6f, 0.85f }[s];
                var o = new Color32[pa.Length];
                for (int i = 0; i < o.Length; i++) o[i] = Color32.Lerp(pb[i], pa[i], w);
                var tx = new Texture2D(a.width, a.height, TextureFormat.RGBA32, true, false);
                tx.SetPixels32(o); tx.Apply(true); tx.wrapMode = TextureWrapMode.Clamp;
                wash[which][s] = tx;
            }
            Destroy(a); Destroy(b);
        }
        int n = Mathf.Clamp(Mathf.FloorToInt(k * 5f), 0, 4);
        return n >= 4 ? (which == 0 ? t2 : t3) : wash[which][n];
    }
    static Texture2D Read(RenderTexture rt)
    {
        var old = RenderTexture.active; RenderTexture.active = rt;
        var t = new Texture2D(rt.width, rt.height, TextureFormat.RGBA32, false, false);
        t.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0); t.Apply();
        RenderTexture.active = old;
        return t;
    }

    // ------------------------------------------------------------------ the state the flags say
    public void Sync()
    {
        StopAllCoroutines();
        stripUp = null; held = false; busyFan = false; rockAmp = 0f; lineTint = 1f; facePrints = false; faceK = 0f; knobAngle = 0f; reelAngle = 0f; lampOn = false; lampK = 0f; coverDown = false; lifted = null; pourHeld = -1; levelNow = 0f; Level(0f); FilmRing(0f); TimerHand(-1f);
        if (handLight != null) handLight.enabled = false;
        foreach (var kv in rest)
        {
            var t = kv.Key; if (t == null || !Mine(t.name)) continue;
            Rest(t);
            if (t.gameObject.activeSelf != kv.Value.on) t.gameObject.SetActive(kv.Value.on);
        }
        foreach (var kv in nodes) { var r = kv.Value != null ? kv.Value.GetComponent<Renderer>() : null; if (r != null && r.HasPropertyBlock() && kv.Key.StartsWith("N13_")) r.SetPropertyBlock(null); }
        ApplyFlags();
    }

    void ApplyFlags()
    {
        if (room == null) return;
        // door bolt
        var bar = T("N05_door_bolt__bar");
        if (bar != null) { Rest(bar); if (Has("lock_on") && !Has("door_unbolted")) bar.Translate(-0.035f, 0f, 0f, Space.Self); }
        // fan
        FlipX(T("N03_fan_switch__lever"), Has("fan_sw"));
        FlipX(T("N04_breaker_box__lever_1"), Has("fan_tripped") && !Has("fan_fixed"));
        var bd = T("N04_breaker_box__door"); if (bd != null) bd.localRotation = Quaternion.Euler(0f, Has("breaker_open") ? BreakerDoorOpen : 0f, 0f);
        if (Has("fan_cover_off")) CoverDown();
        // desk
        var dr = T("F02_desk__drawer"); if (dr != null) { Rest(dr); if (Has("desk_drawer_open")) dr.Translate(0f, 0f, 0.32f, Space.Self); }
        On("N07_camera_cloth", !Has("cloth_off")); On("N07_camera_cloth__flat__hidden", Has("cloth_off"));
        DrawerColliders();
        On("P04_key", !Has("key_taken"));
        var back = T("P18_film_camera__back_door"); if (back != null) back.localRotation = rest[back].r * Quaternion.Euler(0f, Has("film_out") ? BackDoorOpen : 0f, 0f);
        On("N09_film_canister", !Has("film_out"));
        // film strip: light box -> line -> carrier -> torn on the floor
        bool onBox = Has("film_on_box") && !Has("film_on_line");
        // 2026-11-30: held up before the eyes (StripUp) it stays shown: a Sync in the fork lines had hidden it at once,
        // so the film he tears was never seen
        On("N10_film_strip_lightbox__hidden", onBox || stripUp != null);
        Opal(onBox ? 1f : 0f);
        On("N10_film_strip_line__hidden", Has("film_on_line") && !Has("film_in_carrier"));
        On("N10_film_strip_carrier__hidden", Has("film_in_carrier") && !Has("film_torn"));
        On("N11_torn_film_0__hidden", Has("film_torn")); On("N11_torn_film_1__hidden", Has("film_torn"));
        // safelight filter
        On("F14_safelight__filter_amber__hidden", Has("filter_amber")); On("P23_safelight_filters", !Has("filter_amber"));
        // trays and prints
        for (int i = 0; i < 4; i++) On("P07_dev_tray_" + i + "__liquid__hidden", Has("trays_filled"));
        PlacePrints();
        On("N14_torn_photo_0__hidden", Has("photo_torn")); On("N14_torn_photo_1__hidden", Has("photo_torn")); On("N14_torn_photo_2__hidden", Has("photo_torn"));
        On("N16_photo_frame__hidden", Has("frame_up"));
        On("T11_newspaper__hidden", false);
        SetProjection(false, 0f);
    }

    // where the three prints are, from the flags. Print 1 is the node of the developer tray's paper, prints 2 and 3
    // (clear route only) are the nodes exported in the stop and fix trays.
    static readonly string[] PrintNode = { "N13_print_tray_0__hidden", "N13_print_tray_1__hidden", "N13_print_tray_2__hidden" };
    void PlacePrints()
    {
        bool hung = Has("print_hung"), torn = Has("photo_torn");
        int at = Has("paper_in_3") ? 3 : Has("paper_in_2") ? 2 : Has("paper_in_1") ? 1 : Has("paper_in_0") ? 0 : -1;
        On("N13_print_easel__hidden", Has("paper_on_easel") && at < 0 && !hung);
        var p1 = T(PrintNode[0]);
        if (p1 != null)
        {
            p1.gameObject.SetActive(at >= 0 && !hung);
            if (at >= 0) { PutInTray(p1, at, 0); SetPicture(p1, dev[DevStage(DevNow())]); }
        }
        bool three = Has("printed3");
        for (int k = 1; k < 3; k++)
        {
            var p = T(PrintNode[k]); if (p == null) continue;
            p.gameObject.SetActive(three && !hung);
            if (!three) continue;
            int where = Has("paper_in_3") ? 3 : Has("prints23_done") ? 2 : 0;
            PutInTray(p, where, k);
            SetPicture(p, Wash(k - 1, Has("prints23_done") ? 1f : 0f));
        }
        On("N13_print_line_0__hidden", hung && !torn);
        On("N13_print_line_1__hidden", hung && three); On("N13_print_line_2__hidden", hung && three);
        if (hung) for (int k = 0; k < (three ? 3 : 1); k++) SetPicture(T("N13_print_line_" + LineOf(k) + "__hidden"), k == 0 ? t1 : k == 1 ? t2 : t3);
    }
    // which clip print k (0 = the smiling one, 1 = running, 2 = lying) hangs on. Three prints: the smiling one in the
    // middle, the two he has not looked at on either side (시안 j-02: "웃는 사진이 가운데"). One print: the first clip.
    int LineOf(int k) => k;      // clip 0 is in the middle (under the bulb), 1 to its left, 2 to its right
    Transform LineNode(int k) => T("N13_print_line_" + LineOf(k) + "__hidden");

    // the place of print `k` (0..2) lying in tray `tray` (0..3): the exported place of that tray's paper; the wash
    // tray has none, so the developer tray's is used there. Stacked prints lie a little apart.
    void PutInTray(Transform p, int tray, int k)
    {
        var trayT = T("P07_dev_tray_" + tray); if (trayT == null) return;
        var refPaper = T(PrintNode[Mathf.Min(tray, 2)]); var refTray = T("P07_dev_tray_" + Mathf.Min(tray, 2));
        if (tray == 3) { refPaper = T(PrintNode[0]); refTray = T("P07_dev_tray_0"); }
        Vector3 off = restWorld[refPaper].p - restWorld[refTray].p;
        p.SetParent(trayT, true);
        // the print answers to the tray it lies in (its click shape was made for the tray it was exported in)
        var part = p.GetComponent<HotspotPart>();
        if (part != null) { var hs = HotOf("P07_dev_tray_" + tray); if (hs != null) part.owner = hs; }
        p.position = trayT.position + off + new Vector3(k == 1 ? -0.022f : k == 2 ? 0.02f : 0f, k * 0.0006f, k == 1 ? 0.018f : k == 2 ? -0.02f : 0f);
        p.rotation = restWorld[T(PrintNode[0])].r * Quaternion.Euler(0f, PrintYaw + (k == 1 ? 9f : k == 2 ? -7f : 0f), 0f);
    }

    readonly Dictionary<string, Hotspot> hots = new Dictionary<string, Hotspot>();
    Hotspot HotOf(string id)
    {
        if (hots.Count == 0) foreach (var h in FindObjectsByType<Hotspot>(FindObjectsInactive.Include, FindObjectsSortMode.None)) hots[h.id] = h;
        return hots.TryGetValue(id, out var x) ? x : null;
    }

    float DevNow()
    {
        if (Has("print_1_up")) return 1f;
        float d = Has("print_half") ? 0.6f : 0f;
        if (flow != null && flow.GestureOn && flow.WaitHow == "rock")
        {
            if (flow.TopKey == "h-02") d = 0.6f * flow.GestureProgress;
            else if (flow.TopKey == "h-02#2") d = 0.6f + 0.4f * flow.GestureProgress;
        }
        return d;
    }
    static int DevStage(float d) => Mathf.Clamp(Mathf.FloorToInt(d * 5f + 0.02f), 0, 5);

    void Opal(float k)
    {
        var g = T("P14_light_box__glass"); var r = g != null ? g.GetComponent<Renderer>() : null;
        if (r == null) return;
        if (k <= 0f) { r.SetPropertyBlock(null); return; }
        r.GetPropertyBlock(mpb);
        mpb.SetColor("_EmissiveColor", new Color(1f, 0.97f, 0.9f) * 0.6f * k);
        r.SetPropertyBlock(mpb);
        mpb.Clear();
    }

    // what lies in the drawer can be aimed at only when it can be seen (the aim assist for small things found the
    // camera through the shut drawer front)
    void DrawerColliders()
    {
        bool open = Has("desk_drawer_open"), bare = open && Has("cloth_off");
        Col("N07_camera_cloth", open); Col("P23_safelight_filters", open); Col("N07_camera_cloth__flat__hidden", false);
        if (!held) Col("P18_film_camera", bare);
    }
    void Col(string node, bool on)
    {
        var t = T(node); if (t == null) return;
        foreach (var c in t.GetComponentsInChildren<Collider>(true)) c.enabled = on;
    }

    bool coverDown;
    // the dust cover taken off: laid on whatever stands under the fan (the plan chest), or on the floor
    void CoverDown()
    {
        var c = T("N02_fan_cover"); if (c == null) return;
        On("N02_fan_cover__dust", false);
        if (coverDown) return;
        coverDown = true;
        var home = restWorld[c];
        c.rotation = Quaternion.AngleAxis(90f, Vector3.forward) * home.r;
        float y = 0f;
        var under = T("F10_flat_file");
        var at = new Vector3(home.p.x - 0.3f, 0f, home.p.z);
        if (under != null) { var b = BoundsOf(under); if (at.x > b.min.x && at.x < b.max.x && at.z > b.min.z && at.z < b.max.z) y = b.max.y; else at = new Vector3(home.p.x - 0.25f, 0f, home.p.z + 0.1f); }
        c.position = at;
        var cb = BoundsOf(c);
        c.position += new Vector3(at.x - cb.center.x, y + 0.002f - cb.min.y, at.z - cb.center.z);
    }

    // ------------------------------------------------------------------ fx from the step table
    // the flag each lasting change sets (also when a dev start skips over it)
    static readonly Dictionary<string, string> FlagOf = new Dictionary<string, string>
    {
        { "fan_try", "fan_sw" }, { "film_out", "film_out" }, { "film_on_box", "film_on_box" }, { "film_to_line", "film_on_line" },
        { "film_in", "film_in_carrier" }, { "paper_out", "paper_on_easel" }, { "fill_trays", "trays_filled" },
        { "tear_photo", "photo_torn" }, { "frame", "frame_up" }, { "unbolt", "door_unbolted" },
    };
    static void Split(string fx, out string name, out string arg)
    {
        var p = fx.Split(':');
        name = p.Length > 1 ? p[1] : ""; arg = p.Length > 2 ? p[2] : "";
    }
    public void Skip(string fx)
    {
        Split(fx, out var name, out var arg);
        if (FlagOf.TryGetValue(name, out var f)) GameState.Set(f);
        if (name == "paper_to") GameState.Set("paper_in_" + arg);
        if (name == "prints23" && arg == "done") GameState.Set("prints23_done");
    }

    // null: not one of ours. Otherwise the caller waits for it (the short ones return at once and run on their own).
    public IEnumerator Fx(string fx)
    {
        if (!fx.StartsWith("r:")) return null;
        if (room == null) return Nothing();
        Split(fx, out var name, out var arg);
        int n = 0; int.TryParse(arg, out n);
        switch (name)
        {
            case "bolt": return Go(Bolt(true));
            case "unbolt": GameState.Set("door_unbolted"); return Go(Bolt(false));
            case "fan_try": GameState.Set("fan_sw"); return Go(FanTry(true));
            case "switch_dead": return Go(SwitchDead());
            case "cover_off": return Go(CoverOff());
            case "breaker_open": return Go(BreakerOpen());
            case "breaker_fail": return Go(BreakerFail());
            case "breaker_up": return Go(BreakerUp());
            case "drawer_locked": return Go(DrawerLocked());
            case "tank_key": return Go(TankKey());
            case "drawer_open": return Go(DrawerOpen());
            case "cloth_off": return Go(ClothOff());
            case "cam_look": return CamLook();
            case "cam_down": return CamDown();
            case "film_out": return FilmOut();
            case "pour_stock": return PourStock(n);
            case "pour_one": return PourOneMark(n);
            case "pour_done": return PourDone(n);
            case "pour_fail": return PourFail();
            case "store": return Store(n);
            case "reel_in": return ReelIn();
            case "tank_pour": return TankPour(n);
            case "tank_drain": return TankDrain();
            case "film_on_box": return Go(FilmOnBox());
            case "film_to_line": GameState.Set("film_on_line"); ApplyFilm(); return Nothing();
            case "filter_swap": return Go(FilterSwap());
            case "film_in": return FilmIn();
            case "lamp_off": lampOn = false; return Nothing();
            case "paper_out": return PaperOut();
            case "expose": return Expose();
            case "fill_trays": return Go(FillTrays());
            case "paper_to": return PaperTo(n);
            case "prints23": if (arg == "done") GameState.Set("prints23_done"); PlacePrints(); return Nothing();
            case "tear_film": return TearFilm();
            case "strip_up": return Go(StripUp());
            case "hang": return Hang();
            case "cord": return Go(Cord());
            case "tear_photo": return TearPhoto();
            case "eyes": SetPicture(LineNode(1), t2eyes); return Nothing();
            case "lift": return Lift(n);
            case "unlift": return Unlift();
            case "carry": return Go(Carry());
            case "frame_in": return FrameIn();
            case "pan_prints": return PanPrints();
            case "climb": return Go(Climb());
            case "floor_look": return FloorLook();
            case "smile": return Go(Smile());
            case "frame": return Frame();
            case "murder_still": return MurderStill();
            case "face_prints": return FacePrints();
        }
        Debug.LogWarning("Room3: unknown fx " + fx);
        return Nothing();
    }
    static IEnumerator Nothing() { yield break; }
    IEnumerator Go(IEnumerator e) { StartCoroutine(e); yield break; }

    void ApplyFilm()
    {
        bool onBox = Has("film_on_box") && !Has("film_on_line");
        On("N10_film_strip_lightbox__hidden", onBox || stripUp != null); Opal(onBox ? 1f : 0f);
        On("N10_film_strip_line__hidden", Has("film_on_line") && !Has("film_in_carrier"));
        On("N10_film_strip_carrier__hidden", Has("film_in_carrier") && !Has("film_torn"));
    }

    // ---- b-02 / j-06: the bolt
    IEnumerator Bolt(bool shut)
    {
        var bar = T("N05_door_bolt__bar"); if (bar == null) yield break;
        Vector3 a = bar.localPosition, b = rest[bar].p + (shut ? rest[bar].r * new Vector3(-0.035f, 0f, 0f) : Vector3.zero);
        yield return Tw(0.22f, k => bar.localPosition = Vector3.Lerp(a, b, k));
    }
    public void Unbolt() { if (room != null && Has("lock_on") && !Has("door_unbolted")) { GameState.Set("door_unbolted"); StartCoroutine(Bolt(false)); } }

    // ---- b-04 / k-05: the fan
    bool busyFan; float rotorSpeed, rotorAngle;
    IEnumerator FanTry(bool flip)
    {
        busyFan = true;
        var lever = T("N03_fan_switch__lever"); var rotor = T("N01_fan__rotor"); var fan = T("N01_fan");
        if (flip && lever != null) { float a0 = Signed(rest[lever].r.eulerAngles.x); yield return Tw(0.08f, k => lever.localRotation = Quaternion.Euler(Mathf.Lerp(a0, -a0, k), 0f, 0f)); }
        // it tries: turns, catches, rattles in its frame, and the breaker falls
        float t = 0f; Vector3 home = fan != null ? rest[fan].p : Vector3.zero;
        while (t < 2.7f)
        {
            t += Time.deltaTime;
            rotorSpeed = t < 0.8f ? Mathf.Lerp(0f, 500f, t / 0.8f) : 200f + 260f * Mathf.PerlinNoise(t * 9f, 0.3f);
            if (t > 0.8f && fan != null) fan.localPosition = home + new Vector3(Mathf.Sin(t * 83f), Mathf.Sin(t * 71f + 1f), 0f) * 0.0025f;
            yield return null;
        }
        if (fan != null) fan.localPosition = home;
        FlipX(T("N04_breaker_box__lever_1"), true);
        yield return Tw(0.5f, k => rotorSpeed = Mathf.Lerp(300f, 0f, k));
        rotorSpeed = 0f; busyFan = false;
    }
    IEnumerator SwitchDead()      // pressed again with the breaker down: the lever clicks off and on, nothing answers
    {
        var lever = T("N03_fan_switch__lever"); if (lever == null) yield break;
        float on = -Signed(rest[lever].r.eulerAngles.x);
        yield return Tw(0.08f, k => lever.localRotation = Quaternion.Euler(Mathf.Lerp(on, -on, k), 0f, 0f));
        yield return new WaitForSeconds(0.35f);
        yield return Tw(0.08f, k => lever.localRotation = Quaternion.Euler(Mathf.Lerp(-on, on, k), 0f, 0f));
    }
    IEnumerator CoverOff()
    {
        var c = T("N02_fan_cover"); if (c == null) yield break;
        Vector3 p0 = c.position; Vector3 outDir = new Vector3(-Mathf.Sign(p0.x), 0f, 0f);
        yield return Tw(0.35f, k => c.position = p0 + outDir * 0.09f * k + new Vector3(0f, Mathf.Sin(k * 20f) * 0.004f, 0f));
        // the dust comes down
        var dust = T("N02_fan_cover__dust");
        var puff = MakeDust(p0 + outDir * 0.1f);
        yield return Tw(0.45f, k => c.rotation = restWorld[c].r * Quaternion.Euler(0f, 0f, Mathf.Sin(k * Mathf.PI * 3f) * 14f));
        if (dust != null) dust.gameObject.SetActive(false);
        Vector3 a = c.position; Quaternion ra = c.rotation;
        coverDown = false; CoverDown();
        Vector3 b = c.position; Quaternion rb = c.rotation;
        yield return Tw(0.7f, k => { c.position = Vector3.Lerp(a, b, k) + Vector3.up * Mathf.Sin(k * Mathf.PI) * 0.05f; c.rotation = Quaternion.Slerp(ra, rb, k); });
        Destroy(puff, 3f);
    }
    GameObject MakeDust(Vector3 at)
    {
        var go = new GameObject("fan_dust");
        go.transform.position = at;
        var ps = go.AddComponent<ParticleSystem>();
        ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
        var m = ps.main; m.duration = 0.6f; m.loop = false; m.startLifetime = 2.2f; m.startSpeed = 0.25f; m.startSize = new ParticleSystem.MinMaxCurve(0.02f, 0.06f);
        m.startColor = new Color(0.45f, 0.42f, 0.38f, 0.55f); m.gravityModifier = 0.25f; m.maxParticles = 160;
        m.startSize = new ParticleSystem.MinMaxCurve(0.012f, 0.045f); m.startRotation = new ParticleSystem.MinMaxCurve(0f, 6.28f);
        var em = ps.emission; em.rateOverTime = 0f; em.SetBursts(new[] { new ParticleSystem.Burst(0f, 130) });
        var sh = ps.shape; sh.shapeType = ParticleSystemShapeType.Box; sh.scale = new Vector3(0.05f, 0.3f, 0.3f);
        var col = ps.colorOverLifetime; col.enabled = true;
        var g = new Gradient(); g.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) }, new[] { new GradientAlphaKey(0.7f, 0f), new GradientAlphaKey(0f, 1f) });
        col.color = g;
        var rr = go.GetComponent<ParticleSystemRenderer>();
        var sh2 = Shader.Find("HDRP/Unlit");
        if (sh2 != null)
        {
            var mat = new Material(sh2);
            // soft round motes, dim as the room is (unlit: the safelight does not reach them)
            var dot = new Texture2D(32, 32, TextureFormat.RGBA32, false);
            for (int y = 0; y < 32; y++) for (int x = 0; x < 32; x++)
            { float d = Vector2.Distance(new Vector2(x, y), new Vector2(15.5f, 15.5f)) / 15.5f; dot.SetPixel(x, y, new Color(1f, 1f, 1f, Mathf.Clamp01(1f - d) * Mathf.Clamp01(1f - d))); }
            dot.Apply();
            mat.SetTexture("_UnlitColorMap", dot);
            bool amber = Has("filter_amber"), bulb = Has("bulb_on");
            mat.SetColor("_UnlitColor", bulb ? new Color(0.5f, 0.47f, 0.42f, 0.6f) : amber ? new Color(0.32f, 0.2f, 0.08f, 0.6f) : new Color(0.3f, 0.07f, 0.06f, 0.6f));
            mat.SetFloat("_SurfaceType", 1f); mat.SetFloat("_BlendMode", 0f);
            HDMaterial.ValidateMaterial(mat);
            rr.sharedMaterial = mat;
        }
        ps.Play();
        return go;
    }
    IEnumerator BreakerOpen()
    {
        GameState.Set("breaker_open");
        var d = T("N04_breaker_box__door"); if (d == null) yield break;
        yield return Tw(0.5f, k => d.localRotation = Quaternion.Euler(0f, BreakerDoorOpen * k, 0f));
    }
    IEnumerator LeverTo(bool down, float sec)
    {
        var l = T("N04_breaker_box__lever_1"); if (l == null) yield break;
        float up = Signed(rest[l].r.eulerAngles.x), a = Signed(l.localEulerAngles.x), b = down ? -up : up;
        yield return Tw(sec, k => l.localRotation = Quaternion.Euler(Mathf.Lerp(a, b, k), 0f, 0f));
    }
    IEnumerator BreakerFail()     // raised before the dust is out: the fan rattles again and it falls
    {
        yield return LeverTo(false, 0.1f);
        yield return FanTry(false);
        yield return LeverTo(true, 0.06f);
    }
    IEnumerator BreakerUp()
    {
        yield return LeverTo(false, 0.1f);
        float s0 = rotorSpeed;
        yield return Tw(1.6f, k => rotorSpeed = Mathf.Lerp(s0, 900f, k));
    }

    // ---- c-01: drawer, tank, cloth
    IEnumerator DrawerLocked()
    {
        var d = T("F02_desk__drawer"); if (d == null) yield break;
        Vector3 p = rest[d].p, dir = rest[d].r * Vector3.forward;
        yield return Tw(0.3f, k => d.localPosition = p + dir * 0.006f * Mathf.Sin(k * Mathf.PI * 3f));
        d.localPosition = p;
    }
    IEnumerator TankKey()
    {
        var lid = T("P12_dev_tank__lid"); var key = T("P04_key");
        if (lid == null) yield break;
        Vector3 lp = rest[lid].p; Quaternion lr = rest[lid].r;
        yield return Tw(0.3f, k => lid.localRotation = lr * Quaternion.Euler(0f, -30f * k, 0f));
        yield return Tw(0.45f, k => lid.localPosition = lp + new Vector3(0f, 0.09f * k, 0f) + lr * new Vector3(0f, 0f, 0.13f * k * k));
        if (key != null)
        {
            Vector3 kp = key.position;
            yield return Tw(0.5f, k => key.position = kp + Vector3.up * 0.14f * k);
            yield return new WaitForSeconds(0.35f);
            key.gameObject.SetActive(false);
        }
        yield return Tw(0.4f, k => lid.localPosition = Vector3.Lerp(lp + new Vector3(0f, 0.09f, 0f) + lr * new Vector3(0f, 0f, 0.13f), lp, k));
        yield return Tw(0.2f, k => lid.localRotation = lr * Quaternion.Euler(0f, -30f * (1f - k), 0f));
    }
    IEnumerator DrawerOpen()
    {
        var d = T("F02_desk__drawer"); if (d == null) yield break;
        Vector3 p = rest[d].p, dir = rest[d].r * Vector3.forward;
        yield return Tw(0.7f, k => d.localPosition = p + dir * 0.32f * k);
        GameState.Set("desk_drawer_open");
        DrawerColliders();
    }
    IEnumerator ClothOff()
    {
        var c = T("N07_camera_cloth"); var flat = T("N07_camera_cloth__flat__hidden");
        if (c == null) yield break;
        Vector3 s = rest[c].s, p = rest[c].p;
        yield return Tw(0.45f, k => { c.localScale = new Vector3(s.x * (1f + 0.15f * k), s.y * (1f - 0.9f * k), s.z * (1f + 0.15f * k)); });
        c.gameObject.SetActive(false); c.localScale = s;
        if (flat != null) flat.gameObject.SetActive(true);
        GameState.Set("cloth_off");
        DrawerColliders();
    }

    // ---- c-02 / c-03: the camera in the hand
    bool held; Light handLight;
    // the thing is in his hands now (its click box is off while held: Flow3 lets a press or the wheel act on it)
    public bool Holds(string id) => held && id == "P18_film_camera";
    public bool HandsFull => held;
    Transform Cam => T("P18_film_camera");
    IEnumerator HoldTo(Vector3 lp, Quaternion lr, float sec)
    {
        var c = Cam; if (c == null) yield break;
        var eye = insp.cam.transform;
        if (!held)
        {
            held = true;
            c.SetParent(eye, true);
            foreach (var col in c.GetComponentsInChildren<Collider>(true)) col.enabled = false;
            if (handLight == null)
            {
                var go = new GameObject("hand_light");
                go.transform.SetParent(eye, false); go.transform.localPosition = new Vector3(-0.12f, 0.1f, 0.05f);
                handLight = go.AddComponent<Light>(); go.AddComponent<HDAdditionalLightData>();
                handLight.type = LightType.Point; handLight.range = 0.9f; handLight.shadows = LightShadows.None;
                handLight.lightUnit = UnityEngine.Rendering.LightUnit.Lumen;
                go.GetComponent<HDAdditionalLightData>().affectsVolumetric = false;
            }
            handLight.color = Has("filter_amber") ? new Color(0.91f, 0.54f, 0.14f) : new Color(0.85f, 0.2f, 0.17f);
            handLight.intensity = 9f;       // only enough to see what is held (the tag itself is read in its own colours) handLight.enabled = true;
        }
        Vector3 p0 = c.localPosition; Quaternion r0 = c.localRotation;
        yield return Tw(sec, k => { c.localPosition = Vector3.Lerp(p0, lp, k); c.localRotation = Quaternion.Slerp(r0, lr, k); });
    }
    IEnumerator CamLook()
    {
        // its back to the eyes, the paper-tape tag in the middle
        yield return HoldTo(HoldBack, Quaternion.Euler(-8f, 0f, 0f), 0.7f);
        readExtra = T("T09_camera_sticker");
    }
    IEnumerator CamDown()
    {
        readExtra = null;
        var c = Cam; if (c == null || !held) yield break;
        var home = rest[c];
        c.SetParent(home.parent, true);
        Vector3 p0 = c.localPosition; Quaternion r0 = c.localRotation;
        yield return Tw(0.6f, k => { c.localPosition = Vector3.Lerp(p0, home.p, k) + Vector3.up * Mathf.Sin(k * Mathf.PI) * 0.04f; c.localRotation = Quaternion.Slerp(r0, home.r, k); });
        held = false; if (handLight != null) handLight.enabled = false;
        DrawerColliders();
    }
    IEnumerator CrankBegin()
    {
        // from above and a little behind: the rewind crank at the top left, its arm unfolded
        readExtra = null;        // 2026-12-01: the camera now stays in the hands from c-02; the tag was being read
        crankTurning = true;
        yield return HoldTo(HoldCrank, Quaternion.Euler(-58f, 0f, 0f), 0.6f);
        crankTurning = false;
        var arm = T("P18_film_camera__rewind_crank__arm");
        if (arm != null) { var r0 = rest[arm].r; yield return Tw(0.2f, k => arm.localRotation = r0 * Quaternion.Euler(0f, 0f, 180f * k)); }
    }
    bool crankTurning;
    IEnumerator ButtonPress()
    {
        var c = Cam; var btn = T("P18_film_camera__rewind_button"); if (c == null) yield break;
        // 2026-12-05: a quick drag pressed the button while the camera was still turning up to the crank; both moved it
        // and it jumped back to "under" at the end. Turn over only once it is up, from where it is.
        while (crankTurning) yield return null;
        Quaternion top = Quaternion.Euler(-58f, 0f, 0f), under = Quaternion.Euler(72f, 0f, 0f);
        Vector3 pt = HoldCrank, pu = HoldCrank + new Vector3(0f, 0.09f, 0f);
        Quaternion r0 = c.localRotation; Vector3 p0 = c.localPosition;
        yield return Tw(0.3f, k => { c.localRotation = Quaternion.Slerp(r0, under, k); c.localPosition = Vector3.Lerp(p0, pu, k); });
        if (btn != null) { Vector3 b0 = rest[btn].p; yield return Tw(0.12f, k => btn.localPosition = b0 + new Vector3(0f, 0.0012f * k, 0f)); }
        // 2026-12-05 (user: "지시 자막 나올때까지 내린거 유지 … 지금은 바로 올라가니까"): stay turned over on the pressed
        // button through the [딸깍] (1.2 s) until "단추가 눌렸다…" is up, then come back to the crank
        yield return new WaitForSeconds(1.35f);
        yield return Tw(0.4f, k => { c.localRotation = Quaternion.Slerp(under, top, k); c.localPosition = Vector3.Lerp(pu, pt, k); });
    }
    IEnumerator FilmOut()
    {
        GameState.Set("film_out");
        var c = Cam; var back = T("P18_film_camera__back_door"); var can = T("N09_film_canister"); var arm = T("P18_film_camera__rewind_crank__arm");
        if (c == null) yield break;
        if (!held) yield return HoldTo(HoldBack, Quaternion.Euler(-8f, 0f, 0f), 0.4f);
        if (arm != null) arm.localRotation = rest[arm].r;
        Quaternion r0 = c.localRotation; Vector3 p0 = c.localPosition;
        yield return Tw(0.4f, k => { c.localRotation = Quaternion.Slerp(r0, Quaternion.Euler(-8f, 0f, 0f), k); c.localPosition = Vector3.Lerp(p0, HoldBack, k); });
        On("N09_film_canister__leader", false);
        if (back != null) { var b0 = rest[back].r; yield return Tw(0.45f, k => back.localRotation = b0 * Quaternion.Euler(0f, BackDoorOpen * k, 0f)); }
        if (can != null)
        {
            Vector3 cp = can.localPosition;
            yield return Tw(0.5f, k => can.localPosition = cp + new Vector3(0f, 0f, -0.07f * k));
            yield return new WaitForSeconds(0.5f);
            can.gameObject.SetActive(false);
        }
        yield return CamDown();
    }

    // ---- d-02: stock bottle -> cylinder -> storage bottle
    // 2026-12-01 (user: "약품 20칸 넣는 건 너무 많음, 물 아니라 세정액, 칸 방식으로 통일"): the cylinder holds six marks;
    // every chemical is stock marks + 세정액 marks (developer 1+2, stop 1+4, fix 1+3)
    public const float CylCap = 6f;
    static readonly float[] StockMarks = { 1f, 1f, 1f };
    void Level(float marks)
    {
        var l = T("P11_graduate__liquid"); if (l == null) return;
        var s = rest[l].s; l.localScale = new Vector3(s.x, Mathf.Max(0.002f, marks / CylCap), s.z);
    }
    float levelNow;
    // a vessel lifted from its place, tipped over `target`'s mouth and put back; `during` gets 0..1 while it pours
    IEnumerator Pour(Transform v, Transform cap, Vector3 mouthOfTarget, float height, float sec, Action<float> during)
    {
        Vector3 home = v.position; Quaternion hr = v.rotation;
        Vector3 capP = cap != null ? cap.localPosition : Vector3.zero;
        if (cap != null) yield return Tw(0.25f, k => { cap.localPosition = capP + new Vector3(0f, 0.03f * k, 0f); cap.localRotation = rest[cap].r * Quaternion.Euler(0f, 200f * k, 0f); });
        if (cap != null) cap.gameObject.SetActive(false);
        Vector3 d = home - mouthOfTarget; d.y = 0f;
        if (d.sqrMagnitude < 1e-4f) d = new Vector3(-1f, 0f, 0f);
        d.Normalize();
        // tipped 108 degrees toward the target, its own mouth just above and inside the target's rim (`height` is no
        // longer guessed: MouthLocal measures it)
        Quaternion tip = Quaternion.AngleAxis(108f, Vector3.Cross(Vector3.up, -d)) * hr;
        Vector3 want = mouthOfTarget + Vector3.up * PourAbove + d * PourInside;
        Vector3 over = PlaceMouth(v, home, hr, tip, MouthLocal(v), want);
        Vector3 lift = Vector3.Lerp(home, over, 0.5f) + Vector3.up * 0.12f;
        yield return Tw(0.45f, k => v.position = Vector3.Lerp(home, lift, k));
        yield return Tw(0.45f, k => { v.position = Vector3.Lerp(lift, over, k); v.rotation = Quaternion.Slerp(hr, tip, k); });
        Sfx.Play(pourOut ? "pour_out" : "pour_in", 0.4f);
        Stream(want, mouthOfTarget - Vector3.up * 0.05f, sec);
        yield return Tw(sec, k => { if (during != null) during(k); });
        yield return Tw(0.4f, k => { v.position = Vector3.Lerp(over, lift, k); v.rotation = Quaternion.Slerp(tip, hr, k); });
        yield return Tw(0.4f, k => v.position = Vector3.Lerp(lift, home, k));
        v.position = home; v.rotation = hr;
        if (cap != null)
        {
            cap.gameObject.SetActive(true);
            yield return Tw(0.2f, k => { cap.localPosition = capP + new Vector3(0f, 0.03f * (1f - k), 0f); cap.localRotation = rest[cap].r * Quaternion.Euler(0f, 200f * (1f - k), 0f); });
            cap.localPosition = capP; cap.localRotation = rest[cap].r;
        }
    }
    // the liquid seen falling from the tipped vessel into the one below (a thin unlit thread, for `sec` seconds)
    void Stream(Vector3 from, Vector3 to, float sec)
    {
        var go = new GameObject("pour_stream");
        var lr = go.AddComponent<LineRenderer>();
        lr.positionCount = 2; lr.SetPosition(0, from); lr.SetPosition(1, to);
        lr.startWidth = 0.005f; lr.endWidth = 0.0035f; lr.numCapVertices = 2; lr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        var sh = Shader.Find("HDRP/Unlit");
        if (sh != null)
        {
            var mat = new Material(sh);
            bool amber = Has("filter_amber"), bulb = Has("bulb_on"), dark = Has("lights_off");
            mat.SetColor("_UnlitColor", dark ? new Color(0.02f, 0.02f, 0.02f, 0.5f) : bulb ? new Color(0.62f, 0.56f, 0.44f, 0.7f) : amber ? new Color(0.5f, 0.3f, 0.1f, 0.7f) : new Color(0.5f, 0.1f, 0.08f, 0.7f));
            mat.SetFloat("_SurfaceType", 1f); mat.SetFloat("_BlendMode", 0f);
            HDMaterial.ValidateMaterial(mat);
            lr.sharedMaterial = mat;
        }
        Destroy(go, sec);
    }

    // d-02 시안 2: marks are counted. The first press lifts the bottle over the cylinder; every press tips it for one
    // mark; the storage bottle ends it: the bottle goes back, water comes up (developer: twice the stock; the others:
    // to the top mark) and the cylinder is emptied into the storage bottle.
    public bool BottleOut => pourHeld >= 0;      // a stock bottle is out of its place, over the cylinder
    int pourHeld = -1; Vector3 pourHome, pourOver, pourOverWait, pourMouth; Quaternion pourHr, pourTip, pourWait; Transform pourCap; Vector3 pourCapP;
    IEnumerator PourOneMark(int i)
    {
        var v = T("P08_chem_bottle_" + i); if (v == null) yield break;
        Vector3 mouth = Mouth("P11_graduate");
        if (pourHeld >= 0 && pourHeld != i) yield return ReturnHeld();     // the stock goes back to its place before the 세정액
        if (pourHeld != i)
        {
            pourHeld = i; pourHome = v.position; pourHr = v.rotation;
            pourCap = T("P08_chem_bottle_" + i + "__cap");
            if (pourCap != null)
            {
                pourCapP = pourCap.localPosition; var cap = pourCap;
                yield return Tw(0.2f, k => { cap.localPosition = pourCapP + new Vector3(0f, 0.03f * k, 0f); cap.localRotation = rest[cap].r * Quaternion.Euler(0f, 200f * k, 0f); });
                cap.gameObject.SetActive(false);
            }
            Vector3 d = pourHome - mouth; d.y = 0f; if (d.sqrMagnitude < 1e-4f) d = new Vector3(-1f, 0f, 0f); d.Normalize();
            var axis = Vector3.Cross(Vector3.up, -d);
            pourTip = Quaternion.AngleAxis(108f, axis) * pourHr; pourWait = Quaternion.AngleAxis(72f, axis) * pourHr;
            pourMouth = mouth + Vector3.up * PourAbove + d * PourInside;
            var ml = MouthLocal(v);
            pourOver = PlaceMouth(v, pourHome, pourHr, pourTip, ml, pourMouth);
            // between marks the bottle rests less tipped with its mouth still right over the cylinder (2 cm higher):
            // at the pouring place it had hung its mouth ~18 cm above the rim, floating
            pourOverWait = PlaceMouth(v, pourHome, pourHr, pourWait, ml, pourMouth + Vector3.up * 0.02f);
            Vector3 lift = Vector3.Lerp(pourHome, pourOverWait, 0.5f) + Vector3.up * 0.12f;
            yield return Tw(0.3f, k => v.position = Vector3.Lerp(pourHome, lift, k));
            yield return Tw(0.3f, k => { v.position = Vector3.Lerp(lift, pourOverWait, k); v.rotation = Quaternion.Slerp(pourHr, pourWait, k); });
        }
        yield return Tw(0.1f, k => { v.rotation = Quaternion.Slerp(pourWait, pourTip, k); v.position = Vector3.Lerp(pourOverWait, pourOver, k); });
        Sfx.Play("pour", 0.3f);
        Stream(pourMouth, Surface("P11_graduate", mouth), 0.28f);
        float from = levelNow, to = Mathf.Min(CylCap, levelNow + 1f);
        yield return Tw(0.28f, k => { levelNow = Mathf.Lerp(from, to, k); Level(levelNow); });
        yield return Tw(0.1f, k => { v.rotation = Quaternion.Slerp(pourTip, pourWait, k); v.position = Vector3.Lerp(pourOver, pourOverWait, k); });
    }
    // the bottle in the hand goes back to its place and is capped
    IEnumerator ReturnHeld()
    {
        var v = pourHeld >= 0 ? T("P08_chem_bottle_" + pourHeld) : null;
        if (v != null)
        {
            Vector3 lift = Vector3.Lerp(pourHome, pourOverWait, 0.5f) + Vector3.up * 0.12f, p0 = v.position; Quaternion r0 = v.rotation;
            yield return Tw(0.3f, k => { v.position = Vector3.Lerp(p0, lift, k); v.rotation = Quaternion.Slerp(r0, pourHr, k); });
            yield return Tw(0.3f, k => v.position = Vector3.Lerp(lift, pourHome, k));
            v.position = pourHome; v.rotation = pourHr;
            if (pourCap != null)
            {
                var cap = pourCap; cap.gameObject.SetActive(true);
                yield return Tw(0.2f, k => { cap.localPosition = pourCapP + new Vector3(0f, 0.03f * (1f - k), 0f); cap.localRotation = rest[cap].r * Quaternion.Euler(0f, 200f * (1f - k), 0f); });
                cap.localPosition = pourCapP; cap.localRotation = rest[cap].r;
            }
        }
        pourHeld = -1;
    }
    // the marks were right: the bottle goes back and the cylinder is emptied into the storage bottle (no water: the
    // 세정액 was counted in by hand)
    IEnumerator PourDone(int i)
    {
        yield return ReturnHeld();
        yield return Empty("N15_storage_bottle_" + i);
    }
    // the marks were wrong: the bottle goes back and the cylinder goes down the sink, to begin again
    IEnumerator PourFail()
    {
        yield return ReturnHeld();
        yield return new WaitForSeconds(0.3f);
        yield return Empty(null);
    }

    Vector3 Mouth(string node) { var t = T(node); if (t == null) return Vector3.zero; var b = BoundsOf(t); return new Vector3(b.center.x, b.max.y, b.center.z); }
    // 2026-11-30 (user: "약병을 따를 때 물 따르는 것이랑 옵젝이 겹치고"): the vessel was placed by a guessed height, so
    // its body hung over the cylinder and the poured thread came out of its side. The real mouth of a vessel standing
    // upright (top centre of what is shown, cap left out), in its own space; then the tipped vessel is placed so that
    // mouth is just above and inside the target's rim, the body away from it, and the thread falls from that mouth.
    Vector3 MouthLocal(Transform v)
    {
        Bounds b = default; bool any = false;
        foreach (var r in v.GetComponentsInChildren<Renderer>(false))
        {
            if (!r.enabled || r.name.Contains("__cap") || r.transform.parent != null && r.transform.parent.name.Contains("__cap")) continue;
            if (!any) { b = r.bounds; any = true; } else b.Encapsulate(r.bounds);
        }
        if (!any) b = BoundsOf(v);
        return v.InverseTransformPoint(new Vector3(b.center.x, b.max.y, b.center.z));
    }
    public static float PourAbove = 0.06f, PourInside = 0.012f;
    // where the vessel's position goes so that, at rotation `tipped`, its mouth (`mouthL`, measured at rotation `upright`) is at `want`
    static Vector3 PlaceMouth(Transform v, Vector3 home, Quaternion upright, Quaternion tipped, Vector3 mouthL, Vector3 want)
    {
        Vector3 off = v.TransformPoint(mouthL) - v.position;                // with v at home and upright
        return want - tipped * Quaternion.Inverse(upright) * off;
    }
    // the liquid surface of the cylinder now (for the falling thread)
    Vector3 Surface(string node, Vector3 mouth)
    {
        var t = T(node); if (t == null) return mouth - Vector3.up * 0.05f;
        var b = BoundsOf(t);
        return new Vector3(mouth.x, Mathf.Lerp(b.min.y + 0.01f, b.max.y - 0.01f, Mathf.Clamp01(levelNow / CylCap)), mouth.z);
    }
    IEnumerator PourStock(int i)
    {
        var bottle = T("P08_chem_bottle_" + i); if (bottle == null) yield break;
        float from = levelNow, to = i < 3 ? StockMarks[i] : CylCap;
        yield return Pour(bottle, T("P08_chem_bottle_" + i + "__cap"), Mouth("P11_graduate"), 0.19f, 0.9f, k => { levelNow = Mathf.Lerp(from, to, k); Level(levelNow); });
        if (i >= 3)       // the wrong bottle: it goes down the sink
        {
            yield return new WaitForSeconds(0.8f);
            yield return Empty(null);
            yield break;
        }
        // water up to the top mark
        Sfx.Play("pour", 0.35f);
        yield return Tw(1.0f, k => { levelNow = Mathf.Lerp(to, CylCap, k); Level(levelNow); });
    }
    // the cylinder emptied into a storage bottle (or, node == null, into the sink)
    IEnumerator Empty(string intoNode)
    {
        var g = T("P11_graduate"); if (g == null) yield break;
        Vector3 mouth = intoNode != null ? Mouth(intoNode) : new Vector3(g.position.x - 0.22f, g.position.y - 0.05f, g.position.z - 0.25f);
        var cap = intoNode != null ? T(intoNode + "__cap") : null;
        Vector3 capP = cap != null ? cap.localPosition : Vector3.zero;
        if (cap != null) { yield return Tw(0.2f, k => cap.localPosition = capP + new Vector3(0f, 0.03f * k, 0f)); cap.gameObject.SetActive(false); }
        float from = levelNow;
        yield return Pour(g, null, mouth, 0.235f, 0.9f, k => { levelNow = Mathf.Lerp(from, 0f, k); Level(levelNow); });
        levelNow = 0f; Level(0f);
        if (cap != null) { cap.gameObject.SetActive(true); yield return Tw(0.2f, k => cap.localPosition = capP + new Vector3(0f, 0.03f * (1f - k), 0f)); cap.localPosition = capP; }
    }
    IEnumerator Store(int i) { yield return Empty("N15_storage_bottle_" + i); }

    // ---- e-01 / e-02: the tank
    // e-02: the timer is one piece (its own hands are part of the picture on its face), so the hand that is set and
    // runs down is a thin luminous blade put on the dial: `remain` seconds of a 60 s dial, at the top when it rings.
    bool pourOut; float nextKnob;
    Transform timerPivot;
    public static Vector3 TimerHub = new Vector3(2.064f, 1.008f, -0.6157f);
    public void TimerHand(float remain)
    {
        if (room == null) return;
        if (timerPivot == null)
        {
            if (remain < 0f) return;
            timerPivot = new GameObject("timer_hand").transform;
            timerPivot.position = TimerHub;
            var q = GameObject.CreatePrimitive(PrimitiveType.Quad);
            var col = q.GetComponent<Collider>(); if (col != null) Destroy(col);
            q.transform.SetParent(timerPivot, false);
            q.transform.localPosition = new Vector3(0f, 0.014f, 0f);
            q.transform.localRotation = Quaternion.LookRotation(Vector3.right, Vector3.up);
            q.transform.localScale = new Vector3(0.003f, 0.034f, 1f);
            var sh = Shader.Find("HDRP/Unlit");
            if (sh != null) { var mat = new Material(sh); mat.SetColor("_UnlitColor", new Color(0.55f, 1f, 0.62f, 1f) * 0.5f); mat.SetFloat("_DoubleSidedEnable", 1f); HDMaterial.ValidateMaterial(mat); q.GetComponent<Renderer>().sharedMaterial = mat; }
            q.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }
        timerPivot.gameObject.SetActive(remain >= 0f);
        timerPivot.rotation = Quaternion.AngleAxis(-Mathf.Max(0f, remain) / 60f * 360f, Vector3.right);
    }
    float reelAngle;
    // the film wound onto the reel: a dark band that grows with each notch (e-01)
    public static bool FilmBand = false;
    Transform filmRing;
    void FilmRing(float k)
    {
        // 2026-12-02 확정안 (user's screenshot: a magenta pillar over the tank while winding): this cylinder had no
        // material. The editor gave it the default one; the built game drew it magenta, and too big. It is not made.
        if (FilmBand == false) return;
        var reel = nodes.TryGetValue("P12_dev_tank__reel", out var rr) ? rr : null;
        if (reel == null) return;
        if (filmRing == null)
        {
            if (k <= 0f) return;
            var go = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            var col = go.GetComponent<Collider>(); if (col != null) Destroy(col);
            go.name = "reel_film";
            filmRing = go.transform; filmRing.SetParent(reel, false);
            var b = BoundsOf(reel); filmRing.position = b.center; filmRing.rotation = Quaternion.identity;
            var r = go.GetComponent<Renderer>(); r.GetPropertyBlock(mpb); mpb.SetColor("_BaseColor", new Color(0.1f, 0.06f, 0.04f, 1f)); r.SetPropertyBlock(mpb); mpb.Clear();
        }
        filmRing.gameObject.SetActive(k > 0f);
        if (k <= 0f) return;
        var rb = BoundsOf(reel); float rad = Mathf.Lerp(0.3f, 0.86f, k) * rb.extents.x, hh = rb.extents.y * 0.62f;
        var ls = reel.lossyScale;
        filmRing.localScale = new Vector3(rad * 2f / Mathf.Max(1e-4f, ls.x), hh / Mathf.Max(1e-4f, ls.y), rad * 2f / Mathf.Max(1e-4f, ls.z));
    }
    IEnumerator TankOpen()
    {
        var lid = T("P12_dev_tank__lid"); var reel = T("P12_dev_tank__reel"); if (lid == null || reel == null) yield break;
        Vector3 lp = rest[lid].p; Quaternion lr = rest[lid].r;
        yield return Tw(0.3f, k => { lid.localRotation = lr * Quaternion.Euler(0f, -30f * k, 0f); lid.localPosition = lp + new Vector3(0f, 0.08f * k, 0f) + lr * new Vector3(0f, 0f, 0.14f * k * k); });
        Vector3 rp = rest[reel].p;
        yield return Tw(0.35f, k => reel.localPosition = rp + new Vector3(0f, 0.15f * k, 0f));
    }
    IEnumerator ReelIn()
    {
        var lid = T("P12_dev_tank__lid"); var reel = T("P12_dev_tank__reel"); if (lid == null || reel == null) yield break;
        Vector3 rp = rest[reel].p, r0 = reel.localPosition;
        yield return Tw(0.35f, k => reel.localPosition = Vector3.Lerp(r0, rp, k));
        Vector3 lp = rest[lid].p, l0 = lid.localPosition; Quaternion lr = rest[lid].r, q0 = lid.localRotation;
        yield return Tw(0.35f, k => lid.localPosition = Vector3.Lerp(l0, lp, k));
        yield return Tw(0.2f, k => lid.localRotation = Quaternion.Slerp(q0, lr, k));
    }
    IEnumerator TankPour(int i)
    {
        var b = T("N15_storage_bottle_" + i); if (b == null) yield break;
        yield return Pour(b, T("N15_storage_bottle_" + i + "__cap"), Mouth("P12_dev_tank"), 0.2f, 1.0f, null);
    }
    IEnumerator TankDrain()       // tipped out over the sink
    {
        var tank = T("P12_dev_tank"); if (tank == null) yield break;
        var sink = T("P07_dev_tray_2");
        // 2026-11-30 (user: "현상 탱크 싱크대에 부을 때도 현상 탱크가 싱크대를 통과함"): the point was 10 cm under the
        // tank's base (0.80 m, below the rim of the sink and the wing board at 0.97 m), so the tipped tank sank into the
        // counter. Now over the basin (x 1.92, z -0.30: the basin runs z -0.45..0) at 1.00 m: the mouth comes 6 cm above
        // that (Pour/PlaceMouth) and the body, up and back toward the board, stays clear of it
        Vector3 over = sink != null ? new Vector3(1.92f, 1.00f, -0.30f) : tank.position + new Vector3(-0.3f, 0.1f, 0f);
        pourOut = true;
        yield return Pour(tank, null, over, 0.11f, 0.9f, null);
        pourOut = false;
    }

    // ---- f-01 / g-02: film, filter, enlarger
    IEnumerator FilmOnBox()
    {
        GameState.Set("film_on_box");
        var s = T("N10_film_strip_lightbox__hidden"); if (s == null) yield break;
        s.gameObject.SetActive(true);
        Vector3 p = restWorld[s].p;
        StartCoroutine(Tw(0.5f, k => Opal(k)));
        yield return Tw(0.45f, k => s.position = p + new Vector3(-0.1f, 0.12f, 0f) * (1f - k));
    }
    IEnumerator FilterSwap()
    {
        var f = T("F14_safelight__filter_amber__hidden"); if (f == null) yield break;
        On("P23_safelight_filters", false);
        f.gameObject.SetActive(true);
        Vector3 p = restWorld[f].p;
        yield return Tw(0.3f, k => f.position = p + new Vector3(0f, 0.16f * (1f - k), 0f));
    }
    IEnumerator FilmIn()
    {
        GameState.Set("film_in_carrier");
        var car = T("F05_enlarger__neg_carrier"); if (car == null) yield break;
        Vector3 p = rest[car].p, dir = rest[car].r * Vector3.forward;
        yield return Tw(0.4f, k => car.localPosition = p + dir * 0.14f * k);
        ApplyFilm();
        yield return new WaitForSeconds(0.35f);
        yield return Tw(0.4f, k => car.localPosition = p + dir * 0.14f * (1f - k));
        sharp = 0.06f; lampOn = true;            // the lamp: a blurred picture falls on the easel
    }
    IEnumerator PaperOut()
    {
        GameState.Set("paper_on_easel");
        var fr = T("P15_easel__frame"); var paper = T("N13_print_easel__hidden");
        if (fr != null) { var r0 = rest[fr].r; yield return Tw(0.3f, k => fr.localRotation = r0 * Quaternion.Euler(EaselFrameUp * k, 0f, 0f)); }
        if (paper != null) { paper.gameObject.SetActive(true); Vector3 p = restWorld[paper].p; yield return Tw(0.35f, k => paper.position = p + new Vector3(-0.18f, 0.1f, 0.0f) * (1f - k)); }
        if (fr != null) { var r0 = rest[fr].r; yield return Tw(0.3f, k => fr.localRotation = r0 * Quaternion.Euler(EaselFrameUp * (1f - k), 0f, 0f)); }
    }
    IEnumerator Expose()
    {
        sharp = 1f; lampOn = true;
        yield return new WaitForSeconds(2.0f);
        lampOn = false;
    }

    // the enlarger's picture: a plane just over the easel showing the negative, as sharp as the focus is
    bool lampOn; float lampK, sharp, knobAngle;
    GameObject proj; Material projMat; Light projLight;
    void MakeProjection()
    {
        var paper = T("N13_print_easel__hidden"); var pr = paper != null ? paper.GetComponent<Renderer>() : null;
        if (pr == null || t1 == null) return;
        // the negative of frame 1 (what an enlarger really throws), in seven steps of blur
        if (negative == null)
        {
            var px = t1.isReadable ? t1.GetPixels32() : null;
            if (px != null)
            {
                for (int i = 0; i < px.Length; i++) px[i] = new Color32((byte)(255 - px[i].r), (byte)(255 - px[i].g), (byte)(255 - px[i].b), 255);
                negative = new Texture2D(t1.width, t1.height, TextureFormat.RGBA32, true, false);
                negative.SetPixels32(px); negative.Apply(true);
            }
            else negative = t1;
            negative.wrapMode = TextureWrapMode.Clamp;
            blur = new RenderTexture[7];
            Texture src = negative;
            for (int k = 1; k < 7; k++)
            {
                blur[k] = new RenderTexture(Mathf.Max(4, t1.width >> k), Mathf.Max(4, t1.height >> k), 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp };
                Graphics.Blit(src, blur[k]);
                src = blur[k];
            }
        }
        proj = new GameObject("enlarger_projection");
        proj.transform.SetParent(paper.parent, false);
        proj.transform.localPosition = paper.localPosition; proj.transform.localRotation = paper.localRotation; proj.transform.localScale = paper.localScale * 0.93f;
        proj.transform.position += Vector3.up * 0.0012f;
        proj.AddComponent<MeshFilter>().sharedMesh = paper.GetComponent<MeshFilter>().sharedMesh;
        var mr = proj.AddComponent<MeshRenderer>();
        projMat = new Material(pr.sharedMaterial);
        projMat.SetColor("_BaseColor", Color.black); projMat.SetFloat("_Smoothness", 0f);
        mr.sharedMaterial = projMat; mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        var lg = new GameObject("enlarger_lamp");
        lg.transform.SetParent(proj.transform, false); lg.transform.position = proj.transform.position + Vector3.up * 0.3f;
        projLight = lg.AddComponent<Light>(); var hd = lg.AddComponent<HDAdditionalLightData>();
        projLight.type = LightType.Point; projLight.range = 0.8f; projLight.color = new Color(1f, 0.96f, 0.88f); projLight.shadows = LightShadows.None;
        projLight.lightUnit = UnityEngine.Rendering.LightUnit.Lumen; hd.affectsVolumetric = false;
    }
    void SetProjection(bool on, float k)
    {
        if (!on && proj == null) return;
        if (proj == null) MakeProjection();
        if (proj == null) return;
        proj.SetActive(on && k > 0.01f);
        if (!proj.activeSelf) return;
        int level = Mathf.Clamp(Mathf.RoundToInt(Mathf.Pow(1f - sharp, 0.8f) * 6f), 0, 6);
        Texture tex = level == 0 ? (Texture)negative : blur[level];
        projMat.SetTexture("_EmissiveColorMap", tex); projMat.SetTexture("_BaseColorMap", tex);
        projMat.SetColor("_EmissiveColor", Color.white * ProjGlow * k);
        projLight.intensity = 2.5f * k;
    }

    // ---- h-01 / h-02 / i-01: trays, print, line
    IEnumerator FillTrays()
    {
        GameState.Set("trays_filled");
        for (int i = 0; i < 4; i++)
        {
            On("P07_dev_tray_" + i + "__liquid__hidden", true);
            if (i < 3) Sfx.Play("pour", 0.35f);
            yield return new WaitForSeconds(0.45f);
        }
    }
    IEnumerator PaperTo(int tray)
    {
        var p = T(PrintNode[0]); if (p == null) yield break;
        bool fromEasel = tray == 0;
        Vector3 a; Quaternion ra;
        if (fromEasel)
        {
            var e = T("N13_print_easel__hidden"); var fr = T("P15_easel__frame");
            if (fr != null) { var r0 = rest[fr].r; yield return Tw(0.25f, k => fr.localRotation = r0 * Quaternion.Euler(EaselFrameUp * k, 0f, 0f)); StartCoroutine(Later(0.9f, () => StartCoroutine(Tw(0.3f, k => fr.localRotation = r0 * Quaternion.Euler(EaselFrameUp * (1f - k), 0f, 0f))))); }
            a = e != null ? e.position : p.position; ra = e != null ? e.rotation : p.rotation;
            if (e != null) e.gameObject.SetActive(false);
        }
        else { a = p.position; ra = p.rotation; }
        GameState.Set("paper_in_" + tray);
        p.gameObject.SetActive(true);
        SetPicture(p, dev[DevStage(tray == 0 ? 0f : 1f)]);
        // the tongs of the tray it leaves carry it (each pair stays with its own tray)
        Transform tong = tray > 0 ? T("P10_tongs_" + (tray - 1)) : null;
        Vector3 tp = tong != null ? tong.localPosition : Vector3.zero; Quaternion tr = tong != null ? tong.localRotation : Quaternion.identity; Transform tpar = tong != null ? tong.parent : null;
        Vector3 grip = Vector3.zero;
        if (tong != null)
        {
            Vector3 w0 = tong.position;
            yield return Tw(0.3f, k => tong.position = Vector3.Lerp(w0, a + new Vector3(-0.07f, 0.035f, 0f), k));
            grip = tong.position - a;
        }
        foreach (int k3 in Enumerable.Range(1, 2))      // prints 2 and 3 travel with it
        { var q = T(PrintNode[k3]); if (q != null && q.gameObject.activeSelf) q.SetParent(p, true); }
        PutInTray(p, tray, 0);
        Vector3 b = p.position; Quaternion rb = p.rotation;
        float dist = Vector3.Distance(a, b);
        yield return Tw(Mathf.Clamp(dist * 1.6f, 0.5f, 1.1f), k =>
        {
            p.position = Vector3.Lerp(a, b, k) + Vector3.up * Mathf.Sin(k * Mathf.PI) * (0.1f + (a.y < 0.8f || b.y < 0.8f ? 0.2f : 0f));
            p.rotation = Quaternion.Slerp(ra, rb, k);
            if (tong != null) tong.position = p.position + grip;
        });
        foreach (int k3 in Enumerable.Range(1, 2))
        { var q = T(PrintNode[k3]); if (q != null && q.parent == p) PutInTray(q, tray, k3); }
        if (tong != null)
        {
            Vector3 w1 = tong.position; tong.SetParent(tpar, true);
            Vector3 l1 = tong.localPosition;
            yield return Tw(0.35f, k => tong.localPosition = Vector3.Lerp(l1, tp, k));
            tong.localPosition = tp; tong.localRotation = tr;
        }
    }
    IEnumerator Later(float s, Action a) { yield return new WaitForSeconds(s); a(); }
    IEnumerator Hang()
    {
        bool three = Has("printed3");
        for (int k = 0; k < (three ? 3 : 1); k++)
        {
            var p = T(PrintNode[k]); var line = LineNode(k);
            if (p == null || line == null) continue;
            Vector3 a = p.position, b = line.position;
            Quaternion ra = p.rotation, rb = line.rotation;
            yield return Tw(0.55f, t => { p.position = Vector3.Lerp(a, b, t) + Vector3.up * Mathf.Sin(t * Mathf.PI) * 0.1f; p.rotation = Quaternion.Slerp(ra, rb, t); });
            p.gameObject.SetActive(false);
            line.gameObject.SetActive(true);
            SetPicture(line, k == 0 ? (Texture)t1 : k == 1 ? t2 : t3);
        }
    }
    IEnumerator Cord()
    {
        var c = T("R08_bulb__pull_cord"); if (c == null) yield break;
        Vector3 p = rest[c].p;
        yield return Tw(0.12f, k => c.localPosition = p + new Vector3(0f, -0.03f * k, 0f));
        yield return Tw(0.3f, k => c.localPosition = p + new Vector3(0f, -0.03f * (1f - k) + Mathf.Sin(k * Mathf.PI * 3f) * 0.004f * (1f - k), 0f));
        c.localPosition = p;
    }

    // ---- the fork and the endings
    // 시안 h-02 32.9 s: the film with the two frames left is before his eyes, over the tray with the smiling print
    Transform stripUp;
    IEnumerator StripUp()
    {
        var s = T("N10_film_strip_lightbox__hidden"); if (s == null) yield break;
        On("N10_film_strip_carrier__hidden", false);
        var eye = insp.cam.transform;
        yield return new WaitForSeconds(1.3f);          // the shot has to be there first
        s.gameObject.SetActive(true); stripUp = s;
        // 2026-11-30 (user: "찢는 것을 눈앞에서"): held in his hands right before the eyes. It is placed in the eye's own
        // space and goes with it: the framing may still be gliding in (it turns first now), and the dolly zoom moves the
        // camera ~24 cm forward; placed in the room it ended behind the camera. Its face toward the eye, length across.
        s.SetParent(eye, false);
        // (user 2026-11-30: "거꾸로 들고 찢네": face to the eye, then turned half round in the view so the frames stand upright)
        s.localRotation = Quaternion.Euler(0f, 0f, 180f) * Quaternion.Euler(-90f, 0f, 0f);
        Vector3 b = new Vector3(0f, 0.012f, 0.22f), a = b + new Vector3(0f, -0.09f, 0f);      // comes up from below
        // 2026-12-04 (user: "필름 찢을 때 필름이 멀어져서 찢는 게 안 보이고 소리만 남"): the dolly zoom before the tear widens
        // the lens from about 50 to 80 degrees, and a thing held at a fixed distance in front of the eye shrank to a third
        // and was torn behind the voices. Held in his hands it keeps its size in the view: its distance follows the lens.
        var cam = insp.cam; float kRef = Mathf.Tan(cam.fieldOfView * Mathf.Deg2Rad / 2f);
        Vector3 Held(Vector3 p) => p * (kRef / Mathf.Tan(cam.fieldOfView * Mathf.Deg2Rad / 2f));
        yield return Tw(0.5f, k => s.localPosition = Held(Vector3.Lerp(a, b, k)));
        while (stripUp == s && s != null) { s.localPosition = Held(b); yield return null; }
    }
    // 2026-11-30 (user: "찢는 것을 눈앞에서 찢으면 좋겠어. 짜치는 거 넣지 말고 옵젝이 찢어지는 연출을 넣어", "웃는 사진 찢는
    // 것도 이상하게 찢는 연출"): before, the thing vanished and ready-made pieces spun through the air to the floor. Now
    // the thing itself comes apart: its flat quad is cut in two along a ragged line across its long side (both halves
    // share the line, so they fit), the halves are pulled apart and twist a little at the tear, hang a moment before the
    // eyes, and drop out of sight; the ready-made pieces then lie where they always lie on the floor.
    static GameObject HalfOf(Transform src, bool first, out Vector3 splitLocal, out Vector3 lineLocal, out Vector3 centreLocal, int seed)
    {
        splitLocal = lineLocal = centreLocal = Vector3.zero;
        var mf = src.GetComponentInChildren<MeshFilter>(true); var mr = mf != null ? mf.GetComponent<MeshRenderer>() : null;
        if (mf == null || mr == null || mf.sharedMesh == null || mf.sharedMesh.vertexCount != 4) return null;
        var m = mf.sharedMesh; var vs = m.vertices; var uv = m.uv; var bb = m.bounds;
        // the flat axis is the normal; of the other two the longer is torn across
        int[] ax = { 0, 1, 2 }; System.Array.Sort(ax, (a, b) => bb.size[b].CompareTo(bb.size[a]));
        int si = ax[0], li = ax[1], ni = ax[2];
        float s0 = bb.min[si], s1 = bb.max[si], l0 = bb.min[li], l1 = bb.max[li], c = bb.center[ni];
        // the UV of any point of the rectangle from its four corners
        Vector2 Corner(bool hs, bool hl) { int best = 0; float bd = 9e9f; for (int i = 0; i < 4; i++) { float d = Mathf.Abs(vs[i][si] - (hs ? s1 : s0)) + Mathf.Abs(vs[i][li] - (hl ? l1 : l0)); if (d < bd) { bd = d; best = i; } } return uv[best]; }
        Vector2 u00 = Corner(false, false), u10 = Corner(true, false), u01 = Corner(false, true), u11 = Corner(true, true);
        Vector2 UV(float s, float l) { float ts = Mathf.InverseLerp(s0, s1, s), tl = Mathf.InverseLerp(l0, l1, l); return Vector2.Lerp(Vector2.Lerp(u00, u10, ts), Vector2.Lerp(u01, u11, ts), tl); }
        Vector3 P(float s, float l) { var p = Vector3.zero; p[si] = s; p[li] = l; p[ni] = c; return p; }
        // the ragged line, the same for both halves
        var rnd = new System.Random(seed); const int n = 12; var jag = new float[n + 1];
        float mid = (s0 + s1) / 2f, amp = (s1 - s0) * 0.07f;
        for (int i = 0; i <= n; i++) jag[i] = mid + (float)(rnd.NextDouble() * 2 - 1) * amp + (i % 2 == 0 ? amp * 0.35f : -amp * 0.35f);
        var pv = new System.Collections.Generic.List<Vector3>(); var pu = new System.Collections.Generic.List<Vector2>(); var tri = new System.Collections.Generic.List<int>();
        float edge = first ? s0 : s1;
        for (int i = 0; i < n; i++)
        {
            float la = Mathf.Lerp(l0, l1, i / (float)n), lb = Mathf.Lerp(l0, l1, (i + 1) / (float)n);
            // both faces, each with its own vertices (2026-12-04: the two faces shared four vertices, RecalculateNormals
            // averaged their opposite normals to nothing, and the torn halves lit as blank glowing paper)
            var quad = new[] { (edge, la), (edge, lb), (jag[i + 1], lb), (jag[i], la) };
            int k = pv.Count;
            foreach (var q in quad) { pv.Add(P(q.Item1, q.Item2)); pu.Add(UV(q.Item1, q.Item2)); }
            tri.AddRange(new[] { k, k + 1, k + 2, k, k + 2, k + 3 });
            k = pv.Count;
            foreach (var q in quad) { pv.Add(P(q.Item1, q.Item2)); pu.Add(UV(q.Item1, q.Item2)); }
            tri.AddRange(new[] { k, k + 2, k + 1, k, k + 3, k + 2 });
        }
        var mesh = new Mesh { name = src.name + (first ? "_tornA" : "_tornB") };
        mesh.SetVertices(pv); mesh.SetUVs(0, pu); mesh.SetTriangles(tri, 0); mesh.RecalculateNormals(); mesh.RecalculateBounds();
        var go = new GameObject(mesh.name);
        go.transform.SetParent(mf.transform.parent, false);
        go.transform.localPosition = mf.transform.localPosition; go.transform.localRotation = mf.transform.localRotation; go.transform.localScale = mf.transform.localScale;
        go.AddComponent<MeshFilter>().sharedMesh = mesh;
        var r = go.AddComponent<MeshRenderer>(); r.sharedMaterials = mr.sharedMaterials; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        // 2026-12-04 (user: "웃는 사진 찢을 때 찢자마자 이상한 사진으로 바뀜"): the print's picture is put on its renderer as a
        // property block (SetPicture), not in the material; the halves had only the material and showed blank glowing paper
        var pb = new MaterialPropertyBlock(); mr.GetPropertyBlock(pb); r.SetPropertyBlock(pb);
        var sv = Vector3.zero; sv[si] = 1f; splitLocal = sv; var lv = Vector3.zero; lv[li] = 1f; lineLocal = lv;
        centreLocal = P((edge + mid) / 2f, (l0 + l1) / 2f);
        return go;
    }
    public static float DevRipSlow;
    // the thing torn in two before the eyes; `floorPieces` are put where they lie on the floor once the halves are gone
    IEnumerator RipApart(Transform whole, string[] floorPieces, float pull, int seed)
    {
        var mf = whole.GetComponentInChildren<MeshFilter>(true);
        var a = HalfOf(whole, true, out var sl, out var ll, out var ca, seed); var b = HalfOf(whole, false, out _, out _, out var cb, seed);
        if (a == null || b == null) { if (a) Destroy(a); if (b) Destroy(b); yield break; }
        if (DevRipSlow > 0f) Time.timeScale = DevRipSlow;          // dev: watch the rip slowly (captures)
        var basis = mf.transform;
        var own = mf.GetComponent<Renderer>(); own.enabled = false;          // only the paper itself (a peg on it stays)
        Vector3 split = basis.TransformDirection(sl).normalized, line = basis.TransformDirection(ll).normalized;
        var eye = insp.cam.transform;
        Vector3 pa = a.transform.position, pb = b.transform.position; Quaternion ra = a.transform.rotation, rb = b.transform.rotation;
        Vector3 wa = basis.TransformPoint(ca), wb = basis.TransformPoint(cb);
        // the halves pull apart along the long side, the torn edges lift toward the eye a little and twist (a hand on each)
        void Pose(float open, float tilt, float drop, float sway)
        {
            Quaternion qa = Quaternion.AngleAxis(-22f * tilt + sway, line), qb = Quaternion.AngleAxis(22f * tilt - sway, line);
            Vector3 dropV = Vector3.down * drop;
            a.transform.SetPositionAndRotation(wa + qa * (pa - wa) - split * pull * open + Vector3.up * pull * 0.25f * open + dropV, qa * ra);
            b.transform.SetPositionAndRotation(wb + qb * (pb - wb) + split * pull * open - Vector3.up * pull * 0.2f * open + dropV * 1.15f, qb * rb);
        }
        // a pull that resists, then gives (0.12 s strain, 0.25 s rip), then the hands hold the halves apart
        yield return Tw(0.12f, k => Pose(0.06f * k, 0.25f * k, 0f, 0f));
        float t0 = Time.time;
        for (float t = 0; t < 0.25f; t += Time.deltaTime) { float k = 1f - Mathf.Pow(1f - t / 0.25f, 3f); Pose(Mathf.Lerp(0.06f, 1f, k), Mathf.Lerp(0.25f, 1f, k), 0f, 0f); yield return null; }
        for (float t = 0; t < 0.8f; t += Time.deltaTime) { Pose(1f, 1f, 0f, Mathf.Sin(t * 5f) * 1.2f * (1f - t / 0.8f)); yield return null; }
        // let go: they drop out of the view (no spinning: paper slides on the air)
        for (float t = 0; t < 0.9f; t += Time.deltaTime) { float g = t * t * 1.6f; Pose(1f + t * 0.4f, 1f + t * 0.6f, g, Mathf.Sin(t * 7f) * 4f * t); yield return null; }
        Destroy(a); Destroy(b);
        if (DevRipSlow > 0f) Time.timeScale = 1f;
        own.enabled = true;         // the caller hides the whole thing now that it is gone (kept for a rewind / the next run)
        foreach (var n in floorPieces) { var pc = T(n); if (pc == null) continue; pc.gameObject.SetActive(true); pc.position = restWorld[pc].p; pc.rotation = restWorld[pc].r; }
    }

    IEnumerator TearFilm()
    {
        if (stripUp != null)
        {
            var s = stripUp; stripUp = null;
            GameState.Set("film_torn");
            yield return RipApart(s, new[] { "N11_torn_film_0__hidden", "N11_torn_film_1__hidden" }, 0.022f, 7);
            s.gameObject.SetActive(false);
            Rest(s);              // back under its own parent where it was (Rest puts the parent back too)
            ApplyFilm();
            yield break;
        }
        var car = T("F05_enlarger__neg_carrier");
        if (car != null)
        {
            Vector3 p = rest[car].p, dir = rest[car].r * Vector3.forward;
            yield return Tw(0.18f, k => car.localPosition = p + dir * 0.14f * k);
        }
        GameState.Set("film_torn");
        ApplyFilm();
        for (int i = 0; i < 2; i++)
        {
            var piece = T("N11_torn_film_" + i + "__hidden"); if (piece == null) continue;
            piece.gameObject.SetActive(true);
            Vector3 b = restWorld[piece].p, a = car != null ? car.position + Vector3.down * 0.05f : b + Vector3.up;
            StartCoroutine(Tw(0.7f + i * 0.15f, k => { piece.position = Vector3.Lerp(a, b, k * k) + new Vector3(Mathf.Sin(k * 9f + i) * 0.04f * (1f - k), 0f, 0f); piece.rotation = restWorld[piece].r * Quaternion.Euler((1f - k) * 220f, (1f - k) * 90f, 0f); }));
        }
        yield return new WaitForSeconds(0.2f);
    }
    IEnumerator TearPhoto()
    {
        GameState.Set("photo_torn");
        var line = LineNode(0);
        var pieces = new[] { "N14_torn_photo_0__hidden", "N14_torn_photo_1__hidden", "N14_torn_photo_2__hidden" };
        if (line != null)
        {
            // torn where it hangs, filling the framed view (the pieces used to spin through the air to the floor)
            yield return RipApart(line, pieces, 0.03f, 11);
            line.gameObject.SetActive(false);
            yield break;
        }
        foreach (var n in pieces) { var pc = T(n); if (pc != null) { pc.gameObject.SetActive(true); pc.position = restWorld[pc].p; pc.rotation = restWorld[pc].r; } }
        yield return null;
    }
    // the endings look at what hangs on the line: he steps to where the prints fill the view
    IEnumerator FacePrints()
    {
        if (insp.Current != null) insp.ForceExit();
        Bounds? b = null;
        for (int k = 0; k < 3; k++)
        {
            var l = T("N13_print_line_" + k + "__hidden"); var r = l != null && l.gameObject.activeInHierarchy ? l.GetComponent<Renderer>() : null;
            if (r == null) continue;
            if (b == null) b = r.bounds; else { var x = b.Value; x.Encapsulate(r.bounds); b = x; }
        }
        if (b == null) yield break;
        // looked at like a paper read up close: the haze round the bare bulb washed the nearest print out to grey
        readExtra = null; facePrints = true;
        Vector3 c = b.Value.center, feet = new Vector3(c.x, 0f, c.z - (b.Value.size.x > 0.5f ? 0.9f : 0.7f));     // close: a print is only 18 cm wide (they face the door side)
        var eye = insp.cam.transform;
        Vector3 p0 = walker.transform.position, l0 = eye.position + eye.forward * 1.2f;
        yield return Tw(1.1f, k => walker.PlaceAndLookArc(p0, feet, l0, c, k));
    }
    IEnumerator Smile()           // the third print's smile shows only now
    {
        var line = LineNode(2);
        if (line == null) yield break;
        // 시안 j-02 12.0 s: the smile comes up in white light over 1.5 s (five mixed pictures)
        var mix = Mix(t3, t3smile, 5);
        for (int i = 0; i < mix.Length; i++) { SetPicture(line, mix[i]); yield return new WaitForSeconds(1.5f / mix.Length); }
        SetPicture(line, t3smile);
    }
    Texture2D[] Mix(Texture2D from, Texture2D to, int steps)
    {
        var rt = RenderTexture.GetTemporary(from.width / 2, from.height / 2, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
        var rb = RenderTexture.GetTemporary(from.width / 2, from.height / 2, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
        Graphics.Blit(from, rt); Graphics.Blit(to, rb);
        var a = Read(rt); var b = Read(rb);
        RenderTexture.ReleaseTemporary(rt); RenderTexture.ReleaseTemporary(rb);
        var pa = a.GetPixels32(); var pb = b.GetPixels32();
        var res = new Texture2D[steps];
        for (int s = 0; s < steps; s++)
        {
            float w = (s + 1f) / (steps + 1f);
            var o = new Color32[pa.Length];
            for (int i = 0; i < o.Length; i++) o[i] = Color32.Lerp(pa[i], pb[i], w);
            var tx = new Texture2D(a.width, a.height, TextureFormat.RGBA32, true, false);
            tx.SetPixels32(o); tx.Apply(true); tx.wrapMode = TextureWrapMode.Clamp;
            res[s] = tx;
        }
        Destroy(a); Destroy(b);
        return res;
    }

    // j-02: a print is taken down from the line and held before the eyes (no hands are seen); then hung back
    Transform lifted;
    IEnumerator Lift(int k)
    {
        yield return Unlift();
        var nd = LineNode(k); if (nd == null) yield break;
        lifted = nd;
        // the print going to the frame leaves its clothes-peg on the line (it hung on the paper all the way in)
        if (k == 0) foreach (Transform c in nd) if (c.name.EndsWith("__pin")) { c.SetParent(nd.parent, true); break; }
        var eye = insp.cam.transform;
        // 47 % of the screen's width whatever the field of view is (시안 j-02 5.4 s)
        float hf = 2f * Mathf.Atan(Mathf.Tan(insp.cam.fieldOfView * 0.5f * Mathf.Deg2Rad) * insp.cam.aspect);
        float ld = 0.178f / (2f * Mathf.Tan(hf * 0.5f) * 0.47f);
        Vector3 a = nd.position, b = eye.position + eye.forward * ld - eye.up * 0.02f * ld - eye.right * 0.035f * ld;
        Quaternion ra = nd.rotation, rb = Quaternion.FromToRotation(Vector3.forward, eye.forward) * restWorld[nd].r;
        yield return Tw(1.0f, t => { nd.position = Vector3.Lerp(a, b, t) + Vector3.down * Mathf.Sin(t * Mathf.PI) * 0.03f; nd.rotation = Quaternion.Slerp(ra, rb, t); });
    }
    IEnumerator Unlift()
    {
        var nd = lifted; if (nd == null) yield break;
        lifted = null;
        Vector3 a = nd.position, b = restWorld[nd].p; Quaternion ra = nd.rotation, rb = restWorld[nd].r;
        yield return Tw(0.7f, t => { nd.position = Vector3.Lerp(a, b, t) + Vector3.down * Mathf.Sin(t * Mathf.PI) * 0.03f; nd.rotation = Quaternion.Slerp(ra, rb, t); });
    }
    // j-02 end (user 2026-12-04: "사진은 방금까지 말리고 있었는데 벽에 걸려있음"): the smiling print, already taken
    // down (r:lift:0), is carried in the hand to the empty frame by the door and slid into it. While the view moves
    // to the frame the print rides lower in the view so the frame shows; its size on screen holds while the lens widens.
    bool carrying;
    IEnumerator Carry()
    {
        var nd = lifted; var f = T("N16_photo_frame__hidden");
        if (nd == null) yield break;
        if (f != null)
        {
            On("N16_photo_frame__hidden", true);
            foreach (var r in f.GetComponentsInChildren<Renderer>(true)) if (r.name.EndsWith("__picture")) r.enabled = false;
        }
        var cam = insp.cam; var ct = cam.transform;
        Vector3 lp = ct.InverseTransformPoint(nd.position); Quaternion lr = Quaternion.Inverse(ct.rotation) * nd.rotation;
        float kRef = Mathf.Tan(cam.fieldOfView * Mathf.Deg2Rad / 2f);
        Vector3 low = lp + new Vector3(0.1f * lp.z, -0.22f * lp.z, 0f);
        carrying = true; float t0 = Time.time;
        while (carrying && lifted == nd)
        {
            float e = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((Time.time - t0) / 0.9f));
            float s = kRef / Mathf.Tan(cam.fieldOfView * Mathf.Deg2Rad / 2f);
            nd.position = ct.TransformPoint(Vector3.Lerp(lp, low, e) * s);
            nd.rotation = ct.rotation * lr;
            yield return null;
        }
    }
    IEnumerator FrameIn()
    {
        GameState.Set("frame_up");
        var nd = lifted; var f = T("N16_photo_frame__hidden");
        Renderer pic = null;
        if (f != null) foreach (var r in f.GetComponentsInChildren<Renderer>(true)) if (r.name.EndsWith("__picture")) pic = r;
        // 2026-12-04 (user: "사진 넣으면 뿌옇게 인화된게 사라지네"): the frame shows the very print he made (its soft, flawed
        // look), not the clean picture
        if (pic != null) SetPicture(pic.transform, t1);
        var ct = insp.cam.transform;
        // wait for the view to settle on the frame
        Vector3 last = ct.position, from = ct.position; float still = 0f, waited = 0f;
        while ((ct.position - from).sqrMagnitude < 0.04f && waited < 3f) { yield return null; waited += Time.deltaTime; }      // the move has begun
        last = ct.position;
        while (still < 0.25f && waited < 8f) { yield return null; waited += Time.deltaTime; still = (ct.position - last).sqrMagnitude < 1e-7f ? still + Time.deltaTime : 0f; last = ct.position; }
        carrying = false; lifted = null;
        if (nd != null && pic != null)
        {
            Vector3 c = pic.bounds.center, toCam = (ct.position - c).normalized;
            Vector3 a = nd.position; Quaternion ra = nd.rotation; Vector3 sa = nd.localScale;
            Quaternion rb = Quaternion.LookRotation(-toCam, Vector3.up) * Quaternion.Inverse(Quaternion.LookRotation(ct.forward, ct.up)) * ra;
            float big = Mathf.Max(nd.GetComponent<Renderer>().bounds.size.x, nd.GetComponent<Renderer>().bounds.size.y, nd.GetComponent<Renderer>().bounds.size.z);
            float want = Mathf.Max(pic.bounds.size.x, pic.bounds.size.y, pic.bounds.size.z) * 1.04f;
            Vector3 sb = sa * (want / Mathf.Max(0.001f, big));
            Vector3 front = c + toCam * 0.03f;
            yield return Tw(1.0f, t => { nd.position = Vector3.Lerp(a, front, t) + Vector3.up * Mathf.Sin(t * Mathf.PI) * 0.02f; nd.rotation = Quaternion.Slerp(ra, rb, t); nd.localScale = Vector3.Lerp(sa, sb, t); });
            Sfx.Play("paper_slide", 0.35f);
            Vector3 b2 = c + toCam * 0.002f;
            yield return Tw(0.35f, t => nd.position = Vector3.Lerp(front, b2, t));
            pic.enabled = true;
            nd.gameObject.SetActive(false);
        }
        else if (pic != null) pic.enabled = true;
        if (f != null) gf.GlowOn("N16_photo_frame__hidden", new Color(0.78f, 0.85f, 0.97f), 16f, 12f);      // the dawn from the open door lies on it
    }
    // the three prints looked along, left to right
    IEnumerator PanPrints()
    {
        var l = LineNode(1); var r = LineNode(2); var m = LineNode(0);
        if (l == null || r == null || m == null) yield break;
        var feet = walker.transform.position; var eye = insp.cam.transform;
        Vector3 from = eye.position + eye.forward * 0.8f;
        yield return Tw(0.8f, t => walker.PlaceAndLookArc(feet, feet, from, l.position, t));
        yield return Tw(2.6f, t => walker.PlaceAndLook(feet, Vector3.Lerp(l.position, r.position, t)));
        yield return Tw(1.4f, t => walker.PlaceAndLook(feet, Vector3.Lerp(r.position, m.position, t)));
    }
    // the print on the first clip as a rectangle on the screen (j-01: the white crack runs down its middle)
    public Rect? PrintRect()
    {
        var nd = LineNode(0); var r = nd != null && nd.gameObject.activeInHierarchy ? nd.GetComponent<Renderer>() : null;
        if (r == null) return null;
        var b = r.bounds; var cam = insp.cam;
        Vector3 c = cam.WorldToScreenPoint(b.center), top = cam.WorldToScreenPoint(b.center + Vector3.up * b.extents.y), side = cam.WorldToScreenPoint(b.center + cam.transform.right * b.extents.x);
        if (c.z <= 0f) return null;
        float hh = Mathf.Abs(top.y - c.y), hw = Mathf.Abs(side.x - c.x);
        return new Rect(c.x - hw, Screen.height - c.y - hh, hw * 2f, hh * 2f);
    }
    // j-06 시안 5: out through the door and up the stairs; the view stays on the stairs (a light is on upstairs)
    IEnumerator Climb()
    {
        var eye = insp.cam.transform;
        var go = new GameObject("upstairs_light");
        go.transform.position = new Vector3(3.4f, 3.3f, -3.75f);
        var up = go.AddComponent<Light>(); var hd = go.AddComponent<HDAdditionalLightData>();
        up.type = LightType.Point; up.color = new Color(1f, 0.82f, 0.6f); up.range = 7f; up.shadows = LightShadows.None;
        up.lightUnit = UnityEngine.Rendering.LightUnit.Lumen; hd.affectsVolumetric = false; up.intensity = 45f;
        Vector3[] feet = { walker.transform.position, new Vector3(-0.6f, 0f, -2.7f), new Vector3(-0.6f, 0f, -3.65f), new Vector3(0.1f, 0.18f, -3.75f), new Vector3(0.45f, 0.36f, -3.75f) };
        Vector3[] look = { eye.position + eye.forward * 1.5f, new Vector3(-0.6f, 1.4f, -3.9f), new Vector3(0.6f, 1.5f, -3.75f), new Vector3(2.2f, 1.75f, -3.75f), new Vector3(2.4f, 1.95f, -3.75f) };
        float[] sec = { 1.3f, 1.2f, 1.6f, 1.8f };
        for (int i = 0; i < sec.Length; i++)
        {
            int k = i;
            yield return Tw(sec[i], t => walker.PlaceAndLookArc(feet[k], feet[k + 1], look[k], look[k + 1], t));
        }
    }
    // the torn pieces on the floor, looked straight down at from close (j-03 시안 3 20.2 s, and the murder title)
    IEnumerator FloorLook()
    {
        // the eyes come down to knee height over the pieces (he is no longer standing)
        walker.PlaceAndLook(new Vector3(0.6f, -0.85f, -0.8f), new Vector3(0.6f, 0f, -1.16f));
        insp.cam.fieldOfView = 44f;
        yield return null;
    }
    IEnumerator Frame()
    {
        GameState.Set("frame_up");
        On("N16_photo_frame__hidden", true);
        var f = T("N16_photo_frame__hidden");
        if (f != null) { gf.TurnHead(BoundsOf(f).center, 1.2f); gf.GlowOn("N16_photo_frame__hidden", new Color(0.78f, 0.85f, 0.97f), 16f, 12f); }      // 시안: the dawn from the open door lies on it
        yield return new WaitForSeconds(1.2f);
    }
    IEnumerator MurderStill()     // the last picture: what lies on the floor
    {
        if (insp.Current != null) insp.ForceExit();
        On("N11_torn_film_0__hidden", true); On("N11_torn_film_1__hidden", true);
        for (int i = 0; i < 3; i++) On("N14_torn_photo_" + i + "__hidden", true);
        // the two film pieces lie by the enlarger: brought beside the photo for this one picture
        var f0 = T("N11_torn_film_0__hidden"); var f1 = T("N11_torn_film_1__hidden");
        if (f0 != null) f0.position = new Vector3(0.52f, 0.004f, -1.33f);
        if (f1 != null) f1.position = new Vector3(0.68f, 0.004f, -1.12f);
        yield return FloorLook();
        gf.FadeBlack = 1f;
        yield return Tw(1.6f, k => gf.FadeBlack = 1f - k);
    }

    // ------------------------------------------------------------------ the title room (j-05)
    public void DressTitle(string ending)
    {
        if (room == null) return;
        gf.TitleNoWords = ending == "hope";
        if (ending == "murder")
        {
            for (int i = 0; i < 3; i++) On("N14_torn_photo_" + i + "__hidden", true);
            On("N11_torn_film_0__hidden", true); On("N11_torn_film_1__hidden", true);
            var f0 = T("N11_torn_film_0__hidden"); var f1 = T("N11_torn_film_1__hidden");
            if (f0 != null) f0.position = new Vector3(0.52f, 0.004f, -1.33f);
            if (f1 != null) f1.position = new Vector3(0.68f, 0.004f, -1.12f);
            On("T11_newspaper__hidden", true);
            gf.TitleFixed3 = (new Vector3(1.25f, 0f, -0.5f), new Vector3(1.25f, 0.2f, -1.9f));        // the pieces low in the left third
            gf.AddTitleLight(LightType.Spot, new Vector3(0.6f, 2.2f, -0.6f), new Color(0.7f, 0.78f, 0.86f), 1500f, new Vector3(0.58f, 0f, -1.15f), 44f, 4f, true);
        }
        else if (ending == "hope")
        {
            On("N16_photo_frame__hidden", true);
            { var fr0 = T("N16_photo_frame__hidden"); if (fr0 != null) foreach (var r in fr0.GetComponentsInChildren<Renderer>(true)) if (r.name.EndsWith("__picture")) { if (t1 == null) LoadPictures(); SetPicture(r.transform, t1); } }   // his print, as it went in
            // 2026-12-04 (user: "마지막에 바라보는거 그거 연출 그대로 가지고와서", then "게임시작관련 메뉴 다 넣어보고 높이좀
            // 맞추고", "흑백 하지말고"): the title is the ending's last framing held, in colour: the bulb light and grade, the
            // pale glow on the frame, the camera straight on it through the long lens (j-02 shot, fov 27). No words; the
            // whole menu under the frame
            ActRig.Set("Act3b_Bulb");
            gf.TitleShot3 = (new Vector3(-1.5f, 1.44f, -2.45f), new Vector3(-2.24f, 1.44f, -2.45f), 27f);   // the eye a little lower (user: 카메라 높이로 사진 높이를): the frame clears the menu
            gf.TitleShot3FromY = 1.5f;                 // the ending's shot height; it settles lower as the menu comes up
            var fr = T("N16_photo_frame__hidden"); var rr = fr != null ? fr.GetComponentInChildren<Renderer>() : null;
            if (rr != null)
            {
                var at = rr.bounds.center; var dir = new Vector3(-at.x, 0f, -at.z).normalized;
                var gl = gf.AddTitleLight(LightType.Point, at + dir * 0.35f + Vector3.up * 0.25f, new Color(1f, 0.82f, 0.6f), 20f, null, 0f, 1.0f, false);   // warm (user: "좀더 따뜻하게")
                var gv = new GameObject("title_grade_hope").AddComponent<UnityEngine.Rendering.Volume>();
                if (gl != null) gv.transform.SetParent(gl.transform.parent, false);
                gv.isGlobal = true; gv.priority = 70f; gv.weight = 1f;
                var pr = ScriptableObject.CreateInstance<UnityEngine.Rendering.VolumeProfile>();
                var ca = pr.Add<ColorAdjustments>(true); ca.saturation.Override(Flow3.BulbSat); ca.postExposure.Override(Flow3.BulbEv); ca.contrast.Override(Flow3.BulbContrast); ca.colorFilter.Override(Flow3.HopeWarmFilter);
                var vi = pr.Add<Vignette>(true); vi.intensity.Override(Flow3.BulbVig); vi.smoothness.Override(0.5f); vi.color.Override(Color.black);
                gv.sharedProfile = pr; gf.TitleGrade3 = ca;
            }
        }
        // "stay" and a first run: the room as it always is
    }

    // ------------------------------------------------------------------ gestures (called by Flow3)
    public void GestureBegin(string how, string stepKey)
    {
        if (room == null) return;
        if (how == "crank") StartCoroutine(CrankBegin());
        else if (how == "wind") { StartCoroutine(TankOpen()); Look("P12_dev_tank"); }
        else if (how == "rock") Look("P07_dev_tray_0");
        else if (how == "focus") { Look("P15_easel"); lampOn = true; }
    }
    public void GestureEvent(string how, string ev)
    {
        if (room == null) return;
        if (how == "crank" && ev == "button") StartCoroutine(ButtonPress());
        if (how == "wind" && ev == "tick") { reelAngle += 30f; FilmRing(Mathf.Max(0.08f, flow.GestureProgress)); }
        if (how == "wind" && ev == "kink") reelAngle -= 8f;
    }
    public void GestureEnd(string how) { }
    void Look(string node)
    {
        var t = T(node); if (t == null || insp.Current != null) return;
        gf.TurnHead(BoundsOf(t).center, 0.6f);
    }

    // ------------------------------------------------------------------ every frame
    bool facePrints;
    public static float HungGlowBulb = 0.8f, HungGlowDim = 0.2f;
    public static float[] LineUnderBulb = { 0.3f, 0.3f, 0.3f };     // the third print hangs 30 cm from the bulb's axis
    float lineTint = 1f;
    float rockAmp, rockPhase; Hotspot readHot; Transform readExtra; float readK;
    readonly List<(Renderer r, int i)> readSlots = new List<(Renderer, int)>();
    Transform readExtraOn; float faceK;

    void Update()
    {
        if (room == null) return;
        // fan
        var rotor = T("N01_fan__rotor");
        if (!busyFan) rotorSpeed = Mathf.MoveTowards(rotorSpeed, Has("fan_fixed") ? 900f : 0f, 600f * Time.deltaTime);
        if (rotor != null && rotorSpeed > 0.01f) { rotorAngle = (rotorAngle + rotorSpeed * Time.deltaTime) % 360f; rotor.localRotation = rest[rotor].r * Quaternion.Euler(0f, 0f, rotorAngle); }

        bool g = flow != null && flow.GestureOn; string how = g ? flow.WaitHow : "";
        bool moving = PlayInput.GetMouseButton(0) && Mathf.Abs(PlayInput.GetAxis("Mouse X")) > 0.01f;
        // the tray rocked: it tips from side to side while the hand moves, and the picture comes up
        rockAmp = Mathf.MoveTowards(rockAmp, how == "rock" && moving ? 1f : 0f, Time.deltaTime * (how == "rock" && moving ? 6f : 1.5f));
        Sfx.Loop("tray_slosh_loop", how == "rock" ? 0.34f * rockAmp : 0f, 0.25f);          // the lapping follows the hand
        var tray = T("P07_dev_tray_0");
        if (tray != null && (rockAmp > 0.001f || how == "rock"))
        {
            rockPhase += Time.deltaTime * 7f * rockAmp;
            tray.localRotation = rest[tray].r * Quaternion.Euler(0f, 0f, Mathf.Sin(rockPhase) * 3.2f * rockAmp);
        }
        if (how == "rock")
        {
            if (flow.TopKey == "h-02#4")
                for (int k = 1; k < 3; k++) SetPicture(T(PrintNode[k]), Wash(k - 1, flow.GestureProgress));
            else SetPicture(T(PrintNode[0]), dev[DevStage(DevNow())]);
        }
        // rewind crank
        if (how == "crank") { var cr = T("P18_film_camera__rewind_crank"); if (cr != null) cr.localRotation = rest[cr].r * Quaternion.Euler(0f, flow.GestureProgress * 900f, 0f); }
        // reel
        if (how == "wind") { var reel = T("P12_dev_tank__reel"); if (reel != null) reel.localRotation = Quaternion.RotateTowards(reel.localRotation, rest[reel].r * Quaternion.Euler(0f, reelAngle, 0f), 240f * Time.deltaTime); }
        // focus knob and the picture on the easel
        if (how == "focus")
        {
            if (PlayInput.GetMouseButton(0)) knobAngle += PlayInput.GetAxis("Mouse X") * 14f;
            if (moving && Time.time > nextKnob) { nextKnob = Time.time + 0.5f; Sfx.Play("focus_turn", 0.3f); }
            var knob = T("F05_enlarger__focus_knob"); if (knob != null) knob.localRotation = rest[knob].r * Quaternion.Euler(0f, 0f, knobAngle);
            sharp = flow.GestureProgress;
        }
        // prints on the line hang 60 cm from the bare bulb: under it they burnt out to white. Their paper reads darker
        // while the bulb is on (the eye's own adjustment, done here per print).
        float want = Has("bulb_on") ? 0f : 1f;
        // seen from the door side the bulb is behind them: without a little light of their own they were black cards
        float wantFace = facePrints ? 1f : Has("print_hung") ? (Has("bulb_on") ? HungGlowBulb : HungGlowDim) : 0f;
        if (!Mathf.Approximately(want, lineTint) || !Mathf.Approximately(wantFace, faceK))
        {
            lineTint = Mathf.MoveTowards(lineTint, want, Time.deltaTime * 2f);
            faceK = Mathf.MoveTowards(faceK, wantFace, Time.deltaTime * 1.2f);
            for (int k = 0; k < 3; k++)
            {
                var lp = T("N13_print_line_" + k + "__hidden"); var lr = lp != null ? lp.GetComponent<Renderer>() : null;
                if (lr == null) continue;
                float v = Mathf.Lerp(Mathf.Lerp(LineUnderBulb[k], 1f, lineTint), ReadBase, faceK);
                lr.GetPropertyBlock(mpb);
                mpb.SetColor("_BaseColor", new Color(v, v, v, 1f)); mpb.SetFloat("_Smoothness", 0.02f);
                mpb.SetColor("_EmissiveColor", Color.white * ReadGlow * 0.8f * faceK);
                lr.SetPropertyBlock(mpb); mpb.Clear();
            }
        }
        lampK = Mathf.MoveTowards(lampK, lampOn ? 1f : 0f, Time.deltaTime * 4f);
        if (lampOn || lampK > 0f || (proj != null && proj.activeSelf)) SetProjection(lampK > 0f, lampK);

        // h-03: while he stands at the door a line of light lies under it (시안 h-03: "문 밑에 빛이 들었다")
        bool atDoor = Has("dad_at_door");
        if (atDoor && sill == null)
        {
            var go = new GameObject("door_sill_light");
            go.transform.position = new Vector3(-0.6f, 0.035f, -2.9f);
            sill = go.AddComponent<Light>(); var hd = go.AddComponent<HDAdditionalLightData>();
            sill.type = LightType.Point; sill.color = new Color(1f, 0.8f, 0.55f); sill.range = 0.85f; sill.shadows = LightShadows.None;
            sill.lightUnit = UnityEngine.Rendering.LightUnit.Lumen; hd.affectsVolumetric = false; sill.intensity = 0f;
        }
        if (sill != null) { sill.intensity = Mathf.MoveTowards(sill.intensity, atDoor ? 16f : 0f, Time.deltaTime * 20f); sill.enabled = sill.intensity > 0.01f; }

        ReadUpClose();
    }
    Light sill;

    // a paper looked at up close shows in its own colours: its picture is raised as emission, its lit colour sinks
    void ReadUpClose()
    {
        var cur = insp != null ? insp.Current : null;
        if (cur != readHot || readExtra != readExtraOn)
        {
            foreach (var s in readSlots) if (s.r != null) s.r.SetPropertyBlock(null, s.i);
            readSlots.Clear(); readK = 0f; readHot = cur; readExtraOn = readExtra;
            var rs = new List<Renderer>();
            if (cur != null) foreach (var part in FindObjectsByType<HotspotPart>(FindObjectsSortMode.None)) if (part.owner == cur) { var r = part.GetComponent<Renderer>(); if (r != null) rs.Add(r); }
            if (readExtra != null) { var r = readExtra.GetComponent<Renderer>(); if (r != null) rs.Add(r); }

            foreach (var r in rs)
            {
                var ms = r.sharedMaterials;
                for (int i = 0; i < ms.Length; i++)
                    if (ms[i] != null && ms[i].HasProperty("_EmissiveColorMap") && ms[i].GetTexture("_EmissiveColorMap") != null && ms[i].IsKeywordEnabled("_EMISSIVE_COLOR_MAP")) readSlots.Add((r, i));
            }
        }
        if (readSlots.Count == 0) return;
        readK = Mathf.MoveTowards(readK, 1f, Time.deltaTime / 1.6f);       // 시안 l-02 4.2 s: the red leaves the paper over 1.6 s
        foreach (var s in readSlots)
        {
            if (s.r == null) continue;
            s.r.GetPropertyBlock(mpb, s.i);
            mpb.SetColor("_EmissiveColor", Color.white * ReadGlow * readK);
            mpb.SetColor("_BaseColor", Color.Lerp(Color.white, new Color(ReadBase, ReadBase, ReadBase, 1f), readK));
            s.r.SetPropertyBlock(mpb, s.i);
        }
        mpb.Clear();
    }
}
