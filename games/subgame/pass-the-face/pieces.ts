// Pass the Face On: a villager's sheet with old faces and the player's pencil, and the pages that explain.
import type { Actor } from '../../../engine/api/core';
import { BLUE, CREAM, GREEN, GREY, INK, RED } from './art';
import { FaceView, person, rings, told } from './face';
import { FAINT, L, Panel, type Stage } from './kit';
import { keeps, store, type Progress } from './progress';
import { PARTS, SNOWMAN, VILLAGERS, type Face, type Say } from './rules';
import { hear } from './sounds';
import { PART, PEOPLE, STAMP, WAY } from './words';

/** Who speaks: a villager, or a friend from the party by the stamp (from 100 on). */
export const idOf = (who: number): string => who >= 100 ? 'f' + (who - 100) : VILLAGERS[who].id;
export const nameOf = (s: Stage, who: number): string => s.pick(who >= 100 ? STAMP[who - 100] : PEOPLE[VILLAGERS[who].id].name);
export function portrait(s: Stage, who: number, x: number, y: number, k: number, layer: number): Actor[] { return who >= 100 ? [s.pic('stamp-' + (who - 100), x, y, layer, k * 3.4)] : person(s, who, x, y, k, layer).actors; }
export interface Open { who: number; line?: string; say?: Say; own?: Face; hat?: Face; tea?: number; pour?: () => void; copy?: () => void; done?: () => void }
export function villager(s: Stage, p: Progress, o: Open): void {
  const id = idOf(o.who), q = new Panel(s, 696, 1330, nameOf(s, o.who)), on = L.panel + 1; let page = 0, bits: Actor[] = []; hear(s.ctx, 'page'); s.first = 'close';
  const lines = o.who < 100 ? PEOPLE[id].lines : [], line = o.line ?? (lines.length ? s.pick(lines[(p.old[id]?.length ?? 0) % lines.length]) : ''), extra = !o.say ? '' : o.say.via >= 0 ? s.say('heard').replace('#', nameOf(s, o.say.who)) : o.say.side ? s.say('sideOf') : o.say.who === SNOWMAN ? s.say('sun') : '';
  if (o.say) {
    const left = told(s, o.say, -168, 392, 0.68, on + 2, o.hat); q.add(s.sheet(-168, 390, 316, 334, on, '#f3dcae'), ...left.actors);
    if (p.up[0] > 1 && o.own) { const v = new FaceView(s, 168, 392, 0.68, on + 2, o.own); q.add(s.sheet(168, 390, 316, 334, on, '#dfe3c4'), ...v.actors, ...rings(s, v, o.say.face, on + 3, o.say.dark), s.text(168, 240, s.say('mine'), 26, FAINT, on + 3)); } else q.add(...portrait(s, o.who, 168, 392, 0.6, on + 2));
  } else q.add(...portrait(s, o.who, 0, 392, 0.7, on + 2));
  const w = extra ? extra + (line ? '  ' + line : '') : line; if (w) q.text(0, 186, s.fold(w, 29, 630), 29, 'center', extra ? BLUE : INK);
  if (o.copy) q.button(o.tea ? -168 : 0, 104, 320, 82, s.say('copy'), 'brown', 'copy', () => { o.copy?.(); shut(); });
  if (o.tea) q.button(168, 104, 320, 82, s.say('tea'), 'mustard', 'tea', () => { o.pour?.(); shut(); }, 'i-tea');
  const draw = (): void => {
    for (const a of bits) a.kill(); bits = []; const l = (p.old[id] ?? []).slice(0, keeps(p)), two = p.up[0] > 2 && l.length > 1, n = two ? l.length - 1 : l.length; page = Math.max(0, Math.min(page, n - 1));
    bits.push(s.text(0, 36, s.say(l.length ? 'old' : 'noOld'), 26, FAINT, on)); if (!l.length) { q.add(...bits); return; }
    const show = (i: number, x: number, k: number): void => { const d = k * 268, a = new FaceView(s, x - d, -88, k, on + 2, l[i].said, { dark: l[i].dark }), b = new FaceView(s, x + d, -88, k, on + 2, l[i].real), g = Math.round(470 * k); bits.push(s.sheet(x - d, -88, g, g, on, '#f3dcae'), s.sheet(x + d, -88, g, g, on, '#dfe3c4'), ...a.actors, ...b.actors, s.pic('arrow', x, -88, on + 3, k * 1.5)); if (p.up[0] > 0) bits.push(...rings(s, b, l[i].said, on + 3, l[i].dark)); };
    if (two) { show(page, -166, 0.295); show(page + 1, 166, 0.295); } else show(page, 0, 0.42);
    if (n > 1) for (const e of [-1, 1]) if (page + e >= 0 && page + e < n) bits.push(...s.button(e * (two ? 306 : 292), two ? 28 : -88, 72, two ? 60 : 100, '', 'green', on + 3, e < 0 ? 'older0' : 'older', () => { page += e; draw(); }, e < 0 ? 'i-back' : 'i-next'));
    q.add(...bits);
  };
  draw(); const m = (p.marks[id] ??= new Array<number>(PARTS).fill(0)); q.text(0, -214, s.say('marks'), 26, 'center', FAINT);
  for (let i = 0; i < PARTS; i++) {
    const x = (i % 4 - 1.5) * 163, y = i < 4 ? -286 : -396; let t: Actor | null = null; const b = s.sheet(x, y, 154, 98, on, CREAM), put = (): void => { t?.kill(); t = s.text(x, y - 21, m[i] === 1 ? '+ ' + s.pick(WAY[i][0]) : m[i] === 2 ? '− ' + s.pick(WAY[i][1]) : m[i] === 3 ? s.say('unseen') : '·', 27, [GREY, RED, BLUE, GREEN][m[i]], on + 1); q.add(t); b.setImage(s.art.sheet(154, 98, m[i] ? '#fff6df' : '#ecd4a4')); }; put();
    q.add(s.text(x, y + 22, s.pick(PART[i]), 27, INK, on + 1), ...s.tappable([b], 'mark' + i, 154, 98, () => { m[i] = (m[i] + 1) % 4; hear(s.ctx, 'tick'); put(); store(s.ctx, p); }));
  }
  const shut = (): void => { q.close(); o.done?.(); }; q.button(0, -540, 380, 104, s.say('close'), 'red', 'close', shut);
}
export function showHelp(s: Stage, done: () => void): void {
  let page = 0; const last = 4; hear(s.ctx, 'page');
  const open = (): void => {
    const q = new Panel(s, 660, 1000, s.say('help')), on = L.panel + 1, y = 130; q.add(s.sheet(0, y, 590, 420, on, '#eccb92')); const real: Face = [1, 3, 1, 1, 1, 3, 1, 5], said: Face = [2, 3, 0, 1, 2, 3, 4, 5];
    if (page === 0) { q.add(s.pic('umb-0', 0, y - 90, on + 1, 1), ...person(s, 0, -170, y + 40, 0.5, on + 1).actors, ...person(s, 1, 170, y + 40, 0.5, on + 1).actors); }
    if (page === 1 || page === 2) { const a = new FaceView(s, -150, y, 0.6, on + 1, said), b = new FaceView(s, 150, y, 0.6, on + 1, real); q.add(...a.actors, ...b.actors, s.pic('arrow', 0, y, on + 2, 1)); const all = rings(s, b, said, on + 3); all.forEach((r, i) => { if ((page === 1) !== (i % 2 === 0)) r.kill(); else q.add(r); }); }
    if (page === 3) { q.add(...new FaceView(s, -60, y, 0.8, on + 1, real).actors, s.pic('umb-3', 190, y - 60, on + 2, 1), s.pic('heart', 180, y + 120, on + 2, 1)); }
    if (page === 4) [0, 1, 2].forEach((i) => q.add(...new FaceView(s, (i - 1) * 190, y + 20, 0.42, on + 1, [[1, 3, 3, 1, 3, 1, 1, 3], [1, 4, 4, 3, 2, 2, 1, 3], [2, 4, 4, 4, 1, 0, 3, 0]][i]).actors, s.pic('stamp-' + i, (i - 1) * 190, y - 140, on + 2, 0.7)));
    q.text(0, -196, s.fold(s.say('help' + (page + 1)), 31, 570), 31); q.text(0, -318, `${page + 1} / ${last + 1}`, 28, 'center', FAINT);
    q.button(-155, -410, 280, 96, page ? s.say('back') : s.say('ok'), 'brown', 'prev', () => { q.close(); if (page) { page--; open(); } else done(); });
    q.button(155, -410, 280, 96, page < last ? '' : s.say('ok'), 'red', page < last ? 'next' : 'ok', () => { q.close(); if (page < last) { page++; open(); } else done(); }, page < last ? 'i-next' : undefined);
  };
  s.first = 'next'; open();
}
