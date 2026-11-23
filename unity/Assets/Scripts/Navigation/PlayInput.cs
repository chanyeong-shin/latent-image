using UnityEngine;

// Every game script reads the player's mouse and keys through here instead of UnityEngine.Input, so a scripted
// player (Dev/HumanPlaytest, 2026-11-24) can play through the same code paths a person does: mouse deltas turn the
// head, movement axes walk the CharacterController, button presses click. When Scripted is false it is just Input.
public static class PlayInput
{
    public static bool Scripted;
    // values a script sets during frame f are what the game reads in frame f+1 (coroutines run after Update)
    static int frame = -10;
    static float mx, my, h, v;
    static bool down0, down1, esc;
    static readonly System.Collections.Generic.HashSet<KeyCode> keys = new System.Collections.Generic.HashSet<KeyCode>();

    public static void Set(float mouseX, float mouseY, float horizontal, float vertical)
    {
        Fresh(); mx = mouseX; my = mouseY; h = horizontal; v = vertical;
    }
    public static void Press(int button) { Fresh(); if (button == 0) down0 = true; else down1 = true; }
    public static void PressEscape() { Fresh(); esc = true; }
    public static void PressKey(KeyCode k) { Fresh(); keys.Add(k); }

    static void Fresh()
    {
        if (frame == Time.frameCount) return;
        frame = Time.frameCount; mx = my = h = v = 0; down0 = down1 = esc = false; keys.Clear();
    }
    static bool Live => Time.frameCount == frame + 1;

    public static float GetAxis(string name)
    {
        if (!Scripted) return Input.GetAxis(name);
        if (!Live) return 0f;
        switch (name) { case "Mouse X": return mx; case "Mouse Y": return my; case "Horizontal": return h; case "Vertical": return v; }
        return 0f;
    }
    public static float GetAxisRaw(string name) => Scripted ? GetAxis(name) : Input.GetAxisRaw(name);
    public static bool GetMouseButtonDown(int b) => Scripted ? Live && (b == 0 ? down0 : down1) : Input.GetMouseButtonDown(b);
    public static bool GetKeyDown(KeyCode k) => Scripted ? Live && ((k == KeyCode.Escape && esc) || keys.Contains(k)) : Input.GetKeyDown(k);
}
