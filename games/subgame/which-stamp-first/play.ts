// Which Stamp Went First, one sample: look, stamp, compare, and the date stamp comes down.
import type { Actor, Ctx } from '../../../engine/api/core';
import { INKS, NIGHT } from './art';
import { CELL, Desk, LEFT, MIDDLE, TOP } from './board';
import { clamp, easeIn, easeInOut, easeOut, L, Panel, Stage } from './kit';
import { LIFTS, ONLY, SAMPLES } from './levels';
import { music, showHelp, Who } from './pieces';
import { blots, load, next, open, store } from './progress';
import { keyOf, off, shifted, picture, SIZE, under, type Sample } from './rules';
import { hear, knock } from './sounds';
import { CHAPTERS, CHAT, INK, SEEN, SHAPE } from './words';

export interface Job { n?: number; friend?: Sample }
/** The sample: middle, and the size of a square on it. */
const SX = -178, SY = 416, SQ = 36, SLEFT = SX - 4 * SQ, STOP = SY + 4 * SQ;
const HINTS: Record<number, string> = { 0: 'first1', 1: 'first2', 2: 'whole', 5: 'hollow', 16: 'oneInk' };
export const tray = (i: number, n: number): [number, number, number] => {
  if (n < 6) { const p = Math.min(166, 700 / n); return [(i - (n - 1) / 2) * p, -528, Math.min(1.16, p / 142)]; }
  const a = Math.ceil(n / 2), row = i < a ? 0 : 1, m = row ? n - a : a; return [((row ? i - a : i) - (m - 1) / 2) * 141, row ? -612 : -462, 1];
};

