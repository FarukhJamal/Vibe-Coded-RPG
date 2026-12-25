# Ren, Phase 1: geometry audit and repair

Status: finished, waiting for approval. Phases 2 and 3 have not been started. No rig, no costume change, no Unity change.

## Files (on the PC, not in git)

| What | Where |
|---|---|
| Repaired model | `Work/Ren/phase1/Ren_Phase1_Repaired.fbx` |
| Textures of the rebuilt faces (4096) | `Work/Ren/phase1/Ren_Rebuilt_*.png` |
| Blender scene: original, retopo before, repaired | `Work/Ren/ren_phase1.blend` |
| Comparison sheets | `Work/Ren/renders/gate_{body,head,face}_{clay,tex,wire}.jpg` |

The files in `Incoming/Ren` were only read. Their checksums are the same as before the work.

## Numbers, measured on the exported FBX after importing it again

| | Retopo before | Repaired |
|---|---|---|
| Open edges | 2,799 | 0 |
| Separate pieces | 53 | 1 |
| Pairs of faces cutting through each other | 485 | 2 |
| Folded quads | 26 | 0 |
| Doubled points | 528 | 0 |
| Edges with three or more faces, flipped neighbours | 0 | 0 |
| Faces pointing against the original surface | 229 | 85 |
| Original surface not matched (of 60,000 samples) | 3,479 | 1,036 |
| the same, visible places only | 1,717 | 625 |
| Mean distance of the points to the original (figure 1.78 m tall) | 1.6 mm | 0.2 mm |
| Triangles | 23,127 | 31,504 |
| Quads / triangle faces | 9,530 / 4,067 | 8,556 / 14,341 |

## What was done

1. Both models already lined up (0.01 degrees, 0.02 % scale). Nothing was changed there.
2. The original high-poly has no open edge at all. Every gap in the retopo was therefore damage, not a designed clothing opening. Sleeves, hems and collar are folded closed surfaces in the original and still are.
3. Damaged faces were cut out. The outline of each cut was traced over the original, the missing surface was taken from the original and simplified. 8,394 faces of the retopo were kept, 5,203 were replaced or split.
4. Kept faces close to a cut were settled onto the original surface so that both sides meet without a step. Nose and mouth were left out of this on purpose.
5. The rebuilt faces have their own texture sheet, copied from the original. The kept faces use the retopo textures unchanged.

## What is not good yet

- The rebuilt areas are mostly triangles. They are closed and accurate, but they do not have clean edge loops. This matters most at the eyelids, where part of the loops was lost. Phase 3 rebuilds them.
- The triangle count went up by 36 %.
- The mouth still has the smirk of the retopo. The original has a neutral mouth. Phase 2.
- The strand lines on the back of the head are still flat in the mesh. Phase 2.
- Hair colour smeared on the forehead, a line at the mouth corner, and skin colour on hair tips are in the supplied textures. The hair tips are wrong in the original high-poly too. Phase 2.
- Two pairs of faces still touch: one in the fringe (visible only very close), one hidden between coat and trousers.
- 69 tiny rebuilt faces got no colour, 30 of them in visible places, each about 1 to 2 mm wide.
- Small uneven shading remains on the left shoulder, where the tassel meets the coat, and at the hem.

## Repeat the work

`ren_import.py`, `ren_baseline.py`, `ren_audit.py`, `ren_repair.py -- --fresh`, `ren_bake.py`, `ren_after.py`, `ren_verify.py` in `tools/blender`, each through `tools/run.sh blender`. Then `ren_gates.py` from `Work/Ren`.
