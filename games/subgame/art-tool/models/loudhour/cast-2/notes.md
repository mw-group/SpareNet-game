# Four for the pier

Rosa, Bram, Piko, Ines. Read across the cast and down the run. Cells are 160 × 128 with ground at y 116. The GIF crops empty margins and loops in 560 ms. Colour counts in order are 24, 19, 22 and 19.

Rosa’s parts and the embedded travel atlas supply the rig. Two source shades are absent from the required palette. I used #ffe873 for #ffe578 and #ffa32f for #ff984f. All other Rosa pixels are unchanged. Only the requested silhouettes use black.

The overlay shows Rosa’s outline in blue, each new outline in red and shared edges in violet. The last panel frames the shared teal hit mask. I drew it on Rosa because the supplied rig had no collision data. Use the row spans in measure.json to exclude the air between limbs.

Each pose has two legs and two hands on one pistol. The thumb and curled fingers read as groups. The far hand is partly hidden, so individual digits can’t be verified. No wheels, second pistol, shield or flash. Ines’s coat partly covers her rear boot at contact.

Rebuild and check with `python3 build.py` from the project folder. The built-in image tool supplied the study in `review/keys.png`. All sprite pixels come from the local parts and hand-written grids.
