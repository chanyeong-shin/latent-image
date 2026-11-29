using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.HighDefinition;

// 3판: what lies over the picture of the room and under every word.
//  - k-01 (시안 1 "둘로 겹쳐 보이고 흔들린다"): the picture doubles as the air gets worse. A second camera at the eyes
//    renders the same view small; it is drawn over the screen, shifted and swaying. Stage 1: hardly noticed. Stage 2:
//    clearly two, the edges dark. Stage 3: wider apart, a third faint copy, everything swims.
//  - memories (d-01, i-01, l-03): the room goes soft (the same small picture drawn over the sharp one), a warm glow
//    stands behind the people, and the mother and the boy are black paper shadows (Resources/Memory/B3/cutN_blur).
//    A shadow is a picture on the screen: 시안 op "shadow" (x % = its centre, bottom at the foot of the screen, h % tall).
//  - e-01: the after-image of the bench when the light goes out.
public class Ghost3 : MonoBehaviour
{
    public Camera eye;
    public float Amount;          // 0..3 (the intoxication value), eased by the caller
    public Rect? Hole;            // screen pixels (GUI space) the doubled picture stays out of: the photo he looks at stays readable (j-01)
    public float Soft;            // 0..1 a memory: the room out of focus
    public float SoftWant;
    public Color Glow = new Color(1f, 0.75f, 0.44f, 0f);      // memory: warm light behind the shadows (alpha = strength)
    public float GlowWant; public Vector2 GlowAt = new Vector2(0.3f, 0.45f); public float GlowR = 0.3f;

    public class Cut { public Texture2D tex; public float x, h, from, until, fi = 0.25f, fo = 0.35f, a = 1f, blink; public Vector3 fwd; public bool free; public string tag; }
    public readonly List<Cut> Cuts = new List<Cut>();

    Camera cam; RenderTexture rt; Texture2D glowTex;
    // e-01 after-image: the last lit picture of the bench, kept when the lights go out
    RenderTexture after; public float AfterAlpha, AfterWant, AfterFade = 0.25f;

    public Cut Show(string res, float xPct, float hPct, float seconds, float alpha = 1f, float fadeOut = 0.35f, string tag = null, bool free = false)
    {
        var tex = Resources.Load<Texture2D>("Memory/" + res);
        if (tex == null) { Debug.LogWarning("Ghost3: no shadow picture Memory/" + res); return null; }
        var c = new Cut { tex = tex, x = xPct / 100f, h = hPct / 100f, from = Time.time, until = Time.time + seconds, a = alpha, fo = fadeOut, tag = tag, free = free,
                          fwd = eye != null ? eye.transform.forward : Vector3.forward };
        Cuts.Add(c);
        return c;
    }
    // the shadows with this tag (null: all) bleach away over `sec`
    public void FadeCuts(string tag, float sec)
    {
        foreach (var c in Cuts) if (tag == null || c.tag == tag) { c.fo = sec; c.until = Mathf.Min(c.until, Time.time + sec); c.free = true; }
    }
    public bool AnyCut(string tag) { foreach (var c in Cuts) if (c.tag == tag && Time.time < c.until) return true; return false; }

    // keep what the eye sees now as an after-image: small, colourless (the picture is read back and greyed).
    // lit/unlit: switch a light rig on for this one picture when the room is dark (the notches of e-01).
    Texture2D afterTex;
    public void KeepAfterImage(System.Action lit, System.Action unlit)
    {
        if (eye == null) return;
        int w = Mathf.Max(64, Screen.width / 6), h = Mathf.Max(64, Screen.height / 6);
        if (after == null || after.width != w) { if (after != null) after.Release(); after = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); }
        Ensure();
        var old = cam.targetTexture; bool was = cam.enabled;
        if (lit != null) lit();
        cam.targetTexture = after; cam.fieldOfView = eye.fieldOfView; cam.nearClipPlane = eye.nearClipPlane; cam.farClipPlane = eye.farClipPlane;
        for (int i = 0; i < 2; i++) cam.Render();
        if (unlit != null) unlit();
        cam.targetTexture = old; cam.enabled = was;
        if (afterTex == null || afterTex.width != w) afterTex = new Texture2D(w, h, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
        var prev = RenderTexture.active; RenderTexture.active = after;
        afterTex.ReadPixels(new Rect(0, 0, w, h), 0, 0);
        RenderTexture.active = prev;
        var px = afterTex.GetPixels32();
        for (int i = 0; i < px.Length; i++) { byte g = (byte)Mathf.Min(255, (px[i].r * 0.6f + px[i].g * 0.3f + px[i].b * 0.1f) * 1.5f); px[i] = new Color32(g, g, g, 255); }
        afterTex.SetPixels32(px); afterTex.Apply();
    }

