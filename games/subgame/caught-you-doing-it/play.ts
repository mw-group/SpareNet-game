// A lesson: an animal does something every 1.4 seconds, and there is one thing to say about it. At a market the same with a glass of
// sand; in the last chapter without a goal, and what comes out gets a name.

import type { Actor, Ctx } from '../../../engine/api/core';
import { pic } from './art';
import { AMBER, clamp, easeOut, Heap, INK, lengthOf, LIT, PAPER, SOFT, Stage, wrap, Z } from './kit';
import { idle, Puppet, room } from './puppet';
import { OTHER, own, still, swell, TRICKS, weary, type Pose, type Way } from './rig';
import { ANIMALS, BEAT, BEGIN, EARLY, GOALS, CLAPS, LATE, Lesson, MARKETS, PEAK, dice, type Act, type Said } from './rules';
import { hear, hum } from './sounds';
import { load, markets, once, save } from './state';
import { BECAME, FAIRED, MTRICK, NAMES, PLACE, PLACEN, SAID, TRICK, WHEEL } from './words';

/** What to do: teach trick k of an animal, or market m. */
export type Task = { animal: number; k: number } | { market: number };
const GROUND = -96, STRIP = -296, LONG = 800;
const fit = (t: string, size: number, wide: number): number => Math.min(size, wide / Math.max(1, lengthOf(t, 1)));
export const sizeFor = (i: number, f: (q: Pose, e: number, t: number) => void, high = 370, wide = 360, most = 1.18): number => { const [h, w] = room(i, f, swell); return Math.min(most, high / h, wide / w); };

