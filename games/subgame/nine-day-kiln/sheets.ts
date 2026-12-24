// Front page and the sheets: settling, orders, shop, small kiln, fire book, pupil, show, help.
import type { Actor } from '../../../engine/api/core';
import { back, fold, type Btn, type Stage } from './kit';
import { airOf, FIRES, glazesOf, hintOf, kilnOf, payOf, priceOf, THEMES, TONE, TONES as TONE_LIST, toneOf, TRIAL, WARES, type Baked, type Fire, type Glaze } from './rules';
import { hear, music } from './sounds';
import { load, settle, store, type Saved } from './state';
import { HELP, MO, NAMES, TALK, THEME, TONES, TRY, WARE } from './words';
import { cells, glazeWord, hintText, potAt, span, warm } from './yard';

const RED = '#a03c24', SOFT = '#7d5a5e';
/** Nine little fires in a row. */
const strip = (s: Stage, days: (Fire | null)[], x: number, y: number, w: number, layer = 44): Actor[] => days.flatMap((d, i) => (d ? [s.pic('fire-' + d, x + (i - 4) * w, y, layer, { w: w * 0.98 })] : []));

export function title(s: Stage): void {
  const { ctx } = s, saved = load(ctx); music(ctx, 'yard', 0.42);
  s.pic('hill', 0, 0, -30); s.pic('house', -262, 36, -10, { w: 150 }); s.pic('tree', 296, 52, -9, { w: 170 }); s.pic('tree', -336, -66, 3, { w: 210 }); s.pic('chimney', 196, 146, -6, { w: 74 }); s.pic('outside', 0, -10, -5, { w: 560 });
  const e = s.pic('ember', -204, -126, 1, { w: 260 }), fl = [0, 1, 2].map((i) => s.pic('flame', -224 + i * 21, -130, 2, { w: 46 })); let t = 0;
  s.each((dt) => { t -= dt; if (t <= 0) { t = 0.7; const a = s.pic('smoke', 196, 226, -8, { w: 56 }), dx = 30 + Math.sin(s.now) * 34; void s.run(4, (q) => { if (a.alive) { a.x = 196 + dx * q; a.y = 226 + 210 * q; a.scaleX = a.scaleY = 0.6 + q * 1.4; a.alpha = 0.7 * (1 - q); } }).then(() => a.kill()); } e.alpha = 0.75 + 0.12 * Math.sin(s.now * 3); fl.forEach((a, i) => { a.scaleY = 0.85 + 0.16 * Math.sin(s.now * 5 + i * 2); }); });
  // The shelf in front: Mr Mo's pots and one of every colour found last
  s.pic('shed', 0, -300, 4); const row = [...saved.gifts.map((g) => 'gift-' + g), ...[...saved.seen].reverse().map((g, i) => ['cup', 'bowl', 'cup'][i % 3] + '-' + g)].slice(0, 6), start = row.length ? row : ['cup-honey', 'bowl-bark', 'cup-water', 'bowl-persimmon', 'cup-snow', 'bowl-mist'];
  start.forEach((n, i) => s.pic(n, (i - (start.length - 1) / 2) * 112, -272, 5, { w: 116 }));
  const rows = s.say('title').split('\n'), size = rows.length > 1 ? 104 : 168; rows.forEach((r, i) => s.sign(r, 0, 500 - i * 108 - (rows.length > 1 ? 0 : 40), size, { layer: 40, color: '#fff1d4', outline: { color: '#8a3520', width: 12 } }));
  s.face('tag', 0, 290, 620, 104, 38); s.text(s.say('sub'), 0, 290, 29, { layer: 40, color: '#ffe3a8', lineHeight: 1.35 } as object);
  s.button({ x: 0, y: -442, w: 420, h: 128, label: s.say('go'), id: 'go', size: 54, go: () => ctx.goto('yard') });
  s.button({ x: 0, y: -568, w: 330, h: 88, label: s.say('help'), kind: 'quiet', id: 'help', size: 34, go: () => helpSheet(s) }); s.focus('go');
}
export function helpSheet(s: Stage): void {
  const o = s.open({ w: 690, h: 1100, back: () => o.close() }); s.sign(s.say('help'), 0, 476, 52, { layer: 43 });
  const pics: string[] = ['bowl-wet-bare', 'fire-pine', 'fire-shut', 'cup-water', 'i-coin'];
  HELP.forEach((l, i) => { const y = 344 - i * 168; s.face('card', 0, y, 640, 154, 2); s.pic(pics[i], -254, y, 43, { w: i === 4 ? 74 : 100 }); s.text(fold(l[s.lang], 27, 460), -186, y, 27, { align: 'left', layer: 43 }); });
  s.button({ x: 0, y: -476, w: 320, h: 92, label: s.say('close'), id: 'close', size: 38, go: () => o.close() }); s.focus('close');
}
export function menuSheet(s: Stage): void {
  const { ctx } = s, o = s.open({ w: 580, h: 560, back: () => shut() }), shut = (): void => { ctx.platform.mayLeave(false); o.close(); }; ctx.platform.mayLeave(true); s.sign(s.say('menu'), 0, 206, 50, { layer: 43 });
  ([['resume', shut, 'main'], ['help', () => helpSheet(s), 'quiet'], ['back', () => ctx.goto('title'), 'quiet']] as [string, () => void, string][]).forEach(([w, f, k], i) => s.button({ x: 0, y: 92 - i * 122, w: 460, h: 102, label: s.say(w), kind: k, id: w, size: 38, go: f })); s.focus('resume');
}

