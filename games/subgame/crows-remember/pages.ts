// The pages around the fields: title, market, notebook (birds, presents, photographs) and the parade at the end of the year.
import type { Actor, Ctx } from '../../../engine/api/core';
import { clear, CREAM, DECO, INK, THINGBOX } from './art';
import { Sheet, Stage } from './kit';
import { BIRDS, known, MANY, THINGS } from './rules';
import { birdPage, natures } from './play';
import { hear } from './sounds';
import { keep, kept, newYear, season, started, straw, type Kept, type Photo } from './store';
import { BIRD, COAT, DECOR, MEN, say, SEASONS, THING, W } from './words';

const DECORPRICE = 20;
const maker = (ctx: Ctx, track: string): { s: Stage; L: number; k: Kept; t: (key: string, ...v: (string | number)[]) => string } => { const s = new Stage(ctx), L = s.lang; ctx.platform.mayLeave(true); ctx.audio.music(track, { volume: 0.42, fade: 1 }); return { s: s, L: L, k: kept(ctx), t: (key, ...v) => say(W[key], L, ...v) }; };
const purse = (s: Stage, k: Kept, x: number, y: number): void => { s.plate('chip', x, y, 180, 60, 5); s.pic('coin', x - 50, y, 6, 0.66); s.print(x + 20, y, String(k.coins), 32, INK, 6, 100); };

export function titleScene(ctx: Ctx): void {
  const { s, L, k, t } = maker(ctx, 'evening'); clear(ctx, 'title'); s.pic('title', 0, 0, 0); const on = started(ctx) && (k.w.day > 1 || k.w.year > 1); straw(s, 0, on ? k.wear[0] : [2, 6, 12, 18], on ? k.sewn[0] : [], 330, 10, 1.25, 3); const crow = s.pic('b1-0', 520, 160, 4, 0.8);
  // The crow pretends to be passing by: it only turns its head now and then.
  let c = 0; ctx.world.spawn({ x: 0, y: 0, update: (_q, dt) => { c += dt; crow.scaleX = Math.abs(crow.scaleX) * (Math.floor(c / 3.4) % 2 ? -1 : 1); } });
  t('title').split('\n').forEach((x, i, l) => s.print(-250, (l.length > 1 ? 190 : 140) - i * 116, x, [104, 104, 124][L], INK, 6, 690, CREAM)); s.plate('chip', -250, -22, 680, 84, 5); s.text(-250, -22, t('intro'), 28, INK, 6, { width: 640, max: 2 });
  s.button(-250, -160, 440, 116, t('start'), 6, 'start', () => ctx.goto('field'), { look: 'primary', size: 44, first: true }); if (on) { s.plate('chip', -250, -252, 420, 50, 5); s.text(-250, -252, (k.w.year > 1 ? t('year', k.w.year) + ' · ' : '') + t('day', SEASONS[season(k.w)][L], ((Math.min(112, k.w.day) - 1) % 28) + 1), 26, INK, 6, { width: 400, max: 1 }); }
}

// ───────── The market, every seventh evening ─────────

