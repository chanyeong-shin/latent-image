using UnityEngine;

// Every game script reads the player's mouse and keys through here instead of UnityEngine.Input, so a scripted
// player (Dev/HumanPlaytest, 2026-11-24) can play through the same code paths a person does: mouse deltas turn the
// head, movement axes walk the CharacterController, button presses click. When Scripted is false it is just Input.
// 2026-11-24 (puzzle panels): the pointer position and a held button too, so panels are clicked and dragged at real
// screen positions by a person and by the scripted player alike.
public static class PlayInput
{
    public static bool Scripted;
    // values a script sets during frame f are what the game reads in frame f+1 (coroutines run after Update)
    static int frame = -10;
    static float mx, my, h, v;
    static bool down0, down1, esc;
    static readonly System.Collections.Generic.HashSet<KeyCode> keys = new System.Collections.Generic.HashSet<KeyCode>();
    static Vector2 pointer;      // scripted pointer, screen pixels from the bottom left like Input.mousePosition
    static bool held0;           // scripted left button held (drags)

    public static void Set(float mouseX, float mouseY, float horizontal, float vertical)
    {
        Fresh(); mx = mouseX; my = mouseY; h = horizontal; v = vertical;
    }
    public static void Press(int button) { Fresh(); if (button == 0) down0 = true; else down1 = true; }
    public static void PressEscape() { Fresh(); esc = true; }
    public static void PressKey(KeyCode k) { Fresh(); keys.Add(k); }
    public static void SetScroll(float notches) { Fresh(); sc = notches; }
    static float sc;
    // 2026-11-30 (user: "뭘 감는 액션은 스크롤로도 되면 좋겠음"): the wheel, in notches (+ away from the player)
    public static float Scroll => Scripted ? (Live ? sc : 0f) : Input.mouseScrollDelta.y;
    public static void SetPointer(Vector2 screenFromBottomLeft) => pointer = screenFromBottomLeft;
    public static void Hold(bool on) => held0 = on;

    static void Fresh()
    {
        if (frame == Time.frameCount) return;
        frame = Time.frameCount; mx = my = h = v = sc = 0; down0 = down1 = esc = false; keys.Clear();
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
    public static bool GetMouseButton(int b) => Scripted ? b == 0 && held0 : Input.GetMouseButton(b);
    public static bool GetKeyDown(KeyCode k) => Scripted ? Live && ((k == KeyCode.Escape && esc) || keys.Contains(k)) : Input.GetKeyDown(k);
    public static Vector2 MousePosition => Scripted ? pointer : (Vector2)Input.mousePosition;
    // the same point in GUI coordinates (top left origin), for hit tests against OnGUI rects
    public static Vector2 GuiPointer { get { var p = MousePosition; return new Vector2(p.x, Screen.height - p.y); } }
}
