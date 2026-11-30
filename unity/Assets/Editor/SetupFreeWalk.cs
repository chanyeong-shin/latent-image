// Free walk + click-to-inspect setup for the Darkroom scene (2026-11-22, user choice).
// Reads Assets/Room/nav_data.json (written by assets/props/navigation.py in Blender) and:
//  - adds box colliders for walls, door and floor-standing furniture (so the player cannot walk through them)
//  - adds a trigger box + Hotspot component (framed inspect view) to each clickable object
//  - replaces the static PlayerCamera with a walking Player (CharacterController + PlayerWalker + InspectController)
//  - reads Assets/Room/puzzles.json: Pickable items (carried in front of the camera) and UseTargets (where they are
//    used), creating the puzzle objects the room did not have (second key, cut film pieces)
//  - CheckWalkable(): top-down map of where the player can stand, and whether every hotspot can be clicked from there
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.HighDefinition;

public static class SetupFreeWalk
{
    const string DataPath = "Assets/Room/nav_data.json";
    const float Radius = 0.22f, Height = 1.7f, Eye = 1.6f, Reach = 2.2f;
    const int HotLayer = 8;   // "Hotspot": click rays only; the walking body ignores it (box colliders do that job)

    [System.Serializable] public class Spawn { public string id, label, acts; public float[] pos, look; }
    [System.Serializable] public class Hot { public string id, label; public float[] cam, look, size; public float fov, yaw_limit, pitch_limit; }
    [System.Serializable] public class Data { public float eye_height; public Spawn[] spawn; public Hot[] hotspots; }

    static Vector3 V(float[] a) => new Vector3(a[0], a[1], a[2]);

    const string PuzzlePath = "Assets/Room/puzzles.json";

    [System.Serializable] public class PItem { public string id, label, move_to, copy_of, create, comment, needs; public bool hidden; public float[] pos; }
    [System.Serializable] public class PTarget { public string id, label; public UseTarget.Use[] uses; }
    [System.Serializable] public class PuzzleData { public PItem[] items; public PTarget[] targets; }

    // top-most objects under the room whose name matches the id (the door handle is a child of the door leaf)
    static List<Transform> TopMatches(GameObject room, string id) =>
        room.GetComponentsInChildren<Transform>(true)
            .Where(t => Matches(t.name, id) && (t.parent == null || !Matches(t.parent.name, id))).ToList();

    // move a group so the bottom centre of its bounds sits at p
    static void PutBottomAt(List<Transform> objs, Vector3 p)
    {
        var b = BoundsOf(objs);
        if (b == null) return;
        var d = p - new Vector3(b.Value.center.x, b.Value.min.y, b.Value.center.z);
        foreach (var t in objs) t.position += d;
    }

    // the Hotspot for this id: the inspect one from nav_data if there is one, else a new pick/use-only one
    static Hotspot EnsureHotspot(Transform hotRoot, Dictionary<string, Hotspot> byId, string id, string label, List<Transform> objs)
    {
        if (!byId.TryGetValue(id, out var hs))
        {
            var b = BoundsOf(objs).Value;
            var go = new GameObject("HOT_" + id);
            go.transform.SetParent(hotRoot, false);
            go.transform.position = b.center;
            hs = go.AddComponent<Hotspot>();
            hs.id = id; hs.label = label; hs.bounds = b; hs.hasInspect = false;
            byId[id] = hs;
        }
        foreach (var o in objs)
            foreach (var mf in o.GetComponentsInChildren<MeshFilter>(true))
            {
                var part = mf.GetComponent<HotspotPart>();
                if (part != null) { part.owner = hs; continue; }    // an item sitting on a bigger hotspot: the item wins
                var mc = mf.gameObject.AddComponent<MeshCollider>();
                mc.sharedMesh = mf.sharedMesh;
                mf.gameObject.layer = HotLayer;
                mf.gameObject.AddComponent<HotspotPart>().owner = hs;
            }
        // string-thin things (drying line) cannot be hit by the centre dot: add an invisible 6 cm thick click box
        var tb = BoundsOf(objs);
        if (tb != null && Mathf.Min(tb.Value.size.x, tb.Value.size.z) < 0.02f && hs.transform.Find("ClickBox") == null)
        {
            var box = new GameObject("ClickBox");
            box.transform.SetParent(hs.transform, false);
            // only around the lowest middle of the sagging string (where a print gets hung), so it hides nothing
            var sz = tb.Value.size;
            box.transform.position = new Vector3(tb.Value.center.x, tb.Value.min.y + 0.03f, tb.Value.center.z);
            box.layer = HotLayer;
            box.AddComponent<BoxCollider>().size = new Vector3(sz.x > sz.z ? 1.6f : 0.06f, 0.1f, sz.x > sz.z ? 0.06f : 1.6f);
            box.AddComponent<HotspotPart>().owner = hs;
        }
        return hs;
    }

