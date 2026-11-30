// Builds Assets/Scenes/Darkroom.unity from the Blender room export (2026-11-22).
// Source: assets/props/assemble_room.py writes room_layout.glb (room shell + every prop at its planned place + documents).
// glTFast imports the .glb; this script instantiates it and rebuilds the Blender lighting in HDRP:
//   per-act light rigs from assets/models/room/조명_설계.md (same positions, colours, cone angles; Blender watts -> lumens
//   with one factor, WattToLumen, tuned by comparing renders), volumetric fog = Blender's haze volume, fixed exposure,
//   ACES tonemapping, film grain and vignette. Only the act-1 rig is active; the others are prepared for the game.
// Coordinates: the glTF export turns Blender Z-up into Y-up and glTFast mirrors X for Unity, so Blender (x, y, z)
// lands at Unity (-x, z, -y). Check: the door (Blender y = +3) ends up at Unity z = -3.
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;

public static class BuildDarkroomScene
{
    // The one switch between the two rooms (2026-11-29). 3판: the room re-exported for the new story
    // (assets/models/room/3판_노드표.md). The old room is "Assets/Room/room_layout.glb" (kept; scene backup in unity/SceneBackups).
    public const string RoomAsset = "Assets/Room/room_layout_3판.glb";
    public static bool Room3 => RoomAsset.Contains("3판");
    const string ScenePath = "Assets/Scenes/Darkroom.unity";
    public static float WattToLumen = 12f;   // Blender light watts -> HDRP lumens
    public static float ExposureEV = 4.2f;   // fixed exposure (EV100), matched to the Blender act-1 render
    public static float FogMeanFree = 14f;   // volumetric fog mean free path (m)

    static Vector3 B(float x, float y, float z) => new Vector3(-x, z, -y);

    static Color Hex(string h)
    {
        ColorUtility.TryParseHtmlString(h, out var c);
        return c;
    }

    static GameObject AddLight(Transform parent, string name, LightType type, Vector3 pos, string hex, float watts,
                               Vector3? aim = null, float spot = 60f, float blend = 0.4f, float radius = 0.05f)
    {
        var go = new GameObject(name);
        go.transform.SetParent(parent, false);
        go.transform.position = pos;
        if (aim.HasValue) go.transform.rotation = Quaternion.LookRotation(aim.Value - pos);
        var l = go.AddComponent<Light>();
        l.type = type;
        l.color = Hex(hex);
        l.shadows = LightShadows.Soft;
        l.range = 8f;
        if (type == LightType.Spot)
        {
            l.spotAngle = spot;
            l.innerSpotAngle = spot * (1f - blend);
        }
        var hd = go.GetComponent<HDAdditionalLightData>();
        if (hd == null) hd = go.AddComponent<HDAdditionalLightData>();
        l.lightUnit = LightUnit.Lumen;
        l.intensity = watts * WattToLumen;
        hd.shapeRadius = radius;
        hd.affectsVolumetric = true;
        hd.volumetricDimmer = 1f;
        return go;
    }