/** One pot in the hand, and what is written on the back of its tag. */
export function potSheet(s: Stage, b: Baked, saved: Saved): void {
  const o = s.open({ w: 640, h: 800, back: () => o.close() }), jar = b.shape === 'jar'; s.pic('shine', 0, 190, 1.5, { w: 520 }); s.pic(`${b.shape}-${b.tone}`, 0, 190, 43, { w: jar ? 210 : 290 });
  s.sign(TONES[b.tone][s.lang], 0, 0, 54, { layer: 43, fit: 580 }); s.text(`${s.say(b.shape)}　${s.say('place', Math.floor(b.place / 3) + 1, (b.place % 3) + 1)}`, 0, -62, 28, { layer: 43, color: SOFT });
  s.face('card', 0, -156, 560, 116, 2); s.text(fold(hintText(s, b), 31, 510), 0, -154, 31, { layer: 43, color: RED });
  if (saved.own.includes('cones')) s.text(s.say('measured', b.air.heat, b.air.ash, b.air.close), 0, -244, 28, { layer: 43, fit: 580 });
  if (b.shape !== 'gift') { s.pic('i-coin', -54, 366, 43, { w: 44 }); s.text(String(Math.round(priceOf(b, saved.own) * 10) / 10), -22, 366, 34, { align: 'left', layer: 43 }); }
  s.button({ x: 0, y: -326, w: 300, h: 90, label: s.say('close'), id: 'close', size: 36, go: () => o.close() }); s.focus('close');
}

export function orderSheet(s: Stage, i: number, after: () => void): void {
  const { ctx } = s, saved = load(ctx), q = saved.orders[i], o = s.open({ w: 640, h: 800, back: () => o.close() });
  s.pic('who-' + q.who, -190, 262, 43, { w: 170 }); s.sign(NAMES[q.who][s.lang], -80, 320, 40, { align: 'left', layer: 43 }); s.text(fold(TALK[q.who][q.id % 3][s.lang], 27, 360), -80, 236, 27, { align: 'left', layer: 43, color: SOFT });
  s.face('card', 0, 20, 580, 230, 2); q.want.forEach((w, k) => { const x = q.together ? (k - 1) * 184 : 0; s.pic(`${w.shape}-${w.tone}`, x - (q.together ? 0 : 160), 48, 43, { w: q.together ? 140 : 190, h: w.shape === 'jar' ? 200 : undefined }); if (q.together) s.text(TONES[w.tone][s.lang], x, -56, 27, { layer: 43, fit: 176 }); else { s.sign(TONES[w.tone][s.lang], -30, 70, 42, { align: 'left', layer: 43, fit: 290 }); s.text(`${s.say(w.shape)}  ×${w.n}`, -30, 14, 32, { align: 'left', layer: 43 }); if (w.have) s.text(s.say('need', w.n - w.have), -30, -36, 28, { align: 'left', layer: 43, color: RED }); } });
  s.text((q.together ? s.say('together') + '　' : '') + s.say('pays', payOf(q, saved.own)), 0, -142, 32, { layer: 43, color: RED });
  const can = !saved.swapped && !saved.out;
  s.button({ x: 0, y: -226, w: 420, h: 88, label: s.say('swapIt'), icon: 'i-swap', kind: 'quiet', id: 'swap', size: 32, off: !can, go: () => { saved.swapped = true; saved.orders.splice(i, 1); const l = saved.orders; const had = l.map((x) => x.want[0].tone); void had; saved.orders = l; store(ctx, saved); o.close(); after(); } }); if (!can) s.text(s.say('swapped'), 0, -282, 24, { layer: 43, color: SOFT, fit: 580 });
  s.button({ x: 0, y: -336, w: 300, h: 84, label: s.say('close'), id: 'close', size: 34, go: () => o.close() }); s.focus('close');
}

