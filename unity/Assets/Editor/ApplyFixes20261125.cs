// 2026-11-25 fix list from the 3rd/4th blind agent runs (이어하기_2026-11-24.md, 1순위), scene side.
// Menu Darkroom > Apply 2026-11-25 Fixes. Idempotent.
//   - the chemical stock jug (C04) stood on the floor past the sink's end, unseen: it goes up onto the sink's
//     north wing board, at working height, its hotspot with it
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

        // C04 onto the north wing board (top y 0.90, x 1.60..2.22, z -1.00..-0.50), clear of the timer at x > 2.07
        var jug = room.transform.Find("C04_chem_jug");
        if (jug != null)
        {
            var b = Bounds(jug);
            var target = new Vector3(1.82f, 0.902f, -0.84f);                 // bottom centre on the board
            var delta = target - new Vector3(b.center.x, b.min.y, b.center.z);
            if (delta.sqrMagnitude > 1e-6f)
            {
                Undo.RecordObject(jug, "jug");
                jug.position += delta;
                var h = hotRoot.GetComponentsInChildren<Hotspot>(true).FirstOrDefault(x => x.id == "C04_chem_jug");
                if (h != null)
                {
                    Undo.RecordObject(h, "jug");
                    var hb = h.bounds; hb.center += delta; h.bounds = hb;
                    h.inspectPosition += delta; h.inspectLookAt += delta;
                    if (h.transform != jug && !h.transform.IsChildOf(jug)) h.transform.position += delta;
                    EditorUtility.SetDirty(h);
                }
            }
        }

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

    static Bounds Bounds(Transform t)
    {
        var rs = t.GetComponentsInChildren<Renderer>(true);
        var b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds);
        return b;
    }
}
