using System.IO;
using System.Text;
using UnityEngine;

// Dev (2026-11-30): where the eye looks, frame by frame. CamTrace.Begin("Temp/camtrace.tsv") in play mode writes every
// 0.05 s the step, the camera place, what the screen centre hits, and whether a framed shot or a close-up holds the eye.
public class CamTrace : MonoBehaviour
{
    static CamTrace inst;
    string path; float next; readonly StringBuilder sb = new StringBuilder();
    public static string Begin(string file)
    {
        if (!Application.isPlaying) return "play first";
        if (inst == null) { inst = new GameObject("CamTrace").AddComponent<CamTrace>(); DontDestroyOnLoad(inst.gameObject); }
        inst.path = file; File.WriteAllText(file, "t\tstep\tpos\tfwd\thit\tshot\tinsp\n");
        return "tracing " + file;
    }
    public static void End() { if (inst != null) { inst.Flush(); Destroy(inst.gameObject); inst = null; } }
    void LateUpdate()
    {
        if (Time.time < next) return; next = Time.time + 0.05f;
        var cam = Camera.main; if (cam == null) return;
        var t = cam.transform; string hit = "-";
        if (Physics.Raycast(t.position, t.forward, out var h, 20f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)) hit = h.collider.name + "@" + h.distance.ToString("0.00");
        var f = Flow3.Instance; var p = GameObject.Find("Player"); var ic = p != null ? p.GetComponent<InspectController>() : null;
        string step = f != null && f.Running ? (f.TopKey != "" ? f.TopKey : f.StepKey) + "/" + f.ActIndex : "-";
        sb.Append($"{Time.time:0.00}\t{step}\t{t.position.x:0.00},{t.position.y:0.00},{t.position.z:0.00}\t{t.forward.x:0.00},{t.forward.y:0.00},{t.forward.z:0.00}\t{hit}\t{(f != null && f.ShotOn ? 1 : 0)}\t{(ic != null && ic.Current != null ? ic.Current.id : "-")}\n");
        if (sb.Length > 4000) Flush();
    }
    void Flush() { if (path != null && sb.Length > 0) { File.AppendAllText(path, sb.ToString()); sb.Clear(); } }
    void OnDestroy() => Flush();
}
