using System.Collections.Generic;
using UnityEngine;
namespace EB
{
    /// One place that turns devices (or the test bot) into intentions.
    public static class Inp
    {
        public static bool Bot, Free = true; public static Vector2 botMove, botLook; public static readonly HashSet<string> botDown = new(), botHeld = new();
        public static readonly Dictionary<string, KeyCode[]> Map = new() { ["light"] = new[] { KeyCode.Mouse0 }, ["heavy"] = new[] { KeyCode.F }, ["block"] = new[] { KeyCode.Mouse1 }, ["dodge"] = new[] { KeyCode.LeftControl, KeyCode.C, KeyCode.Mouse3 }, ["jump"] = new[] { KeyCode.Space }, ["sprint"] = new[] { KeyCode.LeftShift }, ["lock"] = new[] { KeyCode.Tab, KeyCode.Mouse2 }, ["act"] = new[] { KeyCode.E }, ["a1"] = new[] { KeyCode.Alpha1 }, ["a2"] = new[] { KeyCode.Alpha2 }, ["a3"] = new[] { KeyCode.Alpha3 }, ["a4"] = new[] { KeyCode.Alpha4, KeyCode.Q }, ["a5"] = new[] { KeyCode.Alpha5, KeyCode.V }, ["form"] = new[] { KeyCode.X }, ["swap"] = new[] { KeyCode.G }, ["focus"] = new[] { KeyCode.Z }, ["hold"] = new[] { KeyCode.H }, ["regroup"] = new[] { KeyCode.B }, ["pair"] = new[] { KeyCode.Y }, ["party"] = new[] { KeyCode.P }, ["order"] = new[] { KeyCode.O }, ["heal"] = new[] { KeyCode.R }, ["mana"] = new[] { KeyCode.T }, ["bag"] = new[] { KeyCode.I }, ["journal"] = new[] { KeyCode.J }, ["map"] = new[] { KeyCode.M }, ["self"] = new[] { KeyCode.K }, ["menu"] = new[] { KeyCode.Escape }, ["next"] = new[] { KeyCode.E, KeyCode.Space, KeyCode.Return } };
        public static bool Down(string a) { if (Bot) return botDown.Contains(a); foreach (var k in Map[a]) if (Input.GetKeyDown(k)) return true; return false; }
        public static bool Held(string a) { if (Bot) return botHeld.Contains(a); foreach (var k in Map[a]) if (Input.GetKey(k)) return true; return false; }
        public static Vector2 Move { get { if (Bot) return botMove; var v = new Vector2((Input.GetKey(KeyCode.D) || Input.GetKey(KeyCode.RightArrow) ? 1 : 0) - (Input.GetKey(KeyCode.A) || Input.GetKey(KeyCode.LeftArrow) ? 1 : 0), (Input.GetKey(KeyCode.W) || Input.GetKey(KeyCode.UpArrow) ? 1 : 0) - (Input.GetKey(KeyCode.S) || Input.GetKey(KeyCode.DownArrow) ? 1 : 0)); return Vector2.ClampMagnitude(v, 1); } }
        public static Vector2 Look => Bot ? botLook : new Vector2(Input.GetAxisRaw("Mouse X"), Input.GetAxisRaw("Mouse Y") * (Settings.S.invert ? -1 : 1)) * Settings.S.sense; public static float Zoom => Bot ? 0 : Input.GetAxisRaw("Mouse ScrollWheel");
        public static string Key(string a) => Map[a][0] switch { KeyCode.Mouse0 => "LMB", KeyCode.Mouse1 => "RMB", KeyCode.Mouse2 => "MMB", KeyCode.LeftControl => "Ctrl", KeyCode.LeftShift => "Shift", KeyCode.Escape => "Esc", KeyCode.Space => "Space", KeyCode.Tab => "Tab", var k when k >= KeyCode.Alpha0 && k <= KeyCode.Alpha9 => ((int)k - 48).ToString(), var k => k.ToString() };
        public static void Cursor(bool free) { Free = free; if (Application.isBatchMode) return; UnityEngine.Cursor.lockState = free ? CursorLockMode.None : CursorLockMode.Locked; UnityEngine.Cursor.visible = free; }
        public static void EndFrame() { if (Bot) botDown.Clear(); }
    }
}