    // per-act rigs, values from assets/models/room/조명_설계.md (Blender metres / watts)
    static void BuildRigs(Transform root)
    {
        Transform Act(string n) { var t = new GameObject(n).transform; t.SetParent(root, false); return t; }
        var a0 = Act("Act0_Darkness");
        AddLight(a0, "Timer", LightType.Point, B(-2.0f, 0.82f, 1.05f), "#3CFF7A", 0.6f);
        if (!Room3) AddLight(a0, "Keypad", LightType.Point, B(1.3f, 2.9f, 1.4f), "#3CFF7A", 2.5f);   // the keypad is gone in 3판
        AddLight(a0, "InUseLamp", LightType.Point, B(0.6f, 2.85f, 2.2f), "#FF2A1A", 2f);
        // 2026-11-23 audit: the opening was pitch black, nothing to click could be seen.
        // Glow of the timer lock's luminous dial by the door, the safelight's pilot LED, and a faint cold spill
        // under the steel door: just enough to read the door wall and find the three switches.
        // 3판: the timer lock is gone (N05 bolt has its own luminous dot), so no LockDialGlow / LockNook
        if (!Room3) AddLight(a0, "LockDialGlow", LightType.Point, B(0.95f, 2.75f, 1.27f), "#3CFF7A", 0.5f, null, 60f, 0.4f, 0.04f);
        AddLight(a0, "SafelightPilot", LightType.Point, B(-2.1f, 0f, 1.92f), "#FF3020", 1.5f, null, 60f, 0.4f, 0.02f);
        AddLight(a0, "DoorSill", LightType.Spot, B(0.6f, 3.05f, 0.03f), "#8FB4C8", 18f, B(0.6f, 1.8f, 0f), 70f, 0.6f);
        var a1 = Act("Act1_Red");
        AddLight(a1, "Safelight", LightType.Spot, B(-2.12f, 0f, 1.85f), "#D92B2B", 260f, B(0.4f, -0.2f, 0f), 75f, 0.5f);
        AddLight(a1, "SafelightFill", LightType.Point, B(-1.9f, 0f, 1.8f), "#D92B2B", 25f, null, 60f, 0.4f, 0.15f);
        AddLight(a1, "InUseLamp", LightType.Point, B(0.6f, 2.85f, 2.2f), "#FF2A1A", 8f);
        var a2 = Act("Act2_Amber");
        AddLight(a2, "Safelight", LightType.Spot, B(-2.12f, 0f, 1.85f), "#E88A24", 160f, B(-1.6f, -0.2f, 0.9f), 80f, 0.6f);
        AddLight(a2, "ShelfGlow", LightType.Point, B(1.7f, -1.9f, 1.0f), "#E88A24", 6f, null, 60f, 0.4f, 0.3f);
        // 2026-11-23 audit: outside the sink the room was black. A wide soft amber bounce so shapes read.
        AddLight(a2, "AmberBounce", LightType.Point, B(-0.6f, 0.2f, 2.3f), "#E88A24", 20f, null, 60f, 0.4f, 0.8f);
        var a3a = Act("Act3a_Green");
        // 2026-11-23 audit: act 3 was mostly black and the enlarger beam blew out to a white disc
        AddLight(a3a, "GreenSafelight", LightType.Point, B(-2.12f, 0f, 1.85f), "#1E5B3A", 150f, null, 60f, 0.4f, 0.3f);
        AddLight(a3a, "GreenBounce", LightType.Point, B(0f, 0.5f, 2.3f), "#2E7A52", 40f, null, 60f, 0.4f, 0.8f);
        AddLight(a3a, "EnlargerBeam", LightType.Spot, B(-1.85f, 2.3f, 1.4f), "#FFFFFF", 25f, B(-1.85f, 2.25f, 0.9f), 34f, 0.5f);
        var a3b = Act("Act3b_Bulb");
        var bulbSpot = AddLight(a3b, "Bulb", LightType.Spot, B(0f, 0f, 2.05f), "#FFF4E0", 260f, B(0f, 0f, 0f), 85f, 0.5f, 0.03f);
        bulbSpot.GetComponent<HDAdditionalLightData>().volumetricDimmer = 4f;   // Blender's haze shows the cone clearly
        AddLight(a3b, "BulbGlow", LightType.Point, B(0f, 0f, 2.1f), "#FFF4E0", 6f, null, 60f, 0.4f, 0.03f);
        var a4 = Act("Act4_Dawn");
        var gap = AddLight(a4, "DoorGap", LightType.Spot, B(0.75f, 2.95f, 1.9f), "#6BA8B8", 700f, B(-0.3f, -1.5f, 0f), 24f, 0.15f);
        gap.GetComponent<HDAdditionalLightData>().volumetricDimmer = 4f;
        AddLight(a4, "TealFill", LightType.Point, B(0.6f, 2.8f, 2.2f), "#6BA8B8", 40f, null, 60f, 0.4f, 0.6f);
        AddLight(a4, "Bulb", LightType.Point, B(0f, 0f, 2.1f), "#FFF4E0", 5f);
        Fixes20261124(a0, a1, a2, a3a, a3b, a4);
        if (!Room3) Fixes20261124b(a0);
        if (Room3)
        {
            // 3판 has no green act (the amber filter is the only change of safelight) and no planning wall
            Object.DestroyImmediate(a3a.gameObject);
            var graze = a1.Find("BoardGraze"); if (graze != null) Object.DestroyImmediate(graze.gameObject);
            // e-01 is complete darkness: the timer's luminous dial is a faint point on its own face (it flooded the
            // wash tray green)
            var timer = a0.Find("Timer");
            if (timer != null) { timer.position = new Vector3(2.04f, 1.0f, -0.62f); var l = timer.GetComponent<Light>(); l.intensity = 0.35f; l.range = 0.16f; }
            // amber: the white trays and the print in them sit right under the safelight and burnt out, the picture
            // coming up could not be seen. The spot is weaker, the room's bounce a little stronger.
            var amb = a2.Find("Safelight"); if (amb != null) amb.GetComponent<Light>().intensity = 45f * WattToLumen;
            var bounce = a2.Find("AmberBounce"); if (bounce != null) bounce.GetComponent<Light>().intensity = 34f * WattToLumen;
        }
        foreach (Transform t in root) t.gameObject.SetActive(t.name == "Act1_Red");
    }

