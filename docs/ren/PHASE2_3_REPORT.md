# Ren: phases 2 and 3

Finished files: `Work/Ren/final/` (not in git): `Ren_Final.fbx`, `Ren_Final.blend`, 17 texture sheets. The files in `Incoming/Ren` are unchanged (checksums compared).

## Phase 2: visual fidelity
- The retopologised hair, ears and neck were damaged beyond local repair, so they were taken again from the high-poly model and simplified. No missing lock was found when comparing the two by eye from ten angles.
- The face keeps the loop layout of the retopology. New loops around lids, lips and nostrils lie on the high-poly surface. His right eye and brow shape is mirrored to his left, where locks were fused to the brow in the original.
- New texture sheets: Ren_Body, Ren_Face, Ren_Hair (4096 px each: colour, normal, roughness, occlusion; body also metallic).
- Paint errors of the original were removed: skin-coloured hair tips, hair colour on the skin, dark marks on the neck.
- Brows, lid lines, lips, nostrils and skin tone come from `Ren_Head_With_Hair.png`, projected from the front and aligned to the model.

## Phase 3: eyes
- Two separate eyeballs (origin in the middle of the ball, ready for aiming), iris set slightly back, separate clear front layer with the highlight, painted amber iris, pupil and warm sclera.
- Lid edges sit about 0.2 mm off the ball at a height of 1.78 m. The blurred painted eyes are gone from the face texture.
- Separate dark upper lash edge.

## Numbers (exported FBX, read back)
| | Retopo | Final |
|---|---|---|
| Triangles, body mesh | 23,127 | 43,780 |
| Triangles, eyes and lashes | - | 2,672 |
| Edges shared by 3+ faces | see phase 1 | 0 |
| Flipped neighbours | see phase 1 | 0 |
| Open edges | see phase 1 | 54, all inside the eye sockets behind the eyeballs |
| Face pairs that cross | see phase 1 | 10 |

Also measured on the body mesh: 4 faces without area, 8 folded quads, 3 pinched points (before the correction below: 0, 7 and 2; crossing pairs 8).

## Correction after review: hair against skin
- The tips of the locks lying flat on the cheeks are painted in skin colour in the original. They had been taken for skin and partly replaced by the smooth face surface, so hair and cheek ran into each other.
- These locks (both cheeks, both sideburns) are now outlined by hand in `tools/blender/ren_locks.py`, kept as their own geometry and coloured as hair up to a clean edge.
- Colours are now taken from the nearest matching surface of the high-poly model, which removed dark strips beside the locks.

## Known limits
- 20,653 triangles more than the retopology; almost all of it is hair. The hair is triangle-heavy, simplified by script and not drawn by hand. Game use would want lower-detail versions.
- Hair colour is smooth; the fine painted strands of the concept art are not there.
- The hair keeps the shape of the 3D model, so the fringe covers more of the face than in the head reference.
- Small marks remain: a dark speck under the jaw behind each sideburn and slightly rough hair edges between the locks in extreme close-up, a faint outline at the throat, dark dashes along the scarf edge (already in the original).
- The small dark dot on the bridge of the nose in some pictures is the shadow of a lock; it moves with the light and is not in the textures.
- The shade of the upper lid is painted on the eyeball and turns with it in extreme gaze directions.
- No rig, no blend shapes, not tested in Unity or in motion.

Pictures: `PHASE2_*.jpg`, `PHASE3_*.jpg` in this folder.
