using System.Collections;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;

// Free walk -> click an object -> the camera glides into that object's framed view (like a fixed shot),
// where the player can only look around a little. Right click / Esc glides back to where they stood.
public class InspectController : MonoBehaviour
{
    public PlayerWalker walker;
    public Camera cam;
    public float reach = 2.2f;          // how far away an object can be clicked from
    public float glideTime = 0.6f;
    public float lookSensitivity = 1.2f;
    [Tooltip("EV the view brightens by in an inspect view, like eyes adjusting, so puzzle targets stay readable in dark acts")]
    public float inspectBrighten = 1.0f;
    [Tooltip("Soft accent light from the viewer onto the object while inspecting (like the Blender stage accents): " +
             "lumen for an object 1 m away; scaled by distance squared so near and far objects get the same brightness")]
    public float accentLumenAt1m = 220f;
    [Tooltip("How much the accent keeps the act colour (1) vs neutral white (0)")]
    public float accentActTint = 0.6f;

    public Hotspot Current { get; private set; }
    public Hotspot Aimed { get; private set; }
    public bool Busy { get; private set; }

    float walkFov;
    Vector3 backPos;
    Quaternion backRot;
    float yawOff, pitchOff;
    Volume eyeAdjust;   // extra global volume, weight 0 while walking, 1 while inspecting
    Light accent;       // soft spot from the camera, intensity 0 while walking

    void Awake()
    {
        if (cam == null) cam = Camera.main;
        if (walker == null) walker = GetComponent<PlayerWalker>();
        walkFov = cam.fieldOfView;
        BuildEyeAdjust();
        BuildAccent();
    }

    void BuildAccent()
    {
        var go = new GameObject("InspectAccent");
        go.transform.SetParent(cam.transform, false);
        go.transform.localPosition = new Vector3(0.15f, 0.25f, 0f);   // a little above and to the side: some modelling, no flat flash
        accent = go.AddComponent<Light>();
        if (go.GetComponent<HDAdditionalLightData>() == null) go.AddComponent<HDAdditionalLightData>();
        accent.type = LightType.Spot;
        accent.lightUnit = LightUnit.Lumen;
        accent.spotAngle = 55f;
        accent.innerSpotAngle = 20f;
        accent.range = 4f;
        accent.shadows = LightShadows.Soft;
        accent.intensity = 0f;
        accent.enabled = false;
    }

