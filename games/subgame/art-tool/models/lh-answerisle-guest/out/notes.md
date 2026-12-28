# Island guest cottage

5,492 triangles · 3.764648 m total height · one embedded 1024 × 1024 JPEG base colour texture.

The cottage forms one closed shell when matching positions are joined. Counting loose parts within each mesh gives 2 in `hard` (building and lantern foot) and 21 in `hard-light` (20 panes and the lantern glass). The glass completes the surface. Repeated details share UVs. Distinct atlas regions have at least 10 px between them.

## File comparison

| Read from both GLBs | refs/guest.glb | lh-answerisle-guest.glb |
| --- | --- | --- |
| Object and mesh names | `hard`, `hard-light` | `hard`, `hard-light` |
| Materials in mesh order | `solid`, `lit_shine` | `solid`, `lit_shine` |
| Bone names | None | None |
| Motion names and lengths | None | None |

Both files have the same bounds to 0.001 mm, including the 70 mm foundation below ground. The source is a static cottage, so the six lower panels show three views at 9 m and three details at 2.5 m.

The flower boxes look a little angular in profile, and the painted door hardware looks flat at a grazing angle.

Rebuild with `node blender.mjs make.py` from the project folder.
