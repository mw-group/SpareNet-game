// For the scripts beside this file: lets Node read the game's own files, and hands the tracks and the numbers over from
// content/, as the platform does in the game.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, ctx, next) => next(/^\.\/[a-z]+$/.test(name) ? name + '.ts' : name, ctx) });
const { learn } = await import('./tracks.ts');
learn.numbers((await import('./content/numbers.ts')).default);
for (const plan of (await import('./content/tracks.ts')).default) learn.track(plan);
