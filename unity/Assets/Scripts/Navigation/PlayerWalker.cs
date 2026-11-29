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

    void Update()
    {
        yaw += PlayInput.GetAxis("Mouse X") * mouseSensitivity;
        pitch = Mathf.Clamp(pitch - PlayInput.GetAxis("Mouse Y") * mouseSensitivity, -pitchLimit, pitchLimit);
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
