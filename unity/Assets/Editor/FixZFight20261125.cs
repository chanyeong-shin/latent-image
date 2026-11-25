using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// 2026-11-25: faces lying on other faces flickered (z-fighting; user: "면이 겹치면서 깜빡이는 거 같은데 문틀이나 기타 옵젝").
// Found with Dev/ZFightScan (same-facing faces in one plane):
//  - the intro stairwell (made in Blender) had its ceiling box sides, window glass, step treads and wall bands lying in
//    the planes of the walls, window frame, nosing strips: the losing face of each pair is pushed 1.2 mm back into a
//    copy of the mesh (Assets/Room/Models/OUTSIDE_stairwell_fixed.asset)
//  - the door frame sides/top lay in the door opening's wall faces; the window tapes crossed in one plane; the test
//    strips lay in the contact sheet's plane; the cot rails shared the canvas' faces: nudged 1.5-2 mm
// Menu: Tools/Darkroom/Fix z-fighting (2026-11-25). Run once; it saves the scene.
public static class FixZFight20261125
{
    const string MeshPath = "Assets/Room/Models/OUTSIDE_stairwell_fixed.asset";

    [MenuItem("Tools/Darkroom/Fix z-fighting (2026-11-25)")]
    public static string Run()
    {
        var log = new System.Text.StringBuilder();
        log.AppendLine(FixStairwell());
        var all = Object.FindObjectsByType<Transform>(FindObjectsInactive.Include, FindObjectsSortMode.None)
            .Where(t => t.gameObject.scene.name == "Darkroom").ToList();
        void Move(string name, Vector3 d)
        {
            foreach (var t in all.Where(t => t.name == name)) { Undo.RecordObject(t, "zfight"); t.position += d; log.AppendLine($"{name} += {d * 1000f:F1} mm"); }
        }
        // the frame stands 2 mm proud of the wall's opening faces (left jamb faces -x, right +x, head faces down)
        Move("R04_door_frame_l", new Vector3(-0.002f, 0, 0));
        Move("R04_door_frame_r", new Vector3(0.002f, 0, 0));
        Move("R04_door_frame_top", new Vector3(0, -0.002f, 0.002f));
        // horizontal tapes over the vertical ones
        Move("R06_window_tape_h0", new Vector3(0.001f, 0, 0));   // 1 mm: still behind the planning board's face where they cross
        Move("R06_window_tape_h1", new Vector3(0.001f, 0, 0));
        // test strips lie on the contact sheet
        Move("D10_test_strips", new Vector3(0, 0.002f, 0));
        // cot rails a little above and longer than the canvas
        foreach (var n in new[] { "F06_cot_rail_1", "F06_cot_rail_-1" })
            foreach (var t in all.Where(t => t.name == n))
            {
                var r = t.GetComponent<Renderer>(); if (r == null) continue;
                Undo.RecordObject(t, "zfight");
                var c0 = r.bounds.center; float len = r.bounds.size.x;
                var s = t.localScale; s.x *= (len + 0.004f) / len; t.localScale = s;
                t.position += c0 - r.bounds.center + new Vector3(0, 0.002f, 0);
                log.AppendLine($"{n} +4 mm long, +2 mm up");
            }
        EditorSceneManager.MarkAllScenesDirty();
        EditorSceneManager.SaveOpenScenes();
        return log.ToString();
    }

    // which material loses when two faces of the stairwell lie in one plane (its face goes back)
    static int Rank(string mat) => mat switch
    {
        "stair_ceiling" => 0, "stair_window_glass" => 0, "stair_tread_concrete" => 0,
        "stair_wall_plaster" => 1, "stair_wall_paint_low" => 1, "stair_wall_stripe" => 2,
        _ => 3,
    };

