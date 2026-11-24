using UnityEngine;

// 2026-11-24 (user: "이런 테두리는 왜 남긴거야 / 짜치잖아 / 다른 UI도"): no hard boxes or outlines over the pictures and
// the scene. Every plate behind words is a soft shadow whose edges fade out, and what is selected or to be touched
// is a warm glow, like light falling on it, not a frame.
public static class SoftUI
{
    static Texture2D soft, glow;

    // a rectangle that is solid in the middle and fades to nothing over its outer `feather` part
    static Texture2D Soft()
    {
        if (soft != null) return soft;
        const int N = 64;
        soft = new Texture2D(N, N, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
        for (int y = 0; y < N; y++)
            for (int x = 0; x < N; x++)
            {
                float fx = Mathf.Min(x + 0.5f, N - x - 0.5f) / (N * 0.5f), fy = Mathf.Min(y + 0.5f, N - y - 0.5f) / (N * 0.5f);
                float a = Mathf.SmoothStep(0, 1, Mathf.Clamp01(fx / 0.45f)) * Mathf.SmoothStep(0, 1, Mathf.Clamp01(fy / 0.45f));
                soft.SetPixel(x, y, new Color(1, 1, 1, a));
            }
        soft.Apply();
        return soft;
    }

    // a round soft light
    static Texture2D Glow()
    {
        if (glow != null) return glow;
        const int N = 64;
        glow = new Texture2D(N, N, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
        for (int y = 0; y < N; y++)
            for (int x = 0; x < N; x++)
            {
                float dx = (x + 0.5f) / N * 2 - 1, dy = (y + 0.5f) / N * 2 - 1;
                float a = Mathf.Clamp01(1f - Mathf.Sqrt(dx * dx + dy * dy));
                glow.SetPixel(x, y, new Color(1, 1, 1, a * a));
            }
        glow.Apply();
        return glow;
    }

    // a dark soft plate behind words: the rect is the solid part, it fades out beyond it by `pad`
    public static void Shade(Rect r, float alpha, float pad)
    {
        var c = GUI.color;
        GUI.color = new Color(0, 0, 0, alpha);
        GUI.DrawTexture(new Rect(r.x - pad, r.y - pad, r.width + pad * 2, r.height + pad * 2), Soft());
        GUI.color = c;
    }

    // warm light on a part (hover / selected / the thing to touch now)
    public static void Light(Rect r, float alpha)
    {
        var c = GUI.color;
        float g = Mathf.Max(r.width, r.height) * 0.35f;
        GUI.color = new Color(1f, 0.7f, 0.32f, alpha);
        GUI.DrawTexture(new Rect(r.x - g, r.y - g, r.width + g * 2, r.height + g * 2), Glow());
        GUI.color = c;
    }
}
