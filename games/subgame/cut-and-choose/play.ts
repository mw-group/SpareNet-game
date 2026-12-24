// You Cut, I Choose, one visit: cutting, choosing, eating, what can be seen while they eat, the turned cards.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CHERRY, KIND, MILK, PEOPLE, PLUM, type Mood } from './art';
import { Board, CY } from './board';
import { sketch } from './cake';
import { accuracy, cutter, even, GUESTS, guess, lay, mine, order, pair, seen, taste, type Guest, type Note } from './guests';
import { clamp, easeBack, easeInOut, L, mix, Panel, Stage } from './kit';
import { showHelp } from './pieces';
import { finished, load, pay, store } from './progress';
import { bestCuts, counts, dice, eating, guestCuts, inside, learn, worth, type Cake, type Cut, type Shape, type Taste } from './rules';
import { hear, music } from './sounds';
import { GUEST } from './words';

export interface Visit { guest?: number; pair?: [number, number]; shape?: number }
const SHAPES: Shape[] = ['round', 'square', 'ring', 'roll'];

/** The people behind the table: where they sit, how large, which face. */
export class People {
  readonly x: number[]; readonly k: number; private s: Stage; private who: number[]; private a: Actor[]; private feel: Mood[];
  constructor(s: Stage, who: number[], size = 0) {
    this.s = s; this.who = who; const n = who.length; this.k = size || (n === 1 ? 0.9 : n === 2 ? 0.8 : 0.68); this.x = n === 1 ? [0] : n === 2 ? [-165, 165] : [-225, 0, 225]; this.feel = who.map(() => 'calm');
    this.a = who.map((w, i) => { const a = s.pic(`who-${w}-calm`, this.x[i], 268 + 175 * this.k, L.guest, this.k); s.each(() => { if (a.alive) a.scaleY = this.k * (1 + 0.008 * Math.sin(s.ctx.time.now * 1.7 + i * 2)); }); for (const m of ['yum', 'meh']) s.art.need(`who-${w}-${m}`); return a; });
  }
  mouth(): number { return 268 + 139 * this.k; }
  mood(i: number, m: Mood): void { if (this.feel[i] === m) return; this.feel[i] = m; this.a[i].setImage(`who-${this.who[i]}-${m}`); }
  async nod(i: number): Promise<void> { const y = this.a[i].y; await this.s.run(0.3, (k) => { this.a[i].y = y - 10 * Math.sin(k * Math.PI); }); }
  /** Words of a guest on the table below. */
  async speak(i: number, line: string, span = 0): Promise<void> {
    const s = this.s, w = 600, size = 38, text = s.fold(line, size, w - 90), n = text.split('\n').length, h = 74 + n * 50, y = 200 - h / 2, all = [s.sheet(0, y, w, h, L.held, MILK), s.pic('tail', this.x[i], y + h / 2 + 10, L.held, 1), s.text(0, y, text, size, PLUM, L.held + 1)]; hear(s.ctx, 'yum', { volume: 0.35, rate: 0.8 + (this.who[i] % 5) * 0.12 }); void this.nod(i);
    let gone = false; const shut = (): void => { gone = true; }; all[0].onTap(shut); await s.run(0.25, (k) => { for (const a of all) a.alpha = k; }); await new Promise<void>((done) => { let t = 0; const end = span || 1.6 + line.length * (s.lang === 'en' ? 0.03 : 0.06); let over = false; s.each((dt) => { if (over || s.covered) return; t += dt; if (t > end || gone || t > 0.3 && s.ctx.input.pressed('ok')) { over = true; done(); } }); }); for (const a of all) a.kill();
  }
}