    void Ensure()
    {
        if (cam != null) return;
        var go = new GameObject("ghost_eye");
        go.transform.SetParent(eye.transform, false);
        cam = go.AddComponent<Camera>();
        go.AddComponent<HDAdditionalCameraData>();
        cam.depth = eye.depth - 1;
        cam.enabled = false;
    }

    void LateUpdate()
    {
        Soft = Mathf.MoveTowards(Soft, SoftWant, Time.deltaTime * 2f);
        Glow.a = Mathf.MoveTowards(Glow.a, GlowWant, Time.deltaTime * 1.6f);
        AfterAlpha = Mathf.MoveTowards(AfterAlpha, AfterWant, Time.deltaTime * (AfterWant > AfterAlpha ? 6f : AfterFade));
        // a shadow belongs to the view it appeared in: when the head turns away it goes
        if (eye != null)
            foreach (var c in Cuts)
                if (c.free && Time.time < c.until - c.fo && Vector3.Angle(c.fwd, eye.transform.forward) > 9f) { c.until = Time.time + 0.5f; c.fo = 0.5f; }
        Cuts.RemoveAll(c => Time.time > c.until);
        bool on = (Amount > 0.9f || Soft > 0.01f) && eye != null;
        if (!on) { if (cam != null && cam.enabled) cam.enabled = false; return; }
        Ensure();
        int div = 2;
        int w = Mathf.Max(64, Screen.width / div), h = Mathf.Max(64, Screen.height / div);
        if (rt == null || rt.width != w || rt.height != h)
        {
            if (rt != null) rt.Release();
            rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
        }
        cam.targetTexture = rt;
        cam.fieldOfView = eye.fieldOfView; cam.nearClipPlane = eye.nearClipPlane; cam.farClipPlane = eye.farClipPlane;
        cam.enabled = true;
    }