export function playScene(ctx: Ctx, job?: Job): void {
  const s = new Stage(ctx), n = job?.friend ? -1 : job?.n ?? 0, sample = job?.friend ?? SAMPLES[n], goal = picture(sample.hand, sample.way), extra = sample.hand.length - sample.need;
  let tries = 0, over = false, asking = false, spot = 0, crosses: Actor[] = [], told = false;
  const began = ctx.time.now;
  music(ctx);
  s.pic('bg-play', 0, 0, L.back);

  // ── What stands above the paper ──
  s.button(-300, 638, 92, 84, '', 'dark', L.hud, 'pause', () => pause(), 'i-pause');
  const name = n < 0 ? s.say('friend') : `${n + 1} / 24  ${s.pick(CHAPTERS[Math.floor(n / 6)].name)}`;
  s.sheet(-22, 638, 420, 78, L.hud, '#2a2349'); s.text(-22, 639, name, Math.min(34, 390 / s.wide(name)), '#f8f0dc', L.hud + 1);
  let purse: Actor | null = null;
  if (n >= 0) { s.sheet(274, 638, 144, 78, L.hud); s.pic('blot', 238, 638, L.hud + 1, 1.1); purse = s.text(302, 639, String(blots(load(ctx))), 36, NIGHT, L.hud + 1); }
  const said = n >= 0 && Object.keys(load(ctx).done).length % 2 && !HINTS[n] ? CHAT[n % 4] : null, who = new Who(s, said ? said[0] : n < 0 ? 3 : SEEN[n][0], 268, 516, L.desk + 1);
  s.sheet(174, 396, 344, 112, L.desk + 2); let words = s.text(174, 397, '', 30, NIGHT, L.desk + 3);
  const talk = (t: string, color = NIGHT): void => { let z = 32, f = s.fold(t, z, 318); while (z > 24 && f.split('\n').length > (z > 28 ? 2 : 3)) { z -= 2; f = s.fold(t, z, 318); } if (words.alive) words.kill(); words = s.text(174, 397, f, z, color, L.desk + 3); };
  const tools = s.button(174, 296, 344, 84, s.say('peel'), 'blue', L.hud, 'peel', () => { if (!over) desk.peel(); }, 'i-turn');

  // ── The sample, first large on the paper, then in its place ──
  const card = ctx.world.spawn({ x: 0, y: MIDDLE, image: s.art.card('s' + n + (n < 0 ? goal.join('') : ''), goal, 9), layer: L.held }), tape = s.pic('tape', SX, SY + 152, L.desk + 3);
  tape.visible = false; tape.angle = -3;
  const small = Array.from({ length: 16 }, () => { const a = s.pic('spot', 0, 0, L.desk + 3, 0.5); a.visible = false; return a; }), cursor = s.pic('spot', 0, 0, L.desk + 4, 0.56); cursor.visible = false;
  const big = ctx.world.spawn({ x: 6, y: MIDDLE - 8, image: s.art.card('b' + n + (n < 0 ? goal.join('') : ''), goal, 18), layer: L.held + 6 }); big.visible = false;

  const desk = new Desk(s, sample.hand, {
    place: tray,
    can: () => { if (desk.placed.length < sample.need) return true; hear(ctx, 'nope'); talk(s.say('tooMany'), INKS[0]); return false; },
    changed: (put) => { for (const c of crosses) c.kill(); crosses = []; if (put && desk.placed.length === sample.need) compare(); else status(); },
    ghost: (own) => small.forEach((a, k) => { a.visible = k < own.length && !asking; if (a.visible) { a.x = SLEFT + 18 + (own[k] % SIZE) * SQ; a.y = STOP - 18 - Math.floor(own[k] / SIZE) * SQ; } }),
  });
  const status = (): void => { const to = sample.need - desk.placed.length; talk(!desk.placed.length && !tries ? HINTS[n] ? s.say(HINTS[n]) : (extra ? s.say('spare') : said ? s.pick(said[1]) : s.say('whole')) : s.say('left', to)); };
  desk.locked = true; card.scaleX = card.scaleY = 1.72;
  talk(extra ? s.say('spare') : s.say(HINTS[n] ?? 'whole'));
  void s.run(0.55, (k) => { const e = easeInOut(k); card.x = SX * e; card.y = MIDDLE + (SY - MIDDLE) * e; card.scaleX = card.scaleY = 1.72 - 0.72 * easeInOut(clamp(k * 1.9, 0, 1)); }, 1.1).then(() => { card.layer = L.desk + 2; tape.visible = true; hear(ctx, 'page'); desk.locked = false; status(); if (n === 0 && !load(ctx).done[0]) desk.teach(sample.way[0]); });

  // ── The corner of the sample ──
  const cost = (): number => LIFTS[load(ctx).lifts.length] ?? 0, mine = (): number => load(ctx).lifts.find((l) => l[0] === n)?.[1] ?? -1;
  if (n > 1 && (mine() >= 0 || (cost() > 0 && blots(load(ctx)) >= cost()))) {
    const all = s.button(88, 514, 172, 124, '', 'lamp', L.desk + 1, 'corner', () => corner()), label = s.fold(s.say('corner'), 28, 150);
    tools.push(...all); tools.push(s.text(88, 534, label, label.includes('\n') ? 25 : 30, '#ffffff', L.desk + 2)); if (mine() < 0) tools.push(s.pic('blot', 66, 480, L.desk + 2, 0.8), s.text(112, 481, String(cost()), 28, '#ffffff', L.desk + 2));
  }
  const corner = (): void => {
    if (over || desk.locked) return;
    if (mine() >= 0) { lifted(mine()); return; }
    if (blots(load(ctx)) < cost()) { hear(ctx, 'nope'); talk(s.say('cornerPoor', cost()), INKS[0]); return; }
    asking = !asking; desk.locked = asking; cursor.visible = asking; spot = 27;
    if (asking) talk(s.say('cornerAsk')); else status();
  };
  const lifted = (c: number): void => {
    const at = under(sample.hand, sample.way, c), p = new Panel(s, 600, 330 + at.length * 118, '');
    p.text(0, 60 + at.length * 59, s.fold(s.say('cornerSays'), 34, 520), 34);
    at.forEach((i, k) => { const st = sample.hand[i], y = at.length * 59 - 40 - k * 118; p.add(s.pic(`face-${st.shape}-${st.color}`, -160, y, L.panel + 1, 0.8)); const t = `${k + 1}  ${s.pick(INK[st.color])}${s.pick(SHAPE[st.shape])}`; const z = Math.min(38, 330 / s.wide(t)); p.text(-60 + s.wide(t) * z / 2, y, t, z); });
    s.first = 'ok'; p.button(0, -95 - at.length * 59, 300, 92, s.say('ok'), 'red', 'ok', () => p.close());
  };
  const lift = (c: number): void => {
    if (goal[c] < 0) { hear(ctx, 'nope'); talk(s.say('cornerPaper')); return; }
    const p = load(ctx); p.lifts.push([n, c]); store(ctx, p); purse?.setText(String(blots(p)));
    asking = false; desk.locked = false; cursor.visible = false; hear(ctx, 'corner'); status(); lifted(c);
    ctx.platform.event('corner_lifted', { level: n + 1 });
  };
  let since = 0, was = [0, 0];
  s.each((dt) => {
    const p = ctx.input.pointer, c = Math.floor((p.x - SLEFT) / SQ), r = Math.floor((STOP - p.y) / SQ), on = c >= 0 && r >= 0 && c < SIZE && r < SIZE;
    since += dt;
    // Held down, the sample lies on the paper: that is the best way to compare.
    big.visible = on && p.down && !asking && !s.covered && !over && since > 1.8;
    if (ctx.input.pressed('corner') && !s.covered && n > 1) corner();
    if (!asking || s.covered) return;
    if (p.pressed && on) { lift(r * SIZE + c); return; }
    if (s.dx || s.dy) spot = clamp(Math.floor(spot / SIZE) - s.dy, 0, 7) * SIZE + clamp(spot % SIZE + s.dx, 0, 7);
    if (on && ctx.input.device === 'keys' && (p.x !== was[0] || p.y !== was[1])) spot = r * SIZE + c;
    was = [p.x, p.y];
    cursor.x = SLEFT + 18 + (spot % SIZE) * SQ; cursor.y = STOP - 18 - Math.floor(spot / SIZE) * SQ; cursor.scaleX = cursor.scaleY = ctx.time.now % 0.8 < 0.4 ? 0.56 : 0.66;
    if (ctx.input.pressed('ok')) lift(spot);
    if (ctx.input.pressed('peel')) corner();
  });

  // ── Comparing ──
  const compare = (): void => {
    const bad = off(desk.picture, goal);
    if (!bad.length) { win(); return; }
    tries++;
    hear(ctx, 'nope');
    // The whole picture only lies beside its place: that is said, and nothing is crossed out.
    const beside = shifted(desk.picture, goal);
    if (!beside) bad.forEach((c, k) => { const a = s.pic('bad', LEFT + 36 + (c % SIZE) * CELL, TOP - 36 - Math.floor(c / SIZE) * CELL, L.over + 3, 1.1); a.visible = false; crosses.push(a); void s.run(0.12, (q) => { if (a.alive) { a.visible = true; a.scaleX = a.scaleY = 1.5 - 0.4 * q; } }, 0.25 + k * 0.02); });
    talk(beside ? s.say('beside') : bad.length === 1 ? s.say('off1') : s.say('off', bad.length), INKS[0]);
    ctx.platform.event('level_fail', { level: n + 1, off: bad.length });
    if (tries >= 3 && !told) void s.wait(1.5).then(() => { if (over) return; told = true; tell(); });
  };
  const tell = (): void => {
    const st = sample.hand[sample.way[sample.way.length - 1].i], p = new Panel(s, 580, 520, '');
    p.add(new Who(s, 0, -150, 90, L.panel + 1, 1.3).a); p.add(s.ctx.world.spawn({ x: 110, y: 90, image: s.art.need('tile-on'), layer: L.panel + 1 }), s.pic(`face-${st.shape}-${st.color}`, 110, 94, L.panel + 2, 0.86));
    p.parts[p.parts.length - 2].scaleX = p.parts[p.parts.length - 2].scaleY = 1.2;
    p.text(0, -60, s.fold(s.say('tell'), 34, 500), 34); s.first = 'ok'; p.button(0, -180, 300, 92, s.say('ok'), 'red', 'ok', () => p.close());
  };

  const win = (): void => {
    over = true; desk.locked = true; for (const a of tools) if (a.alive) a.kill();
    const p = load(ctx), before = p.done[n], had = blots(p), key = keyOf(sample.hand, desk.puts), other = n >= 0 && !!p.ways[n]?.length && !p.ways[n].includes(key);
    if (n >= 0) { p.done[n] = Math.max(before ?? 0, tries ? 3 : 4); const w = p.ways[n] ??= []; if (!w.includes(key) && w.length < 2) w.push(key); store(ctx, p); }
    ctx.platform.event('level_end', { level: n + 1, tries: tries + 1, seconds: Math.round(ctx.time.now - began) });
    const all = desk.placed, got = n >= 0 ? blots(p) - had : 0;
    void (async () => {
      await s.wait(0.55);
      // The order once more, quickly, as a little tune.
      desk.show(0);
      for (let k = 1; k <= all.length; k++) { await s.wait(0.2); desk.show(k); knock(ctx, all[k - 1].st.shape); }
      await s.wait(0.35);
      // Both pictures laid on each other: one and the same.
      card.layer = L.held; tape.visible = false;
      await s.run(0.4, (k) => { const e = easeInOut(k); card.x = SX + (6 - SX) * e; card.y = SY + (MIDDLE - 8 - SY) * e; card.scaleX = card.scaleY = 1 + 0.96 * e; });
      const d = s.pic('date', 150, MIDDLE - 160, L.held + 2, 2.4); d.angle = -12; d.alpha = 0;
      await s.run(0.16, (k) => { d.alpha = k; d.scaleX = d.scaleY = 2.4 - 0.9 * easeIn(k); });
      hear(ctx, 'date'); hear(ctx, 'win', { volume: 0.7 }); who.hop(6);
      s.fx.burst({ image: s.art.need('puff'), count: 14, speed: [160, 420], life: [0.25, 0.5], size: [18, 34] }, 150, MIDDLE - 160);
      talk(s.say('same'), INKS[2]);
      if (got && purse) for (let k = 0; k < got; k++) { const b = s.pic('blot', 150, MIDDLE - 160, L.top); void s.run(0.5, (q) => { const e = easeOut(q); b.x = 150 + (238 - 150) * e; b.y = MIDDLE - 160 + (638 - MIDDLE + 160) * e; }, 0.15 + k * 0.1).then(() => { b.kill(); hear(ctx, 'tap'); purse!.setText(String(had + k + 1)); }); }
      await s.wait(0.5);
      desk.deal([]);
      s.menu = true; s.first = 'next';
      const line = n < 0 ? '' : other ? s.say('another') : tries || before ? '' : s.say('atOnce'), full = n >= 0 && (p.ways[n]?.length ?? 0) > 1, note = n < 0 ? '' : ONLY[n] ? s.say('onlyWay') : full ? s.say('twoWays') : s.say('moreWays');
      const rows = [line, note].filter(Boolean).join(s.lang === 'en' ? '. ' : s.lang === 'ja' ? '。' : '，'); s.sheet(0, -430, 660, 82, L.hud); s.text(0, -429, rows || s.say('same'), Math.min(34, 620 / s.wide(rows || s.say('same'))), NIGHT, L.hud + 1);
      const go = next(load(ctx), n), done = Object.keys(p.done).length === SAMPLES.length;
      s.button(0, -535, 420, 106, n < 0 || (go < 0 && !(done && !p.ended)) ? s.say('ok') : s.say('next'), 'red', L.hud, 'next', () => { if (n < 0) ctx.goto('own'); else if (done && !p.ended) ctx.goto('end'); else if (go < 0) ctx.goto('book', { page: Math.floor(n / 6) }); else if (Math.floor(go / 6) !== Math.floor(n / 6) && !before) ctx.goto('book', { page: Math.floor(go / 6) }); else ctx.goto('play', { n: go }); });
      s.button(-162, -644, 310, 86, s.say('again'), 'blue', L.hud, 'again', () => ctx.goto('play', job)); s.button(162, -644, 310, 86, n < 0 ? s.say('back') : s.say('book'), 'green', L.hud, 'book', () => ctx.goto(n < 0 ? 'title' : 'book', { page: Math.floor(n / 6) }));
    })();
  };

  const pause = (): void => {
    if (over) { ctx.goto('title'); return; }
    ctx.platform.mayLeave(true);
    const p = new Panel(s, 560, 690, s.say('pause')), shut = (): void => { p.close(); ctx.platform.mayLeave(false); };
    s.first = 'resume';
    ([['resume', 'red', shut], ['clear', 'blue', () => { shut(); desk.clear(); }], ['help', 'lamp', () => { p.close(); showHelp(s, () => ctx.platform.mayLeave(false)); }], ['book', 'green', () => { shut(); ctx.goto(n < 0 ? 'own' : 'book', { page: Math.floor(Math.max(0, n) / 6) }); }]] as [string, string, () => void][]).forEach(([k, c, fn], i) => p.button(0, 160 - i * 122, 440, 100, s.say(n < 0 && k === 'book' ? 'back' : k), c, k, fn));
  };
  ctx.platform.event('level_start', { level: n + 1 });
}
export const begin = (ctx: Ctx, n: number): void => { if (open(load(ctx), n)) ctx.goto('play', { n: n }); };