export function settleSheet(s: Stage, saved: Saved, after: () => void): void {
  const { ctx } = s, r = settle(saved), { sale } = r; store(ctx, saved);
  ctx.platform.event('level_end', { level: saved.n, won: true, total: sale.total }); ctx.platform.rank.submit(saved.seen.length * 100 + Object.keys(saved.shown).length * 50 + saved.dex.length);
  s.open({ w: 680, h: 1080, back: () => after() }); s.sign(s.say('account'), 0, 462, 50, { layer: 43 });
  let y = 380; const half = sale.sold.filter((x) => x.half).length, stall = Math.round(sale.sold.reduce((a, x) => a + x.pay, 0)), ord = sale.delivered.reduce((a, x) => a + x.pay, 0);
  const row = (icon: string, text: string, pay: number, sub = ''): void => { const mid = y - (sub ? 58 : 46); s.face('card', 0, mid, 620, sub ? 116 : 92, 2); s.pic(icon, -258, mid, 43, { w: 88 }); s.text(text, -198, mid + (sub ? 22 : 0), 31, { align: 'left', layer: 43, fit: 330 }); if (sub) s.text(fold(sub, 24, 340), -198, mid - 24, 24, { align: 'left', layer: 43, color: SOFT }); s.pic('i-coin', 176, mid, 43, { w: 42 }); s.sign('+' + pay, 206, mid, 38, { align: 'left', layer: 43, color: RED }); hear(ctx, 'coin', { volume: 0.4 }); y -= sub ? 126 : 102; };
  if (sale.delivered.length) row('who-' + sale.delivered[0].order.who, `${s.say('orderPaid')}  ×${sale.delivered.length}`, ord);
  if (sale.sold.length) row('i-shop', `${s.say('stallPaid')}  ×${sale.sold.length}`, stall, half ? s.say('halfPaid', half) : '');
  if (sale.fresh.length) row('i-book', `${s.say('freshPaid')}  ×${sale.fresh.length}`, sale.fresh.length * 12, sale.fresh.map((t) => TONES[t][s.lang]).join(s.lang ? '、' : ', '));
  if (r.gift) { const g = r.gift, m = !TONE[g] ? 4 : ['plain', 'milk', 'shell', 'snow'].includes(g) ? 0 : ['peach', 'honey', 'persimmon', 'blush', 'bark'].includes(g) ? 1 : ['green', 'water', 'mist', 'jade'].includes(g) ? 2 : 3; s.pic('who-2', -262, y - 74, 43, { w: 116 }); s.pic('gift-' + g, 250, y - 70, 43, { w: 120 }); s.text(fold(MO[m][s.lang], 27, 380), -196, y - 70, 27, { align: 'left', layer: 43, color: SOFT }); y -= 156; }
  for (const t of r.themes.slice(0, 1)) { s.pic('i-show', -258, y - 44, 43, { w: 76 }); s.text(fold(s.say('showNew', THEME[t][s.lang]), 27, 500), -198, y - 44, 27, { align: 'left', layer: 43, color: RED }); y -= 100; hear(ctx, 'fresh'); }
  s.pic('i-coin', -90, -330, 43, { w: 72 }); const sum = s.sign('99999', -42, -330, 70, { align: 'left', layer: 43 }); void s.run(0.9, (k) => sum.setText('+' + Math.round(sale.total * k)));
  s.button({ x: 0, y: -450, w: 440, h: 112, label: s.say('done'), id: 'done', size: 42, go: after }); s.focus('done');
}