    // 2026-11-24 overnight audit, matched to the i2i target frames in assets/concept/fix_2026-11-24/ (Unity coordinates).
    // Strict readability pass: every puzzle object has to read in its act; colours stay the plan's (red / amber /
    // green / bare bulb / teal dawn), only where the light falls changes.
    static void Fixes20261124(Transform a0, Transform a1, Transform a2, Transform a3a, Transform a3b, Transform a4)
    {
        GameObject Range(GameObject g, float r) { g.GetComponent<Light>().range = r; return g; }
        // act 0: the keypad LED flooded the steel door green. It lights its own face only now, and the cold spill
        // under the door is a thin line along the threshold (the old narrow spot read as a flashlight on the floor).
        var kp = a0.Find("Keypad"); if (kp != null) { var l = kp.GetComponent<Light>(); l.intensity = 0.25f * WattToLumen; l.range = 0.45f; }
        var sill = a0.Find("DoorSill"); if (sill != null) Object.DestroyImmediate(sill.gameObject);
        // 2026-11-24 playtest: the cold spill under the door read as an odd blue blob on the floor, not as light
        // from the stairwell. No light under the door any more.
        var tube = a0.Find("DoorSillTube"); if (tube != null) Object.DestroyImmediate(tube.gameObject);
        // the green halo over the steel door: the small glows scattered in the room's haze. Keep them on the dial
        // and the keypad face, out of the fog.
        foreach (var n in new[] { "LockDialGlow", "Timer", "Keypad" })
        {
            var g = a0.Find(n); if (g == null) continue;
            var l = g.GetComponent<Light>(); if (n != "Keypad") { l.intensity *= 0.3f; l.range = 0.5f; }
            g.GetComponent<HDAdditionalLightData>().affectsVolumetric = false;
        }
        // act 1: a red pool over the desk (camera, recorder, cassettes, drawer, filters were black shapes) and red
        // light grazing the planning wall so the photo grid reads
        var desk = AddLight(a1, "DeskPool", LightType.Spot, new Vector3(-1.75f, 2.6f, -1.3f), "#D92B2B", 70f, new Vector3(-1.95f, 0.75f, -1.3f), 80f, 0.6f, 0.2f);
        var board = AddLight(a1, "BoardGraze", LightType.Spot, new Vector3(-1.65f, 2.65f, 0.6f), "#D92B2B", 95f, new Vector3(-2.24f, 1.7f, -1.4f), 55f, 0.5f, 0.1f);
        // act 2: amber under the sink counter (the tongs lay in black shadow) and a faint amber over the desk side
        Range(AddLight(a2, "UnderSink", LightType.Point, new Vector3(1.55f, 0.48f, 0.2f), "#E88A24", 30f, null, 60f, 0.4f, 0.2f), 1.0f);
        Range(AddLight(a2, "DeskAmber", LightType.Point, new Vector3(-1.5f, 1.9f, -1.1f), "#E88A24", 14f, null, 60f, 0.4f, 0.4f), 3.0f);
        Range(AddLight(a2, "SouthAmber", LightType.Point, new Vector3(0.9f, 1.9f, 2.2f), "#E88A24", 12f, null, 60f, 0.4f, 0.4f), 3.0f);
        // act 3 (green): the desk (cassettes, splicer) and the south corner were black
        Range(AddLight(a3a, "GreenDesk", LightType.Point, new Vector3(-1.5f, 1.9f, -1.1f), "#2E7A52", 22f, null, 60f, 0.4f, 0.4f), 3.0f);
        Range(AddLight(a3a, "GreenSouth", LightType.Point, new Vector3(0.9f, 1.9f, 2.2f), "#2E7A52", 18f, null, 60f, 0.4f, 0.4f), 3.0f);
        // the enlarger table (splicer, negatives) stayed black
        Range(AddLight(a3a, "GreenEnlarger", LightType.Point, new Vector3(1.3f, 1.6f, -1.5f), "#2E7A52", 60f, null, 60f, 0.4f, 0.4f), 2.6f);
        // act 3 bulb / act 4: "the room seen in plain light for the first time" - the bulb lights the whole room
        // (it lit only a cone on the chair); its glow no longer throws the socket's black disc on the ceiling
        // (first pass 520 / 140 washed the room flat white: the target keeps warm contrast with darker corners)
        // (second pass: the downward cone still blew the floor out; the target is an even warm room, darker corners)
        var bulb = a3b.Find("Bulb");
        if (bulb != null) { bulb.GetComponent<Light>().intensity = 160f * WattToLumen; bulb.GetComponent<HDAdditionalLightData>().volumetricDimmer = 1.2f; }
        var glow = a3b.Find("BulbGlow");
        if (glow != null)
        {
            // no shadows: with them the backdrop curtain threw the safe's corner into black (the downward Bulb spot
            // keeps the real shadows)
            var l = glow.GetComponent<Light>(); l.intensity = 95f * WattToLumen; l.shadows = LightShadows.None; l.range = 6.5f; l.color = Hex("#FFE2B8");
            glow.transform.position = new Vector3(0f, 2.0f, 0f);          // below the socket: no black disc on the ceiling
        }
        // act 4 dawn: the light comes from the stairwell OUTSIDE and falls through the gap of the ajar door onto
        // the floor just inside (it stood inside the room and lit the middle of the floor, behind the player)
        var gap = a4.Find("DoorGap");
        if (gap != null)
        {
            gap.transform.position = new Vector3(-1.0f, 1.8f, -3.75f);
            gap.transform.rotation = Quaternion.LookRotation(new Vector3(-0.65f, 0f, -2.2f) - gap.transform.position);
            var l = gap.GetComponent<Light>(); l.intensity = 900f * WattToLumen; l.spotAngle = 50f; l.innerSpotAngle = 30f;
        }
        var tf = a4.Find("TealFill"); if (tf != null) tf.GetComponent<Light>().intensity = 70f * WattToLumen;
        var b4 = a4.Find("Bulb"); if (b4 != null) b4.GetComponent<Light>().intensity = 30f * WattToLumen;
    }

