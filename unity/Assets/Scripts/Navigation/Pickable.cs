using System.Collections.Generic;
using UnityEngine;

// Something the player can pick up and carry (key, filter, cassette, measuring cylinder ...).
// Its visuals are the room objects in `parts`; while carried they hang under a pivot in front of the camera.
// Set up by the editor menu Darkroom > Setup Free Walk + Inspect from Assets/Room/puzzles.json.
public class Pickable : MonoBehaviour
{
    public string id;
    public string label;
    public List<Transform> parts = new List<Transform>();
    public bool startHidden;
    public string needs = "";           // flag from which it can be picked up (its act); empty = always            // e.g. the key inside the developing tank, the filters in the desk drawer

    public bool Held { get; private set; }
    public bool Gone { get; private set; }      // used up (inserted into the enlarger, burnt ...)
    public bool Visible { get; private set; } = true;

    Transform pivot;
    readonly List<(Transform t, Transform parent, Vector3 pos, Quaternion rot)> origin =
        new List<(Transform, Transform, Vector3, Quaternion)>();

    void Awake()
    {
        foreach (var p in parts) origin.Add((p, p.parent, p.position, p.rotation));
        if (startHidden) SetVisible(false);
    }

    public Bounds WorldBounds()
    {
        Bounds? b = null;
        foreach (var p in parts)
            foreach (var r in p.GetComponentsInChildren<Renderer>(true))
                if (b == null) b = r.bounds; else { var x = b.Value; x.Encapsulate(r.bounds); b = x; }
        return b ?? new Bounds(transform.position, Vector3.one * 0.05f);
    }

    public void SetVisible(bool v)
    {
        Visible = v;
        foreach (var p in parts)
        {
            foreach (var r in p.GetComponentsInChildren<Renderer>(true)) r.enabled = v;
            foreach (var c in p.GetComponentsInChildren<Collider>(true)) c.enabled = v;
        }
    }

    void SetColliders(bool on)
    {
        foreach (var p in parts)
            foreach (var c in p.GetComponentsInChildren<Collider>(true)) c.enabled = on;
    }

    // take it in hand: the parts move under a pivot at their centre, the pivot under the camera
    public Transform PickUp(Transform hand)
    {
        var b = WorldBounds();
        pivot = new GameObject("Held_" + id).transform;
        pivot.position = b.center;
        pivot.rotation = Quaternion.Euler(0f, hand.eulerAngles.y, 0f);
        foreach (var p in parts) p.SetParent(pivot, true);
        pivot.SetParent(hand, true);
        SetColliders(false);
        Held = true;
        return pivot;
    }

    // put it back exactly where it was found
    public void ReturnToOrigin()
    {
        if (pivot != null) pivot.localScale = Vector3.one;
        foreach (var o in origin)
        {
            o.t.SetParent(o.parent, true);
            o.t.SetPositionAndRotation(o.pos, o.rot);
        }
        DropPivot();
        SetColliders(Visible);
    }

    // leave it at a new place (tongs in a tray, a cassette in the recorder, things laid out on the desk)
    public void PlaceAt(Vector3 bottomCentre, float yaw)
    {
        pivot.localScale = Vector3.one;
        pivot.SetParent(null, true);
        pivot.rotation = Quaternion.Euler(0f, yaw, 0f);
        var b = WorldBounds();
        pivot.position += bottomCentre - new Vector3(b.center.x, b.min.y, b.center.z);
        foreach (var o in origin) o.t.SetParent(o.parent, true);
        DropPivot();
        SetColliders(true);
    }

    public void Consume()
    {
        if (pivot != null) pivot.localScale = Vector3.one;
        foreach (var o in origin) o.t.SetParent(o.parent, true);
        DropPivot();
        SetVisible(false);
        Gone = true;
    }

    void DropPivot()
    {
        if (pivot != null) Destroy(pivot.gameObject);
        pivot = null;
        Held = false;
    }
}
