// Overnight audit fixes of 2026-11-24 that change the scene (menu Darkroom > Apply 2026-11-24 Fixes, idempotent).
// Models were made and checked first (assets/models/props/R04_door_handle_lever_preview.png, assets/models/room/stairwell_preview*.png):
//  - steel door: a real lever handle with its pivot on the spindle (the old handle was a bare cylinder whose pivot sat on
//    the door hinge, so "turning" swung it around the hinge). The old mesh stays for clicks, hidden.
//  - intro stairwell: concrete steps with nosings, two-tone painted walls, handrail, caged bulb, high window
//    (was grey boxes that did not read as stairs).
//  - 'in use' lamp: the words 사용 중 on its face, lit only when the lamp is on (GameFlow.SetLamp).
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.HighDefinition;

public static class ApplyFixes20261124
{
    [MenuItem("Darkroom/Apply 2026-11-24 Fixes")]
    public static void Apply()
    {
        var room = GameObject.Find("Room");
        if (room == null) { Debug.LogError("no Room"); return; }

        // --- lever handle
        var leaf = Find(room, "R04_door_leaf");
        var oldHandle = Find(room, "R04_door_handle");
        if (leaf != null && oldHandle != null)
        {
            Remove(leaf, "R04_handle_lever");
            var lever = Instantiate("Assets/Room/Models/R04_door_handle_lever.glb", leaf, "R04_handle_lever");
            var hb = oldHandle.GetComponent<Renderer>().bounds;
            // spindle near the latch edge, lever pointing toward the hinge; plate flat on the door face (z -2.99)
            lever.transform.position = new Vector3(hb.min.x + 0.012f, hb.center.y, -2.99f);
            lever.transform.rotation = Quaternion.identity;
            foreach (var r in lever.GetComponentsInChildren<Renderer>()) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On;
            oldHandle.GetComponent<Renderer>().enabled = false;   // keeps its collider and HotspotPart for clicks
        }

        // --- stairwell
        var outside = Find(room, "OUTSIDE_stairs");
        if (outside != null)
        {
            Remove(outside, "OUTSIDE_stairwell_model");
            // the glb carries its placement in the node (built in room coordinates): keep it
            var sw = Instantiate("Assets/Room/Models/OUTSIDE_stairwell.glb", outside, "OUTSIDE_stairwell_model");
            foreach (Transform t in outside.transform)
                if (t != sw.transform && t.GetComponent<Renderer>() != null) t.GetComponent<Renderer>().enabled = false;
        }

        // --- 'in use' lamp lettering
        var lamp = Find(room, "F15_in_use_lamp");
        if (lamp != null)
        {
            Remove(lamp, "F15_in_use_text");
            var b = new Bounds(lamp.transform.position, Vector3.zero);
            foreach (var r in lamp.GetComponentsInChildren<Renderer>()) if (b.size == Vector3.zero) b = r.bounds; else b.Encapsulate(r.bounds);
            var q = GameObject.CreatePrimitive(PrimitiveType.Quad);
            Object.DestroyImmediate(q.GetComponent<Collider>());
            q.name = "F15_in_use_text";
            q.transform.SetParent(lamp.transform, true);
            q.transform.position = new Vector3(b.center.x, b.center.y, b.max.z + 0.002f);
            q.transform.rotation = Quaternion.Euler(0, 180, 0);      // a quad faces -z: turn it to the room (+z)
            float w = b.size.x * 0.82f;
            q.transform.localScale = Vector3.one;
            q.transform.localScale = new Vector3(w / lamp.transform.lossyScale.x, w / 2.67f / lamp.transform.lossyScale.y, 1f);
            var tex = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Room/Textures/F15_in_use_text.png");
            var m = new Material(Shader.Find("HDRP/Unlit"));
            m.SetTexture("_UnlitColorMap", tex);
            m.SetColor("_UnlitColor", new Color(1f, 0.55f, 0.45f, 1f) * 2.2f);
            m.SetFloat("_SurfaceType", 1f); m.SetFloat("_BlendMode", 0f);
            m.SetFloat("_AlphaCutoffEnable", 0f);
            HDMaterial.ValidateMaterial(m);
            AssetDatabase.CreateAsset(m, "Assets/Room/Textures/F15_in_use_text.mat");
            q.GetComponent<Renderer>().sharedMaterial = m;
            q.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            q.GetComponent<Renderer>().enabled = false;            // GameFlow.SetLamp turns it on with the lamp
        }

        // --- keypad display: its emission bloomed into a green halo over the whole steel door in the dark opening
        // (the imported glTF material is read-only: a dimmer copy is assigned instead)
        var disp = Find(room, "R05_keypad_display");
        if (disp != null)
        {
            var r = disp.GetComponent<Renderer>();
            var src = AssetDatabase.LoadAssetAtPath<Material>("Assets/Room/Textures/keypad_display_dim.mat");
            if (src == null)
            {
                src = new Material(r.sharedMaterial) { name = "keypad_display_dim" };
                AssetDatabase.CreateAsset(src, "Assets/Room/Textures/keypad_display_dim.mat");
            }
            src.SetColor("emissiveFactor", new Color(0.111f, 1f, 0.333f) * 0.07f);   // still readable as a lit LED
            EditorUtility.SetDirty(src);
            r.sharedMaterial = src;
        }

        // --- print tongs: coloured rubber tips matching the mother's process chart (D-11: developer red, stop yellow,
        // fix blue). They were three identical steel tongs, so the colour puzzle could not exist.
        var tipColours = new[] { new Color(0.75f, 0.08f, 0.06f), new Color(0.85f, 0.66f, 0.05f), new Color(0.1f, 0.25f, 0.75f) };
        // 3판: the rebuilt tongs carry their own coloured tips (material P10_tip_N)
        for (int i = 0; i < 3 && !BuildDarkroomScene.Room3; i++)
        {
            var tg = Find(room, "P10_tongs_" + i);
            if (tg == null) continue;
            Remove(tg, "tip_rubber");
            var tb = tg.GetComponentInChildren<Renderer>().bounds;
            var tip = GameObject.CreatePrimitive(PrimitiveType.Cube);
            Object.DestroyImmediate(tip.GetComponent<Collider>());
            tip.name = "tip_rubber";
            // sized in world space first, then parented keeping the world transform (the tongs are rotated 90 deg)
            tip.transform.position = new Vector3(tb.min.x + 0.024f, tb.center.y, tb.center.z);
            tip.transform.rotation = Quaternion.identity;
            tip.transform.localScale = new Vector3(0.048f, tb.size.y + 0.006f, tb.size.z + 0.004f);
            tip.transform.SetParent(tg.transform, true);
            var mat = new Material(Shader.Find("HDRP/Lit"));
            mat.SetColor("_BaseColor", tipColours[i]);
            mat.SetFloat("_Smoothness", 0.35f);
            HDMaterial.ValidateMaterial(mat);
            AssetDatabase.CreateAsset(mat, $"Assets/Room/Textures/P10_tongs_tip_{i}.mat");
            tip.GetComponent<Renderer>().sharedMaterial = mat;
        }

        EditorSceneManager.MarkSceneDirty(room.scene);
        EditorSceneManager.SaveScene(room.scene);
        Debug.Log("ApplyFixes20261124: done");
    }

    static GameObject Find(GameObject root, string name)
    {
        foreach (var t in root.GetComponentsInChildren<Transform>(true)) if (t.name == name) return t.gameObject;
        return null;
    }

    static void Remove(GameObject parent, string name)
    {
        var t = parent.transform.Find(name);
        if (t != null) Object.DestroyImmediate(t.gameObject);
    }

    static GameObject Instantiate(string path, GameObject parent, string name)
    {
        var asset = AssetDatabase.LoadAssetAtPath<GameObject>(path);
        var go = (GameObject)PrefabUtility.InstantiatePrefab(asset, parent.transform);
        go.name = name;
        return go;
    }
}
