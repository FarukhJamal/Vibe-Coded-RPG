# Test report
Machine: Ryzen 5 7500F, GTX 1660 SUPER, 32 GB, Windows. **All play was done by an automated test player, not a person.**
It uses the same rules, collisions, dialogue and saves as a player, but its commands enter at the input layer.

## Complete playthroughs
| Character | Where | Result |
|---|---|---|
| Human samurai, main story | editor, 2 launches | finished, "mend", level 20, 15 deaths, about 86 game minutes |
| Kitsune mage, everything | editor, several launches | 36/36 quests, 12/12 bloodlines, 10/10 fusions, 36 chests |
| Dwarf monk, main story | **Windows build**, 2 launches | finished, "throne", level 18, 23 deaths, about 148 game minutes |
| Elf ranger, main story | **Windows build**, 1 launch | finished, "mend", level 19, 21 deaths, about 88 game minutes |

All three endings have been reached ("slay" by the mage). Continue works after closing the game. The kitsune mage's save was edited
once, to undo its ending and let the last fusion quests be tested. The monk and ranger runs came before the last small fixes
(arena mist, menu test, title overlap); after those the reachability, menu and boss checks were run again.

## Checks
| Check | Result |
|---|---|
| Every objective, chest, lamp and person can be walked to, all regions | 0 problems |
| Menu buttons: pointer at the centre picks that button | 260 of 260 |
| Region load time | 0.4 to 1.2 s |
| Frame rate, 1080p, default quality | first run 82 to 137 fps average; later run 244 to 410 fps |
| Memory | under 1 GB |
| Sound leaving the mixer in every region | yes |

The two frame-rate runs used the same rendering settings; other programs were probably using the graphics card during the first. Trust the lower one.

## Class sweep, no upgrades or fusion
Reika (level 3): 8 of 8 classes won. Akahane (level 10): 5 of 8. Ouren (level 14): 1 of 8. The last guardian expects gear, a fused form or allies.

## Bugs found by these tests and fixed
- Enemies pushed past their territory healed forever and could not be killed.
- Enemies could kill you during a conversation.
- Recruiting Rin froze the game.
- The hub ran at 50 fps because of leaf shadows.
- One exception appeared in the log of a test that began a boss fight while the player was dead. It was not captured and has not come back.
