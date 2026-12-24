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
