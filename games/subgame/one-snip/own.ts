// Blank paper and a street of one's own: every scissors, free folds, and a curve drawn by hand.
// Here the holes are not cells but a field of 96 x 96 points, so that a curve stays a curve.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Blades } from './blades';
import { CREAM, forget, INK, picture } from './art';
import { easeOut, Stage } from './kit';
import { Paper, region, sheetPicture, type Look } from './paper';
import { L, lookOf, snowfall } from './play';
import { shadows } from './rules';
import { hear } from './sounds';
import { say, W } from './words';

const F = 96, STEP = F / 12;
type Field = Uint8Array;
interface Saved { bits: string; look: Look }
const all = (ctx: Ctx): Record<string, Saved> => ctx.save.get<Record<string, Saved>>('own', {});
const pack = (f: Field): string => { let s = ''; for (let i = 0; i < f.length; i += 6) { let v = 0; for (let k = 0; k < 6; k++) if (f[i + k]) v |= 1 << k; s += String.fromCharCode(48 + v); } return s; };
const unpack = (s: string): Field => { const f = new Uint8Array(F * F); for (let i = 0; i < s.length; i++) { const v = s.charCodeAt(i) - 48; for (let k = 0; k < 6; k++) if (v & (1 << k)) f[i * 6 + k] = 1; } return f; };
/** Smooth between the points, so that no steps are seen along a curve. */
const inField = (f: Field) => (x: number, y: number): boolean => {
  const u = Math.max(0, Math.min(F - 1.001, x * STEP - 0.5)), v = Math.max(0, Math.min(F - 1.001, y * STEP - 0.5)), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, k = j * F + i;
  return (f[k] * (1 - a) + f[k + 1] * a) * (1 - b) + (f[k + F] * (1 - a) + f[k + F + 1] * a) * b > 0.5;
};
/** The twin of a point of the field, as in rules.ts for cells. */
function mirrored(folds: string, c: number): number[] {
  let list = [c];
  for (let i = folds.length - 1; i >= 0; i--) { const f = folds[i]; list = list.flatMap((q) => { const x = q % F, y = Math.floor(q / F); return [q, f === 'V' ? y * F + F - 1 - x : f === 'H' ? (F - 1 - y) * F + x : f === 'D' ? x * F + y : (F - 1 - x) * F + F - 1 - y]; }); }
  return list;
}

export function ownScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string): string => say(W[key], s.lang), have = all(ctx);
  for (const n of ['title', 'street', 'table']) forget(ctx, n);
  s.pic('night', 0, 0, L.back);
  snowfall(s, 16, L.back + 1);
  const bar: Actor[] = [], from = s.sheet.actors.length;
  s.button(-586, 312, 76, 72, '', L.tool, 'back', () => ctx.goto('street'), { icon: 'back', back: true });
  s.plate('dim', 0, 312, 960, 62, L.tool);
  s.text(0, 312, t('ownText'), 27, CREAM, L.text, { width: 930, max: 1 });
  if (Object.keys(have).length) s.button(586, 312, 76, 72, '', L.tool, 'photo', () => void keepPicture(), { icon: 'photo' });
  bar.push(...s.sheet.actors.slice(from));
  for (let i = 0; i < 12; i++) {
    const x = (i % 6 - 2.5) * 200, y = i < 6 ? 126 : -128, w = have[i];
    if (w) { s.pic('halo', x, y, L.back + 2, 1.15); }
    const pane = s.pic(w ? 'paneLit' : 'paneDark', x, y, L.table, 1.62), parts = [pane];
    if (w) parts.push(s.sheet.add(ctx.world.spawn({ x: x, y: y, image: sheetPicture(ctx, 'own' + i, 152, inField(unpack(w.bits)), w.look, true), layer: L.table + 1 })));
    s.press(parts, 182, 182, 'own-' + i, () => ctx.goto('blank', { slot: i }), { first: i === 0 });
  }
  const keepPicture = async (): Promise<void> => { for (const a of bar) a.visible = false; await ctx.platform.photo({ rect: { x: -640, y: -250, width: 1280, height: 500 }, name: 'one-snip' }); for (const a of bar) if (a.alive) a.visible = true; };
}

