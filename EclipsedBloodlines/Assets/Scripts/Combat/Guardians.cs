using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;
namespace EB
{
    /// Companions, and the signature trials of the realm guardians.
    public partial class Foe
    {
        // ---- companions: never lost, only knocked down ------------------------------------------------------------------
        public string who = ""; public Vector3 post; public float regroup, wake; public bool Champion_ => who != "";
        /// a fallen companion kneels for a while; standing close helps them up sooner
        IEnumerator Down()
        {
            Interrupt(); dead = true; hp = 0; wake = 0; body.Act("npc_kneel", 1); body.hold = true; Trails(false); Hud.Nudge($"{Story.Talk[who].name} is down"); Sound.At("die", Pos, .5f); buffs.Clear(); Cleanse();
            while (wake < 1) { bool near = Player.I && !Player.I.dead && (Player.I.Pos - Pos).magnitude < 2.6f; wake += Time.deltaTime / (near ? 2.5f : 14); if (near && Random.value < .2f) Fx.Burst(Mid, Fx.C(glow), 2, 1, .16f, Fx.Star, .6f, Vector3.up, 1, 1); yield return null; }
            dead = false; hp = st.hp * .5f; wake = 0; body.EndAct(.3f); stunT = busyT = 0; Fx.Ring(Pos, Fx.C(glow), 2.4f, .5f); Buff("stone", 2);
        }
        Combatant Want() { if (regroup > 0) { regroup -= .3f; return null; } var g = Game.I; string o = g && Champion_ ? g.order : "free"; if (o == "focus" && Player.I && Player.I.locked && !Player.I.locked.dead) return Player.I.locked; float see = o == "hold" ? 9 : 18; return Foes.Where(f => Dist(f) < see && (!owner || !Champion_ || (f.Pos - owner.Pos).magnitude < 24)).OrderBy(f => Dist(f) - (target == f ? 2 : 0)).FirstOrDefault(); }
        Vector3 Follow(float top) { var g = Game.I; if (g && Champion_ && g.order == "hold") { var h = post - Pos; h.y = 0; if (h.magnitude < 1) return Vector3.zero; Face(h); return h.normalized * top; } int i = g ? Mathf.Max(0, g.allies.IndexOf(this)) : 0; var spot = owner.Pos - owner.transform.forward * 1.6f + owner.transform.right * (i % 2 == 0 ? 1.7f : -1.7f); var d = spot - Pos; d.y = 0; float m = d.magnitude; if (m < (moving ? .8f : 2.2f)) { moving = false; return Vector3.zero; } moving = true; Face(d); return (d.normalized + Avoid(d.normalized) * .8f).normalized * Mathf.Lerp(1.6f, top * (m > 7 ? 1.7f : 1.15f), Mathf.Clamp01(m / 4)); } bool moving;
        // ---- trials ----------------------------------------------------------------------------------------------------------
        /// ground that is safe during an arena-wide strike, so companions and the test bot can read it too
        public static readonly List<(Vector3 p, float r, float until)> Safe = new(); static readonly Color Gold = new(1.9f, 1.45f, .55f), White = new(1.5f, 1.6f, 1.9f), Violet = new(.95f, .3f, 1.9f);
        float open; public bool Open_ => open > 0; bool Anchored => brood.Any(b => b && !b.dead && b.D.role == "anchor");
        float Trialed(bool m) => D.mech == "joints" ? open > 0 ? 1.55f : .6f : Anchored ? .22f : 1;
        void Openings(float dt) { if (open > 0 && (open -= dt) <= 0) body.Crack(Fx.C("ff7a20", 1), .12f); if (anchorsUp && !Anchored) { anchorsUp = false; Unmoored(); } } bool anchorsUp;
        /// the machine lets its heat out after every swing
        void Vent(float t) { if (D.mech != "joints" || dead) return; if (open <= 0) { Hud.Called("The joints are open"); Sound.At("door", Pos, .6f, 1.4f); } open = Mathf.Max(open, t); body.Crack(Fx.C("ff7a20", 3.2f), .95f); Fx.Burst(Mid, Fx.C("ffc080", .8f), 22, 4, .8f, Fx.Smoke, 1.1f, Vector3.up, 1, .6f, true, .4f); }
        void Unmoored() { Interrupt(); noStag = 0; invul = false; Hud.Called(D.id == "g_sovereign" ? "The shell breaks" : "It is unmoored: strike now"); Sound.Play("parry", 1, .7f); Fx.Ring(Pos, Fx.C(glow), 8, .7f); Atmosphere.I.Flash(.3f); Posture(poiseMax * 2); }
        void Anchors(string id, int n, float r) { float a0 = Random.Range(0, 360f); for (int k = 0; k < n; k++) { var p = home + Quaternion.Euler(0, a0 + k * 360f / n, 0) * Vector3.forward * r; p.y = Fx.Ground(p.x, p.z); var f = Spawn(id, p, 0, Mathf.Max(1, Level - 1), team); f.leash = 999; f.engaged = true; f.noLoot = true; brood.Add(f); Fx.Pillar(p, Fx.C(f.glow), 1, 6, .8f); Fx.Beam(p + Vector3.up, Mid, Fx.C(f.glow), .25f, 1.2f); } anchorsUp = true; }
        /// everything outside the marked rings is struck once
        IEnumerator Sky(int n, float r, float t, Color col, string warn, string strike, float pow, string status, bool swap = false)
        {
            Hud.Called(warn); var at = target ? target.Pos : Pos; float a0 = Random.Range(0, 360f); var ps = new List<Vector3>(); for (int k = 0; k < n; k++) { var p = k == 0 ? Vector3.Lerp(at, home, .35f) + Quaternion.Euler(0, a0, 0) * Vector3.forward * 3 : home + Quaternion.Euler(0, a0 + k * 360f / n, 0) * Vector3.forward * 8; p.y = Fx.Ground(p.x, p.z); ps.Add(p); }
            var good = Enumerable.Range(0, n).ToList(); var bad = new List<int>(); if (swap) { good = Enumerable.Range(0, n).Where(k => k % 2 == 0).ToList(); bad = Enumerable.Range(0, n).Where(k => k % 2 == 1).ToList(); }
            void Draw(float d) { Safe.Clear(); foreach (int k in good) { Fx.Warn(ps[k], Vector3.forward, r, 360, d, 0, false, col); Fx.Glyph(ps[k], new Color(col.r, col.g, col.b, 1), r * .8f, d); Safe.Add((ps[k], r, Time.time + d)); } foreach (int k in bad) Fx.Warn(ps[k], Vector3.forward, r, 360, d, 0, false, White * .8f); }
            if (swap) { Draw(1.5f); yield return new WaitForSeconds(1.5f); (good, bad) = (bad, good); Hud.Called("They change places"); Sound.Play("telegraph", .8f, 1.3f); t = 2; } Draw(t); yield return new WaitForSeconds(t); Safe.Clear(); if (dead) yield break; Atmosphere.I.Flash(.45f); Cam.Shake(.6f); Sound.Play("burst", 1, .8f); for (int k = 0; k < 14; k++) { var q = home + Quaternion.Euler(0, Random.Range(0, 360), 0) * Vector3.forward * Random.Range(1f, 14f); q.y = Fx.Ground(q.x, q.z); if (good.All(g => (ps[g] - q).magnitude > r)) Fx.Pillar(q, Fx.C(glow), .4f, 9, .5f); }
            foreach (var f in Foes) if (good.All(g => new Vector2(ps[g].x - f.Pos.x, ps[g].z - f.Pos.z).magnitude > r + .15f)) f.Take(this, Make(pow, true, 30, To(f), glow, status, true));
        }
        IEnumerator Trial()
        {
            switch (D.mech)
            {
                // roots run out from the Warden in lanes; between them the ground is safe. The bright knots hold it upright.
                case "roots":
                    {
                        body.Act("cast_ground"); Hud.Called("Roots: stand between the lanes"); Sound.At("telegraph", Pos, 1, .6f); int lanes = phase == 1 ? 5 : 7; float a0 = target ? Quaternion.LookRotation(To(target)).eulerAngles.y : 0; const float len = 13; for (int w = 0; w < phase; w++)
                        {
                            float tl = 1.25f; var ds = Enumerable.Range(0, lanes).Select(k => Quaternion.Euler(0, a0 + k * 360f / lanes + w * 180f / lanes, 0) * Vector3.forward).ToArray(); foreach (var d in ds) Fx.Warn(Pos + d * .5f, d, len, 0, tl, 1.15f, true, new Color(.7f, 1.5f, .4f)); strikeAt = Time.time + tl; strikeR = len; yield return new WaitForSeconds(tl); Sound.At("burst", Pos, 1, .7f); Cam.Shake(.4f);
                            foreach (var d in ds) { for (float s = 1.5f; s < len; s += 1.7f) { var p = Pos + d * s; p.y = Fx.Ground(p.x, p.z); Fx.Thorn(p, Fx.C("7a9a48"), 1.2f); } } foreach (var f in Foes) foreach (var d in ds) { var v = To(f); float al = Vector3.Dot(v, d); if (al > 0 && al < len && (v - d * al).magnitude < 1.2f) { f.Take(this, Make(1.2f, true, 26, d, glow, "chill", true)); break; } }
                            yield return new WaitForSeconds(.35f);
                        }
                        if (!Anchored) { Anchors("knot", phase == 1 ? 2 : 3, 7.5f); Hud.Say(D.name, "The bright knots hold it upright."); } yield return new WaitForSeconds(.8f); break;
                    }
                case "joints": { for (int k = 0; k < phase; k++) { body.Act("slam", .95f); float w = body.Clip("slam").h0 / .95f, r = 5.2f + k * 1.6f; Fx.Warn(Pos, transform.forward, r, 360, w); strikeAt = Time.time + w; strikeR = r; yield return new WaitForSeconds(w); Fx.Ring(Pos, Fx.C(glow), r); Fx.Dust(Pos, 20, 1.5f); Sound.At("burst", Pos, 1, .55f); Cam.Shake(.8f); foreach (var f in Foes) if (Dist(f) < r && f.Pos.y - Pos.y < 1.2f) f.Take(this, Make(1.4f, true, 35, To(f), glow, "burn", true)); yield return new WaitForSeconds(.4f); } Vent(3.4f); stunT = busyT = 1.6f; yield return new WaitForSeconds(.2f); break; }
                // mirrors, or a thread from his hand to your heart
                case "mirror":
                    if (Random.value < .5f && !All.OfType<Foe>().Any(f => f.illusion && !f.dead)) { Hud.Called("Only the true one casts a shadow"); body.Act("cast_up"); yield return new WaitForSeconds(.5f); invul = true; int n = phase == 1 ? 3 : 4, me = Random.Range(0, n); float yw = Random.Range(0, 360f); for (int k = 0; k < n; k++) { var p = home + Quaternion.Euler(0, yw + k * 360f / n, 0) * Vector3.forward * 7; p.y = Fx.Ground(p.x, p.z) + .05f; Fx.Burst(p + Vector3.up, Fx.C(glow), 24, 3, .4f, Fx.Dot, .7f); if (k == me) Teleport(p); else { var f = Spawn(D.id, p, 0, Level, team); f.illusion = true; f.noLoot = true; f.hp = f.st.hp = 1; f.life = 14; f.Wake(target); f.wait = Random.Range(1.2f, 4f); foreach (var m in f.GetComponentsInChildren<Renderer>()) m.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; } } Sound.Play("summon"); invul = false; }
                    else if (target) { Hud.Called("A blood thread: break away"); body.Act("cast_fwd", .7f); var c = Fx.C(glow); for (float t = 0; t < 2.8f && target && !dead; t += .1f) { Fx.Beam(Rig && Rig.tip ? Rig.tip.position : Mid, target.Mid, c, .12f + t * .05f, .14f); if (Dist(target) > 9.5f) { Hud.Called("The thread breaks"); Sound.At("parry", target.Pos, .8f); Fx.Burst(target.Mid, c, 20, 4, .2f, Fx.Star, .5f); Posture(poiseMax * .35f); yield break; } yield return new WaitForSeconds(.1f); } if (target && !dead) { target.Take(this, Make(1.7f, true, 20, To(target), glow, "bleed", true)); Heal(st.hp * .035f); Fx.Beam(Mid, target.Mid, c, .8f, .4f); } } break;
                case "verdict": body.Act("cast_up"); yield return Sky(phase == 1 ? 4 : 6, 2.7f, 2, Gold, "Gold shelters. White seals.", "", 1.9f, "chill", true); break;
                case "tempest": body.Act("cast_up"); Sound.Play("roar", .6f, .7f); yield return Sky(3, 2.8f, phase == 1 ? 2.6f : 2.2f, new Color(.4f, 1.7f, 1.6f), "The sky whitens: reach a storm-stone", "", 2.1f, "chill"); break;
                // the Sovereign: a clean duel, then twelve voices held by four anchors, then only the two of you
                case "union":
                    if (phase == 1) { body.Act("buff", 1.4f); yield return new WaitForSeconds(.3f); var o = target ? target.Pos + Quaternion.Euler(0, Random.Range(-60f, 60f), 0) * target.transform.forward * 5 : home; o.y = Fx.Ground(o.x, o.z) + .05f; Fx.Burst(Mid, Violet, 30, 3, .8f, Fx.Smoke, .8f, null, 1, .3f, true, .5f); Teleport(o); if (target) transform.rotation = Quaternion.LookRotation(To(target)); Fx.Burst(Mid, Violet, 30, 3, .8f, Fx.Smoke, .8f, null, 1, .3f, true, .5f); Sound.At("dodge", Pos); yield return Swing("kat_h", 1.3f, 3.2f, 130, 20, true, 1, .7f, "", false); }
                    else if (phase == 2) { if (!Anchored && ritual < 2) { ritual++; Hud.Say(D.name, "Hear them all at once. Is it not quiet?"); body.Act("cast_up"); yield return new WaitForSeconds(.6f); Anchors("anchor", 4, 9); Hud.Called("Break the ritual anchors"); yield return new WaitForSeconds(.6f); } else { body.Act("cast_ground"); yield return Sky(3, 2.8f, 2.4f, Gold, "Your companions' light: stand in it", "", 1.8f, ""); } }
                    else { for (int k = 0; k < 2 && target; k++) { transform.rotation = Quaternion.LookRotation(To(target)); knock = To(target).normalized * Mathf.Min(16, Dist(target) * 3); yield return Swing(k == 0 ? "iai" : "kat_h", 1.25f, 3.4f, 120, 16, true, 1, .62f, "", false); } Hud.Called("He is open"); stunT = busyT = 1.8f; body.Act("stagger", .8f); }
                    break;
            }
        }
        int ritual; float swapT = 6;
        /// companions read the ground: into the marked shelter when there is one
        bool Shelter(out Vector3 to) { to = default; Safe.RemoveAll(s => s.until < Time.time); if (Safe.Count == 0) return false; var b = Safe.OrderBy(s => (s.p - Pos).sqrMagnitude).First(); to = b.p + Quaternion.Euler(0, GetInstanceID() % 360, 0) * Vector3.forward * b.r * .4f - Pos; to.y = 0; return true; }
    }
}
