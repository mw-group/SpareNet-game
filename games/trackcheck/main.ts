// Check game for a song with a clock (ctx.audio.track). The song is 3 seconds long: 0.3 s of silence,
// then a click every half second. With `trim` its zero lies at the first click, so its length reads 2.7 s.
// Every frame the song's time is written down; the test page compares it with the wall clock.

import { defineGame, type Track } from '../../engine/api/core';

// The game code knows no browser types, so the console and the page's notebook are reached through the global object.
const page = globalThis as { console?: { log(line: string): void }; __times?: number[] };
const say = (what: string, data: unknown): void => page.console?.log('[check] ' + what + ' ' + JSON.stringify(data));
let song: Track | null = null;
let told = '';

export default defineGame({
  screen: { width: 640, height: 360, orientation: 'landscape' },
  assets: { music: { song: 'sfx/song.wav' } },
  actions: { again: { kind: 'button', label: 'Again', keys: ['KeyR'] } },
  start: 'play',
  scenes: {
    play: {
      controls: 'none',
      enter(ctx) {
        page.__times = [];
        song = ctx.audio.track('song', { trim: true, volume: 0.5 });
        say('asked', { state: song.state, time: song.time, length: song.length });
        say('unknown name', { state: ctx.audio.track('nothing').state });
      },
      update(ctx) {
        if (!song) return;
        // Asked once more, for a song that did not arrive the first time.
        if (ctx.input.pressed('again')) { song = ctx.audio.track('song', { trim: true, volume: 0.5 }); told = ''; say('asked again', { state: song.state }); }
        page.__times?.push(song.time);
        if (song.state !== told) { told = song.state; say('state', { state: told, time: Math.round(song.time * 1000) / 1000, length: Math.round(song.length * 1000) / 1000 }); }
      },
    },
  },
});
