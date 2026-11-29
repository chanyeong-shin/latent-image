// Dev (2026-11-29): records the Game view with its sound to an mp4 (Unity Recorder) while a scripted run plays.
//   Flow3Dev.Again(...) after Flow3Rec.Arm("C:/some/ascii/path/name")   -> recording starts when play mode is entered
//   Flow3Rec.Stop()                                                     -> closes the file (call before leaving play mode)
// The path must be plain ASCII (the encoder does not open Korean paths); move the file afterwards.
using UnityEditor;
using UnityEditor.Recorder;
using UnityEditor.Recorder.Encoder;
using UnityEditor.Recorder.Input;
using UnityEngine;

public static class Flow3Rec
{
    static RecorderController rc;

    public static string Arm(string fileNoExt) { SessionState.SetString("flow3rec_file", fileNoExt); return "armed " + fileNoExt; }

    // called by Flow3Dev when play mode has been entered
    public static void StartIfArmed()
    {
        string f = SessionState.GetString("flow3rec_file", "");
        if (f == "") return;
        SessionState.EraseString("flow3rec_file");
        Debug.Log("Flow3Rec: " + Start(f));
    }

    public static string Start(string fileNoExt, int w = 1280, int h = 720, float fps = 30f)
    {
        if (!EditorApplication.isPlaying) return "enter play mode first";
        var cs = ScriptableObject.CreateInstance<RecorderControllerSettings>();
        var m = ScriptableObject.CreateInstance<MovieRecorderSettings>();
        m.name = "flow3"; m.Enabled = true;
        m.EncoderSettings = new CoreEncoderSettings { Codec = CoreEncoderSettings.OutputCodec.MP4, EncodingQuality = CoreEncoderSettings.VideoEncodingQuality.Medium };
        m.ImageInputSettings = new GameViewInputSettings { OutputWidth = w, OutputHeight = h };
        m.CaptureAudio = true;
        m.OutputFile = fileNoExt;
        cs.AddRecorderSettings(m);
        cs.SetRecordModeToManual();
        cs.FrameRate = fps; cs.FrameRatePlayback = FrameRatePlayback.Constant; cs.CapFrameRate = true;
        rc = new RecorderController(cs);
        rc.PrepareRecording();
        bool ok = rc.StartRecording();
        return (ok ? "recording to " : "could NOT start ") + fileNoExt + ".mp4";
    }

    public static string Stop()
    {
        if (rc == null) return "not recording";
        rc.StopRecording(); rc = null;
        return "stopped";
    }
    public static bool Recording => rc != null && rc.IsRecording();
}
