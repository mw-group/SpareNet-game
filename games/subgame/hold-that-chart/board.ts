// The board in the street: the printed page with the charts of today, and the neighbours in front of it.
import type { Actor, Ctx } from '../../../engine/api/core';
import { INK } from './art';
import { fooled, risk } from './charts';
import { type Done, type Task, wide } from './desk';
import { fit, type Item, keep, L, load, Menu, pic, rise, text } from './kit';
import { Plate } from './plate';
import { hear } from './sounds';
import { CROWD, MAY, THIRTY } from './thirty';
import { fill, FOLK, LEARN, TEXT } from './words';

export function enterBoard(ctx: Ctx, raw?: unknown): void {
  const T = raw as Task, day = T.day!, res = T.res ?? [], lang = L(ctx), s = load(ctx), ids = [0, 1, 2].map((k) => day * 3 + k), before = [...s.learn]; ctx.platform.ads.break?.(); ctx.platform.mayLeave(true); ctx.audio.music('song', { volume: 0.3 });
  // What today's work was worth. A chart that was right before stays right.
  let ink = 0; for (const r of res) { const c = THIRTY[r.i], left = r.chart + r.title, was = s.left[r.i] < 0 ? risk(c) : s.left[r.i]; if (left < was) ink += was - left; if (left === 0 && was > 0) { const f = fooled(c, r.u, r.answer); for (const k of f.found) s.learn[k]++; if (!f.found.length) s.learn[11]++; s.learn[10]++; } s.left[r.i] = Math.min(was, left); } s.ink += ink;
  const bad = ids.reduce((a, i) => a + Math.max(0, s.left[i]), 0), won = bad <= MAY[day], last = day === 9 && won && s.won < 10; if (won) { s.won = Math.max(s.won, day + 1); s.tries[day] = 0; } else s.tries[day]++; keep(ctx, s); ctx.platform.event('board', { day: day + 1, fooled: bad, won: won ? 1 : 0 }); if (won) ctx.platform.rank.submit(s.left.reduce((a, v, i) => a + (v < 0 ? 0 : risk(THIRTY[i]) - v), 0));

  // ───────── The page ─────────
  pic(ctx, 'street', 0, 0, 0); pic(ctx, 'board', 0, 126, 2, { width: 1010, height: 470 }); pic(ctx, 'paper', 0, 152, 3, { width: 930, height: 372 }); text(ctx, 0, 310, TEXT.sheep[lang], 34, 5, { font: 'sign', color: INK }); text(ctx, 420, 310, fill(TEXT.day, lang, day + 1), 24, 5, { color: '#5b4a42', align: 'right', width: 200 }); if (bad === 0) { const a = pic(ctx, 'seal', -408, 308, 6, { width: 80, height: 80 }); a.visible = false; ctx.time.after(2.7, () => { a.visible = true; a.scaleX = a.scaleY = 2; void a.tween({ scaleX: 1, scaleY: 1 }, 0.2, 'in'); hear(ctx, 'type'); }); }
  ids.forEach((i, k) => { const c = THIRTY[i], r: Done | undefined = res.find((q) => q.i === i), x = -300 + k * 300, right = r ? !r.title : true, u = r ? r.u : Object.fromEntries(c.ops.map((o) => [o.id, o.good ?? o.start])), words = (right ? c.now : c.title)[lang], size = wide(words) > 20 ? 23 : 26; text(ctx, x, 232, words, size, 5, { font: 'sign', color: INK, width: 270 }); const p = new Plate(ctx, c, x - 118, 26, 0.34, 4, lang, s.colour[i]); p.update(u); const wrong = s.left[i] > 0, m = pic(ctx, wrong ? 'no' : 'yes', x + 128, 26, 6, { width: 48, height: 48 }); m.visible = false; ctx.time.after(2.4 + k * 0.15, () => { m.visible = true; }); });

  // ───────── The neighbours: for every fault that slipped through the one who falls for it ─────────
  const n = CROWD[day], who: { i: number; huh: boolean }[] = [], used = new Set<number>(), take = (want: number, huh: boolean): void => { let i = want; while (used.has(i)) i = (i + 5) % 12; used.add(i); who.push({ i, huh }); };
  for (const i of ids) { const c = THIRTY[i], faults = c.ops.filter((o) => o.fault !== undefined).map((o) => o.fault!), wrong = Math.max(0, s.left[i]); let k = wrong; for (const f of faults.length ? faults : [11]) take(f, k-- > 0); take(10 - (i % 3) * 3, k > 0); }
  who.slice(0, n).forEach((q, k) => { const x = (k - (n - 1) / 2) * (n > 6 ? 142 : 176), side = k < n / 2 ? -1 : 1, a = pic(ctx, `n${q.i}`, x + side * 760, -106, 8, { width: 122, height: 220 }); for (const m of ['ok', 'huh']) if (m === (q.huh ? 'huh' : 'ok')) pic(ctx, `n${q.i}_${m}`, 0, 900, 0).kill(); let walk = 0; const go = ctx.world.spawn({ x: 0, y: 0, update: (_s: Actor, dt: number) => { walk += dt; a.y = -106 + Math.abs(Math.sin(walk * 9)) * 7; } }); void a.tween({ x }, 1.5 + (k % 3) * 0.16, 'out').then(() => { go.kill(); a.y = -106; }); ctx.time.after(2.2 + k * 0.13, () => { a.setImage(`n${q.i}_${q.huh ? 'huh' : 'ok'}`); if (q.huh) { const h = pic(ctx, 'huh', x + 46, 20, 9, { width: 38, height: 50 }); void h.tween({ y: 32 }, 0.3, 'out'); hear(ctx, 'huh', 0.5, 0.9 + k * 0.05); } else hear(ctx, 'say', 0.3); }); });
  for (let k = 0; k < 3; k++) ctx.time.after(0.2 + k * 0.35, () => hear(ctx, 'step', 0.4));

  // ───────── The outcome ─────────
  const wrongOnes = ids.filter((i) => s.left[i] > 0).map((i) => (i % 3) + 1).join(lang === 'en' ? ', ' : '、'), learnt = FOLK.findIndex((_, i) => before[i] < LEARN[i] && s.learn[i] >= LEARN[i]), line = last ? TEXT.end[lang] : !won ? `${fill(TEXT.letter, lang, wrongOnes)} ${fill(TEXT.limit, lang, MAY[day])}${lang === 'en' ? '.' : '。'}` : bad ? `${fill(TEXT.pass, lang, bad)}` : TEXT.good[lang], extra = learnt >= 0 ? `${FOLK[learnt].who[lang]}: ${FOLK[learnt].say[lang]}` : ''; let menu: Menu | null = null;
  ctx.time.after(3, () => { hear(ctx, won ? 'won' : 'lost', 0.6); pic(ctx, 'plate', 0, -230, 12, { width: 1180, height: 48 }); const all = extra && !last ? `${line}   ${extra}` : line; text(ctx, ink ? -40 : 0, -228, all, fit(all, 1020, 28, 24), 13, { width: 1060 }); if (ink) { pic(ctx, 'drop', 512, -228, 13, { width: 26, height: 33 }); text(ctx, 552, -227, `+${ink}`, 29, 13, { font: 'num' }); }
    const items: Item[] = []; if (won && day < 9) items.push({ x: 380, y: -308, w: 400, h: 104, size: 38, image: 'btn_main', label: TEXT.next[lang], pick: () => ctx.goto('desk', { day: day + 1 }) }); if (won && day === 9) items.push({ x: 380, y: -308, w: 400, h: 104, size: 34, image: 'btn_main', label: TEXT.turn[lang], pick: () => ctx.goto('turns') }); if (bad) items.push({ x: won ? -20 : 380, y: -308, w: won ? 340 : 400, h: 104, size: 34, image: won ? 'btn_good' : 'btn_main', label: TEXT.again[lang], pick: () => ctx.goto('desk', { day }) }); items.push({ x: -380, y: -308, w: 320, h: 104, size: 32, image: 'btn_side', label: TEXT.back[lang], pick: () => ctx.goto('days', { at: Math.min(9, won ? day + 1 : day) }) }); menu = new Menu(ctx, items, 0); });
  ctx.world.spawn({ x: 0, y: 0, update: (_s: Actor, dt: number) => menu?.step(dt) }); rise(ctx);
}
