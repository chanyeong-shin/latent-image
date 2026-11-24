using System.Collections;
using System.IO;
using UnityEngine;

// Dev (2026-11-24, user: "처음 복도에서 그림자가 깜빡거려"): start the game and capture the intro on the stairs.
//   IntroFrames.Run()        every 0.1 s for 6 s while the intro plays
//   IntroFrames.RunStill(s)  at s seconds into the intro the world is frozen (camera still) and 24 consecutive
//                            rendered frames are captured: anything that changes between them flickers on its own
// -> Assets/Screenshots/intro_frames/
public class IntroFrames : MonoBehaviour
{
    public static bool Done;
    float still = -1;
    public static void Run() { Done = false; new GameObject("IntroFrames").AddComponent<IntroFrames>(); }
    public static void RunStill(float s) { Done = false; new GameObject("IntroFrames").AddComponent<IntroFrames>().still = s; }
    // at s seconds the intro goes on in slow motion (x0.25) and 40 consecutive rendered frames are captured: smooth
    // movement changes a frame little by little, flicker jumps back and forth between neighbours
    public static void RunMotion(float s) { Done = false; var f = new GameObject("IntroFrames").AddComponent<IntroFrames>(); f.still = s; f.motion = true; }
    bool motion;

    IEnumerator Start()
    {
        Application.runInBackground = true;
        var flow = GameObject.Find("Player").GetComponent<GameFlow>();
        var dir = "Assets/Screenshots/intro_frames";
        Directory.CreateDirectory(dir);
        foreach (var f in Directory.GetFiles(dir, "*.png")) File.Delete(f);
        flow.StartGame();
        if (still > 0)
        {
            yield return new WaitForSeconds(still);
            Time.timeScale = motion ? 0.25f : 0f;
            for (int i = 0; i < (motion ? 40 : 24); i++)
            {
                yield return new WaitForEndOfFrame();
                ScreenCapture.CaptureScreenshot($"{dir}/s{i:000}.png");
                if (!motion) { yield return null; yield return null; }
            }
            Time.timeScale = 1f;
        }
        else
        {
            yield return new WaitForSeconds(0.9f);
            for (int i = 0; i < 60; i++)
            {
                yield return new WaitForEndOfFrame();
                ScreenCapture.CaptureScreenshot($"{dir}/{i:000}.png");
                yield return new WaitForSeconds(0.1f);
            }
        }
        Done = true;
        Destroy(gameObject);
    }
}
