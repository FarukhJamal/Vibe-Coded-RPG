# Asset pipeline
Everything is generated from scripts; no asset was downloaded except two fonts under the SIL Open Font License
(Shippori Mincho B1, Alegreya Sans; licences beside them in `Assets/Resources/Fonts`).

Run from the repository root in Git Bash. Edit the two paths at the top of `tools/run.sh` if Unity 6000.3.12f1 or Blender 5.2 live elsewhere.

| Step | Command | Makes |
|---|---|---|
| Textures | `bash tools/run.sh textures` | tiles, bark, leaves, faces, markings, banner, icon |
| Buildings, nature | `bash tools/run.sh blender env_buildings.py` · `env_nature.py` | FBX + `.blend` |
| Bodies, hair, features, clothes, weapons | `bash tools/run.sh blender outfits.py` | five skinned body types with modular parts (uses `chars.py`, `champs.py`, `hero.py`, `bosses.py`) |
| Animation | `bash tools/run.sh blender anim.py` | keyframed clips per body type |
| Weapons | `bash tools/run.sh blender arms.py` | weapon families |
| Weapons of the twelve peoples | `bash tools/run.sh blender arms_heritage.py` (`icons` for the pictures only) | `heritage.fbx`, 24 painted icons, review renders |
| Arenas, gates, stairs, lanterns | `bash tools/run.sh blender env_sets.py` | FBX + `.blend` |
| Beasts, wisps | `bash tools/run.sh blender beasts.py` | wolf family, wisp |
| Interface art | `python tools/ui/gen_ui.py` | panels, icons, crests, logo |
| Music and effects | `python tools/audio/gen_audio.py` then `python tools/audio/finish.py` | synthesised score and SFX |
| Import | `bash tools/run.sh unity AssetPipeline.BuildAll` | import settings, materials, prefabs, `Catalog` |
| Check | `bash tools/run.sh play Check` | loads every region, proves each objective is reachable |
| Player | `bash tools/run.sh unity Builder.Windows` | `Build/Windows` |

`tools/blender/eb_mesh.py` is the shared modelling kit. Material names in Blender select the Unity material on import, so a new
prop needs only a function in `env_nature.py` and a `w.Put("name", x, z)` line in a region.
