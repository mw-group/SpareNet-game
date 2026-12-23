// Bramblepost, the look: every picture and model, colours, the style of buttons and panels.

export const IMAGES: Record<string, string> = { grain: "grain.png", waves: "waves.png", shadow: "shadow.png", map: "map.png" };
export const MODELS: Record<string, string> = {};
const names = "hero odila tobit pim hanne runa ansgar maren thornling stump kite horn oak pine birch old bush fern reed wheat cabbage tuft flower-a flower-b flower-c snag rock-a rock-b rock-c house-a house-b house-c station mill sails tower light wall-long wall-low wall-end pillar stub plinth hall hall-roof menhir well cart stall fence hut crate hay letterbox sign bridge pier chest chest-open bell bell-cup heart bloom door-hall gate bird wing far-oak far-pine far-birch far-snag";
for (const n of names.split(" ")) MODELS[n] = n + ".glb";
for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) for (const l of "ab") MODELS[`land-${i}${j}${l}`] = `land-${i}${j}${l}.glb`;
