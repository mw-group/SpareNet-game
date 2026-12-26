// Stand-ins for the real models: fixed answers that are shaped like real ones and cost made-up amounts.
// The whole path from a sentence to a built game can be tried with them without spending anything.
// Used by gen/test.ts and by the worker when GEN_MODELS=fake.

import type { Models } from './models.ts';
import { png } from './png.ts';

const FENCE = '`'.repeat(3);

/** A plain PNG of one colour with a darker border. */
export const flatPng = (width: number, height: number, rgba: [number, number, number, number]): Uint8Array => png(width, height, (x, y) => {
  const edge = x < 4 || y < 4 || x >= width - 4 || y >= height - 4;
  return [edge ? rgba[0] >> 1 : rgba[0], edge ? rgba[1] >> 1 : rgba[1], edge ? rgba[2] >> 1 : rgba[2], rgba[3]];
});

const plan = (orientation: string) => ({
  title: { en: 'Star Catcher (test)', ja: 'ほしあつめ（テスト）', zh: '接星星（测试）' },
  blurb: { en: 'Move the basket and catch the falling stars.', ja: 'かごを動かして星をつかまえよう。', zh: '移动篮子，接住落下的星星。' },
  category: 'arcade', orientation, design: orientation === 'portrait' ? { width: 540, height: 960 } : { width: 960, height: 540 }, modules: [],
  loop: 'Slide the basket under falling stars.', end: 'Three stars missed.', score: 'Stars caught.', difficulty: 'Stars fall faster over time.',
  actions: [{ name: 'move', kind: 'stick', does: 'moves the basket' }], scenes: [{ name: 'play', controls: 'all', what: 'the game' }],
  entities: [{ name: 'basket', role: 'player', behaviour: 'follows the stick' }], tuning: [{ name: 'fall', value: 220, unit: 'px/s', why: 'readable' }],
  texts: [{ key: 'score', en: 'Score', ja: 'スコア', zh: '得分' }], notes: '',
});
/** What the design asks to be made: pictures only when a picture service is connected. */
const needs = (pictures: boolean) => ({
  look: { palette: [{ hex: '#1b2540', role: 'background' }, { hex: '#ffd24a', role: 'reward' }], view: 'side' },
  pictures: pictures ? [
    { class: 'game', name: 'basket', for: 'the player', width: 120, height: 80, transparent: true },
    { class: 'game', name: 'star', for: 'the reward', width: 48, height: 48, transparent: true },
    { class: 'ui', name: 'heart', for: 'one life in the corner', width: 40, height: 40, transparent: true },
    { class: 'fx', name: 'spark', for: 'particles when a star is caught', width: 32, height: 32, transparent: true },
  ] : [],
  shapes: [{ for: 'background', how: 'one dark blue rectangle' }],
  sounds: [{ name: 'catch', for: 'a star lands in the basket', seconds: 0.3, prompt: 'A small bright reward, heard every second or two.' }],
  music: null,
});
const STYLE = 'Soft clay figures, flat light.';
const art = {
  style: STYLE,
  images: [['basket', 'A woven basket.'], ['star', 'A five-point star.'], ['heart', 'A small heart icon.'], ['spark', 'A soft round glow.']]
    .map(([name, what]) => ({ name, prompt: `${what} ${STYLE} Only this object, no people, no scenery, no text.` })),
  notes: '',
};
const sound = { sounds: [{ name: 'catch', tones: [{ wave: 'triangle', from: 660, to: 990, seconds: 0.18, release: 0.1, volume: 0.5 }, { wave: 'noise', from: 6000, seconds: 0.04, volume: 0.15 }] }], music: null };

