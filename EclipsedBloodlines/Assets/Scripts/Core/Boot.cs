using System.Linq;
using UnityEngine;
namespace EB
{
    /// The only object in the main scene. Command-line switches start the automated players used for testing a finished build.
    public class Boot : MonoBehaviour
    {
        void Awake()
        {
            var a = System.Environment.GetCommandLineArgs(); var g = a.Contains("-ebcampaign") || a.Contains("-ebtour") || a.Contains("-ebbench") ? new GameObject("Harness") : null;
            if (a.Contains("-ebcampaign")) g.AddComponent<CampaignHarness>(); else if (a.Contains("-ebtour")) g.AddComponent<TourHarness>(); else if (a.Contains("-ebbench")) g.AddComponent<BenchHarness>(); else Game.Boot();
        }
    }
}