    void OnGUI()
    {
        if (GameFlow.HideOverlay || Event.current.type != EventType.Repaint) return;
        GUI.depth = 100;          // under the vignette, the lines and every other word
        float W = Screen.width, H = Screen.height, t = Time.time;
        bool live = cam != null && cam.enabled && rt != null;
        if (live && Soft > 0.01f)
        {
            // out of focus: the half-size picture laid over the sharp one four times, a little apart
            float o = H * 0.006f * Soft;
            GUI.color = new Color(1f, 1f, 1f, 0.5f * Soft);
            GUI.DrawTexture(new Rect(-o, -o, W, H), rt, ScaleMode.StretchToFill, false);
            GUI.color = new Color(1f, 1f, 1f, 0.34f * Soft);
            GUI.DrawTexture(new Rect(o, o, W, H), rt, ScaleMode.StretchToFill, false);
            GUI.color = new Color(1f, 1f, 1f, 0.25f * Soft);
            GUI.DrawTexture(new Rect(o, -o, W, H), rt, ScaleMode.StretchToFill, false);
            GUI.DrawTexture(new Rect(-o, o, W, H), rt, ScaleMode.StretchToFill, false);
        }
        if (live && Amount > 0.9f)
        {
            // 시안 fx_engine: ghost opacity min(0.5, v*0.13), shift up to v*0.9 % of the width, sway v*0.25 %, and the
            // whole view breathes (scale 1 + v*0.012). Below 2 it is hardly there.
            float v = Amount;
            float alpha = v < 2f ? Mathf.Lerp(0.04f, 0.12f, Mathf.InverseLerp(0.9f, 2f, v)) : Mathf.Lerp(0.34f, 0.5f, v - 2f);
            float shift = v < 2f ? 0.003f : Mathf.Lerp(0.02f, 0.034f, v - 2f);
            float sway = v < 2f ? 0f : 1f;
            float sc = 1f + (v < 2f ? 0f : v * 0.012f) * (0.6f + 0.4f * Mathf.Sin(t * 0.7f));
            float dx = W * shift * (0.55f + 0.45f * Mathf.Sin(t * 1.7f) * sway), dy = H * 0.004f * v * Mathf.Cos(t * 1.1f) * sway;
            float gw = W * sc, gh = H * sc;
            GUI.color = new Color(1f, 1f, 1f, alpha);
            Around(new Rect(dx - (gw - W) / 2f, dy - (gh - H) / 2f, gw, gh));
            if (v >= 2.5f)
            {
                // stage 3: a third picture to the other side, and it swims
                float a3 = Mathf.Lerp(0f, 0.26f, (v - 2.5f) * 2f);
                float ex = -W * 0.02f * (0.6f + 0.4f * Mathf.Sin(t * 1.3f + 2f)), ey = H * 0.012f * Mathf.Sin(t * 0.9f + 1f);
                GUI.color = new Color(1f, 1f, 1f, a3);
                Around(new Rect(ex, ey, W, H));
            }
        }
        if (afterTex != null && AfterAlpha > 0.004f)
        {
            // e-01: what the eye keeps of the lit bench, pale and colourless, fading
            GUI.color = new Color(0.8f, 0.76f, 0.74f, AfterAlpha);
            GUI.DrawTexture(new Rect(0, 0, W, H), afterTex, ScaleMode.StretchToFill, true);
        }
        if (Glow.a > 0.004f)
        {
            if (glowTex == null) glowTex = Radial(96);
            float r = W * GlowR;
            GUI.color = Glow;
            GUI.DrawTexture(new Rect(W * GlowAt.x - r, H * GlowAt.y - r, 2f * r, 2f * r), glowTex);
        }
        foreach (var c in Cuts)
        {
            float a = Mathf.Clamp01((t - c.from) / Mathf.Max(0.01f, c.fi)) * Mathf.Clamp01((c.until - t) / Mathf.Max(0.01f, c.fo)) * c.a;
            if (c.blink > 0f) a *= Mathf.Sin(t * c.blink) > 0f ? 1f : 0.15f;
            if (a <= 0.003f) continue;
            float ch = H * c.h, cw = ch * c.tex.width / c.tex.height;
            GUI.color = new Color(1f, 1f, 1f, a);
            GUI.DrawTexture(new Rect(W * c.x - cw / 2f, H - ch, cw, ch), c.tex, ScaleMode.StretchToFill, true);
        }
        GUI.color = Color.white;
    }

    // the small picture drawn over `d`, but not over the hole
    void Around(Rect d)
    {
        if (!Hole.HasValue) { GUI.DrawTexture(d, rt, ScaleMode.StretchToFill, false); return; }
        var h = Hole.Value;
        Part(d, Rect.MinMaxRect(d.xMin, d.yMin, d.xMax, h.yMin)); Part(d, Rect.MinMaxRect(d.xMin, h.yMax, d.xMax, d.yMax));
        Part(d, Rect.MinMaxRect(d.xMin, h.yMin, h.xMin, h.yMax)); Part(d, Rect.MinMaxRect(h.xMax, h.yMin, d.xMax, h.yMax));
    }
    void Part(Rect d, Rect p)
    {
        p = Rect.MinMaxRect(Mathf.Max(p.xMin, d.xMin), Mathf.Max(p.yMin, d.yMin), Mathf.Min(p.xMax, d.xMax), Mathf.Min(p.yMax, d.yMax));
        if (p.width <= 0f || p.height <= 0f) return;
        GUI.DrawTextureWithTexCoords(p, rt, new Rect((p.x - d.x) / d.width, 1f - (p.yMax - d.y) / d.height, p.width / d.width, p.height / d.height), true);
    }

    static Texture2D Radial(int n)
    {
        var tx = new Texture2D(n, n, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
        for (int y = 0; y < n; y++)
            for (int x = 0; x < n; x++)
            {
                float d = Vector2.Distance(new Vector2(x, y), new Vector2(n / 2f, n / 2f)) / (n / 2f);
                tx.SetPixel(x, y, new Color(1f, 1f, 1f, Mathf.SmoothStep(1f, 0f, Mathf.Clamp01(d / 0.9f))));
            }
        tx.Apply();
        return tx;
    }

    void OnDestroy() { if (rt != null) rt.Release(); if (after != null) after.Release(); }
}