/** The strip of words at the top: one thing at a time. */
class Banner {
  private h = new Heap(); private until = 0; text = '';
  constructor(readonly s: Stage, readonly y = 298) { s.each(() => { if (this.until && s.ctx.time.now > this.until) this.hide(); }); }
  say(text: string, hold = 0, hot = false): void { if (this.text === text) { if (this.until) this.until = this.s.ctx.time.now + hold; return; } this.hide(); this.text = text; const z = fit(text, 34, 760); this.h.add(this.s.panel(0, this.y, lengthOf(text, z) + 70, 66, Z.hud, hot ? LIT : PAPER)); this.h.add(this.s.text(0, this.y + 1, text, z, INK, Z.hud + 2)); this.until = hold ? this.s.ctx.time.now + hold : 0; }
  hide(): void { this.h.clear(); this.text = ''; this.until = 0; }
}
/** The clicker, the bag, the girl and the treat that flies. */
class Hand {
  box: Actor; private girl: Actor; private bag: Actor; private count: Actor; private treat: Actor; private t = 9; private fly = 9; private to: [number, number] = [0, 0]; private glad = 0;
  constructor(readonly s: Stage) { const { ctx } = s; pic(ctx, 'shade', -520, -78, Z.thing - 6, 1); this.girl = pic(ctx, 'girl0', -520, 48, Z.thing - 5, 1.04); this.bag = pic(ctx, 'bag', -544, -246, Z.hud, 1.02); s.panel(-544, -262, 66, 44, Z.hud + 1, { ...PAPER, radius: 18 }); this.count = s.text(-544, -261, '', 32, INK, Z.hud + 3, { room: 80 }); this.box = pic(ctx, 'clicker', 548, -240, Z.hud, 1.06); this.treat = pic(ctx, 'treat', 0, 0, Z.effect, 1); this.treat.visible = false; s.each((dt) => this.step(dt)); }
  left(n: number): void { this.count.setText(String(Math.max(0, n))); this.bag.alpha = n > 0 ? 1 : 0.55; }
  press(): void { this.t = 0; this.box.setImage('clicker-in'); hear(this.s.ctx, 'click', { volume: 0.9 }); }
  give(to: [number, number], glad: boolean): void { this.fly = 0; this.to = to; this.glad = glad ? 0.9 : 0; this.girl.setImage('girl1'); hear(this.s.ctx, 'throw', { volume: 0.35 }); }
  private step(dt: number): void {
    this.t += dt; this.box.scaleX = this.box.scaleY = 1 + 0.06 * Math.max(0, 1 - this.t * 6); if (this.t > 0.13 && this.t - dt <= 0.13) this.box.setImage('clicker'); const was = this.fly; this.fly += dt / 0.42; this.treat.visible = this.fly < 1; const k = this.fly, x0 = -455, y0 = 90;
    if (k < 1) { this.treat.x = x0 + (this.to[0] - x0) * k; this.treat.y = y0 + (this.to[1] - y0) * k + 150 * k * (1 - k); this.treat.angle = k * 360; } else if (was < 1) hear(this.s.ctx, 'crunch', { volume: 0.5 }); this.glad -= dt; if (k > 1 && this.glad <= 0 && was < 9) { this.fly = 9; this.girl.setImage('girl0'); }
  }
}
/** The strip of mud: what it usually does, what it just did, where to. */
class Mud {
  private dark: Actor; private light: Actor; private far: Actor | null = null; private figs: Puppet[] = []; private seen = 0; private x = 0;
  constructor(readonly s: Stage, readonly goal: number, animal: number, f: (q: Pose, a: number, e: number, t: number) => void, m: number, ruler: boolean) {
    const { ctx } = s; pic(ctx, 'mud', 0, STRIP, Z.hud - 3, 0.92); pic(ctx, 'flag', this.at(goal) + 12, STRIP + 42, Z.hud - 1, 0.95); this.x = this.at(m); if (ruler) { this.far = pic(ctx, 'print-f', 0, STRIP, Z.hud - 2, 1.1); this.far.visible = false; } this.dark = pic(ctx, 'print', this.x, STRIP - 2, Z.hud + 1, 1.05); this.light = pic(ctx, 'print-l', 0, STRIP, Z.hud, 1.05); this.light.alpha = 0;
    const z = Math.min(0.4, sizeFor(animal, (q, e, t) => f(q, 1, e, t), 128, 84, 0.4)); [0.1, 0.32, 0.55, 0.78].forEach((a) => { const p = new Puppet(ctx, animal, this.at(goal * a), STRIP + 34, z, Z.hud - 9, 4, false), q = still(); q.hand = 1; f(q, a, 1, PEAK); p.show(q); this.figs.push(p); }); const p = new Puppet(ctx, animal, this.at(goal) + 66, STRIP + 34, z, Z.hud - 9, 4, false), q = still(); q.hand = 1; f(q, 1, 1, PEAK); p.show(q); this.figs.push(p);
    s.each((dt) => { if (this.gone) return; this.x += (this.at(this.m) - this.x) * Math.min(1, dt * 6); this.dark.x = this.x; this.seen -= dt; this.light.alpha = clamp(this.seen * 1.6, 0, 1); }); this.m = m;
  }
  m = 0; private gone = false;
  at(v: number): number { return -LONG / 2 + (LONG * clamp(v / (this.goal * 1.17), 0, 1)); }
  just(x: number): void { this.light.x = this.at(x); this.light.y = STRIP + 1; this.seen = 1.5; }
  reach(v: number): void { if (this.far && v > 0) { this.far.visible = true; this.far.x = this.at(v); } }
  clear(): void { this.gone = true; for (const p of this.figs) p.kill(); this.figs = []; this.dark.kill(); this.light.kill(); this.far?.kill(); }
}
const back = (s: Stage, go: () => void): void => { s.onBack = go; s.button({ x: -572, y: 306, w: 100, h: 74, label: '<', size: 40, layer: Z.hud, tag: 'back', go: go }); };

