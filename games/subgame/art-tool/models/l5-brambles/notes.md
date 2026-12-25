# Heart of the Brambles

Each file embeds the same 1024 × 1024 sRGB JPEG. The unlit sheet shows the models at ground level and retains the previous far tree. Buried skirts are open on near models. Each far root is one closed shell.

Shell counts include the main body. They ignore UV cuts and count each double-sided grass blade once.

| Model | Triangles | Shells |
|---|---:|---:|
| m5-tree | 244 | 1 |
| m5-tree-far | 44 | 6 |
| m5-sapling | 80 | 5 |
| m5-grass | 40 | 8 |
| m5-root-a | 758 | 2 |
| m5-root-a-far | 90 | 1 |
| m5-root-b | 260 | 1 |
| m5-root-b-far | 40 | 1 |
| m5-root-c | 638 | 1 |
| m5-root-c-far | 60 | 1 |
| m5-oldest | 1064 | 3 |
| m5-rose | 210 | 4 |

The tree’s wrapping vine and the crossings in the wall use painted relief. The arch has a separate winding vine. The oldest bramble has three intertwined stems, with a rose in the position of the old clock.

The far tree uses 12 triangles for the top crown, 8 for each side crown, 12 for the trunk and 2 for each double-sided branch strip.

At 60 m, mean silhouette IoU against the near tree rose from **71.92%** to **88.22%**. The lowest new view scored **86.84%**. Both tests used the same eight level views at 45° intervals, a 1.6 m eye height, 1080p and a 60° vertical field of view. I compared above-ground masks at 4 × 4 samples per pixel, with the tree about 84 pixels tall. Mean linear luminance was 0.13864 near and 0.13868 far.

The far crowns still show facets at some angles. The hook changes silhouette at the distance switch. The rose rim and a few thorn shoulders show facets up close. I checked the transition in Blender and could not verify it in the game.

Here the far tree carries the same picture as the accepted set (paper-white crowns): farpic.mjs put it in.
