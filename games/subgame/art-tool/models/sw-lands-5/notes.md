# The Dropfields · 45–120 m

| File | Triangles | Closed shells | JPEG | Near luma | Far luma | Change |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| sw-heap-far.glb | 14 / 14 | 1 | 1024 × 1024 | 106.2 | 109.2 | +2.8% |
| sw-heap-b-far.glb | 18 / 18 | 1 | 1024 × 1024 | 111.7 | 113.7 | +1.7% |
| sw-heap-top-far.glb | 16 / 16 | 1 | 1024 × 1024 | 109.4 | 105.6 | -3.5% |
| sw-gable-far.glb | 44 / 44 | 1 | 1024 × 1024 | 170.5 | 175.7 | +3.0% |
| sw-mirror-far.glb | 34 / 34 | 1 | 1024 × 1024 | 71.4 | 70.8 | -0.9% |
| sw-wardrobe-shut-far.glb | 14 / 14 | 1 | 1024 × 1024 | 55.2 | 54.5 | -1.3% |

Luma is the surface-area-weighted mean of the sRGB texture on a 0–255 scale, sampled 4,096 times per triangle. All six bounds match their near forms. The heaps meet on the original 4 × 3 m rim. Both cap ends reach 0.90 m.

## Embedded JPEG checksums

Each SHA-256 below was computed on the image buffer view read back from the GLB. The build also compared every byte with the source JPEG.

| Source | Matching GLBs | SHA-256 |
| --- | --- | --- |
| refs/drop.jpg | sw-heap-far.glb, sw-heap-b-far.glb, sw-heap-top-far.glb, sw-gable-far.glb, sw-mirror-far.glb | `3d621c8492ccafb751393e070300027723deeb2047d238702938c4b2b5f16f3b` |
| refs/shutin.jpg | sw-wardrobe-shut-far.glb | `db8d8649b5e53b76ae9e8e06a72f7a30ec24766c18bf9bbcbabb4a6caceed800` |

## What still shows

The mirrored wall repeats most visibly at the bedposts. The gable loses its narrow mullion, the mirror carries its arch in the paint, and the shut wardrobe uses one broad floral panel under a shallow peaked cornice.

## Rebuild

Run `node blender.mjs make.py` in the project folder. If macOS cannot start Blender, `python3 make.py --portable` packs the same vertices, faces and UVs using NumPy. Run `python3 sheet.py` for just the GLB checks, notes and unlit sheet.
