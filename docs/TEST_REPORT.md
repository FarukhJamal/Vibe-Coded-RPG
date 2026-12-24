# Test report, 24 December 2026
Machine: Ryzen 5 7500F, GTX 1660 SUPER, 32 GB, Windows. **All play was done by an automated player, not a person.**
It uses the same rules, collisions, dialogue and saves as a player, but its commands enter at the input layer.

## Full playthroughs
| Character | Scope | Result |
|---|---|---|
| Dwarf monk, **Windows build** | main story | finished, "harmony", level 18, about 66 game minutes over two launches, 0 deaths, 0 errors |
| Goblin assassin, editor | everything | finished, "ascension", level 20, 28 quests, 12 bloodlines, 10 fusions, 41 chests, about 145 game minutes over two sessions, 3 deaths |
| Human samurai, editor | main story | finished, "harmony" (earlier in this branch, before the last region and boss changes) |
| Kitsune mage, editor | everything | finished, "severance" (same note) |

The goblin run found one real fault: Ren's duel could be started away from its arena and did nothing. It is fixed, and `Check` passes, but that
exact scene was not played again. All twelve openings were played through to the main story.

The dwarf never died and the goblin died three times. With companions, Balanced may be too easy for a practised player; a person should judge that.

## Guardians, one against one
Human samurai one level above the arena, no fusion, no companions, Balanced. All won.

| Guardian | Seconds | Guardian | Seconds |
|---|---|---|---|
| Yuki | 36 | Ren | 36 |
| Rootbound Warden | 104 | Kurogane | 65 |
| Ironbound Behemoth | 70 | Regent Valcour | 61 |
| Radiant Arbiter | 106 | The One Who Agreed | 92 |

**Eclipse Sovereign**, level 19 with the best armour: Story won in 157 s, Balanced won in 163 s (153 s fused), Fierce **lost** with 5 % left (fused).
Ignoring the ritual anchors, in starting armour, he wins on every difficulty. That is intended: the game tells you to break them.

## Checks
| Check | Result |
|---|---|
| Story file: 71 speakers, 307 scenes, 39 quests | 0 errors |
| Every goal, chest, lamp and person can be walked to | 0 problems |
| Menu buttons: pointer at the centre picks that button | 336 of 336 |
| Erasing a save: asks first, erases only that one | passed |
| Errors in the log of the built game, all regions | 0 |

## Speed in the Windows build
1920 x 1080, default quality, walking and turning for four seconds. Loads take 0.3 to 1.1 s; memory is 1.1 to 1.5 GB.

| Region | Average fps | Slowest 1 % | Worst frame |
|---|---|---|---|
| moonveil | 239 | 153 | 14 ms |
| blossomwind | 242 | 170 | 6 ms |
| emerald | 280 | 166 | 6 ms |
| hollowroot | 338 | 239 | 46 ms |
| scarlet | 261 | 155 | 8 ms |
| maplecourt | 304 | 219 | 5 ms |
| ironheart | 290 | 195 | 5 ms |
| crimson | 272 | 173 | 6 ms |
| ashen | 348 | 261 | 4 ms |
| heights | 337 | 249 | 4 ms |
| citadel | 324 | 187 | 6 ms |
| twinbridge | 243 | 155 | 7 ms |
| o_human | 207 | 175 | 6 ms |
| o_elf | 195 | 159 | 6 ms |
| o_dwarf | 232 | 196 | 5 ms |
| o_goblin | 312 | 254 | 4 ms |
| o_hobgoblin | 213 | 174 | 6 ms |
| o_ogre | 290 | 197 | 5 ms |
| o_vampire | 214 | 188 | 5 ms |
| o_demon | 313 | 253 | 4 ms |
| o_celestial | 262 | 215 | 5 ms |
| o_kitsune | 224 | 185 | 5 ms |
| o_dragonkin | 275 | 235 | 4 ms |
| o_revenant | 230 | 205 | 5 ms |

Twelve champions running in one view, 1.09 million triangles: 110 fps average, 107 fps slowest 1 %.
These runs measure exploration and a crowd. Boss fights with full effects were not measured separately.

## Keyboard and mouse test, final Windows build (24 December 2026)

A script sent real Windows key presses, mouse movement and clicks to the normal game, full screen at 1920x1080. None of the
game's own test modes were used. The game was muted and used a separate save folder. The player's own save was identical before
and after (same SHA-256). No exceptions in any run.

This proves that the controls work. It does not show how the game feels to a person.

The first two runs were one new game from the title screen. The others started from prepared test saves (level and equipment set in the save file), all on Balanced.

| Run | Start | Result |
|---|---|---|
| Title, character creation, naming, opening, first fight | New game | Passed: 3 enemies beaten, 51 % health left |
| Finish "The Border Gate", travel to Moonveil | Same new game | Passed: quest completed, level 2 |
| Moonveil: walking, talking, accepting a quest, clothes, headwear, arts, journal, map, weapon change | Test save, level 12 | Passed: helmet and quest in the save file |
| Fusion: Sister Ume, shrine, Crimson Kitsune, form off and on, fusion art, "Nine Red Doors" | Test save, level 12 | Passed: quest completed and paid |
| Four enemies alone, Blossomwind | Test save, level 5 | Won, 4 beaten, 50 % health left |
| Guarded camp with Yuki and Ren, Ashen Underworld | Test save, level 11 | Camp beaten; a second group was still fighting when the run ended |
| The Fallen Shogun with Yuki and Ren, three phases | Test save, level 12 | Won in about 2.5 minutes, no deaths |
| The Fallen Shogun alone, three tries | Test saves, level 10, 10 and 12 | Not won: one defeat, two stopped at the time limit |
| Four soldiers alone, Scarlet Blade | Test save, level 7 | Lost |

The script fights with a fixed pattern and does not react to attacks, so the lost fights say little about difficulty for a person.

| Control | Evidence |
|---|---|
| W A S D, Shift | Position in the save file: 3.8 m in 0.8 s in each direction; 5.2 m sprinting |
| Mouse look | 300 counts turned the view 36 degrees |
| Space, Ctrl, C | Jump and both dodges seen in the recording |
| Left click, F (tap and hold), right click | Strikes, charged blow and guard seen in the recording |
| 1 2 3 4, V | All four techniques and the fusion art seen |
| R, T | Dew 12 to 11 and ink 6 to 5; health and focus filled |
| G | Weapon changed in the save file; ignored while a blow is running |
| X | Form off and on seen |
| Tab | Locks on in camp fights |
| Middle click | The view turned as with Tab; the lock mark itself was not checked |
| E | Talks and advances lines; does **not** pick an answer from a list (Enter and left click do) |
| I K O P J M, Q and E in menus, Esc | Every page opened, turned and closed |
| H B Z | "Hold here", "To me" and "On your target" shown |
| Y | Only the "companions must trust one another" message; the technique itself was not shown |
| Wheel | Zoom in and out |
| Mouse in menus | Title, save slots, creation, bag, dialogue, fusion, pause and settings |

Not covered with real input: the final boss and the endings, 11 of the 12 openings, the other nine fusions, shops, crafting and a gamepad.
Those that have results elsewhere in this report were tested by the automated player.
