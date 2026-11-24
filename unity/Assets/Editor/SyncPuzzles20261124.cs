// 2026-11-24 퍼즐 보강: puts Assets/Room/puzzles.json's uses onto the scene's hotspots again without rebuilding the
// player or the hotspots (Setup Free Walk would undo the later fix menus). Menu Darkroom > Sync Puzzles 2026-11-24.
// Idempotent: every UseTarget gets exactly the uses of the json; a hotspot that is no longer a carried item
// (C04 the chemical bottles: the cylinder is filled there now) loses its Pickable.
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class SyncPuzzles20261124
{
    [MenuItem("Darkroom/Sync Puzzles 2026-11-24")]
    public static void Sync()
    {
        var room = GameObject.Find("Room");
        var hotRoot = GameObject.Find("Hotspots");
        if (room == null || hotRoot == null) { Debug.LogError("SyncPuzzles: open Darkroom.unity"); return; }
        var pz = JsonUtility.FromJson<SetupFreeWalk.PuzzleData>(File.ReadAllText("Assets/Room/puzzles.json"));
        var items = pz.items.Select(i => i.id).ToHashSet();
        int n = 0;
        foreach (var tg in pz.targets)
        {
            var hot = hotRoot.GetComponentsInChildren<Hotspot>(true).FirstOrDefault(h => h.id == tg.id);
            if (hot == null) { Debug.LogWarning("SyncPuzzles: no hotspot " + tg.id); continue; }
            var ut = hot.GetComponent<UseTarget>();
            if (ut == null)
            {
                ut = hot.gameObject.AddComponent<UseTarget>();
                var pk0 = hot.GetComponent<Pickable>();
                ut.parts = pk0 != null && pk0.parts != null && pk0.parts.Count > 0 ? pk0.parts.ToList()
                    : room.GetComponentsInChildren<Transform>(true).Where(t => t.name == tg.id || t.name.StartsWith(tg.id + "_") || t.name.StartsWith(tg.id + ".")).ToList();
            }
            ut.id = tg.id; ut.label = tg.label;
            hot.label = tg.label;
            ut.uses = tg.uses.ToList();
            EditorUtility.SetDirty(ut); EditorUtility.SetDirty(hot);
            var pk = hot.GetComponent<Pickable>();
            if (pk != null && !items.Contains(tg.id))
            {
                // its meshes stay where the item stood; it just is not carried any more
                foreach (var p in pk.parts) if (p != null) p.gameObject.SetActive(true);
                Object.DestroyImmediate(pk);
            }
            n++;
        }
        // items: from which act they can be taken up (2026-11-24 blind agent playtest)
        foreach (var it in pz.items)
        {
            var pk = hotRoot.GetComponentsInChildren<Pickable>(true).FirstOrDefault(p => p.id == it.id);
            if (pk == null) continue;
            pk.needs = it.needs ?? "";
            EditorUtility.SetDirty(pk);
        }
        EditorSceneManager.MarkSceneDirty(room.scene);
        EditorSceneManager.SaveScene(room.scene);
        Debug.Log($"SyncPuzzles20261124: {n} use targets synced");
    }
}