export function marketScene(ctx: Ctx): void {
  const { s, L, k, t } = maker(ctx, 'evening'); clear(ctx, 'market'); s.pic('market', 0, 0, 0); let tab = k.own.length >= MANY ? 1 : 0, pick = -1, part = new Sheet(), word = COAT[Math.floor(k.w.day / 7) % COAT.length][L]; const outer = s.sheet, soon = known(k.w.year, Math.min(112, k.w.day + 6)).filter((b) => k.w.day <= 7 || !known(k.w.year, k.w.day - 1).includes(b));
  const sale = (): number[] => (tab ? Array.from({ length: DECO }, (_v, i) => i) : THINGS.map((_v, i) => i).filter((i) => THINGS[i].price > 0 && !k.own.includes(i))), price = (i: number): number => (tab ? DECORPRICE : THINGS[i].price), has = (i: number): boolean => (tab ? k.decor.includes(i) : false);
  const buy = (): void => { if (pick < 0 || has(pick) || k.coins < price(pick)) { hear(ctx, 'nope', { volume: 0.4 }); return; } k.coins -= price(pick); word = COAT[(pick * 3 + k.w.day) % COAT.length][L]; if (tab) k.decor.push(pick); else { k.own.push(pick); if (k.lent?.i === pick) k.lent = null; if (k.own.length >= MANY) word = t('all'); } keep(ctx, k); hear(ctx, 'coin', { volume: 0.7 }); pick = -1; draw(); };
  const draw = (): void => {
    const at = s.where(); part.kill(); s.sheet = part = new Sheet(); const list = sale(); if (pick < 0) pick = list.filter((i) => !has(i) && price(i) <= k.coins).sort((a, b) => price(b) - price(a))[0] ?? list.find((i) => !has(i)) ?? -1;
    (['clothes', 'village'] as const).forEach((key, i) => s.button(-500 + i * 270, 308, 256, 74, t(key), 5, 'tab-' + i, () => { if (tab !== i) { tab = i; pick = -1; draw(); } }, { look: tab === i ? 'primary' : undefined, size: 30 })); purse(s, k, 70, 308);
    const cols = 6, w = 146, h = tab ? 236 : 176, y0 = tab ? 130 : 158; if (!list.length) { s.plate('card', -215, 20, 700, 160, 4); s.text(-215, 20, t('all'), 32, INK, 5, { width: 640, max: 2 }); }
    list.forEach((i, q) => { const x = -580 + (q % cols) * w, y = y0 - Math.floor(q / cols) * (h + 4), done = has(i), c = s.plate(done ? 'good' : i === pick ? 'worn' : 'card', x, y, w - 8, h, 4); if (tab) s.pic('d' + i, x, y + 34, 5, 0.95); else { const b = THINGBOX[i], z = Math.min((w - 26) / b[2], 80 / b[3]); s.pic('t' + i, x, y + 26, 5, z); natures(s, THINGS[i].is, x, y - 34, 24, 5, 0.6); } if (done) s.pic('tick', x, y - h / 2 + 28, 6, 0.6); else { s.pic('coin', x - 26, y - h / 2 + 24, 6, 0.42); s.print(x + 12, y - h / 2 + 24, String(price(i)), 26, k.coins >= price(i) ? INK : '#a05a4c', 6, 60); } s.press([c], w - 10, h, 'item-' + i, () => { pick = i; draw(); }); });
    s.pic('coat', 470, 196, 4, 0.92); s.plate('card', 470, 20, 320, 116, 5); s.text(470, 20, word, 26, INK, 6, { width: 294, max: 3 });
    if (pick >= 0 && !has(pick)) { const can = k.coins >= price(pick); s.print(470, -72, (tab ? DECOR : THING)[pick][L], 32, '#fffaea', 6, 320, '#6b4a2e'); s.button(470, -142, 320, 88, can ? `${t('buy')}  ${price(pick)}` : t('poor', price(pick) - k.coins), 5, 'buy', buy, { look: can ? 'primary' : 'dull', icon: 'coin', size: 32 }); }
    s.button(470, -300, 320, 92, t('home'), 5, 'home', () => { k.stage = 'day'; keep(ctx, k); ctx.goto('field'); }, { icon: 'house', size: 28, first: true, back: true }); s.plate('chip', 470, -216, 320, 52, 5); if (soon.length) { s.print(410, -216, t('news'), 25, INK, 6, 160); soon.slice(0, 2).forEach((b, i) => s.pic(`b${b}-0`, 530 + i * 56, -212, 6, 0.3)); } else s.print(470, -216, t('same'), 24, INK, 6, 300); s.sheet = outer; if (at) s.focus(at);
  }; draw();
}

// ───────── The notebook ─────────

