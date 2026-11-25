using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;

// Dev (2026-11-24): a blind playtest by an AI agent that knows nothing about the game but its controls. The agent
// sees only what a player sees (screenshots and the on-screen words) and acts only through the player's inputs
// (PlayInput): mouse look, WASD, clicks, keys, the pointer on panels. The world is paused (timeScale 0) while the
// agent thinks between commands and runs in real time while a command plays, so the game time it uses is the time
// the inputs took. A log for the developer (flags, positions) goes to Assets/Screenshots/agent/dev_log.tsv.
//
//   AgentPlay.Begin()                     title -> start (the title's button is an OnGUI button)
//   AgentPlay.Do("look 30 -10")           turn right 30 deg, up 10 deg (mouse), ~0.4 s
//   AgentPlay.Do("walk 1 0 1.5")          forward(+)/back(-), right(+)/left(-) for 1.5 s (1.2 m/s)
//   AgentPlay.Do("click") / "rclick" / "esc" / "key Alpha5" / "wait 2"
//   AgentPlay.Do("clickat 0.7 0.4")       move the pointer to (x, y) as screen fractions from the top left and click
//   AgentPlay.Do("drag 0.7 0.4 0.8 0.4 0.75 0.5")   press at the first point, move through the rest, release
//   AgentPlay.Do("shot")                  screenshot -> AgentPlay.LastShot
//   AgentPlay.Busy / AgentPlay.Screen()   is a command still playing / the words on screen now
public class AgentPlay : MonoBehaviour
{
    static AgentPlay inst;
    public static bool Busy => inst != null && inst.busy;
    public static string LastShot = "";
    public static int Commands;
    bool busy;
    float gameTime, wall0;
    int shotN;
    static string Dir = "Assets/Screenshots/agent";   // a new folder per run (run_1, run_2 ...): an earlier run is never wiped
    readonly List<string> dev = new List<string>();
    InspectController insp; PlayerWalker walker; GameFlow flow;

    public static string Begin()
    {
        if (inst != null) Destroy(inst.gameObject);
        int k = 1;
        while (Directory.Exists($"Assets/Screenshots/agent/run_{k}")) k++;
        Dir = $"Assets/Screenshots/agent/run_{k}";
        Directory.CreateDirectory(Dir);
        Application.runInBackground = true;
        inst = new GameObject("AgentPlay").AddComponent<AgentPlay>();
        DontDestroyOnLoad(inst.gameObject);
        Commands = 0;
        inst.StartCoroutine(inst.StartRun());
        return "starting";
    }

    void Grab()
    {
        var p = GameObject.Find("Player");
        insp = p.GetComponent<InspectController>(); walker = p.GetComponent<PlayerWalker>(); flow = p.GetComponent<GameFlow>();
    }

    IEnumerator StartRun()
    {
        busy = true;
        wall0 = Time.realtimeSinceStartup;
        Grab();
        PlayInput.Scripted = true;
        GameState.Changed += f => dev.Add($"{gameTime:0.0}\tflag\t{f}");
        flow.StartGame();
        yield return Run(12f);                     // the intro plays (a person watches it)
        busy = false;
    }

    // play the world in real time for s seconds
    IEnumerator Run(float s)
    {
        Time.timeScale = 1f;
        float t0 = Time.realtimeSinceStartup;
        while (Time.realtimeSinceStartup - t0 < s) { yield return null; gameTime += Time.unscaledDeltaTime; }
        Time.timeScale = 0f;
    }