export function playScene(ctx: Ctx, data?: unknown): void {
  const task = (data as Task | undefined) ?? { animal: 0, k: 0 }, g = load(ctx), s = new Stage(ctx), fair = 'market' in task ? task.market : -1, M = fair >= 0 ? MARKETS[fair] : null, i = M ? M.animal : (task as { animal: number }).animal, k = 'k' in task ? task.k : 0, slot = i * 3 + k, goal = M ? M.goal : GOALS[k];
  const trick = TRICKS[i][M ? marketTrick(fair) : k], start = M ? g.fairAt[fair] : g.habit[slot], lesson = new Lesson(ANIMALS[i], goal, dice((Date.now() ^ (slot * 7919)) >>> 0), start, M?.wild ?? 1, M?.sand ?? 0), first = !g.told.includes('first') && !M && slot === 0;
  const act = (q: Pose, a: number, e: number, t: number): void => { if (i === 7 && !q.hand) q.hand = 1; trick(q, a, e, t); }, size = sizeFor(i, (q, e, t) => act(q, 1, e, t));
  if (M) { pic(ctx, 'fair' + fair, 0, 0, Z.back); const c = pic(ctx, 'crowd', 0, -30, Z.back + 2, 1); s.each(() => { c.y = -26 + 4 * Math.sin(ctx.time.now * 2.2); }); } else { pic(ctx, 'yard', 0, 0, Z.back); pic(ctx, 'cloth', 0, -190, Z.back + 2, 1); }
  const pup = new Puppet(ctx, i, 0, GROUND, size, Z.thing), hand = new Hand(s), mud = new Mud(s, goal, i, act, lesson.m, g.owns.includes('ruler')), say = new Banner(s), amb = hum(ctx, M ? ['amb-fair', ...(fair === 5 ? ['amb-gong'] : fair === 4 ? ['amb-snip'] : fair === 6 || fair === 7 ? ['amb-water'] : [])] : ['amb-yard']); hand.left(lesson.treats); hand.box.state.lesson = lesson; ctx.platform.mayLeave(false);
  let on = !M && !first, over = false, now = 0, face: Said | '' = '', faceT = 0, dropped = false, tells: Record<string, number> = {}, replay = 0, lead = first ? 1 : 0, show: { a: number; t: number; slow: number } | null = null; s.busy = true;
  const leave = (): void => { amb.stop(); save(ctx); ctx.goto('yard', { animal: i }); };
  back(s, () => { if (over || !on) { leave(); return; } const was = on; on = false; s.busy = false; void s.ask(s.say('pause'), s.say('pauseN'), [s.say('stay'), s.say('leave')], 0).then((v) => { if (v) { keepHabit(); leave(); } else { on = was; s.busy = true; } }); });
  const keepHabit = (): void => { if (M) g.fairAt[fair] = Math.max(g.fairAt[fair], BEGIN + (lesson.m - BEGIN) / 2); else g.habit[slot] = lesson.m; save(ctx); };
  // The name of the trick, small, beside the back button; the glass at a market.
  const label = s.line(M ? MTRICK[fair] : TRICK[slot]), lz = fit(label, 30, 240); if (!M) { s.panel(-572, 232, Math.max(120, lengthOf(label, lz) + 40), 52, Z.hud, PAPER).x = -640 + 24 + Math.max(120, lengthOf(label, lz) + 40) / 2; s.text(-640 + 24 + Math.max(120, lengthOf(label, lz) + 40) / 2, 233, label, lz, INK, Z.hud + 2); }
  let sand: Actor | null = null, heap: Actor | null = null, secs: Actor | null = null; if (M) { pic(ctx, 'glass', 566, 250, Z.hud, 1); sand = pic(ctx, 'sand', 566, 283, Z.hud + 1, 1); heap = pic(ctx, 'sand', 566, 217, Z.hud + 1, 1); heap.angle = 180; secs = s.text(566, 146, String(M.sand), 30, INK, Z.hud + 3, { room: 100 }); s.panel(566, 145, 84, 44, Z.hud, PAPER); }
  // ───────── the click ─────────
  const tell = (key: string, most = 3, hold = 3): void => { tells[key] = (tells[key] ?? 0) + 1; if (tells[key] <= most) say.say(s.say(key), hold); };
  const click = (): void => {
    if (!on || over || show) return; const sent = lesson.rest > 0; hand.press(); if (sent) return; const said = lesson.click(); if (!said || said === 'early') return; hand.left(lesson.treats); face = said; faceT = 1.1; const good = said === 'better' || said === 'usual' || said === 'small', [mx, my] = pup.mouth(); hand.give([mx, my], good); mud.m = lesson.m; mud.reach(lesson.far);
    const sign = good ? (said === 'better' ? 'star' : 'heart') : 'query'; { const a = pic(ctx, sign, mx + 70 * size, my + 60 * size, Z.effect + 2, good ? 1.2 : 1.4); void s.run(0.8, (v) => { a.y = my + 60 * size + 46 * easeOut(v); a.alpha = v < 0.6 ? 1 : (1 - v) / 0.4; }).then(() => a.kill()); }
    hear(ctx, said === 'better' ? 'yes' : good ? 'so' : 'huh', { volume: 0.5 }); if (said === 'other') tell('other' + (lesson.act.other || ''), 1); else if (said === 'late') tell('late'); else if (said === 'worse') tell('worse', 2); else if (said !== 'better' && said !== 'usual') tell(said, 3);
    if (lead > 0) { lead++; if (lead >= 5) { lead = 0; once(ctx, g, 'first'); say.say(s.say('print'), 6); } } ctx.platform.event('click', { said: said, animal: ANIMALS[i].id }); if (lesson.done) void finish();
  };
  s.onGround = (x, y) => { if (!(x < -520 && y > 260)) click(); };
  // ───────── the first minute: it looks, and everything waits for the finger ─────────
  let finger: Actor | null = null; const opening = (): void => { const a: Act = { x: lead === 1 ? 24 : 22 + lead * 4, other: -1, hand: false, big: false }; lesson.act = a; }; if (first) { opening(); on = true; say.say(s.say('watch')); }
  const waitFor = (): boolean => { if (!(lead >= 2 && lead <= 4) || lesson.clicked) return false; if (lesson.t >= PEAK - 0.05) { if (!finger) { finger = pic(ctx, 'pointer', 548, -170, Z.effect + 5, 1.3); say.say(s.say(ctx.input.device === 'touch' ? 'first' : ctx.input.device === 'pad' ? 'firstP' : 'firstK'), 0, true); } finger.y = -176 + 10 * Math.sin(ctx.time.now * 5); return true; } return false; };
  // ───────── every frame ─────────
  const pose = (dt: number): void => {
    const q = still(); if (show) { show.t += dt * show.slow; act(q, show.a, swell(show.t), show.t); if (show.a >= 1) q.eyes = q.eyes === 'open' ? 'glad' : q.eyes; pup.show(idle(q, i, now, 1)); return; }
    if (lesson.rest > 0 && !over) { const r = lesson.rest, out = lesson.why === 'bored' ? clamp((6 - r) / 1.6, 0, 1) * clamp(r / 1.4, 0, 1) : 0; if (lesson.why === 'bored') { q.x = 430 * easeOut(out); q.yaw = r > 1.4 ? (out < 1 ? 0.28 : 0.42) : -0.2; q.ll = out > 0 && out < 1 ? 22 * Math.sin(now * 12) : 0; q.lr = -q.ll; if (r < 3 && r > 1.4) q.yaw = 0; } else { q.low = i === 7 ? 20 : 26 * clamp((6 - r) * 2, 0, 1) * clamp(r * 2, 0, 1); q.eyes = 'shut'; q.sq = 0.97; } pup.show(idle(q, i, now)); return; }
    const e = over ? 0 : swell(lesson.t), a = lesson.act, b = clamp((lesson.bored - 0.45) / 0.5, 0, 1); q.hand = a.hand ? -1 : 1; if (over) act(q, 0, 0, 0); else if (a.other >= 0) { act(q, 0, 0, 0); const base = q.x; OTHER[a.other](q, 1, e, lesson.t); q.x = base; } else act(q, clamp(a.x / goal, 0.03, 1.12), e, lesson.t); weary(i, q, b * (1 - e), now);
    if (faceT > 0) { faceT -= dt; if (e < 0.6 || a.other < 0) q.eyes = face === 'better' || face === 'usual' ? 'glad' : face === 'scared' ? 'odd' : face === 'other' || face === 'late' || face === 'puzzled' || face === 'hand' ? 'odd' : q.eyes; if (face === 'scared') { q.y += 26 * Math.max(0, Math.sin((1.1 - faceT) * 8)) * (faceT > 0.7 ? 1 : 0); q.tail += 40; } if (face === 'puzzled') q.tilt += 14 * clamp(faceT, 0, 1); if (face === 'lazy') { q.low += 26 * clamp(faceT, 0, 1); q.ll += 50 * clamp(faceT, 0, 1); q.lr += 50 * clamp(faceT, 0, 1); } if ((face === 'other' || face === 'late') && e < 0.5) q.hy -= 12 * clamp(faceT, 0, 1); }
    pup.show(idle(q, i, now, lesson.act.other < 0 && lesson.act.x > lesson.m + 0.3 * lesson.sd && i === 0 ? 1 : 0));
  };
  s.each((dt) => {
    now += dt; if (s.deep) return; if (on && s.busy && (ctx.input.pressed('hold') || ctx.input.pressed('ok'))) click(); if (s.busy && ctx.input.pressed('book')) void slow();
    if (on && !over && !show && !waitFor()) {
      finger?.kill(); finger = null; const news = lesson.step(Math.min(dt, 0.1)), a = lesson.act;
      if (lead === 1 && lesson.t >= PEAK && !lesson.clicked) click();
      if (!dropped && lesson.rest <= 0 && lesson.t > PEAK - 0.14) { dropped = true; if (a.other < 0) mud.just(a.x); hear(ctx, a.other >= 0 ? 'o' + a.other : 'act', { volume: a.other >= 0 ? 0.35 : 0.3, rate: a.other >= 0 ? 1 : 0.8 + 0.5 * clamp(a.x / goal, 0, 1.1) }); }
      if (news === 'act' || news === 'back') { dropped = false; hand.left(lesson.treats); if (lead > 0 && lead < 5) opening(); if (lesson.a.patience - lesson.quiet <= 2) tell('less', 4, 2.4); } if (news === 'bored') { mud.m = lesson.m; hear(ctx, 'steps', { volume: 0.4 }); say.say(s.say('away'), 5); } if (news === 'empty') { mud.m = lesson.m; say.say(s.say('empty'), 5); hand.left(0); } if (news === 'out') void ranOut();
      if (sand && heap && secs && M) { const v = clamp(1 - lesson.time / M.sand, 0, 1); sand.scaleX = sand.scaleY = Math.sqrt(v); sand.y = 283 - 33 * (1 - Math.sqrt(v)) + 0; heap.scaleX = heap.scaleY = Math.sqrt(1 - v); heap.y = 188 + 33 * Math.sqrt(1 - v); const n = Math.ceil(M.sand - lesson.time), was = secs.state.n; if (was !== n) { secs.state.n = n; secs.setText(String(Math.max(0, n))); if (n <= 10 && n > 0) hear(ctx, 'tick', { volume: 0.4 }); } }
    }
    pose(dt);
  });
  // ───────── the slow book ─────────
  const slow = async (): Promise<void> => {
    if (!g.owns.includes('book') || !on || over || show || replay) return; if (!lesson.last) { say.say(s.say('slowNo'), 2); return; } replay = 1; on = false; const { act: a, at } = lesson.last, h = new Heap(), w = 520, px = (t: number): number => -w / 2 + (w * t) / BEAT; say.say(s.say('slow'), 0); h.add(s.panel(0, 226, w + 40, 46, Z.hud, PAPER)); h.add(s.box((px(PEAK - EARLY) + px(PEAK + LATE)) / 2, 226, (w * (EARLY + LATE)) / BEAT, 26, AMBER, Z.hud + 1, 8)); const run = h.add(s.box(px(0), 226, 6, 34, INK, Z.hud + 2, 3)), hit = h.add(pic(ctx, 'clicker', px(PEAK + at), 226, Z.hud + 3, 0.34)); void hit; let done = false; const f = (t: number): void => { const q = still(); q.hand = a.hand ? -1 : 1; if (a.other >= 0) { act(q, 0, 0, 0); OTHER[a.other](q, 1, swell(t), t); } else act(q, clamp(a.x / goal, 0.03, 1.12), swell(t), t); pup.show(q); run.x = px(t); if (!done && t >= PEAK + at) { done = true; hand.press(); } };
    show = { a: 0, t: 0, slow: 0 }; s.each(() => undefined); await s.run(3.4, (v) => f(v * BEAT)); h.clear(); say.hide(); show = null; replay = 0; on = true;
  };
  if (g.owns.includes('book')) { const b = s.button({ x: 548, y: -118, w: 96, h: 84, label: '', layer: Z.hud + 4, tag: 'book', go: () => void slow() }); pic(ctx, 'book', 548, -114, Z.hud + 7, 0.86); void b; }
  // ───────── ends ─────────
  const ranOut = async (): Promise<void> => { over = true; on = false; keepHabit(); hear(ctx, 'sand', { volume: 0.6 }); say.hide(); await s.wait(0.6); hear(ctx, 'clap', { volume: 0.5 }); ctx.platform.event('level_fail', { market: fair, reached: Math.round(lesson.m) }); end(s.say('over'), s.say('overN'), 0); };
  const finish = async (): Promise<void> => {
    over = true; on = false; const a = clamp(lesson.act.x / goal, 0.4, 1); if (M) { g.fairs[fair] = true; } else { g.knows[slot] = true; g.habit[slot] = goal; } save(ctx); ctx.platform.event('level_complete', { level: M ? 'market' + fair : ANIMALS[i].id + k, seconds: Math.round(lesson.time) }); say.hide(); await s.wait(0.35);
    show = { a: a, t: 0, slow: 0.55 }; hear(ctx, 'glow', { volume: 0.5 }); await s.wait(BEAT / 0.55); say.say(s.say(M ? 'won' : 'knows'), 0, true); hear(ctx, M ? 'clap' : 'cheer', { volume: 0.7 }); hear(ctx, `w${i}-${M ? 2 : k}`, { volume: 0.55 }); for (let n = 0; n < 2; n++) { show = { a: 1, t: 0, slow: 0.95 }; for (let j = 0; j < 5; j++) { const v = pic(ctx, j % 2 ? 'star' : 'heart', (j - 2) * 120, 60, Z.effect, 0.9); void s.run(1.1, (u) => { v.y = 60 + 190 * easeOut(u) - (j % 2) * 30; v.alpha = 1 - u * u; }, j * 0.08).then(() => v.kill()); } await s.wait(BEAT / 0.95); }
    show = null; say.hide(); end(s.line(M ? FAIRED[fair] : SAID[slot]), '', M ? 10 : CLAPS[k]);
  };
  const end = (head: string, note: string, got: number): void => {
    s.busy = false; mud.clear(); const z = fit(head, 36, 840), t = note ? wrap(note, 28, 820) : '', y = -250; s.panel(0, y + 24, 1010, note ? 200 : 186, Z.menu, PAPER); s.text(0, y + 84, head, z, INK, Z.menu + 2); if (t) s.text(0, y + 44, t, 28, SOFT, Z.menu + 2);
    if (got) { for (let j = 0; j < got; j++) { const c = pic(ctx, 'clap', (j - (got - 1) / 2) * 52, y + 200, Z.menu + 3, 0.1); void s.run(0.25, (v) => { c.scaleX = c.scaleY = 0.1 + 0.9 * easeOut(v); }, 0.1 + j * 0.07); } hear(ctx, 'clap', { volume: 0.4 }); }
    const again = M && !got, nk = !M && got ? (k < 2 && !g.knows[slot + 1] ? k + 1 : -1) : -1, ms = markets(g); const go = (d: Task) => (): void => { amb.stop(); ctx.goto('play', d); };
    if (again) s.button({ x: 180, y: y - 18, w: 340, h: 84, label: s.say('again'), size: 34, main: true, layer: Z.menu + 3, tag: 'go', go: go({ market: fair }) }); else if (nk > 0) s.button({ x: 180, y: y - 18, w: 400, h: 84, label: s.line(TRICK[i * 3 + nk]), size: 34, main: true, layer: Z.menu + 3, tag: 'go', go: go({ animal: i, k: nk }) }); else if (ms.length) s.button({ x: 180, y: y - 18, w: 440, h: 84, label: s.say('fair', s.line(PLACE[ms[0]])), size: 32, main: true, layer: Z.menu + 3, tag: 'go', go: go({ market: ms[0] }) });
    const only = !again && nk <= 0 && !ms.length; s.button({ x: only ? 0 : -250, y: y - 18, w: 300, h: 84, label: s.say('yard'), size: 34, main: only, layer: Z.menu + 3, tag: 'yard', go: leave }); s.lead(only ? 'yard' : 'go'); s.onBack = leave;
  };
  if (M) { // The market opens with who, what and where, on a card under the paws, so that nothing covers the animal.
    s.busy = false; const h = new Heap(), a = s.say('fair', s.line(PLACE[fair])), b = `${s.line(NAMES[i])}: ${label}`; h.add(s.panel(0, -170, 900, 134, Z.menu, PAPER)); h.add(s.text(0, -129, a, fit(a, 36, 820), INK, Z.menu + 2, { font: 'title' })); h.add(s.text(0, -172, b, fit(b, 30, 820), INK, Z.menu + 2)); const p = s.line(PLACEN[fair]); h.add(s.text(0, -211, p, fit(p, 26, 820), SOFT, Z.menu + 2)); hear(ctx, 'bell', { volume: 0.5 });
    const b1 = s.button({ x: 0, y: -290, w: 440, h: 100, label: s.say('begin'), size: 38, main: true, layer: Z.menu + 3, tag: 'go', go: () => { h.clear(); b1.kill(); s.busy = true; on = true; say.say(s.say('sand'), 3); } }); s.lead('go');
  } else if (!first) { if (once(ctx, g, 'better')) say.say(s.say('better'), 6); else if (i === 7 && k === 0) say.say(s.say('hand').split('! ')[1] ?? s.say('hand'), 5); }
}
/** Which of an animal's poses belongs to a market: the dog and the cat have two of them. */
const marketTrick = (m: number): number => (m === 3 || m === 9 ? 4 : 3);