    public static string FixStairwell()
    {
        var mf = Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Include, FindObjectsSortMode.None).FirstOrDefault(m => m.name == "OUTSIDE_stairwell_model");
        if (mf == null) return "stairwell not found";
        // always start from the imported mesh in the glb (a rerun rebuilds the fixed copy)
        var src = AssetDatabase.LoadAllAssetsAtPath("Assets/Room/Models/OUTSIDE_stairwell.glb").OfType<Mesh>()
            .FirstOrDefault(m => m.name == mf.sharedMesh.name.Replace("_fixed", "")) ?? mf.sharedMesh;
        var mats = mf.GetComponent<MeshRenderer>().sharedMaterials;
        var v = src.vertices;
        var tr = mf.transform;   // the model is scaled unevenly (1.6, 0.1, 1.2): work in world space
        var idx = Enumerable.Range(0, src.subMeshCount).Select(s => src.GetTriangles(s)).ToArray();
        var push = new Dictionary<(int sm, int i), Vector3>();   // world-space offset per triangle
        int rounds = 0;
        for (; rounds < 6; rounds++)
        {
            var wv = v.Select(p => tr.TransformPoint(p)).ToArray();
            var tris = new List<(int sm, int i, Vector3 n, float d, Vector3[] p)>();
            for (int s = 0; s < idx.Length; s++)
                for (int i = 0; i < idx[s].Length; i += 3)
                {
                    push.TryGetValue((s, i), out var o);
                    Vector3 a = wv[idx[s][i]] + o, b = wv[idx[s][i + 1]] + o, c = wv[idx[s][i + 2]] + o;
                    var cr = Vector3.Cross(b - a, c - a); if (cr.magnitude * 0.5f < 0.0004f) continue;
                    var n = cr.normalized; tris.Add((s, i, n, Vector3.Dot(n, a), new[] { a, b, c }));
                }
            int moved = 0;
            for (int x = 0; x < tris.Count; x++)
                for (int y = x + 1; y < tris.Count; y++)
                {
                    var A = tris[x]; var B = tris[y];
                    if (Vector3.Dot(A.n, B.n) < 0.9995f || Mathf.Abs(A.d - B.d) > 0.0012f) continue;
                    if (Overlap(A.n, A.p, B.p) <= 0) continue;
                    int ra = Rank(mats[A.sm].name), rb = Rank(mats[B.sm].name);
                    var lose = ra < rb ? A : B;          // same material: the later face goes back
                    push.TryGetValue((lose.sm, lose.i), out var o);
                    push[(lose.sm, lose.i)] = o - lose.n * 0.0015f;
                    moved++;
                }
            if (moved == 0) break;
        }
        // copy the mesh; a pushed triangle gets its own three vertices
        var pos = new List<Vector3>(v); var nor = new List<Vector3>(src.normals); var uv = new List<Vector2>(src.uv);
        var tan = new List<Vector4>(src.tangents); var col = new List<Color>(src.colors);
        var newIdx = idx.Select(a => (int[])a.Clone()).ToArray();
        foreach (var kv in push)
            for (int k = 0; k < 3; k++)
            {
                int old = newIdx[kv.Key.sm][kv.Key.i + k];
                pos.Add(v[old] + tr.InverseTransformVector(kv.Value));
                if (nor.Count > 0) nor.Add(nor[old]);
                if (uv.Count > 0) uv.Add(uv[old]);
                if (tan.Count > 0) tan.Add(tan[old]);
                if (col.Count > 0) col.Add(col[old]);
                newIdx[kv.Key.sm][kv.Key.i + k] = pos.Count - 1;
            }
        var m = new Mesh { name = src.name + "_fixed", indexFormat = pos.Count > 65000 ? UnityEngine.Rendering.IndexFormat.UInt32 : UnityEngine.Rendering.IndexFormat.UInt16 };
        m.SetVertices(pos);
        if (nor.Count == pos.Count) m.SetNormals(nor);
        if (uv.Count == pos.Count) m.SetUVs(0, uv);
        if (tan.Count == pos.Count) m.SetTangents(tan);
        if (col.Count == pos.Count) m.SetColors(col);
        m.subMeshCount = newIdx.Length;
        for (int s = 0; s < newIdx.Length; s++) m.SetTriangles(newIdx[s], s);
        m.RecalculateBounds();
        AssetDatabase.DeleteAsset(MeshPath);
        AssetDatabase.CreateAsset(m, MeshPath);
        Undo.RecordObject(mf, "zfight");
        mf.sharedMesh = AssetDatabase.LoadAssetAtPath<Mesh>(MeshPath);
        var mc = mf.GetComponent<MeshCollider>(); if (mc != null) { Undo.RecordObject(mc, "zfight"); mc.sharedMesh = mf.sharedMesh; }
        return $"stairwell: {push.Count} faces pushed back 1.5 mm steps, {rounds} rounds";
    }

    static float Overlap(Vector3 n, Vector3[] A, Vector3[] B)
    {
        var u = Vector3.Cross(n, Mathf.Abs(n.y) < 0.9f ? Vector3.up : Vector3.right).normalized; var w = Vector3.Cross(n, u);
        Vector2 P(Vector3 q) => new Vector2(Vector3.Dot(q, u), Vector3.Dot(q, w));
        Vector2 a0 = P(A[0]), a1 = P(A[1]), a2 = P(A[2]);
        Vector2 b0 = P(B[0]), b1 = P(B[1]), b2 = P(B[2]);
        var mn = Vector2.Max(Vector2.Min(a0, Vector2.Min(a1, a2)), Vector2.Min(b0, Vector2.Min(b1, b2)));
        var mx = Vector2.Min(Vector2.Max(a0, Vector2.Max(a1, a2)), Vector2.Max(b0, Vector2.Max(b1, b2)));
        if (mx.x <= mn.x || mx.y <= mn.y) return 0;
        int hit = 0;
        for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++)
        {
            var q = new Vector2(mn.x + (mx.x - mn.x) * (x + 0.5f) / 8, mn.y + (mx.y - mn.y) * (y + 0.5f) / 8);
            if (In(q, a0, a1, a2) && In(q, b0, b1, b2)) hit++;
        }
        return (mx.x - mn.x) * (mx.y - mn.y) * hit / 64f;
    }
    static bool In(Vector2 p, Vector2 a, Vector2 b, Vector2 c)
    {
        float s1 = (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x);
        float s2 = (c.x - b.x) * (p.y - b.y) - (c.y - b.y) * (p.x - b.x);
        float s3 = (a.x - c.x) * (p.y - c.y) - (a.y - c.y) * (p.x - c.x);
        return (s1 > 0 && s2 > 0 && s3 > 0) || (s1 < 0 && s2 < 0 && s3 < 0);
    }
}
