using System;
using System.Collections.Generic;
using UnityEngine;
namespace EB
{
    /// Hair, coat, front cloth, sleeves, tassels, gourd and fingers of Ren. Runs after the animation.
    /// Every loose part is a chain of joints that wants back to its rest shape, keeps some speed, hangs, and is pushed out by the trousers, the head and the back.
    [DefaultExecutionOrder(200)]
    public class RenCloth : MonoBehaviour
    {
        [Serializable] public class Joint { public string name; public Vector3 at; }
        [Serializable] public class Finger { public string name; public Quaternion open, closed; }
        [Serializable] public class Hold { public string clip; public float l, r; }
        [Serializable] public class Link { public int a, b; public float[] length; }
        [Serializable] public class Chain
        {
            public string name, kind, parent; public float pull, keep, fall, follow, limit; public int over; public Vector3[] rest, outward; public float[] legs, under;
            [NonSerialized] public int par; [NonSerialized] public bool skirt; [NonSerialized] public Transform[] bone; [NonSerialized] public Quaternion[] bind; [NonSerialized] public Vector3[] p, old, goal, hang, from, to, hfrom, hto, pe, pn, pef, pet; [NonSerialized] public float[] len;
        }
        [Serializable] class Data { public Finger[] fingers; public Hold[] holds; public Joint[] joints; public Chain[] chains; public Link[] links; public Vector3 hand; }
        static readonly string[] Legs = { "hips", "thigh.L", "shin.L", "thigh.R", "shin.R" };

        public TextAsset data; public AnimationClip[] moves = { }; public Vector3 wind; [Range(0, 1)] public float gripL = .15f, gripR = .15f; public bool gripFromClip = true;
        Data d; readonly Dictionary<string, Transform> B = new(); Transform[] jt; Quaternion[] jbind; Vector3[] G; Quaternion[] R; readonly Dictionary<string, int> J = new(); int[] leg; Transform[] fin; Quaternion[] finBind; readonly Dictionary<string, Hold> holds = new(); Animation an; float s = 1, carry = 1 / 60f; bool ready; Vector3 lastRoot;
        const int S = 6;

