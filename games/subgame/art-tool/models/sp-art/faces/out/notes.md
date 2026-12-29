# Snowball portraits

Each row of the proof sheet shows one player, in the order given in portraits.json. Read across for calm, glad, hit and sad. The small groups repeat that order at 64 pixels, two per line, with the other scarf colour.

The PNGs use straight alpha and edge colour bleed. The matching white mask gives visible scarf coverage in alpha, leaving bobbles neutral. Multiply the portrait RGB by the team colour within the scarf and keep the portrait alpha. For partial edges, use mask alpha divided by portrait alpha as the blend weight wherever portrait alpha is positive.

I posed the supplied rigs in Blender, smoothed their surfaces for close-ups and rendered the painted textures unlit. The warm rim, tears and snow are finishing layers. The original models are unchanged.

Each cover has its own Blender arrangement. I used the built-in image tool for the three paintovers and the snow accents. Small background costume and fur details are painterly interpretations. Wide and tall are enlarged from 1672 × 941 and 941 × 1672. Square is reduced from 1254 × 1254. Each uses its complete painting.

Run `python3 make.py` in the faces folder with the local Blender bridge available. The script rebuilds the renders, layouts, portraits, masks, sheet and JPEGs offline. It reuses the selected paintings in paint/ without rerunning the image model. The inputs and prompts are recorded in paint/prompts.json.
