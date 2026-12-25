# Technical overview
Unity 6000.3.12f1, URP 17.3, C#, hand-written HLSL. One scene (`Assets/Scenes/Main.unity`) holds one object, `Boot`.

| Folder | Holds |
|---|---|
| `Core` | `Game` (flow, regions, quests, saves), `Inp` (input layer), `Sound`, `Grid` (paths), test harnesses |
| `Data` | races, classes, fusions, abilities, foes, items, save state, `Story` parser |
| `Combat` | `Combatant` (shared rules), `Player`, `Foe` (AI, bosses), `Technique` (ability interpreter), `Fx`, `Cam` |
| `Characters` | `Look` (appearance data), `CharacterRig` (assembles parts), `Body` (animation) |
| `World` | `Regions*` (layout as code), `WorldBuilder` (terrain, props), `GrassField`, `Atmosphere` |
| `UI` | `Kit` (widgets), `Pages`, `Create`, `Hud` |

- **Adding content is data:** a race, class, foe or fusion is one entry in `Data`; dialogue, quests and lore are plain text in
  `Assets/Resources/story.txt`; a region is one method in `Regions*.cs`.
- **Appearance** is a `Look` record saved with the player, so creation, equipment and fusion all use one assembly path.
- **Saves:** three JSON slots, written to a temporary file and then swapped. Autosaves at lamps, quests and conversations.
- **Input** goes through `Inp`, which is also how the test player drives the game.

## Test tools (also work in the finished build)
Set `EB_ARGS`, and set `EB_SAVES` to a scratch folder so real saves are never touched. Tests are silent unless `EB_SOUND=1`.

| Switch in the build | In the editor | `EB_ARGS` example | Does |
|---|---|---|---|
| `-ebcampaign` | `play Campaign` | `new elf ranger all 540 harmony` | plays the story to an ending |
| `-ebtour` | `play Tour` | `front`, `pages`, `hits`, `slots`, `regions heights`, `trials g_warden human:samurai 6` | screenshots, menu checks, boss trials |
| `-ebbench` | | `4 Shots` | frame rate in every region and with a crowd |
| | `play Check` | | proves that every goal can be reached, and checks the story file |
| | `play Heritage` | | race weapons: list, bonds, saves, and measured hits in own and strange hands |
| | `play Arena` | see `ArenaHarness.cs` | fights without the story |
| | `play Lineup` | `concept ren_a,ren_b` | portraits of champions and foes |