function snapshot(s: Stage, k: Kept, p: Photo, x: number, y: number, size: number, layer: number): void {
  s.plate('photo', x, y, 280 * size, 230 * size, layer); s.box(x, y + 26 * size, 260 * size, 160 * size, ['#a9d3e6', '#7fbfe0', '#bcd3dc', '#c3cfdb'][Math.floor((p.day - 1) / 28)], layer + 0.1); s.box(x, y - 34 * size, 260 * size, 40 * size, ['#93b860', '#6b9c45', '#d2b04e', '#f4f4ef'][Math.floor((p.day - 1) / 28)], layer + 0.2);
  straw(s, p.plot, p.wear, k.sewn[p.plot], x - 36 * size, y + 30 * size, 0.33 * size, layer + 0.3); p.birds.forEach((b, i) => s.pic(`b${b}-3`, x + (52 + i * 34) * size, y + (-20 + i * 30) * size, layer + 1.2, 0.46 * size));
}
export function bookScene(ctx: Ctx, data?: { tab?: number }): void {
  const { s, L, k, t } = maker(ctx, 'evening'); clear(ctx, 'market'); s.pic('market', 0, 0, 0); let tab = data?.tab ?? 0, bird = 0, man = 0, gift = k.gifts - 1, part = new Sheet(); const outer = s.sheet, met = BIRDS.map((_b, i) => k.book[i].some(Boolean)); let hold = false;
  const PX = -400, PY = -10, PS = 1.06, sew = (x: number, y: number): boolean => { const a = (x - PX) / PS, b = (PY - y) / PS; if (gift < 0 || Math.abs(a) > 165 || b < -200 || b > 110) return false; k.sewn = k.sewn.map((l) => l.filter((v) => v[0] !== gift)); k.sewn[man] = [...k.sewn[man], [gift, Math.round(a), Math.round(b)]]; keep(ctx, k); hear(ctx, 'wear', { volume: 0.5 }); draw(); return true; };
  // A present may be tapped and then its place, or carried there.
  let ghost: Actor | null = null, x0 = 0, y0 = 0; ctx.world.spawn({ x: 0, y: 0, update: () => { const p = ctx.input.pointer; if (p.pressed) { x0 = p.x; y0 = p.y; } if (!hold || tab !== 1) return; if (p.down) { if (!ghost && Math.hypot(p.x - x0, p.y - y0) > 22) ghost = s.pic('g' + gift, p.x, p.y, 60, 1.1); if (ghost) { ghost.x = p.x; ghost.y = p.y + 20; } return; } hold = false; if (ghost) { ghost.kill(); ghost = null; sew(p.x, p.y + 20); } } });
  const draw = (): void => {
    const at = s.where(); part.kill(); s.sheet = part = new Sheet(); s.button(-590, 308, 78, 74, '', 5, 'back', () => ctx.goto('field'), { icon: 'back', back: true }); (['birds', 'gifts', 'photos'] as const).forEach((key, i) => s.button(-390 + i * 290, 308, 276, 74, t(key), 5, 'tab-' + i, () => { if (tab !== i) { tab = i; draw(); } }, { look: tab === i ? 'primary' : undefined, size: 30, icon: ['stamp', 'n0', 'photo'][i] }));
    if (tab === 0) {
      BIRDS.forEach((_b, i) => { const x = -555 + (i % 3) * 126, y = 170 - Math.floor(i / 3) * 176, c = s.plate(i === bird ? 'worn' : met[i] ? 'card' : 'away', x, y, 120, 168, 4), a = s.pic(`b${i}-0`, x, y + 18, 5, 0.54); if (!met[i]) a.alpha = 0.18; else s.print(x, y - 38, BIRD[i][L], 24, INK, 5, 110); for (let q = 0; q < 5; q++) s.pic('dot', x - 40 + q * 20, y - 66, 5, 0.7).alpha = k.book[i][q] ? 1 : 0.18; s.press([c], 120, 168, 'bird-' + i, () => { bird = i; draw(); }, { first: i === bird }); });
      s.plate('card', 200, -26, 850, 560, 4); if (met[bird]) birdPage(s, k, bird, 216, -40, 5, L); else s.print(200, 0, t('unseen'), 36, '#8f8878', 5, 600);
    } else if (tab === 1) {
      s.plate('card', PX, -30, 460, 560, 4); straw(s, man, k.wear[man], [], PX, PY, PS, 5); s.plate('chip', PX, -270, 250, 54, 6); s.print(PX, -270, MEN[man][L], 30, INK, 7, 230); for (const d of [-1, 1]) { const b = s.button(PX + d * 180, -266, 78, 74, '', 6, d < 0 ? 'less' : 'more', () => { man = (man + d + 3) % 3; draw(); }, { icon: 'back' }); if (d > 0) b[1].scaleX *= -1; }
      const field = s.box(PX, 20, 380, 440, '#ffffff', 4.9); field.alpha = 0.01; s.press([field], 380, 440, 'man', () => { const p = ctx.input.pointer; if (ctx.input.device === 'touch' || Math.abs(p.x - PX) < 200) sew(p.x, p.y); else { const n = k.sewn[man].length; sew(PX + [-28, 28, 0, -30, 32, 0, -90, 90][n % 8] * PS, PY - [-40, -36, 0, 30, 34, 60, -56, -56][n % 8] * PS); } }, { quiet: true });
      k.sewn[man].forEach(([g, a, b]) => { const v = s.pic('g' + g, PX + a * PS, PY - b * PS, 6, 0.72); s.press([v], 50, 50, 'sewn-' + g, () => { k.sewn[man] = k.sewn[man].filter((q) => q[0] !== g); gift = g; keep(ctx, k); hear(ctx, 'off', { volume: 0.5 }); draw(); }, { quiet: true }); });
      s.plate('chip', 240, 222, 780, 56, 4); s.text(240, 222, k.gifts ? t('sewHint') : t('noGift'), 27, INK, 5, { width: 760, max: 1 }); for (let i = 0; i < 28; i++) { const x = -96 + (i % 7) * 112, y = 134 - Math.floor(i / 7) * 112, on = i < k.gifts, worn = k.sewn.some((l) => l.some((v) => v[0] === i)), c = s.plate(on ? (i === gift ? 'worn' : 'card') : 'away', x, y, 106, 106, 4); if (on) { s.pic('g' + i, x, y, 5, 1.25).alpha = worn ? 0.35 : 1; s.press([c], 106, 106, 'gift-' + i, () => { gift = i; hold = ctx.input.pointer.down; draw(); }, {}); } else s.print(x, y, '?', 32, '#a79d86', 5, 40); }
    } else if (!k.photos.length) { s.plate('card', 0, 0, 800, 200, 4); s.text(0, 0, t('none'), 32, INK, 5, { width: 720, max: 2 }); } else k.photos.forEach((p, i) => { const x = -465 + (i % 4) * 310, y = 150 - Math.floor(i / 4) * 200; snapshot(s, k, p, x, y, 0.84, 4); s.text(x, y - 74, `${p.year > 1 ? t('year', p.year) + ' ' : ''}${t('day', SEASONS[Math.floor((p.day - 1) / 28)][L], ((p.day - 1) % 28) + 1)}`, 24, INK, 6, { width: 230, max: 1 }); });
    s.sheet = outer; if (at) s.focus(at);
  }; draw();
}

