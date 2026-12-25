// The pages around the garden: title, uncle's letter, the list of twenty-four, the plan, the end and the walks by one's own rule.
import type { Ctx } from '../../../engine/api/core';
import { clear, CREAM, INK } from './art';
import { Sheet, Stage } from './kit';
import { LAND, Me, standing } from './places';
import { P, PLACES, route, THINGS, WAYS, type Size } from './rules';
import { hear } from './sounds';
import { anew, keep, kept, seeds, started, type Kept } from './store';
import { HIGH, PLACE, say, SIZE, THING, W } from './words';

const maker = (ctx: Ctx, music: string): { s: Stage; L: number; k: Kept; t: (key: string, ...v: (string | number)[]) => string } => { const s = new Stage(ctx), L = s.lang; ctx.platform.mayLeave(true); ctx.audio.music(music, { volume: 0.36, fade: 1.2 }); return { s: s, L: L, k: kept(ctx), t: (key, ...v) => say(W[key], L, ...v) }; };

export function titleScene(ctx: Ctx): void {
  const { s, k, t } = maker(ctx, 'title'), on = started(ctx) && k.letter; clear(ctx, 'title'); s.pic('title', 0, 0, 0); s.print(-290, 196, t('title'), s.lang === 0 ? 88 : 128, INK, 6, s.lang === 0 ? 580 : 640, '#fbf8df'); s.plate('chip', -290, 66, 640, 96, 5); s.text(-290, 66, t('intro'), 28, CREAM, 6, { width: 600, max: 2 });
  s.button(-290, -60, 430, 112, t(on ? 'on' : 'start'), 6, 'start', () => ctx.goto(!k.letter ? 'letter' : k.ended ? 'end' : 'place'), { look: 'primary', size: 44, first: true }); if (on) { s.plate('chip', -290, -156, 420, 54, 5); s.print(-290, -156, t('found', k.got.length), 27, CREAM, 6, 400); }
}

export function letterScene(ctx: Ctx): void {
  const { s, k, t } = maker(ctx, 'title'); clear(ctx, 'title'); s.pic('title', 0, 0, 0); s.box(0, 0, 2400, 1500, '#eef0cd', 1).alpha = 0.72; let n = 0, part = new Sheet(); const outer = s.sheet; const draw = (): void => { part.kill(); s.sheet = part = new Sheet(); s.plate('card', 0, 60, 1060, 430, 5); s.pic('uncle', -380, 60, 6, 1.15); s.text(130, 70, t('letter' + (n + 1)), 38, INK, 6, { width: 700, max: 6 }); s.button(0, -256, 330, 104, n < 1 ? '' : t('start'), 6, 'go', () => { hear(ctx, 'tap', { volume: 0.4 }); if (n < 1) { n++; draw(); } else { k.letter = true; keep(ctx, k); ctx.goto('place'); } }, { look: 'primary', first: true, size: 38, icon: n < 1 ? 'i-go' : undefined }); void s.fade(part.actors.slice(), 0.25); s.sheet = outer; }; draw();
}

// ───────── The list ─────────

