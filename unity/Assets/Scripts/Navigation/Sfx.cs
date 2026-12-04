using System.Collections.Generic;
using UnityEngine;

// The game's first sounds (2026-11-28, B-3 vertical slice). Clips are synthesised stand-ins in Resources/Audio
// (assets/concept/memory_sounds.py), loaded by name. Three voices: the present room (fan loop, muffled during a memory),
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

    // ---- 3판: sounds that go on (the fan, the timer, his breath, the ringing, the radio upstairs), several at once.
    // Each has its own voice; Loop() sets the loudness it should have and Tick() (every frame, from Flow3) moves it
    // there over `fade` seconds. Loudness 0: it fades out and stops.
    class LoopVoice { public AudioSource src; public float want, fade = 0.5f; }
    static readonly Dictionary<string, LoopVoice> loops = new Dictionary<string, LoopVoice>();
    public static void Loop(string name, float volume, float fade = 0.5f)
    {
        Ensure();
        if (!loops.TryGetValue(name, out var v) || v.src == null)
        {
            if (volume <= 0f) return;
            var c = Clip(name); if (c == null) return;
            var go = new GameObject("Loop_" + name);
            // 2026-12-04: music (bgm_*) lives through the scene reload between an ending and the title (the hope
            // song plays on into the title); other loops stay with the room
            if (name.StartsWith("bgm_")) Object.DontDestroyOnLoad(go); else go.transform.SetParent(host.transform, false);
            v = new LoopVoice { src = go.AddComponent<AudioSource>() };
            v.src.clip = c; v.src.loop = true; v.src.playOnAwake = false; v.src.spatialBlend = 0f; v.src.volume = 0f;
            loops[name] = v;
        }
        if ((v.want <= 0f) != (volume <= 0f)) Played?.Invoke((volume > 0f ? "loop+ " : "loop- ") + name, volume, false, true);
        v.want = Mathf.Max(0f, volume); v.fade = Mathf.Max(0.01f, fade);
        if (volume > 0f && !v.src.isPlaying) v.src.Play();
    }
    public static void StopLoop(string name, float fade = 0.05f) => Loop(name, 0f, fade);
    public static void StopAllLoops() { foreach (var k in new List<string>(loops.Keys)) Loop(k, 0f, 0.05f); }
    public static void Tick(float dt)
    {
        foreach (var v in loops.Values)
        {
            if (v.src == null) continue;
            float full = Mathf.Max(v.want, v.src.volume, 0.05f);
            v.src.volume = Mathf.MoveTowards(v.src.volume, v.want, dt / v.fade * full);
            if (v.want <= 0f && v.src.volume <= 0.0005f && v.src.isPlaying) v.src.Stop();
        }
        for (int i = later.Count - 1; i >= 0; i--)
            if (Time.time >= later[i].at) { var l = later[i]; later.RemoveAt(i); if (l.at3d.HasValue) PlayAt(l.name, l.at3d.Value, l.vol); else Play(l.name, l.vol); }
    }
    static readonly List<(float at, string name, float vol, Vector3? at3d)> later = new List<(float, string, float, Vector3?)>();
    public static void PlayIn(float seconds, string name, float volume = 1f, Vector3? at = null) { Ensure(); later.Add((Time.time + seconds, name, volume, at)); }

    public static void Play(string name, float volume = 1f, bool inMemory = false)
    {
        Ensure();
        var c = Clip(name);
        if (c != null) (inMemory ? muffled : clear).PlayOneShot(c, volume);
        Played?.Invoke(name, volume, inMemory, false);
    }

    // a sound from a place in the room (the father outside the steel door, 흐름_재설계 6장: "문 쪽 3D 위치")
    public static void PlayAt(string name, Vector3 at, float volume = 1f)
    {
        Ensure();
        var c = Clip(name);
        if (c == null) return;
        var go = new GameObject("Sfx3D_" + name);
        go.transform.position = at;
        var s = go.AddComponent<AudioSource>();
        s.clip = c; s.volume = volume; s.spatialBlend = 0.85f; s.rolloffMode = AudioRolloffMode.Linear;
        s.minDistance = 1.5f; s.maxDistance = 12f; s.dopplerLevel = 0f;
        s.Play();
        Object.Destroy(go, c.length + 0.2f);
        Played?.Invoke(name, volume, false, false);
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
