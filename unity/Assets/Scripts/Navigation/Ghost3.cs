using UnityEngine;
using UnityEngine.Rendering.HighDefinition;

// 3판 k-01 (시안 1 "둘로 겹쳐 보이고 흔들린다"): the picture doubles as the air gets worse. A second camera at the
// eyes renders the same view at half size; it is drawn over the screen, shifted and swaying, under every word.
// Stage 1: so little it is hardly noticed. Stage 2: clearly two. Stage 3: wider apart and unsteady.
public class Ghost3 : MonoBehaviour
{
    public Camera eye;
    public float Amount;          // 0..3 (the intoxication value), eased by the caller
    Camera cam; RenderTexture rt;

    void LateUpdate()
    {
        bool on = Amount > 0.9f && eye != null;
        if (!on) { if (cam != null && cam.enabled) cam.enabled = false; return; }
        if (cam == null)
        {
            var go = new GameObject("ghost_eye");
            go.transform.SetParent(eye.transform, false);
            cam = go.AddComponent<Camera>();
            go.AddComponent<HDAdditionalCameraData>();
            cam.depth = eye.depth - 1;
        }
        int w = Mathf.Max(64, Screen.width / 2), h = Mathf.Max(64, Screen.height / 2);
        if (rt == null || rt.width != w || rt.height != h)
        {
            if (rt != null) rt.Release();
            rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
            cam.targetTexture = rt;
        }
        cam.fieldOfView = eye.fieldOfView; cam.nearClipPlane = eye.nearClipPlane; cam.farClipPlane = eye.farClipPlane;
        cam.enabled = true;
    }

    void OnGUI()
    {
        if (GameFlow.HideOverlay || cam == null || !cam.enabled || rt == null || Event.current.type != EventType.Repaint) return;
        GUI.depth = 100;          // under the vignette, the lines and every other word
        float W = Screen.width, H = Screen.height;
        float k = Mathf.InverseLerp(0.9f, 3f, Amount);
        float alpha = Amount < 2f ? Mathf.Lerp(0.05f, 0.14f, Mathf.InverseLerp(0.9f, 2f, Amount)) : Mathf.Lerp(0.3f, 0.42f, Amount - 2f);
        float off = W * (Amount < 2f ? 0.003f : Mathf.Lerp(0.011f, 0.022f, Amount - 2f));
        float sway = Amount < 2f ? 0f : Mathf.Lerp(0.25f, 1f, Amount - 2f);
        float dx = off + Mathf.Sin(Time.time * 1.3f) * off * 0.6f * sway, dy = Mathf.Sin(Time.time * 0.9f + 1f) * off * 0.5f * sway;
        GUI.color = new Color(1f, 1f, 1f, alpha);
        GUI.DrawTexture(new Rect(dx, dy, W, H), rt, ScaleMode.StretchToFill, false);
        GUI.color = Color.white;
    }

    void OnDestroy() { if (rt != null) rt.Release(); }
}
