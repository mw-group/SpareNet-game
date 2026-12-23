// Stand-ins for the real models: fixed answers that are shaped like real ones and cost made-up amounts.
// The whole path from a sentence to a built game can be tried with them without spending anything.
// Used by gen/test.ts and by the worker when GEN_MODELS=fake.

import { deflateSync } from 'node:zlib';
import type { Models } from './models.ts';

const FENCE = '`'.repeat(3);

/** A plain PNG of one colour with a darker border. */
export function flatPng(width: number, height: number, rgba: [number, number, number, number]): Uint8Array {
  const row = 1 + width * 4, raw = Buffer.alloc(row * height);
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    const edge = x < 4 || y < 4 || x >= width - 4 || y >= height - 4, at = y * row + 1 + x * 4;
    for (let c = 0; c < 3; c++) raw[at + c] = edge ? rgba[c] >> 1 : rgba[c];
    raw[at + 3] = rgba[3];
  }
  const table = Array.from({ length: 256 }, (_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c >>> 0; });
  const crc = (b: Buffer) => { let c = 0xffffffff; for (const v of b) c = table[(c ^ v) & 0xff] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
  const chunk = (type: string, data: Buffer) => {
    const head = Buffer.alloc(8), body = Buffer.concat([Buffer.from(type, 'latin1'), data]), tail = Buffer.alloc(4);
    head.writeUInt32BE(data.length, 0); head.write(type, 4, 'latin1'); tail.writeUInt32BE(crc(body), 0);
    return Buffer.concat([head.subarray(0, 4), body, tail]);
  };
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(width, 0); ihdr.writeUInt32BE(height, 4); ihdr[8] = 8; ihdr[9] = 6;
  return new Uint8Array(Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ihdr), chunk('IDAT', deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]));
}

const plan = (orientation: string) => ({
  title: { en: 'Star Catcher (test)', ja: 'ほしあつめ（テスト）', zh: '接星星（测试）' },
  blurb: { en: 'Move the basket and catch the falling stars.', ja: 'かごを動かして星をつかまえよう。', zh: '移动篮子，接住落下的星星。' },
  category: 'arcade', orientation, design: orientation === 'portrait' ? { width: 540, height: 960 } : { width: 960, height: 540 }, modules: [],
  loop: 'Slide the basket under falling stars.', end: 'Three stars missed.', score: 'Stars caught.', difficulty: 'Stars fall faster over time.',
  actions: [{ name: 'move', kind: 'stick', does: 'moves the basket' }], scenes: [{ name: 'play', controls: 'all', what: 'the game' }],
  entities: [{ name: 'basket', role: 'player', behaviour: 'follows the stick' }], tuning: [{ name: 'fall', value: 220, unit: 'px/s', why: 'readable' }],
  texts: [{ key: 'score', en: 'Score', ja: 'スコア', zh: '得分' }], notes: '',
});
const art = (pictures: boolean) => ({
  style: 'Soft clay figures, flat light.', palette: [{ hex: '#1b2540', role: 'background' }, { hex: '#ffd24a', role: 'reward' }], view: 'side',
  images: pictures ? [
    { name: 'basket', file: 'img/basket.png', for: 'the player', width: 120, height: 80, transparent: true, frames: 1, prompt: 'A woven basket. Soft clay figures, flat light. Only this object, no people, no scenery, no text.' },
    { name: 'star', file: 'img/star.png', for: 'the reward', width: 48, height: 48, transparent: true, frames: 1, prompt: 'A five-point star. Soft clay figures, flat light. Only this object, no people, no scenery, no text.' },
  ] : [],
  shapes: [{ for: 'background', how: 'one dark blue rectangle' }],
  sounds: [{ name: 'catch', file: 'sfx/catch.wav', for: 'a star lands in the basket', seconds: 0.3, prompt: 'A small bright reward, heard every second or two.' }],
  music: null, notes: '',
});
const sound = { sounds: [{ name: 'catch', tones: [{ wave: 'triangle', from: 660, to: 990, seconds: 0.18, release: 0.1, volume: 0.5 }, { wave: 'noise', from: 6000, seconds: 0.04, volume: 0.15 }] }], music: null };

