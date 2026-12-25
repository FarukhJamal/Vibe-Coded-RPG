using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;
namespace EB
{
    /// Swings and the interpreter for Ability data. Players, foes and guardians all share this.
    public abstract partial class Combatant
    {
        public Func<Vector3> aim; Vector3 Aim(float range) { if (target && !target.dead) return target.Pos; return aim != null ? aim() : Pos + transform.forward * range; }
        public Blow Make(float pow, bool magic, float stag, Vector3 dir, string color, string status = "", bool heavy = false, float crit = 0, bool unblock = false) => new() { raw = Out(magic) * pow, magic = magic, stagger = stag, dir = dir, color = color, status = status, heavy = heavy, crit = crit, unblock = unblock };
        int Sweep(float range, float deg, HashSet<Combatant> done, Func<Combatant, Blow> b, float tall = 2.6f) { int n = 0; foreach (var t in Foes) { if (done.Contains(t)) continue; var d = To(t); if (Dist(t) > range || Mathf.Abs(t.Pos.y - Pos.y) > tall || (deg < 359 && d.magnitude > .5f && Vector3.Angle(transform.forward, d) > deg * .5f + Mathf.Atan2(t.radius, d.magnitude) * Mathf.Rad2Deg)) continue; done.Add(t); var r = t.Take(this, b(t)); if (r == Res.Parry) return -99; if (r is Res.Hit or Res.Block) n++; } return n; }
        /// Attack states. Only the first part of the wind-up and the recovery may be abandoned for a dodge or a guard.
        public enum Beat { None, Wind, Commit, Active, Recover } [HideInInspector] public Beat beat; public bool CanCancel => beat is Beat.None or Beat.Wind or Beat.Recover; protected virtual bool Queued => false; protected virtual float Charging(float t) => 0;
        public struct Trace3 { public Vector3 a, b, o, f; public float r, deg; public bool live; } public Trace3 view; public float reachNow;
        static float Flat2(Vector3 p, Vector3 a, Vector3 b) { a.y = b.y = p.y = 0; var d = b - a; float k = d.sqrMagnitude < .0001f ? 0 : Mathf.Clamp01(Vector3.Dot(p - a, d) / d.sqrMagnitude); return (p - a - d * k).magnitude; }
        /// A weapon clip with its authored hit window. Contact is made when the blade itself reaches a body, never beyond its length, and once per target for each blow. windup > 0 stretches the anticipation for readability.
        public IEnumerator Swing(string clip, float pow, float range, float deg, float stag, bool heavy, float speed = 1, float windup = 0, string status = "", bool unblock = false, bool magic = false, Action onHit = null, int hits = 1, bool charge = false, float crit = 0, Action open = null, bool free = false)
        {
            var i = body.Clip(clip); if (Has("haste")) speed *= 1.18f; float h0 = i.h0 > 0 ? i.h0 : i.len * .4f, h1 = i.h1 > h0 ? i.h1 : h0 + .12f; strikeAt = Time.time + (windup > 0 ? windup : h0 / speed); strikeR = range * 1.25f; body.Act(clip, windup > 0 ? h0 / windup : speed); var done = new HashSet<Combatant>(); bool on = false, stop = false, held = false; float last = 0, chg = 0, blade = 0; int seg = -1; Sound.Any(heavy ? "heavy" : "swing", 3, Pos, .7f); float spr = Mathf.Clamp(Tall / 1.72f, .8f, 1.6f); beat = Beat.Wind; Transform ta = Rig ? Rig.hilt : null, tb = Rig ? Rig.tip : null; bool all = deg >= 359 || free || !tb || stance == "fist";
            while (body.Acting && body.ActTime < i.len - .1f)
            {
                float t = body.ActTime; if (target && t < h0) Face(To(target), windup > 0 ? 260 : 900); if (t > h0 * .55f && beat == Beat.Wind) beat = Beat.Commit;
                if (charge && t >= h0 * .7f && !on) { float c = Charging(chg); if (c > 0 && chg < 1) { if (!held) { held = true; body.ActSpeed(.03f); } float was = chg; chg = Mathf.Min(1, chg + Time.deltaTime * c); strikeAt = Time.time + .1f; if (UnityEngine.Random.value < .5f) Fx.Burst(tb ? tb.position : Mid, Fx.C(glow), 1, .6f, .12f + chg * .1f, Fx.Star, .35f, null, 1, .3f, true, .5f); if (was < 1 && chg >= 1) { body.Flash(new Color(1.6f, 1.5f, 1.1f, .6f), 1.2f); Sound.At("crit", Pos, .5f, 1.4f); } } else if (held) { held = false; body.ActSpeed(speed * 1.15f); pow *= 1 + .6f * chg; stag *= 1 + .5f * chg; } }
                float mv = i.move * spr; if (mv != 0 && t < h1) { float k0 = Mathf.Clamp01((last - h0 * .35f) / (h1 - h0 * .35f)), k1 = Mathf.Clamp01((t - h0 * .35f) / (h1 - h0 * .35f)); bool close = target && Dist(target) < range * .35f; if (!close) Shift(transform.forward * mv * (k1 - k0)); } last = t;
                if (!on && t >= h0 - .04f) { on = true; beat = Beat.Active; Trails(true); if (windup > 0) { body.ActSpeed(speed); if (heavy) Sound.Any("heavy", 3, Pos, .8f); } open?.Invoke(); }
                if (t >= h0 && t <= h1 + .05f && !stop)
                {
                    int s = hits < 2 ? 0 : Mathf.Min(hits - 1, (int)((t - h0) / (h1 - h0) * hits)); if (s != seg) { seg = s; done.Clear(); } if (tb) { var q = tb.position - Pos; q.y = 0; blade = Mathf.Max(blade, q.magnitude - radius + .4f); } float reach = all ? range * spr : Mathf.Min(range * spr, Mathf.Max(blade, .8f)); reachNow = reach; bool late = t >= h1 - .02f || hits > 1 || all;
                    view = new Trace3 { a = ta ? ta.position : Mid, b = tb ? tb.position : Mid, o = Pos, f = transform.forward, r = reach + radius, deg = deg, live = true }; int n = 0; foreach (var x in Foes)
                    {
                        if (done.Contains(x)) continue; var d = To(x); if (Dist(x) > reach || Mathf.Abs(x.Pos.y - Pos.y) > 2.6f || (deg < 359 && d.magnitude > .5f && Vector3.Angle(transform.forward, d) > deg * .5f + Mathf.Atan2(x.radius, d.magnitude) * Mathf.Rad2Deg)) continue; if (!late && Flat2(x.Pos, ta.position, tb.position) > x.radius + .25f) continue;
                        done.Add(x); var r = x.Take(this, Make(pow, magic, stag, d.sqrMagnitude > .01f ? d : transform.forward, glow, status, heavy, crit, unblock)); if (r == Res.Parry) { beat = Beat.None; view.live = false; yield break; } if (r is Res.Hit or Res.Block) n++;
                    }
                    if (n > 0) { Clock.Stop(hits > 1 ? .03f : heavy ? .085f : .05f); if (team == 0) Cam.Shake(heavy ? .3f : .13f); onHit?.Invoke(); }
                }
                if (t > h1 + .05f && !stop) { stop = true; view.live = false; beat = Beat.Recover; Trails(false); if (heavy) Fx.Dust(Pos + transform.forward * range * .5f, 6); }
                if (stop && (Queued && t > h1 + .08f || Eager && t > h1 + (heavy ? .30f : .2f))) break; yield return null;
            }
            beat = Beat.None; view.live = false; Trails(false);
        }
        public void Run(IEnumerator e) { Interrupt(); act = StartCoroutine(Wrap(e)); } IEnumerator Wrap(IEnumerator e) { yield return e; act = null; beat = Beat.None; if (body.Acting && !dead && body.Clip(body.action).len - body.ActTime > .3f) body.EndAct(.22f); Trails(false); armored = false; invul = false; ghost = 0; }
        public void Cast(Ability a) => Run(Technique(a));
        protected void Burst(string fx, Vector3 p, Vector3 f, float r, string c1, string c2)
        {
            Color a = Fx.C(c1), b = Fx.C(c2); switch (fx)
            {
                case "ice": Fx.Ring(p, a, r, .5f); for (int i = 0; i < 14; i++) { float t = i * 2.4f, q = r * Mathf.Sqrt((i + .5f) / 14); var s = p + new Vector3(Mathf.Cos(t) * q, 0, Mathf.Sin(t) * q); s.y = Fx.Ground(s.x, s.z); Shard(s, a, .7f + .5f * (1 - q / r), 1.1f); } Fx.Burst(p + Vector3.up * .5f, a, 30, 5, .14f, Fx.Star, .8f, Vector3.up, 1); Sound.At("ice", p); break;
                case "quake": Fx.Ring(p, a, r, .55f, 1.6f); Fx.Ring(p, b, r * .6f, .35f, 1.2f); Fx.Dust(p, 16, 1.1f); for (int i = 0; i < 18; i++) { float t = i * .35f; Fx.Burst(p + new Vector3(Mathf.Cos(t), .1f, Mathf.Sin(t)) * r * .7f, new Color(.55f, .5f, .45f), 2, 5, .16f, Fx.Dot, .7f, Vector3.up, .8f, 2, false); } Sound.At("burst", p, 1, .75f); Cam.Shake(.7f); break;
                case "fire": for (int i = 0; i < 26; i++) { float k = UnityEngine.Random.value; var q = p + Quaternion.Euler(0, UnityEngine.Random.Range(-38, 38) * (r > 0 ? 1 : 0), 0) * f * k * r + Vector3.up * (.3f + k * .5f); Fx.Burst(q, Color.Lerp(a, new Color(1, .85f, .4f), 1 - k), 2, 2.5f, .5f + k * .6f, Fx.Flame, .55f, f + Vector3.up * .5f, .5f, 1); } Fx.Glow(p + f * r * .5f + Vector3.up, a, r + 4, 5, .5f); Sound.At("fire", p); break;
                case "comet": case "pot": case "meteor": Fx.Ring(p, a, r, .4f); Fx.Burst(p + Vector3.up * .3f, a, 22, 7, .3f, fx == "comet" ? Fx.Star : Fx.Flame, .5f, Vector3.up, 1); Fx.Burst(p + Vector3.up * .3f, Color.white, 8, 4, .2f, Fx.Dot, .3f); Fx.Dust(p, 6, .8f); Fx.Glow(p + Vector3.up, a, r + 4, 5, .35f); Sound.At("burst", p, .8f, 1.1f); break;
                default: Fx.Ring(p, a, r, .4f); Fx.Burst(p + Vector3.up * .8f, a, 18, 5, .16f, Fx.Star, .5f, Vector3.up, 1); break;
            }
        }
        static void Shard(Vector3 p, Color c, float h, float t) { var g = Catalog.Spawn("crystals", p, UnityEngine.Random.Range(0, 360), .01f, Fx.I.transform); foreach (var k in g.GetComponentsInChildren<Collider>()) Destroy(k); g.AddComponent<Grow>().Go(h * .55f, t); }
        IEnumerator Until(float t0, float tele, float len) { float w = 0; while (body.Acting && body.ActTime < t0 && w < Mathf.Max(tele, len) + .6f) { w += Time.deltaTime; if (target) Face(To(target), tele > 0 ? 220 : 900); yield return null; } }
        protected IEnumerator TechniqueOf(Ability a) => Technique(a);
        IEnumerator Technique(Ability a)
        {
            var i = body.Clip(a.clip); float h0 = i.h0 > 0 ? i.h0 : i.len * .45f, spd = a.speed is > 0 and <= 2 ? a.speed : 1; if (body is WispRig) h0 = i.len * .5f; body.Act(a.clip, a.tele > 0 ? h0 / a.tele : spd); var col = Fx.C(a.color); bool foe = team == 1; if (a.stagger >= 40 || a.kind is Kind.Leap or Kind.Beam) armored = true; if (a.kind is not (Kind.Cone or Kind.Dash)) Sound.At("cast", Pos, .5f, a.magic ? 1 : .8f); float spr = Mathf.Clamp(Tall / 1.72f, 1, 1.5f); Fx.Burst(Mid, col, 8, 2, .14f, Fx.Dot, .5f, null, 1, .5f, true, .4f);
            if (target) transform.rotation = Quaternion.LookRotation(To(target).sqrMagnitude > .01f ? To(target) : transform.forward); var goal = Aim(a.range); var tod = goal - Pos; tod.y = 0; if (tod.magnitude > a.range) goal = Pos + tod.normalized * a.range; goal.y = Fx.Ground(goal.x, goal.z); float tele = a.tele > 0 ? a.tele : h0 / spd; strikeAt = Time.time + tele + (a.kind == Kind.Leap ? .3f : 0); strikeR = a.kind is Kind.Nova or Kind.Zone or Kind.Rain ? a.radius + 1.5f : a.range;
            if (a.tele > 0) { bool fr = team == 0; Sound.At("telegraph", Pos, .5f); if (a.unblock) { body.Flash(new Color(3, .5f, .3f, .5f), 1.5f); Fx.Burst(Mid + Vector3.up * .4f, Fx.C("ff4030"), 10, 3, .22f, Fx.Star, .4f); } switch (a.kind) { case Kind.Cone: case Kind.Drain: Fx.Warn(Pos, transform.forward, a.range * spr + radius, 105, tele, 0, fr); break; case Kind.Nova: Fx.Warn(Pos, transform.forward, a.radius + radius, 360, tele, 0, fr); break; case Kind.Leap: Fx.Warn(goal, transform.forward, a.radius, 360, tele + .35f, 0, fr); break; case Kind.Dash: Fx.Warn(Pos, transform.forward, a.range, 0, tele, a.radius * .6f, fr); break; case Kind.Beam: Fx.Warn(Pos, transform.forward, a.range, 0, tele, a.radius, fr); break; case Kind.Bolt: Fx.Warn(Pos, transform.forward, Mathf.Min(a.range, 12), 0, tele, a.fx is "crescent" ? 1.4f : .3f, fr); break; case Kind.Zone: Fx.Warn(goal, transform.forward, a.radius, 360, tele, 0, fr); break; } }
            var face = transform.forward; bool fixedAim = a.tele > 0 && a.kind is Kind.Cone or Kind.Dash or Kind.Beam or Kind.Drain or Kind.Leap or Kind.Bolt; if (fixedAim && a.tele > 0) { float w = 0; while (body.Acting && body.ActTime < h0 && w < a.tele + .5f) { w += Time.deltaTime; yield return null; } transform.rotation = Quaternion.LookRotation(face); } else yield return Until(h0, a.tele, i.len); if (a.tele > 0) body.ActSpeed(1); face = transform.forward; var hit = new HashSet<Combatant>();
            Blow B(Combatant t, float share = 1) => Make(a.pow * share, a.magic, a.stagger, (t.Pos - Pos).sqrMagnitude > .01f ? t.Pos - Pos : face, a.color, a.status, a.stagger >= 30, 0, a.unblock);
            switch (a.kind)
            {
                case Kind.Cone: case Kind.Drain:
                    {
                        Trails(true, a.color); for (int k = 0; k < a.count; k++) { hit.Clear(); if (a.fx == "arc") { Fx.Slash(Pos + Vector3.up * Tall * .55f, transform.rotation * Quaternion.Euler(UnityEngine.Random.Range(-12, 12), k * 17 % 30 - 15, k % 2 == 0 ? 14 : -160), a.range * spr * .95f, 125, col, .26f); Sound.Any("heavy", 3, Pos, .6f, 1.1f); } else if (a.fx == "quake") Burst("quake", Pos + face * a.range * .55f, face, a.range * .55f, a.color, "ffffff"); else Burst(a.fx, Pos + Vector3.up * .8f, face, a.range * spr, a.color, a.color2); float got = hp; int n = Sweep(a.range * spr, 105, hit, t => B(t, 1f / a.count)); if (n > 0) { Clock.Stop(.05f); Cam.Shake(.3f); if (a.kind == Kind.Drain) foreach (var t in hit) { Heal(Out(a.magic) * a.pow * a.heal * .45f); for (int s = 0; s < 8; s++) Fx.Burst(Vector3.Lerp(t.Mid, Mid, s / 8f), col, 2, .8f, .2f, Fx.Dot, .4f); } } if (a.count > 1) yield return new WaitForSeconds(a.count > 4 ? .085f : .2f); }
                        break;
                    }
                case Kind.Nova: for (int k = 0; k < a.count; k++) { hit.Clear(); if (a.fx == "arc") { Fx.Slash(Pos + Vector3.up * Tall * .5f, Quaternion.Euler(4, transform.eulerAngles.y + k * 120, 0), a.radius, 300, col, .3f, .3f); Sound.Any("heavy", 3, Pos, .8f); Fx.Ring(Pos, col, a.radius, .35f, 1); } else if (a.fx == "fire") { for (int q = 0; q < 8; q++) Burst("fire", Pos, Quaternion.Euler(0, q * 45, 0) * Vector3.forward, a.radius, a.color, a.color2); Fx.Ring(Pos, col, a.radius); Cam.Shake(.6f); } else Burst(a.fx, Pos, face, a.radius, a.color, a.color2); if (Sweep(a.radius, 360, hit, t => B(t, 1f / Mathf.Sqrt(a.count))) > 0) { Clock.Stop(.06f); Cam.Shake(.35f); } if (a.count > 1) yield return new WaitForSeconds(.22f); } break;
                case Kind.Bolt: Shoot(a, face, 1); break;
                case Kind.Volley: for (int k = 0; k < a.count; k++) { float s = a.count == 1 ? 0 : (k / (a.count - 1f) - .5f) * (a.fx is "foxfire" or "blade" ? 130 : a.fx == "needle" ? 60 : 24); Shoot(a, Quaternion.Euler(0, s, 0) * face, 1, k); if (a.fx is "foxfire" or "blade") yield return new WaitForSeconds(.05f); } break;
                case Kind.Dash:
                    {
                        Trails(true, a.color); ghost = 1; Sound.Any("heavy", 3, Pos, 1, 1.25f); if (team == 0) invul = true; Vector3 p0 = Pos; float go = Mathf.Min(a.range, target && team == 0 ? Mathf.Max(2.5f, To(target).magnitude + 1.8f) : a.range), t = 0, T = .16f + go * .008f; while (t < T) { float d = Time.deltaTime; t += d; cc.Move(face * go / T * d + Vector3.down * 4 * d); Fx.Burst(Mid, col, 2, .6f, .3f, Fx.Dot, .35f, null, 1, 0, true, .4f); foreach (var q in Foes) if (!hit.Contains(q) && Dist(q) < a.radius) { hit.Add(q); var r = q.Take(this, B(q)); if (r == Res.Parry) yield break; if (r == Res.Hit) { Clock.Stop(.06f); Cam.Shake(.35f); } } yield return null; }
                        var mid = (p0 + Pos) / 2 + Vector3.up * Tall * .5f; Fx.Beam(p0 + Vector3.up * Tall * .5f, Mid, col, .5f, .35f); invul = false; ghost = 0; if (a.id == "spe1") { yield return new WaitForSeconds(.12f); for (int k = 0; k < 4; k++) { var p = Vector3.Lerp(p0, Pos, k / 3f); Burst("comet", p, face, 1.6f, a.color, a.color2); foreach (var q in Foes) if ((q.Pos - p).magnitude < 1.8f) q.Take(this, B(q, .3f)); yield return new WaitForSeconds(.05f); } } break;
                    }
                case Kind.Leap:
                    {
                        ghost = 1; Vector3 p0 = Pos; float d = (goal - p0).magnitude, T = .36f + d * .02f, t = 0; if (target && team == 0) goal = target.Pos - (target.Pos - p0).normalized * (target.radius + radius); while (t < T) { t += Time.deltaTime; float k = Mathf.Clamp01(t / T); var p = Vector3.Lerp(p0, goal, k) + Vector3.up * Mathf.Sin(k * Mathf.PI) * (1.4f + d * .16f); cc.Move(p - Pos); vy = 0; yield return null; }
                        ghost = 0; Burst(a.fx is "arc" ? "quake" : a.fx, Pos, face, a.radius, a.color, a.color2); int n = Sweep(a.radius, 360, hit, q => B(q)); if (n > 0) { Clock.Stop(.1f); if (a.heal > 0) Heal(Out(a.magic) * a.pow * a.heal * .4f * n); } break;
                    }
                case Kind.Buff: Buff(a.buff, a.time); if (a.id == "r_revenant") { Cleanse(); mana = Mathf.Min(st.mana, mana + st.mana * .2f); } Fx.Pillar(Pos, col, 1.1f, 3.2f); Fx.Ring(Pos, col, a.radius); Fx.Burst(Mid, col, 24, 3, .14f, Fx.Star, .8f, Vector3.up, 1); Sound.At("buff", Pos); if (a.buff == "warcry") { Sound.At("roar", Pos, .7f); Cam.Shake(.3f); foreach (var q in Foes) if (Dist(q) < a.radius) q.Inflict("chill", 0); } if (a.buff == "veil") { Fx.Burst(Mid, Fx.C("6a5090", 1, .7f), 26, 2, 1.2f, Fx.Smoke, 1.2f, null, 1, .4f, false, .6f); foreach (var q in Foes) if (q.target == this) q.target = null; } break;
                case Kind.Heal: Heal(st.hp * a.heal * HealMul); if (a.id == "pal2") Cleanse(); Buff(a.buff, a.time); Fx.Pillar(Pos, col, 1.3f, 4); Fx.Burst(Mid, col, 30, 2, .13f, Fx.Star, 1.1f, Vector3.up, 1, 1); Sound.At("heal", Pos); break;
                case Kind.Summon: for (int k = 0; k < a.count; k++) { var p = Pos + Quaternion.Euler(0, 70 * (k * 2 - a.count + 1), 0) * face * 2.2f; p.y = Fx.Ground(p.x, p.z); Foe.Spawn(a.summon, p, transform.eulerAngles.y, Level, team, a.time, this); } Sound.At("summon", Pos); break;
                case Kind.Zone: StartCoroutine(ZoneOver(a, goal)); break;
                case Kind.Rain: StartCoroutine(RainOver(a, a.range > 4 || foe ? goal : Pos)); break;
                case Kind.Beam: { var o = Pos + Vector3.up * Tall * .6f; for (int k = 0; k < 4; k++) { Fx.Beam(o, o + face * a.range, col, a.radius * 1.1f, .3f); Fx.Burst(o + face * a.range * UnityEngine.Random.value, col, 10, 4, .25f, Fx.Star, .4f, null, 1, 0, true, .8f); if (k == 0) { Sound.At("thunder", Pos); Fx.Glow(o + face * 4, col, 16, 6, .7f); } foreach (var q in Foes) { var d = q.Pos - Pos; float al = Vector3.Dot(d, face); if (al > -.5f && al < a.range && (d - face * al).magnitude < a.radius + q.radius) { if (q.Take(this, B(q, .28f)) == Res.Hit && a.heal > 0) Heal(st.hp * a.heal * .25f); } } Cam.Shake(.25f); yield return new WaitForSeconds(.13f); } break; }
                case Kind.Blink: for (int k = 0; k < Mathf.Max(1, a.count); k++) { var q = target && !target.dead && To(target).magnitude < a.range + 2 ? target : Foes.Where(x => Dist(x) < a.range).OrderBy(x => Dist(x)).FirstOrDefault(); Fx.Burst(Mid, col, 24, 3, .35f, Fx.Smoke, .5f, null, 1, 0, true, .5f); Sound.At("bolt", Pos, .7f, 1.4f); if (!q) { cc.Move(face * 5); Fx.Burst(Mid, col, 16, 3, .2f, Fx.Star, .4f); break; } var bk = q.Pos - (team == 1 ? Quaternion.Euler(0, 160, 0) * -To(q).normalized : q.transform.forward) * (q.radius + radius + .5f); bk.y = Mathf.Max(Fx.Ground(bk.x, bk.z), q.Pos.y) + .05f; Teleport(bk); transform.rotation = Quaternion.LookRotation(To(q)); face = transform.forward; if (k > 0 || team == 1) body.Act(a.clip, 1.4f); if (team == 1) { yield return new WaitForSeconds(.32f); } Fx.Slash(Mid, transform.rotation * Quaternion.Euler(0, 0, 40 - k * 80), 2.2f, 150, col); Sound.Any("swing", 3, Pos); if (Dist(q) < 2) { var b = B(q, 1f / Mathf.Max(1, a.count)); b.crit = team == 0 ? 1 : 0; if (q.Take(this, b) == Res.Hit) { Clock.Stop(.07f); Cam.Shake(.3f); } } if (a.count > 1) yield return new WaitForSeconds(.2f); } break;
            }
            Trails(false); if (a.heal > 0 && a.kind == Kind.Rain) Heal(st.hp * a.heal * HealMul); while (body.Acting && body.ActTime < i.len - .14f && !(this is Player && body.ActTime > h0 + .32f && Eager)) yield return null;
        }
        protected virtual bool Eager => false; public virtual float HealMul => 1; public int Level = 1;
        IEnumerator ZoneOver(Ability a, Vector3 p)
        {
            var col = Fx.C(a.color); Fx.Glyph(p, col, a.radius, a.time + .4f); Sound.At(a.fx == "grave" ? "summon" : "burst", p, .8f); int n = Mathf.Max(2, Mathf.RoundToInt(a.time / .5f)); for (int k = 0; k < n; k++) { for (int s = 0; s < 6; s++) { var q = p + Quaternion.Euler(0, UnityEngine.Random.Range(0, 360), 0) * Vector3.forward * a.radius * Mathf.Sqrt(UnityEngine.Random.value); q.y = Fx.Ground(q.x, q.z); if (a.fx == "thorn") { Fx.Burst(q, col, 4, 5, .3f, Fx.Petal, .5f, Vector3.up, .4f); Fx.Pillar(q, col * .7f, .22f, 1.5f, .4f); } else if (a.fx == "leaf") Fx.Burst(q + Vector3.up * 2, col, 6, 3, .3f, Fx.Petal, .9f, Vector3.right, 1); else { Fx.Pillar(q, col, .3f, 2.2f, .6f); Fx.Burst(q, col, 3, 2, .4f, Fx.Smoke, .8f, Vector3.up, .5f); } } foreach (var t in Foes) if (new Vector2(t.Pos.x - p.x, t.Pos.z - p.z).magnitude < a.radius + t.radius && Mathf.Abs(t.Pos.y - p.y) < 3) t.Take(this, new Blow { raw = Out(a.magic) * a.pow / n, magic = a.magic, dir = t.Pos - p, color = a.color, status = a.status, stagger = 4, silent = k > 0 }); yield return new WaitForSeconds(.5f); }
        }
        IEnumerator RainOver(Ability a, Vector3 c)
        {
            var col = Fx.C(a.color); for (int k = 0; k < a.count; k++) { var fs = Foes; var p = c + Quaternion.Euler(0, k * 137.5f, 0) * Vector3.forward * a.radius * Mathf.Sqrt((k + .3f) / a.count); if (fs.Any() && team == 0 && k % 2 == 0) { var near = fs.Where(q => (q.Pos - c).magnitude < a.radius + 2).ToArray(); if (near.Length > 0) p = near[k / 2 % near.Length].Pos; } else if (team == 1 && k % 3 == 0 && target) p = target.Pos; p.y = Fx.Ground(p.x, p.z); StartCoroutine(Drop(a, p, k % 2 == 1 && a.color2 != "ffffff" ? Fx.C(a.color2) : col)); yield return new WaitForSeconds(a.tele > 0 ? .17f : .09f); }
        }
        IEnumerator Drop(Ability a, Vector3 p, Color c)
        {
            float r = a.fx is "meteor" ? 2.1f : a.fx == "pillar" ? 1.6f : 1.3f, w = a.tele > 0 ? .85f : .3f; Fx.Warn(p, Vector3.forward, r, 360, w, 0, team == 0); if (a.fx is "pillar") yield return new WaitForSeconds(w); else { var o = Fx.Orb(Fx.I.transform, c, a.fx == "meteor" ? .8f : .35f, a.fx == "leaf" ? 1 : 0); for (float t = 0; t < w; t += Time.deltaTime) { o.transform.position = p + new Vector3(-3, 12, 2) * (1 - t / w); Fx.Burst(o.transform.position, c, 1, .5f, a.fx == "meteor" ? .6f : .2f, a.fx == "meteor" ? Fx.Flame : Fx.Dot, .3f); yield return null; } Destroy(o); }
            if (a.fx == "pillar") { Fx.Pillar(p, c, r * .8f, 9, .5f); Fx.Ring(p, c, r, .35f); Fx.Burst(p, c, 8, 5, .16f, Fx.Star, .5f, Vector3.up, 1); Sound.At("burst", p, .5f, 1.4f); } else if (a.fx == "meteor") Burst("meteor", p, Vector3.forward, r, a.color, a.color2); else { Fx.Ring(p, c, r, .3f, 1.3f); Fx.Burst(p, c, 8, 4, .16f, a.fx == "leaf" ? Fx.Petal : Fx.Star, .4f, Vector3.up, 1); Sound.At("arrow_hit", p, .5f); }
            foreach (var t in Foes) if (new Vector2(t.Pos.x - p.x, t.Pos.z - p.z).magnitude < r + t.radius * .7f && Mathf.Abs(t.Pos.y - p.y) < 3) t.Take(this, Make(a.pow * 2.4f / Mathf.Sqrt(a.count * 2), a.magic, a.stagger * .5f, t.Pos - p, a.color, a.status));
        }
        public void Shoot(Ability a, Vector3 dir, float share, int k = 0) => Projectile.Fire(this, a, dir, share, k);
        public Vector3 Muzzle => Rig && Rig.weapon2 && Heritage.Kind(Rig.look.weapon) == "bow" ? Rig.weapon2.position + transform.forward * .3f : Pos + Vector3.up * Tall * .66f + transform.forward * (radius + .35f);
    }
    public class Grow : MonoBehaviour { public void Go(float s, float t) => StartCoroutine(G(s, t)); IEnumerator G(float s, float t) { for (float k = 0; k < 1; k += Time.deltaTime / t) { transform.localScale = Vector3.one * s * Mathf.Min(1, k * 9) * Mathf.Min(1, (1 - k) * 5); yield return null; } Destroy(gameObject); } }
    public class Projectile : MonoBehaviour
    {
        Combatant own; Ability a; Vector3 v; float share, life, grav, home, age; bool pierce; readonly HashSet<Combatant> hit = new(); Color c; Transform vis; Combatant tgt; Vector3 swirl;
        public static void Fire(Combatant o, Ability a, Vector3 dir, float share, int k)
        {
            var g = new GameObject("bolt"); g.transform.SetParent(Fx.I.transform); var p = g.AddComponent<Projectile>(); p.own = o; p.a = a; p.share = share; p.c = Fx.C(a.color); p.tgt = o.target && !o.target.dead ? o.target : null; g.transform.position = o.Muzzle; float sp = a.speed > 2 ? a.speed : 16; if (p.tgt && a.fx is not ("foxfire" or "blade" or "needle") && a.kind == Kind.Bolt) { var d = p.tgt.Mid - o.Muzzle; dir = new Vector3(dir.x, d.y / Mathf.Max(1, new Vector2(d.x, d.z).magnitude), dir.z); } p.v = dir.normalized * sp; p.life = a.range / sp + (a.fx is "foxfire" or "blade" ? 1.2f : 0); p.pierce = a.fx is "crescent" or "palm" || a.id == "ran2"; p.home = a.fx is "foxfire" or "blade" ? 6.5f : a.fx == "homing" ? 2.2f : 0; if (a.fx is "foxfire" or "blade") p.v += Vector3.up * (3 + k % 3); if (a.fx == "pot") { p.grav = 14; float dd = p.tgt ? o.To(p.tgt).magnitude : a.range * .7f; float T = Mathf.Max(.35f, dd / sp); p.v = dir * dd / T + Vector3.up * (grav0 * T * .5f - (p.tgt ? 1 / T : 1.2f)); p.life = 3; } p.Build();
            Sound.At(a.fx == "arrow" || a.fx == "needle" ? "bow" : "bolt", o.Pos, .6f, a.fx == "crescent" ? .7f : 1);
        }
        const float grav0 = 14;
        void Build()
        {
            if (a.fx is "arrow" or "needle") { var src = Catalog.Prefab("weapons").GetComponentsInChildren<MeshFilter>(true).First(m => m.name == (a.fx == "arrow" ? "w_arrow" : "w_dagger")); var g = new GameObject("m"); g.transform.SetParent(transform, false); g.transform.localRotation = src.transform.localRotation; g.transform.localScale = src.transform.lossyScale * (a.fx == "arrow" ? 1.1f : .55f); g.AddComponent<MeshFilter>().sharedMesh = src.sharedMesh; g.AddComponent<MeshRenderer>().sharedMaterial = own.body.mat; Fx.Orb(transform, c * .5f, .22f); }
            else if (a.fx == "crescent") { InvokeRepeating(nameof(Arc), 0, .05f); } else { Fx.Orb(transform, c, a.fx == "palm" ? .9f : a.fx is "foxfire" ? .34f : a.fx == "blade" ? .26f : .42f); Fx.Orb(transform, Color.white, a.fx == "palm" ? .4f : .16f); }
            var l = gameObject.AddComponent<Light>(); l.type = LightType.Point; l.color = c; l.range = 5; l.intensity = 1.6f;
        }
        void Arc() => Fx.Slash(transform.position - v.normalized * .9f, Quaternion.LookRotation(new Vector3(v.x, 0, v.z)) * Quaternion.Euler(0, 0, 6), a.radius * 1.15f, 150, c, .16f, .45f);
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0 || !own) { if (!own) Destroy(gameObject); return; } age += dt; if (home > 0 && age > .18f) { if (!tgt || tgt.dead) tgt = own.Foes.OrderBy(f => (f.Pos - transform.position).sqrMagnitude).FirstOrDefault(); if (tgt) { var d = (tgt.Mid - transform.position).normalized; v = Vector3.RotateTowards(v, d * v.magnitude, home * dt * (own.team == 1 ? .28f : 1), 0); } } v += Vector3.down * grav * dt; var step = v * dt; var p = transform.position; transform.rotation = Quaternion.LookRotation(v);
            if (a.fx is not ("arrow" or "needle" or "crescent")) Fx.Burst(p, c, 1, .5f, a.fx is "foxfire" or "pot" ? .4f : .22f, a.fx is "foxfire" or "pot" ? Fx.Flame : Fx.Dot, .35f); else if (Random.value < .5f) Fx.Burst(p, c, 1, .3f, .1f, Fx.Dot, .3f);
            foreach (var f in own.Foes) { if (hit.Contains(f)) continue; float rad = (pierce ? a.radius : .32f) + f.radius; var d = f.Mid - p; float al = Mathf.Clamp(Vector3.Dot(d, step.normalized), 0, step.magnitude); var off = d - step.normalized * al; if (new Vector2(off.x, off.z).magnitude < rad && Mathf.Abs(off.y) < f.Tall * .56f + .3f) { hit.Add(f); if (Boom(f)) return; } }
            bool wall = Physics.SphereCast(p, .1f, step.normalized, out var h, step.magnitude + .05f, Combatant.World, QueryTriggerInteraction.Ignore); if (wall && a.fx != "crescent") { transform.position = h.point; Boom(null); return; } transform.position = p + step; if ((life -= dt) <= 0) Boom(null);
        }
        bool Boom(Combatant f)
        {
            Blow B(Combatant t) => new() { raw = own.Out(a.magic) * a.pow * share, magic = a.magic, stagger = a.stagger * (a.kind == Kind.Volley ? .3f : 1), dir = v, color = a.color, status = a.status, heavy = a.stagger >= 35, unblock = a.unblock };
            if (f && !(a.fx is "comet" or "pot")) { var r = f.Take(own, B(f)); if (r == Res.Hit) { Sound.At("arrow_hit", f.Pos, .5f); if (a.heal > 0) own.Heal(own.Out(a.magic) * a.pow * a.heal * .5f); if (own.team == 0) Cam.Shake(.12f); } if (r == Res.Dodge) return false; if (pierce) return false; }
            if (a.fx is "comet" or "pot") { Fx.Ring(transform.position, c, a.radius, .4f); Fx.Burst(transform.position, c, 20, 6, .3f, a.fx == "pot" ? Fx.Flame : Fx.Star, .5f); Fx.Glow(transform.position, c, a.radius + 4, 5, .35f); Sound.At("burst", transform.position, .8f, 1.15f); Cam.Shake(.2f); foreach (var t in own.Foes) if ((t.Mid - transform.position).magnitude < a.radius + t.radius) t.Take(own, B(t)); } else Fx.Burst(transform.position, c, 8, 4, .16f, Fx.Star, .35f); Destroy(gameObject); return true;
        }
    }
}
