# Windbend Harbour

All 11 exports use the same embedded 1024 × 1024 JPEG at quality 98. The painted regions have 5 px of edge bleed on each side, giving 10 px between neighbouring regions. The materials use a single unlit base colour map.

JPEG SHA-256 `8354fee2c85c5a989e6e53bba6344804e6d08d8e9b269705703833772253f136`

## File checks

The rebuild reads the exported GLBs and compares their mesh, node and material names, transformations and position bounds with the matching files in `refs/`. An origin match means both files use identity transforms at (0, 0, 0). Dimensions are glTF X × Y × Z in metres, with +Y up. The error is the largest relative difference on any axis.

| File | Triangles / limit | Loose shells | Reference size | Export size | Max error | Names | Origin |
|---|---:|---:|---|---|---:|---|---|
| box-blue.glb | 324 / 330 | 1 | 2.5996 × 2.5503 × 11.6201 | 2.6000 × 2.5500 × 11.6200 | 0.0150% | Match | Match |
| box-blue2.glb | 648 / 650 | 2 | 3.0928 × 5.1499 × 11.6201 | 3.0928 × 5.1500 × 11.6201 | 0.0019% | Match | Match |
| box-red.glb | 324 / 330 | 1 | 2.5996 × 2.5503 × 11.6201 | 2.6000 × 2.5500 × 11.6200 | 0.0150% | Match | Match |
| box-red2.glb | 648 / 650 | 2 | 3.0928 × 5.1499 × 11.6201 | 3.0928 × 5.1500 × 11.6201 | 0.0019% | Match | Match |
| box-green.glb | 324 / 330 | 1 | 2.5996 × 2.5503 × 11.6201 | 2.6000 × 2.5500 × 11.6200 | 0.0150% | Match | Match |
| box-green2.glb | 648 / 650 | 2 | 3.0928 × 5.1499 × 11.6201 | 3.0928 × 5.1500 × 11.6201 | 0.0019% | Match | Match |
| box-sand.glb | 324 / 330 | 1 | 2.5996 × 2.5503 × 11.6201 | 2.6000 × 2.5500 × 11.6200 | 0.0150% | Match | Match |
| box-sand2.glb | 648 / 650 | 2 | 3.0928 × 5.1499 × 11.6201 | 3.0928 × 5.1500 × 11.6201 | 0.0019% | Match | Match |
| ship.glb | 852 / 860 | 1 | 70.4443 × 24.0000 × 13.0000 | 70.4440 × 24.0000 × 13.0000 | 0.0005% | Match | Match |
| crane.glb | 520 / 530 | 1 | 11.2002 × 28.1001 × 36.0000 | 11.2000 × 28.1000 × 36.0000 | 0.0017% | Match | Match |
| boat.glb | 96 / 100 | 3 | 7.0752 × 8.5000 × 2.0000 | 7.0750 × 8.5000 × 2.0000 | 0.0028% | Match | Match |

Every file has mesh and node `hard` with material `solid`. The ship and crane also keep `hard-light` with `lit_shine`. The four forward window strips and the mast beacon match their reference light bounds to within 1 mm. The crane reaches towards Blender −Y. Both vessels keep their reference bows towards +X.

Shells count connected surfaces after joining equal positions across UV, normal and material seams. Counting each object separately gives one body and four light strips for the ship, and one body and one beacon for the crane. The sailboat has a continuous hull and mast plus two sails. Each stacked pair has two separate containers.

## Position bounds

These minimum and maximum coordinates include the below-water keels and the crane feet. Values are in metres from the file origin.

| File | Reference | Export |
|---|---|---|
| box-blue.glb | (-1.2998, 0.0249, -5.8101) to (1.2998, 2.5752, 5.8101) | (-1.3000, 0.0250, -5.8100) to (1.3000, 2.5750, 5.8100) |
| box-blue2.glb | (-1.5464, 0.0249, -5.8101) to (1.5464, 5.1748, 5.8101) | (-1.5464, 0.0250, -5.8101) to (1.5464, 5.1750, 5.8101) |
| box-red.glb | (-1.2998, 0.0249, -5.8101) to (1.2998, 2.5752, 5.8101) | (-1.3000, 0.0250, -5.8100) to (1.3000, 2.5750, 5.8100) |
| box-red2.glb | (-1.5464, 0.0249, -5.8101) to (1.5464, 5.1748, 5.8101) | (-1.5464, 0.0250, -5.8101) to (1.5464, 5.1750, 5.8101) |
| box-green.glb | (-1.2998, 0.0249, -5.8101) to (1.2998, 2.5752, 5.8101) | (-1.3000, 0.0250, -5.8100) to (1.3000, 2.5750, 5.8100) |
| box-green2.glb | (-1.5464, 0.0249, -5.8101) to (1.5464, 5.1748, 5.8101) | (-1.5464, 0.0250, -5.8101) to (1.5464, 5.1750, 5.8101) |
| box-sand.glb | (-1.2998, 0.0249, -5.8101) to (1.2998, 2.5752, 5.8101) | (-1.3000, 0.0250, -5.8100) to (1.3000, 2.5750, 5.8100) |
| box-sand2.glb | (-1.5464, 0.0249, -5.8101) to (1.5464, 5.1748, 5.8101) | (-1.5464, 0.0250, -5.8101) to (1.5464, 5.1750, 5.8101) |
| ship.glb | (-33.8003, -2.0000, -6.5000) to (36.6440, 22.0000, 6.5000) | (-33.8000, -2.0000, -6.5000) to (36.6440, 22.0000, 6.5000) |
| crane.glb | (-5.6001, -0.5000, -12.0000) to (5.6001, 27.6001, 24.0000) | (-5.6000, -0.5000, -12.0000) to (5.6000, 27.6000, 24.0000) |
| boat.glb | (-3.3164, -0.2998, -1.0000) to (3.7588, 8.2002, 1.0000) | (-3.3160, -0.3000, -1.0000) to (3.7590, 8.2000, 1.0000) |

## Art review

The door latches soften at close range. The white tern repeats across the ship’s cargo, and the sails look quite thin when seen straight down the mast line.

## Rebuild

Run `node blender.mjs make.py` from the project directory. Use `node blender.mjs make.py -- refs` for the originals and `node blender.mjs make.py -- proof near` for the extra inspection views. The concept was drawn with the built-in image tool. The prompt is saved in `concept.txt`.
