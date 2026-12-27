// The languages the game shows itself in; a reader of any other reads English. All words, pictures and letters of Chinese stay in the sources.
// Only a pack to be played on this machine puts Chinese in with another last line (art-tool/build/p10/first.sh does it with DEBUG=1, as with probe.ts).

import type { Lang } from './words';

export const LANGS: readonly Lang[] = ['en', 'ja'];
