# Weapons linked to races

Two things decide how good a weapon is in your hands. **Class** training gives its branch attack and riposte. **Race** decides how much of a people's weapon answers you.

| Who holds it | Weapon numbers | Each blow (harm, posture) | Gift |
|---|---|---|---|
| Its own race, or a fused form with that blood | +30% | +12% | awake, and trained whatever the class |
| Someone who remembers that bloodline | -15% | -5% | asleep |
| A stranger | -40% | -20% | asleep |
| Ordinary weapons, in any hands | 0 | 0 | none |

The rules are at the top of `Scripts/Data/Heritage.cs`; the weapon table is at the bottom of it.

## The 24 weapons
Speed, reach and posture are factors on the weapon family's own moves.

| Race | Weapon | Family | Rank | Speed | Reach | Posture | Power |
|---|---|---|---|---|---|---|---|
| Human | Wayfarer's Promise | katana | Fine | 1.05 | 1 | 1 | 1 |
| Human | Cherry Crest | nodachi | Relic | 1.04 | 1.03 | 1 | 1 |
| Elf | The Unhurried | bow | Fine | .95 | 1 | 1.05 | 1.1 |
| Elf | Moonflower Crook | staff | Relic | 1.04 | 1 | 1 | 1 |
| Dwarf | Hearthwall | sword | Fine | .92 | .98 | 1.35 | 1.05 |
| Dwarf | The Ledger | maul | Relic | .92 | 1 | 1.25 | 1.08 |
| Goblin | Unlisted Pair | daggers | Fine | 1.14 | .95 | .85 | .94 |
| Goblin | Receipts | sickles | Relic | 1.12 | 1 | .92 | .96 |
| Hobgoblin | Standard-Bearer | spear | Fine | 1 | 1.06 | 1.1 | 1 |
| Hobgoblin | Scarlet Commission | katana | Relic | .96 | 1 | 1.22 | 1.06 |
| Ogre | Bridge-Stone | maul | Fine | .84 | 1.08 | 1.4 | 1.15 |
| Ogre | Avalanche Flower | axe | Relic | .88 | 1.08 | 1.3 | 1.14 |
| Vampire | Physician's Visit | runeblade | Fine | 1.1 | 1.04 | .88 | 1 |
| Vampire | Long Mourning | scythe | Relic | 1.05 | 1.03 | .95 | 1.02 |
| Demon | Broken Clause | glaive | Fine | .97 | 1.03 | 1.1 | 1.08 |
| Demon | Kept Promise | greatsword | Relic | .95 | 1.03 | 1.15 | 1.12 |
| Celestial | Choir's Answer | sword | Fine | 1.05 | 1 | 1 | 1 |
| Celestial | Sunwheel | spear | Relic | 1.05 | 1.05 | 1 | 1.03 |
| Kitsune | The Ninth Door | fan | Fine | 1.08 | 1.05 | .95 | 1 |
| Kitsune | Both Halves of the Moon | sickles | Relic | 1.1 | 1.06 | .92 | 1 |
| Dragonkin | River Fin | glaive | Fine | 1.03 | 1.05 | 1 | 1.02 |
| Dragonkin | Last Weather | greatsword | Relic | 1 | 1.05 | 1.08 | 1.06 |
| Revenant | Gravewrapped Hands | gauntlets | Fine | 1.08 | 1.08 | 1 | .98 |
| Revenant | Unfinished Sentence | katana | Relic | 1.06 | 1 | .95 | 1.04 |

## Gifts
| Race | Gift | Effect |
|---|---|---|
| Human | Second Wind | Landing the last cut of a chain returns 18 stamina and 5 focus. |
| Elf | First Leaf | +30% harm to foes above four fifths of their health. |
| Dwarf | Rune of Weight | Heavy blows wear down posture 40% faster. |
| Goblin | Loose Change | Blows out of a dodge hit 20% harder and cause bleeding. |
| Hobgoblin | By the Manual | Ripostes hit 35% harder. |
| Ogre | Landslide | Heavy blows that land shake everyone standing near. |
| Vampire | House Call | Blows return another 4% of their harm as health. |
| Demon | Ember Clause | Heavy blows burn. +20% harm to burning foes. |
| Celestial | Answered Light | Perfect guards restore 6% health and 12 focus. |
| Kitsune | Foxfire | Heavy blows that land throw a foxfire at the foe. |
| Dragonkin | Stormwake | The last cut of a chain calls down lightning. |
| Revenant | Cold Company | Heavy blows chill. +20% harm to chilled foes. |

## Getting them
- Your own race's two weapons are at Hanae's Counter in Moonveil from the start (250 and 520 coin). Kitsune weapons are there too.
- The other peoples' weapons are in the regional shops. The Arms page names the shop.
- Remembering a bloodline in the story gives you that people's first weapon.

## Measured
Light hits, same class and level, on the same target (`play Heritage`, 25 December 2026):

| | Ogre | Human who remembers ogre blood | Human stranger | Human with an ordinary maul of the same rank |
|---|---|---|---|---|
| Bridge-Stone (ogre maul) | 79 | 57 | 44 | 59 |

All 24 were stronger in their own race's hands. These figures include the race's own strength, so the gap is wider than the weapon bonus alone.
An automated player finished the story on this version with all twelve bloodlines remembered.
Not checked one by one: ten of the twelve gifts have no test of their own effect (burn and chill have), and nobody has judged the balance by hand yet.