export function shopSheet(s: Stage, after: () => void): void {
  const { ctx } = s, saved = load(ctx), o = s.open({ w: 680, h: 1040, back: () => { o.close(); after(); } });
  s.sign(s.say('shop'), -296, 446, 54, { align: 'left', layer: 43 }); s.pic('i-coin', 160, 446, 43, { w: 60 }); s.text(String(saved.coins), 200, 446, 44, { align: 'left', layer: 43 });
  const i = WARES.findIndex((w) => !saved.own.includes(w.id)), w = WARES[i];
  if (w) {
    const [name, does] = WARE[w.id], poor = saved.coins < w.price; s.face('card', 0, 206, 620, 360, 2); s.pic('shine', 0, 296, 2.5, { w: 300 }); s.pic('w-' + w.id, 0, 296, 43, { w: 190 }); s.sign(name[s.lang], 0, 170, 46, { layer: 43, fit: 580 }); s.text(fold(does[s.lang], 29, 560), 0, 88, 29, { layer: 43 });
    s.button({ x: 0, y: -42, w: 400, h: 112, label: `${s.say('buy')}  ${w.price}`, id: 'buy', size: 44, quiet: true, off: poor, go: () => { saved.coins -= w.price; saved.own.push(w.id); store(ctx, saved); hear(ctx, 'buy'); o.close(); shopSheet(s, after); } });
    const n = WARES[i + 1]; if (n) s.text(s.say('then', WARE[n.id][0][s.lang]) + `  ${n.price}`, 0, -128, 27, { layer: 43, color: SOFT, fit: 600 });
  } else { s.pic('shine', 0, 210, 1.5, { w: 480 }); s.pic('outside', 0, 210, 43, { w: 420 }); s.pic('ember', -152, 126, 44, { w: 190 }); s.text(s.say('soldOut'), 0, 10, 34, { layer: 43, fit: 600 }); }
  saved.own.forEach((id, k) => { const x = -255 + (k % 6) * 102, y = -210 - Math.floor(k / 6) * 100; s.face('card', x, y, 94, 88, 2); s.pic('w-' + id, x, y, 43, { w: 82 }); });
  s.button({ x: 0, y: -448, w: 300, h: 88, label: s.say('close'), kind: 'quiet', id: 'close', size: 36, go: () => { o.close(); after(); } }); s.focus(w && saved.coins >= w.price ? 'buy' : 'close');
}

