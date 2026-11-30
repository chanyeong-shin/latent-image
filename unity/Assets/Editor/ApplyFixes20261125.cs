// 2026-11-25 fix list from the 3rd/4th blind agent runs (docs/작업노트/이어하기_2026-11-24.md, 1순위), scene side.
// Menu Darkroom > Apply 2026-11-25 Fixes. Idempotent.
//   - the chemical stock jug (C04) stood on the floor past the sink's end, unseen: it goes up onto the sink's
//     south wing board next to the measuring cylinder, at working height, its hotspot with it
//   - the 'in use' lamp over the door: a larger invisible click box (it was hard to hit, high and small)
//   - the green keypad LED by the door pulled the eye away from the lamp: dimmer
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class ApplyFixes20261125
{
    [MenuItem("Darkroom/Apply 2026-11-25 Fixes")]
    public static void Apply()
    {
        var room = GameObject.Find("Room");
        var hotRoot = GameObject.Find("Hotspots");
        if (room == null || hotRoot == null) { Debug.LogError("ApplyFixes20261125: open Darkroom.unity"); return; }

        // C04 onto the south wing board, beside the measuring cylinder it is used with. (The first try, the north
        // board, stood it inside the wash tray and hid that tray from clicks: audit A 2026-11-25.) The water bottle
        // moves to the board's far corner to make room. Facing the sink this board is on the left.
        MoveTo(room.transform, hotRoot, "C03_water_bottle", new Vector3(2.13f, 0.902f, 0.955f));
        MoveTo(room.transform, hotRoot, "C04_chem_jug", new Vector3(2.13f, 0.902f, 0.79f));

        // the lamp's click box
        var lamp = room.transform.Find("F15_in_use_lamp");
        var lh = hotRoot.GetComponentsInChildren<Hotspot>(true).FirstOrDefault(x => x.id == "F15_in_use_lamp");
        if (lamp != null && lh != null)
        {
            var old = lamp.Find("click_box");
            if (old != null) Object.DestroyImmediate(old.gameObject);
            var b = Bounds(lamp);
            var go = new GameObject("click_box");
            go.transform.SetParent(lamp, false);
            go.transform.position = b.center;
            go.transform.rotation = Quaternion.identity;
            var ls = lamp.lossyScale;
            var bc = go.AddComponent<BoxCollider>();
            const float pad = 0.09f;
            bc.size = new Vector3((b.size.x + pad * 2) / Mathf.Abs(ls.x), (b.size.y + pad * 2) / Mathf.Abs(ls.y), (b.size.z + pad) / Mathf.Abs(ls.z));
            int hot = LayerMask.NameToLayer("Hotspot");
            if (hot >= 0) go.layer = hot;
            go.AddComponent<HotspotPart>().owner = lh;
        }

        // the keypad LED
        var kp = GameObject.Find("Lights")?.transform.Find("Act0_Darkness/Keypad")?.GetComponent<Light>();
        if (kp != null) { Undo.RecordObject(kp, "keypad"); kp.intensity = 1.0f; kp.range = 0.3f; }

        EditorSceneManager.MarkSceneDirty(room.scene);
        EditorSceneManager.SaveScene(room.scene);
        Debug.Log("ApplyFixes20261125: done");
    }

    static void MoveTo(Transform room, GameObject hotRoot, string id, Vector3 target)
    {
        var t = room.Find(id);
        if (t == null) { Debug.LogWarning("ApplyFixes20261125: no " + id); return; }
        var b = Bounds(t);
        var delta = target - new Vector3(b.center.x, b.min.y, b.center.z);   // target is the bottom centre
        if (delta.sqrMagnitude < 1e-6f) return;
        Undo.RecordObject(t, id);
        t.position += delta;
        var h = hotRoot.GetComponentsInChildren<Hotspot>(true).FirstOrDefault(x => x.id == id);
        if (h == null) return;
        Undo.RecordObject(h, id);
        var hb = h.bounds; hb.center += delta; h.bounds = hb;
        h.inspectPosition += delta; h.inspectLookAt += delta;
        if (h.transform != t && !h.transform.IsChildOf(t)) h.transform.position += delta;
        EditorUtility.SetDirty(h);
    }

    static Bounds Bounds(Transform t)
    {
        var rs = t.GetComponentsInChildren<Renderer>(true);
        var b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds);
        return b;
    }
}
