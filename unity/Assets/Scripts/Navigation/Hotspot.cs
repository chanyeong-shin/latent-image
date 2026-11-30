using UnityEngine;

// One clickable object. Its framed inspect view (camera position, look-at point, FOV) comes from
// assets/props/navigation.py in Blender, written to Assets/Room/nav_data.json and applied by the editor menu
// Darkroom > Setup Free Walk + Inspect. The object's meshes get MeshColliders + HotspotPart pointing here.
public class Hotspot : MonoBehaviour
{
    public string id;
    public string label;
    public Vector3 inspectPosition;     // world space
    public Vector3 inspectLookAt;       // world space
    public float inspectFov = 40f;
    public float yawLimit = 20f;
    public float pitchLimit = 15f;
    public Bounds bounds;               // world bounds of the object's meshes (for checks and gizmos)
    public bool hasInspect = true;      // false for things that are only picked up or used (a key, a tong)

    public Quaternion InspectRotation => Quaternion.LookRotation(inspectLookAt - inspectPosition);

    void OnDrawGizmosSelected()
    {
        Gizmos.color = new Color(1f, 0.3f, 0.6f);
        Gizmos.DrawWireSphere(inspectPosition, 0.05f);
        Gizmos.DrawLine(inspectPosition, inspectLookAt);
    }
}