/** The numbers of a taste as a strip: a picture and a number for every kind. */
export function strip(s: Stage, y: number, label: string, t: Taste, kinds: number[], color = MILK): Actor[] {
  const all = [s.sheet(0, y, 690, 70, L.hud, color), s.text(-288, y, label, Math.min(32, 96 / s.wide(label)), PLUM, L.hud + 1)], w = 570 / kinds.length;
  kinds.forEach((k, i) => { const x = -225 + (i + 0.5) * w; all.push(s.pic('bit-' + k, x - 24, y, L.hud + 1, 0.6), s.sign(x + 26, y, String(Math.round(t.w[k])), 44, PLUM, L.hud + 1)); }); return all;
}

export function playScene(ctx: Ctx, data?: Visit): void {
  const s = new Stage(ctx), p = load(ctx), n = data?.guest ?? 0, two = data?.pair, g: Guest = two ? pair(two[0], two[1]) : GUESTS[n], key = two ? `p${two[0]}-${two[1]}` : String(n), visit = p.visits[key] ?? 0, first = !two && n === 0 && visit === 0, people = g.w.length + 1, times = people === 2 ? 1 : people === 3 ? 1.5 : 2;
  const T = lay(two ? 40 + two[0] * 15 + two[1] : n, visit % 12, g, data?.shape ? SHAPES[data.shape] : undefined), me = mine(g), kinds = g.kinds, who = two ? [PEOPLE[two[0]][0], PEOPLE[two[1]][0]] : PEOPLE[n], has = (t: number): boolean => p.pack.includes(t), notes = p.notes[key] ??= g.w.map(() => []); while (notes.length < g.w.length) notes.push([]);
  music(ctx); ctx.world.spawn({ x: 0, y: 0, layer: L.back, image: s.art.cloth(two ? 3 : n) }); const crowd = new People(s, who), board = new Board(s); let believed: Taste = g.knows ? me : even(g), done = false;
  const got: number[] = [], theirs: number[] = [], log: { c: Cake; cuts: Cut[]; mine: number; best: Cut[] | null; keep: number }[] = [], page = (i: number): number => g.moody ? Math.min(2, Math.floor(i / 2)) : 0;
  const seenBy = (w: number, i: number): Note[] => notes[w].filter((q) => q.page === page(i)), believe = (w: number, i: number): Taste => guess(seenBy(w, i).map((q) => g.hide === 2 ? { ...q, first: -1, second: undefined } : q), me.plain);
  ctx.platform.event('level_start', { guest: n, visit: visit, pair: !!two });

  // ── Above: how well I ate, what is enough, how many cakes ──
  s.sheet(-50, 640, 590, 112, L.hud); s.button(304, 642, 88, 88, '', 'dark', L.hud + 1, 'pause', () => pause(), 'i-pause');
  const word = s.say(g.exact ? 'exact' : 'meal'), unit = g.exact ? '%' : '', goalW = s.say('goal', Math.round(T.goal * 10) / 10 + unit); s.text(-245, 660, word, Math.min(32, 150 / s.wide(word)), PLUM, L.hud + 1); const scoreT = s.sign(-85, 660, '-', 54, CHERRY, L.hud + 1); s.text(120, 660, goalW, Math.min(32, 220 / s.wide(goalW)), PLUM, L.hud + 1);
  const bw = 520, bx = (v: number): number => -50 - bw / 2 + clamp((v - (g.exact ? 0 : 30)) / (g.exact ? 100 : 60), 0, 1) * bw; ctx.world.spawn({ x: -50, y: 612, layer: L.hud + 1, shape: { kind: 'rect', width: bw + 8, height: 20, color: PLUM, radius: 10 } }); const fill = ctx.world.spawn({ x: 0, y: 612, layer: L.hud + 2, shape: { kind: 'rect', width: bw, height: 12, color: '#f7b52e', radius: 6 } }); fill.visible = false; ctx.world.spawn({ x: bx(T.goal), y: 612, layer: L.hud + 3, shape: { kind: 'rect', width: 8, height: 34, color: CHERRY, radius: 4 } });
  const mean = (a: number[]): number => a.reduce((q, v) => q + v, 0) / Math.max(1, a.length), meter = (from: number, to: number): Promise<void> => s.run(0.5, (k) => { const v = mix(from, to, easeInOut(k)), a = bx(g.exact ? 0 : 30), b = bx(v); fill.visible = b > a + 4; fill.scaleX = Math.max(0.01, (b - a) / bw); fill.x = (a + b) / 2; scoreT.setText((Math.round(v * 10) / 10).toFixed(g.exact ? 0 : 1) + unit); });
  const dots = T.cakes.map((_, i) => s.pic('cake-no', (i - (T.cakes.length - 1) / 2) * 50, 562, L.hud, 0.85));

  // ── Below: my own taste, what was seen of the others, one line of help ──
  strip(s, -388, s.say('me'), me, kinds); const room = people === 4 ? 54 : people === 2 ? 74 : 62; let slips: Actor[] = [];
  const note = (i: number): void => {
    for (const a of slips) a.kill(); slips = []; g.w.forEach((_, w) => {
      const list = seenBy(w, i); if (!notes.some((q) => q.length)) return; const y = (people === 4 ? -455 : -462) - w * room, wide = 570 / kinds.length, est = p.book > 0 && list.length ? believe(w, i) : null; slips.push(s.sheet(0, y, 690, room - 6, L.hud, '#e9def2')); const face = s.pic(`who-${who[w]}-calm`, -300, y + 4, L.hud + 1, 0.2); slips.push(face);
      kinds.forEach((k, j) => { const x = -225 + (j + 0.5) * wide, a = list.filter((q) => q.first === k).length, b = list.filter((q) => q.second === k).length, r = list.some((q) => q.rim === k), pic = s.pic('bit-' + k, x - 38, y, L.hud + 1, 0.46); slips.push(pic);
        if (est) { slips.push(ctx.world.spawn({ x: x + 20, y: y - 15, layer: L.hud + 1, shape: { kind: 'rect', width: 66, height: 12, color: '#c9b5dc', radius: 6 } })); const u = Math.max(5, 66 * est.w[k] / 9); slips.push(ctx.world.spawn({ x: x + 20 - 33 + u / 2, y: y - 15, layer: L.hud + 2, shape: { kind: 'rect', width: u, height: 12, color: CHERRY, radius: 6 } })); }
        const up = est ? 8 : 0, m = Math.min(3, a); if (r) slips.push(s.pic('rim', x + 20, y + up, L.hud + 2, 0.42)); else { for (let h = 0; h < m; h++) slips.push(s.pic('heart', x + 20 + (h - (m - 1) / 2) * 24, y + up, L.hud + 2, 0.42)); if (!m && b) slips.push(s.pic('heart', x + 20, y + up, L.hud + 2, 0.27)); } });
    });
  };
  const plate = s.sheet(0, 262, 640, 62, L.hud, '#fffaf0'), help = s.text(0, 262, '', 34, PLUM, L.hud + 1); plate.visible = false;
  const say = (k: string): void => { const w = k ? s.say(k) : ''; plate.visible = !!k; help.setText(w); help.scaleX = help.scaleY = Math.min(1, 600 / Math.max(1, s.wide(w) * 34)); };
  const pop = (x: number, y: number, text: string, color: string, size = 84): void => { const a = s.sign(x, y, text, size, color, L.held + 6, MILK); void s.run(0.3, (k) => { a.scaleX = a.scaleY = easeBack(k); a.y = y + 30 * k; }).then(() => s.wait(0.9)).then(() => s.run(0.25, (k) => { a.alpha = 1 - k; })).then(() => a.kill()); };

  const pause = (): void => {
    if (done || s.covered) return; ctx.platform.mayLeave(true); const old = s.first, q = new Panel(s, 580, 590, s.say('pause')), shut = (): void => { q.close(); s.first = old; ctx.platform.mayLeave(false); }; s.first = 'resume';
    ([['resume', 'red', shut], ['help', 'green', () => { q.close(); showHelp(s, () => { s.first = old; ctx.platform.mayLeave(false); }); }], ['leave', 'dark', () => { shut(); ctx.goto(two ? 'pairs' : 'book', { at: n }); }]] as [string, string, () => void][]).forEach(([k, c, fn], i) => q.button(0, 90 - i * 122, 470, 100, s.say(k), c, k, fn));
  };

  // ── Tools in the hand ──
  let spoons = has(0) ? 2 : 0, turns = has(4) ? 1 : 0, tool: Actor[] = [];
  const noTool = (): void => { for (const a of tool) if (a.alive) a.kill(); tool = []; };
  /** The nearest free place on the cake, or none. */
  const free1 = (c: Cake, x: number, y: number): [number, number] | null => { for (let r = 0; r < 130; r += 10) for (let a = 0; a < 6.28; a += r ? 0.4 : 7) { const u = x + Math.cos(a) * r, v = y + Math.sin(a) * r; if (inside(c.shape, u, v, 42) && c.bits.every((b) => Math.hypot(b.x - u, b.y - v) > (b.house ? 100 : 62))) return [u, v]; } return null; };
  const spoon = (c: Cake): void => {
    noTool(); if (!spoons) return; tool = [...s.button(272, -640, 124, 100, '', 'gold', L.hud, 'spoon', () => {
      board.rest = true; const q = new Panel(s, 640, 420, s.say('spoon'), -40), old = s.first; s.first = 'add-' + kinds[0]; const shut = (): void => { q.close(); s.first = old; };
      kinds.forEach((k, i) => q.add(...s.tappable([s.sheet((i - (kinds.length - 1) / 2) * 116, -30, 106, 116, L.panel + 1, MILK), s.pic('bit-' + k, (i - (kinds.length - 1) / 2) * 116, -30, L.panel + 2, 0.94)], 'add-' + k, 106, 116, () => { shut(); noTool(); say('spoonAt'); void board.spot((x, y) => !!free1(c, x, y), (x, y) => free1(c, x, y) ?? [x, y]).then((at) => { const [x, y] = free1(c, ...at)!; c.bits.push({ k: k, x: x, y: y }); spoons--; hear(ctx, 'spoon'); board.renew(); s.fx.burst({ look: 'star', color: '#f7b52e', count: 9, speed: [70, 200], life: [0.3, 0.6], size: [24, 6] }, x, y + CY); say('drag'); void s.wait(0.15).then(() => { board.rest = false; spoon(c); }); }); })));
      q.button(0, -180, 300, 88, s.say('back'), 'dark', 'back', () => { shut(); void s.wait(0.2).then(() => { board.rest = false; }); });
    }, 'tool-0')];
  };
  const swap = async (c: Cake): Promise<void> => {
    noTool(); const near = (x: number, y: number): number => { let b = -1, d = 70; c.bits.forEach((q, i) => { const e = Math.hypot(q.x - x, q.y - y); if (e < d) { d = e; b = i; } }); return b; }, on = (x: number, y: number): [number, number] => { const i = near(x, y); return i < 0 ? [x, y] : [c.bits[i].x, c.bits[i].y]; };
    say('swap1'); const a = near(...await board.spot((x, y) => near(x, y) >= 0 && !c.bits[near(x, y)].house, on)), ring = s.pic('ring', c.bits[a].x, c.bits[a].y + CY, L.held - 1, 0.9); say('swap2'); const b = near(...await board.spot((x, y) => { const i = near(x, y); return i >= 0 && i !== a && !c.bits[i].house; }, on)); ring.kill(); const k = c.bits[a].k; c.bits[a].k = c.bits[b].k; c.bits[b].k = k; turns = 0; hear(ctx, 'spoon'); board.renew();
  };

  // ── One cake ──
  const cake = async (i: number): Promise<void> => {
    const c = T.cakes[i], seat = cutter(g, i), tastes = g.w.map((_, w) => taste(g, w, i)); dots[i].setImage(s.art.need(seat ? 'cake-they' : 'cake-you')); void s.run(0.3, (k) => { dots[i].scaleX = dots[i].scaleY = 0.85 + 0.3 * Math.sin(k * Math.PI); }); note(i); await board.show(c); let cuts: Cut[];
    if (!seat) {
      say(first && i === 0 ? 'ghost' : ctx.input.device !== 'touch' ? 'dragKeys' : 'drag'); const guessed = p.book > 1 && notes.every((q) => q.length) ? tastes.map((_, w) => believe(w, i)) : null; spoon(c);
      cuts = await board.cut(people - 1, { ghost: first && i === 0 ? bestCuts(c, me, tastes, dice(5), 900).cuts[0] : undefined, bend: has(2), label: (q) => worth(c, q, me).map((v) => String(Math.round(v * times))), guess: guessed ? (q) => { const v = worth(c, q, guessed[0]); return v.indexOf(Math.max(...v)); } : undefined, words: say }); noTool();
    } else { say('cutting'); await s.wait(0.5); cuts = guestCuts(c, tastes[seat - 1], seen(tastes, believed, seat)); await board.watch(cuts); }
    // Choosing, the cutter last
    const free = new Set(cuts.map((_, k) => k + 1)); free.add(0); const mineOf: number[] = [];
    for (const w of order(people, seat)) {
      let k: number;
      if (w === 0) {
        if (free.size === 1) { k = [...free][0]; if (people > 2 || !seat) say('last'); }
        else { for (;;) { say('choose'); if (seat && turns) tool = s.button(-272, -640, 124, 100, '', 'gold', L.hud, 'turn', () => board.drop(), 'tool-4'); k = await board.choose([...free], worth(c, cuts, me).map((v) => String(Math.round(v * times)))); noTool(); if (k >= 0) break; await swap(c); } }
        mineOf[0] = k; free.delete(k); await board.send(k, 0, -190, 0.62, 0.45);
      } else {
        const t = tastes[w - 1], v = worth(c, cuts, t), trick = g.hide === 1 && i === 2, list = [...free]; k = list.reduce((a, b) => (trick ? v[b] < v[a] : v[b] > v[a] + 1e-9) ? b : a); if (free.size > 1) { say('theirs'); await s.wait(0.55); } void crowd.nod(w - 1); mineOf[w] = k; free.delete(k); await board.send(k, crowd.x[w - 1], people === 2 ? 128 : 150, people === 2 ? 0.62 : 0.5, 0.45);
      }
    }
    say(''); const own = worth(c, cuts, me)[mineOf[0]] * times; tastes.forEach((t, w) => theirs.push(worth(c, cuts, t)[mineOf[w + 1]] * times));
    const best = seat || g.exact ? null : bestCuts(c, me, tastes, dice(5 + i), people === 2 ? 700 : 320), all = counts(c, cuts); log.push({ c: c, cuts: cuts, mine: own, best: best?.cuts ?? null, keep: Math.max((best?.keep ?? 0) * times, own) });
    if (seat && people === 2) believed = learn(believed, c, cuts, mineOf[0], [1 - mineOf[0]], g.quick * (has(3) ? 0.5 : 1));
    // Eating: the favourite first, what is not liked goes to the rim
    const munch = async (k: number, t: Taste, x: number, y: number, w: number): Promise<void> => {
      const { eat, leave } = eating(c, cuts, k, t); let show = eat;
      if (w >= 0) {
        const pageNo = page(i), clues = g.clues + (has(1) ? 1 : 0), false1 = g.hide === 2 ? [...eat].reverse() : eat; show = false1; const kind = (q: number | undefined): number => q === undefined ? -1 : c.bits[q].k, f = kind(show[0]), after = show.find((q) => kind(q) !== f), others = all.filter((_, q) => q !== k), chose = seat !== w + 1;
        const item: Note = { took: all[k], left: chose ? others.reduce((a, b) => a.map((v, j) => v + b[j] / others.length), [0, 0, 0, 0, 0]) : [0, 0, 0, 0, 0], first: f, rim: leave.length ? c.bits[leave[0]].k : -1, page: pageNo }; if (clues > (g.clues > 1 ? 2 : 1) && after !== undefined) item.second = kind(after); notes[w].push(item); const keep = p.book > 2 ? 48 : 24; if (notes[w].length > keep) notes[w].splice(0, notes[w].length - keep);
      }
      for (let z = 0; z < Math.min(show.length, 5); z++) { const q = show[z]; if (w >= 0) crowd.mood(w, z === 0 ? 'yum' : 'calm'); hear(ctx, 'bite' + (1 + z % 3), { volume: w < 0 ? 0.25 : 0.6 }); await board.bite(k, q, x, y); if (w >= 0 && z === 0) { hear(ctx, 'yum', { volume: 0.6 }); s.fx.burst({ image: s.art.need('heart'), count: 4, speed: [90, 190], angle: 90, spread: 70, life: [0.6, 0.9], size: [44, 20], gravity: -120 }, x, y + 40); const h = s.pic('bit-' + c.bits[q].k, x + 90 * crowd.k, y + 70, L.held, 0.8); void s.run(1.1, (u) => { h.y = y + 70 + 26 * easeInOut(u); h.alpha = Math.min(1, (1 - u) * 4); }).then(() => h.kill()); await s.wait(0.45); } }
      if (w >= 0) { if (leave.length) { crowd.mood(w, 'meh'); hear(ctx, 'meh', { volume: 0.25 }); } } await board.finish(k, leave, x, w >= 0 ? 132 : -270);
    };
    void s.wait(0.2).then(() => { pop(0, -190, String(Math.round(own)), CHERRY); hear(ctx, 'reveal', { volume: 0.35 }); });
    await Promise.all([munch(mineOf[0], me, 0, -330, -1), ...tastes.map((t, w) => munch(mineOf[w + 1], t, crowd.x[w], crowd.mouth(), w))]);
    const before = mean(got); if (!g.exact) got.push(own); else if (!seat) got.push(accuracy(c, cuts, tastes[0])); note(i); await meter(got.length > 1 ? before : g.exact ? 0 : 30, mean(got)); await s.wait(0.5); crowd.x.forEach((_, w) => crowd.mood(w, 'calm')); board.clear();
  };

  // ── The whole visit ──
  const run = async (): Promise<void> => {
    if (!two) { const tries = (p.visits[key] ?? 0) - (p.done > n ? 99 : 0); await s.wait(0.3); if (tries >= 3 && !p.told.includes('t' + n)) { p.told.push('t' + n); await crowd.speak(0, s.pick(GUEST[n][2])); } else await crowd.speak(0, s.pick(GUEST[n][1])); }
    for (let i = 0; i < T.cakes.length; i++) await cake(i);
    done = true; const sum = mean(got), ok = sum >= T.goal - 0.05, liked = mean(theirs), both = ok && (g.exact ? sum >= 70 : liked >= 60), fresh = !two && ok && p.done === n; let paid = 0;
    p.visits[key] = visit + 1; p.best[key] = Math.max(p.best[key] ?? 0, Math.round(sum * 10) / 10); if (!two) { paid = fresh ? pay(n) : Math.round(pay(n) / 2); p.candy += paid; if (fresh) p.done = n + 1; if (both && !p.both.includes(n)) p.both.push(n); } store(ctx, p);
    ctx.platform.event(ok ? 'level_end' : 'level_fail', { guest: n, pair: !!two, score: Math.round(sum), goal: Math.round(T.goal), theirs: Math.round(liked) });
    crowd.x.forEach((_, w) => crowd.mood(w, ok ? 'yum' : 'calm')); hear(ctx, ok ? 'win' : 'lost'); if (ok && !two) await crowd.speak(0, s.pick(GUEST[n][3])); await s.wait(0.2); result(sum, ok, both, paid, fresh);
  };
  const result = (sum: number, ok: boolean, both: boolean, paid: number, fresh: boolean): void => {
    const cols = log.length === 4 ? 2 : 3, rows = Math.ceil(log.length / cols), q = new Panel(s, 690, 1290, s.say(ok ? 'passed' : 'failed')), on = L.panel + 1; ctx.platform.mayLeave(true);
    const v = (Math.round(sum * 10) / 10).toFixed(g.exact ? 0 : 1) + unit; q.add(s.sign(-120, 486, v, 92, CHERRY, on), s.text(150, 486, goalW, Math.min(36, 260 / s.wide(goalW)), PLUM, on));
    const some = log.some((o) => o.best), top = 330, k = rows > 2 ? 0.78 : rows > 1 ? 1 : 1.1, dy = rows > 2 ? 176 : 226, full = log.every((o) => !o.best || o.mine > o.keep - 1.5), w1 = s.say(full && some && ok ? 'perfect' : 'could'); if (some) q.text(0, 418, w1, Math.min(30, 620 / s.wide(w1)));
    log.forEach((o, i) => { const x = (i % cols - (cols - 1) / 2) * (cols === 2 ? 270 : 214), y = top - Math.floor(i / cols) * dy; const a = ctx.world.spawn({ x: x, y: y, image: sketchName(i, o), layer: on }); a.scaleX = a.scaleY = k * 0.9; q.add(a); const text = String(Math.round(o.mine)), more = o.best && o.keep - o.mine >= 1.5 ? String(Math.round(o.keep)) : '', ly = y - 98 * k - 6; q.add(s.sign(more ? x - 32 : x, ly, text, 38, PLUM, on)); if (more) q.add(s.sign(x + 34, ly, more, 32, '#c07a14', on)); });
    let y = top - rows * dy + (rows > 2 ? 48 : 84);
    // The cards are turned once the guest has been understood.
    if (ok) { const n2 = g.w.length, h = n2 > 1 ? 62 : 84, head = s.say('reveal'); if (n2 < 3) { q.text(0, y, head, Math.min(32, 600 / s.wide(head)), 'center', CHERRY); y -= 58; } g.w.forEach((_, w) => { const t = taste(g, w, g.cakes - 1), wide = 540 / kinds.length; q.add(s.sheet(0, y, 630, h - 6, on, '#e9def2'), s.pic(`who-${who[w]}-yum`, -272, y + 2, on + 1, n2 > 1 ? 0.2 : 0.25)); kinds.forEach((z, j) => { const x = -220 + (j + 0.5) * wide; q.add(s.pic('bit-' + z, x - 24, y, on + 1, 0.52), s.sign(x + 24, y, String(t.w[z]), 40, PLUM, on + 1)); }); y -= h; }); }
    else { const w2 = s.say('notes'); q.text(0, y - 20, w2, Math.min(34, 620 / s.wide(w2))); y -= 100; }
    if (both) q.add(s.pic('both', -300, 486, on, 0.9)); if (paid) q.add(s.pic('candy', -66, -418, on, 0.8), s.sign(20, -418, '+' + paid, 48, PLUM, on));
    const to = (): void => { ctx.platform.mayLeave(false); if (two) ctx.goto('pairs'); else if (fresh && n === 14) ctx.goto('end'); else ctx.goto('book', { at: fresh ? Math.min(14, n + 1) : n, fresh: fresh }); }; s.first = ok ? 'next' : 'again';
    q.button(-160, -540, 300, 104, s.say('again'), ok ? 'dark' : 'red', 'again', () => { ctx.platform.mayLeave(false); ctx.goto('play', data); }); q.button(160, -540, 300, 104, s.say(fresh && !finished(p) ? 'next' : two ? 'back' : 'book'), ok ? 'red' : 'dark', 'next', to);
  };
  const sketchName = (i: number, o: (typeof log)[number]): string => { const name = 'sketch-' + i; sketch(s.art, name, o.c, o.cuts, o.best ?? [], KIND); return name; };
  void run();
}
