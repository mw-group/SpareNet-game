// The pages around the road: title, the mountain with its twelve villages, the choice of a road, what the villages make, and the way home.
import type { Actor, Ctx } from '../../../engine/api/core';
import { clear, CREAM, GOLD, INK, SPOTS } from './art';
import { Sheet, Stage } from './kit';
import { GROUND, Helper, village } from './play';
import { STRETCHES } from './rules';
import { hear } from './sounds';
import { begin, CLOTH, gifts, keep, kept, LINING, litAll, litIn, PRETTY, PRICE, started, type Kept } from './store';
import { CORD, GLAZE, POTTER, ROADS, say, VILLAGE, W } from './words';

const maker = (ctx: Ctx, music: string | null): { s: Stage; L: number; k: Kept; t: (key: string, ...v: (string | number)[]) => string } => { const s = new Stage(ctx), L = s.lang; ctx.platform.mayLeave(true); ctx.audio.music(music, { volume: 0.4, fade: 1.2 }); return { s: s, L: L, k: kept(ctx), t: (key, ...v) => say(W[key], L, ...v) }; };

export function titleScene(ctx: Ctx): void {
  const { s, k, t } = maker(ctx, 'title'); clear(ctx, 'title'); s.pic('title', 0, 0, 0); const me = new Helper(s, k, 330, -250, 1.12, 5), on = started(ctx); let c = 0;
  const spark = [0, 1, 2, 3].map(() => { const p = s.pic('spark', 0, 0, 6, 0.8); p.alpha = 0; return p; }); ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => { c += dt; me.set(2, 0.8 + 0.08 * Math.sin(c * 1.3)); spark.forEach((p, i) => { const q = (c * 0.28 + i * 0.25) % 1; p.x = me.fire.x + (i - 1.5) * 16 + Math.sin(q * 5 + i) * 12; p.y = me.fire.y + q * 190; p.alpha = Math.sin(q * Math.PI) * 0.9; }); } });
  s.print(-290, 190, t('title'), s.lang === 0 ? 108 : 132, INK, 6, 660, '#dfe6e8'); s.plate('chip', -290, 62, 660, 96, 5); s.text(-290, 62, t('intro'), 28, CREAM, 6, { width: 620, max: 2 }); const away = !!k.walk;
  s.button(-290, -62, 430, 112, t(on && (k.far || away) ? 'on' : 'start'), 6, 'start', () => ctx.goto(!on ? 'potter' : away ? 'road' : 'map'), { look: 'primary', size: 44, first: true }); if (on && k.far) { s.plate('chip', -290, -152, 420, 52, 5); s.print(-290, -152, t('lit', litAll(k)), 26, CREAM, 6, 400); }
}

/** The potter gives the pot away: three sentences, one press. */
export function potterScene(ctx: Ctx): void {
  const { s, L, k, t } = maker(ctx, null); clear(ctx, 'title'); s.pic('title', 0, 0, 0); s.pic('dusk', 0, 0, 1).alpha = 0.25; s.pic('house2', -430, -90, 2, 1.7); s.pic('window', -355, -134, 2.1, 1.7); const me = new Helper(s, k, 130, -262, 1.1, 5); ctx.world.spawn({ x: 0, y: 0, update: () => me.set(2, 0.75) });
  let n = 0, part = new Sheet(); const outer = s.sheet; const draw = (): void => { part.kill(); s.sheet = part = new Sheet(); s.plate('card', 0, 210, 980, 190, 20); s.pic('potter', -380, 224, 21, 0.86); s.text(110, 210, POTTER[n][L], 34, INK, 21, { width: 700, max: 3 }); s.button(430, -280, 330, 100, n < 2 ? '' : t('start'), 20, 'go', () => { if (n < 2) { n++; hear(ctx, 'page', { volume: 0.4 }); draw(); } else { begin(k, 0, 0); keep(ctx, k); ctx.goto('road'); } }, { look: 'primary', first: true, size: 38, icon: n < 2 ? 'i-go' : undefined }); s.sheet = outer; }; draw();
  const all = s.box(0, 0, 1280, 720, '#ffffff', 0.5); all.alpha = 0.01;
}

// ───────── The mountain ─────────