export function trialSheet(s: Stage, saved: Saved, after: () => void): void {
  const { ctx } = s, k = kilnOf(saved.own), o = s.open({ w: 690, h: 1120, back: () => { o.close(); after(); } }), close = (): void => { o.close(); after(); };
  s.sign(s.say('trial'), 0, 492, 50, { layer: 43 });
  const t = saved.trial;
  if (t) {
    s.pic('outside', 0, 200, 43, { w: 480 }); const e = s.pic('ember', -172, 110, 44, { w: 200 }), line = s.text('　'.repeat(12), 0, -10, 34, { layer: 43, width: 600, align: 'center' }), leave = s.button({ x: 0, y: -478, w: 300, h: 88, label: s.say('close'), kind: 'quiet', id: 'close', size: 36, go: close }); let done = false; void leave; s.focus('close');
    s.each(() => {
      e.alpha = 0.7 + 0.2 * Math.sin(s.now * 4); if (done) return; const left = t.end - Date.now(); if (left > 0) { line.setText(span(s, left)); return; } done = true; line.kill(); hear(ctx, 'ready');
      const a = s.pic('cup-' + t.tone, 0, -10, 45, { w: 260 }); void s.run(0.4, (q) => { if (a.alive) a.scaleX = a.scaleY = 0.6 + 0.4 * q; }, back); s.sign(TONES[t.tone][s.lang], 0, -186, 50, { layer: 43 }); const b: Baked = { shape: 'cup', glaze: t.glaze, place: t.place, tone: t.tone, hint: t.hint, air: t.air }; s.text(fold(hintText(s, b), 30, 580), 0, -258, 30, { layer: 43, color: RED }); if (saved.own.includes('cones')) s.text(s.say('measured', t.air.heat, t.air.ash, t.air.close), 0, -330, 27, { layer: 43, fit: 600 });
      saved.trial = null; store(ctx, saved); s.button({ x: 0, y: -390, w: 320, h: 78, label: s.say('again'), icon: 'i-again', id: 'more', size: 34, go: () => { o.close(); trialSheet(s, saved, after); } });
    }); return;
  }
  s.text(fold(s.say('trialHow'), 27, 620), 0, 424, 27, { layer: 43, color: SOFT });
  const days: Fire[] = saved.days.map((d) => d ?? 'rest'), gl = glazesOf(saved.own); let glaze: Glaze = gl[gl.length - 1], place = 0; const bits: Btn[] = [];
  s.pic('inside', 0, 190, 43, { w: 560 }); const cs = cells(k, 6, 190, 474, 254); let pot: Actor | null = null;
  const show = (): void => { for (const b of bits.splice(0)) b.remove(); pot?.kill(); pot = potAt(s, cs.find((c) => c.place === place)!, 'cup', 'wet-' + glaze, 46); gl.forEach((g, i) => bits.push(s.button({ x: (i - (gl.length - 1) / 2) * 128, y: -44, w: 116, h: 104, icon: 'cup-wet-' + g, kind: glaze === g ? 'on' : 'quiet', id: 'g-' + g, size: 98, go: () => { glaze = g; show(); s.focus('g-' + g); } }))); word.setText(s.say(glazeWord[glaze])); };
  const word = s.text('　　　　　　　', 0, -124, 28, { layer: 43 });
  cs.forEach((c) => { s.face('slot', c.x, c.y - 4, Math.round(c.w * 0.7), Math.round(c.h * 0.62), 44); if (saved.heat[c.place]) s.pic('spot-' + warm(saved.heat[c.place]), c.x, c.y, 43.5, { w: c.w, h: c.h }); s.hot({ x: c.x, y: c.y, w: c.w - 4, h: c.h - 4, id: 'c' + c.place, go: () => { place = c.place; hear(ctx, 'put'); show(); } }); });
  s.face('tag', 0, -206, 640, 84, 2); const line: Actor[] = strip(s, days, 0, -204, 68, 44); void line;
  days.forEach((_, i) => s.hot({ x: (i - 4) * 68, y: -204, w: 66, h: 84, id: 'd' + i, go: () => { days[i] = FIRES[(FIRES.indexOf(days[i]) + 1) % 4]; saved.days[i] = days[i]; store(ctx, saved); hear(ctx, 'log'); line.splice(0).forEach((a) => a.kill()); line.push(...strip(s, days, 0, -204, 68, 44)); } }));
  show();
  s.button({ x: 0, y: -336, w: 440, h: 112, label: s.say('trialGo', 2), id: 'fire', size: 42, quiet: true, off: saved.coins < 2, go: () => { saved.coins -= 2; const air = airOf(k, days, place); saved.trial = { start: Date.now(), end: Date.now() + TRIAL * 1000, glaze, place, air, tone: toneOf(glaze, air), hint: hintOf(glaze, air) }; store(ctx, saved); hear(ctx, 'seal'); o.close(); trialSheet(s, saved, after); } });
  s.text(s.say('trialSub'), 0, -412, 26, { layer: 43, color: SOFT }); s.button({ x: 0, y: -484, w: 280, h: 80, label: s.say('close'), kind: 'quiet', id: 'close', size: 34, go: close }); s.focus('fire');
}

