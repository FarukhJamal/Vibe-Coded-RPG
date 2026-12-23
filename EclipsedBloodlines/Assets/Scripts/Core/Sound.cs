using System.Collections.Generic;
using UnityEngine;
namespace EB
{
    /// Pooled one-shots, two-deck music crossfades, regional ambience.
    public class Sound : MonoBehaviour
    {
        public static Sound I; public static float Master = .8f, Music = .65f, Effects = .85f; readonly Dictionary<string, AudioClip> bank = new(); AudioSource[] pool; int next; AudioSource a, b, amb, amb2; string track = "", want = ""; float duck; readonly Dictionary<string, float> last = new();
        void Awake()
        {
            I = this; foreach (var c in Resources.LoadAll<AudioClip>("Audio/sfx")) bank[c.name] = c; pool = new AudioSource[28]; for (int i = 0; i < pool.Length; i++) { var g = new GameObject("s" + i); g.transform.SetParent(transform); pool[i] = g.AddComponent<AudioSource>(); pool[i].playOnAwake = false; pool[i].rolloffMode = AudioRolloffMode.Linear; pool[i].minDistance = 5; pool[i].maxDistance = 42; pool[i].dopplerLevel = 0; }
            AudioSource D() { var s = gameObject.AddComponent<AudioSource>(); s.loop = true; s.playOnAwake = false; s.spatialBlend = 0; s.volume = 0; s.ignoreListenerPause = true; return s; } a = D(); b = D(); amb = D(); amb2 = D();
        }
        public static bool Has(string n) => I && I.bank.ContainsKey(n);
        public static void Play(string n, float vol = 1, float pitch = 1, float jitter = .06f) => I?.One(n, Vector3.zero, 0, vol, pitch, jitter);
        public static void At(string n, Vector3 p, float vol = 1, float pitch = 1, float jitter = .08f) => I?.One(n, p, .85f, vol, pitch, jitter);
        public static void Any(string n, int count, Vector3 p, float vol = 1, float pitch = 1) => At(n + Random.Range(0, count), p, vol, pitch);
        void One(string n, Vector3 p, float blend, float vol, float pitch, float jitter)
        {
            if (!bank.TryGetValue(n, out var c)) { Debug.LogError("[EB] no sound " + n); return; } if (last.TryGetValue(n, out var t) && Time.unscaledTime - t < .035f) return; last[n] = Time.unscaledTime; var s = pool[next = (next + 1) % pool.Length]; s.transform.position = p; s.spatialBlend = blend; s.clip = c; s.pitch = pitch * Random.Range(1 - jitter, 1 + jitter); s.volume = vol * Effects * Master; s.Play();
        }
        public static void Score(string n) { if (I) I.want = n ?? ""; }
        public static void Ambience(string n, string second = null) { if (!I) return; void Set(AudioSource s, string k) { var c = k == null ? null : I.bank["amb_" + k]; if (s.clip != c) { s.clip = c; if (c) s.Play(); else s.Stop(); } } Set(I.amb, n); Set(I.amb2, second); }
        public static void Duck(float t) { if (I) I.duck = t; }
        void Update()
        {
            float dt = Time.unscaledDeltaTime; duck -= dt; if (want != track) { (a, b) = (b, a); track = want; if (track != "") { a.clip = Resources.Load<AudioClip>("Audio/music/" + track); if (!a.clip) Debug.LogError("[EB] no track " + track); a.time = 0; a.Play(); } }
            float v = Music * Master * (duck > 0 ? .25f : 1); a.volume = Mathf.MoveTowards(a.volume, track == "" ? 0 : v, dt * .7f); b.volume = Mathf.MoveTowards(b.volume, 0, dt * .6f); if (b.volume <= 0 && b.isPlaying) b.Stop(); amb.volume = Mathf.MoveTowards(amb.volume, .5f * Effects * Master, dt * .4f); amb2.volume = Mathf.MoveTowards(amb2.volume, .3f * Effects * Master, dt * .4f);
        }
    }
}
