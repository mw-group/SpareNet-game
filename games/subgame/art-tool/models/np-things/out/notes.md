# Night Porter · Personal effects

Every GLB embeds the same 1024 × 1024 high-quality JPEG. The atlas has 10-pixel gutters between painted regions. Paired pieces and repeated trims share UVs.

| Model | Triangles / limit | Shells |
| --- | ---: | ---: |
| np-lantern | 892 / 900 | 1 |
| np-hand | 1040 / 1100 | 1 |
| np-key | 200 / 200 | 3 |
| np-watch | 294 / 300 | 1 |
| np-glove | 400 / 400 | 1 |
| np-train | 496 / 500 | 7 |
| np-glasses | 244 / 250 | 3 |
| np-score | 196 / 200 | 2 |
| np-ticket | 128 / 150 | 1 |
| np-photo | 180 / 200 | 1 |
| np-sign | 100 / 100 | 1 |
| np-ball | 196 / 200 | 1 |
| np-shoes | 496 / 500 | 2 |
| np-hat | 300 / 300 | 1 |

Shells are counted after joining coincident positions at UV seams and material boundaries. The lantern body and its separate `glass` mesh meet along two open rings. Together they form one closed shell. Only the chimney uses `Belvedere_shine`.

The hand and lantern share a grip pivot. The sign hangs from its eyelet. Other pieces sit on the table plane. The score and wallet lie open, and the spectacles rest face down with one arm raised.

## Trade-offs

The watch chain still looks chunky in profile. Its links, the lantern guards and the wallet ticket are painted. The spectacles have open rims, and the chimney has a painted glow with no transparency. The ball shows facets up close.
