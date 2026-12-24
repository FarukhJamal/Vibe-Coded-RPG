using System.Collections;
using System.Linq;
using UnityEngine;
namespace EB
{
    /// EB_ARGS "samurai:human hollow,hollow_spear 25" — a bot fights; logs outcomes and saves action frames.
    public class ArenaHarness : MonoBehaviour
    {
        IEnumerator Start()
        {
            Trace.On(); Game.Skip = true; float wall = Time.realtimeSinceStartup; var a = (System.Environment.GetEnvironmentVariable("EB_ARGS") ?? "samurai:human hollow 20").Split(' '); QualitySettings.vSyncCount = 0; Application.targetFrameRate = -1; Time.captureDeltaTime = a.Length > 4 ? 1 / 30f : 1 / 60f; new GameObject("Atmosphere").AddComponent<Atmosphere>(); new GameObject("Fx").AddComponent<Fx>(); gameObject.AddComponent<Clock>(); new GameObject("Sound").AddComponent<Sound>(); Application.SetStackTraceLogType(LogType.Log, StackTraceLogType.None); gameObject.AddComponent<Game>(); var w = Regions.All["moonveil"].Build(); Fx.Ground = w.H; var cam = new GameObject("Cam").AddComponent<Cam>(); int shot = 0; Combatant.Damaged += (c, d, k) => { if (k != "heal") dmg += d; };
            foreach (var bout in a[1].Split('|')) foreach (var spec in a[0].Split(','))
            {
                if (Time.realtimeSinceStartup - wall > 500) break; var bo = bout.Split('@'); int plv = bo.Length > 1 ? int.Parse(bo[1]) : a.Length > 3 ? int.Parse(a[3]) : 4, flv = bo.Length > 2 ? int.Parse(bo[2]) : plv;
                var q = spec.Split(':'); var S = new SaveData { race = q[1], cls = q[0], level = plv }; S.look = Looks.Make(S.Race, S.Class, false, 1); S.Kit(); if (q.Length > 2 && q[2] != "") { S.fusions.Add(q[2]); S.form = q[2]; } var p = Player.Create(S, w.On(0, -14), 0); cam.follow = p; cam.Snap(20); Inp.Bot = true; Inp.Free = false; S.Give("dew", 3); int i = 0; if (plv >= 6) S.weapon = $"w_{q[0]}1"; if (plv >= 12) S.weapon = $"w_{q[0]}2"; if (plv >= 6) foreach (var x in Item.Expand(plv >= 10 ? "a_hob" : "a_reed")) S.Equip(x.slot, x.id); if (q.Length > 3) S.weapon = q[3]; HitView.On = System.Environment.GetEnvironmentVariable("EB_HIT") == "1"; if (HitView.On && !GetComponent<HitView>()) gameObject.AddComponent<HitView>(); for (int r = 0; r < plv - 1; r++) { var ids = S.Class.abilities.Append(S.Race.ability).Where(x => S.level >= Ability.All[x].level && S.Rank(x) < 3).ToList(); if (ids.Count > 0) S.RankUp(ids[r % ids.Count]); } p.Redress(); p.Rest(); foreach (var f in bo[0].Split(',')) { var e = Foe.Spawn(f, w.On(-3 + i * 3, -4 + i % 2), 180, flv); if (e.Boss) e.yieldAt = 1; e.Wake(p); i++; }
                float T = float.Parse(a[2]), t0 = Time.time, next = 0, sh = 1.2f; int n = 0; p.locked = Combatant.All.FirstOrDefault(c => c.team == 1); while (Time.realtimeSinceStartup - wall < 500 && Time.time - t0 < T && !p.dead && Combatant.All.Any(c => c.team == 1 && !c.dead))
                {
                    float t = Time.time - t0; Inp.EndFrame(); Bot.Drive(p); cam.cam.enabled = false; if (a.Length < 5 && t > sh) { sh += T / 9; ShotHarness.Save(cam.cam, $"arena_{q[0]}_{n++}", 1280, 720); } yield return null; next = t;
                }
                Debug.Log($"[EB] {bout} {spec}: {(p.dead ? "LOST" : Combatant.All.Any(c => c.team == 1 && !c.dead) ? "timeout" : "won")} {Time.time - t0:0.0}s player hp {p.hp:0}/{p.st.hp:0} dews {S.Count("dew")} foes left {Combatant.All.Count(c => c.team == 1 && !c.dead)} [{string.Join(" ", Combatant.All.Where(c => c.team == 1).Select(c => $"{c.name} {c.hp / c.st.hp * 100:0}%"))}] dealt+taken {dmg:0} deflects {Combatant.Parries} breaks {Combatant.Breaks} finishes {S.Did("finish")} ripostes {S.Did("riposte")} evades {S.Did("evade")}"); Combatant.Parries = Combatant.Breaks = 0; dmg = 0; foreach (var c in Combatant.All.ToArray()) Destroy(c.gameObject); Fx.Clear(); Inp.botHeld.Clear(); yield return null; yield return null; shot++;
            }
#if UNITY_EDITOR
            UnityEditor.EditorApplication.Exit(0);
#endif
        }
        float dmg;
    }
    /// Plays competently enough to prove encounters are winnable; also used by the campaign test.
    public static class Bot
    {
        static float guard0, guardT, chargeT, act, dodge, ab, side = 1; static readonly System.Collections.Generic.HashSet<float> judged = new(); public static float Skill = .78f;
        static string Heavy(float now) { chargeT = now + UnityEngine.Random.Range(.2f, .9f); return "heavy"; }
        public static void Drive(Player p)
        {
            Inp.botHeld.Remove("block"); Inp.botHeld.Remove("sprint"); var foes = p.Foes.OrderBy(f => p.Dist(f)).ToArray(); Inp.botMove = Vector2.zero; if (foes.Length == 0) return; var f = p.locked && !p.locked.dead ? p.locked : foes[0]; if (!p.locked || foes[0] != f && p.Dist(foes[0]) + 4 < p.Dist(f)) p.locked = f = foes[0]; var anchor = foes.FirstOrDefault(x => x is Foe { D: { role: "anchor" } }); if (anchor) p.locked = f = anchor; float d = p.Dist(f), now = Time.time; if (d > 34) return; bool rng = p.S.Arm.ranged; var boss = f as Foe; bool counter = boss && boss.Countering, guard = boss && boss.Guarding;
            float want = counter ? 4 : rng ? 7.5f : 1f; Vector3 dir = p.To(f).normalized, across = Vector3.Cross(Vector3.up, dir) * side; Vector3 mv = d > want + (rng ? 5 : .3f) ? dir : d < want - (rng ? 3 : 1) ? -dir + across * .5f : rng || counter ? across * .6f : Vector3.zero;
            foreach (var x in foes) { float t = x.strikeAt - now; if (t is < .17f and > 0 && p.Dist(x) < x.strikeR + .8f && now > dodge && p.sta > 24 && judged.Add(x.strikeAt)) { if (!rng && !(x is Foe { Unguardable: true }) && UnityEngine.Random.value < .45f) { guard0 = x.strikeAt - .06f; guardT = x.strikeAt + .2f; act = guardT; } else if (UnityEngine.Random.value < Skill) { dodge = now + .5f; side = -side; Inp.botDown.Add("dodge"); var a = p.To(x).normalized; mv = Vector3.Cross(Vector3.up, a) * side + (rng ? -a * .5f : a * .15f); act = now + .44f; } } }
            if (now > guard0 && now < guardT) { Inp.botHeld.Add("block"); Inp.botHeld.Remove("heavy"); act = now + .02f; return; } if (chargeT > now) Inp.botHeld.Add("heavy"); else Inp.botHeld.Remove("heavy");
            var loc = Quaternion.Inverse(Cam.I.Flat) * mv; Inp.botMove = Vector2.ClampMagnitude(new Vector2(loc.x, loc.z), 1); if (d > 9 && !rng) Inp.botHeld.Add("sprint"); if (now < act) return; bool danger = foes.Any(x => x.strikeAt - now is > 0 and < .45f && p.Dist(x) < x.strikeR + .5f); if (p.hp < p.st.hp * .48f && p.S.Count("dew") > 0 && !danger && (d > 2 || p.hp < p.st.hp * .3f)) { Inp.botDown.Add("heal"); act = now + 1.2f; return; } if (counter || danger && !rng) return;
            act = now + .1f; if (now > ab) for (int i = 4; i >= 0; i--) { var s = p.Slot(i); if (s != null && p.Cool(s) <= 0 && p.mana > s.mana && p.sta > s.stamina && d < s.range + 1) { Inp.botDown.Add("a" + (i + 1)); ab = now + 1.4f; return; } } if (d < (rng ? 22 : 2.2f)) Inp.botDown.Add(guard && p.sta > 30 || f.stunT > .8f || UnityEngine.Random.value < .1f && p.sta > 60 ? Heavy(now) : "light");
        }
    }
}
