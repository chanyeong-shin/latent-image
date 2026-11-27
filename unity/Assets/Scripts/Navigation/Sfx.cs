using System.Collections.Generic;
using UnityEngine;

// The game's first sounds (2026-11-28, B-3 vertical slice). Clips are synthesised stand-ins in Resources/Audio
// (concept/memory_sounds.py), loaded by name. Three voices: the present room (fan loop, muffled during a memory),
// clear one-shots, and muffled one-shots (sounds inside a blurred memory). The master volume is the settings slider
// (AudioListener.volume, GameMenu).
// The spec (B3 제작명세 3-3) asked for an AudioMixer with snapshots; an AudioMixer asset cannot be authored from code
// here, so the "present gets muffled" snapshot is a low-pass filter and a volume fade on the room voice instead.
public static class Sfx
{
    static GameObject host;
    static AudioSource room, clear, muffled;
    static AudioLowPassFilter roomLp;
    static readonly Dictionary<string, AudioClip> clips = new Dictionary<string, AudioClip>();
    static float muffle;
    const float RoomVol = 0.55f;
    public static System.Action<string, float, bool, bool> Played;   // name, volume, in a memory, room voice (dev capture)

    static void Ensure()
    {
        if (host != null) return;
        host = new GameObject("Sfx");
        room = host.AddComponent<AudioSource>();
        room.loop = true; room.playOnAwake = false; room.volume = RoomVol; room.spatialBlend = 0f;
        roomLp = host.AddComponent<AudioLowPassFilter>();
        roomLp.cutoffFrequency = 22000f;
        // the one-shots sit on children so the room's filter does not touch them
        var c = new GameObject("Clear"); c.transform.SetParent(host.transform, false);
        clear = c.AddComponent<AudioSource>(); clear.playOnAwake = false; clear.spatialBlend = 0f;
        var m = new GameObject("Muffled"); m.transform.SetParent(host.transform, false);
        muffled = m.AddComponent<AudioSource>(); muffled.playOnAwake = false; muffled.spatialBlend = 0f;
        var lp = m.AddComponent<AudioLowPassFilter>(); lp.cutoffFrequency = 1400f;
    }

    static AudioClip Clip(string name)
    {
        if (!clips.TryGetValue(name, out var c) || c == null) clips[name] = c = Resources.Load<AudioClip>("Audio/" + name);
        return c;
    }

    public static void Play(string name, float volume = 1f, bool inMemory = false)
    {
        Ensure();
        var c = Clip(name);
        if (c != null) (inMemory ? muffled : clear).PlayOneShot(c, volume);
        Played?.Invoke(name, volume, inMemory, false);
    }

    // the exhaust fan of the opening, on for the rest of the game
    public static void RoomTone(bool on)
    {
        Ensure();
        if (on && !room.isPlaying) { room.clip = Clip("roomtone"); if (room.clip != null) room.Play(); Played?.Invoke("roomtone", RoomVol, false, true); }
        if (!on) room.Stop();
    }

    // 0 = the present as it is, 1 = heard from inside a memory (dull and far)
    public static float Muffle
    {
        get => muffle;
        set
        {
            Ensure();
            muffle = Mathf.Clamp01(value);
            Played?.Invoke("muffle", muffle, false, true);
            roomLp.cutoffFrequency = Mathf.Lerp(22000f, 650f, Mathf.Sqrt(muffle));
            room.volume = RoomVol * Mathf.Lerp(1f, 0.45f, muffle);
        }
    }
}
