# Eclipsed Bloodlines: development status
**State:** playable from new game to credits as a Windows build. Branch `quality-overhaul`. **No person has played it yet; every test below was done by an automated player.**

Last stable build: 24 December 2026, 0 errors, 799 MB. Its commit is the newest one on this branch that changes `EclipsedBloodlines/`.

## Implemented and verified by the test player
| Area | What is there |
|---|---|
| Combat | 16 weapon families with their own chains and branches, heavy and charged blows, plunges, posture, perfect guard and riposte, dodge, input buffer, lock-on |
| Equipment | 7 armour slots, 2 weapons, accessories, sets, weight, weapon training, forging, shops |
| Bosses | 12 guardians, including the Fallen Shogun with intro, phases and own arena; each has one special mechanic |
| People | 12 races with a passive and a gift, 10 orders with ranks, 10 fusions, 12 companions with orders and pair techniques |
| Story | 39 quests: 12 openings (one per race), 9 main chapters, 7 side and companion quests, 11 fusion quests; 3 endings |
| World | 12 regions and 12 opening scenes |

Details are in `docs/FEATURE_MATRIX.md`, results in `docs/TEST_REPORT.md`.

## Implemented, not verified
- A person playing. Keyboard and mouse were tested with real Windows key presses and mouse movement, but sent by a script (see `docs/TEST_REPORT.md`).
- The two-companion pair technique (Y) with real input: only its "companions must trust one another" message was seen.
- How the music and effects sound. Nobody has listened to the mix.
- Whether it is fun, readable and fair for a person. With companions the test player rarely died, so Balanced may be too easy.

## Known defects and limits
- Characters are far closer to the concept sheets than before, but **they do not match them**: hands, cloth folds and faces are simpler than the paintings.
- Small model faults: gap at the shoulder on the largest build, Gorath's chest is smooth, Bram's shirt puffs, flicker on Aurelia's apron, a hard tip on fox tails.
- Large fallen petals read as stars from close up. The moon is not in view from Moonveil. Ruin arches are dark.
- The party page is sparse.
- Hollowroot has one 46 ms frame just after it loads.
- `docs/gameplay_reel.mp4` is from the first version. The new ten-minute recording of this version is kept outside the repository because of its size (1.1 GB, `Recordings/v4`).
- In a list of answers, E does not pick the marked answer; Enter and left click do.
- G (second weapon) is ignored while a blow is still running.
- Under low trees at a region's edge the camera can end up inside the leaves.
- The editor prints one "index was out of range" line when play starts. It comes from the editor and never appears in the built game.
- No gamepad, no key rebinding, English only, no voices, Windows only, tested on one computer.

## Planned
1. A person plays the first hour; fix what they trip on. 2. Listen to and rebalance the sound. 3. Second pass on faces, hands and cloth.
4. Gamepad and rebinding. 5. A fuller party page. 6. Fix the three input and camera points listed above.

## Resume here
1. `git checkout quality-overhaul`, then open `EclipsedBloodlines` in Unity 6000.3.12f1.
2. Before changing anything: `bash tools/run.sh play Check` must end with "0 problems".
3. Set `EB_SAVES` to a scratch folder before any test, so real saves are never touched. Tests are silent unless `EB_SOUND=1`.
4. After changing a model: run its script, then `bash tools/run.sh unity AssetPipeline.BuildAll`.
5. Before calling it done: `Check`, a full `Campaign` run, `Builder.Windows`, then `-ebbench` in the build. Commands are in `docs/TECHNICAL.md`.