    // 2026-11-26 round 2: a line he said during a "wait" faded before the next look, so the agent reported no hints.
    // Every line and caption shown since the last Screen() is kept and listed there (and in the developer log).
    readonly List<string> heard = new List<string>();
    string lastMono = "";
    readonly HashSet<string> capsSeen = new HashSet<string>();
    static readonly System.Reflection.BindingFlags NP = System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance;
    void Update()
    {
        if (flow == null) return;
        var monoF = typeof(GameFlow).GetField("monoLine", NP); var monoA = typeof(GameFlow).GetField("monoAlpha", NP);
        if (monoF != null && monoF.GetValue(flow) is string ml && !string.IsNullOrEmpty(ml) && (float)monoA.GetValue(flow) > 0.05f && ml != lastMono)
        { lastMono = ml; heard.Add("his line: " + ml); dev.Add($"{gameTime:0.0}	say	{ml}"); }
        var capF = typeof(GameFlow).GetField("captions", NP);
        if (capF != null && capF.GetValue(flow) is System.Collections.IEnumerable caps)
            foreach (var c in caps)
            {
                var tf = c.GetType().GetField("Item1"); if (tf == null) continue;
                var t = tf.GetValue(c) as string;
                if (!string.IsNullOrEmpty(t) && capsSeen.Add(t + "@" + c.GetHashCode())) { heard.Add("caption: " + t); dev.Add($"{gameTime:0.0}	caption	{t}"); }
            }
    }

    public static string Do(string cmd)
    {
        if (inst == null) return "call AgentPlay.Begin() first";
        if (inst.busy) return "busy";
        if (inst.insp == null) inst.Grab();      // the scene reloads after an ending
        Commands++;
        inst.dev.Add($"{inst.gameTime:0.0}\tcmd\t{cmd}\t{inst.walker.transform.position.x:0.00},{inst.walker.transform.position.z:0.00}");
        inst.StartCoroutine(inst.Exec(cmd.Trim()));
        return "ok";
    }

    // several commands separated by ';' one after another (for the developer's own captures, not the blind agent)
    public static string Seq(string cmds)
    {
        if (inst == null) return "call AgentPlay.Begin() first";
        if (inst.busy) return "busy";
        inst.StartCoroutine(inst.RunSeq(cmds.Split(';')));
        return "ok";
    }

    IEnumerator RunSeq(string[] cmds)
    {
        foreach (var c in cmds)
        {
            if (string.IsNullOrWhiteSpace(c)) continue;
            Commands++;
            yield return Exec(c.Trim());
            busy = true;
        }
        busy = false;
    }

    static Vector2 Px(string x, string y) => new Vector2(float.Parse(x) * UnityEngine.Screen.width, (1f - float.Parse(y)) * UnityEngine.Screen.height);

    IEnumerator Exec(string cmd)
    {
        busy = true;
        var a = cmd.Split(' ');
        switch (a[0])
        {
            case "look":
            {
                float dx = float.Parse(a[1]), dy = a.Length > 2 ? float.Parse(a[2]) : 0f;
                float sens = walker.enabled ? walker.mouseSensitivity : insp.lookSensitivity;
                const int n = 16;
                Time.timeScale = 1f;
                for (int i = 0; i < n; i++) { PlayInput.Set(dx / n / sens, dy / n / sens, 0, 0); yield return null; gameTime += Time.unscaledDeltaTime; }
                yield return Run(0.15f);
                break;
            }
            case "walk":
            {
                float v = float.Parse(a[1]), h = float.Parse(a[2]), s = Mathf.Clamp(a.Length > 3 ? float.Parse(a[3]) : 1f, 0.1f, 6f);
                Time.timeScale = 1f;
                float t0 = Time.realtimeSinceStartup;
                while (Time.realtimeSinceStartup - t0 < s) { PlayInput.Set(0, 0, h, v); yield return null; gameTime += Time.unscaledDeltaTime; }
                yield return Run(0.1f);
                break;
            }
            case "click": PlayInput.Press(0); yield return Run(1.0f); break;
            case "rclick": PlayInput.Press(1); yield return Run(0.9f); break;
            case "esc": PlayInput.PressEscape(); yield return Run(0.6f); break;
            case "key": PlayInput.PressKey((KeyCode)System.Enum.Parse(typeof(KeyCode), a[1])); yield return Run(0.5f); break;
            case "wait": yield return Run(Mathf.Clamp(float.Parse(a[1]), 0.1f, 20f)); break;
            case "clickat":
                PlayInput.SetPointer(Px(a[1], a[2]));
                Time.timeScale = 1f; yield return null;
                PlayInput.Press(0);
                yield return Run(0.6f);
                break;
            case "drag":
            {
                Time.timeScale = 1f;
                PlayInput.SetPointer(Px(a[1], a[2])); yield return null;
                PlayInput.Press(0); PlayInput.Hold(true); yield return null; yield return null;
                for (int i = 3; i + 1 < a.Length; i += 2)
                {
                    var from = PlayInput.MousePosition; var to = Px(a[i], a[i + 1]);
                    for (int k = 1; k <= 10; k++) { PlayInput.SetPointer(Vector2.Lerp(from, to, k / 10f)); yield return null; gameTime += Time.unscaledDeltaTime; }
                }
                PlayInput.Hold(false);
                yield return Run(0.4f);
                break;
            }
            case "shot":
            {
                Time.timeScale = 0f;
                LastShot = $"{Dir}/{++shotN:000}.png";
                yield return new WaitForEndOfFrame();
                UnityEngine.ScreenCapture.CaptureScreenshot(LastShot);
                yield return null; yield return null; yield return null;
                break;
            }
            default: Debug.LogWarning("AgentPlay: unknown command " + cmd); break;
        }
        Time.timeScale = 0f;
        busy = false;
        File.WriteAllLines(Dir + "/dev_log.tsv", dev);
    }

