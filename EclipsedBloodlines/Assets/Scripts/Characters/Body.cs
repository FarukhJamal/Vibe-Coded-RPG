using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace EB
{
    [System.Serializable] public class ClipInfo { public string name; public float len, h0, h1, move, spd; public bool loop; }
    [System.Serializable] class ClipFile { public ClipInfo[] clips; }
    /// Anything that can be animated by the combat layer: people, beasts, wisps.
    public abstract class Body : MonoBehaviour
    {
        static Dictionary<string, ClipInfo> info; public static Dictionary<string, ClipInfo> Info { get { if (info == null) { info = new(); foreach (var f in new[] { "anim", "anim_beast" }) foreach (var c in JsonUtility.FromJson<ClipFile>(Resources.Load<TextAsset>(f).text).clips) info[c.name] = c; } return info; } }
        public Animation anim; public Material mat; public string baseClip = "", action = ""; public bool hold; protected float actionEnd; float flash; Color flashCol; public abstract float Height { get; }
        protected virtual string Map(string n) => n; public ClipInfo Clip(string n) => Info.TryGetValue(Map(n), out var i) ? i : Info["idle"]; public bool Acting => action != ""; public virtual float ActTime => action == "" ? 0 : anim[action].time;
        public virtual void Base(string n, float speed = 1, float fade = .16f) { n = Map(n); if (anim[n] == null) return; if (baseClip != n) { baseClip = n; if (action == "") anim.CrossFade(n, fade); } anim[n].speed = speed; }
        public virtual float Act(string n, float speed = 1, float fade = .07f) { n = Map(n); if (anim[n] == null) { Debug.LogError("[EB] no clip " + n); return .3f; } var st = anim[n]; st.speed = speed; st.time = 0; if (action == n) anim.Rewind(n); action = n; anim.CrossFade(n, fade); actionEnd = Time.time + st.length / speed; hold = false; return st.length / speed; }
        public virtual void ActSpeed(float s) { if (action == "") return; var st = anim[action]; st.speed = s; actionEnd = Time.time + Mathf.Max(0, st.length - st.time) / Mathf.Max(.01f, s); }
        public virtual void EndAct(float fade = .15f) { if (action == "") return; action = ""; hold = false; if (baseClip != "") anim.CrossFade(baseClip, fade); }
        protected void TickActions() { if (action != "" && !hold && Time.time >= actionEnd - .1f && !Info[action].loop) EndAct(); if (flash > 0) { flash -= Time.unscaledDeltaTime * 9; var f = flashCol; f.a = Mathf.Clamp01(flash) * flashCol.a; mat.SetColor("_Hit", f); } }
        public void Flash(Color c, float t = 1) { flashCol = c; flash = t; if (mat) mat.SetColor("_Hit", c); }
        public void Crack(Color c, float k) { if (!mat) return; c.a = k; mat.SetColor("_Crack", c); }
        public void Dissolve(float k, Color edge) { mat.SetFloat("_Dissolve", k); mat.SetColor("_Edge", edge); }
    }
    /// Wolves, foxes and other four-legged spirits.
    public class BeastRig : Body
    {
        public Look look; Texture2D pal; public override float Height => 1.05f * transform.localScale.y; Transform[] tail; float tt;
        protected override string Map(string n) => n.StartsWith("b_") ? n : n.StartsWith("idle") ? "b_idle" : n.StartsWith("run") || n.StartsWith("sprint") ? "b_run" : n.StartsWith("walk") || n.StartsWith("strafe") ? "b_walk" : n is "hit" or "hit_b" or "stagger" or "knock" ? "b_hit" : n is "death" ? "b_death" : n is "leap" ? "b_pounce" : "b_howl";
        public static BeastRig Create(Look l, float scale, Transform parent = null)
        {
            var g = Instantiate(Catalog.Prefab("beast_wolf"), parent); g.name = "Beast"; var holder = new GameObject("BeastRig"); if (parent) holder.transform.SetParent(parent, false); g.transform.SetParent(holder.transform, false); holder.transform.localScale = Vector3.one * scale; var r = holder.AddComponent<BeastRig>(); r.look = l; r.mat = new Material(Catalog.Mat("toon")); r.pal = PaletteBuilder.Build(l); r.mat.SetTexture("_Pal", r.pal);
            foreach (var s in g.GetComponentsInChildren<SkinnedMeshRenderer>()) { s.sharedMaterials = Enumerable.Repeat(r.mat, s.sharedMaterials.Length).ToArray(); s.gameObject.layer = 9; s.localBounds = new Bounds(Vector3.zero, Vector3.one * 3); } var ar = g.transform.Find("Rig"); r.anim = (ar ? ar : g.transform).gameObject.AddComponent<Animation>(); r.anim.playAutomatically = false; r.anim.cullingType = AnimationCullingType.AlwaysAnimate;
            foreach (var c in Catalog.I.clips.Where(c => c.build == "wolf")) { r.anim.AddClip(c.clip, c.name); r.anim[c.name].wrapMode = Info[c.name].loop ? WrapMode.Loop : WrapMode.ClampForever; } r.Base("idle"); r.anim.Play("b_idle"); return r;
        }
        void LateUpdate() => TickActions();
        void OnDestroy() { Destroy(mat); Destroy(pal); }
    }
    /// A drifting mask spirit; all motion is procedural.
    public class WispRig : Body
    {
        public Look look; Texture2D pal; Transform m; float t, at, al; Vector3 last; public override float Height => 1.7f; public override float ActTime => at;
        public static WispRig Create(Look l, float scale, Transform parent = null)
        {
            var h = new GameObject("WispRig"); if (parent) h.transform.SetParent(parent, false); h.transform.localScale = Vector3.one * scale; var g = Instantiate(Catalog.Prefab("wisp"), h.transform); var r = h.AddComponent<WispRig>(); r.m = g.transform; r.look = l; r.mat = new Material(Catalog.Mat("toon")); r.pal = PaletteBuilder.Build(l); r.mat.SetTexture("_Pal", r.pal); foreach (var s in g.GetComponentsInChildren<MeshRenderer>()) { s.sharedMaterials = Enumerable.Repeat(r.mat, s.sharedMaterials.Length).ToArray(); s.gameObject.layer = 9; } r.t = Random.value * 9; return r;
        }
        public override void Base(string n, float speed = 1, float fade = .16f) => baseClip = n;
        public override float Act(string n, float speed = 1, float fade = .07f) { var i = Clip(n); action = n; at = 0; al = speed; actionEnd = Time.time + i.len / speed; return i.len / speed; }
        public override void ActSpeed(float s) { al = s; actionEnd = Time.time + Mathf.Max(0, Clip(action).len - at) / Mathf.Max(.01f, s); }
        public override void EndAct(float fade = .15f) => action = "";
        void LateUpdate()
        {
            t += Time.deltaTime; at += Time.deltaTime * al; var v = Time.deltaTime > 0 ? (transform.position - last) / Time.deltaTime : Vector3.zero; last = transform.position; var lv = transform.InverseTransformDirection(v); float k = action == "" ? 0 : Mathf.Sin(Mathf.Clamp01(at / Mathf.Max(.1f, Clip(action).len)) * Mathf.PI); float fall = action == "death" ? Mathf.Clamp01(at) : 0;
            m.localPosition = new Vector3(Mathf.Sin(t * 1.3f) * .07f, 1.35f + Mathf.Sin(t * 2.1f) * .09f + (action is "hit" ? 0 : k * .15f) - fall * 1.1f, k * (action.StartsWith("hit") || action == "stagger" ? -.25f : .3f)); m.localRotation = Quaternion.Slerp(m.localRotation, Quaternion.Euler(Mathf.Clamp(lv.z * 5, -30, 34) + k * -18 + fall * 70, Mathf.Sin(t * .9f) * 6, Mathf.Clamp(-lv.x * 6, -25, 25) + Mathf.Sin(t * 1.7f) * 4), Time.deltaTime * 8); TickActions();
        }
        void OnDestroy() { Destroy(mat); Destroy(pal); }
    }
}