    // colour of the strongest light that is currently on, so the accent belongs to the act's mood
    Color ActColour()
    {
        Light best = null;
        foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.None))
            if (l != accent && l.isActiveAndEnabled && (best == null || l.intensity > best.intensity)) best = l;
        var c = best != null ? best.color : Color.white;
        return Color.Lerp(Color.white, c, accentActTint);
    }

    void BuildEyeAdjust()
    {
        float baseEv = 4.2f;
        foreach (var v in FindObjectsByType<Volume>(FindObjectsSortMode.None))
            if (v.isGlobal && v.sharedProfile != null && v.sharedProfile.TryGet<Exposure>(out var e) && e.fixedExposure.overrideState)
                baseEv = e.fixedExposure.value;
        var go = new GameObject("InspectEyeAdjust");
        go.transform.SetParent(transform, false);
        eyeAdjust = go.AddComponent<Volume>();
        eyeAdjust.isGlobal = true;
        eyeAdjust.priority = 10f;
        eyeAdjust.weight = 0f;
        var prof = ScriptableObject.CreateInstance<VolumeProfile>();
        var exp = prof.Add<Exposure>(true);
        exp.mode.Override(ExposureMode.Fixed);
        exp.fixedExposure.Override(baseEv - inspectBrighten);
        eyeAdjust.profile = prof;
    }

    void Update()
    {
        if (Busy) return;
        if (Current == null)
        {
            Aimed = FindAimed();
            if (Aimed != null && Input.GetMouseButtonDown(0)) Inspect(Aimed);
            return;
        }
        // limited look inside the framed view
        yawOff = Mathf.Clamp(yawOff + Input.GetAxis("Mouse X") * lookSensitivity, -Current.yawLimit, Current.yawLimit);
        pitchOff = Mathf.Clamp(pitchOff - Input.GetAxis("Mouse Y") * lookSensitivity, -Current.pitchLimit, Current.pitchLimit);
        cam.transform.rotation = Current.InspectRotation * Quaternion.Euler(pitchOff, yawOff, 0f);
        if (Input.GetMouseButtonDown(1) || Input.GetKeyDown(KeyCode.Escape)) Leave();
    }

    // what the centre of the screen points at: the first clickable mesh hit
    // (the player's body boxes sit on Ignore Raycast and are skipped)
    Hotspot FindAimed() => Aim(new Ray(cam.transform.position, cam.transform.forward), reach);

    public static Hotspot Aim(Ray ray, float reach)
    {
        if (!Physics.Raycast(ray, out var hit, reach, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)) return null;
        var part = hit.collider.GetComponent<HotspotPart>();
        return part != null ? part.owner : null;
    }

    public void Inspect(Hotspot h)
    {
        if (Busy || h == null) return;
        backPos = cam.transform.position;
        backRot = cam.transform.rotation;
        walker.enabled = false;
        Current = h;
        accent.color = ActColour();
        accent.enabled = true;
        accent.transform.LookAt(h.inspectLookAt);
        yawOff = pitchOff = 0f;
        StartCoroutine(Glide(h.inspectPosition, h.InspectRotation, h.inspectFov, 1f, null));
    }

    public void Leave()
    {
        if (Busy || Current == null) return;
        Current = null;
        StartCoroutine(Glide(backPos, backRot, walkFov, 0f, () =>
        {
            cam.transform.localPosition = new Vector3(0f, cam.transform.localPosition.y, 0f);
            walker.SyncLookFromHead();
            walker.enabled = true;
        }));
    }

    IEnumerator Glide(Vector3 toPos, Quaternion toRot, float toFov, float toAdjust, System.Action done)
    {
        Busy = true;
        float a0 = eyeAdjust.weight, l0 = accent.intensity, l1 = 0f;
        if (toAdjust > 0f && Current != null)
        {
            var d = Vector3.Distance(toPos, Current.inspectLookAt);
            l1 = accentLumenAt1m * Mathf.Max(0.1f, d * d);   // checked 2026-11-22: safe at 1.36 m readable at ~400 lm in act 1
        }
        Vector3 p0 = cam.transform.position;
        Quaternion r0 = cam.transform.rotation;
        float f0 = cam.fieldOfView;
        for (float t = 0f; t < 1f; t += Time.deltaTime / glideTime)
        {
            float s = Mathf.SmoothStep(0f, 1f, t);
            cam.transform.SetPositionAndRotation(Vector3.Lerp(p0, toPos, s), Quaternion.Slerp(r0, toRot, s));
            cam.fieldOfView = Mathf.Lerp(f0, toFov, s);
            eyeAdjust.weight = Mathf.Lerp(a0, toAdjust, s);
            accent.intensity = Mathf.Lerp(l0, l1, s);
            if (Current != null) accent.transform.LookAt(Current.inspectLookAt);
            yield return null;
        }
        cam.transform.SetPositionAndRotation(toPos, toRot);
        cam.fieldOfView = toFov;
        eyeAdjust.weight = toAdjust;
        accent.intensity = l1;
        accent.enabled = l1 > 0f;
        Busy = false;
        done?.Invoke();
    }

    // minimal HUD: a dot, and the object name when one can be clicked
    void OnGUI()
    {
        var c = new Vector2(Screen.width / 2f, Screen.height / 2f);
        var style = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleCenter, fontSize = Mathf.Max(14, Screen.height / 40) };
        if (Current == null && !Busy)
        {
            GUI.color = new Color(1f, 1f, 1f, Aimed != null ? 0.9f : 0.35f);
            GUI.DrawTexture(new Rect(c.x - 2, c.y - 2, 4, 4), Texture2D.whiteTexture);
            if (Aimed != null) GUI.Label(new Rect(c.x - 200, c.y + 14, 400, 30), Aimed.label, style);
        }
        else if (Current != null && !Busy)
        {
            GUI.color = new Color(1f, 1f, 1f, 0.5f);
            GUI.Label(new Rect(c.x - 200, Screen.height - 50, 400, 30), "우클릭: 돌아가기", style);
        }
    }
}
