using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace EB
{
    public enum Res { None, Hit, Block, Parry, Dodge }
    public struct Blow { public float raw, stagger, crit; public bool magic, heavy, unblock, silent; public string color, status; public Vector3 dir; }
    /// Shared rules for anyone who can fight: numbers, buffs, ailments, poise, movement and being hit.
    public abstract partial class Combatant : MonoBehaviour
    {
        public static readonly List<Combatant> All = new(); public static Action<Combatant, float, string> Damaged; public static Action<Combatant, Combatant> Died;
        public const int World = 1 | 1 << 9, Walk = 1 | 1 << 8 | 1 << 9; public Body body; public CharacterController cc; public Stats st = new(); public float hp, mana, sta, poise, poiseMax = 30, radius = .4f; public int team; public bool dead, blocking, invul, armored; public float strikeAt = -9, strikeR, parryT, vy, stunT, busyT; public Vector3 knock; public Combatant target; public string stance = "kat"; protected Coroutine act; public string glow = "8fd8ff"; public float lastHurt = -99, lastHit = -99;
        public readonly Dictionary<string, float> buffs = new(); readonly Dictionary<string, (float t, float dps)> ails = new(); float ailTick; public WeaponTrail trail, trail2; public bool Busy => act != null; public Vector3 Pos => transform.position; public float Tall => body ? body.Height : 1.7f; public Vector3 Mid => Pos + Vector3.up * Tall * .56f; public CharacterRig Rig => body as CharacterRig;
        protected virtual void OnEnable() => All.Add(this); protected virtual void OnDisable() => All.Remove(this);
        protected void Setup(Body b, float rad, float tall) { body = b; radius = rad; gameObject.layer = 10; cc = gameObject.AddComponent<CharacterController>(); cc.radius = rad; cc.height = Mathf.Max(rad * 2, tall); cc.center = Vector3.up * (cc.height * .5f + .04f); cc.slopeLimit = 52; cc.stepOffset = .42f; cc.skinWidth = .04f; cc.minMoveDistance = 0; Physics.IgnoreLayerCollision(10, 10, true); Rewire(); }
        public void Rewire() { if (trail) Destroy(trail); if (trail2) Destroy(trail2); trail = trail2 = null; if (Rig && Rig.weapon) { trail = gameObject.AddComponent<WeaponTrail>(); trail.hilt = Rig.hilt; trail.tip = Rig.tip; trail.color = Fx.C(glow); } if (Rig && Rig.weapon2 && Heritage.Kind(Rig.look.offhand) is "dagger" or "fists" or "sickle") { trail2 = gameObject.AddComponent<WeaponTrail>(); trail2.hilt = Rig.hilt2; trail2.tip = Rig.tip2; trail2.color = Fx.C(glow); } }
        public void Trails(bool on, string col = null) { if (trail) { trail.on = on; trail.color = Fx.C(col ?? glow); } if (trail2) { trail2.on = on; trail2.color = Fx.C(col ?? glow); } }
        // ---- numbers -------------------------------------------------------------------------
        public bool Has(string b) => buffs.ContainsKey(b); public bool Ail(string a) => ails.ContainsKey(a); public IEnumerable<string> Ails => ails.Keys;
        public void Buff(string b, float t) { if (b != "") buffs[b] = Mathf.Max(t, buffs.TryGetValue(b, out var o) ? o : 0); }
        public float Speed => st.speed * (Has("haste") ? 1.25f : 1) * (Ail("chill") ? .62f : 1);
        public float Out(bool magic) { float m = magic ? st.spirit : st.power; if (Has("rage")) m *= 1.35f; if (Has("warcry")) m *= 1.25f; if (Has("resolve")) m *= 1.18f; return m; }
        public virtual float OutMul(Combatant t) => 1; public virtual float InMul(Combatant src, bool magic) => 1;
        public void Inflict(string s, float raw) { if (s == "") return; float t = AilTime(s); ails[s] = (t, s == "chill" ? 0 : raw * (s == "bleed" ? .16f : .12f)); }
        protected virtual float AilTime(string s) => s == "poison" ? 7 : s == "chill" ? 4 : 5;
        public void Cleanse() => ails.Clear();
        public virtual void Heal(float v, bool show = true) { if (dead || v <= 0) return; hp = Mathf.Min(st.hp, hp + v); if (show && v >= 1) Damaged?.Invoke(this, v, "heal"); }
        // ---- being struck ----------------------------------------------------------------------
        public virtual bool Evades(Combatant src) => invul;
        public Res Take(Combatant src, Blow b)
        {
            if (dead || this is Player && Game.I && Game.I.talking != "") return Res.None; if (Evades(src)) { Dodged(src); return Res.Dodge; } var flat = b.dir; flat.y = 0; bool front = Vector3.Dot(transform.forward, -flat.normalized) > .1f; var at = Mid - flat.normalized * radius * .7f;
            if (blocking && front && !b.unblock)
            {
                if (parryT > 0) { parryT = 0; Fx.Hit(at + transform.forward * .4f, -flat, Fx.C("ffe8a0"), true, true); Fx.Glow(at, Fx.C("ffe8a0"), 7, 5, .3f); Sound.At("parry", at); Cam.Shake(.35f); Clock.Stop(.09f); Parried(src); Parries++; return Res.Parry; }
                float leak = GuardLeak(b); Fx.Hit(at + transform.forward * .4f, -flat, Fx.C("b8d8ff"), false, false); Sound.At("block", at); knock += flat.normalized * (b.heavy ? 5 : 2.6f); Blocked(src, b); if (!(this is Player)) Posture(b.stagger * .6f); if (leak > 0) Lose(src, b.raw * leak * 100 / (100 + st.guard * 5), "chip"); return Res.Block;
            }
            bool crit = UnityEngine.Random.value < (src ? src.st.crit + (src.Has("crit") ? .22f : 0) : 0) + b.crit; float d = b.raw * UnityEngine.Random.Range(.94f, 1.06f) * (crit ? 1.7f : 1) * 100 / (100 + st.guard * (b.magic ? 3 : 5)) * InMul(src, b.magic); if (src) d *= src.OutMul(this); if (Has("stone")) d *= .5f; if (Has("rage")) d *= 1.2f; if (stunT > 0) d *= 1.3f;
            bool veil = src && src.Has("veil") && !b.silent; if (veil) { d *= 3; src.buffs.Remove("veil"); crit = true; } Fx.Hit(at + UnityEngine.Random.insideUnitSphere * .15f, flat, Fx.C(b.color ?? "ffffff"), b.heavy, crit); if (!b.silent) { Sound.Any("hit", 3, at, b.heavy ? 1 : .85f); if (crit) Sound.At("crit", at, .7f); else if (b.heavy) Sound.At("hit_heavy", at, .8f); } body.Flash(new Color(1.3f, 1.1f, 1.05f, .2f)); lastHurt = Time.time; if (src) src.lastHit = Time.time;
            Inflict(b.status ?? "", b.raw); Lose(src, d, crit ? "crit" : "hit"); if (src && !dead) src.Landed(this, d, b); else if (src) src.Landed(this, d, b); if (!dead) React(src, b, d); return Res.Hit;
        }
        protected virtual float GuardLeak(Blow b) => .25f; protected virtual void Dodged(Combatant src) { } protected virtual void Blocked(Combatant src, Blow b) => body.Act("bhit_" + stance, 1); protected virtual void Parried(Combatant src) { if (src) src.Deflected(this, 1); }
        /// posture: a second bar that fills under pressure. Full means exposed, and exposed means finished.
        public float exposedT; public static int Parries, Breaks; public bool Exposed => exposedT > 0 && !dead; protected virtual float Opening => 1.6f; protected virtual bool Steady => false;
        public bool Posture(float v) { if (dead || Steady) return false; poise += v; lastHurt = Mathf.Max(lastHurt, Time.time - 1.2f); if (poise < poiseMax) return false; poise = 0; Breaks++; Stun(Opening); exposedT = Opening; Fx.Burst(Mid, Fx.C("ffe090"), 18, 5, .2f, Fx.Star, .5f); Sound.At("crit", Pos, .9f, .7f); return true; }
        /// a perfect guard turns the blow back on whoever threw it
        public virtual void Deflected(Combatant by, float k) { if (dead || Posture(poiseMax * .4f * k)) return; Stun(.95f); }
        protected virtual void Landed(Combatant t, float d, Blow b) { float l = st.leech + (Has("rage") ? .08f : 0); if (l > 0) Heal(Mathf.Min(d * l, st.hp * LeechCap), false); if (Has("storm") && !b.silent && !t.dead) { Fx.Beam(t.Mid + Vector3.up * 6, t.Mid, Fx.C("80c0ff"), .35f, .25f); Sound.At("burst", t.Mid, .35f, 1.7f); t.Take(this, new Blow { raw = st.spirit * .45f, magic = true, color = "80c0ff", dir = t.Pos - Pos, silent = true }); } }
        public void Lose(Combatant src, float d, string kind) { d = Mathf.Max(1, Mathf.Round(d)); hp -= d; Damaged?.Invoke(this, d, kind); if (Has("undying")) hp = Mathf.Max(1, hp); if (hp <= 0 && !Cheat()) { hp = 0; Die(src); } }
        protected virtual float LeechCap => 1; protected virtual bool Cheat() => false;
        protected virtual void React(Combatant src, Blow b, float d)
        {
            var f = b.dir; f.y = 0; f.Normalize(); if (Posture(b.stagger)) { knock += f * 5; return; } if (armored) return; knock += f * (b.heavy ? 4.5f : 2.2f); if (Busy && !b.heavy) return; Interrupt(); body.Act(Vector3.Dot(transform.forward, f) > .3f ? "hit_b" : "hit"); busyT = b.heavy ? .42f : .24f;
        }
        public virtual void Stun(float t) { if (dead) return; Interrupt(); body.Act("stagger", 1); stunT = busyT = t; Fx.Ring(Pos, Fx.C("ffe090"), 1.6f, .4f); Sound.At("hit_heavy", Pos, .7f, .8f); }
        public virtual void Die(Combatant src) { if (dead) return; dead = true; Interrupt(); blocking = false; buffs.Clear(); ails.Clear(); body.Act("death").ToString(); body.hold = true; Trails(false); Sound.At("die", Pos, .7f); Died?.Invoke(this, src); }
        public void Interrupt() { if (act != null) StopCoroutine(act); act = null; beat = Beat.None; view.live = false; Trails(false); armored = false; invul = false; ghost = 0; body.EndAct(.08f); }
        // ---- movement ------------------------------------------------------------------------------
        protected float ghost; public bool grounded;
        public void Shift(Vector3 v) { if (!cc.enabled) return; foreach (var o in All) if (o != this && !o.dead && o.cc && o.cc.enabled && ghost <= 0) { var d = Pos - o.Pos; if (Mathf.Abs(d.y) > 2) continue; d.y = 0; float m = radius + o.radius; float l = d.magnitude; if (l < m && l > .001f) v += d / l * (m - l) * (o.radius > radius * 1.4f ? 8 : 4) * Time.deltaTime; } cc.Move(v); }
        protected void Physics_(Vector3 planar, float dt) { grounded = cc.isGrounded; if (grounded && vy < 0) vy = -3; else vy -= 24 * dt; knock = Vector3.Lerp(knock, Vector3.zero, dt * 7); Shift((planar + knock + Vector3.up * vy) * dt); if (Pos.y < Fx.Ground(Pos.x, Pos.z) - 3) Teleport(new Vector3(Pos.x, Fx.Ground(Pos.x, Pos.z) + .1f, Pos.z)); }
        public void Teleport(Vector3 p) { cc.enabled = false; transform.position = p; cc.enabled = true; vy = 0; }
        public void Face(Vector3 dir, float rate = 720) { dir.y = 0; if (dir.sqrMagnitude > .0001f) transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.LookRotation(dir), rate * Time.deltaTime); }
        public Vector3 To(Combatant t) { var d = t.Pos - Pos; d.y = 0; return d; } public float Dist(Combatant t) => Mathf.Max(0, To(t).magnitude - radius - t.radius);
        public IEnumerable<Combatant> Foes => All.Where(c => c.team != team && !c.dead && c.team < 2 && c.isActiveAndEnabled).ToArray();
        protected void Tick(float dt)
        {
            foreach (var k in buffs.Keys.ToArray()) if ((buffs[k] -= dt) <= 0) buffs.Remove(k); busyT -= dt; if (stunT > 0 && (stunT -= dt) <= 0) body.EndAct(.2f); parryT -= dt; exposedT -= dt; if (Time.time - lastHurt > 2.5f) poise = Mathf.Max(0, poise - dt * poiseMax * .4f); if (Has("regen")) Heal(st.hp * .032f * dt, false);
            ailTick -= dt; bool tick = ailTick <= 0; if (tick) ailTick = .5f; foreach (var k in ails.Keys.ToArray()) { var a = ails[k]; a.t -= dt; if (tick && a.dps > 0 && !dead) { if (k != "bleed" || true) Lose(null, Mathf.Max(1, a.dps * .5f), k); Fx.Burst(Mid, Fx.C(k == "burn" ? "ff8030" : k == "poison" ? "90e050" : "e02040", 1, .8f), 3, 1.2f, k == "burn" ? .28f : .12f, k == "burn" ? Fx.Flame : Fx.Dot, .5f, Vector3.up, .6f); } if (tick && k == "chill") Fx.Burst(Mid, Fx.C("b0f0ff", 1, .7f), 2, .6f, .14f, Fx.Star, .6f); if (dead) return; if (a.t <= 0) ails.Remove(k); else ails[k] = a; }
        }
    }
}