export function mapScene(ctx: Ctx): void {
  const { s, L, k, t } = maker(ctx, 'map'); if (!started(ctx) || (!k.far && !k.walk && !k.fails[0])) { ctx.goto('potter'); return; } clear(ctx, 'map'); s.pic('map', 0, 0, 0); let part = new Sheet(); const outer = s.sheet, next = Math.min(11, k.far);
  const draw = (): void => {
    part.kill(); s.sheet = part = new Sheet(); s.button(-576, 306, 92, 78, '', 20, 'back', () => ctx.goto('title'), { icon: 'i-back', back: true }); s.plate('chip', -330, 306, 380, 66, 20); s.print(-330, 306, t('lit', litAll(k)), 27, CREAM, 21, 360);
    const g = gifts(k), can = (k.lining < LINING || k.cloth < CLOTH) && g >= PRICE; s.button(420, 306, 400, 82, t('thanks', g), 20, 'shop', shop, { icon: 'i-gift', size: 28, look: can ? 'primary' : undefined });
    SPOTS.forEach(([x, y], i) => {
      const open = i <= k.far, b = s.pic('spot0', x, y, 5, 1.05); if (!open) { b.alpha = 0.4; return; } const n = litIn(k, i); for (let q = 0; q < n; q++) s.pic('spotlamp', x - 34 + q * 14, y - 12 - (q % 2) * 8, 6, 0.75); if (n === 6) s.pic('spotlamp', x + 4, y + 34, 6, 1.5);
      const here = i === next && k.far < 12, up = y < 180; if (here) s.pic('flag', x + 6, y + 58, 7, 1.15); s.plate('chip', x, y - 50, L === 0 ? 170 : 128, 38, 6); s.print(x, y - 50, VILLAGE[i][L], 25, here ? GOLD : CREAM, 7, 164); void up; const hit = s.box(x, y - 10, 140, 120, '#ffffff', 4.9); hit.alpha = 0.01; s.press([hit], 146, 118, 'spot' + i, () => roads(i), { first: here });
    });
    if (k.walk) s.button(0, -318, 420, 76, t('on'), 20, 'go', () => ctx.goto('road'), { look: 'primary', first: true, size: 36 }); else if (k.far < 12) s.button(0, -318, 520, 76, VILLAGE[next][L], 20, 'go', () => roads(next), { look: 'primary', first: true, size: 38, icon: 'i-go' }); else s.button(0, -318, 420, 76, t('down'), 20, 'go', () => ctx.goto('down'), { look: 'primary', first: true, size: 36 }); s.sheet = outer;
  };
  const roads = (st: number): void => {
    hear(ctx, 'page', { volume: 0.4 }); s.open((close) => {
      s.box(0, 0, 1720, 1000, '#16202a', 50).alpha = 0.6; const list = STRETCHES[st].roads, two = list.length > 1; s.plate('card', 0, 0, 1210, two ? 660 : 440, 51); const top = two ? 280 : 170; s.print(30, top, t(two ? 'choose' : 'single', VILLAGE[st][L]), 40, INK, 52, 760); s.button(-548, top, 84, 74, '', 52, 'close', close, { icon: 'i-back', back: true }); s.text(30, top - 48, t('need', STRETCHES[st].need) + (st < k.far ? `　${litIn(k, st)}/6` : ''), 26, '#4f626e', 52, { width: 900, max: 1 });
      list.forEach((_r, way) => {
        const y = two ? 82 - way * 246 : -30, r = list[way], cw = Math.min(82, 640 / r.length), x0 = -250 - (r.length * cw) / 2 + 20; s.plate('card', 0, y, 1150, 208, 52); s.print(-250, y + 76, ROADS[st][way][L] + ' · ' + t('miles', r.length), 30, INK, 53, 560);
        r.forEach((m, i) => { const x = x0 + (i + 0.5) * cw, h = 10 + (m.cold - 4) * 6.4; s.box(x, y - 24, cw - 6, 118, i % 2 ? '#d3dfe4' : '#dde7ea', 52.4, 6); s.box(x - cw * 0.28, y - 78 + h / 2, 13, h, m.cold > 11 ? '#4d8fb3' : m.cold > 7 ? '#79aec9' : '#a3c5d4', 52.6, 4); if (m.rain) s.pic('i-rain', x + 9, y + 8, 53, 0.78); if (m.wind) s.pic('i-wind', x + 9, y + 8, 53, 0.78); if (m.find >= 0) s.pic('fuel' + m.find, x + 6, y - 50, 53.1, 0.58); });
        const early = two && way === 0; if (early) { s.pic('fuel0', 246, y + 70, 53, 0.7); s.text(424, y + 66, t('early'), 24, '#4f626e', 53, { width: 300, max: 2 }); } s.button(410, y - 30, 320, 92, t('take'), 53, 'way' + way, () => { begin(k, st, way); keep(ctx, k); ctx.goto('road'); }, { look: 'primary', size: 34, first: way === 0, icon: 'i-go' });
      });
    });
  };
  const shop = (): void => {
    hear(ctx, 'page', { volume: 0.4 }); s.open((close) => {
      s.box(0, 0, 1720, 1000, '#16202a', 50).alpha = 0.6; s.plate('card', 0, 0, 1210, 660, 51); s.print(0, 280, t('tradeHead'), 40, INK, 52, 700); const mid = s.sheet; let in2 = new Sheet(); s.button(-548, 280, 84, 74, '', 52, 'close', close, { icon: 'i-back', back: true });
      const show = (): void => {
        const before = s.sheet, at = s.where(); in2.kill(); s.sheet = in2 = new Sheet(); const g = gifts(k); s.pic('i-gift', 460, 280, 52, 0.95); s.print(530, 280, String(g), 38, INK, 52, 90);
        ([['lining', k.lining, LINING], ['cloth', k.cloth, CLOTH]] as [string, number, number][]).forEach(([key, n, max], i) => {
          const x = -295 + i * 590, done = n >= max; s.plate('card', x, 100, 560, 250, 52); s.pic('i-' + key, x - 220, 176, 53, 1.15); s.print(x + 30, 188, t(key), 32, INK, 53, 380); s.text(x + 30, 138, t(key + 'Text'), 25, '#4f626e', 53, { width: 400, max: 2 }); for (let q = 0; q < max; q++) s.box(x - 200 + q * 40, 62, 30, 30, q < n ? '#ef7d33' : '#c3d0d6', 53, 6);
          if (done) { s.pic('i-tick', x + 120, 40, 53, 1); s.print(x + 190, 40, t('done'), 26, INK, 53, 160); } else s.button(x + 130, 36, 270, 84, `${t('trade')}  ${PRICE}`, 53, 'buy-' + key, () => { if (gifts(k) < PRICE) { hear(ctx, 'nope', { volume: 0.4 }); return; } k.spent += PRICE; if (key === 'lining') k.lining++; else k.cloth++; keep(ctx, k); hear(ctx, 'gift', { volume: 0.7 }); show(); }, { look: g >= PRICE ? 'primary' : 'dull', icon: 'i-gift', first: i === 0 });
        });
        s.print(0, -56, t('glaze'), 28, INK, 52, 600); for (let i = 0; i < 8; i++) { const c = i > 3, n = i % 4, own = (c ? k.cords : k.glazes).includes(n), on = (c ? k.cord : k.glaze) === n, x = -508 + i * 145, p = s.plate(on ? 'pick' : own ? 'card' : 'off', x, -190, 134, 208, 52), a = s.pic(c ? `pot${k.glaze}${n}` : `pot${n}${k.cord}`, x, -156, 53, 1); s.print(x, -228, (c ? CORD : GLAZE)[n][L], 24, INK, 53, 126); if (!own) { s.pic('i-gift', x - 20, -266, 53, 0.5); s.print(x + 16, -266, String(PRETTY), 25, g >= PRETTY ? INK : '#8a5a4a', 53, 40); } else if (on) s.pic('i-tick', x, -266, 53, 0.55); s.press([p, a], 134, 208, 'pretty' + i, () => { const l = c ? k.cords : k.glazes; if (!own) { if (gifts(k) < PRETTY) { hear(ctx, 'nope', { volume: 0.4 }); return; } k.spent += PRETTY; l.push(n); hear(ctx, 'gift', { volume: 0.7 }); } if (c) k.cord = n; else k.glaze = n; keep(ctx, k); show(); }); }
        s.sheet = before; if (at) s.focus(at);
      }; show(); mid.actors.push(...in2.actors); const old = mid.kill.bind(mid); mid.kill = () => { in2.kill(); old(); };
    }, draw);
  };
  draw();
}

