# Ren: rig and cloth movement

Source: the approved `BlenderSource/Ren/Ren_Final.blend` (not changed). Result: `BlenderSource/Ren/Ren_Rig.blend` and `EclipsedBloodlines/Assets/Art/Ren/Ren.prefab`.

## What was made
- Skeleton: 111 bones (body with the game's bone names, all fingers, eyes, 57 bones in 23 loose chains).
- Skin weights, at most four bones a point. Trousers, coat and front cloth move as separate layers.
- Live movement in Unity (`RenCloth.cs`): coat, front cloth, sleeves, ponytail, tassels on the chest, gourd. Fingers close around what he holds.
- 144 moves of the game, solved again for his proportions (`Ren_Moves.fbx`).
- Test scene: `bash tools/run.sh play Ren "all|0,1,4|all|0|-"`. Film: `ren_moves.mp4`.

## Changes to surfaces, in the rigged copy only
The approved model is one closed skin, so the garments were glued together. 1130 hidden faces between them were removed, 134 corners split, 63 loose specks removed and a plain inner layer in the trousers' colour added. Trouser faces with paint of the front cloth, and the dark inside of the front cloth, now borrow the picture of the faces beside them. Face and hair were not touched.

## Measured in Unity, all 144 moves (5144 frames)
- 46,884 triangles, about 0.45 ms a frame for the cloth on this PC, in the editor.
- Joint lengths stay exact, no invalid numbers.
- The test allows a cloth joint to sink 35 mm below the trousers' surface. 15 frames exceed it: knocked down (9), third fist strike (3), dodge (2), death (1). Deepest 60 mm. 448 frames exceed 10 mm.
- The test counts a joint as sunk only when it is behind all six surface samples around it. An earlier, stricter count (behind any one) gave false alarms between the legs.

## Known limits
- Lying on the ground after a knock-down, the front cloth still folds up in places. There is no collision with the ground.
- On the highest knee lifts the front cloth bunches up and small grey patches can show.
- Large sleeves balloon when an arm is lifted far back.
- The two cord tassels in front ride on the front cloth, they do not swing by themselves.
- No blinking or facial expression.
- He is a test prefab. The playable character in the game is unchanged.
