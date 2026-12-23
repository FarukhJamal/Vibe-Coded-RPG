using UnityEngine;
namespace EB
{
    /// Code-built particle systems for fireflies, petals, embers, mist.
    public static class Ambient
    {
        public static Material Mat(int shape, bool add, Color tint, float soft = .5f) { var m = new Material(Shader.Find("EB/Particle")); m.SetFloat("_Shape", shape); m.SetFloat("_Add", add ? 1 : 0); m.SetColor("_Tint", tint); m.SetFloat("_Soft", soft); return m; }
        public static ParticleSystem Make(Transform parent, Vector3 pos, Vector3 box, int max, float rate, float life, Vector2 size, Color col, Material mat, Vector3 vel, float turb, float spin = 0)
        {
            var g = new GameObject("Motes"); g.transform.SetParent(parent, false); g.transform.localPosition = pos; var p = g.AddComponent<ParticleSystem>(); p.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear); var m = p.main; m.duration = 10; m.loop = true; m.prewarm = true; m.maxParticles = max; m.startLifetime = new ParticleSystem.MinMaxCurve(life * .7f, life * 1.3f); m.startSize = new ParticleSystem.MinMaxCurve(size.x, size.y); m.startSpeed = 0; m.startColor = col; m.simulationSpace = ParticleSystemSimulationSpace.World; if (spin > 0) m.startRotation = new ParticleSystem.MinMaxCurve(0, 6.28f);
            var e = p.emission; e.rateOverTime = rate; var s = p.shape; s.shapeType = ParticleSystemShapeType.Box; s.scale = box; var v = p.velocityOverLifetime; v.enabled = true; v.space = ParticleSystemSimulationSpace.World; v.x = new ParticleSystem.MinMaxCurve(vel.x * .6f, vel.x * 1.4f); v.y = new ParticleSystem.MinMaxCurve(vel.y * .6f, vel.y * 1.4f); v.z = new ParticleSystem.MinMaxCurve(vel.z * .6f, vel.z * 1.4f);
            var n = p.noise; n.enabled = turb > 0; n.strength = turb; n.frequency = .25f; n.scrollSpeed = .2f; n.quality = ParticleSystemNoiseQuality.Low; var c = p.colorOverLifetime; c.enabled = true; var gr = new Gradient(); gr.SetKeys(new[] { new GradientColorKey(Color.white, 0), new GradientColorKey(Color.white, 1) }, new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(1, .2f), new GradientAlphaKey(1, .75f), new GradientAlphaKey(0, 1) }); c.color = gr;
            if (spin > 0) { var r = p.rotationOverLifetime; r.enabled = true; r.z = new ParticleSystem.MinMaxCurve(-spin, spin); } var rd = g.GetComponent<ParticleSystemRenderer>(); rd.sharedMaterial = mat; rd.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; p.Play(); return p;
        }
        public static void Mist(Transform root, Vector3 at, float w) { Make(root, at, new Vector3(w, .5f, w * .6f), 40, 9, 3.4f, new(1.6f, 3.6f), new Color(.85f, 1, .97f, .3f), Mat(4, false, Color.white, 1.2f), new Vector3(0, .5f, 0), .3f, .3f); }
        /// follows the camera so the air always feels alive
        public static GameObject Region(Transform root, Palette p)
        {
            var g = new GameObject("Air"); g.transform.SetParent(root); g.AddComponent<FollowCamera>(); var c = Atmosphere.Hex(p.moteColor);
            if (p.motes == "firefly") Make(g.transform, new(0, 1.5f, 0), new(46, 6, 46), 170, 26, 6, new(.05f, .13f), new Color(c.r, c.g, c.b, .9f), Mat(0, true, Color.white * 3.2f), new Vector3(.15f, .12f, .1f), .5f);
            if (p.motes == "ember") Make(g.transform, new(0, 2, 0), new(46, 10, 46), 260, 60, 4.5f, new(.04f, .12f), new Color(c.r, c.g, c.b, .9f), Mat(0, true, Color.white * 4f), new Vector3(.5f, 1.1f, .3f), .9f);
            if (p.motes == "snow") Make(g.transform, new(0, 7, 0), new(50, 12, 50), 500, 80, 6.5f, new(.05f, .12f), new Color(c.r, c.g, c.b, .85f), Mat(0, false, Color.white * 1.6f), new Vector3(.7f, -1.3f, .4f), .5f);
            if (p.petals) Make(g.transform, new(0, 6, 0), new(48, 9, 48), 240, 30, 8, new(.1f, .2f), new Color(1, .74f, .85f, 1), Mat(1, false, Color.white * 1.3f), new Vector3(1.1f, -.75f, .7f), .8f, 2.6f);
            Make(g.transform, new(0, .6f, 0), new(70, 1.6f, 70), 46, 4, 11, new(7, 13), new Color(1, 1, 1, .075f), Mat(4, false, Atmosphere.Hex(p.fogSun), 2.5f), new Vector3(.4f, .03f, .3f), .1f, .05f); return g;
        }
    }
    public class FollowCamera : MonoBehaviour { void LateUpdate() { var c = Camera.main; if (c) transform.position = c.transform.position + c.transform.forward * 12 - Vector3.up * 1.5f; } }
}