// ───────── The last evening of the year ─────────

export function paradeScene(ctx: Ctx): void {
  const { s, k, t } = maker(ctx, 'parade'); clear(ctx, 'night'); s.pic('night', 0, 0, 0); hear(ctx, 'cheer', { volume: 0.35 }); known(k.w.year, 112).forEach((b, i) => s.pic(`b${b}-0`, [-560, -330, -110, 130, 372, 600][i % 6], [186, 158, 176, 162, 186, 160][i % 6], 2, 0.42)); [2, 6, 4].forEach((d, i) => { if (k.decor.includes(d)) s.pic('d' + d, -400 + i * 400, 40, 2, 0.8); });
  const V: number[][] = [[4, 9, 14, 19], [0, 8, 13, 17], [2, 7, 16, -1], [3, 5, 15, 20], [1, 10, 11, 18]], line: Actor[][] = []; for (let i = 0; i < 8; i++) { const own = i >= 2 && i < 5, x = 0, size = own ? 0.86 : 0.6; line.push(straw(s, own ? i - 2 : i % 3, own ? k.wear[i - 2] : V[(i + k.w.year) % 5], own ? k.sewn[i - 2] : [], x, own ? -96 : -40, size, own ? 5 : 3)); }
  // They come in from the right, one behind the other, each swaying a little with every step, and stop in the middle.
  const goal = [-590, -430, -300, 0, 300, 430, 590, 760], start = line.map((l) => l.map((a) => ({ x: a.x, y: a.y }))); let c = 0, done = false; const label = [s.plate('chip', 0, 306, 720, 70, 8), s.print(0, 306, t('parade'), 36, INK, 9, 680)]; void s.fade(label, 0.6);
  ctx.world.spawn({ x: 0, y: 0, update: (_q, dt) => { if (done) return; c = Math.min(9, c + dt * (ctx.input.pointer.down || ctx.input.down('use') ? 3 : 1)); line.forEach((l, i) => { const e = Math.min(1, Math.max(0, c / 9)), k1 = 1 - (1 - e) * (1 - e), x = goal[i] + 1500 * (1 - k1), up = Math.abs(Math.sin(c * 2.4 + i)) * 7 * (1 - e); l.forEach((a, q) => { a.x = start[i][q].x + x; a.y = start[i][q].y + up; }); }); if (c >= 9) { done = true; end(); } } });
  const end = (): void => {
    hear(ctx, 'gift', { volume: 0.6 }); ctx.platform.event('level_end', { level: 1000 + k.w.year, success: true, score: k.baskets }); s.plate('chip', 0, 246, 420, 48, 8); s.text(0, 246, t('sum', k.baskets), 27, INK, 9, { width: 400, max: 1 });
    s.button(-210, -306, 330, 86, t('picture'), 8, 'picture', () => { hear(ctx, 'page', { volume: 0.5 }); void ctx.platform.photo({ rect: { x: -640, y: -260, width: 1280, height: 620 }, name: 'scarecrows-' + k.w.year }).catch(() => false); }, { icon: 'photo', size: 30 }); s.button(190, -306, 430, 92, t('spring'), 8, 'spring', () => { newYear(k); keep(ctx, k); ctx.goto('field'); }, { look: 'primary', size: 32, first: true });
  };
}

