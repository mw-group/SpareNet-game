// Check game for letting sounds go again (ctx.release with names of assets.sounds and assets.music).
// Six long sounds and one piece of music are loaded, some are played, all are released and fetched again.
// At each line that begins with "mem" the game waits, so that the test page can measure the memory in use.
// The sound files are not kept in the repository: `python3 games/soundfree/make-sounds.py` writes them.

import { defineGame } from '../../engine/api/core';

// The game code knows no browser types, so the console is reached through the global object.
const say = (what: string, data: unknown = {}): void => (globalThis as { console?: { log(line: string): void } }).console?.log('[check] ' + what + ' ' + JSON.stringify(data));
const SOUNDS = ['s1', 's2', 's3', 's4', 's5', 's6'];

export default defineGame({
  screen: { width: 640, height: 360, orientation: 'landscape' },
  assets: {
    sounds: Object.fromEntries(SOUNDS.map((s) => [s, `sfx/${s}.wav`])),
    music: { m1: 'sfx/m1.wav' },
  },
  actions: {},
  start: 'main',
  scenes: {
    main: {
      controls: 'none',
      async enter(ctx) {
        const threw = (fn: () => void): boolean => { try { fn(); return false; } catch { return true; } };
        say('mem start');
        await ctx.time.wait(3);
        await ctx.load([...SOUNDS, 'm1']);
        say('mem loaded');
        await ctx.time.wait(3);

        const hum = ctx.audio.loop('s1', { volume: 0.1 });
        const song = ctx.audio.track('s2', { volume: 0.1 });
        ctx.audio.music('m1', { volume: 0.1 });
        await ctx.time.wait(2);
        say('playing', { loop: hum.playing, song: song.state });
        say('mem playing');
        await ctx.time.wait(3);
        say('release while heard', { loop: threw(() => ctx.release(['s1'])), song: threw(() => ctx.release(['s2'])), music: threw(() => ctx.release(['m1'])) });
        say('still playing', { loop: hum.playing, song: song.state });

        hum.stop(); song.stop(); ctx.audio.music('');
        await ctx.time.wait(0.5);
        say('release when silent', { threw: threw(() => ctx.release([...SOUNDS, 'm1'])) });
        say('mem released');
        await ctx.time.wait(3);
        ctx.audio.play('s3');
        say('play after release made no fault');

        await ctx.load(['s1', 's3']);
        const again = ctx.audio.loop('s1', { volume: 0.1 });
        const later = ctx.audio.track('s4', { volume: 0.1 });
        ctx.audio.music('m1', { volume: 0.1 });
        ctx.audio.play('s3', { volume: 0.1 });
        await ctx.time.wait(2);
        say('back again', { loop: again.playing, songFetchedByItself: later.state });
        say('mem back');
        await ctx.time.wait(3);
        again.stop(); later.stop(); ctx.audio.music('');
        await ctx.time.wait(0.5);
        ctx.release([...SOUNDS, 'm1']);
        say('mem released again');
        await ctx.time.wait(3);
        say('done');
      },
    },
  },
});
