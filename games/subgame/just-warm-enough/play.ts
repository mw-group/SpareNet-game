// Just Warm Enough, one table: pour, think again, serve.

import type { Actor, Ctx } from '../../../engine/api/core';
import { CREAM, GOLD } from './art';
import { Board } from './board';
import { clamp, easeBack, easeOut, L, mix, Panel, Stage } from './kit';
import { music, showHelp } from './pieces';
import { load, next, open, store, visits, waiting } from './progress';
import { canPour, left, ONE, pour, ready, say, serve, shares, type Brew, type Table } from './rules';
import { hear } from './sounds';
import { TABLES, tableOf, tip } from './tables';
import { TALK } from './words';

/** What the play scene is given: a table of the house, or one that a friend laid. */
export interface Job { table?: number; friend?: Table }
const NEWS: Record<number, string> = { 0: 'first', 1: 'newOrder', 2: 'newFlower', 4: 'spare', 5: 'noHurry', 8: 'newTwo', 10: 'newStove', 12: 'thick', 15: 'newIce' };
const TOOLS = -462, FOOT = -606;

export function playScene(ctx: Ctx, job?: Job): void {
  const s = new Stage(ctx), save = load(ctx), friend = job?.friend, index = friend ? -1 : job?.table ?? next(save);
  const start = friend ?? tableOf(index), guests = friend ? ['otter', 'cat'].slice(0, start.wants.length) : TABLES[index].guests;
  music(ctx);
  s.pic('bg-room', 0, 0, L.back);
  const big = Math.max(start.cols, start.rows) >= 3, tall = start.rows * (big ? 210 : 280) + 24, Y = start.rows === 3 ? -76 : -110, edge = Y + tall / 2;

  // ── The guests with their lanterns ──
  const n = guests.length, span = n === 3 ? 232 : 330, size = n === 3 ? 0.95 : start.rows === 3 ? 1.12 : n === 2 ? 1.25 : 1.5;
  const seats = guests.map((g, i) => {
    const mid = (i - (n - 1) / 2) * span, x = mid - (n === 3 ? 44 : n === 2 ? 66 : 96), y = edge + 88 * size, body = s.pic('guest-' + g, x, y - 170, L.guest + 1, size), lx = mid + (n === 3 ? 60 : n === 2 ? 86 : 122), ly = edge + (n === 3 ? 96 : 104 * size / 1.12), lamp = s.pic('lantern', lx, ly, L.guest + 2, size), want = s.num(lx, ly - 4, start.wants[i] + '°', 50 * size, L.guest + 3);
    void s.run(0.45, (k) => { if (body.alive) body.y = mix(y - 190, y, easeBack(k)); }, 0.15 + i * 0.15);
    s.each(() => { const a = 2.2 * Math.sin(ctx.time.now * 0.9 + i * 2); lamp.angle = want.angle = a; if (state !== 'end') body.scaleY = size * (1 + 0.012 * Math.sin(ctx.time.now * 1.7 + i)); });
    return { g: g, x: x, y: y, body: body, lamp: lamp, want: want, lx: lx, ly: ly };
  });

  // ── Above ──
  let state: 'play' | 'serve' | 'sheet' | 'end' = 'play';
  s.button(-306, 640, 84, 84, '', 'dark', L.hud, 'pause', () => pause(), 'i-pause');
  s.sign(-40, 644, friend ? s.say('friend') : s.say('table', index + 1), friend ? Math.min(46, 340 / s.wide(s.say('friend'))) : 46, GOLD, L.hud);
  s.sheet(262, 640, 158, 66, L.hud, '#1c1636');
  s.pic('coin', 212, 640, L.hud + 1);
  let parts = 5, wrong = 0;
  const tips = s.text(284, 640, '', 36, CREAM, L.hud + 1), showTip = (): void => tips.setText(friend ? '–' : String(tip(index, parts)));
  showTip();
  const strip = s.sheet(0, 548, 680, 84, L.hud, '#1c1636'), words = s.text(0, 549, '', 36, CREAM, L.hud + 1);
  let turn = 0;
  const talk = (text: string, back = 0): void => {
    const mine = ++turn, one = s.wide(text) * 36 < 640, t = one ? text : s.fold(text, 32, 640), lines = t.split('\n').length;
    words.setText(t); words.scaleX = words.scaleY = Math.min(lines > 1 ? 0.86 : 1, 640 / (36 * Math.max(...t.split('\n').map((l) => s.wide(l)))));
    void s.run(0.18, (k) => { if (words.alive) words.alpha = 0.2 + 0.8 * k; });
    if (back) void s.wait(back).then(() => { if (mine === turn && words.alive) talk(resting()); });
  };
  const ask = (i: number): string => { const list = TALK[guests[i]]?.ask; return list ? s.pick(list[Math.max(0, friend ? 0 : visits(save, guests[i])) % 3]) : ''; };
  const resting = (): string => (index >= 0 && NEWS[index] && !save.done[index] ? s.say(NEWS[index]) : friend ? s.say(start.spare ? 'spare' : 'allUsed') : ask(turn % n) || s.say('noHurry'));

  // ── The table ──
  interface Tray { t: Table; past: Table[]; way: string }
  const trays: (Tray | null)[] = [{ t: start, past: [], way: '' }, null];
  let on = 0, b = new Board(s, start, Y), pick = -1, cursor = start.cups.findIndex((c) => c), ruler = -1, hold: { i: number; x: number; y: number; dx: number; dy: number; time: number; moved: boolean; touch: boolean } | null = null;
  const owns = (w: string): boolean => save.wares.includes(w), now = (): Tray => trays[on]!;
  void b.lay();
  talk(index === 0 && !save.done[0] ? s.say('first') : ask(0) || resting(), index === 0 ? 0 : 3.4);

  // Flowers grow from the half that is poured away.
  s.pic('pot', 286, FOOT - 8, L.hud);
  let blooms: Actor[] = [];
  const garden = (): void => {
    const want = Math.min(7, now().past.length);
    while (blooms.length > want) blooms.pop()!.kill();
    while (blooms.length < want) { const i = blooms.length, a = s.pic('flower-' + i % 3, 286 + [0, -24, 24, -12, 14, -34, 34][i], FOOT + 46 + [16, 4, 6, 24, 22, -4, -2][i], L.hud - 1, 0.01); blooms.push(a); void s.run(0.7, (k) => { if (a.alive) { a.scaleX = a.scaleY = 0.82 * easeBack(k); a.angle = [0, 8, -8, 5, -5, 15, -15][i]; } }, 0.35); }
  };

  // ── Below ──
  let foot: Actor[] = [], lampOn: Actor[] = [];
  const buttons = (): void => {
    for (const a of [...foot, ...lampOn]) if (a.alive) a.kill();
    foot = []; lampOn = [];
    if (state !== 'play') return;
    foot.push(...s.button(-262, FOOT, 150, 100, '', now().past.length ? 'blue' : 'dark', L.hud, 'undo', () => void back(), 'i-undo'));
    foot.push(...s.button(22, FOOT, 380, 108, s.say('serve'), ready(now().t) && (now().past.length || start.spare) ? 'red' : 'dark', L.hud, 'serve', () => void give()));
    if (ready(now().t) && !start.spare && now().past.length) { const g = s.pic('glow', 22, FOOT, L.hud - 2, 2.4); g.scaleY = 0.9; lampOn.push(g); s.each(() => { if (g.alive) g.alpha = 0.55 + 0.3 * Math.sin(ctx.time.now * 2.4); }); }
    const list = ['slate', 'tray', 'ruler'].filter(owns);
    list.forEach((w, i) => {
      const x = (i - (list.length - 1) / 2) * 226, active = (w === 'ruler' && ruler >= 0) || (w === 'tray' && on === 1), base = s.sheet(x, TOOLS, 212, 84, L.hud, active ? '#5a3f1c' : '#1c1636'), icon = s.pic(w, x - 66, TOOLS + 1, L.hud + 1, 0.8), note = w === 'slate' ? save.slate.map((v) => v < 0 ? '·' : String(v)).join(' ') : w === 'tray' ? `${on + 1} / 2` : ruler >= 0 ? start.wants[ruler] + '°' : '½';
      foot.push(...s.tappable([base, icon, s.text(x + 34, TOOLS + 1, note, w === 'slate' ? 28 : 34, CREAM, L.hud + 1)], w, 212, 84, () => tool(w)));
    });
  };
  buttons();

  const doPour = async (a: number, c: number): Promise<void> => {
    if (state !== 'play' || b.busy || !canPour(b.t, a, c)) return;
    pick = -1; b.tell([]);
    now().past.push(b.t); now().way += `${a}${c}`;
    const mine = now();
    mine.t = pour(b.t, a, c);
    for (let i = 0; i < 4; i++) s.fx.burst({ image: s.art.need('drop'), count: 1, life: 0.55, speed: 0, size: [16, 12] }, 286 + i * 6 - 9, FOOT + 110 + i * 14);
    await b.pour(a, c);
    cursor = c;
    if (!s.ctx || state !== 'play') return;
    garden(); buttons(); aimLast();
    if (index === 0) talk(s.say('won'), 0);
  };
  const back = async (): Promise<void> => {
    if (state !== 'play' || b.busy) return;
    const t = now().past.pop();
    if (!t) { hear(ctx, 'nope'); return; }
    now().t = t; now().way = now().way.slice(0, -2); pick = -1; b.tell([]); b.aim([]);
    hear(ctx, 'lift'); b.show(t); garden(); buttons(); aimLast();
  };
  /** After three wrong servings the place of the last pour stays lit. */
  let lastHint: Actor | null = null;
  const aimLast = (): void => { if (wrong < 3 || index < 0) return; if (!lastHint) { const i = +TABLES[index].way.slice(-1), [x, y] = b.at(i); lastHint = s.pic('glow', x, y, L.mat + 2, b.size / 170); const g = lastHint; s.each(() => { if (g.alive) g.alpha = 0.6 + 0.35 * Math.sin(ctx.time.now * 2.2); }); } };

  // ── Serving ──
  const give = async (): Promise<void> => {
    if (state !== 'play' || b.busy || s.covered) return;
    const t = now().t;
    if (!ready(t) || (!now().past.length)) { hear(ctx, 'nope'); talk(ready(t) ? s.say('first') : s.say('tooMany', left(t)).replace('%', String(n)), 2.6); return; }
    state = 'serve'; pick = -1; ruler = -1; b.aim([]); b.tell([]); buttons();
    const r = serve(t);
    let good = true;
    for (let g = 0; g < n; g++) {
      const p = seats[g], off = r.off[g];
      hear(ctx, 'lift');
      await b.carry(r.places[g], p.x + 8, p.y - 40 * size, 0.62, 0.5);
      if (!p.body.alive) return;
      if (!off) {
        hear(ctx, 'gulp'); b.drink(r.places[g]); p.body.setImage(s.art.need(`guest-${p.g}-glad`));
        s.fx.burst({ look: 'soft', count: 7, life: [0.6, 1.1], speed: [30, 90], angle: 90, spread: 60, size: [16, 44], color: ['#fff2cc', '#ffd9a0'], alpha: [0.55, 0], area: 40 }, p.x, p.y + 60);
        void s.run(0.5, (k) => { if (p.body.alive) p.body.y = p.y + 18 * Math.sin(k * Math.PI); });
        const lines = TALK[p.g]?.glad; if (lines) talk(s.pick(lines[Math.max(0, visits(save, p.g)) % 2]));
        await s.wait(0.75);
      } else {
        good = false;
        p.body.setImage(s.art.need(`guest-${p.g}-hmm`)); hear(ctx, 'push');
        talk(s.say(off > 0 ? 'warm' : 'cool', say(Math.abs(off))));
        void s.run(0.5, (k) => { if (p.body.alive) p.body.angle = 6 * Math.sin(k * Math.PI * 2) * (1 - k); });
        await s.wait(1.25);
      }
    }
    if (good) { await win(r.places.map((i) => t.cups[i]!.brew)); return; }
    wrong++; parts = Math.max(2, parts - 1); showTip();
    ctx.platform.event('level_fail', { level: index + 1, tries: wrong, pours: now().past.length });
    await s.wait(0.5);
    if (!strip.alive) return;
    seats.forEach((p) => p.body.setImage(s.art.need('guest-' + p.g)));
    b.show(t); state = 'play'; buttons();
    if (wrong >= 3 && index >= 0) { talk(s.say('hintLast'), 5); aimLast(); }
  };

  const win = async (brews: Brew[]): Promise<void> => {
    state = 'end';
    hear(ctx, 'win');
    const before = seats.map((p) => visits(save, p.g));
    let earned = 0;
    if (index >= 0) {
      const old = save.done[index];
      earned = tip(index, parts) - (old ? tip(index, old.parts) : 0);
      if (!old || parts > old.parts) save.done[index] = { parts: parts, way: now().way };
      store(ctx, save);
      ctx.platform.event('level_end', { level: index + 1, won: true, pours: now().past.length, mistakes: wrong });
    }
    const fresh = guests.find((g, i) => before[i] < 3 && visits(save, g) >= 3);
    await s.wait(0.8);
    if (!strip.alive) return;
    if (Object.keys(save.done).length >= TABLES.length && !save.ended) { save.ended = true; store(ctx, save); ctx.goto('end'); return; }
    result(brews, Math.max(0, earned), fresh);
  };
  /** The way the water went stands there as a tree. */
  const result = (brews: Brew[], earned: number, fresh?: string): void => {
    const p = new Panel(s, 680, 1240, s.say('won'));
    s.first = 'next';
    const w = 610, h = fresh ? 520 : 600, y0 = fresh ? 210 : 170, r = brews.length > 2 ? 26 : brews.length > 1 ? 32 : 42;
    const tree = ctx.world.spawn({ x: 0, y: y0, image: s.art.tree('tree-now', brews, w, h, r), layer: L.panel + 1 });
    p.add(tree);
    hear(ctx, 'grow');
    void s.run(0.9, (k) => { if (tree.alive) { tree.scaleX = 0.6 + 0.4 * easeBack(k); tree.scaleY = Math.max(0.01, easeOut(k)); tree.y = y0 - h / 2 * (1 - tree.scaleY); } });
    void s.wait(0.9).then(() => {
      if (!tree.alive) return;
      brews.forEach((q, i) => { for (const l of s.art.leaves(q, ((i + 0.5) / brews.length - 0.5) * w * 0.94, -h / 2 + 4, w * 0.8 / brews.length, h - r * 1.6 - 8, r)) p.add(s.num(l.x, y0 + l.y, String(l.t), Math.max(24, r * 0.95), L.panel + 3)); });
      s.fx.burst({ look: 'star', count: 22, life: [0.8, 1.5], speed: [60, 260], gravity: 160, area: 260, size: [24, 4], color: ['#fff2b8', GOLD], layer: L.panel + 4 } as never, 0, y0 + 60);
    });
    if (fresh) { const own = fresh === 'drake' ? 'duck' : fresh; p.add(s.pic('own-' + own, -226, -112, L.panel + 1, 1.05)); p.text(56, -112, s.fold(s.say('brought'), 28, 440), 28); }
    if (index >= 0) {
      for (let i = 0; i < 5; i++) { const a = s.pic('coin', -196 + i * 52, -214, L.panel + 1, 1.1); a.alpha = i < parts ? 1 : 0.2; p.add(a); }
      p.text(166, -214, '+' + earned, 44, 'center', GOLD);
      if (earned) hear(ctx, 'coin');
      const to = next(save, index), done = Object.keys(save.done).length >= TABLES.length;
      p.button(0, -330, 460, 112, done ? s.say('wood') : s.say('next'), 'red', 'next', () => { if (done) ctx.goto('wood'); else go(ctx, to); });
      p.button(-160, -462, 300, 92, s.say('wood'), 'blue', 'wood', () => ctx.goto('wood')).button(160, -462, 300, 92, s.say('shelf'), 'gold', 'shelf', () => ctx.goto('shelf'));
      p.button(0, -562, 300, 80, s.say('again'), 'dark', 'again', () => ctx.goto('play', { table: index }));
    } else p.button(0, -330, 460, 112, s.say('own'), 'red', 'next', () => ctx.goto('own')).button(0, -462, 300, 92, s.say('wood'), 'blue', 'wood', () => ctx.goto('wood'));
  };

  // ── Things from the shelf ──
  const tool = (w: string): void => {
    if (state !== 'play' || b.busy) return;
    if (w === 'tray') {
      if (!trays[1]) { trays[1] = { t: now().t, past: now().past.slice(), way: now().way }; on = 1; talk(s.say('trayTwo'), 3); } else { on = 1 - on; talk(s.say('trayNow', on + 1), 1.6); }
      pick = -1; b.aim([]); b.tell([]); b.show(now().t); garden(); buttons(); hear(ctx, 'put'); return;
    }
    if (w === 'ruler') {
      ruler = ruler + 1 >= n ? -1 : ruler + 1; b.tell([]); buttons();
      if (ruler >= 0) talk(s.say('rulerOn', start.wants[ruler])); else talk(resting());
      return;
    }
    state = 'sheet'; s.first = 'ok';
    const p = new Panel(s, 640, 760, s.say('slate'));
    save.slate.forEach((v0, i) => {
      const y = 190 - i * 150, t = s.sign(0, y, v0 < 0 ? '–' : String(v0), 76, CREAM, L.panel + 2);
      p.add(t);
      const set = (d: number): void => { const v = save.slate[i]; save.slate[i] = d === 0 ? -1 : clamp((v < 0 ? (d > 0 ? 40 - d : 48 - d) : v) + d, 0, 100); t.setText(save.slate[i] < 0 ? '–' : String(save.slate[i])); };
      [[-226, -8], [-120, -1], [120, 1], [226, 8]].forEach(([x, d]) => p.button(x, y, 98, 84, (d > 0 ? '+' : '−') + Math.abs(d), Math.abs(d) > 1 ? 'blue' : 'dark', `s${i}${d}`, () => set(d)));
    });
    p.button(-140, -290, 240, 90, s.say('none'), 'dark', 'wipe', () => { save.slate = [-1, -1, -1]; store(ctx, save); p.close(); state = 'play'; buttons(); });
    p.button(140, -290, 240, 90, s.say('ok'), 'red', 'ok', () => { store(ctx, save); p.close(); state = 'play'; buttons(); });
  };
  const measure = (i: number): void => {
    const have = b.t.cups[i]!.brew.t, need = 2 * start.wants[ruler] * ONE - have, tx = (k: string, v: number): string => s.say(k, say(v)).replace('%', say(have));
    talk(need < 0 || need > 100 * ONE ? tx('rulerNone', 0) : tx('rulerSays', need));
    b.tell(need < 0 || need > 100 * ONE ? [] : [[i, '½ ' + say(need)]]);
  };
  /** Whose water is in this cup, in words. */
  const reading = (i: number): void => {
    const cup = b.t.cups[i];
    if (!cup) return;
    state = 'sheet'; s.first = 'ok'; hear(ctx, 'page');
    const list = [...shares(cup.brew)].sort((p, q) => q[1] - p[1]).slice(0, 7), p = new Panel(s, 600, 330 + list.length * 74, say(cup.brew.t) + '°'), top = (330 + list.length * 74) / 2 - 158;
    list.forEach(([t, v], k) => {
      let d = 1; while (v * d % 1) d *= 2;
      const u = v * d, y = top - k * 74, disc = ctx.world.spawn({ x: -196, y: y, image: s.art.water(t), layer: L.panel + 1 });
      disc.scaleX = disc.scaleY = 0.46;
      p.add(disc, s.num(-196, y, String(t), 32, L.panel + 2));
      p.text(60, y, v === 1 ? '1 / 1' : v === 0.5 ? s.say('half') : u === 1 ? s.say('part', d) : s.say('parts', d).replace('%', String(u)), 34);
    });
    p.button(0, -(330 + list.length * 74) / 2 + 76, 260, 88, s.say('ok'), 'red', 'ok', () => { p.close(); state = 'play'; });
  };

  // ── Pause ──
  const pause = (): void => {
    if (state !== 'play' || s.covered) return;
    state = 'sheet'; hold = null; ctx.platform.mayLeave(true); s.first = 'resume';
    const p = new Panel(s, 600, 790, s.say('paused')), done = (): void => { p.close(); state = 'play'; ctx.platform.mayLeave(false); };
    p.button(0, 210, 460, 100, s.say('resume'), 'red', 'resume', done);
    p.button(0, 100, 460, 86, s.say('fresh'), 'blue', 'fresh', () => { done(); trays[0] = { t: start, past: [], way: '' }; trays[1] = null; on = 0; b.show(start); garden(); buttons(); });
    p.button(0, 0, 460, 86, s.say('help'), 'blue', 'help', () => { p.close(); showHelp(s, () => { state = 'play'; ctx.platform.mayLeave(false); }); });
    if (index >= 0 && !save.done[index]) p.button(0, -100, 460, 86, s.say('later'), 'green', 'later', () => { const to = next(save, index); if (waiting(save, to) > 2 || to === index || !open(save, to)) { hear(ctx, 'nope'); done(); talk(s.say('laterNo'), 3); } else go(ctx, to); });
    p.button(0, -200, 460, 86, s.say('wood'), 'dark', 'wood', () => ctx.goto('wood'));
    p.button(0, -300, 460, 86, s.say('toTitle'), 'dark', 'title', () => ctx.goto('title'));
  };

  // ── Hand and keys ──
  const teach = index === 0 && !save.done[0];
  let hand: Actor | null = teach ? s.pic('hand', 0, 0, L.held + 20, 1.5) : null;
  if (index === 1 && ctx.input.device === 'keys') talk(s.say('keys'), 7);
  const ways = (i: number): number[] => b.t.cups.map((_c, k) => k).filter((k) => canPour(b.t, i, k));
  const choose = (i: number): void => { pick = i; b.aim(i < 0 ? [] : ways(i)); b.tell(i >= 0 && owns('shadow') ? b.results(i) : []); };
  s.each((dt) => {
    if (hand) { const k = ctx.time.now * 0.5 % 1, [ax, ay] = b.at(0), [bx] = b.at(1), e = easeOut(clamp(k * 1.5 - 0.2, 0, 1)); hand.visible = state === 'play' && !hold && !now().past.length && !b.busy; hand.x = mix(ax, bx, e) + 26; hand.y = ay - 64; hand.alpha = Math.min(1, 6 * k, 6 * (1 - k)); }
    if (state !== 'play' || s.covered) return;
    const { input } = ctx, p = input.pointer;
    if (p.pressed && !b.busy) {
      const i = b.over(p.x, p.y);
      if (i >= 0 && b.t.cups[i]) {
        if (ruler >= 0) { measure(i); return; }
        if (pick >= 0 && pick !== i && canPour(b.t, pick, i)) { void doPour(pick, i); return; }
        const [x, y] = b.at(i);
        hold = { i: i, x: p.x, y: p.y, dx: x - p.x, dy: y - p.y, time: 0, moved: false, touch: input.device === 'touch' };
        if (!b.t.cups[i]!.thick) { b.lift(i, true); hear(ctx, 'lift', { volume: 0.5 }); }
        cursor = i;
      } else if (pick >= 0) { hear(ctx, 'nope', { volume: 0.5 }); choose(-1); }
    }
    if (hold) {
      const h = hold, cup = b.t.cups[h.i]!;
      if (p.down) {
        h.time += dt;
        if (!h.moved && Math.hypot(p.x - h.x, p.y - h.y) > 16) { h.moved = true; if (cup.thick) { hold = null; hear(ctx, 'nope'); talk(s.say('thick'), 2.4); return; } b.aim(ways(h.i)); if (owns('shadow')) b.tell(b.results(h.i)); }
        if (!h.moved && h.time > 0.6) { hold = null; void b.home(h.i); reading(h.i); return; }
        if (h.moved) {
          // Under a finger the cup rides above it.
          const k = Math.min(1, dt * 10); h.dx -= h.dx * k; h.dy += ((h.touch ? 86 : 0) - h.dy) * k;
          const x = p.x + h.dx, y = p.y + h.dy, to = target(h.i, x, y, p.x, p.y);
          b.hold(h.i, x, y); b.aim(ways(h.i), to);
          if (owns('ladle') && !owns('shadow')) b.tell(to >= 0 ? b.results(h.i).filter((q) => q[0] === to) : []);
        }
      } else {
        hold = null;
        if (h.moved) {
          const to = target(h.i, p.x + h.dx, p.y + h.dy, p.x, p.y);
          b.aim([]); b.tell([]);
          if (to >= 0) void doPour(h.i, to); else { const o = b.over(p.x, p.y); if (o >= 0 && o !== h.i && b.t.cups[o]) { hear(ctx, 'nope'); talk(s.say('far'), 2); } void b.home(h.i).then(() => hear(ctx, 'put', { volume: 0.5 })); }
        } else { b.lift(h.i, false); if (cup.thick) { hear(ctx, 'nope'); talk(s.say('thick'), 2.4); choose(-1); } else choose(pick === h.i ? -1 : h.i); }
      }
      return;
    }
    if (b.busy) return;
    if (input.pressed('back')) { if (pick >= 0) choose(-1); else void back(); return; }
    if (input.pressed('serve')) { void give(); return; }
    if (input.pressed('tools')) { toolMenu(); return; }
    if (s.dx || s.dy) {
      const c = b.t.cols, x = clamp(cursor % c + s.dx, 0, c - 1), y = clamp((cursor / c | 0) - (s.dx ? 0 : s.dy), 0, b.t.rows - 1), to = y * c + x;
      if (pick >= 0) { if (canPour(b.t, pick, to)) void doPour(pick, to); else { hear(ctx, 'nope'); talk(s.say('far'), 2); } return; }
      cursor = to; hear(ctx, 'page', { volume: 0.4 }); b.aim([], cursor);
      if (ruler >= 0 && b.t.cups[cursor]) measure(cursor);
      return;
    }
    if (input.pressed('ok') && b.t.cups[cursor]) {
      if (ruler >= 0) { measure(cursor); return; }
      if (b.t.cups[cursor]!.thick) { hear(ctx, 'nope'); talk(s.say('thick'), 2.4); return; }
      hear(ctx, 'lift', { volume: 0.5 }); choose(pick === cursor ? -1 : cursor);
      if (pick < 0) b.aim([], cursor);
    }
  });
  const target = (i: number, x: number, y: number, px: number, py: number): number => {
    let best = -1, least = b.size * 0.66;
    for (const k of ways(i)) { const [u, v] = b.at(k), d = Math.min(Math.hypot(x - u, y - v), Math.hypot(px - u, py - v)); if (d < least) { least = d; best = k; } }
    return best;
  };
  const toolMenu = (): void => {
    const list = ['slate', 'tray', 'ruler'].filter(owns);
    state = 'sheet'; s.first = list[0] ?? 'ok';
    const p = new Panel(s, 560, 290 + list.length * 110, s.say('tools')), top = (290 + list.length * 110) / 2 - 170, close = (): void => { p.close(); state = 'play'; };
    list.forEach((w, k) => p.button(0, top - k * 110, 420, 92, s.say(w), 'blue', w, () => { close(); tool(w); }));
    p.button(0, top - list.length * 110, 420, 92, s.say('back'), 'dark', 'ok', close);
  };
}

export function go(ctx: Ctx, i: number): void {
  ctx.platform.event('level_start', { level: i + 1 });
  ctx.goto('play', { table: i });
}
