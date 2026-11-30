// Fixes from the human-style playtest of 2026-11-24 (docs/작업노트/직접플레이_점검_2026-11-24.md) that change the scene.
// Menu Darkroom > Apply 2026-11-24 Fixes (2). Idempotent.
//  H1  the safe (act 4's goal) sat on its crate in the south-west corner behind the large-format camera: from every
//      spot a body can walk to it was hidden, and the crosshair kept landing on the camera (routes A and B could not
//      be finished). Crate, safe and the negatives inside move to the open east wall under the window, front to the
//      room, next to the armchair and the candle that gives its number.
//  H3  small things whose click shape the crosshair kept missing get a slightly larger invisible click box.
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class ApplyFixes20261124b
{
    static readonly Vector3 OldPivot = new Vector3(1.45f, 0f, 2.72f);
    static readonly Vector3 NewPivot = new Vector3(-1.97f, 0f, 0.10f);
    static readonly Quaternion Turn = Quaternion.Euler(0f, -90f, 0f);   // front -z (north wall view) -> +x (into the room)

    [MenuItem("Darkroom/Apply 2026-11-24 Fixes (2)")]
    public static void Apply()
    {
        var room = GameObject.Find("Room");
        var hotRoot = GameObject.Find("Hotspots");
        if (room == null) { Debug.LogError("no Room"); return; }

        // ---- H1 safe
        var safe = Find(room, "P01_safe");
        if (safe != null && Vector3.Distance(Flat(safe.transform.position), OldPivot) < 0.3f)
        {
            foreach (var n in new[] { "F09_crate", "P01_safe", "NEG_three_frames" })
            {
                var t = Find(room, n);
                if (t == null) { Debug.LogWarning("missing " + n); continue; }
                t.transform.position = NewPivot + Turn * (t.transform.position - OldPivot);
                t.transform.rotation = Turn * t.transform.rotation;
            }
            foreach (var n in new[] { "HOT_P01_safe", "HOT_NEG_three_frames" })
            {
                var h = GameObject.Find(n);
                if (h == null) continue;
                h.transform.position = NewPivot + Turn * (h.transform.position - OldPivot);
                var hs = h.GetComponent<Hotspot>();
                if (hs != null)
                {
                    hs.inspectPosition = NewPivot + Turn * (hs.inspectPosition - OldPivot);
                    hs.inspectLookAt = NewPivot + Turn * (hs.inspectLookAt - OldPivot);
                    EditorUtility.SetDirty(hs);
                }
            }
            Debug.Log("ApplyFixes20261124b: safe moved to the east wall");
        }
        // hotspot bounds follow the meshes (used by checks, accents and the audit)
        foreach (var n in new[] { "P01_safe", "NEG_three_frames" }) RefreshBounds(hotRoot, room, n);

        // ---- H3 easier clicks on small things: an invisible box collider around each, a little larger than the mesh
        foreach (var (id, pad) in new[] { ("P04_key_2", 0.03f), ("P21_candle", 0.035f), ("P05_lighter", 0.02f), ("F05_enlarger", 0.0f) })
            AddClickBox(room, hotRoot, id, pad);

        EditorSceneManager.MarkSceneDirty(room.scene);
        EditorSceneManager.SaveScene(room.scene);
        Debug.Log("ApplyFixes20261124b: done");
    }

    static void RefreshBounds(GameObject hotRoot, GameObject room, string id)
    {
        var h = hotRoot != null ? hotRoot.GetComponentsInChildren<Hotspot>(true).FirstOrDefault(x => x.id == id) : null;
        var t = Find(room, id);
        if (h == null || t == null) return;
        var rs = t.GetComponentsInChildren<Renderer>(true);
        if (rs.Length == 0) return;
        var b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds);
        h.bounds = b;
        EditorUtility.SetDirty(h);
    }

    // a BoxCollider on the Hotspot layer with a HotspotPart pointing to the object's Hotspot. For the enlarger
    // (pad 0) the box only covers the head and column, where the crosshair passed between the column bars.
    static void AddClickBox(GameObject room, GameObject hotRoot, string id, float pad)
    {
        var h = hotRoot != null ? hotRoot.GetComponentsInChildren<Hotspot>(true).FirstOrDefault(x => x.id == id) : null;
        var t = Find(room, id);
        if (h == null || t == null) { Debug.LogWarning("click box: missing " + id); return; }
        var old = t.transform.Find("click_box");
        if (old != null) Object.DestroyImmediate(old.gameObject);
        var rs = t.GetComponentsInChildren<Renderer>(true);
        if (rs.Length == 0) return;
        var b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds);
        if (id == "F05_enlarger") b = new Bounds(b.center + Vector3.up * b.extents.y * 0.25f, new Vector3(b.size.x * 0.7f, b.size.y * 0.55f, b.size.z * 0.7f));
        var go = new GameObject("click_box");
        go.transform.SetParent(t.transform, false);
        go.transform.position = b.center;
        go.transform.rotation = Quaternion.identity;
        var ls = t.transform.lossyScale;
        var bc = go.AddComponent<BoxCollider>();
        bc.size = new Vector3((b.size.x + pad * 2) / ls.x, (b.size.y + pad * 2) / ls.y, (b.size.z + pad * 2) / ls.z);
        // the parent may be rotated: undo it so the box stays axis aligned with the world bounds
        go.transform.rotation = Quaternion.identity;
        bc.size = new Vector3((b.size.x + pad * 2) / Mathf.Abs(ls.x), (b.size.y + pad * 2) / Mathf.Abs(ls.y), (b.size.z + pad * 2) / Mathf.Abs(ls.z));
        int hot = LayerMask.NameToLayer("Hotspot");
        if (hot >= 0) go.layer = hot;
        var part = go.AddComponent<HotspotPart>();
        part.owner = h;
    }

    static Vector3 Flat(Vector3 v) => new Vector3(v.x, 0, v.z);

    static GameObject Find(GameObject root, string name)
    {
        foreach (var t in root.GetComponentsInChildren<Transform>(true)) if (t.name == name) return t.gameObject;
        return null;
    }
}