    // 2026-11-24 human playtest (직접플레이_점검 H6): aiming at the inner timer lock by the door showed a black
    // screen with one green dot. A faint warm light over the lock and the handle side of the door, out of the haze.
    static void Fixes20261124b(Transform a0)
    {
        var nook = AddLight(a0, "LockNook", LightType.Point, new Vector3(-0.85f, 1.6f, -2.65f), "#FFB27A", 6f, null, 60f, 0.4f, 0.1f);
        nook.GetComponent<Light>().range = 1.0f; nook.GetComponent<Light>().shadows = LightShadows.None;
        nook.GetComponent<HDAdditionalLightData>().affectsVolumetric = false;
        var dial = a0.Find("LockDialGlow"); if (dial != null) dial.GetComponent<Light>().range = 0.7f;
    }

    [MenuItem("Darkroom/Rebuild Act Lights")]
    public static void RebuildLights()
    {
        var old = GameObject.Find("Lights");
        string active = "Act1_Red";
        if (old != null)
        {
            foreach (Transform t in old.transform) if (t.gameObject.activeSelf) active = t.name;
            Object.DestroyImmediate(old);
        }
        BuildRigs(new GameObject("Lights").transform);
        SetAct(active);
        EditorSceneManager.MarkSceneDirty(UnityEngine.SceneManagement.SceneManager.GetActiveScene());
        EditorSceneManager.SaveScene(UnityEngine.SceneManagement.SceneManager.GetActiveScene());
    }