export function blankScene(ctx: Ctx, data: unknown): void {
  const s = new Stage(ctx), t = (key: string): string => say(W[key], s.lang), { slot } = data as { slot: number }, look = lookOf(ctx);
  for (const n of ['title', 'street', 'night', 'frame']) forget(ctx, n);
  let field: Field = new Uint8Array(F * F), begun = false, curve = false, busy = false, past: { field: Field; folds: string; begun: boolean }[] = [], line: [number, number][] = [], trail: Actor[] = [];
  s.steer = true;
  s.pic('table', 0, 0, L.back);
  const paper = new Paper(s, 0, 6, look, inField(field), L.paper), blades = new Blades(s, paper, 1, L.paper + 1.5);
  paper.allowed = () => !begun;
  paper.changed = () => blades.renew();

  // ───────── Left: all the scissors ─────────

  let kinds: Actor[] = [];
  const drawKinds = (): void => {
    for (const a of kinds) a.kill();
    const from = s.sheet.actors.length;
    for (let k = 0; k < 8; k++) {
      const x = -478 + (k % 2 ? 76 : -76), y = 296 - Math.floor(k / 2) * 108, on = k < 6 ? !curve && blades.tool === k : k === 6 && curve;
      if (k === 7) break;
      const face = s.plate(on ? 'toolOn' : 'tool', k === 6 ? -478 : x, y, k === 6 ? 294 : 142, 100, L.tool);
      if (k < 6) s.pic('kind' + k, x, y, L.text, 0.95); else { s.pic('curve', -556, y, L.text, 1.2); s.print(-446, y, t('curve'), 32, on ? INK : CREAM, L.text, 170); }
      s.press([face], k === 6 ? 294 : 142, 100, k < 6 ? 'kind-' + k : 'curve', () => { curve = k === 6; if (k < 6) blades.take(k); blades.shown = !curve; blades.set(); drawKinds(); });
    }
    kinds = s.sheet.actors.slice(from);
  };
  s.plate('say', -478, -206, 322, 268, L.tool);
  s.text(-478, -206, t('ownCut'), 25, INK, L.text, { width: 290, max: 8 });

  // ───────── Right ─────────

  const RX = 485;
  s.button(RX - 98, 312, 84, 76, '', L.tool, 'back', () => ctx.goto('own'), { icon: 'back', back: true });
  s.button(RX, 312, 84, 76, '', L.tool, 'undo', () => back(), { icon: 'undo', quiet: true });
  s.button(RX + 98, 312, 84, 76, '', L.tool, 'fresh', () => { if (busy || paper.busy) return; past.push(state()); load({ field: new Uint8Array(F * F), folds: '', begun: false }); hear(ctx, 'page'); }, { icon: 'bin', quiet: true });
  s.button(RX - 72, 204, 136, 76, t('turn'), L.tool, 'turn', () => blades.turn(false), { icon: 'turn', size: 25, stack: true });
  s.button(RX + 72, 204, 136, 76, t('flip'), L.tool, 'flip', () => blades.turn(true), { icon: 'flip', size: 25, stack: true });
  s.button(RX, 92, 280, 108, t('snip'), L.tool, 'snip', () => void cut(blockBits()), { look: 'primary', size: 46, quiet: true });
  s.button(RX, -22, 280, 78, t('open'), L.tool, 'open', () => void openUp(), { look: 'lamp', size: 28, quiet: true });
  s.button(RX, -254, 280, 100, t('hang'), L.tool, 'hang', () => void hang(), { size: 40, quiet: true });

  // ───────── Doing ─────────

  const state = (): { field: Field; folds: string; begun: boolean } => ({ field: field.slice(), folds: paper.folds, begun: begun });
  const load = (v: { field: Field; folds: string; begun: boolean }): void => { field = v.field; begun = v.begun; paper.folds = v.folds; paper.cut = inField(field); paper.refresh(); blades.renew(); };
  const back = (): void => { if (busy || paper.busy) return; const v = past.pop(); if (v) { hear(ctx, 'page', { volume: 0.5 }); load(v); } else hear(ctx, 'nope', { volume: 0.3 }); };
  const openUp = async (): Promise<void> => { if (busy || paper.busy || !paper.folds) return; if (begun) past.push(state()); await paper.open(); };
  const blockBits = (): number[] => {
    const out: number[] = [];
    for (const c of blades.cells() ?? []) for (const q of shadows(paper.folds, c)) for (let j = 0; j < STEP; j++) for (let i = 0; i < STEP; i++) out.push((Math.floor(q / 12) * STEP + j) * F + q % 12 * STEP + i);
    return out;
  };
  const cut = async (bits: number[]): Promise<void> => {
    if (busy || paper.busy || s.depth || !bits.some((c) => !field[c])) return;
    busy = true;
    past.push(state()); if (past.length > 40) past.shift();
    const tip = blades.pic, x = tip.x, y = tip.y;
    if (!curve) await s.run(0.16, (k) => { tip.x = x - 34 * easeOut(k); tip.y = y + 34 * easeOut(k); });
    hear(ctx, 'snip', { rate: 1.12 - paper.folds.length * 0.13 }); hear(ctx, 'scrap', { volume: 0.4 });
    begun = true;
    for (const c of bits) field[c] = 1;
    paper.cut = inField(field); paper.refresh();
    s.fx.burst('dust', curve ? 0 : x, curve ? 0 : y);
    busy = false; blades.renew();
  };
  /** What lies inside the drawn line falls out. */
  const cutCurve = (): void => {
    const p = line, inside = region(paper.folds), bits: number[] = [];
    if (p.length < 4) return;
    for (let j = 0; j < F; j++) for (let i = 0; i < F; i++) {
      const x = (i + 0.5) / STEP, y = (j + 0.5) / STEP;
      if (!inside(x, y)) continue;
      let odd = false;
      for (let a = 0, b = p.length - 1; a < p.length; b = a++) if (p[a][1] > y !== p[b][1] > y && x < (p[b][0] - p[a][0]) * (y - p[a][1]) / (p[b][1] - p[a][1]) + p[a][0]) odd = !odd;
      if (odd) bits.push(...mirrored(paper.folds, j * F + i));
    }
    void cut(bits);
  };
  const hang = async (): Promise<void> => {
    if (busy || paper.busy) return;
    while (paper.folds) await paper.open();
    const have = all(ctx); have[slot] = { bits: pack(field), look: look }; ctx.save.set('own', have);
    ctx.platform.event('level_end', { level: 'own', clear: true });
    hear(ctx, 'hang'); hear(ctx, 'lamp', { volume: 0.7 });
    ctx.goto('own');
  };

  s.sheet.add(ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => {
    const { input } = ctx, p = input.pointer, was = paper.busy, before = begun ? state() : null;
    if (paper.hand(!busy && !line.length && s.calm <= 0)) { if (!was && paper.busy && before) past.push(before); blades.hide(); blades.drop(); return; }
    if (busy || paper.busy) return;
    if (curve) {
      const [u, v] = paper.cellsAt(p.x, p.y);
      if (p.pressed && blades.inZone(p.x, p.y)) line = [[u, v]];
      else if (p.down && line.length) { const q = line[line.length - 1]; if (Math.hypot(u - q[0], v - q[1]) * paper.view.k > 7) { line.push([u, v]); trail.push(s.box(p.x, p.y, 7, 7, '#ffffff', L.paper + 2, 3.5)); } }
      else if (line.length) { cutCurve(); line = []; for (const a of trail) a.kill(); trail = []; }
    } else if (blades.step(dt)) void cut(blockBits());
    if (!curve && (input.pressed('use') || input.pressed('try'))) void cut(blockBits());
    if (input.pressed('open')) void openUp();
    if (input.pressed('undo')) back();
    if (input.pressed('fold') && paper.grips.length) { const g = paper.grips.find((q) => !q.opens); if (g) void paper.bend(g.fold); }
    if (input.pressed('nextKind')) { curve = false; blades.shown = true; blades.take((blades.tool + 1) % 6); drawKinds(); }
  } }));
  picture(ctx, 'scissorsShut');
  drawKinds();
  const old = all(ctx)[slot];
  if (old) { field = unpack(old.bits); begun = true; paper.cut = inField(field); }
  paper.refresh(); blades.near(6, 6); blades.renew();
}