const words = {
  manual: {
    en: { goal: 'Catch as many stars as you can before three are missed.', steps: ['Slide the basket under a falling star.', 'Every star caught is a point.', 'Stars fall faster over time.'], controls: [{ input: 'A / D or the arrow keys, left stick, drag on a phone', does: 'Move the basket' }], tips: ['Stay near the middle.'] },
    ja: { goal: '星を3つ落とす前に、できるだけ多くつかまえましょう。', steps: ['落ちてくる星の下にかごを動かします。', '星を1つつかまえると1点です。', '時間がたつと星は速くなります。'], controls: [{ input: 'A / D または矢印キー、左スティック、スマホではドラッグ', does: 'かごを動かす' }], tips: ['まんなかの近くにいましょう。'] },
    zh: { goal: '在漏掉三颗星星之前，尽量多接。', steps: ['把篮子移到落下的星星下面。', '每接到一颗得一分。', '时间越久，星星落得越快。'], controls: [{ input: 'A / D 或方向键，左摇杆，手机上拖动', does: '移动篮子' }], tips: ['尽量待在中间。'] },
  },
  about: { en: 'A small game about catching falling stars with a basket (test).', ja: 'かごで落ちてくる星をつかまえる小さなゲームです（テスト）。', zh: '用篮子接住落下的星星的小游戏（测试）。' },
};

/** The smallest game the engine accepts: one scene with a title. `api` is the import path the request named. */
const program = (api: string, label: string) => `main.ts
${FENCE}ts
import { defineGame, type Ctx } from '${api}/core';

// ${label}
export default defineGame({
  screen: { width: 540, height: 960, orientation: 'portrait', fill: true },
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
  /** Pictures whose request this says yes to cannot be drawn. */
  noPicture?: (prompt: string) => boolean;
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
        : /Changing/.test(title) ? 'editor' : /Picture check/.test(title) ? 'picture-check' : /Review/.test(title) ? 'reviewer' : /Self-check/.test(title) ? 'self-check' : /Step 5/.test(title) ? 'writer' : 'unknown';
      const round = rounds.get(step) ?? 0;
      rounds.set(step, round + 1);
      calls.push({ step, model: req.model });
      // A turn can carry a picture beside its words: only the words are looked at.
      const said = (c: unknown): string => (typeof c === 'string' ? c : (Array.isArray(c) ? c : []).map((p) => (p && typeof p === 'object' && typeof (p as { text?: unknown }).text === 'string' ? (p as { text: string }).text : '')).join('\n'));
      const first = said(req.turns[0].content), last = said(req.turns[req.turns.length - 1].content);
      const api = first.match(/from '([^']+)\/(?:core|\.\.\.)'/)?.[1] ?? '../../engine/api';
      const staged = o.answer?.(step, round, last);
      const text = staged ?? (
        step === 'planner' ? JSON.stringify({ ...plan(/orientation "(\w+)"/.exec(first)?.[1] ?? 'portrait'), ...needs(!/No picture service/.test(first)) })
        : step === 'art' ? JSON.stringify(art)
        : step === 'sound' ? JSON.stringify(sound)
        : step === 'programmer' ? program(api, 'made by the stand-in model')
        : step === 'editor' ? JSON.stringify({ summary: { en: 'Changed as asked (test).', ja: '変更しました（テスト）。', zh: '已按要求修改（测试）。' },
            files: [{ path: 'main.ts', content: program(api, 'changed: ' + (/request\n([^\n]*)/.exec(first)?.[1] ?? '')).split('\n').slice(2, -1).join('\n') }], assets_needed: [], changed: true })
        : step === 'reviewer' ? JSON.stringify({ verdict: 'pass', findings: [], note: { en: '', ja: '', zh: '' } })
        : step === 'writer' ? JSON.stringify(words)
        : step === 'picture-check' ? JSON.stringify({ ok: true, faults: [], fix: '' })
        : JSON.stringify({ result: 'stuck', faults: [], summary: 'stand-in model' }));
      return { text, raw: [{ type: 'text', text }], model: req.model, costMicro: o.textMicro ?? 10_000 };
    },
    ...(o.pictures === false ? {} : {
      async image(req) {
        calls.push({ step: 'image', model: req.model });
        if (o.noPicture?.(req.prompt)) throw new Error('the picture service gave nothing');
        return { png: flatPng(64, 64, req.prompt.includes('star') ? [255, 210, 74, 255] : [200, 140, 80, 255]), costMicro: o.imageMicro ?? 40_000 };
      },
    }),
  };
}
