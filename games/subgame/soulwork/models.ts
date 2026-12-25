// Which bodies come from files. A sort that is not here is still made of blocks (puppet.ts, boxfoe.ts).
// The files are joined by art/join.mjs: one body with all its clips. They are fetched when the play begins, not with the title.

/** Files under assets/models. */
export const MODELS: Record<string, string> = {};
export const LATER = Object.keys(MODELS);
/** Sort of a body: its file, its height in it is 1.8, and which meshes of it can be shown and hidden; as { hero: { model: 'hero', parts: ['sword', 'shield'] } }. */
export const FIGURES: Record<string, { model: string; parts: string[] }> = {};