/** The smallest game the engine accepts: one scene with a title. `api` is the import path the request named. */
const program = (api: string, label: string) => `main.ts
${FENCE}ts
import { defineGame, type Ctx } from '${api}/core';

// ${label}
export default defineGame({
  screen: { width: 540, height: 960, orientation: 'portrait' },
  assets: { sounds: { catch: 'sfx/catch.wav' } },
  actions: {},
  start: 'play',
  scenes: {
    play: {
      enter(ctx: Ctx) {
        ctx.ui.text({ anchor: 'center', text: 'Star Catcher (test)', size: 40 });
      },
    },
  },
});
${FENCE}`;

export interface FakeOptions {
  /** Answers by step, to stage a fault: return text for this call, or nothing to give the usual answer. */
  answer?: (step: string, round: number, user: string) => string | undefined;
  /** Cost of every text call and of every picture, in millionths of a dollar. */
  textMicro?: number;
  imageMicro?: number;
  pictures?: boolean;
}

export function fakeModels(o: FakeOptions = {}): Models & { calls: { step: string; model: string }[] } {
  const calls: { step: string; model: string }[] = [];
  const rounds = new Map<string, number>();
  return {
    calls,
    async text(req) {
      // The step is told apart by the title line of its system prompt, as a real model would see it.
      const title = req.system.split('\n')[0];
      const step = /planner/.test(title) ? 'planner' : /Step 2b/.test(title) ? 'sound' : /Step 2/.test(title) ? 'art' : /Step 3/.test(title) ? 'programmer'
        : /Changing/.test(title) ? 'editor' : /Review/.test(title) ? 'reviewer' : /Self-check/.test(title) ? 'self-check' : 'unknown';
      const round = rounds.get(step) ?? 0;
      rounds.set(step, round + 1);
      calls.push({ step, model: req.model });
      const first = req.turns[0].content as string, last = req.turns[req.turns.length - 1].content as string;
      const api = first.match(/from '([^']+)\/(?:core|\.\.\.)'/)?.[1] ?? '../../engine/api';
      const staged = o.answer?.(step, round, last);
      const text = staged ?? (
        step === 'planner' ? JSON.stringify(plan(/orientation "(\w+)"/.exec(first)?.[1] ?? 'portrait'))
        : step === 'art' ? JSON.stringify(art(!/No picture service/.test(first)))
        : step === 'sound' ? JSON.stringify(sound)
        : step === 'programmer' ? program(api, 'made by the stand-in model')
        : step === 'editor' ? JSON.stringify({ summary: { en: 'Changed as asked (test).', ja: '変更しました（テスト）。', zh: '已按要求修改（测试）。' },
            files: [{ path: 'main.ts', content: program(api, 'changed: ' + (/request\n([^\n]*)/.exec(first)?.[1] ?? '')).split('\n').slice(2, -1).join('\n') }], assets_needed: [], changed: true })
        : step === 'reviewer' ? JSON.stringify({ verdict: 'pass', findings: [], note: { en: '', ja: '', zh: '' } })
        : JSON.stringify({ result: 'stuck', faults: [], summary: 'stand-in model' }));
      return { text, raw: [{ type: 'text', text }], model: req.model, costMicro: o.textMicro ?? 10_000 };
    },
    ...(o.pictures === false ? {} : {
      async image(req) {
        calls.push({ step: 'image', model: req.model });
        return { png: flatPng(64, 64, req.prompt.includes('star') ? [255, 210, 74, 255] : [200, 140, 80, 255]), costMicro: o.imageMicro ?? 40_000 };
      },
    }),
  };
}
