# Canyon Station • Self-loading shotgun

| Asset | Triangles | Closed shells | Mesh objects | Skin |
| --- | ---: | ---: | ---: | --- |
| vm-shotgun-auto | 27,080 | 39 | 39 | 49 shared joints, one influence per vertex |
| w-shotgun-auto | 6,984 | 39 | 1 | None |

Both files carry identical 4096 × 4096 JPEGs at quality 95 with 4:4:4 sampling. The maps are sRGB base color with contact shade, tangent-space normal (+Y), and linear occlusion, roughness and metallic in R, G and B. One opaque material uses the same atlas in both files. The receiver, ventilated cover and sight rib have priority in the layout. The world mesh simplifies the curves, handguard ribs and controls.

The world origin is at the grip. The model is about 0.94 m long. The supplied arms and carbine determine the hand spacing, rest pose and motion style. No previous shotgun was provided for a dimensional comparison. The arms appear in the sheet only.

## Animation

All clips use 30 samples per second. Frame numbers start at zero. Out marks the first frame the magazine clears the housing. In marks the first fully seated frame. Ready marks the end of the return to the idle or aimed pose. A dash indicates no event.

| Clip | Seconds | Loop | Out | In | Ready |
| --- | ---: | :---: | ---: | ---: | ---: |
| idle | 3.000 | Yes | — | — | 0 |
| run | 0.600 | Yes | — | — | 18 |
| draw | 0.700 | No | — | — | 21 |
| away | 0.400 | No | — | — | — |
| fire | 0.533 | No | — | — | 16 |
| aim-in | 0.200 | No | — | — | 6 |
| aim-idle | 2.000 | Yes | — | — | 0 |
| aim-fire | 0.600 | No | — | — | 18 |
| reload | 2.633 | No | 18 | 52 | 79 |
| reload-empty | 3.267 | No | 17 | 52 | 98 |
| look | 3.000 | No | — | — | 90 |

The loaded magazine clears at 0.600 s and the empty one at 0.567 s. Both seat at 1.733 s. The empty reload pulls the bolt fully back at frames 75–76 and returns it at frame 80. The magazine exchanges below the camera. The mag2 joint carries the visible top shell. The muzzle and port sockets are positioned by animation to preserve the common bind pose.

## Review

The 16:9 camera test at 65° vertical measured roughly 10% image coverage at idle and 25% at peak inspection, including the police arms. Draw and away clear the frame. The high and game meshes passed static part intersection checks.

The median density on the visible receiver is about 79 pixels/cm at idle. The cheek rest reaches about 70 pixels/cm in aim. Some bevels, stock transitions and forward surfaces fall below 60 pixels/cm.

The world fore-end loses some rib depth at glancing angles. The glove fit is closest in the held poses. Fast finger transitions during the magazine change can still show slight clipping.
