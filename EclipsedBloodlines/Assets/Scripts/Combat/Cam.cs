using UnityEngine;
using UnityEngine.Rendering.Universal;
namespace EB
{
    /// Third-person orbit camera: collision, target framing, trauma-based shake and simple cinematics.
    public class Cam : MonoBehaviour
    {
        public static Cam I; public Camera cam; public Combatant follow; public float yaw, pitch = 12, want = 5.2f; public float aim; float dist = 5, trauma, fovKick; Vector3 pivot, pv; public Transform cineLook; public Vector3 cinePos; public float cineFov = 40, cine; Vector3 cp; Quaternion cr; public Vector3 cineAt; public bool cining;
        void Awake() { I = this; cam = GetComponent<Camera>(); if (!cam) cam = gameObject.AddComponent<Camera>(); gameObject.tag = "MainCamera"; cam.allowHDR = true; cam.farClipPlane = 420; cam.nearClipPlane = .12f; var ad = cam.GetUniversalAdditionalCameraData(); ad.renderPostProcessing = true; ad.requiresDepthOption = CameraOverrideOption.On; ad.requiresColorOption = CameraOverrideOption.On; ad.antialiasing = AntialiasingMode.SubpixelMorphologicalAntiAliasing; if (!GetComponent<AudioListener>()) gameObject.AddComponent<AudioListener>(); }
        public static void Shake(float a) { if (I) I.trauma = Mathf.Min(1, I.trauma + a * Settings.S.shake); } public static void Kick(float f) { if (I) I.fovKick = f; }
        public void Snap(float y) { yaw = y; pitch = 12; if (follow) pivot = follow.Pos + Vector3.up * follow.Tall * .82f; dist = want; Place(1); }
        public Quaternion Flat => Quaternion.Euler(0, yaw, 0);
        public void Cine(Vector3 pos, Vector3 at, float fov = 38) { cinePos = pos; cineAt = at; cineFov = fov; cining = true; } public void EndCine() => cining = false; public void CutCine() { cine = cining ? 1 : 0; if (cining) { cp = cinePos; var q = cineAt - cinePos; cr = Quaternion.LookRotation(q.sqrMagnitude > .01f ? q : Vector3.forward); } }
        void LateUpdate() => Place(Time.unscaledDeltaTime);
        void Place(float dt)
        {
            dt = Mathf.Min(dt, .05f); bool live = !Clock.Paused; if (follow)
            {
                var f = follow; if (!Inp.Free && live && !cining) { var l = Inp.Look; yaw += l.x * 2.4f; pitch = Mathf.Clamp(pitch - l.y * 1.9f, -28, 68); want = Mathf.Clamp(want - Inp.Zoom * 4, 2.6f, 8.5f); }
                if (f is Player p && p.locked && live && !cining) { var d = p.locked.Mid - pivot; float ty = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; yaw = Mathf.LerpAngle(yaw, ty, dt * 5.5f); float el = Mathf.Clamp(-Mathf.Atan2(d.y, new Vector2(d.x, d.z).magnitude) * Mathf.Rad2Deg * .5f + 13, 4, 38); pitch = Mathf.Lerp(pitch, el, dt * 3.5f); }
                var goal = f.Pos + Vector3.up * f.Tall * .82f; pivot.x = Mathf.Lerp(pivot.x, goal.x, 1 - Mathf.Exp(-dt * 16)); pivot.z = Mathf.Lerp(pivot.z, goal.z, 1 - Mathf.Exp(-dt * 16)); pivot.y = Mathf.Lerp(pivot.y, goal.y, 1 - Mathf.Exp(-dt * 9)); if ((pivot - goal).sqrMagnitude > 36) pivot = goal;
            }
            var rot = Quaternion.Euler(pitch, yaw, 0); aim = Mathf.MoveTowards(aim, follow is Player { Aiming: true, locked: null } && live && !cining ? 1 : 0, dt * 6); float big = follow && follow is Player q && q.locked && q.locked.Tall > 2.2f ? 1.6f : 0, w = Mathf.Lerp(want + big, 2.3f, aim); var side = rot * Vector3.right * Mathf.Lerp(.42f, 1f, aim); var o = pivot + side * .6f; float hit = w; if (Physics.SphereCast(o, .22f, rot * Vector3.back, out var h, w, Combatant.World, QueryTriggerInteraction.Ignore)) hit = Mathf.Max(.7f, h.distance); dist = hit < dist ? hit : Mathf.Lerp(dist, hit, dt * 4); var pos = o + rot * Vector3.back * dist; pos.y = Mathf.Max(pos.y, Fx.Ground(pos.x, pos.z) + .3f);
            cine = Mathf.MoveTowards(cine, cining ? 1 : 0, dt * 1.7f); if (cining) { var cq = Quaternion.LookRotation((cineAt - cinePos).sqrMagnitude > .01f ? cineAt - cinePos : Vector3.forward); if (cine < .05f) { cp = cinePos; cr = cq; } cp = Vector3.Lerp(cp, cinePos, dt * 3.2f); cr = Quaternion.Slerp(cr, cq, dt * 3.2f); }
            float k = cine * cine * (3 - 2 * cine); trauma = Mathf.Max(0, trauma - dt * 1.9f); float s = trauma * trauma, t = Time.unscaledTime * 24; var sh = new Vector3(Mathf.PerlinNoise(t, 1) - .5f, Mathf.PerlinNoise(t, 7) - .5f, Mathf.PerlinNoise(t, 13) - .5f); if (!live) sh = Vector3.zero; transform.position = Vector3.Lerp(pos, cp, k) + transform.rotation * sh * s * .5f; transform.rotation = Quaternion.Slerp(rot, cr, k) * Quaternion.Euler(sh * s * 5);
            fovKick = Mathf.Lerp(fovKick, 0, dt * 3); cam.fieldOfView = Mathf.Lerp(Settings.S.fov + fovKick - aim * 12, cineFov, k);
            if (follow) { Shader.SetGlobalVector("_EBPlayer", new Vector4(follow.Pos.x, follow.Pos.y, follow.Pos.z, .9f)); if (follow.body && follow.body.mat) follow.body.mat.SetFloat("_Fade", Mathf.Lerp(Mathf.Clamp01((1.5f - dist) / .7f), 0, k)); }
        }
    }
}