    // also usable on an existing scene: reuses the PostAndFog object and rewrites the profile asset
    [MenuItem("Darkroom/Rebuild Volume Profile")]
    public static void BuildVolume()
    {
        var go = GameObject.Find("PostAndFog");
        if (go == null) go = new GameObject("PostAndFog");
        var vol = go.GetComponent<Volume>();
        if (vol == null) vol = go.AddComponent<Volume>();   // (no ?? : Unity's fake-null breaks it)
        vol.isGlobal = true;
        if (!AssetDatabase.IsValidFolder("Assets/Settings")) AssetDatabase.CreateFolder("Assets", "Settings");
        AssetDatabase.DeleteAsset("Assets/Settings/Darkroom_Volume.asset");
        var profile = ScriptableObject.CreateInstance<VolumeProfile>();
        AssetDatabase.CreateAsset(profile, "Assets/Settings/Darkroom_Volume.asset");
        vol.sharedProfile = profile;

        var fog = profile.Add<Fog>(true);
        fog.enabled.Override(true);
        fog.enableVolumetricFog.Override(true);
        fog.meanFreePath.Override(FogMeanFree);
        fog.albedo.Override(new Color(0.9f, 0.9f, 0.9f));
        fog.colorMode.Override(FogColorMode.ConstantColor);   // the haze is lit only by the room lights, no sky colour
        fog.color.Override(Color.black);
        fog.tint.Override(Color.black);
        fog.maximumHeight.Override(3f);
        // 2026-11-24: 12.5 % fog resolution shimmered as the head moved (stairs, intro); a finer grid, reprojection on
        fog.screenResolutionPercentage.Override(25f);
        fog.denoisingMode.Override(FogDenoisingMode.Both);
        fog.baseHeight.Override(0f);
        var exp = profile.Add<Exposure>(true);
        exp.mode.Override(ExposureMode.Fixed);
        exp.fixedExposure.Override(ExposureEV);
        var tone = profile.Add<Tonemapping>(true);
        tone.mode.Override(TonemappingMode.ACES);
        var grain = profile.Add<FilmGrain>(true);
        grain.intensity.Override(0.25f);
        var vig = profile.Add<Vignette>(true);
        vig.intensity.Override(0.3f);
        var sky = profile.Add<VisualEnvironment>(true);
        sky.skyType.Override(0);                                 // closed room, no sky
        var gi = profile.Add<GlobalIllumination>(true);           // screen-space bounce, close to Cycles' indirect light
        gi.enable.Override(false);   // 2026-11-24: it added nothing (indirect diffuse x0 below) but screen-space noise
        var amb = profile.Add<IndirectLightingController>(true);
        amb.indirectDiffuseLightingMultiplier.Override(0f);   // closed room: no sky light
        amb.reflectionLightingMultiplier.Override(0.2f);
        // the overrides are separate ScriptableObjects: without this they live only in memory and the saved
        // profile comes back empty after a reload (found 2026-11-22: play mode showed sky light, no fog, auto exposure)
        foreach (var c in profile.components)
        {
            c.hideFlags = HideFlags.HideInInspector | HideFlags.HideInHierarchy;
            AssetDatabase.AddObjectToAsset(c, profile);
        }
        EditorUtility.SetDirty(profile);
        AssetDatabase.SaveAssets();
        EditorSceneManager.MarkSceneDirty(go.scene);
    }

