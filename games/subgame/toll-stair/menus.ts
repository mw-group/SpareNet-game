// The top of the stairs (title, steps, seals) and the end of a trip.

import type { Actor, Ctx } from '../../../engine/api/core';
import { C } from './art';
import { L, num, Scene } from './common';
import { setOut, type End } from './play';
import { IDS, skill, STEPS, type Kind } from './rules';
import { hear } from './sounds';
import { easeBack, Heap } from './stage';
import { NAMES } from './words';

const kinds: Kind[] = ['hit', 'guard', 'mend', 'less', 'slow'];

export function title(ctx: Ctx): void {
  const s = new Scene(ctx, 'top'), { art, kept } = s, been = kept.trips > 0 || !!kept.trip;
  s.pic(art.get('hall'), 0, 0, L.back);
  const board = s.plate('card', 0, 470, 640, 270, L.hud); board.angle = -1.2;
  s.sign(0, 520, s.word('title'), s.lang === 'en' ? 74 : s.lang === 'ja' ? 70 : 108, C.red, L.hud + 1); s.text(0, 408, s.word('sub'), 28, C.ink, L.hud + 1);
  const go = (up: boolean): void => { if (!kept.trip || kept.trip.up !== up) { kept.trip = setOut(s, up); s.save(); } hear(ctx, 'step', { volume: 0.5 }); ctx.goto('stairs'); };
  const waits = kept.trip, up = !!waits?.up;
  if (!been) { s.button({ x: 0, y: -440, w: 460, h: 128, label: s.word('down'), kind: 'main', color: C.paper, size: 46, layer: L.hud, tag: 'down', go: () => go(false) }); s.lead('down'); s.warm(['wall-0', 'foe-sill', 'door', ...IDS.slice(0, 10)]); return; }
  // The steps that have been laid, and what the next one costs.
  const shop = new Heap(), full = (): boolean => kept.steps >= 8;
  const show = (): void => {
    shop.clear(); shop.add(s.plate('note', 0, -212, 640, 324, L.hud));
    for (let i = 0; i < 8; i++) shop.add(s.pic(art.get(i < kept.steps ? 'step' : 'step-none'), -222 + (i % 4) * 148, -96 - (i >> 2) * 46, L.hud + 1, { width: 136, height: 40 }));
    const cost = STEPS[kept.steps], has = kept.bells;
    shop.add(s.pic(art.get('bell'), -262, -208, L.hud + 1, { width: 54, height: 54 })); shop.add(s.sign(-226, -209, String(has), 40, C.ink, L.hud + 1, { align: 'left' }));
    shop.add(s.text(80, -208, s.wrapped(full() ? s.word('stepsFull') : s.word('stepGives') + (kept.steps < 5 ? (s.lang === 'en' ? ', ' : '、') + s.word('stepTwo') : ''), 24, 400), 24, C.ink, L.hud + 1));
    if (!full()) shop.add(s.button({ x: 0, y: -306, w: 560, h: 92, label: has >= cost ? `${s.word('lay')}  −${cost}` : s.word('poor', cost - has), kind: has >= cost ? 'main' : 'button', color: has >= cost ? C.paper : C.ink, size: 34, off: has < cost, layer: L.hud + 1, tag: 'lay', go: () => {
      if (kept.bells < STEPS[kept.steps]) return; kept.bells -= STEPS[kept.steps]; kept.steps++; s.save(); hear(ctx, 'lay', { volume: 0.7 }); show();
      const news = IDS.filter((id) => skill(id).from === kept.steps); if (news.length) learn(news); if (ctx.input.device !== 'touch') s.lead('down');
    } })); else shop.add(s.button({ x: 0, y: -306, w: 560, h: 92, label: s.word(waits?.up ? 'upOn' : 'up'), size: 36, layer: L.hud + 1, tag: 'up', off: !!waits && !waits.up, go: () => go(true) }));
  };
  const learn = (ids: typeof IDS): void => { const h = new Heap(); h.add(s.plate('warm', 0, 100, 600, 250, L.talk)); h.add(s.text(0, 180, s.word('learned', ids.map((id) => s.line(NAMES[id])).join(s.lang === 'en' ? ', ' : '、')), 27, C.ink, L.talk + 1)); ids.forEach((id, i) => { const p = h.add(s.pic(art.get(id), (i - (ids.length - 1) / 2) * 200, 74, L.talk + 1)); void s.run(0.4, (k) => { p.scaleX = p.scaleY = easeBack(k); }); }); void s.wait(4).then(() => h.clear()); };
  show();
  s.button({ x: -92, y: -470, w: 456, h: 128, label: s.word(waits && !up ? 'on' : 'down'), kind: 'main', color: C.paper, size: 42, off: up, layer: L.hud, tag: 'down', go: () => go(false) });
  s.button({ x: 236, y: -470, w: 170, h: 128, label: `${kept.seals.length}/20`, note: s.word('seals'), size: 38, layer: L.hud, tag: 'seals', go: () => ctx.goto('seals') });
  s.lead(up ? 'up' : 'down'); s.warm(['wall-0', 'foe-sill', 'foe-ring', 'door', ...IDS]);
}

