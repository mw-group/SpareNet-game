# The Drowned Coast

All twelve files embed the same 1024 × 1024 RGB JPEG. The unlit sheet uses a 512 × 512 reduction. Shells count connected pieces after welding UV and normal splits.

| Model | Triangles / limit | Shells |
| --- | ---: | ---: |
| m3-jetty | 418 / 420 | 1 |
| m3-jetty-far | 50 / 50 | 1 |
| m3-rowboat | 468 / 480 | 6 |
| m3-oar | 56 / 60 | 1 |
| m3-wreck | 1090 / 1100 | 4 |
| m3-wreck-far | 90 / 90 | 1 |
| m3-net | 366 / 380 | 8 |
| m3-roll | 172 / 180 | 2 |
| m3-buoy | 257 / 260 | 4 |
| m3-trap | 178 / 180 | 2 |
| m3-stake | 69 / 70 | 2 |
| m3-tidepost | 403 / 420 | 1 |

The jetty deck is level at 2.195 m and tiles every 8 m. The rowlock seats are centred at (±0.84, 0.84, 0.10) in game coordinates. The tidepost's gold band crosses 1.60 m.

## Reservations

The 60 m change is still visible from some angles. The distant jetty legs taper, and the wreck closes several spaces between ribs. The net floats look faceted close up. Some separate parts overlap slightly at their attachments.

Rebuild from the workspace root with `node blender.mjs make.py -- check`. The source paintings are included beside the script. Extra inspection renders go to `tmp/`.

The paintings gear ornament wood lie here as JPEG. The scripts read PNG: before a rebuild turn them back with `sips -s format png x.jpg --out x.png`.
