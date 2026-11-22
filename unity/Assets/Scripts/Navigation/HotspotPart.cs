using UnityEngine;

// Put on each mesh of a clickable object (with a MeshCollider on the Hotspot layer); points to its Hotspot.
// Clicks use the real mesh shape, so a small object behind a big one is clickable where it is actually visible.
public class HotspotPart : MonoBehaviour
{
    public Hotspot owner;
}