// ───────── The way home, after the rain ─────────

export function downScene(ctx: Ctx): void {
  const { s, L, k, t } = maker(ctx, 'end'); if (k.far < 12) { ctx.goto('map'); return; } clear(ctx, 'sky0', 'far0', 'path0', 'path4', 'dusk', 'night'); s.pic('sky0', 0, 0, 0); const far = [0, 1, 2].map(() => s.pic('far0', 0, 90, 1)); s.pic('dusk', 0, 0, 1.5).alpha = 0.78; for (let i = 0; i < 60; i++) { const a = s.box(-840 + ((i * 379) % 1690), 130 + ((i * 211) % 350), 3, 3, '#f3f6f5', 0.5 + 1.1, 2); a.alpha = 0.35 + (i % 5) * 0.12; }
  const paths = [0, 1, 2].map(() => s.pic('path0', 0, -322, 3)); s.pic('dusk', 0, 0, 3.5).alpha = 0.5; const me = new Helper(s, k, 250, -205, 0.86, 6); me.facing = -1; const GAP = 1150; let pos = 0, on = true, part: Sheet | null = null, at = -1, still = 0; const outer = s.sheet;
  // Villages stand behind the path, small, each with the windows that were lit.
  const small: Actor[][] = VILLAGE.map((_v, q) => { const st = 11 - q, l: Actor[] = [], n = litIn(k, st); for (let i = 0; i < 6; i++) { const z = 0.52, x = -300 + i * 120, y = -60 + (i % 2) * 22, h = s.pic('house' + ((i + st) % 3), x, y, 2 + (i % 2 ? 0 : 0.2), z); l.push(h); if (i < n) { const [a, b] = [[-34, 30], [0, 36], [44, 26]][(i + st) % 3]; l.push(s.pic('window', x + a * z, y - b * z, 2.4, z * 1.1)); } } if (n === 6) l.push(s.pic('rooflamp', 20, 60, 2.5, 0.9)); for (const a of l) a.state.x = a.x; return l; });
  s.button(-576, 306, 92, 78, '', 20, 'back', () => { ctx.goto('map'); }, { icon: 'i-back', back: true }); s.plate('chip', 60, 306, 760, 66, 20); const head = s.text(60, 306, t('downText'), 28, CREAM, 21, { width: 730, max: 1 }).actor; let count = 0; s.steer = true;
  const label = (st: number): void => { part?.kill(); s.sheet = part = new Sheet(); s.plate('chip', 0, -306, 520, 70, 20); s.print(0, -306, `${VILLAGE[st][L]}   ${litIn(k, st)}/6`, 32, GOLD, 21, 500); s.sheet = outer; hear(ctx, 'pluck', { volume: 0.4, rate: [0.5, 0.667, 0.75, 1, 1.125, 1.335][count++ % 6] }); };
  const finish = (): void => { on = false; k.home = true; keep(ctx, k); ctx.platform.event('level_end', { stretch: 13 }); part?.kill(); head.setText(t('stay')); s.steer = false; s.open(() => { s.plate('card', -60, 60, 900, 250, 51); s.text(-60, 100, t('end'), 38, INK, 52, { width: 820, max: 3 }); s.text(-60, 6, litAll(k) >= 72 ? t('full72') : t('lit', litAll(k)), 27, '#4f626e', 52, { width: 820, max: 1 }); s.button(-60, -130, 420, 92, t('map'), 52, 'map', () => ctx.goto('map'), { look: 'primary', first: true }); }); };
  s.pic('potter', 0, 0, 5, 1).state.end = 1; const potter = s.sheet.actors[s.sheet.actors.length - 1], homeHouse = s.pic('house2', 0, 0, 4.8, 1.6), homeLight = s.pic('window', 0, 0, 4.9, 1.6);
  ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => {
    const p = ctx.input.pointer, st = ctx.input.stick('walk').x, total = GAP * 12 + 620; if (s.depth === 0) { if (p.pressed && p.y < 250) on = p.x < 330; if (st < -0.4) on = true; if (st > 0.4) on = false; if (on && pos < total) { const d = dt * (p.down || Math.abs(st) > 0.5 || ctx.input.down('hurry') ? 420 : 210); pos += d; if (me.walk(d)) hear(ctx, 'mud', { volume: 0.2 }); still = 0; } else { me.stand(); if ((still += dt) > 5 && still < 5 + dt * 1.5) head.setText(t('stay')); } if (pos >= total) finish(); }
    me.set(0, 0); far.forEach((a, i) => { const off = -pos * 0.06, n = Math.floor((off - 850) / 1698 + 0.5) + i; a.x = n * 1698 - off; a.scaleX = Math.abs(a.scaleX) * (n % 2 ? -1 : 1); }); paths.forEach((a, i) => { const off = -pos, n = Math.floor((off - 850) / 1698 + 0.5) + i; a.x = n * 1698 - off; a.scaleX = Math.abs(a.scaleX) * (n % 2 ? -1 : 1); });
    small.forEach((l, q) => { const x = pos - q * GAP - 100; for (const a of l) { a.x = x + (a.state.x as number); a.visible = Math.abs(a.x) < 1000; } if (q > at && x > -420) { at = q; label(11 - q); } }); const e = pos - GAP * 12 - 720; homeHouse.x = e; homeHouse.y = 0; homeLight.x = e + 70; homeLight.y = -42; potter.x = e + 260; potter.y = -110;
  } }); void GROUND; void village;
}
