using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;

// Dev (2026-11-25): finds faces of two different renderers that lie in the same plane and overlap (z-fighting:
// the user saw door frame and other objects flicker). Run in play mode so run-time stand-ins are included:
//   ZFightScan.Run()  -> Assets/Screenshots/zfight/report.txt (pairs, overlap area, where)
public static class ZFightScan
{
    struct Tri { public Vector3 a, b, c, n; public float d, area; public int r; }

    public static string Run(float planeTol = 0.001f, float minArea = 0.0004f, bool sameOnly = true, string self = null)
    {
        var rends = Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None)
            .Where(r => r.enabled && r.gameObject.activeInHierarchy && r.GetComponent<MeshFilter>()?.sharedMesh != null).ToList();
        var tris = new List<Tri>();
        for (int ri = 0; ri < rends.Count; ri++)
        {
            var mf = rends[ri].GetComponent<MeshFilter>(); var m = mf.sharedMesh;
            if (!m.isReadable) continue;
            var v = m.vertices; var t = m.triangles; var M = mf.transform.localToWorldMatrix;
            for (int i = 0; i < t.Length; i += 3)
            {
                Vector3 a = M.MultiplyPoint3x4(v[t[i]]), b = M.MultiplyPoint3x4(v[t[i + 1]]), c = M.MultiplyPoint3x4(v[t[i + 2]]);
                var cr = Vector3.Cross(b - a, c - a); float area = cr.magnitude * 0.5f;
                if (area < minArea) continue;
                var n = cr.normalized;
                tris.Add(new Tri { a = a, b = b, c = c, n = n, d = Vector3.Dot(n, a), area = area, r = ri });
            }
        }
        // bucket by facing (sign-normalised) and plane offset
        var buckets = new Dictionary<(int, int, int, int), List<int>>();
        for (int i = 0; i < tris.Count; i++)
        {
            var n = tris[i].n; float d = tris[i].d;
            if (n.x < -1e-4f || (Mathf.Abs(n.x) <= 1e-4f && (n.y < -1e-4f || (Mathf.Abs(n.y) <= 1e-4f && n.z < 0)))) { n = -n; d = -d; }
            var key = (Mathf.RoundToInt(n.x * 50), Mathf.RoundToInt(n.y * 50), Mathf.RoundToInt(n.z * 50), Mathf.RoundToInt(d / planeTol));
            if (!buckets.TryGetValue(key, out var l)) buckets[key] = l = new List<int>();
            l.Add(i);
        }
        var pairs = new Dictionary<(int, int), (float area, Vector3 at, int n)>();
        var normals = new Dictionary<(int, int), Vector3>();
        foreach (var kv in buckets)
        {
            // neighbours in d as well (tolerance straddles bucket edges)
            var list = new List<int>(kv.Value);
            var k2 = (kv.Key.Item1, kv.Key.Item2, kv.Key.Item3, kv.Key.Item4 + 1);
            if (buckets.TryGetValue(k2, out var nb)) list.AddRange(nb);
            if (self == null && list.Select(i => tris[i].r).Distinct().Count() < 2) continue;
            for (int x = 0; x < list.Count; x++)
                for (int y = x + 1; y < list.Count; y++)
                {
                    var A = tris[list[x]]; var B = tris[list[y]];
                    if (A.r == B.r && (self == null || rends[A.r].name != self)) continue;   // within one mesh only when asked
                    float dot = Vector3.Dot(A.n, B.n);
                    if (Mathf.Abs(dot) < 0.9995f) continue;
                    bool same = dot > 0;
                    if (Mathf.Abs(same ? A.d - B.d : A.d + B.d) > planeTol) continue;
                    // back-to-back faces only fight when a material draws both sides
                    if (!same && (sameOnly || (!TwoSided(rends[A.r]) && !TwoSided(rends[B.r])))) continue;
                    // a face lying on another, facing the same way, is what flickers; back-to-back faces are covered by the
                    // object's own front (a board on a wall, a calendar on the floor)
                    float ov = Overlap(A, B);
                    if (ov <= minArea) continue;
                    var key = A.r < B.r ? (A.r, B.r) : (B.r, A.r);
                    pairs.TryGetValue(key, out var p);
                    pairs[key] = (p.area + ov, p.n == 0 ? (A.a + A.b + A.c) / 3f : p.at, p.n + 1);
                    if (!normals.ContainsKey((A.r, B.r))) { normals[(A.r, B.r)] = A.n; normals[(B.r, A.r)] = B.n; }
                }
        }
        var sb = new StringBuilder();
        foreach (var kv in pairs.OrderByDescending(k => k.Value.area))
            sb.AppendLine($"{kv.Value.area * 1e4f:F0} cm2\t{Path(rends[kv.Key.Item1].transform)}  <>  {Path(rends[kv.Key.Item2].transform)}\tat {kv.Value.at:F2}\ttris {kv.Value.n}");
        Directory.CreateDirectory("Assets/Screenshots/zfight");
        File.WriteAllText("Assets/Screenshots/zfight/report.txt", sb.ToString());
        last = pairs.Where(kv => kv.Value.area >= 0.002f && !(Fixed(rends[kv.Key.Item1]) && Fixed(rends[kv.Key.Item2]))).Select(kv =>
        {
            var a = rends[kv.Key.Item1]; var b = rends[kv.Key.Item2];
            // walls, floor and ceiling never move (their pieces line up with each other); otherwise the smaller one
            bool aSmall = Fixed(b) ? true : Fixed(a) ? false : Vol(a) <= Vol(b);
            var small = aSmall ? a : b;
            var n = normals[aSmall ? (kv.Key.Item1, kv.Key.Item2) : (kv.Key.Item2, kv.Key.Item1)];
            return (small, n);
        }).ToList();
        return $"renderers {rends.Count}, tris {tris.Count}, pairs {pairs.Count}";
    }

    static List<(MeshRenderer small, Vector3 n)> last = new List<(MeshRenderer, Vector3)>();
    static bool Fixed(Renderer r) => r.name.StartsWith("R01_") || r.name.StartsWith("R02_") || r.name.StartsWith("R03_");
    static float Vol(Renderer r) { var s = r.bounds.size; return Mathf.Max(s.x, 0.001f) * Mathf.Max(s.y, 0.001f) * Mathf.Max(s.z, 0.001f); }

    // moves the smaller object of each fighting pair 2 mm along its own touching face (out of the shared plane),
    // rescans and repeats; returns what moved. Edit mode: the scene is marked dirty for saving.
    public static string Fix(int rounds = 5, float step = 0.002f)
    {
        var log = new StringBuilder();
        for (int i = 0; i < rounds; i++)
        {
            var res = Run();
            var todo = last.GroupBy(x => x.small).Select(g => g.First()).ToList();
            log.AppendLine($"round {i}: {res}, moving {todo.Count}");
            if (todo.Count == 0) break;
            foreach (var (small, n) in todo)
            {
                var t = small.transform;
#if UNITY_EDITOR
                UnityEditor.Undo.RecordObject(t, "zfight");
#endif
                t.position += n * step;
                log.AppendLine($"  {Path(t)} += {(n * step * 1000f):F1} mm");
            }
        }
#if UNITY_EDITOR
        if (!Application.isPlaying) UnityEditor.SceneManagement.EditorSceneManager.MarkAllScenesDirty();
#endif
        File.WriteAllText("Assets/Screenshots/zfight/fix_log.txt", log.ToString());
        return log.ToString();
    }

    static bool TwoSided(Renderer r) => r.sharedMaterials.Any(m => m != null && ((m.HasProperty("_DoubleSidedEnable") && m.GetFloat("_DoubleSidedEnable") > 0.5f) || (m.HasProperty("_CullMode") && m.GetFloat("_CullMode") < 0.5f) || m.IsKeywordEnabled("_DOUBLESIDED_ON") || m.doubleSidedGI));

    static string Path(Transform t) { var s = t.name; for (var p = t.parent; p != null && p.parent != null; p = p.parent) s = p.name + "/" + s; return s; }

    // rough overlap: area of the intersection of the two triangles' boxes in the plane, capped by the smaller triangle
    static float Overlap(Tri A, Tri B)
    {
        var n = A.n; var u = Vector3.Cross(n, Mathf.Abs(n.y) < 0.9f ? Vector3.up : Vector3.right).normalized; var w = Vector3.Cross(n, u);
        Vector2 P(Vector3 p) => new Vector2(Vector3.Dot(p, u), Vector3.Dot(p, w));
        Vector2 a0 = P(A.a), a1 = P(A.b), a2 = P(A.c), b0 = P(B.a), b1 = P(B.b), b2 = P(B.c);
        var amin = Vector2.Min(a0, Vector2.Min(a1, a2)); var amax = Vector2.Max(a0, Vector2.Max(a1, a2));
        var bmin = Vector2.Min(b0, Vector2.Min(b1, b2)); var bmax = Vector2.Max(b0, Vector2.Max(b1, b2));
        float ox = Mathf.Min(amax.x, bmax.x) - Mathf.Max(amin.x, bmin.x), oy = Mathf.Min(amax.y, bmax.y) - Mathf.Max(amin.y, bmin.y);
        if (ox <= 0 || oy <= 0) return 0;
        // sample the box: count points inside both triangles
        int hit = 0, N = 6;
        for (int i = 0; i < N; i++) for (int j = 0; j < N; j++)
        {
            var q = new Vector2(Mathf.Max(amin.x, bmin.x) + ox * (i + 0.5f) / N, Mathf.Max(amin.y, bmin.y) + oy * (j + 0.5f) / N);
            if (In(q, a0, a1, a2) && In(q, b0, b1, b2)) hit++;
        }
        return ox * oy * hit / (N * N);
    }
    static bool In(Vector2 p, Vector2 a, Vector2 b, Vector2 c)
    {
        float s1 = (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x);
        float s2 = (c.x - b.x) * (p.y - b.y) - (c.y - b.y) * (p.x - b.x);
        float s3 = (a.x - c.x) * (p.y - c.y) - (a.y - c.y) * (p.x - c.x);
        return (s1 >= 0 && s2 >= 0 && s3 >= 0) || (s1 <= 0 && s2 <= 0 && s3 <= 0);
    }
}
