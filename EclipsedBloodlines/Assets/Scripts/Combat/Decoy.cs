using System.Linq;
using UnityEngine;
namespace EB
{
    /// A kitsune's false self: stands where you stood, draws every eye, and bursts into foxfire when struck or when its moment is over.
    public class Decoy : Combatant
    {
        Player by; float life; bool drain, spent;
        public static Decoy Leave(Player p, float seconds, bool drain)
        {
            foreach (var o in All.OfType<Decoy>().ToArray()) o.Burst_(); var g = new GameObject("Decoy"); g.transform.SetPositionAndRotation(p.Pos, p.transform.rotation); var d = g.AddComponent<Decoy>(); d.by = p; d.life = seconds; d.drain = drain; d.team = p.team; d.glow = p.glow; d.stance = p.stance; d.st = new Stats { hp = 1, guard = 0, power = p.st.power, spirit = p.st.spirit }; d.hp = 1; d.sta = d.mana = 1;
            var r = CharacterRig.Create(p.S.Dressed(), g.transform); d.Setup(r, .36f, 1.72f); r.Base("idle_" + p.stance); Fx.Burst(d.Mid, Fx.C(drain ? "ff4060" : "70c8ff"), 18, 2, .5f, Fx.Smoke, .7f, null, 1, .3f, true, .5f); Sound.At("vanish", d.Pos, .5f);
            foreach (var f in d.Foes.OfType<Foe>()) if (d.Dist(f) < 14 && (f.target == p || f.engaged)) f.Lure(d, seconds * (f.Boss ? .6f : 1)); return d;
        }
        void Update() { if (spent) return; vy = 0; if ((life -= Time.deltaTime) <= 0) Burst_(); else if (Random.value < Time.deltaTime * 12) Fx.Burst(Mid, Fx.C(drain ? "ff5070" : "70c8ff"), 1, .6f, .2f, Fx.Flame, .7f, Vector3.up, .7f); }
        public override void Die(Combatant src) => Burst_();
        void Burst_()
        {
            if (spent) return; spent = dead = true; string c = drain ? "ff4060" : "60c0ff"; Fx.Ring(Pos, Fx.C(c), 3.2f, .5f); Fx.Burst(Mid, Fx.C(c), 26, 5, .4f, Fx.Flame, .6f, null, 1, .6f); Fx.Glow(Mid, Fx.C(c), 7, 4, .4f); Sound.At("burst", Pos, .6f, 1.4f);
            foreach (var f in Foes) if (Dist(f) < 3.2f) { f.Take(by, new Blow { raw = st.spirit * .9f, magic = true, color = c, status = "burn", stagger = 14, dir = f.Pos - Pos, silent = true }); if (drain && by) by.Heal(by.st.hp * .03f); } Destroy(gameObject);
        }
    }
}
