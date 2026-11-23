using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

// Something a carried item (or the empty hand) is used on: the desk drawer takes the key, the safelight takes a
// filter, a tray takes a measuring cylinder (filled) or tongs (placed), the bucket takes the memo and the lighter.
// Defined in Assets/Room/puzzles.json; effects are small verbs so the puzzles stay data, not code.
public class UseTarget : MonoBehaviour
{
    [Serializable]
    public class Use
    {
        public string with = "";        // item id, "A|B" for several, "P10_tongs_*" prefix, "" = empty hand
        public string[] effects = new string[0];   // "consume", "return", "place", "reveal:ID", "hide:ID", "flag:NAME", "act:RIG", "fill", "fire"
        public string needs = "";       // flag that must be set first
        public string until = "";       // stops working once this flag is set (e.g. the other choices after one is made)
        public bool once = true;
        public string hint = "";        // shown before clicking, e.g. "열쇠로 연다"
        [NonSerialized] public bool done;
    }

    public string id;
    public string label;
    public List<Use> uses = new List<Use>();
    public List<Transform> parts = new List<Transform>();

    int placed;   // how many items were left here (to lay them side by side)

    static bool Matches(string pattern, string itemId)
    {
        foreach (var p in pattern.Split('|'))
        {
            if (p == "" && itemId == "") return true;
            if (p.EndsWith("*") && itemId.StartsWith(p.Substring(0, p.Length - 1)) && itemId != "") return true;
            if (p == itemId && p != "") return true;
        }
        return false;
    }

    public Use Find(Pickable item)
    {
        var itemId = item != null ? item.id : "";
        return uses.FirstOrDefault(u => !(u.once && u.done) && Matches(u.with, itemId) && GameState.Has(u.needs)
                                        && (string.IsNullOrEmpty(u.until) || !GameState.Has(u.until)));
    }

    public Bounds WorldBounds()
    {
        Bounds? b = null;
        foreach (var p in parts)
            foreach (var r in p.GetComponentsInChildren<Renderer>(true))
                if (b == null) b = r.bounds; else { var x = b.Value; x.Encapsulate(r.bounds); b = x; }
        return b ?? new Bounds(transform.position, Vector3.one * 0.1f);
    }

    // returns true when the carried item left the hand
    public bool Apply(Use u, Pickable item)
    {
        u.done = true;
        bool released = false;
        foreach (var e in u.effects)
        {
            var verb = e.Split(':')[0];
            var arg = e.Contains(":") ? e.Substring(e.IndexOf(':') + 1) : "";
            switch (verb)
            {
                case "consume":
                    if (item != null) { item.Consume(); released = true; }
                    break;
                case "return":
                    if (item != null) { item.ReturnToOrigin(); released = true; }
                    break;
                case "place":
                    if (item != null) { PlaceHere(item); released = true; }
                    break;
                case "reveal":
                    foreach (var p in FindObjectsByType<Pickable>(FindObjectsInactive.Include, FindObjectsSortMode.None))
                        if (p.id == arg) p.SetVisible(true);
                    break;
                case "hide":
                    foreach (var p in FindObjectsByType<Pickable>(FindObjectsInactive.Include, FindObjectsSortMode.None))
                        if (p.id == arg) p.SetVisible(false);
                    break;
                case "flag":
                    GameState.Set(arg);
                    break;
                case "event":
                    GameState.Raise(arg);
                    break;
                case "choice":   // "choice:1:A" -> flag choice1_A (GameFlow tallies it)
                    GameState.Set("choice" + arg.Replace(":", "_"));
                    break;
                case "stick":    // pin / stick the item onto this (planning sheet on the wall)
                    if (item != null) { StickHere(item); released = true; }
                    break;
                case "hang":     // hang the item under this (drying line)
                    if (item != null) { HangHere(item); released = true; }
                    break;
                case "show":
                case "unhide":
                    ShowRoom(arg, true);
                    break;
                case "hide_room":
                    ShowRoom(arg, false);
                    break;
                case "act":
                    ActRig.Set(arg);
                    break;
                case "fill":
                    AddLiquid();
                    break;
                case "fire":
                    AddFire();
                    break;
            }
        }
        return released;
    }

    void PlaceHere(Pickable item)
    {
        var b = WorldBounds();
        var ib = item.WorldBounds();
        // lay items side by side along the longer side of the target top, starting at one end
        bool alongX = b.size.x >= b.size.z;
        float span = alongX ? b.size.x : b.size.z;
        float step = Mathf.Min(span / 4f, Mathf.Max(ib.size.x, ib.size.z) + 0.04f);
        float off = -span / 2f + step * (0.5f + placed) + 0.02f;
        var p = new Vector3(b.center.x, TopAt(b), b.center.z) + (alongX ? new Vector3(off, 0, 0) : new Vector3(0, 0, off));
        if (span < 0.6f) p = new Vector3(b.center.x, TopAt(b), b.center.z);   // small target (tray, bucket): centre
        item.PlaceAt(p, transform.eulerAngles.y);
        placed++;
    }

