using UnityEngine;

// flame light in the bucket (ending B)
public class Flicker : MonoBehaviour
{
    Light l;
    float baseI;
    void Awake() { l = GetComponent<Light>(); baseI = l.intensity; }
    void Update() { l.intensity = baseI * (0.75f + 0.25f * Mathf.PerlinNoise(Time.time * 8f, 0f) + 0.1f * Mathf.Sin(Time.time * 23f)); }
}