export function bookSheet(s: Stage, after: () => void): void {
  const { ctx } = s, saved = load(ctx), o = s.open({ w: 700, h: 1200, back: () => { o.close(); after(); } }), close = (): void => { o.close(); after(); };
  s.sign(s.say('book'), 0, 536, 50, { layer: 43 }); s.text(s.say('found', saved.seen.length), 0, 480, 28, { layer: 43, color: SOFT });
  const all = ['bare', 'wood', 'iron', 'stone'].map((g) => TONE_LIST.filter((t) => t.glaze === g)); let pick = saved.seen[saved.seen.length - 1] ?? 'plain'; const XY: Record<string, [number, number]> = {};
  all.forEach((l, r) => l.forEach((t, i) => { const x = (i - (l.length - 1) / 2) * (l.length > 4 ? 130 : 152), y = 386 - r * 132; XY[t.id] = [x, y]; const seen = saved.seen.includes(t.id); s.face('card', x, y, 122, 122, 2); s.pic(seen ? 'bowl-' + t.id : 'bowl-?', x, y + 6, 43, { w: 116 }); s.hot({ x, y, w: 124, h: 124, id: 't-' + t.id, go: () => { pick = t.id; hear(ctx, 'page'); show(); } }); }));
  let page: Actor[] = []; const bits: Btn[] = []; const ring = s.keep(ctx.world.spawn({ x: 0, y: 0, layer: s.scope.base + 1.8, shape: { kind: 'rect', width: 132, height: 132, color: '#d8582f', radius: 28 } }));
  const show = (): void => {
    for (const a of page) a.kill(); for (const b of bits.splice(0)) b.remove(); [ring.x, ring.y] = XY[pick]; const seen = saved.seen.includes(pick), n = saved.notes[pick];
    page = [s.face('slip2', 0, -274, 650, 300, 2), s.sign(seen ? TONES[pick][s.lang] : s.say('unknown'), 0, -166, 42, { layer: 43, fit: 600 }), s.text(fold(TRY[pick][s.lang], 28, 590), 0, seen ? -216 : -260, 28, { layer: 43, color: RED })];
    if (!seen || !n) return; page.push(...strip(s, n.days, 0, -286, 58, 43), s.text(`${s.say('firstOn', n.n)}　${s.say('place', Math.floor(n.place / 3) + 1, (n.place % 3) + 1)}`, 0, -344, 25, { layer: 43, color: SOFT, fit: 620 })); (['cup', 'bowl', 'vase', 'jar'] as const).forEach((h, i) => page.push(s.pic(`${h}-${pick}`, -96 + i * 64, -394, 43, { w: h === 'jar' ? 44 : 58, alpha: saved.dex.includes(h + '_' + pick) ? 1 : 0.2 })));
    if (!saved.burn && !saved.out) bits.push(s.button({ x: -150, y: -508, w: 340, h: 92, label: s.say('useIt'), id: 'use', size: 32, go: () => { saved.days = [...n.days]; saved.load = JSON.parse(JSON.stringify(n.load)) as Saved['load']; for (const p in saved.load) if (saved.load[p].shape === 'gift') delete saved.load[p]; store(ctx, saved); close(); } }));
  };
  show(); s.button({ x: 190, y: -508, w: 260, h: 92, label: s.say('close'), kind: 'quiet', id: 'close', size: 34, go: close }); s.focus('close');
}