export function listScene(ctx: Ctx): void {
  const { s, L, k, t } = maker(ctx, 'garden'); clear(ctx, 'b-yard-2'); s.pic('b-yard-2', 0, 0, 0); s.plate('veil', 0, 0, 2400, 1500, 1).alpha = 0.8; const open = THINGS.map((_t, i) => i).filter((i) => !k.got.includes(i)); let page = open.length ? Math.floor(open[0] / 6) : 0, part = new Sheet(); const outer = s.sheet;
  const more = (i: number): void => { let told = false, inner = new Sheet(); s.open((close) => {
    const base = s.sheet, v = s.box(0, 0, 2400, 1500, '#eef0cd', 50); v.alpha = 0.97; s.plate('card', 0, 60, 980, 420, 51); s.pic('t' + i, -350, 90, 52, 1.7); s.print(130, 205, THING[i][0][L], 46, INK, 52, 640); s.text(130, 100, THING[i][1][L], 32, INK, 52, { width: 640, max: 4 });
    const foot = (): void => { inner.kill(); s.sheet = inner = new Sheet(); base.add(ctx.world.spawn({ x: 0, y: 0 })); if (k.got.includes(i)) s.pic('i-tick', 130, -80, 52, 1.2); else if (told) { const at = THINGS[i]; s.plate('pick', 130, -72, 640, 100, 52); s.pic('i-map', -140, -72, 53, 0.9); s.print(160, -72, t('where', PLACE[PLACES[at.at]][L], SIZE[at.size][L]), 32, INK, 53, 520); } else s.button(130, -72, 400, 92, t('think'), 52, 'think', () => { told = true; foot(); }, { look: 'dew', size: 32 }); base.actors.push(...inner.actors); s.sheet = base; };
    foot(); s.button(0, -256, 300, 96, t('close'), 52, 'close', close, { first: true, back: true, size: 34, look: 'primary' });
  }); };
  const draw = (): void => { part.kill(); s.sheet = part = new Sheet(); s.print(-330, 306, t('found', k.got.length), 40, INK, 5, 500); s.pic('i-seed', 40, 304, 5, 0.8); s.print(150, 304, t('seedn', seeds(k)), 28, INK, 5, 170); s.button(500, 304, 220, 72, t('close'), 5, 'close', () => ctx.goto('place'), { back: true, size: 30 });
    for (let q = 0; q < 6; q++) { const i = page * 6 + q, x = q % 2 ? 311 : -311, y = 178 - Math.floor(q / 2) * 160, got = k.got.includes(i), face = s.plate(got ? 'pick' : 'card', x, y, 606, 148, 5), pic = s.pic('t' + i, x - 242, y, 6, 0.86); pic.alpha = got ? 1 : 0.85; s.text(x - 176, y + 44, THING[i][0][L], 28, INK, 6, { width: 380, align: 'left' }); s.text(x - 176, y + 24, THING[i][1][L], 25, '#48624a', 6, { width: 456, align: 'left', top: true, max: 3 }); if (got) s.pic('i-tick', x + 262, y + 44, 6, 0.7); s.press([face], 606, 148, 'line' + i, () => more(i)); }
    for (let q = 0; q < 4; q++) { const x = (q - 1.5) * 150, here = q === page; if (here) { s.plate('pick', x, -300, 120, 70, 5); s.print(x, -300, String(q + 1), 32, INK, 6, 80); } else s.button(x, -300, 120, 70, String(q + 1), 5, 'page' + (q + 1), () => { page = q; draw(); }, { size: 32 }); } s.sheet = outer; };
  draw(); ctx.world.spawn({ x: 0, y: 0, update: () => { if (ctx.input.pressed('list') && s.depth === 0) ctx.goto('place'); } });
}

// ───────── The plan ─────────

const AT: Record<(typeof PLACES)[number], [number, number]> = {
  spring: [-505, 236], clock: [-505, 172], attic: [-505, 108], porch: [-505, 0], crack: [-505, -80], hearth: [-505, -148], key: [-505, -216], eaves: [-295, 236], hollow: [-295, 172], cat: [-295, 108], pear: [-295, 40], foot: [-295, -52], stone: [-295, -128], bed: [-205, -216], gap: [-88, -52], green: [18, 40], beam: [18, 172], shelf: [18, 108], ants: [118, -26], store: [118, -90],
  pool: [262, -140], pipe: [118, -156], lantern: [452, -80], top: [452, 0], leaf: [330, 60], lotus: [330, 130], shed: [20, -260], hive: [230, -260], comb: [440, -260],
};
export function planScene(ctx: Ctx): void {
  const { s, L, k, t } = maker(ctx, 'garden'), z = k.s.size; clear(ctx, 'plan'); s.pic('plan', 0, 0, 0); const line = (a: number, b: number): void => { const [x, y] = AT[PLACES[a]], [u, v] = AT[PLACES[b]], d = Math.hypot(u - x, v - y), l = s.box((x + u) / 2, (y + v) / 2, d, 6, '#5f7a45', 1, 3); l.angle = (Math.atan2(v - y, u - x) * 180) / Math.PI; }; for (const w of WAYS) if (k.been.includes(w.from) && k.been.includes(w.to) && (w.from < w.to || w.jump)) line(w.from, w.to);
  let tip = new Sheet(); const tell = (text: string): void => { const before = s.sheet; tip.kill(); s.sheet = tip = new Sheet(); s.plate('chip', -130, 304, 800, 60, 20); s.print(-130, 304, text, 28, CREAM, 21, 770); s.sheet = before; }; tell(t('planhint')); s.button(500, 304, 220, 72, t('close'), 20, 'close', () => ctx.goto('place'), { back: true, size: 30, first: true });
  PLACES.forEach((n, i) => { if (!k.been.includes(i)) return; const [x, y] = AT[n], here = i === k.s.at, face = s.plate(here ? 'pick' : 'card', x, y, 176, 54, 5), word = s.print(x, y, PLACE[n][L], 26, INK, 6, 166); if (here) { const m = new Me(s, z as Size, 8, 0.42 / [1.12, 0.92, 0.78, 0.66][z]); m.x = x; m.foot = y + 22; m.pose('stand'); }
    s.press([face, word], 176, 60, 'go' + n, () => { if (here) { tell(t('herenow')); return; } const r = route(k.s, (q) => q.at === i, true); if (!r) { hear(ctx, 'nope', { volume: 0.4 }); tell(t('noway')); return; } k.trip = r.map((q) => WAYS.indexOf(q.way!)); keep(ctx, k); ctx.goto('trip'); }); });
  s.sheet.add(ctx.world.spawn({ x: 0, y: 0, update: () => { if (ctx.input.pressed('plan')) ctx.goto('place'); } }));
}