    // the words a player can read on screen right now (crosshair label, captions, his line, what is in hand, panel)
    public static string Screen()
    {
        if (inst == null) return "not started";
        if (inst.insp == null) inst.Grab();
        var i = inst.insp;
        var lines = new List<string> { $"game time {inst.gameTime:0} s, commands {Commands}" };
        if (i.Aimed != null && i.enabled)
        {
            var act = i.ActionFor(i.Aimed, out _, out _, out _);
            if (i.Held != null) act = "";
            lines.Add("crosshair: " + i.Aimed.label + (string.IsNullOrEmpty(act) ? "" : "   [좌클릭] " + act));
        }
        if (i.Current != null) lines.Add("view: close look (우클릭: 돌아가기)");
        if (i.Held != null) lines.Add("in hand: " + i.Held.label + " (우클릭: 제자리에 두기)");
        var capF = typeof(GameFlow).GetField("captions", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
        if (capF != null && capF.GetValue(inst.flow) is System.Collections.IEnumerable caps)
            foreach (var c in caps) { var tf = c.GetType().GetField("Item1"); if (tf != null) lines.Add("caption: " + tf.GetValue(c)); }
        var monoF = typeof(GameFlow).GetField("monoLine", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
        var monoA = typeof(GameFlow).GetField("monoAlpha", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
        if (monoF != null && (float)monoA.GetValue(inst.flow) > 0.05f) lines.Add("his line: " + monoF.GetValue(inst.flow));
        var objF = typeof(GameFlow).GetField("objShown", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
        var objA = typeof(GameFlow).GetField("objAlpha", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
        if (objF != null && objF.GetValue(inst.flow) is string obj && (float)objA.GetValue(inst.flow) > 0.05f && !inst.flow.OverlayUp) lines.Add("top left: " + obj);
        if (inst.heard.Count > 0) { lines.Add("shown since your last look: " + string.Join(" / ", inst.heard)); inst.heard.Clear(); }
        if (MiniPuzzles.Open) lines.Add("panel open: " + MiniPuzzles.Instance.Current + " (see the screenshot)");
        if (inst.flow.OverlayUp && !MiniPuzzles.Open) lines.Add("(an overlay is on screen: title / date card / fade / ending)");
        return string.Join("\n", lines);
    }

    public static string Summary() => inst == null ? "" :
        $"game time {inst.gameTime:0} s, wall {Time.realtimeSinceStartup - inst.wall0:0} s, commands {Commands}, ending {(typeof(GameFlow).GetField("lastEnding", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static).GetValue(null))}";
}