        public Transform Bone(string n) => B.TryGetValue(n, out var t) ? t : null;
        /// middle of the closed hand and the way to the knuckles, for things he holds
        public (Vector3 at, Quaternion turn) Grip(string sd)
        {
            int j = J["hand." + sd]; float m = sd == "L" ? 1 : -1; var h = Vector3.Scale(d.hand, new Vector3(m, 1, 1)); var palm = Vector3.Cross(h, Vector3.forward); if (palm.x * h.x > 0) palm = -palm; var q = jt[j].rotation * Quaternion.Inverse(jbind[j]);
            return (jt[j].position + q * (h * .074f + palm.normalized * .024f) * transform.lossyScale.y, Quaternion.LookRotation(q * Vector3.forward, -(q * h)));
        }
        void Awake()
        {
            d = JsonUtility.FromJson<Data>(data.text); foreach (var t in GetComponentsInChildren<Transform>(true)) B[t.name] = t; an = GetComponentInChildren<Animation>(); if (an) foreach (var c in moves) { var n0 = c.name[(c.name.LastIndexOf('|') + 1)..]; an.AddClip(c, n0); if (Body.Info.TryGetValue(n0, out var ci)) an[n0].wrapMode = ci.loop ? WrapMode.Loop : WrapMode.ClampForever; } var inv = Quaternion.Inverse(transform.rotation); int n = d.joints.Length; jt = new Transform[n]; jbind = new Quaternion[n]; G = new Vector3[n]; R = new Quaternion[n];
            for (int i = 0; i < n; i++) { J[d.joints[i].name] = i; jt[i] = B[d.joints[i].name]; jbind[i] = inv * jt[i].rotation; }
            leg = Array.ConvertAll(Legs, l => J[l]); foreach (var h in d.holds) holds[h.clip] = h; fin = Array.ConvertAll(d.fingers, f => B[f.name]); finBind = Array.ConvertAll(fin, f => inv * f.rotation); done = new Quaternion[fin.Length];
            foreach (var c in d.chains)
            {
                int m = c.rest.Length; c.par = J[c.parent]; c.skirt = c.kind is "coat" or "tab"; c.bone = new Transform[m - 1]; c.bind = new Quaternion[m - 1]; c.len = new float[m - 1]; c.p = new Vector3[m]; c.old = new Vector3[m]; c.goal = new Vector3[m]; c.hang = new Vector3[m]; c.from = new Vector3[m]; c.to = new Vector3[m]; c.hfrom = new Vector3[m]; c.hto = new Vector3[m];
                for (int i = 0; i < m - 1; i++) { c.bone[i] = B[c.name + (i + 1)]; c.bind[i] = inv * c.bone[i].rotation; c.len[i] = (c.rest[i + 1] - c.rest[i]).magnitude; }
                if (c.skirt) { c.pe = new Vector3[m * S]; c.pn = new Vector3[m * S]; c.pef = new Vector3[m * S]; c.pet = new Vector3[m * S]; }
            }
        }
        void OnEnable() => ready = false;
        public void Settle() => ready = false;
        Vector3 At(int j, Vector3 q) => G[j] + R[j] * ((q - d.joints[j].at) * s);
        void Pose()
        {
            s = transform.lossyScale.y; for (int i = 0; i < jt.Length; i++) { G[i] = jt[i].position; R[i] = jt[i].rotation * Quaternion.Inverse(jbind[i]); }
            float apart = Mathf.Clamp(.5f * (Mathf.Abs(Vector3.Dot(G[leg[2]] - G[leg[4]], R[leg[0]] * Vector3.right)) / s - Mathf.Abs(d.joints[leg[2]].at.x - d.joints[leg[4]].at.x)), 0, .10f); // knees apart: the middle cloth sinks between them
            foreach (var c in d.chains)
            {
                int m = c.rest.Length; float sag = c.name == "tabC_" ? apart * s / (m - 1) : 0; for (int i = 0; i < m; i++) c.hto[i] = c.to[i] = At(c.par, c.rest[i]); if (!c.skirt) continue; var move = Vector3.zero;
                for (int i = 0; i < m; i++)
                {
                    Vector3 e = Vector3.zero, no = Vector3.zero; for (int k = 0; k < 5; k++) { float w = c.legs[i * 5 + k]; if (w > 0) { e += At(leg[k], c.rest[i]) * w; no += R[leg[k]] * Vector3.forward * w; } } e -= no.normalized * (sag * i);
                    if (i == 0) { move = e - c.to[0]; c.to[0] = e; } else c.to[i] = Vector3.Lerp(c.to[i] + move, e, c.follow);
                    for (int a = 0; a < S; a++) { Vector3 q = Vector3.zero, o = Vector3.zero; int at = (i * S + a) * 5; for (int k = 0; k < 5; k++) { float w = c.under[at + k]; if (w <= 0) continue; q += At(leg[k], c.rest[i]) * w; o += R[leg[k]] * c.outward[i] * w; } c.pn[i * S + a] = o = o.normalized; c.pet[i * S + a] = q - o * (sag * i); }
                }
            }
        }
        void Keep(Chain c, bool all) { Array.Copy(c.to, c.from, c.to.Length); Array.Copy(c.hto, c.hfrom, c.hto.Length); if (c.skirt) Array.Copy(c.pet, c.pef, c.pet.Length); if (all) { Array.Copy(c.to, c.p, c.p.Length); Array.Copy(c.to, c.old, c.old.Length); } }
        void LateUpdate() => Tick();
        /// deepest skirt joint inside the trousers, for the tests
        public (float gap, float bend, string where) Check()
        {
            float g = 0, b = 0; string w = "";
            foreach (var c in d.chains) for (int i = 1; i < c.p.Length; i++) { b += c.p[i].sqrMagnitude; if (c.skirt) { float x = 9; for (int a = 0; a < S; a++) x = Mathf.Min(x, Vector3.Dot(c.pet[i * S + a] - c.p[i], c.pn[i * S + a])); if (x > g || float.IsNaN(x)) { g = x; w = c.name + i; } } } return (g / s, b, w);
        }
        /// largest error of a joint's length, for the tests
        public float Stretch() { float e = 0; foreach (var c in d.chains) for (int i = 0; i < c.len.Length; i++) e = Mathf.Max(e, Mathf.Abs((c.bone[i].position - (i + 1 < c.bone.Length ? c.bone[i + 1].position : c.p[i + 1])).magnitude - c.len[i] * s)); return e; }
        public void Tick()
        {
            Fingers(); Pose(); float dt = Mathf.Min(Time.deltaTime, .1f); if (!ready || (transform.position - lastRoot).sqrMagnitude > 2.25f * s * s) { ready = true; foreach (var c in d.chains) Keep(c, true); for (int i = 0; i < 40; i++) Step(1 / 60f, 1); } lastRoot = transform.position;
            if (dt > 0) { int n = Mathf.Clamp(Mathf.CeilToInt(dt * 60 - .01f), 1, 6); for (int i = 1; i <= n; i++) Step(dt / n, (float)i / n); foreach (var c in d.chains) Keep(c, false); }
            foreach (var c in d.chains) { var B0 = R[c.par]; for (int i = 0; i < c.bone.Length; i++) { var q = Quaternion.FromToRotation(B0 * (c.rest[i + 1] - c.rest[i]), c.p[i + 1] - c.p[i]) * B0; c.bone[i].SetPositionAndRotation(c.p[i], q * c.bind[i]); } }
        }
        void Fingers()
        {
            float l = gripL, r = gripR; if (gripFromClip && an) { float best = 0; foreach (AnimationState st in an) if (st.enabled && st.weight > best && holds.TryGetValue(st.name, out var h)) { best = st.weight; l = h.l; r = h.r; } }
            float k = 1 - Mathf.Exp(-14 * Time.deltaTime); gripL = Mathf.Lerp(gripL, l, k); gripR = Mathf.Lerp(gripR, r, k); // closing takes a moment
            for (int i = 0; i < fin.Length; i++) { var f = d.fingers[i]; bool left = f.name[^1] == 'L'; var par = fin[i].parent; var up = finBind[i]; int j = J["hand." + f.name[^1]]; var turn = Quaternion.Slerp(f.open, f.closed, ((left ? gripL : gripR) - .15f) / .85f); /* the pose is given in body axes: carried over from the bone above */ var above = par == jt[j] ? jt[j].rotation * Quaternion.Inverse(jbind[j]) : done[i - 1]; done[i] = above * turn; fin[i].rotation = done[i] * up; }
        }
        Quaternion[] done;
        static float Along(Chain c, float y, out int i) { int m = c.len.Length; for (i = 0; i < m - 1 && y < c.rest[i + 1].y; i++) { } return Mathf.Clamp01((c.rest[i].y - y) / (c.rest[i].y - c.rest[i + 1].y)); }
        void Step(float h, float f)
        {
            foreach (var c in d.chains)
            {
                int m = c.rest.Length - 1; float r = h / carry; for (int i = 0; i <= m; i++) { c.goal[i] = Vector3.Lerp(c.from[i], c.to[i], f); c.hang[i] = Vector3.Lerp(c.hfrom[i], c.hto[i], f); } if (c.skirt) for (int i = 0; i < c.pe.Length; i++) c.pe[i] = Vector3.Lerp(c.pef[i], c.pet[i], f);
                var down = Vector3.down - R[c.par] * Vector3.down; c.p[0] = c.goal[0]; float keep = Mathf.Pow(c.keep, h * 60);
                for (int i = 1; i <= m; i++) { var p = c.p[i]; var v = (p - c.old[i]) * (r * keep); c.old[i] = p; p += v + (down * c.fall + wind * (.3f + .7f * i / m)) * (s * h * h); float k = c.pull * (1.25f - .5f * i / m); c.p[i] = Vector3.Lerp(p, c.goal[i], 1 - Mathf.Exp(-k * h * .30f)); }
            }
            carry = h;
            for (int it = 0; it < 2; it++)
            {
                foreach (var l in d.links) { Chain a = d.chains[l.a], b = d.chains[l.b]; for (int i = 1; i < l.length.Length; i++) { var v = b.p[i] - a.p[i]; float n = v.magnitude, L = l.length[i] * s; var e = v * (.5f * (n - Mathf.Clamp(n, L * .72f, L * 1.18f)) / Mathf.Max(n, 1e-6f)); a.p[i] += e; b.p[i] -= e; } }
                foreach (var c in d.chains)
                {
                    Push(c); var Q = R[c.par];
                    for (int i = 1; i < c.p.Length; i++)
                    {
                        var v = (c.p[i] - c.p[i - 1]).normalized; var rest = (c.skirt ? c.goal[i] - c.goal[i - 1] : Q * (c.rest[i] - c.rest[i - 1])).normalized; float lim = c.limit * (c.skirt ? .6f : 1), a = Vector3.Angle(v, rest); if (a > lim) v = Vector3.Slerp(rest, v, lim / a); c.p[i] = c.p[i - 1] + v * (c.len[i - 1] * s);
                    }
                }
            }
        }
        void Push(Chain c)
        {
            if (c.skirt)
            {
                var o = c.over >= 0 ? d.chains[c.over] : null; var H = R[c.par];
                for (int i = 1; i < c.p.Length; i++)
                {
                    var p = c.p[i]; for (int a = 0; a < S; a++) { var n = c.pn[i * S + a]; float g = Vector3.Dot(c.pe[i * S + a] - p, n) + (c.kind == "tab" ? .014f : .004f) * s; if (g > 0) p += n * g; }
                    if (o != null) { var n = H * c.outward[i]; float t = Along(o, c.rest[i].y, out int k), g = Vector3.Dot(Vector3.Lerp(o.p[k] - o.hang[k], o.p[k + 1] - o.hang[k + 1], t) - (p - c.hang[i]), n); if (g > 0) p += n * g; } c.p[i] = p;
                }
                return;
            }
            switch (c.kind)
            {
                case "pony": for (int i = 1; i < c.p.Length; i++) { Ball(c, i, J["head"], new Vector3(0, .095f, .012f), .112f); Ball(c, i, J["chest"], new Vector3(0, .165f, -.005f), .135f); } break;
                case "sleeve": { int j = J["spine"]; for (int i = 1; i < c.p.Length; i++) { var l = Quaternion.Inverse(R[j]) * (c.p[i] - G[j]) / s; float z = l.z - .01f, e = Mathf.Sqrt(l.x * l.x / (.175f * .175f) + z * z / (.135f * .135f)); if (e < 1 && l.y > -.35f && l.y < .30f) { e = Mathf.Max(e, .05f); c.p[i] = G[j] + R[j] * (new Vector3(l.x / e, l.y, z / e + .01f) * s); } } break; }
                default: { var l = Quaternion.Inverse(R[c.par]) * (c.p[1] - G[c.par]) / s; float r = c.rest[1].z - d.joints[c.par].at.z; if (l.z * Mathf.Sign(r) < Mathf.Abs(r)) { l.z = r; c.p[1] = G[c.par] + R[c.par] * (l * s); } break; }
            }
        }
        void Ball(Chain c, int i, int j, Vector3 at, float r) { var o = G[j] + R[j] * (at * s); var v = c.p[i] - o; float n = v.magnitude; if (n < r * s) c.p[i] = o + v * (r * s / Mathf.Max(n, 1e-6f)); }
    }
}