    static Material LitMat(string name, Color c, float smooth, Texture2D tex = null, bool emissive = false)
    {
        var m = new Material(Shader.Find("HDRP/Lit")) { name = name };
        m.SetColor("_BaseColor", c);
        m.SetFloat("_Smoothness", smooth);
        if (tex != null) m.SetTexture("_BaseColorMap", tex);
        if (emissive && tex != null)
        {
            m.EnableKeyword("_EMISSIVE_COLOR_MAP");
            m.SetTexture("_EmissiveColorMap", tex);
            m.SetColor("_EmissiveColor", Color.white * 2f);
        }
        var path = "Assets/Room/Textures/" + name + ".mat";
        AssetDatabase.DeleteAsset(path);
        AssetDatabase.CreateAsset(m, path);
        return m;
    }

    // stand-in: folding cutter knife for 1막 A (Blender model to come, docs/기획/구현_보충안.md)
    static void CreateKnife(Transform room, string id)
    {
        var root = new GameObject(id).transform;
        root.SetParent(room, false);
        var body = GameObject.CreatePrimitive(PrimitiveType.Cube);
        Object.DestroyImmediate(body.GetComponent<Collider>());
        body.name = id + "_handle";
        body.transform.SetParent(root, false);
        body.transform.localScale = new Vector3(0.018f, 0.012f, 0.13f);
        body.GetComponent<Renderer>().sharedMaterial = LitMat("knife_handle", new Color(0.55f, 0.42f, 0.08f), 0.4f);
        var blade = GameObject.CreatePrimitive(PrimitiveType.Cube);
        Object.DestroyImmediate(blade.GetComponent<Collider>());
        blade.name = id + "_blade";
        blade.transform.SetParent(root, false);
        blade.transform.localScale = new Vector3(0.012f, 0.002f, 0.05f);
        blade.transform.localPosition = new Vector3(0f, 0f, 0.088f);
        blade.GetComponent<Renderer>().sharedMaterial = LitMat("knife_blade", new Color(0.75f, 0.76f, 0.78f), 0.85f);
        root.localRotation = Quaternion.Euler(0f, 25f, 0f);
    }

    // a photo card (print in the tray, wall projection)
    static GameObject CreateCard(Transform room, string id, string texRes, float w, float h, bool lying)
    {
        var tex = Resources.Load<Texture2D>(texRes);
        var go = GameObject.CreatePrimitive(PrimitiveType.Quad);
        Object.DestroyImmediate(go.GetComponent<Collider>());
        go.name = id;
        go.transform.SetParent(room, false);
        go.transform.localScale = new Vector3(w, h, 1f);
        if (lying) go.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
        go.GetComponent<Renderer>().sharedMaterial = LitMat(id.ToLower(), Color.white, 0.3f, tex, !lying);
        return go;
    }

