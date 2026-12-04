using UnityEngine;

// Free first-person walking: WASD + mouse look, slow pace for a small darkroom.
// Disabled by InspectController while the camera is in a framed inspect view.
[RequireComponent(typeof(CharacterController))]
public class PlayerWalker : MonoBehaviour
{
    public Transform head;              // camera, child of this object at eye height
    public float walkSpeed = 1.2f;      // m/s, slow and careful
    public float mouseSensitivity = 2.0f;
    public float pitchLimit = 75f;
    public float bobAmount = 0.008f;    // barely-there head bob
    public float bobFrequency = 1.8f;

    CharacterController cc;
    float yaw, pitch, bobPhase, fallSpeed;
    float eyeHeight;

    void Awake()
    {
        cc = GetComponent<CharacterController>();
        // clickable meshes (Hotspot layer) are for clicks only; the body collides with the box colliders
        var hot = LayerMask.NameToLayer("Hotspot");
        if (hot >= 0) Physics.IgnoreLayerCollision(hot, gameObject.layer, true);
        if (head == null) head = GetComponentInChildren<Camera>().transform;
        eyeHeight = head.localPosition.y;
        yaw = transform.eulerAngles.y;
        pitch = NormalizeAngle(head.localEulerAngles.x);
    }

    void OnEnable()
    {
        Cursor.lockState = CursorLockMode.Locked;
        Cursor.visible = false;
    }

    // where the head belongs when nothing else holds the camera (Flow3's framed shots come back to this)
    public Vector3 HeadRestLocal => new Vector3(0f, eyeHeight, 0f);
    public Quaternion HeadRestLocalRot => Quaternion.Euler(pitch, 0f, 0f);

    // after an inspect view, continue looking where the head was pointing
    public void SyncLookFromHead()
    {
        yaw = transform.eulerAngles.y;
        pitch = NormalizeAngle(head.localEulerAngles.x);
    }

    // put the player somewhere and turn the head towards a point (cutscenes, act starts, tests)
    public void PlaceAndLook(Vector3 feet, Vector3 target)
    {
        cc.enabled = false;
        transform.position = feet;
        cc.enabled = true;
        var d = target - (feet + Vector3.up * eyeHeight);
        yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg;
        pitch = -Mathf.Atan2(d.y, new Vector2(d.x, d.z).magnitude) * Mathf.Rad2Deg;
        transform.rotation = Quaternion.Euler(0f, yaw, 0f);
        head.localRotation = Quaternion.Euler(pitch, 0f, 0f);
    }

    // 2026-12-01 (user: "상호작용 누르면 이상한 곳으로 카메라 갔다가 상호작용되는 거 여러 곳"): the scripted turns slid the
    // looked-at point in a straight line from one thing to the next. When that line passed close by the eye (turning
    // round to the door behind, stepping up to the prints) the head whipped through 100 degrees in a few frames. Here
    // the gaze turns from one direction to the other at an even pace while the feet move from one place to the other.
    public void PlaceAndLookArc(Vector3 feet0, Vector3 feet1, Vector3 look0, Vector3 look1, float e)
    {
        Vector3 up = Vector3.up * eyeHeight, feet = Vector3.Lerp(feet0, feet1, e);
        Vector3 d0 = look0 - (feet0 + up), d1 = look1 - (feet1 + up);
        if (d0.sqrMagnitude < 1e-4f || d1.sqrMagnitude < 1e-4f) { PlaceAndLook(feet, Vector3.Lerp(look0, look1, e)); return; }
        Vector3 dir = Vector3.Slerp(d0.normalized, d1.normalized, e);
        PlaceAndLook(feet, feet + up + dir * Mathf.Max(0.3f, Mathf.Lerp(d0.magnitude, d1.magnitude, e)));
    }

    // 2026-12-05 (user: "환풍기 먼지를 털거나 했을때 갑자기 감도가 이상해짐", "유사한 이벤트때 다그럼"): while a framed
    // shot hands the view back to the head (about 0.7 s) the mouse turned the head under a camera still gliding and
    // lagging, so the look felt half as fast and late. Flow3 sets this while a framed shot is on; the mouse waits.
    public static bool LookFrozen;

    void Update()
    {
        if (!LookFrozen)
        {
            yaw += PlayInput.GetAxis("Mouse X") * mouseSensitivity;
            pitch = Mathf.Clamp(pitch - PlayInput.GetAxis("Mouse Y") * mouseSensitivity, -pitchLimit, pitchLimit);
        }
        transform.rotation = Quaternion.Euler(0f, yaw, 0f);

        var input = new Vector3(PlayInput.GetAxisRaw("Horizontal"), 0f, PlayInput.GetAxisRaw("Vertical"));
        input = Vector3.ClampMagnitude(input, 1f);
        var move = transform.TransformDirection(input) * walkSpeed;
        fallSpeed = cc.isGrounded ? -0.5f : fallSpeed - 9.81f * Time.deltaTime;
        move.y = fallSpeed;
        cc.Move(move * Time.deltaTime);

        var speed = new Vector2(cc.velocity.x, cc.velocity.z).magnitude;
        bobPhase += speed > 0.1f ? Time.deltaTime * bobFrequency * Mathf.PI * 2f : 0f;
        var bob = speed > 0.1f ? Mathf.Sin(bobPhase) * bobAmount : 0f;
        head.localPosition = new Vector3(0f, eyeHeight + bob, 0f);
        head.localRotation = Quaternion.Euler(pitch, 0f, 0f);
    }

    static float NormalizeAngle(float a) => a > 180f ? a - 360f : a;
}