    void StickHere(Pickable item)
    {
        var b = WorldBounds();
        // out of the wall towards the room centre
        var n = Mathf.Abs(b.center.x) > Mathf.Abs(b.center.z) ? new Vector3(-Mathf.Sign(b.center.x), 0, 0) : new Vector3(0, 0, -Mathf.Sign(b.center.z));
        var ib = item.WorldBounds();
        item.PlaceAt(b.center + n * 0.02f - Vector3.up * ib.size.y * 0.5f, Quaternion.LookRotation(n).eulerAngles.y);
    }

    void HangHere(Pickable item)
    {
        var b = WorldBounds();
        var ib = item.WorldBounds();
        var p = new Vector3(b.center.x * 0.5f, b.min.y - 0.02f - ib.size.y, b.center.z);   // a bit off-centre, below the line
        item.PlaceAt(p, 0f);
        // a print lying flat (in the tray) hangs upright from the line, facing along the room
        foreach (var part in item.parts)
        {
            // the print (a quad, front -z) turns its image toward whoever hung it; identity showed some players the
            // culled back and the line looked empty (2026-11-24 audit)
            var cam = Camera.main != null ? Camera.main.transform.position : p + Vector3.back;
            var away = new Vector3(p.x - cam.x, 0, b.center.z - cam.z);
            part.rotation = away.sqrMagnitude > 1e-4f ? Quaternion.LookRotation(away.normalized) : Quaternion.identity;
            var r = part.GetComponentInChildren<Renderer>();
            float h = r != null ? r.bounds.size.y : 0.25f;
            part.position = new Vector3(p.x, b.min.y - 0.015f - h / 2f, b.center.z);
        }
    }

    static void ShowRoom(string id, bool on)
    {
        foreach (var p in FindObjectsByType<Pickable>(FindObjectsInactive.Include, FindObjectsSortMode.None))
            if (p.id == id) { p.SetVisible(on); return; }
        var room = GameObject.Find("Room");
        if (room == null) return;
        foreach (var t in room.GetComponentsInChildren<Transform>(true))
            if (t.name == id)
                foreach (var r in t.GetComponentsInChildren<Renderer>(true)) r.enabled = on;
    }

    // height of the surface at the centre of the target (a ray from above), falls back to the box top
    float TopAt(Bounds b)
    {
        var hits = Physics.RaycastAll(new Vector3(b.center.x, b.max.y + 0.5f, b.center.z), Vector3.down, b.size.y + 1f,
                                      Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
        float top = b.max.y;
        float best = float.NegativeInfinity;
        foreach (var h in hits)
        {
            var part = h.collider.GetComponent<HotspotPart>();
            if (part != null && part.owner != null && part.owner.gameObject == gameObject) best = Mathf.Max(best, h.point.y);
        }
        return best > float.NegativeInfinity ? best + 0.002f : top;
    }

    // developer / fixer in a tray: a dark liquid surface a little below the rim
    void AddLiquid()
    {
        if (transform.Find("Liquid") != null) return;
        var b = WorldBounds();
        var q = GameObject.CreatePrimitive(PrimitiveType.Cube);
        q.name = "Liquid";
        Destroy(q.GetComponent<Collider>());
        q.transform.SetParent(transform, true);
        q.transform.position = new Vector3(b.center.x, b.min.y + b.size.y * 0.55f, b.center.z);
        q.transform.localScale = new Vector3(b.size.x * 0.86f, 0.004f, b.size.z * 0.86f);
        var r = q.GetComponent<Renderer>();
        var m = new Material(Shader.Find("HDRP/Lit"));
        m.SetColor("_BaseColor", new Color(0.16f, 0.13f, 0.08f, 1f));
        // not mirror-smooth: a mirror surface reflects HDRP's default sky and turned cyan (Unity check 2026-11-22)
        m.SetFloat("_Smoothness", 0.55f);
        r.sharedMaterial = m;
    }

    // burning paper in the bucket: a flickering warm light (the flame mesh comes later)
    public void AddFire()
    {
        if (transform.Find("Fire") != null) return;
        var b = WorldBounds();
        var go = new GameObject("Fire");
        go.transform.SetParent(transform, true);
        go.transform.position = new Vector3(b.center.x, b.max.y + 0.05f, b.center.z);
        var l = go.AddComponent<Light>();
        go.AddComponent<UnityEngine.Rendering.HighDefinition.HDAdditionalLightData>();
        l.type = LightType.Point;
        l.color = new Color(1f, 0.55f, 0.2f);
        l.range = 3f;
        l.intensity = 300f;
        go.AddComponent<Flicker>();
    }
}
