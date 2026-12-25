using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace EB
{
    /// Merges the chosen Blender parts into a single skinned mesh, drives clips, blinking, springs and weapons.
    public class CharacterRig : Body
    {
        class Part { public Vector3[] v, n; public Color32[] c; public Vector2[] u; public BoneWeight[] w; public int[] t, map; }
        class Skeleton { public GameObject prefab; public List<Transform> bones = new(); public Dictionary<string, int> index = new(); public Matrix4x4[] bind; public Dictionary<string, Part> parts = new(); public bool flip; }
        static readonly Dictionary<string, Skeleton> skeletons = new(); static Dictionary<string, List<Catalog.ClipRef>> clipSets; 

        public Look look; public SkinnedMeshRenderer skin; public Transform rig; public readonly Dictionary<string, Transform> B = new(); public Transform weapon, weapon2; public Transform tip, hilt, tip2, hilt2; public float blinkHold; public bool sheathed; public Vector3 lookAt; public float lookWeight; Mesh mesh; Texture2D pal; readonly List<Chain> chains = new(); float blink; Skeleton sk; public override float Height => 1.72f * look.height * (look.build is "small" or "stout" ? .72f : look.build == "brute" ? 1.12f : 1);
        float wingT; public float wingSpeed = 1, wingAmp = 1;

        static Skeleton Load(string build)
        {
            if (skeletons.TryGetValue(build, out var s) && s.prefab) return s; s = new Skeleton { prefab = Catalog.Prefab("char_" + build) }; skeletons[build] = s; var root = s.prefab.transform.Find("root") ?? s.prefab.GetComponentsInChildren<Transform>().First(x => x.name == "root");
            void Walk(Transform t) { s.index[t.name] = s.bones.Count; s.bones.Add(t); foreach (Transform c in t) Walk(c); } Walk(root); s.bind = new Matrix4x4[s.bones.Count]; var seen = new bool[s.bones.Count];
            foreach (var r in s.prefab.GetComponentsInChildren<SkinnedMeshRenderer>(true)) { var m = r.sharedMesh; var p = new Part { v = m.vertices, n = m.normals, c = m.colors32, u = m.uv, w = m.boneWeights, t = m.triangles, map = r.bones.Select(b => s.index[b.name]).ToArray() }; var bp = m.bindposes; for (int i = 0; i < p.map.Length; i++) { s.bind[p.map[i]] = bp[i]; seen[p.map[i]] = true; } s.parts[r.name] = p; }
            for (int i = 0; i < seen.Length; i++) if (!seen[i]) s.bind[i] = Matrix4x4.identity; s.flip = s.bones[s.index["upperarm.L"]].position.x < s.bones[s.index["upperarm.R"]].position.x; return s;
        }
        public static bool HasPart(string build, string part) => Load(build).parts.ContainsKey(part);
        public static CharacterRig Create(Look l, Transform parent = null) { var g = new GameObject("Rig"); if (parent) g.transform.SetParent(parent, false); var r = g.AddComponent<CharacterRig>(); r.Apply(l); return r; }

        public void Apply(Look l)
        {
            string playing = null; if (anim) foreach (AnimationState st in anim) if (anim.IsPlaying(st.name) && st.layer == 0 && st.weight > .5f) playing = st.name;
            look = l; sk = Load(l.build); if (rig) { rig.gameObject.SetActive(false); Destroy(rig.gameObject); } B.Clear(); chains.Clear();
            var src = sk.prefab.transform; rig = new GameObject("Body").transform; rig.SetParent(transform, false); rig.localRotation = src.localRotation; rig.localScale = src.localScale; transform.localScale = new Vector3(l.height * l.width, l.height, l.height * l.width);
            var bones = new Transform[sk.bones.Count]; for (int i = 0; i < bones.Length; i++) { var b = sk.bones[i]; var t = new GameObject(b.name).transform; var pa = i == 0 ? rig : bones[sk.index[b.parent.name]]; t.SetParent(pa, false); t.localPosition = b.localPosition; t.localRotation = b.localRotation; t.localScale = b.localScale; bones[i] = t; B[b.name] = t; }
            var use = new List<string> { "head" }; void U(string pre, string n) { if (!string.IsNullOrEmpty(n) && n != "none") foreach (var q in n.Split('+')) use.Add(pre + q); }
            foreach (var q in l.outfit.Split('+')) if (sk.parts.ContainsKey("out_" + q)) use.Add("out_" + q); else { use.Add("out_" + (l.gearT != "" ? l.gearT : q) + "_t"); use.Add("out_" + (l.gearA != "" ? l.gearA : q) + "_a"); use.Add("out_" + (l.gearL != "" ? l.gearL : q) + "_l"); use.Add("out_" + (l.gearF != "" ? l.gearF : q) + "_f"); } U("out_", l.extra); U("hair_", l.hair is "bald" ? "" : l.hair); U("beard_", l.beard); U("ears_", l.ears); U("horns_", l.horns); U("hat_", l.hat); U("wings_", l.wings); U("tail_", l.tail);
            if (l.outfit is "golem" or "rootbound" or "behemoth") use.RemoveAll(x => x != "out_" + l.outfit); if (l.hat is "kabuto" or "hood" or "hood2" or "kabuto2") { use.RemoveAll(x => x.StartsWith("hair_") && !(x is "hair_long" or "hair_twin" or "hair_braids")); }
            var parts = use.Select(n => { if (sk.parts.TryGetValue(n, out var p)) return p; Debug.LogError($"[EB] missing part {n} on {l.build}"); return null; }).Where(p => p != null).ToList(); int nv = parts.Sum(p => p.v.Length), nt = parts.Sum(p => p.t.Length); var V = new Vector3[nv]; var N = new Vector3[nv]; var C = new Color32[nv]; var UV = new Vector2[nv]; var W = new BoneWeight[nv]; var T = new int[nt]; int o = 0, ot = 0;
            foreach (var p in parts)
            {
                System.Array.Copy(p.v, 0, V, o, p.v.Length); System.Array.Copy(p.n, 0, N, o, p.v.Length); System.Array.Copy(p.c, 0, C, o, p.v.Length); System.Array.Copy(p.u, 0, UV, o, p.v.Length); var m = p.map;
                for (int i = 0; i < p.w.Length; i++) { var w = p.w[i]; w.boneIndex0 = m[w.boneIndex0]; w.boneIndex1 = m[w.boneIndex1]; w.boneIndex2 = m[w.boneIndex2]; w.boneIndex3 = m[w.boneIndex3]; W[o + i] = w; }
                for (int i = 0; i < p.t.Length; i++) T[ot + i] = p.t[i] + o; o += p.v.Length; ot += p.t.Length;
            }
            if (mesh) Destroy(mesh); mesh = new Mesh { name = "character", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32, vertices = V, normals = N, colors32 = C, uv = UV, boneWeights = W, bindposes = sk.bind, triangles = T }; mesh.RecalculateBounds();
            var g = new GameObject("Mesh"); g.transform.SetParent(rig, false); skin = g.AddComponent<SkinnedMeshRenderer>(); skin.sharedMesh = mesh; skin.bones = bones; skin.rootBone = B["hips"]; skin.quality = SkinQuality.Bone4; var bd = mesh.bounds; skin.localBounds = new Bounds(Vector3.zero, Vector3.one * 3.4f); g.layer = 9;
            if (!mat) mat = new Material(Catalog.Mat("toon")); Repaint(); skin.sharedMaterial = mat; anim = rig.gameObject.AddComponent<Animation>(); anim.playAutomatically = false; anim.cullingType = AnimationCullingType.AlwaysAnimate; Clips(l.build);
            Weapons(); Springs(); if (playing != null && anim[playing] != null) anim.Play(playing); else anim.Play("idle");
        }
        public void Repaint()
        {
            var l = look; if (pal) Destroy(pal); pal = PaletteBuilder.Build(l); mat.SetTexture("_Pal", pal); mat.SetColor("_EyeCol", PaletteBuilder.Hex(l.eye)); mat.SetColor("_InkCol", Color.Lerp(new Color(.10f, .05f, .08f), PaletteBuilder.Hex(l.hairCol), .10f)); mat.SetFloat("_MarkCell", Mathf.Max(0, l.mark)); var mc = PaletteBuilder.Hex(l.markCol); mc.a = l.mark < 0 ? 0 : .88f; mat.SetColor("_MarkCol", mc); mat.SetVector("_FaceCell", new Vector4(l.face, 0, l.slit ? 1 : 0, l.eyeGlow));
        }
        void Clips(string build)
        {
            clipSets ??= Catalog.I.clips.GroupBy(c => c.build).ToDictionary(g => g.Key, g => g.ToList());
            foreach (var c in clipSets[clipSets.ContainsKey(build) ? build : "masc"]) { anim.AddClip(c.clip, c.name); var st = anim[c.name]; if (Info.TryGetValue(c.name, out var i)) st.wrapMode = i.loop ? WrapMode.Loop : WrapMode.ClampForever; st.layer = 0; }
        }
        // ---- weapons ----------------------------------------------------------------------
        Vector3 L(float x, float y, float z) => new(sk.flip ? -x : x, y, z);
        const float DX = .6691f, DZ = -.7431f;
        void Weapons() { weapon = weapon2 = tip = tip2 = null; string w = look.weapon; if (Heritage.Kind(w ?? "") is "bow" or "tome") weapon2 = Attach(w, "L"); else if (!string.IsNullOrEmpty(w)) weapon = Attach(w, "R"); if (look.offhand != "") weapon2 = Attach(look.offhand, "L"); Marks(weapon, w, out hilt, out tip); Marks(weapon2, look.offhand == "" ? w : look.offhand, out hilt2, out tip2); }
        void Marks(Transform w, string n, out Transform a, out Transform b) { a = b = null; if (!w) return; bool own = n.StartsWith("h_"); n = Heritage.Kind(n); float l = n switch { "katana" or "kissaki" => 1.12f, "odachi" => 1.5f, "greatsword" => 1.3f, "dagger" => .39f, "sickle" => .42f, "greataxe" => .9f, "maul" => .74f, "sword" => .94f, "staff" or "druidstaff" => 1.1f, "scythe" => 1.0f, "rapier" => 1.02f, "spear" => 1.36f, "glaive" => 1.42f, "club" => .92f, "hammer" => .48f, "fists" => .16f, "fan" or "tome" => .33f, _ => .5f }; if (own && n is not ("scythe" or "fists" or "bow" or "shield")) { var mf = w.GetComponentInChildren<MeshFilter>(); var bo = mf.sharedMesh.bounds; l = 0; for (int i = 0; i < 8; i++) l = Mathf.Max(l, w.InverseTransformPoint(mf.transform.TransformPoint(bo.center + Vector3.Scale(bo.extents, new Vector3(i % 2 * 2 - 1, i / 2 % 2 * 2 - 1, i / 4 * 2 - 1)))).z); l *= .97f; } a = new GameObject("hilt").transform; a.SetParent(w, false); a.localPosition = new(0, 0, n == "fists" ? 0 : l * .28f); b = new GameObject("tip").transform; b.SetParent(w, false); b.localPosition = new(0, n == "scythe" ? -.5f : 0, l); }
        Transform Attach(string n, string sd)
        {
            string pe = Heritage.People(n); var src = Catalog.Prefab(pe != "" ? "heritage" : "weapons").GetComponentsInChildren<MeshFilter>(true).FirstOrDefault(m => m.name == (pe != "" ? n : "w_" + n)); if (!src) { Debug.LogError("[EB] no weapon " + n); return null; }
            var hold = new GameObject("weapon_" + n).transform; hold.SetParent(B["hand." + sd], false); var g = new GameObject(n); g.transform.SetParent(hold, false); g.transform.localRotation = src.transform.localRotation; g.transform.localScale = src.transform.lossyScale; g.AddComponent<MeshFilter>().sharedMesh = src.sharedMesh; g.AddComponent<MeshRenderer>().sharedMaterial = pe == "" ? mat : Dyed(pe); g.layer = 9; Grip(hold, n, sd); return hold;
        }
        /// people's weapons are painted from their own palette, not from the carrier's clothes
        Material dyed; Material Dyed(string pe) { if (!dyed) dyed = new Material(Catalog.Mat("toon")); dyed.SetTexture("_Pal", Heritage.Palette(pe)); return dyed; }
        void Grip(Transform h, string n, string sd)
        {
            n = Heritage.Kind(n);
            float sg = sd == "L" ? 1 : -1, q = look.build switch { "fem" => .87f, "brute" => 1.44f, "stout" => 1.21f, "small" => .85f, _ => 1 }; var bone = B["hand." + sd]; Vector3 d = bone.TransformDirection(L(sg * DX, 0, DZ)), f = bone.TransformDirection(L(0, -1, 0)); var m = Vector3.Cross(d, f).normalized; var cen = bone.root == bone ? Vector3.zero : Vector3.zero; if (Vector3.Dot(m, bone.TransformDirection(L(-sg, 0, 0))) < 0) m = -m;
            float s = transform.lossyScale.y; h.position = bone.position + (d * .074f + m * .024f) * q * s; h.localScale = Vector3.one * Mathf.Lerp(1, q, .6f);
            h.rotation = n switch { "bow" => Quaternion.LookRotation(d, f), "shield" => Quaternion.LookRotation(Vector3.Cross(f, m), -f), "fists" => Quaternion.LookRotation(d, -m), "tome" => Quaternion.LookRotation(d, f), _ => Quaternion.LookRotation(f, -d) };
            if (n == "fists") h.position = bone.position + d * .03f * q * s; if (n == "shield") h.position = bone.position - m * .05f * q * s - d * .04f * q * s;
        }
        /// Carry the weapon on hip or back outside combat.
        public void Sheathe(bool on)
        {
            if (sheathed == on) return; sheathed = on; if (anim) anim.Sample(); /* a body that has never been posed still lies in its bind pose: pose it before hanging things on it */ void Do(Transform w, string n, string sd, bool second)
            {
                n = Heritage.Kind(n ?? ""); if (!w || n is "fists") return; if (!on) { w.SetParent(B["hand." + sd], true); var hb = B["hand." + sd]; var keep = hb.localRotation; Grip(w, n, sd); return; }
                float s = transform.lossyScale.y, wd = look.build switch { "brute" => 1.75f, "stout" => 1.35f, "small" => .75f, "fem" => .85f, _ => 1 }; bool hip = n is "katana" or "sword" or "rapier" or "dagger"; var b = B[hip ? "hips" : "chest"]; w.SetParent(b, true); var tr = transform; float sx = second ? 1 : (n == "dagger" ? -1 : -1); if (n is "katana" or "sword" or "rapier") sx = -1;
                if (hip) { w.position = b.position + (tr.right * sx * .2f * wd + tr.up * .05f + tr.forward * .1f * wd) * s; w.rotation = Quaternion.LookRotation(-tr.forward - tr.up * .55f + tr.right * sx * .12f, tr.up); }
                else if (n == "shield") { w.position = b.position + (-tr.forward * .24f * wd + tr.up * .02f) * s; w.rotation = Quaternion.LookRotation(-tr.right, tr.up); }
                else { bool up = n is "bow"; w.position = b.position + (-tr.forward * .23f * wd + tr.up * (up ? .05f : -.1f)) * s; var dir = (tr.up + tr.right * .55f).normalized; w.rotation = up ? Quaternion.LookRotation(-tr.forward, dir) : Quaternion.LookRotation(dir, tr.forward); }
            }
            Do(weapon, look.weapon, "R", false); Do(weapon2, look.offhand == "" ? look.weapon : look.offhand, "L", true);
        }
        // ---- clips ------------------------------------------------------------------------
        // ---- springs ----------------------------------------------------------------------
        class Chain { public Transform[] b; public Vector3[] p, v, rest; public Quaternion[] r0; public float stiff, damp, grav, back; public float[] len; }
        void Springs()
        {
            void Add(string pre, int n, float stiff, float damp, float grav, float back)
            {
                if (!B.ContainsKey(pre + "1")) return; var c = new Chain { b = new Transform[n], p = new Vector3[n], v = new Vector3[n], rest = new Vector3[n], r0 = new Quaternion[n], len = new float[n], stiff = stiff, damp = damp, grav = grav, back = back };
                for (int i = 0; i < n; i++) { c.b[i] = B[pre + (i + 1)]; c.r0[i] = c.b[i].localRotation; Vector3 e = i < n - 1 ? B[pre + (i + 2)].localPosition : B[pre + (i + 1)].localPosition; c.rest[i] = e.normalized; c.len[i] = Mathf.Max(.05f, e.magnitude); c.p[i] = c.b[i].TransformPoint(c.rest[i] * c.len[i]); }
                chains.Add(c);
            }
            Add("hair", 3, 90, 9, 2.5f, .02f); if (look.tail != "") Add("tail", 5, 60, 6, .6f, 0); Add("cape", 3, 26, 5, 6f, .10f);
        }
        void LateUpdate()
        {
            if (!rig) return; float dt = Mathf.Min(Time.deltaTime, .033f); TickActions();
            var hd = B["head"]; if (lookWeight > .01f) { var to = lookAt - hd.position; var loc = transform.InverseTransformDirection(to); float yaw = Mathf.Clamp(Mathf.Atan2(loc.x, loc.z) * Mathf.Rad2Deg, -62, 62), pit = Mathf.Clamp(-Mathf.Atan2(loc.y, new Vector2(loc.x, loc.z).magnitude) * Mathf.Rad2Deg, -25, 25); if (loc.z > -.3f * to.magnitude) { var q = Quaternion.AngleAxis(yaw * lookWeight, transform.up) * Quaternion.AngleAxis(pit * lookWeight, transform.right); hd.rotation = q * hd.rotation; } }
            var up = transform.up; Vector3 bk = -B["chest"].TransformDirection(L(0, -1, 0)); float s = transform.lossyScale.y; var wind = new Vector3(.8f, 0, .6f) * (Mathf.PerlinNoise(Time.time * .7f, transform.position.x * .1f) * 2.2f);
            foreach (var c in chains) if (dt > 0) for (int i = 0; i < c.b.Length; i++)
                    {
                        var b = c.b[i]; b.localRotation = c.r0[i]; Vector3 o = b.position, rd = b.TransformDirection(c.rest[i]); if (c.len.Length == 5) rd = Quaternion.AngleAxis(Mathf.Sin(Time.time * 1.7f - i * .7f) * (3 + i * 2.2f), up) * Quaternion.AngleAxis(Mathf.Sin(Time.time * 1.1f - i * .5f) * 2.5f, transform.right) * rd; float ln = c.len[i] * s; var goal = o + rd * ln; var a = (goal - c.p[i]) * c.stiff - c.v[i] * c.damp + Vector3.down * c.grav + wind * (c.back > .05f ? 1.6f : .6f); c.v[i] += a * dt; c.p[i] += c.v[i] * dt; var d = c.p[i] - o; if (d.sqrMagnitude > 9) { c.p[i] = goal; c.v[i] = Vector3.zero; d = rd; }
                        if (c.back > 0) { float k = Vector3.Dot(d, bk) - (c.back * s * (i * .3f)); if (k < 0) { d -= bk * k; } } d = d.normalized; float an = Vector3.Angle(rd, d); float mx = c.back > .05f ? 60 : 42; if (an > mx) d = Vector3.Slerp(rd, d, mx / an); c.p[i] = o + d * ln; b.rotation = Quaternion.FromToRotation(rd, d) * b.rotation;
                    }
            if (look.wings != "") { wingT += dt * wingSpeed; foreach (var sd in new[] { "L", "R" }) { float sg = sd == "L" ? 1 : -1; if (!sk.flip) sg = -sg; float a = Mathf.Sin(wingT * 2.2f) * 9 * wingAmp, b2 = Mathf.Sin(wingT * 2.2f - .8f) * 12 * wingAmp; var w1 = B["wing1." + sd]; var w2 = B["wing2." + sd]; w1.localRotation = Quaternion.identity; w2.localRotation = Quaternion.identity; w1.rotation = Quaternion.AngleAxis(sg * a, transform.forward) * Quaternion.AngleAxis(sg * (12 - a * .6f), up) * w1.rotation; w2.rotation = Quaternion.AngleAxis(sg * b2, transform.forward) * w2.rotation; } }
            blink -= Time.deltaTime; bool shut = blink < .11f || blinkHold > 0; if (blink < 0) blink = Random.Range(1.6f, 5.5f); blinkHold -= Time.deltaTime; mat.SetVector("_FaceCell", new Vector4(look.face, shut ? 1 : 0, look.slit ? 1 : 0, look.eyeGlow)); mat.SetVector("_FaceDir", hd.TransformDirection(L(0, -1, 0)));
        }
        void OnDestroy() { if (mesh) Destroy(mesh); if (mat) Destroy(mat); if (pal) Destroy(pal); if (dyed) Destroy(dyed); }
    }
}
