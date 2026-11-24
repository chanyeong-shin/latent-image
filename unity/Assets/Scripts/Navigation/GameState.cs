using System;
using System.Collections.Generic;
using UnityEngine;

// Puzzle progress as named flags ("desk_drawer_open", "filter_amber", ...). Set by UseTarget effects,
// read by uses that need an earlier step ("needs") and by later act / ending logic.
public static class GameState
{
    static readonly HashSet<string> flags = new HashSet<string>();
    public static event Action<string> Changed;

    public static bool Has(string flag) => string.IsNullOrEmpty(flag) || flags.Contains(flag);

    public static void Set(string flag)
    {
        if (string.IsNullOrEmpty(flag) || !flags.Add(flag)) return;
        Debug.Log("GameState: " + flag);
        Changed?.Invoke(flag);
    }

    // a state that can end again (what the measuring cylinder holds right now)
    public static void Unset(string flag) => flags.Remove(flag);

    public static IEnumerable<string> All => flags;

    public static void Clear() => flags.Clear();

    // a one-off signal that is not remembered (opening the safe dial again)
    public static void Raise(string evt) => Changed?.Invoke(evt);

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    static void ResetOnPlay() => flags.Clear();   // enter-play-mode without domain reload keeps statics
}

// Act light rigs at runtime (same as the editor's BuildDarkroomScene.SetAct): one child of "Lights" per act.
public static class ActRig
{
    public static string Current { get; private set; }

    public static void Set(string act)
    {
        var root = GameObject.Find("Lights");
        if (root == null) return;
        foreach (Transform t in root.transform) t.gameObject.SetActive(t.name == act);
        Current = act;
        // 2026-11-24 v0.5 playtest: the intro leaves the door open for the player to shut, but this closed it again
        // as the opening's lights came on, so "문부터 닫자" was said in front of a shut door. The door is left alone
        // until the player has shut it.
        if (act == "Act0_Darkness" && GameState.Has("intro_done") && !GameState.Has("door_shut")) return;
        var leaf = GameObject.Find("R04_door_leaf");     // act 4: the steel door stands ajar
        if (leaf != null) leaf.transform.localRotation = Quaternion.Euler(0f, act == "Act4_Dawn" ? 25f : 0f, 0f);
        var seal = GameObject.Find("R04_door_seal");
        if (seal != null) seal.SetActive(act != "Act4_Dawn");
    }
}
