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
Set `EB_ARGS`, and set `EB_SAVES` to a scratch folder so real saves are never touched.

| Switch | `EB_ARGS` example | Does |
|---|---|---|
| `-ebcampaign` | `new elf ranger main 540 mend` | plays the story to an ending |
| `-ebtour` | `front`, `pages`, `hits`, `rin`, `fight g_vampire human samurai 14` | screenshots; checks every menu button |
| `-ebbench` | `5 Shots` / `film` | frame rates per region / records a reel |
| editor `play Arena` | see `ArenaHarness.cs` | class against guardian sweeps |
