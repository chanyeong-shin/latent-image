// 3판 방 (2026-11-29): rebuilds Assets/Scenes/Darkroom.unity from Assets/Room/room_layout_3판.glb the way the
// project always has (BuildDarkroomScene.Build -> SetupFreeWalk.Setup -> the fix menus that still apply), plus what
// the new room needs:
//   - nav_data.json is regenerated here (the Blender navigation script was not rerun): one hotspot per thing the
//     3판 flow touches, its close view computed from the object's bounds
//   - every paper / photo plane gets a material with its picture from Resources/Story/Tex (목록.md), nodes whose
//     name ends in "__hidden" are switched off, the light box's opal sheet and the luminous dots can glow
// Menu: Darkroom > 3판 > Rebuild Scene (all). Each part is also a menu of its own and can be rerun.
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.HighDefinition;

public static class Room3Setup
{
    const string TexDir = "Assets/Resources/Story/Tex/";
    const string MatDir = "Assets/Room/Mat3";
    const string NavPath = "Assets/Room/nav_data.json";

    [MenuItem("Darkroom/3판/Rebuild Scene (all)")]
    public static void RebuildAll()
    {
        ImportTextures();
        BuildDarkroomScene.Build();
        Dress();                         // before the hotspots: prints are turned to lie / hang the right way round
        GenerateNav();
        SetupFreeWalk.Setup();
        ApplyFixes20261124.Apply();      // lever handle, stairwell model, 사용 중 lettering
        FixZFight20261125.Run();         // stairwell faces, door frame
        ClickBoxes();
        var scene = EditorSceneManager.GetActiveScene();
        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene);
        Debug.Log("Room3Setup: scene rebuilt from " + BuildDarkroomScene.RoomAsset);
    }

    // ------------------------------------------------------------------ textures
    [MenuItem("Darkroom/3판/Import Paper Textures")]
    public static void ImportTextures()
    {
        foreach (var f in Directory.GetFiles(TexDir, "*.png"))
        {
            var path = f.Replace('\\', '/');
            var ti = AssetImporter.GetAtPath(path) as TextureImporter;
            if (ti == null) continue;
            string n = Path.GetFileNameWithoutExtension(path);
            bool alpha = HasAlpha(n);
            bool readable = n == "T01_frame1";          // the enlarger's projection is made from it at run time
            if (ti.npotScale == TextureImporterNPOTScale.None && ti.sRGBTexture && ti.mipmapEnabled && ti.wrapMode == TextureWrapMode.Clamp
                && ti.alphaIsTransparency == alpha && ti.isReadable == readable && ti.maxTextureSize == 2048 && ti.anisoLevel == 8) continue;
            ti.textureType = TextureImporterType.Default;
            ti.sRGBTexture = true;
            ti.npotScale = TextureImporterNPOTScale.None;      // 1024 x 684 and the like must not be stretched to 1024 x 512
            ti.mipmapEnabled = true;
            ti.streamingMipmaps = false;
            ti.wrapMode = TextureWrapMode.Clamp;
            ti.filterMode = FilterMode.Trilinear;
            ti.anisoLevel = 8;                                  // papers are read at a slant
            ti.maxTextureSize = 2048;
            ti.alphaSource = alpha ? TextureImporterAlphaSource.FromInput : TextureImporterAlphaSource.None;
            ti.alphaIsTransparency = alpha;
            ti.isReadable = readable;
            ti.textureCompression = TextureImporterCompression.CompressedHQ;
            ti.SaveAndReimport();
        }
    }

    // the pictures with torn / taped edges (RGBA files in 목록.md); the others are full rectangles
    static bool HasAlpha(string n) =>
        n.StartsWith("N10_") || n.StartsWith("N14_") || n.StartsWith("T13_") || n.StartsWith("T06_") || n.StartsWith("T07_") || n.StartsWith("T09_")
        || n.StartsWith("T10_") || n.StartsWith("T11_") || (n.StartsWith("T08_label_") && !n.Contains("factory"));

    static Texture2D Tex(string name)
    {
        var t = AssetDatabase.LoadAssetAtPath<Texture2D>(TexDir + name + ".png");
        if (t == null) Debug.LogWarning("Room3Setup: no texture " + name);
        return t;
    }

    // ------------------------------------------------------------------ materials
    // A paper: matte, two-sided, its picture as colour. The same picture is also its emissive map with a black
    // emissive colour: Room3 raises that colour through a property block while the paper is read up close, so the
    // room stays dim red and the paper shows in its own colours (15-9 "종이를 읽을 때는 종이가 제 색으로").
    static Material Paper(string name, Texture2D tex, bool cutout = false, Vector2? tiling = null, Vector2? offset = null, float smooth = 0.12f)
    {
        var m = new Material(Shader.Find("HDRP/Lit")) { name = name };
        m.SetColor("_BaseColor", Color.white);
        m.SetFloat("_Smoothness", smooth);
        m.SetFloat("_Metallic", 0f);
        if (tex != null)
        {
            m.SetTexture("_BaseColorMap", tex);
            m.SetTexture("_EmissiveColorMap", tex);
        }
        var ts = tiling ?? Vector2.one; var of = offset ?? Vector2.zero;
        m.SetTextureScale("_BaseColorMap", ts); m.SetTextureOffset("_BaseColorMap", of);
        m.SetTextureScale("_EmissiveColorMap", ts); m.SetTextureOffset("_EmissiveColorMap", of);
        m.SetColor("_EmissiveColor", Color.black);
        m.SetColor("_EmissiveColorLDR", Color.black);
        m.SetFloat("_UseEmissiveIntensity", 0f);
        m.SetFloat("_EmissiveExposureWeight", 0f);       // read colours do not sink with the room's fixed exposure
        m.SetFloat("_DoubleSidedEnable", 1f);
        m.SetFloat("_DoubleSidedNormalMode", 1f);        // mirror: the back of a hanging print is lit like paper too
        if (cutout) { m.SetFloat("_AlphaCutoffEnable", 1f); m.SetFloat("_AlphaCutoff", 0.5f); }
        HDMaterial.ValidateMaterial(m);
        if (tex != null) m.EnableKeyword("_EMISSIVE_COLOR_MAP");
        return Save(m);
    }

    static Material Plain(string name, Color c, float smooth, Color? emissive = null, float metallic = 0f)
    {
        var m = new Material(Shader.Find("HDRP/Lit")) { name = name };
        m.SetColor("_BaseColor", c);
        m.SetFloat("_Smoothness", smooth);
        m.SetFloat("_Metallic", metallic);
        m.SetFloat("_UseEmissiveIntensity", 0f);
        m.SetFloat("_EmissiveExposureWeight", 0f);
        m.SetColor("_EmissiveColor", emissive ?? Color.black);
        HDMaterial.ValidateMaterial(m);
        return Save(m);
    }

    static Material Liquid(string name, Color c)
    {
        var m = new Material(Shader.Find("HDRP/Lit")) { name = name };
        m.SetFloat("_SurfaceType", 1f);            // transparent
        m.SetFloat("_BlendMode", 0f);              // alpha
        m.SetFloat("_ZWrite", 0f);
        m.SetColor("_BaseColor", c);
        m.SetFloat("_Smoothness", 0.93f);
        m.SetFloat("_DoubleSidedEnable", 1f);
        HDMaterial.ValidateMaterial(m);
        return Save(m);
    }

    static Material Save(Material m)
    {
        if (!AssetDatabase.IsValidFolder(MatDir)) AssetDatabase.CreateFolder("Assets/Room", "Mat3");
        string path = MatDir + "/" + m.name + ".mat";
        var old = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (old != null)                                  // keep the asset (and its guid in the scene), replace its values
        {
            old.shader = m.shader;
            old.CopyPropertiesFromMaterial(m);
            old.shaderKeywords = m.shaderKeywords;
            EditorUtility.SetDirty(old);
            Object.DestroyImmediate(m);
            return old;
        }
        AssetDatabase.CreateAsset(m, path);
        return m;
    }

    // a picture of aspect `texAspect` on a patch of aspect `patchAspect`, whole and unstretched: the picture keeps
    // its shape in the middle and its edge colour (bled outwards in the textures) fills the rest
    static void Fit(float texAspect, float patchAspect, out Vector2 tiling, out Vector2 offset)
    {
        if (patchAspect > texAspect) { float k = patchAspect / texAspect; tiling = new Vector2(k, 1f); offset = new Vector2(-(k - 1f) / 2f, 0f); }
        else { float k = texAspect / patchAspect; tiling = new Vector2(1f, k); offset = new Vector2(0f, -(k - 1f) / 2f); }
    }

    static readonly string[] Notes = { "01", "02", "03", "05", "06", "07", "08", "09", "10" };     // 04 is the fan note's own line (T06)
    static readonly string[] Chem = { "dev", "stop", "fix", "toner", "cleaner" };
    static readonly string[] Factory = { "T08_label_factory_dev", "T08_label_factory", "T08_label_factory_fix", "T08_label_factory_toner", "T08_label_factory_cleaner" };

    [MenuItem("Darkroom/3판/Dress Room (materials, hidden nodes)")]
    public static void Dress()
    {
        var room = GameObject.Find("Room");
        if (room == null) { Debug.LogError("Room3Setup: no Room in the open scene"); return; }
        var all = room.GetComponentsInChildren<Transform>(true);
        Transform Node(string n) => all.FirstOrDefault(t => t != null && t.name == n);

        // --- glb material name -> our material
        var map = new Dictionary<string, Material>();
        map["T04_order_sheet"] = Paper("T04_order_sheet", Tex("T04_order_sheet"));
        map["T05_fan_warning"] = Paper("T05_fan_warning", Tex("T05_warning_print"));
        map["T06_fan_note"] = Paper("T06_fan_note", Tex("T06_fan_note"), true);
        for (int i = 0; i < 9; i++) map["T07_note_" + i] = Paper("T07_note_" + i, Tex("T07_note_" + Notes[i]), true);
        for (int i = 0; i < 5; i++)
        {
            // the tape patch on the bottle is 78 degrees of its round x 1.9 cm (2.84 : 1) while mother's tape pictures
            // are 2 : 1 to 1 : 1 with her warnings under the name. The patch shows the band with the name, unstretched
            // (the warnings are on her order sheet and notes).
            var tape = Tex("T08_label_" + Chem[i]);
            float band = (1.9f / 5.4f) * tape.width / tape.height;                  // the part of the picture's height that fits
            float top = tape.height == tape.width ? 0.05f : tape.height * 4 == tape.width * 3 ? 0.04f : (1f - band) / 2f;   // the name: near the top, or centred on the short tapes
            var ts = new Vector2(1f, band); var of = new Vector2(0f, 1f - band - top);
            map["T08_tape_" + i] = Paper("T08_tape_" + i, tape, true, ts, of);
            if (i < 3) map["T08_tape_storage_" + i] = Paper("T08_tape_storage_" + i, tape, true, ts, of);
            map["T08_label_" + i] = Paper("T08_label_" + i, Tex(Factory[i]), false, null, null, 0.3f);
        }
        {
            var st = Tex("T09_camera_sticker");
            Fit((float)st.width / st.height, 5.2f / 1.8f, out var ts, out var of);
            map["T09_camera_sticker"] = Paper("T09_camera_sticker", st, true, ts, of);
        }
        for (int i = 0; i < 3; i++)
            map["T10_breaker_label_" + i] = Paper("T10_breaker_label_" + i, Tex("T10_breaker_labels"), true, new Vector2(1f / 3f, 1f), new Vector2(i / 3f, 0f));
        {
            Fit(1f, 27f / 39f, out var ts, out var of);          // the clipping is square, the sheet it lies on is 27 x 39 cm
            map["T11_newspaper"] = Paper("T11_newspaper", Tex("T11_newspaper"), true, ts, of);
        }
        map["N11_torn_film_0"] = Paper("N11_torn_film_0", Tex("N14_torn_film_a"), true, null, null, 0.7f);
        map["N11_torn_film_1"] = Paper("N11_torn_film_1", Tex("N14_torn_film_b"), true, null, null, 0.7f);
        map["N13_print_easel"] = Paper("N13_print_easel", Tex("T12_print_blank"), false, null, null, 0.35f);
        for (int i = 0; i < 3; i++)
        {
            map["N13_print_tray_" + i] = Paper("N13_print_tray_" + i, Tex("T12_dev_0"), false, null, null, 0.6f);     // wet
            map["N13_print_line_" + i] = Paper("N13_print_line_" + i, Tex(new[] { "T01_frame1", "T02_frame2", "T03_frame3" }[i]), false, null, null, 0.35f);
        }
        map["N14_torn_photo_0"] = Paper("N14_torn_photo_0", Tex("N14_torn_print_a"), true, null, null, 0.35f);
        map["N14_torn_photo_1"] = Paper("N14_torn_photo_1", Tex("N14_torn_print_b"), true, null, null, 0.35f);
        map["N14_torn_photo_2"] = Paper("N14_torn_photo_2", Tex("N14_torn_print_b"), true, new Vector2(0.45f, 0.6f), new Vector2(0.5f, 0.35f), 0.35f);
        map["N16_photo"] = Paper("N16_photo", Tex("T01_frame1"), false, null, null, 0.4f);
        map["P14_light_box__opal"] = Plain("P14_light_box__opal", new Color(0.82f, 0.82f, 0.8f), 0.55f);
        map["g3_glow_dot"] = Plain("g3_glow_dot", new Color(0.55f, 0.85f, 0.55f), 0.3f, new Color(0.25f, 1f, 0.45f) * 0.6f);
        map["N02_dust"] = Plain("N02_dust", new Color(0.32f, 0.3f, 0.27f), 0.02f);
        // liquids came through as opaque tan: clear, faintly tinted, wet
        for (int i = 0; i < 4; i++) map["P07_liquid_" + i] = Liquid("P07_liquid_" + i, i == 3 ? new Color(0.8f, 0.88f, 0.9f, 0.16f) : new Color(0.86f, 0.8f, 0.62f, 0.22f));
        map["P11_liquid"] = Liquid("P11_liquid", new Color(0.8f, 0.72f, 0.5f, 0.55f));

        // the three film strips share one glb material: each node gets its own (the one on the light box is lit from behind)
        var strip = Paper("N10_film_strip", Tex("N10_film_strip"), true, null, null, 0.75f);
        var stripLit = Paper("N10_film_strip_lit", Tex("N10_film_strip_pos"), true, null, null, 0.75f);
        stripLit.SetColor("_EmissiveColor", Color.white * 0.85f);
        EditorUtility.SetDirty(stripLit);
        map["N10_film_strip"] = strip;

        int swapped = 0;
        foreach (var r in room.GetComponentsInChildren<Renderer>(true))
        {
            var ms = r.sharedMaterials; bool ch = false;
            for (int i = 0; i < ms.Length; i++)
                if (ms[i] != null && map.TryGetValue(ms[i].name, out var mine) && ms[i] != mine) { ms[i] = mine; ch = true; swapped++; }
            if (r.name.StartsWith("N10_film_strip_lightbox")) { for (int i = 0; i < ms.Length; i++) ms[i] = stripLit; ch = true; }
            if (ch) r.sharedMaterials = ms;
            // flat papers throw no shadow of their own onto what they lie on (z-fight-like dark edges)
            if (ms.Length == 1 && ms[0] != null && AssetDatabase.GetAssetPath(ms[0]).StartsWith(MatDir) && !ms[0].name.StartsWith("g3_") && ms[0].name != "P14_light_box__opal")
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }

        // --- the breakers: cream bodies with black slots read as three letters "C" from across the room, and the
        // one lever that is down could not be told from the others. Dark bodies, pale levers.
        var brkBody = Plain("N04_breaker_body", new Color(0.13f, 0.12f, 0.11f), 0.35f);
        var brkLever = Plain("N04_breaker_lever", new Color(0.86f, 0.82f, 0.7f), 0.3f);
        foreach (var r in room.GetComponentsInChildren<Renderer>(true))
        {
            if (!r.name.StartsWith("N04_breaker_box")) continue;
            var ms = r.sharedMaterials;
            for (int i = 0; i < ms.Length; i++)
            {
                if (ms[i] == null) continue;
                if (r.name.Contains("__lever_")) ms[i] = brkLever;
                else if (ms[i].name == "g3_paint_cream") ms[i] = brkBody;
            }
            r.sharedMaterials = ms;
        }

        // --- shapes: some planes came out portrait where their picture is landscape (or the other way round).
        // Their two in-plane scales are swapped (the picture stays upright, children keep their world shape).
        Shape(Node("T05_fan_warning"), true, false);
        Shape(Node("D11_process_chart"), false, false);
        for (int i = 0; i < 3; i++) Shape(Node("N13_print_line_" + i + "__hidden"), true, true);
        var frame = Node("N16_photo_frame__hidden"); var pic = Node("N16_photo_frame__picture");
        if (frame != null && pic != null && WorldDims(pic).y > WorldDims(pic).x)
        {
            frame.Rotate(Vector3.right, 90f, Space.World);       // the frame itself is turned on the wall (its moulding keeps its width)
            pic.Rotate(Vector3.right, -90f, Space.World);        // the picture inside stays upright and takes the window's shape
            Shape(pic, true, false);
        }

        // --- lying papers: the long side runs along the wall (left to right for someone standing at the sink or the
        // enlarger bench, who looks toward the west wall, +x). The easel turns with its paper.
        var easel = Node("P15_easel");
        if (easel != null && Lying(easel).x > Lying(easel).y) easel.Rotate(Vector3.up, 90f, Space.World);
        // the exported paper lay 6 cm off, under the easel's side blade and past its border: into the corner the
        // two blades make
        var epaper = Node("N13_print_easel__hidden");
        if (easel != null && epaper != null && epaper.position.z - easel.position.z > 0.03f) epaper.position += new Vector3(0f, 0f, -0.065f);
        for (int i = 0; i < 3; i++)
        {
            var tp = Node("N13_print_tray_" + i + "__hidden");
            if (tp != null && Lying(tp).x > Lying(tp).y) tp.Rotate(Vector3.up, 90f, Space.World);
        }

        // --- start state: everything named "__hidden" is off (the glb has them all visible)
        int hidden = 0;
        foreach (var t in all)
            if (t != null && t.name.EndsWith("__hidden")) { t.gameObject.SetActive(false); hidden++; }

        AssetDatabase.SaveAssets();
        EditorSceneManager.MarkSceneDirty(room.scene);
        Debug.Log($"Room3Setup.Dress: {map.Count} materials, {swapped} slots swapped, {hidden} nodes hidden at start");
    }

    // world extent along x and along z of a lying thing (inactive ones included)
    static Vector2 Lying(Transform t)
    {
        bool was = t.gameObject.activeSelf; t.gameObject.SetActive(true);
        var rs = t.GetComponentsInChildren<Renderer>(true);
        var b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds);
        t.gameObject.SetActive(was);
        return new Vector2(b.size.x, b.size.z);
    }

    // world width (the longer horizontal extent) and height of a wall plane
    static Vector2 WorldDims(Transform t)
    {
        var b = t.GetComponent<Renderer>().bounds.size;
        return new Vector2(Mathf.Max(b.x, b.z), b.y);
    }

    // a wall plane to landscape / portrait by swapping its two in-plane dimensions. keepTop: the top edge stays
    // where it was (a print hanging from its pin).
    static void Shape(Transform t, bool landscape, bool keepTop)
    {
        if (t == null) return;
        var mf = t.GetComponent<MeshFilter>(); var r = t.GetComponent<Renderer>();
        if (mf == null || r == null) return;
        bool was = t.gameObject.activeSelf; t.gameObject.SetActive(true);
        var d = WorldDims(t);
        if ((d.x > d.y) == landscape) { t.gameObject.SetActive(was); return; }
        var kids = new List<Transform>(); foreach (Transform c in t) kids.Add(c);
        foreach (var c in kids) c.SetParent(t.parent, true);
        float top = r.bounds.max.y;
        var ms = mf.sharedMesh.bounds.size; var ls = t.localScale;
        int a = -1, b2 = -1;
        for (int i = 0; i < 3; i++) if (ms[i] > 1e-4f) { if (a < 0) a = i; else b2 = i; }
        float la = ms[a] * Mathf.Abs(ls[a]), lb = ms[b2] * Mathf.Abs(ls[b2]);
        ls[a] *= lb / la; ls[b2] *= la / lb;
        t.localScale = ls;
        if (keepTop) t.position += Vector3.up * (top - r.bounds.max.y);
        foreach (var c in kids) c.SetParent(t, true);
        t.gameObject.SetActive(was);
    }

    // ------------------------------------------------------------------ hotspots (nav_data.json)
    // kind: 'w' a paper on a wall (looked at square on), 't' a thing on a table (from the room side, a little above),
    //       'f' furniture / fixture (wider view), 'h' high on a wall (from below)
    static readonly (string id, string label, char kind)[] Hots =
    {
        // children of bigger hotspots first: SetupFreeWalk gives a mesh to the first hotspot that claims it
        ("P18_film_camera", "그날 카메라", 't'), ("N07_camera_cloth", "천", 't'), ("P23_safelight_filters", "호박색 필터", 't'),
        ("N05_door_bolt", "빗장", 'f'), ("N02_fan_cover", "환풍기 덮개", 'h'), ("N03_fan_switch", "환풍기 스위치", 'f'), ("N04_breaker_box", "두꺼비집", 'f'),
        ("P08_chem_bottle_0", "현상액", 't'), ("P08_chem_bottle_1", "정지액", 't'), ("P08_chem_bottle_2", "정착액", 't'),
        ("P08_chem_bottle_3", "조색액", 't'), ("P08_chem_bottle_4", "세정액", 't'),
        ("P11_graduate", "계량 실린더", 't'),
        ("N15_storage_bottle_0", "보관 병", 't'), ("N15_storage_bottle_1", "보관 병", 't'), ("N15_storage_bottle_2", "보관 병", 't'),
        ("T05_fan_warning", "경고문", 'w'), ("T06_fan_note", "엄마 쪽지", 'w'),
        ("T07_note_0", "엄마 쪽지", 'w'), ("T07_note_1", "엄마 쪽지", 'w'), ("T07_note_2", "엄마 쪽지", 'w'), ("T07_note_3", "엄마 쪽지", 'w'), ("T07_note_4", "엄마 쪽지", 'w'),
        ("T07_note_5", "엄마 쪽지", 'w'), ("T07_note_6", "엄마 쪽지", 'w'), ("T07_note_7", "엄마 쪽지", 'w'), ("T07_note_8", "엄마 쪽지", 'w'),
        ("D11_process_chart", "엄마의 순서표", 'w'),
        ("P10_tongs_0", "집게", 't'), ("P10_tongs_1", "집게", 't'), ("P10_tongs_2", "집게", 't'), ("P10_tongs_3", "집게", 't'),
        ("P07_dev_tray_0", "현상액", 't'), ("P07_dev_tray_1", "정지액", 't'), ("P07_dev_tray_2", "정착액", 't'), ("P07_dev_tray_3", "물", 't'),
        ("P12_dev_tank", "현상 탱크", 't'), ("P09_timer", "타이머", 't'), ("P14_light_box", "라이트박스", 't'), ("P13_paper_safe", "인화지 보관함", 't'),
        ("F05_enlarger", "확대기", 'f'), ("F14_safelight", "안전등", 'f'), ("F02_desk", "책상 서랍", 'f'),
        ("R04_door_handle", "철문 손잡이", 'f'), ("R09_drying_line_0", "건조줄", 'f'), ("R08_bulb", "전구 줄", 'f'),
    };

    [System.Serializable] class NavFile { public string note; public float eye_height; public SetupFreeWalk.Spawn[] spawn; public SetupFreeWalk.Hot[] hotspots; }

    static bool Matches(string name, string prefix) => name == prefix || name.StartsWith(prefix + ".") || name.StartsWith(prefix + "_");

    [MenuItem("Darkroom/3판/Generate nav_data.json")]
    public static void GenerateNav()
    {
        var room = GameObject.Find("Room");
        if (room == null) { Debug.LogError("Room3Setup: no Room"); return; }
        var old = JsonUtility.FromJson<NavFile>(File.ReadAllText(NavPath));
        var all = room.GetComponentsInChildren<Transform>(true);
        var list = new List<SetupFreeWalk.Hot>(); var missing = new List<string>();
        foreach (var h in Hots)
        {
            Bounds? bb = null;
            foreach (var t in all.Where(t => Matches(t.name, h.id) && (t.parent == null || !Matches(t.parent.name, h.id))))
                foreach (var r in t.GetComponentsInChildren<Renderer>(true))
                {
                    if (r.name.EndsWith("__hidden") || (r.transform.parent != null && r.transform.parent.name.EndsWith("__hidden"))) continue;
                    if (bb == null) bb = r.bounds; else { var x = bb.Value; x.Encapsulate(r.bounds); bb = x; }
                }
            if (bb == null) { missing.Add(h.id); continue; }
            var b = bb.Value; var c = b.center;
            var toRoom = new Vector3(-c.x, 0f, -c.z);                          // horizontal, toward the middle of the room
            Vector3 n = Mathf.Abs(c.x) / 2.25f > Mathf.Abs(c.z) / 3f ? new Vector3(-Mathf.Sign(c.x), 0, 0) : new Vector3(0, 0, -Mathf.Sign(c.z));   // off the nearest wall
            float size = Mathf.Max(b.size.x, b.size.y, b.size.z);
            Vector3 cam; float fov = 39.8f;
            switch (h.kind)
            {
                case 'w': cam = c + n * Mathf.Max(0.22f, size * 1.75f); break;
                case 'h': cam = c + n * 0.9f - Vector3.up * 0.5f; break;
                case 'f': cam = c + n * Mathf.Clamp(size * 1.6f, 0.45f, 1.3f) + Vector3.up * 0.1f; if (size > 0.6f) fov = 58.7f; break;
                default: cam = c + n * Mathf.Clamp(size * 1.5f, 0.3f, 0.6f) + Vector3.up * Mathf.Clamp(size * 0.7f, 0.12f, 0.3f); break;
            }
            cam.y = Mathf.Clamp(cam.y, 0.3f, 2.4f);
            cam.x = Mathf.Clamp(cam.x, -2.0f, 2.0f); cam.z = Mathf.Clamp(cam.z, -2.75f, 2.75f);
            list.Add(new SetupFreeWalk.Hot { id = h.id, label = h.label, cam = new[] { cam.x, cam.y, cam.z }, look = new[] { c.x, c.y, c.z },
                                             size = new[] { b.size.x, b.size.y, b.size.z }, fov = fov, yaw_limit = 20, pitch_limit = 15 });
        }
        var nf = new NavFile { note = "Unity coordinates. 3판: generated by Editor/Room3Setup.GenerateNav from room_layout_3판.glb (spawn points kept from props/navigation.py).",
                               eye_height = old.eye_height, spawn = old.spawn, hotspots = list.ToArray() };
        File.WriteAllText(NavPath, JsonUtility.ToJson(nf, true));
        AssetDatabase.ImportAsset(NavPath);
        Debug.Log($"Room3Setup.GenerateNav: {list.Count} hotspots, missing [{string.Join(",", missing)}]");
    }

    // small or thin things the 2-pixel dot keeps missing get an invisible click box around them (as the 2026-11-24
    // fixes did for the old room)
    static readonly (string id, float pad)[] Boxes =
    {
        ("N05_door_bolt", 0.035f), ("N03_fan_switch", 0.03f), ("N02_fan_cover", 0.02f), ("R08_bulb", 0.05f),
        ("T06_fan_note", 0.01f), ("T05_fan_warning", 0.01f),
    };

    [MenuItem("Darkroom/3판/Click Boxes")]
    public static void ClickBoxes()
    {
        var hotRoot = GameObject.Find("Hotspots");
        if (hotRoot == null) return;
        int layer = LayerMask.NameToLayer("Hotspot");
        foreach (var (id, pad) in Boxes)
        {
            var h = hotRoot.GetComponentsInChildren<Hotspot>(true).FirstOrDefault(x => x.id == id);
            if (h == null) continue;
            var old = h.transform.Find("click_box");
            if (old != null) Object.DestroyImmediate(old.gameObject);
            var go = new GameObject("click_box");
            go.transform.SetParent(h.transform, false);
            go.transform.position = h.bounds.center;
            go.layer = layer >= 0 ? layer : 8;
            go.AddComponent<BoxCollider>().size = h.bounds.size + Vector3.one * pad * 2f;
            go.AddComponent<HotspotPart>().owner = h;
        }
        // the drying line is a string: the dot cannot hit it. A 6 cm thick box along its sagging middle (as
        // SetupFreeWalk made for the old room's puzzles)
        var line = hotRoot.GetComponentsInChildren<Hotspot>(true).FirstOrDefault(x => x.id == "R09_drying_line_0");
        if (line != null)
        {
            var old = line.transform.Find("ClickBox");
            if (old != null) Object.DestroyImmediate(old.gameObject);
            var box = new GameObject("ClickBox");
            box.transform.SetParent(line.transform, false);
            box.transform.position = new Vector3(line.bounds.center.x, line.bounds.min.y + 0.03f, line.bounds.center.z);
            box.layer = layer >= 0 ? layer : 8;
            box.AddComponent<BoxCollider>().size = new Vector3(1.6f, 0.1f, 0.06f);
            box.AddComponent<HotspotPart>().owner = line;
        }
    }
}
