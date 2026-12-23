using System.Collections;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Threading;
using UnityEngine;
using UnityEngine.Rendering;
namespace EB
{
    /// Developer tool: records the game's own picture and sound to disk while a reel plays. Never active without the -ebbench switch and EB_ARGS=film.
    public class FilmTap : MonoBehaviour
    {
        public string folder; Process ff; readonly BlockingCollection<byte[]> q = new(240); Thread th; RenderTexture rt; bool on; int sent, w, h; float t0; readonly List<float> pcm = new(48000 * 240); int rate;
        IEnumerator Start()
        {
            Directory.CreateDirectory(folder); w = Screen.width; h = Screen.height; rate = AudioSettings.outputSampleRate; rt = new RenderTexture(w, h, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
            ff = Process.Start(new ProcessStartInfo("ffmpeg", $"-y -loglevel error -f rawvideo -pix_fmt rgba -s {w}x{h} -r 30 -i - -c:v libx264 -preset veryfast -crf 21 -pix_fmt yuv420p \"{folder}/reel_v.mp4\"") { UseShellExecute = false, RedirectStandardInput = true, CreateNoWindow = true });
            th = new Thread(() => { foreach (var b in q.GetConsumingEnumerable()) ff.StandardInput.BaseStream.Write(b, 0, b.Length); ff.StandardInput.Close(); }); th.Start(); t0 = Time.realtimeSinceStartup; on = true; var eof = new WaitForEndOfFrame();
            while (on)
            {
                yield return eof; int due = (int)((Time.realtimeSinceStartup - t0) * 30) - sent; if (due <= 0) continue; sent += due; ScreenCapture.CaptureScreenshotIntoRenderTexture(rt); int n = due; AsyncGPUReadback.Request(rt, 0, TextureFormat.RGBA32, r => { if (r.hasError || q.IsAddingCompleted) return; var b = r.GetData<byte>().ToArray(); for (int i = 0; i < n; i++) q.Add(b); });
            }
        }
        void OnAudioFilterRead(float[] d, int ch) { if (!on) return; lock (pcm) for (int i = 0; i < d.Length; i += ch) { pcm.Add(d[i]); pcm.Add(ch > 1 ? d[i + 1] : d[i]); } }
        public void Finish()
        {
            on = false; AsyncGPUReadback.WaitAllRequests(); q.CompleteAdding(); th.Join(60000); ff.WaitForExit(60000); using var f = new BinaryWriter(File.Create(folder + "/reel_a.f32")); lock (pcm) foreach (var v in pcm) f.Write(v); File.WriteAllText(folder + "/reel_rate.txt", rate.ToString()); UnityEngine.Debug.Log($"[EB] film {sent} frames, {pcm.Count / 2 / (float)rate:0.0}s of sound at {rate}");
        }
    }
}
