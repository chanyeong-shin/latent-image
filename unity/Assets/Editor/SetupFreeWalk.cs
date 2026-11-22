// Free walk + click-to-inspect setup for the Darkroom scene (2026-11-22, user choice).
// Reads Assets/Room/nav_data.json (written by props/navigation.py in Blender) and:
//  - adds box colliders for walls, door and floor-standing furniture (so the player cannot walk through them)
//  - adds a trigger box + Hotspot component (framed inspect view) to each clickable object
//  - replaces the static PlayerCamera with a walking Player (CharacterController + PlayerWalker + InspectController)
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

        // --- player: walks from the middle of the room, facing the steel door ---
        var sp = data.spawn.First(s => s.id == "S06_centre");
        var feet = V(sp.pos); feet.y = 0f;
        var player = new GameObject("Player");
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