// ───────── The end ─────────

export function endScene(ctx: Ctx): void {
  const { s, k, t } = maker(ctx, 'end'); if (k.got.length < THINGS.length && !k.ends[0]) { ctx.goto('place'); return; } clear(ctx, 'b-yard-0', 'g-wood-0', 'porch@1.25'); s.pic('b-yard-0', 0, 0, 0); standing(s, 'porch@1.25', -180, -200, 2); s.pic('g-wood-0', 0, LAND, 3); s.pic('uncle', -250, -76, 4, 0.95); const me = new Me(s, 0, 5, 0.86); me.x = -40; me.foot = -205; me.pose('sit'); s.pic('t2', -120, -170, 6, 0.8); for (let i = 0; i < 4; i++) standing(s, 'flower', 330 + i * 86, -208, 4, 0.7 + (i % 2) * 0.15).y += 40;
  const kept1 = !k.ended && (k.mode === 0 || k.mode === 1 || k.cats === 0), mode = k.mode; if (!k.ended) { k.ended = true; k.ends[0] = true; if (kept1) k.ends[mode] = true; keep(ctx, k); ctx.platform.event('game_end', { mode: mode }); }
  let n = mode && kept1 ? -1 : k.shown.includes('end') ? 3 : 0, part = new Sheet(); const outer = s.sheet;
  const draw = (): void => { part.kill(); s.sheet = part = new Sheet(); if (n < 3) { s.plate('card', 0, 220, 1120, 170, 20); s.text(0, 220, n < 0 ? t('chdone') : t('end' + (n + 1)), 34, INK, 21, { width: 1040, max: 3 }); s.button(400, -290, 280, 96, '', 20, 'go', () => { n = n < 0 ? 3 : n + 1; if (n === 3 && !k.shown.includes('end')) { k.shown.push('end'); keep(ctx, k); } draw(); }, { look: 'primary', first: true, icon: 'i-go' }); }
    else { s.plate('card', 0, 214, 1120, 200, 20); s.print(0, 272, t('again'), 34, INK, 21, 1000); for (const m of [1, 2]) { const x = m === 1 ? -275 : 275, b = s.button(x, 184, 520, 104, '', 21, 'mode' + m, () => { anew(k, m); keep(ctx, k); ctx.goto('place'); }, { look: k.ends[m] ? 'primary' : undefined }); b.push(s.pic(k.ends[m] ? 'i-tick' : m === 1 ? 'i-umb' : 'i-cat', x - 214, 186, 22, 0.95), s.text(x + 30, 186, t('ch' + m), 28, INK, 22, { width: 400, max: 2 }).actor); } s.button(400, -290, 320, 96, t('leave'), 20, 'leave', () => ctx.goto('title'), { size: 32, first: true, back: true }); } s.sheet = outer; };
  draw(); void P; void HIGH;
}