// ───────── tricks with names of their own ─────────
export function ownScene(ctx: Ctx, data?: unknown): void {
  const d = (data as { animal: number; prop: number } | undefined) ?? { animal: 0, prop: 0 }, g = load(ctx), s = new Stage(ctx), i = d.animal, rnd = dice(Date.now() >>> 0), bell = (): number => (rnd() + rnd() + rnd() - 1.5) * 0.62; pic(ctx, 'yard', 0, 0, Z.back); pic(ctx, 'cloth', 0, -190, Z.back + 2, 1);
  const f = (q: Pose, v: Way, e: number, t: number): void => { q.hand = 1; own(d.prop, i, q, v, e, t); if (i === 7) q.up = 0.6 * e; }, size = Math.min(1.05, sizeFor(i, (q, e, t) => f(q, [1, 0, 1, 0], e, t), 400, 380)), pup = new Puppet(ctx, i, -40, GROUND - 24, size, Z.thing), hand = new Hand(s), say = new Banner(s), amb = hum(ctx, ['amb-yard']); const m: Way = [0.16, 0, 0, 0]; let act: Way = [0.2, 0, 0, 0], other = -1, t = 0, left = 14, clicked = false, on = true, now = 0, heard = false, faceT = 0; s.busy = true; hand.left(left); say.say(s.say('nameN'), 7);
  const next = (): void => { const n = Math.floor(rnd() * 4); act = m.map((v, j) => clamp(v + bell() * (j === n ? 1.3 : 0.45) + (j === n ? 0.1 : 0), 0, 1)) as unknown as Way; other = rnd() < 0.18 ? Math.floor(rnd() * 4) : -1; clicked = false; heard = false; t = 0; };
  const leave = (): void => { amb.stop(); ctx.goto('make', { animal: i }); }; back(s, leave);
  const click = (): void => { if (!on || clicked || t < PEAK - EARLY || left <= 0) { if (on) hand.press(); return; } clicked = true; hand.press(); left--; hand.left(left); hand.give(pup.mouth(), true); faceT = 1; hear(ctx, 'yes', { volume: 0.45 }); if (other < 0) for (let j = 0; j < 4; j++) m[j] += (act[j] - m[j]) * 0.55; }; s.onGround = (x, y) => { if (!(x < -520 && y > 260)) click(); };
  s.each((dt) => { now += dt; if (on && (ctx.input.pressed('hold') || ctx.input.pressed('ok'))) click(); t += Math.min(dt, 0.1); const q = still(); if (!heard && t > PEAK - 0.14) { heard = true; if (on) hear(ctx, other >= 0 ? 'o' + other : 'act', { volume: 0.3, rate: 0.9 + act[2] * 0.4 }); } if (t >= BEAT) { if (on && left <= 0) { on = false; void name(); } if (on) next(); else { t = 0; act = m; other = -1; } } if (other >= 0) { f(q, [0, 0, 0, 0], 0, t); OTHER[other](q, 1, swell(t), t); } else f(q, act, swell(t), t); if (faceT > 0) { faceT -= dt; if (q.eyes === 'open') q.eyes = 'glad'; } pup.show(idle(q, i, now)); });
  const name = async (): Promise<void> => {
    s.busy = false; amb.stop(); say.hide(); await s.wait(0.5); hear(ctx, 'cheer', { volume: 0.5 }); const big = m.indexOf(Math.max(...m)), sum = Math.max(...m), text = sum < 0.4 ? s.say('nothing') : s.line(BECAME[i === 0 ? d.prop : i === 3 ? 5 + d.prop : 10 + big]); say.say(text); const w: [number, number, number] = [Math.floor(rnd() * 10), d.prop, Math.floor(rnd() * 10)], h = new Heap(); s.panel(0, -238, 1130, 214, Z.menu, PAPER); const head = s.say('wheel'); s.text(0, -156, head, fit(head, 30, 700), SOFT, Z.menu + 2);
    const draw = (): void => { h.clear(); w.forEach((v, j) => { const x = -376 + j * 250, l = s.line(WHEEL[j][v]); h.add(s.button({ x: x, y: -232, w: 236, h: 92, label: l, size: 36, main: true, layer: Z.menu + 3, tag: 'w' + j, go: () => { w[j] = (w[j] + 1) % 10; hear(ctx, 'wheel', { volume: 0.4 }); draw(); s.lead('w' + j); } })); }); }; draw(); if (g.album.length >= 12) s.text(-126, -312, s.say('full'), fit(s.say('full'), 26, 740), SOFT, Z.menu + 2);
    s.button({ x: 408, y: -240, w: 250, h: 100, label: s.say('keep'), size: 34, main: false, layer: Z.menu + 3, tag: 'keep', go: () => { g.album.push({ animal: i, prop: d.prop, way: [...m] as Way, words: w }); if (g.album.length > 12) g.album.shift(); save(ctx); hear(ctx, 'buy', { volume: 0.6 }); ctx.platform.event('trick_named', { animal: ANIMALS[i].id, prop: d.prop }); ctx.goto('album', { at: g.album.length - 1 }); } }); s.lead('w0');
  };
}
