// The name of the game being built. tools/build.mjs writes the real name into the copy of this file
// inside the build project, so that saves and control layouts of different games never mix.

export const GAME_ID = 'dev';
/** The sets of content this game keeps on the platform (its content/ folder). Written by the build as well. */
export const CONTENT_SETS: string[] = [];