    // under the cloth (act 4): a scratched old mirror in a dark frame, same place and size as the covered one
    static void CreateBareMirror(GameObject room)
    {
        var cov = room.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == "F16_covered_mirror");
        if (cov == null) return;
        var b = BoundsOf(new[] { cov }).Value;
        var root = new GameObject("MIRROR_bare").transform;
        root.SetParent(room.transform, false);
        bool onX = b.size.x < b.size.z;                 // hangs on an east/west wall
        float sign = onX ? -Mathf.Sign(b.center.x) : -Mathf.Sign(b.center.z);
        var frame = GameObject.CreatePrimitive(PrimitiveType.Cube);
        Object.DestroyImmediate(frame.GetComponent<Collider>());
        frame.name = "MIRROR_frame"; frame.transform.SetParent(root, false);
        frame.transform.position = b.center;
        frame.transform.localScale = onX ? new Vector3(0.03f, b.size.y, b.size.z) : new Vector3(b.size.x, b.size.y, 0.03f);
        frame.GetComponent<Renderer>().sharedMaterial = LitMat("mirror_frame", new Color(0.18f, 0.13f, 0.09f), 0.35f);
        var glass = GameObject.CreatePrimitive(PrimitiveType.Cube);
        Object.DestroyImmediate(glass.GetComponent<Collider>());
        glass.name = "MIRROR_glass"; glass.transform.SetParent(root, false);
        var off = onX ? new Vector3(sign * 0.017f, 0, 0) : new Vector3(0, 0, sign * 0.017f);
        glass.transform.position = b.center + off;
        glass.transform.localScale = onX ? new Vector3(0.004f, b.size.y * 0.86f, b.size.z * 0.86f) : new Vector3(b.size.x * 0.86f, b.size.y * 0.86f, 0.004f);
        // old silvered glass, scratched and fogged: half matte so it reads as a mirror without a reflection probe
        var m = LitMat("mirror_glass", Color.white, 0.8f, Resources.Load<Texture2D>("Story/mirror_scratched"));
        m.SetFloat("_Metallic", 0.2f);
        glass.GetComponent<Renderer>().sharedMaterial = m;
    }

    // outside the steel door: a short landing and the stairs up to the father's floor (blockout, act 4 / endings).
    // Before this the open door showed empty blue space (2026-11-23 audit).
    static void CreateOutside(Transform room)
    {
        var root = new GameObject("OUTSIDE_stairs").transform;
        root.SetParent(room, false);
        var wall = LitMat("outside_wall", new Color(0.32f, 0.33f, 0.31f), 0.15f);
        var floor = LitMat("outside_floor", new Color(0.22f, 0.21f, 0.2f), 0.25f);
        void Box(string n, Vector3 c, Vector3 s, Material mat)
        {
            var g = GameObject.CreatePrimitive(PrimitiveType.Cube);
            Object.DestroyImmediate(g.GetComponent<Collider>());
            g.name = n; g.transform.SetParent(root, false);
            g.transform.position = c; g.transform.localScale = s;
            g.GetComponent<Renderer>().sharedMaterial = mat;
        }
        // landing in front of the door (door opening x -1.08..-0.13 at z -3.0..-3.15)
        Box("landing", new Vector3(-0.6f, -0.05f, -3.75f), new Vector3(1.6f, 0.1f, 1.2f), floor);
        Box("wall_far", new Vector3(-0.6f, 1.6f, -4.4f), new Vector3(1.8f, 3.4f, 0.1f), wall);
        Box("wall_left", new Vector3(-1.45f, 1.6f, -3.75f), new Vector3(0.1f, 3.4f, 1.4f), wall);
        Box("ceiling", new Vector3(-0.6f, 2.75f, -3.75f), new Vector3(1.8f, 0.1f, 1.4f), wall);
        // stairs going up to the right (towards +x), behind the right wall edge
        // step i: 27 cm deep, its top at 18 cm x (i+1)
        for (int i = 0; i < 9; i++)
            Box("step_" + i, new Vector3(0.05f + i * 0.27f, 0.09f * (i + 1), -3.75f), new Vector3(0.27f, 0.18f * (i + 1), 1.0f), floor);
        // stairwell: side walls and a sloping ceiling so it reads as stairs going up to the father's floor
        Box("stair_wall_n", new Vector3(1.2f, 2.2f, -4.3f), new Vector3(2.6f, 4.4f, 0.1f), wall);
        Box("stair_wall_s", new Vector3(1.25f, 2.2f, -3.2f), new Vector3(2.5f, 4.4f, 0.1f), wall);
        Box("stair_end", new Vector3(2.5f, 2.2f, -3.75f), new Vector3(0.1f, 4.4f, 1.2f), wall);
        var ceil = GameObject.CreatePrimitive(PrimitiveType.Cube);
        Object.DestroyImmediate(ceil.GetComponent<Collider>());
        ceil.name = "stair_ceiling"; ceil.transform.SetParent(root, false);
        ceil.transform.position = new Vector3(1.2f, 3.6f, -3.75f);
        ceil.transform.rotation = Quaternion.Euler(0f, 0f, 33.7f);
        ceil.transform.localScale = new Vector3(3.0f, 0.1f, 1.2f);
        ceil.GetComponent<Renderer>().sharedMaterial = wall;
        // a weak bulb halfway up the stairs (night; act 4 swaps the window light to dawn)
        var bg = new GameObject("stair_bulb");
        bg.transform.SetParent(root, false);
        bg.transform.position = new Vector3(1.3f, 2.9f, -3.75f);
        var bl = bg.AddComponent<Light>();
        bg.AddComponent<HDAdditionalLightData>();
        bl.type = LightType.Point; bl.color = new Color(1f, 0.74f, 0.45f); bl.range = 5f; bl.intensity = 450f;
        // cold dawn from a small window high on the far wall
        var lg = new GameObject("dawn_window_light");
        lg.transform.SetParent(root, false);
        lg.transform.position = new Vector3(-0.6f, 2.3f, -4.2f);
        var l = lg.AddComponent<Light>();
        lg.AddComponent<HDAdditionalLightData>();
        l.type = LightType.Point; l.color = new Color(0.42f, 0.66f, 0.72f); l.range = 4f; l.intensity = 120f;
        lg.SetActive(true);
    }

    // the uncut 3-frame negative strip from the safe
    static void CreateNegativeStrip(Transform room, string id)
    {
        var root = new GameObject(id).transform;
        root.SetParent(room, false);
        var baseQ = GameObject.CreatePrimitive(PrimitiveType.Cube);
        Object.DestroyImmediate(baseQ.GetComponent<Collider>());
        baseQ.name = id + "_base";
        baseQ.transform.SetParent(root, false);
        baseQ.transform.localScale = new Vector3(0.13f, 0.001f, 0.035f);
        baseQ.GetComponent<Renderer>().sharedMaterial = LitMat("negative_base", new Color(0.6f, 0.35f, 0.18f), 0.8f);
        for (int i = 0; i < 3; i++)
        {
            var q = GameObject.CreatePrimitive(PrimitiveType.Quad);
            Object.DestroyImmediate(q.GetComponent<Collider>());
            q.name = id + "_frame" + (i + 1);
            q.transform.SetParent(root, false);
            q.transform.localScale = new Vector3(0.036f, 0.024f, 1f);
            q.transform.localPosition = new Vector3(-0.04f + i * 0.04f, 0.0007f, 0f);
            q.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
            q.GetComponent<Renderer>().sharedMaterial = LitMat("negative_frame" + (i + 1), Color.white, 0.8f,
                Resources.Load<Texture2D>($"Story/frame{i + 1}_negative"));
        }
    }

    // cut negative strips lying by the negative file (3rd act): three short dark film pieces
    static void CreateFilmPieces(Transform room, string id)
    {
        var root = new GameObject(id).transform;
        root.SetParent(room, false);
        var mat = new Material(Shader.Find("HDRP/Lit"));
        mat.SetColor("_BaseColor", new Color(0.18f, 0.12f, 0.07f, 1f));   // orange-brown negative base
        mat.SetFloat("_Smoothness", 0.85f);
        var rng = new System.Random(7);
        for (int i = 0; i < 3; i++)
        {
            var q = GameObject.CreatePrimitive(PrimitiveType.Cube);
            Object.DestroyImmediate(q.GetComponent<Collider>());
            q.name = id + "_" + i;
            q.transform.SetParent(root, false);
            q.transform.localScale = new Vector3(0.035f, 0.001f, 0.07f + 0.04f * (float)rng.NextDouble());
            q.transform.localPosition = new Vector3(i * 0.045f, 0.0006f + i * 0.0012f, (float)rng.NextDouble() * 0.03f);
            q.transform.localRotation = Quaternion.Euler(0f, -15f + 30f * (float)rng.NextDouble(), 0f);
            q.GetComponent<Renderer>().sharedMaterial = mat;
        }
        AssetDatabase.DeleteAsset("Assets/Room/Textures/film_pieces.mat");
        AssetDatabase.CreateAsset(mat, "Assets/Room/Textures/film_pieces.mat");
    }

    static bool Matches(string name, string prefix) =>
        name == prefix || name.StartsWith(prefix + ".") || name.StartsWith(prefix + "_");

    static Bounds? BoundsOf(IEnumerable<Transform> ts)
    {
        Bounds? b = null;
        foreach (var t in ts)
            foreach (var r in t.GetComponentsInChildren<Renderer>(true))
            {
                if (b == null) b = r.bounds;
                else { var x = b.Value; x.Encapsulate(r.bounds); b = x; }
            }
        return b;
    }

    static GameObject Box(Transform parent, string name, Bounds b, bool trigger)
    {
        var go = new GameObject(name);
        go.transform.SetParent(parent, false);
        go.transform.position = b.center;
        var c = go.AddComponent<BoxCollider>();
        c.size = Vector3.Max(b.size, Vector3.one * 0.06f);
        c.isTrigger = trigger;
        return go;
    }

    [MenuItem("Darkroom/Setup Free Walk + Inspect")]
    public static void Setup()
    {
        var room = GameObject.Find("Room");
        if (room == null) { Debug.LogError("FreeWalk: open Assets/Scenes/Darkroom.unity first"); return; }
        var data = JsonUtility.FromJson<Data>(File.ReadAllText(DataPath));

        foreach (var n in new[] { "NavColliders", "Hotspots", "Player", "PlayerCamera" })
        {
            var old = GameObject.Find(n);
            if (old != null) Object.DestroyImmediate(old);
        }

        // clean a previous run
        foreach (var p in room.GetComponentsInChildren<HotspotPart>(true))
        {
            Object.DestroyImmediate(p.GetComponent<MeshCollider>());
            p.gameObject.layer = 0;
            Object.DestroyImmediate(p);
        }
        Physics.IgnoreLayerCollision(HotLayer, 0, true);

        // --- solid colliders: walls, door, floor, furniture standing on the floor ---
        var solid = new GameObject("NavColliders").transform;
        int nSolid = 0;
        foreach (Transform t in room.transform)
        {
            var b = BoundsOf(new[] { t });
            if (b == null) continue;
            var n = t.name;
            bool wall = n.StartsWith("R01_wall") || n.StartsWith("R04_door") || n == "R02_floor";
            bool furniture = (n.StartsWith("F") || n.StartsWith("C01") || n.StartsWith("P01"))
                             && b.Value.min.y < 0.5f && b.Value.size.y > 0.2f;
            if (!wall && !furniture) continue;
            var bb = b.Value;
            if (n == "R02_floor") bb = new Bounds(bb.center - Vector3.up * 0.1f, new Vector3(bb.size.x, 0.2f, bb.size.z));
            var col = Box(solid, "COL_" + n, bb, false);
            // body boxes only stop the player; on Ignore Raycast so clicks see the real meshes
            // (a box around the door leaf would otherwise swallow the handle)
            col.layer = 2;
            nSolid++;
        }

        // --- hotspots: trigger box around the object + framed inspect view ---
        var hotRoot = new GameObject("Hotspots").transform;
        var missing = new List<string>();
        foreach (var h in data.hotspots)
        {
            // search the whole hierarchy (the door handle is a child of the door leaf), keep the top-most matches
            var objs = room.GetComponentsInChildren<Transform>(true)
                .Where(t => Matches(t.name, h.id) && (t.parent == null || !Matches(t.parent.name, h.id))).ToList();
            var b = BoundsOf(objs);
            if (b == null) { missing.Add(h.id); continue; }
            var go = new GameObject("HOT_" + h.id);
            go.transform.SetParent(hotRoot, false);
            go.transform.position = b.Value.center;
            var hs = go.AddComponent<Hotspot>();
            hs.id = h.id; hs.label = h.label; hs.bounds = b.Value;
            hs.inspectPosition = V(h.cam); hs.inspectLookAt = V(h.look);
            hs.inspectFov = h.fov; hs.yawLimit = h.yaw_limit; hs.pitchLimit = h.pitch_limit;
            foreach (var o in objs)
                foreach (var mf in o.GetComponentsInChildren<MeshFilter>(true))
                {
                    if (mf.GetComponent<HotspotPart>() != null) continue;
                    var mc = mf.gameObject.AddComponent<MeshCollider>();
                    mc.sharedMesh = mf.sharedMesh;
                    mf.gameObject.layer = HotLayer;
                    mf.gameObject.AddComponent<HotspotPart>().owner = hs;
                }
        }

        // 3판 (BuildDarkroomScene.Room3): the old carry-and-use puzzles, the bare mirror and the wall projection
        // belong to the 2판 story and are not built; Flow3 + Room3 drive the new props directly.
        if (!BuildDarkroomScene.Room3)
        {
        // --- carry-and-use puzzles (Assets/Room/puzzles.json) ---
        var pz = JsonUtility.FromJson<PuzzleData>(File.ReadAllText(PuzzlePath));
        foreach (var n in new[] { "P04_key_2", "FILM_cut_pieces", "TOOL_knife", "PRINT_surfacing", "NEG_three_frames", "PROJ_family", "MIRROR_bare", "OUTSIDE_stairs" })
            foreach (var t in room.GetComponentsInChildren<Transform>(true).Where(t => t != null && t.name == n).ToList())
                Object.DestroyImmediate(t.gameObject);
        var hotById = hotRoot.GetComponentsInChildren<Hotspot>().ToDictionary(h => h.id);
        foreach (var it in pz.items)
        {
            if (!string.IsNullOrEmpty(it.copy_of))
            {
                var src = TopMatches(room, it.copy_of).FirstOrDefault();
                if (src == null) { missing.Add(it.id); continue; }
                var copy = Object.Instantiate(src.gameObject, room.transform);
                copy.name = it.id;
            }
            else if (it.create == "film_pieces")
                CreateFilmPieces(room.transform, it.id);
            else if (it.create == "knife")
                CreateKnife(room.transform, it.id);
            else if (it.create == "print")
                CreateCard(room.transform, it.id, "Story/print_uncropped", 0.2f, 0.25f, true);
            else if (it.create == "negatives")
                CreateNegativeStrip(room.transform, it.id);
            var objs = TopMatches(room, it.id);
            if (objs.Count == 0) { missing.Add(it.id); continue; }
            if (it.pos != null && it.pos.Length == 3) PutBottomAt(objs, V(it.pos));
            else if (!string.IsNullOrEmpty(it.move_to))
            {
                var tb = BoundsOf(TopMatches(room, it.move_to));
                if (tb != null)
                {
                    // on the target's top surface a little off centre (its centre is often a knob or handle)
                    Physics.SyncTransforms();
                    var c = tb.Value.center + new Vector3(tb.Value.extents.x * 0.4f, 0f, 0f);
                    float y = tb.Value.max.y;
                    if (Physics.Raycast(new Vector3(c.x, tb.Value.max.y + 0.3f, c.z), Vector3.down, out var hit, 1f,
                                        1 << HotLayer, QueryTriggerInteraction.Ignore))
                        y = hit.point.y;
                    PutBottomAt(objs, new Vector3(c.x, y + 0.002f, c.z));
                }
            }
            var hs = EnsureHotspot(hotRoot, hotById, it.id, it.label, objs);
            var pk = hs.GetComponent<Pickable>();
            if (pk == null) pk = hs.gameObject.AddComponent<Pickable>();
            pk.id = it.id; pk.label = it.label; pk.startHidden = it.hidden;
            pk.parts = objs;
        }
        foreach (var tg in pz.targets)
        {
            var objs = TopMatches(room, tg.id);
            if (objs.Count == 0) { missing.Add(tg.id); continue; }
            var hs = EnsureHotspot(hotRoot, hotById, tg.id, tg.label, objs);
            var ut = hs.GetComponent<UseTarget>();
            if (ut == null) ut = hs.gameObject.AddComponent<UseTarget>();
            ut.id = tg.id; ut.label = tg.label; ut.parts = objs;
            ut.uses = tg.uses.ToList();
        }

        CreateBareMirror(room);
        }
        CreateOutside(room.transform);
        if (!BuildDarkroomScene.Room3)
        {

        // wall projection for choice 3 B (enlarger -> north wall): the old family photo
        var proj = CreateCard(room.transform, "PROJ_family", "Story/projection_family", 1.3f, 0.86f, false);
        proj.transform.position = new Vector3(1.35f, 1.75f, -2.985f);
        proj.transform.rotation = Quaternion.Euler(0f, 180f, 0f);

        }

        // --- player: walks from the middle of the room, facing the steel door ---
        var sp = data.spawn.First(s => s.id == "S06_centre");
        var feet = V(sp.pos); feet.y = 0f;
        var player = new GameObject("Player");
        player.layer = 2;   // Ignore Raycast: looking steeply down, click rays started inside the body and hit it
        player.transform.position = feet;
        var dir = V(sp.look) - V(sp.pos); dir.y = 0f;
        player.transform.rotation = Quaternion.LookRotation(dir);
        var cc = player.AddComponent<CharacterController>();
        cc.radius = Radius; cc.height = Height; cc.center = Vector3.up * Height / 2f;
        cc.stepOffset = 0.2f; cc.skinWidth = 0.02f;

        var camGo = new GameObject("PlayerCamera");
        camGo.tag = "MainCamera";
        camGo.transform.SetParent(player.transform, false);
        camGo.transform.localPosition = Vector3.up * Eye;
        var cam = camGo.AddComponent<Camera>();
        cam.fieldOfView = 60f;
        cam.nearClipPlane = 0.03f;
        camGo.AddComponent<HDAdditionalCameraData>();
        camGo.AddComponent<AudioListener>();

        var walker = player.AddComponent<PlayerWalker>();
        walker.head = camGo.transform;
        var insp = player.AddComponent<InspectController>();
        insp.walker = walker; insp.cam = cam; insp.reach = Reach;
        var flow = player.AddComponent<GameFlow>();
        flow.insp = insp; flow.walker = walker;
        var menu = player.AddComponent<GameMenu>();
        menu.flow = flow; menu.walker = walker; menu.insp = insp;

        EditorSceneManager.MarkSceneDirty(player.scene);
        EditorSceneManager.SaveScene(player.scene);
        Debug.Log($"FreeWalk: {nSolid} solid colliders, {data.hotspots.Length - missing.Count} hotspots, missing [{string.Join(",", missing)}]");
    }

    // Top-down check: green = player can stand, dark = blocked, red dots = hotspots that cannot be clicked
    // from any reachable spot. Writes Assets/Screenshots/nav_walkable.png and returns a text report.
    [MenuItem("Darkroom/Check Walkable")]
    public static string CheckWalkable()
    {
        var player = GameObject.Find("Player");
        var pcc = player.GetComponent<CharacterController>();
        pcc.enabled = false;   // the player's own capsule would block its spawn cell
        Physics.SyncTransforms();
        const float cell = 0.05f;
        float x0 = -2.25f, z0 = -3f;
        int nx = 90, nz = 120;
        var ok = new bool[nx, nz];
        for (int i = 0; i < nx; i++)
            for (int k = 0; k < nz; k++)
            {
                var p = new Vector3(x0 + (i + 0.5f) * cell, 0f, z0 + (k + 0.5f) * cell);
                ok[i, k] = !Physics.CheckCapsule(p + Vector3.up * (Radius + 0.21f), p + Vector3.up * (Height - Radius),
                                                 Radius, ~0, QueryTriggerInteraction.Ignore);
            }
        // flood fill from the spawn
        var reach = new bool[nx, nz];
        int si = Mathf.FloorToInt((player.transform.position.x - x0) / cell), sk = Mathf.FloorToInt((player.transform.position.z - z0) / cell);
        var q = new Queue<Vector2Int>();
        if (ok[si, sk]) { reach[si, sk] = true; q.Enqueue(new Vector2Int(si, sk)); }
        while (q.Count > 0)
        {
            var c = q.Dequeue();
            foreach (var d in new[] { Vector2Int.right, Vector2Int.left, Vector2Int.up, Vector2Int.down })
            {
                var n = c + d;
                if (n.x < 0 || n.y < 0 || n.x >= nx || n.y >= nz || reach[n.x, n.y] || !ok[n.x, n.y]) continue;
                reach[n.x, n.y] = true; q.Enqueue(n);
            }
        }
        // can each hotspot be clicked from some reachable spot (eye ray hits it first, within reach)?
        var report = new List<string>();
        var bad = new List<Hotspot>();
        var hots = Object.FindObjectsByType<Hotspot>(FindObjectsSortMode.None);
        foreach (var h in hots)
        {
            var bb = h.bounds;
            var targets = new List<Vector3> { bb.center };
            for (int c = 0; c < 8; c++)
                targets.Add(bb.center + Vector3.Scale(bb.extents * 0.6f, new Vector3((c & 1) * 2 - 1, (c >> 1 & 1) * 2 - 1, (c >> 2 & 1) * 2 - 1)));
            bool found = false;
            for (int i = 0; i < nx && !found; i += 2)
                for (int k = 0; k < nz && !found; k += 2)
                {
                    if (!reach[i, k]) continue;
                    var eye = new Vector3(x0 + (i + 0.5f) * cell, Eye, z0 + (k + 0.5f) * cell);
                    foreach (var target in targets)
                    {
                        var dirv = target - eye;
                        if (dirv.magnitude > Reach - 0.05f || dirv.magnitude < 0.05f) continue;
                        if (InspectController.Aim(new Ray(eye, dirv.normalized), Reach) == h) { found = true; break; }
                    }
                }
            if (!found) { bad.Add(h); report.Add(h.id); }
        }
        // inspect cameras must not sit inside another object's mesh (the safe's first view was between tripod legs)
        var buried = new List<string>();
        foreach (var h in hots)
            foreach (var c in Physics.OverlapSphere(h.inspectPosition, 0.05f, 1 << HotLayer, QueryTriggerInteraction.Ignore))
            {
                var part = c.GetComponent<HotspotPart>();
                if (part != null && part.owner != h) { buried.Add(h.id + " in " + part.owner.id); break; }
            }
        report.Add("inspect camera inside a mesh: [" + string.Join(", ", buried) + "]");
        // image
        int s = 4;
        var tex = new Texture2D(nx * s, nz * s);
        for (int i = 0; i < nx; i++)
            for (int k = 0; k < nz; k++)
            {
                var c = reach[i, k] ? new Color(0.35f, 0.75f, 0.4f) : ok[i, k] ? new Color(0.6f, 0.6f, 0.2f) : new Color(0.15f, 0.15f, 0.17f);
                for (int a = 0; a < s; a++) for (int b = 0; b < s; b++)
                        tex.SetPixel((nx - 1 - i) * s + a, (nz - 1 - k) * s + b, c);   // view from above, north (door) up
            }
        foreach (var h in hots)
        {
            var p = h.bounds.center;
            int px = (nx - 1 - Mathf.FloorToInt((p.x - x0) / cell)) * s, pz = (nz - 1 - Mathf.FloorToInt((p.z - z0) / cell)) * s;
            var c = bad.Contains(h) ? Color.red : new Color(1f, 0.4f, 0.75f);
            for (int a = -4; a <= 4; a++) for (int b = -4; b <= 4; b++)
                    if (a * a + b * b <= 16) tex.SetPixel(px + a, pz + b, c);
        }
        tex.Apply();
        pcc.enabled = true;
        Directory.CreateDirectory("Assets/Screenshots");
        File.WriteAllBytes("Assets/Screenshots/nav_walkable.png", tex.EncodeToPNG());
        int reachable = 0, free = 0;
        foreach (var v in reach) if (v) reachable++;
        foreach (var v in ok) if (v) free++;
        var msg = $"walkable cells {free}, reachable from spawn {reachable} ({reachable * cell * cell:F1} m2); hotspots {hots.Length}, not clickable: [{string.Join(", ", report.Where(r => !r.StartsWith("inspect")))}]; {report.Last()}";
        Debug.Log("FreeWalk check: " + msg);
        return msg;
    }
}