    static void ApplySurface(GameObject room, string prefix, string tex, Vector2 tilePerMeter, float smooth)
    {
        var t = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Room/Textures/" + tex + ".png");
        foreach (var r in room.GetComponentsInChildren<MeshRenderer>(true))
        {
            if (!r.name.StartsWith(prefix)) continue;
            var size = r.bounds.size;
            var big = (prefix == "R02_floor" || prefix == "R03_ceiling")
                ? new Vector2(size.x, size.z)
                : new Vector2(Mathf.Max(size.x, size.z), size.y);
            var mat = new Material(Shader.Find("HDRP/Lit")) { name = tex + "_" + r.name };
            mat.SetTexture("_BaseColorMap", t);
            mat.SetFloat("_Smoothness", smooth);
            // the Blender cube's UVs give each face only a slice of 0..1: project the texture in world space instead
            mat.SetFloat("_UVBase", 5f);                        // triplanar
            mat.SetFloat("_TexWorldScale", tilePerMeter.x);
            mat.EnableKeyword("_MAPPING_TRIPLANAR");
            var path = "Assets/Room/Textures/" + mat.name + ".mat";
            AssetDatabase.DeleteAsset(path);
            AssetDatabase.CreateAsset(mat, path);
            r.sharedMaterial = mat;
        }
    }

    [MenuItem("Darkroom/Build Scene From Blender Export")]
    public static void Build()
    {
        var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(RoomAsset);
        if (prefab == null)
        {
            Debug.LogError("Darkroom: " + RoomAsset + " not imported (is com.unity.cloud.gltfast installed?)");
            return;
        }
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var room = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
        room.name = "Room";
        foreach (var l in room.GetComponentsInChildren<Light>(true)) l.gameObject.SetActive(false);
        foreach (var c in room.GetComponentsInChildren<Camera>(true)) c.gameObject.SetActive(false);

        ApplySurface(room, "R02_floor", "floor_checker", new Vector2(1f / 1.2f, 1f / 1.2f), 0.45f);
        ApplySurface(room, "R01_wall", "wall_paint", new Vector2(1f / 2.7f, 1f / 2.7f), 0.1f);   // one tile = room height: no stain band cut off under the ceiling
        ApplySurface(room, "R03_ceiling", "ceiling_stain", new Vector2(0.25f, 0.25f), 0.05f);
        foreach (var r in room.GetComponentsInChildren<Renderer>(true))
            if (r.name.StartsWith("R08_bulb") && !r.name.StartsWith("R08_bulb_"))
                r.enabled = false;   // the glowing bulb mesh is hidden while the bulb is off (act 1)

        BuildRigs(new GameObject("Lights").transform);
        BuildVolume();

        var camGo = new GameObject("PlayerCamera");
        camGo.tag = "MainCamera";
        camGo.transform.position = B(0.0f, -1.6f, 1.6f);
        camGo.transform.rotation = Quaternion.LookRotation(B(0.6f, 3.0f, 1.0f) - camGo.transform.position);
        var cam = camGo.AddComponent<Camera>();
        cam.fieldOfView = 60f;
        cam.nearClipPlane = 0.03f;
        camGo.AddComponent<HDAdditionalCameraData>();
        camGo.AddComponent<AudioListener>();

        EditorSceneManager.SaveScene(scene, ScenePath);
        Debug.Log("Darkroom: scene built at " + ScenePath);
    }

    // switch the active act rig, e.g. SetAct("Act3b_Bulb")
    public static void SetAct(string act)
    {
        var root = GameObject.Find("Lights");
        foreach (Transform t in root.transform) t.gameObject.SetActive(t.name == act);
        // act 4: the steel door stands ajar (Blender rig: 25 deg into the room; X is mirrored in Unity)
        var leaf = GameObject.Find("R04_door_leaf");
        if (leaf != null) leaf.transform.localRotation = Quaternion.Euler(0f, act == "Act4_Dawn" ? 25f : 0f, 0f);
        var seal = GameObject.Find("R04_door_seal");
        if (seal != null) seal.SetActive(act != "Act4_Dawn");
    }
}