export function pupilSheet(s: Stage, saved: Saved, after: () => void): void {
  const { ctx } = s, o = s.open({ w: 700, h: 1020, back: () => o.close() }); s.pic('i-pupil', -270, 432, 43, { w: 92 }); s.sign(s.say('pupil'), 40, 432, 40, { layer: 43, fit: 520 });
  saved.slots.forEach((q, i) => { const y = 308 - i * 148; s.face('card', 0, y, 650, 136, 2); if (q) { strip(s, q.days, -118, y, 42, 43); s.button({ x: 138, y, w: 132, h: 84, label: s.say('load'), id: 'l' + i, size: 28, go: () => { saved.days = [...q.days]; saved.load = JSON.parse(JSON.stringify(q.load)) as Saved['load']; store(ctx, saved); o.close(); after(); } }); } else s.text(s.say('emptySlot'), -130, y, 27, { layer: 43, color: SOFT }); s.button({ x: 262, y, w: 108, h: 84, icon: 'i-tick', kind: 'quiet', id: 'k' + i, size: 54, off: !saved.days.every(Boolean), go: () => { const l = JSON.parse(JSON.stringify(saved.load)) as Saved['load']; for (const p in l) if (l[p].shape === 'gift') delete l[p]; saved.slots[i] = { days: [...saved.days] as Fire[], load: l }; store(ctx, saved); o.close(); pupilSheet(s, saved, after); } }); });
  s.pic('i-tick', -96, -378, 43, { w: 40 }); s.text(s.say('keep'), -68, -378, 27, { align: 'left', layer: 43, color: SOFT }); s.button({ x: 0, y: -448, w: 300, h: 88, label: s.say('close'), kind: 'quiet', id: 'close', size: 36, go: () => o.close() }); s.focus('close');
}

export function showSheet(s: Stage, after: () => void): void {
  const { ctx } = s, saved = load(ctx), o = s.open({ w: 700, h: 1230, back: () => { o.close(); after(); } }), close = (): void => { o.close(); after(); }; s.sign(s.say('show'), 0, 556, 50, { layer: 43 }); s.text(s.say('showSub'), 0, 504, 27, { layer: 43, color: SOFT });
  THEMES.forEach((t, i) => {
    const x = i % 2 ? 168 : -168, y = 400 - Math.floor(i / 2) * 142, b = saved.shown[t.id]; s.face(b ? 'on' : 'card', x, y, 324, 130, 2); s.text(fold(THEME[t.id][s.lang], 25, 290), x, y + (b ? 32 : 0), 25, { layer: 43 });
    if (b) { b.slice(0, 7).forEach((q, k) => s.pic(`${q.shape}-${q.tone}`, x - 126 + k * 42, y - 28, 43, { w: q.shape === 'jar' ? 34 : 50 })); s.hot({ x, y, w: 324, h: 130, id: 'x' + i, go: () => hall(s, t.id, b) }); }
  });
  s.text(s.say('mark'), -320, -440, 27, { align: 'left', layer: 43, color: SOFT }); let bs: Btn[] = []; const seals = (): void => { for (const b of bs) b.remove(); bs = Array.from({ length: 6 }, (_, i) => { const n = (Math.floor(saved.seal / 6) * 6 + i) % 12; return s.button({ x: -146 + i * 74, y: -440, w: 68, h: 76, icon: 'seal-' + n, kind: saved.seal === n ? 'on' : 'quiet', id: 'm' + n, size: 54, go: () => { saved.seal = n; store(ctx, saved); seals(); } }); }); bs.push(s.button({ x: 298, y: -440, w: 60, h: 76, icon: 'i-swap', kind: 'quiet', id: 'flip', size: 40, go: () => { saved.seal = (saved.seal + 6) % 12; store(ctx, saved); seals(); } })); };
  seals(); s.button({ x: 0, y: -548, w: 300, h: 88, label: s.say('close'), kind: 'quiet', id: 'close', size: 36, go: close }); s.focus('close');
}
/** One firing, set up just as it came out of the kiln. */
function hall(s: Stage, id: string, b: Baked[]): void {
  const { ctx } = s, saved = load(ctx), o = s.open({ w: 700, h: 700, back: () => o.close() }); s.sign(THEME[id][s.lang], 0, 280, 38, { layer: 43, fit: 620 }); s.face('tag', 0, 10, 660, 420, 2); const cs = cells({ cols: 5, rows: 3, brick: true }, 0, 10, 600, 372);
  for (const c of cs) { s.pic('shelf', c.x, c.foot - 8, 43, { w: c.w * 1.03, h: 18 }); const q = b.find((x) => x.place === c.place); if (q) potAt(s, c, q.shape, q.tone, 44); } s.pic('seal-' + saved.seal, 296, -166, 46, { w: 52 });
  s.button({ x: 0, y: -276, w: 280, h: 84, label: s.say('close'), id: 'close', size: 34, go: () => o.close() }); s.focus('close'); void ctx;
}
