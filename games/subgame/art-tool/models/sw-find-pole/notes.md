# The steelyard

| File | Triangles | Loose shells | Weight clearance |
| --- | ---: | ---: | ---: |
| sw-find-pole.glb | 180 | 3 | 18.9 mm |
| sw-find-pole-far.glb | 40 | 3 | 19.9 mm |

The wrap, loose end and point share the shaft surface. The other shells are the hanging weight and the stone rest. Only the close rest omits its floor face. All three far shells are closed.

Both files use one hard mesh and one set material. The original 1024 × 1024 JPEG and the two embedded images match byte for byte. All three SHA-256 checks gave `ad242f0c7d711ecef71d5306d08789ec679f7546ccdc6cac3ffe5b3e42cc7d46`.

The sheet uses flat, unlit renders of both GLBs imported back into Blender. The camera is 2 m high, with an 18 mm lens at 4 m and a 26.5 mm lens at 12 m on a 36 mm sensor.

**Weakest view** — End-on at 12 m on pale slabs, the shaft foreshortens into the stone. The far mesh keeps the pale wrap and the marked weight but loses the loose cloth end, red tie and open ring.

Rebuild with `node blender.mjs make.py` from the project folder.