export function seals(ctx: Ctx): void {
  const s = new Scene(ctx, 'top'), { art, kept } = s; s.pic(art.get('wall-4'), 0, 0, L.back); s.box(0, 0, 1700, 1700, C.ink, L.back + 1).alpha = 0.55;
  s.plate('card', 0, 20, 690, 1130, L.back + 2);
  s.button({ x: -300, y: 590, w: 80, h: 72, icon: art.get('left'), iconSize: 38, layer: L.hud, tag: 'back', go: () => ctx.goto('title') }); s.sign(0, 526, `${s.word('seals')}  ${kept.seals.length}/20`, 44, C.ink, L.hud);
  s.text(0, 470, s.wrapped(s.word('sealsHint'), 25, 620), 25, C.ink, L.hud);
  IDS.forEach((id, i) => { const x = -256 + i % 5 * 128, y = 376 - Math.floor(i / 5) * 160, got = kept.seals.includes(id), known = skill(id).from <= kept.steps; s.pic(art.get(got ? 'mark' : 'spot'), x, y, L.hud, { width: 116, height: 116 }); if (known) { const p = s.pic(art.get(id), x, y, L.hud + 1, { width: got ? 64 : 58, height: got ? 64 : 58 }); if (!got) p.alpha = 0.5; const name = s.line(NAMES[id]); s.text(x, y - 74, name, 22, got ? C.red : C.ink, L.hud + 1); } });
  s.text(0, -290, s.word('found'), 28, C.ink, L.hud); kinds.forEach((k, i) => { const x = -256 + i * 128, got = kept.finds.includes(k); s.pic(art.get(got ? 'find-' + k : 'spot'), x, -376, L.hud, { width: got ? 118 : 84, height: got ? 118 : 84 }); });
  s.text(0, -484, kept.steps < 8 ? s.wrapped(s.word('upShut'), 24, 620) : `${s.word('up')}: ${kept.ups}   ${s.word('clean', kept.clean)}`, 24, C.ink, L.hud);
  s.button({ x: 0, y: -592, w: 300, h: 80, label: s.word('back'), size: 30, layer: L.hud, tag: 'close', go: () => ctx.goto('title') }); s.onBack = () => ctx.goto('title'); s.lead('close');
}

/** The trip once more: every door with what was left there. */
export function end(ctx: Ctx, data?: unknown): void {
  const e = data as End, s = new Scene(ctx, 'top'), { art, kept } = s;
  s.pic(art.get('hall'), 0, 0, L.back); s.box(0, 0, 1700, 1700, C.ink, L.back + 1).alpha = 0.5;
  const n = e.up ? 10 - e.floors : e.floors, text = e.done ? s.word(e.up ? 'top' : 'bottom') : e.up ? s.word('upHalf', n) : e.floors ? s.word('half', e.floors) : s.word('halfNone');
  s.plate('card', 0, 500, 660, 220, L.hud); s.text(0, 500, s.wrapped(text, 40, 590), s.lang === 'en' ? 36 : 40, e.done ? C.red : C.ink, L.hud + 1);
  // Ten landings going down from the left to the right, as they were walked.
  const at = (i: number): [number, number] => [-268 + i * 60, 262 - i * 50], all: Actor[] = [];
  for (let i = 0; i < 10; i++) { const [x, y] = at(i), been = i < e.floors || i === e.floors && !e.done; const st = s.pic(art.get(been ? 'step' : 'step-none'), x, y, L.hud, { width: 118, height: 38 }); all.push(st); }
  e.left.forEach((v) => { const [x, y] = at(v.floor), p = s.plate('note', x, y + 58, 76, 76, L.hud + 1), q = s.pic(art.get(v.id), x, y + 58, L.hud + 2, { width: 60, height: 60 }); for (const a of [p, q]) { a.alpha = 0; void s.run(0.25, (k) => { a.alpha = k; a.y = y + 58 + 30 * (1 - k); }, 0.3 + v.floor * 0.12); } });
  const stop = Math.min(9, e.floors), [lx, ly] = at(stop); if (!e.up && e.cards.length) { const top = e.cards.slice(0, 1); top.forEach((c) => { if (e.done) { s.plate('warm', lx, ly + 66, 94, 94, L.hud + 2); s.pic(art.get(c.id), lx, ly + 66, L.hud + 3, { width: 74, height: 74 }); } }); }
  if (e.left.length) s.tag(-150, -260, s.word('leftHere'), 25);
  s.pic(art.get('bell'), 120, 210, L.hud + 1, { width: 72, height: 72 }); const count = s.sign(166, 208, '+000', 58, C.paper, L.hud + 1, { align: 'left', line: C.ink, width: 10 }); let was = -1;
  void s.run(0.9, (k) => { const v = Math.round(e.gain * k); if (v !== was) { was = v; count.setText('+' + num(v)); if (v % 6 === 0 && v) hear(ctx, 'bell', { volume: 0.3 }); } }, 0.8).then(() => hear(ctx, e.done ? 'found' : 'bell', { volume: 0.6 }));
  if (e.seal) { const id = e.seal, m = s.pic(art.get('mark'), 240, -110, L.hud + 4), p = s.pic(art.get(id), 240, -110, L.hud + 5, { width: 92, height: 92 }); s.tag(150, -200, s.word('sealGot', s.line(NAMES[id])), 26, L.hud + 4); void s.run(0.4, (k) => { m.scaleX = m.scaleY = 1.7 + 1.2 * (1 - k); m.alpha = p.alpha = k; }, 1.4); }
  void s.wait(0.6).then(() => {
    s.button({ x: 0, y: -390, w: 560, h: 124, label: s.word(e.up ? 'up' : 'down'), kind: 'main', color: C.paper, size: 46, layer: L.hud + 6, tag: 'again', go: () => { kept.trip = setOut(s, e.up); s.save(); hear(ctx, 'step', { volume: 0.5 }); ctx.goto('stairs'); } });
    const can = kept.steps < 8 && kept.bells >= STEPS[kept.steps]; s.button({ x: 0, y: -520, w: 560, h: 104, label: can ? s.word('lay') : s.word('home'), kind: can ? 'warm' : 'button', size: 36, layer: L.hud + 6, tag: 'home', go: () => ctx.goto('title') }); s.lead(can ? 'home' : 'again');
  });
  s.onBack = () => ctx.goto('title');
}
