# Canyon Station · Throwables

| Pair | World tris | View tris | World / view shells | Body and fittings, W × D × H (mm) |
|---|---:|---:|---:|---:|
| nade-blast | 4,936 | 4,936 | 6 / 6 | 76.5 × 72.5 × 97.1 |
| nade-smoke | 4,672 | 4,672 | 6 / 6 | 68.4 × 72.9 × 120.0 |
| nade-stun | 4,980 | 4,980 | 6 / 6 | 60.4 × 64.5 × 112.1 |
| nade-fire | 6,374 | 6,476 | 19 / 20 | 67.8 × 67.8 × 208.0 |

All eight files embed the same three 4096 × 4096 JPEGs at quality 95, 4:4:4. Base colour includes contact shade. The tangent normal uses +Y. ORM channels are occlusion, roughness and metallic. The atlas uses 20 px gutters between charts. Shell counts weld UV splits and include the view bottle’s lit flame.

**Release on throw and roll at 0.150 s** (frame 9 at 60 fps, zero based). Use the world object from that instant if the engine handles flight. Hide the view mesh after handoff to avoid drawing both. The clips include a short flight for preview. Draw and away connect the lowered pose to idle. Pull connects idle to hold. Only the sheet adds the supplied police arms.

**Limitations.** No older throwable meshes were supplied, so dimensions were fitted to the police glove. I could not verify a 5% match to prior collision bounds. The amber glass is opaque. The flame is a small emissive mesh. Close inspection can show glove contact clipping, and small fittings intersect at their seats. I have not certified 1 mm clearance at every joint.
