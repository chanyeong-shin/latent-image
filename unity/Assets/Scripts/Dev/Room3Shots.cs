// Dev (2026-11-29): still pictures of the room from given places, in edit or play mode, for checking props remotely.
//   Room3Shots.Shoot("Temp/shots", "name|px,py,pz|tx,ty,tz|fov; name2|...")   -> Temp/shots/name.png (960 x 540)
using System.Globalization;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering.HighDefinition;

public static class Room3Shots
{
    public static string Shoot(string dir, string views, int w = 960, int h = 540, int frames = 4)
    {
        Directory.CreateDirectory(dir);
        var go = new GameObject("Room3ShotsCam") { hideFlags = HideFlags.HideAndDontSave };
        var cam = go.AddComponent<Camera>();
        go.AddComponent<HDAdditionalCameraData>();
        cam.nearClipPlane = 0.02f; cam.farClipPlane = 40f;
        var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32);
        cam.targetTexture = rt;
        var tex = new Texture2D(w, h, TextureFormat.RGB24, false);
        int n = 0;
        foreach (var raw in views.Split(';'))
        {
            var p = raw.Trim().Split('|');
            if (p.Length < 3) continue;
            go.transform.position = V(p[1]);
            go.transform.rotation = Quaternion.LookRotation(V(p[2]) - go.transform.position);
            cam.fieldOfView = p.Length > 3 ? float.Parse(p[3], CultureInfo.InvariantCulture) : 50f;
            for (int i = 0; i < frames; i++) cam.Render();          // a few frames: exposure / fog history settle
            RenderTexture.active = rt;
            tex.ReadPixels(new Rect(0, 0, w, h), 0, 0);
            RenderTexture.active = null;
            File.WriteAllBytes(Path.Combine(dir, p[0] + ".png"), tex.EncodeToPNG());
            n++;
        }
        cam.targetTexture = null;
        Object.DestroyImmediate(rt); Object.DestroyImmediate(tex); Object.DestroyImmediate(go);
        return n + " shots in " + dir;
    }

    static Vector3 V(string s)
    {
        var a = s.Split(',');
        return new Vector3(float.Parse(a[0], CultureInfo.InvariantCulture), float.Parse(a[1], CultureInfo.InvariantCulture), float.Parse(a[2], CultureInfo.InvariantCulture));
    }
}
