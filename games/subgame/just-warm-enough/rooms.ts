// Just Warm Enough, the title, the grove of all tables, the shelf, the last evening and the table one lays oneself.

import type { Actor, Ctx } from '../../../engine/api/core';
import { CREAM, GOLD, INK } from './art';
import { Board } from './board';
import { clamp, easeBack, easeInOut, easeOut, L, Panel, Stage } from './kit';
import { music, showHelp } from './pieces';
import { go } from './play';
import { coins, count, load, next, open, store, visits } from './progress';
import { fromCode, left, ONE, pour, serve, setTable, toCode, type Brew, type Table } from './rules';
import { hear } from './sounds';
import { TABLES, tableOf, WARES } from './tables';

const REGULARS = ['hedgehog', 'lizard', 'bear', 'penguin', 'duck', 'cat', 'snail', 'whale'];

// ── Title: a window in the night, three cups on a tray ──
export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx), done = count(p), all = done >= TABLES.length;
  s.menu = true; s.first = 'start';
  music(ctx);
  s.pic('bg-title', 0, 0, L.back);
  const name = s.say('title'), lines = s.lang === 'en' ? ['Just Warm', 'Enough'] : s.lang === 'ja' ? ['ちょうどいい', '湯かげん'] : [name], size = Math.min(lines.length > 1 ? 112 : 132, 640 / Math.max(...lines.map((l) => s.wide(l) * 0.94)));
  lines.forEach((l, i) => { const y = lines.length === 1 ? 544 : 616 - i * size * 1.04, a = s.sign(0, y, l, size, i ? GOLD : CREAM, L.hud); a.alpha = 0; void s.run(0.8, (k) => { a.alpha = k; a.y = y + 14 * (1 - easeOut(k)); }, 0.15 + i * 0.25); });
  s.sheet(0, 372, Math.min(680, s.wide(s.say('subtitle')) * 32 + 70), 62, L.hud, '#1c1636');
  s.text(0, 373, s.say('subtitle'), Math.min(32, 600 / s.wide(s.say('subtitle'))), CREAM, L.hud + 1);
  // A guest looks in at the window: whoever sits at the next table.
  const who = all ? 'whale' : TABLES[next(p)].guests[0], guest = s.pic('guest-' + who, 0, 20, L.guest, 1.5);
  void s.run(0.9, (k) => { guest.y = -10 + 100 * easeBack(k); }, 0.4);
  s.each(() => { guest.scaleY = 1.5 * (1 + 0.012 * Math.sin(ctx.time.now * 1.6)); });
  const b = new Board(s, setTable('96 40', [68], false), -128);
  let quiet = 0;
  // The two cups pour themselves together now and then.
  s.each((dt) => {
    quiet += dt;
    if (s.covered || b.busy) return;
    const q = ctx.input.pointer, i = q.pressed ? b.over(q.x, q.y) : -1;
    if (left(b.t) === 2 && (quiet > 4 || (i >= 0 && b.t.cups[i]))) { quiet = 0; const from = i >= 0 ? i : 0; void b.pour(from, 1 - from).then(() => { guest.setImage(s.art.need(`guest-${who}-glad`)); }); }
    else if (left(b.t) === 1 && quiet > 4) { quiet = 0; b.show(setTable('96 40', [68], false)); void b.lay(); guest.setImage(s.art.need('guest-' + who)); }
  });
  s.button(0, -372, 520, 118, all ? s.say('wood') : done ? s.say('goOn', next(p) + 1) : s.say('start'), 'red', L.hud, 'start', () => { if (all) ctx.goto('wood'); else go(ctx, next(p)); });
  if (!done) { s.button(0, -508, 320, 94, s.say('help'), 'blue', L.hud, 'help', () => { s.first = 'next'; showHelp(s, () => { s.first = 'start'; }); }); return; }
  s.button(-172, -502, 324, 94, s.say('wood'), 'green', L.hud, 'wood', () => ctx.goto('wood'));
  s.button(172, -502, 324, 94, s.say('shelf'), 'gold', L.hud, 'shelf', () => ctx.goto('shelf'));
  s.button(p.ended ? -172 : 0, -616, 324, 94, s.say('help'), 'blue', L.hud, 'help', () => { s.first = 'next'; showHelp(s, () => { s.first = 'start'; }); });
  if (p.ended) s.button(172, -616, 324, 94, s.say('own'), 'blue', L.hud, 'own', () => ctx.goto('own'));
}

/** What the guests drank when a table was poured in the kept way. */
function brewsOf(i: number, way: string): Brew[] {
  let t = tableOf(i);
  for (let k = 0; k < way.length; k += 2) t = pour(t, +way[k], +way[k + 1]);
  return serve(t).places.map((q) => t.cups[q]!.brew);
}

// ── The grove: a tree for every table ──
export function woodScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx), now = next(p);
  s.menu = true; s.first = 't' + now;
  music(ctx);
  s.pic('bg-wood', 0, 0, L.back);
  s.button(-306, 640, 84, 84, '', 'dark', L.hud, 'back', () => ctx.goto('title'), 'i-back');
  s.sign(0, 642, s.say('wood'), 60, GOLD, L.hud);
  s.sheet(262, 640, 158, 66, L.hud, '#1c1636'); s.pic('coin', 212, 640, L.hud + 1); s.text(284, 640, String(coins(p)), 36, CREAM, L.hud + 1);
  TABLES.forEach((t, i) => {
    const x = (i % 4 - 1.5) * 172, y = 500 - (i / 4 | 0) * 176, d = p.done[i], can = open(p, i), own: Actor[] = [];
    if (d) {
      // Full leaves for a table served right at once, bare twigs for the others.
      const a = ctx.world.spawn({ x: x, y: y + 14, image: s.art.tree('wood-' + i + (d.parts < 5 ? '-bare' : ''), brewsOf(i, d.way), 156, 126, t.wants.length > 2 ? 9 : 12, d.parts < 5), layer: L.table });
      own.push(a);
      a.scaleY = 0.01; a.alpha = 0;
      void s.run(0.5, (k) => { a.scaleY = easeBack(k); a.alpha = Math.min(1, k * 3); }, 0.04 * i);
      own.push(s.sheet(x, y - 66, 76, 44, L.table + 1, '#1c1636'), s.num(x, y - 66, String(i + 1), 30, L.table + 2, d.parts === 5 ? GOLD : CREAM));
    } else if (can) {
      if (i === now) { const g = s.pic('glow', x, y, L.table - 1, 0.95); s.each(() => { g.alpha = 0.75 + 0.25 * Math.sin(ctx.time.now * 2.2); }); }
      own.push(s.pic('lantern', x, y, L.table, i === now ? 1.08 : 0.9), s.num(x, y - 4, String(i + 1), 44, L.table + 1));
    } else { const a = s.sheet(x, y, 84, 78, L.table, '#1c1636'), c = s.num(x, y, String(i + 1), 34, L.table + 1, '#a9a2c4'); own.push(a, c); }
    s.tappable(own, 't' + i, 156, 156, () => { if (can) go(ctx, i); else { hear(ctx, 'nope'); s.first = 'ok'; const q = new Panel(s, 620, 330, s.say('table', i + 1)); q.text(0, 0, s.fold(s.say('laterNo'), 32, 540), 32).button(0, -92, 260, 88, s.say('ok'), 'red', 'ok', () => q.close()); } });
  });
  s.button(p.ended ? -172 : 0, -616, 324, 96, s.say('shelf'), 'gold', L.hud, 'shelf', () => ctx.goto('shelf'));
  if (p.ended) s.button(172, -616, 324, 96, s.say('own'), 'blue', L.hud, 'own', () => ctx.goto('own'));
}

// ── The shelf: five things to buy, eight cups that the regulars left ──
export function shelfScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx);
  s.menu = true;
  music(ctx);
  s.pic('bg-room', 0, 0, L.back);
  s.button(-306, 640, 84, 84, '', 'dark', L.hud, 'back', () => ctx.goto('title'), 'i-back');
  s.sign(0, 642, s.say('shelf'), 60, GOLD, L.hud);
  s.sheet(262, 640, 158, 66, L.hud, '#1c1636'); s.pic('coin', 212, 640, L.hud + 1);
  const purse = s.text(284, 640, String(coins(p)), 36, CREAM, L.hud + 1);
  let rows: Actor[] = [];
  const show = (): void => {
    for (const a of rows) if (a.alive) a.kill();
    rows = [];
    s.first = WARES.find(([w, c]) => !p.wares.includes(w) && c <= coins(p))?.[0] ?? 'back';
    WARES.forEach(([w, cost], i) => {
      const y = 508 - i * 154, have = p.wares.includes(w), can = coins(p) >= cost, note = s.fold(s.say(w + 'Note'), 27, 400);
      rows.push(s.sheet(0, y, 684, 140, L.table, have ? '#3a2440' : '#1c1636'), s.pic(w, -276, y, L.table + 1, 1.15), s.sign(-206, y + 38, s.say(w), 38, have ? GOLD : CREAM, L.table + 1), s.text(-206, y - 24, note, 27, CREAM, L.table + 1));
      rows[rows.length - 2].x += s.wide(s.say(w)) * 19; rows[rows.length - 1].x += Math.max(...note.split('\n').map((l) => s.wide(l))) * 13.5;
      if (have) { rows.push(s.text(254, y, s.say('yours'), Math.min(27, 140 / s.wide(s.say('yours'))), GOLD, L.table + 1)); return; }
      rows.push(...s.button(254, y, 150, 92, String(cost), can ? 'red' : 'dark', L.table + 1, w, () => {
        if (coins(p) < cost) { hear(ctx, 'nope'); void s.run(0.4, (k) => { purse.scaleX = purse.scaleY = 1 + 0.3 * Math.sin(k * Math.PI); }); return; }
        p.wares.push(w); store(ctx, p); hear(ctx, 'buy'); purse.setText(String(coins(p)));
        ctx.platform.event('bought', { thing: w });
        show();
        s.fx.burst({ look: 'star', count: 16, life: [0.6, 1.1], speed: [50, 220], area: 60, size: [22, 4], color: ['#fff2b8', GOLD] }, -276, y);
      }, 'coin'));
    });
  };
  show();
  const n = REGULARS.filter((g) => visits(p, g) >= 3);
  if (n.length) {
    s.sheet(0, -420, 684, 336, L.table, '#1c1636');
    s.text(0, -290, s.say('regulars'), Math.min(30, 640 / s.wide(s.say('regulars'))), GOLD, L.table + 1);
    REGULARS.forEach((g, i) => { if (n.includes(g)) s.pic('own-' + g, (i % 4 - 1.5) * 156, -372 - (i / 4 | 0) * 118, L.table + 1, 1.02); });
  } else {
    s.pic('guest-otter', -180, -440, L.table, 1.25);
    s.sheet(110, -440, 390, 150, L.table, '#1c1636'); s.text(110, -440, s.fold(s.say('noHurry'), 30, 330), 30, CREAM, L.table + 1);
  }
  s.button(172, -652, 324, 84, s.say('wood'), 'green', L.hud, 'wood', () => ctx.goto('wood'));
  s.button(-172, -652, 324, 84, s.say('toTitle'), 'dark', L.hud, 'title', () => ctx.goto('title'));
}

// ── The end: all twenty-four trees, everybody with their own cup, and one cup for you ──
export function endScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  s.menu = true;
  music(ctx, 'dawn');
  s.pic('bg-title', 0, 0, L.back);
  const dawn = ctx.world.spawn({ x: 0, y: 0, layer: L.back + 1, shape: { kind: 'rect', width: 800, height: 1500, color: '#e8935a' } });
  dawn.alpha = 0;
  void s.run(6, (k) => { dawn.alpha = 0.24 * easeInOut(k); });
  ['whale', 'bear', 'penguin', 'otter', 'snail', 'hedgehog', 'lizard', 'duck', 'drake', 'cat'].forEach((g, i) => {
    const back = i < 5, x = (i % 5 - 2) * 146, y = back ? 40 : -96, a = s.pic(`guest-${g}-glad`, x, y - 60, L.guest + (back ? 0 : 5), back ? 0.98 : 0.92);
    a.alpha = 0;
    void s.run(0.6, (k) => { a.alpha = Math.min(1, k * 2); a.y = y - 60 + 60 * easeBack(k); }, 0.4 + i * 0.16);
    s.each(() => { a.scaleX = (back ? 0.98 : 0.92) * (1 + 0.012 * Math.sin(ctx.time.now * 1.5 + i)); });
  });
  ctx.world.spawn({ x: 0, y: -252, image: s.art.tray(660, 176), layer: L.table });
  const cup = s.pic('cup', 0, -246, L.cup, 0.95), water = ctx.world.spawn({ x: 0, y: -246, image: s.art.water(60), layer: L.cup + 1 });
  water.scaleX = water.scaleY = 0.95; cup.alpha = water.alpha = 0;
  REGULARS.forEach((g, i) => { const a = s.pic('own-' + g, (i < 4 ? -290 + i * 62 : 104 + (i - 4) * 62), -244 + (i % 2) * 26, L.cup, 0.74); a.alpha = 0; void s.run(0.4, (k) => { a.alpha = k; }, 2.2 + i * 0.12); });
  void s.run(0.8, (k) => { cup.alpha = water.alpha = k; }, 6.4).then(() => { hear(ctx, 'put'); const w = s.pic('steam', 0, -200, L.cup + 2, 1); s.each(() => { const u = ctx.time.now * 0.3 % 1; w.y = -226 + 80 * u; w.alpha = 0.6 * Math.sin(u * Math.PI); }); });
  s.sheet(0, -452, 684, 210, L.hud, '#1c1636');
  [1, 2, 3].forEach((n) => { const t = s.say('end' + n), a = s.text(0, -392 - (n - 1) * 60, t, Math.min(34, 630 / s.wide(t)), n === 3 ? GOLD : CREAM, L.hud + 1); a.alpha = 0; void s.run(0.9, (k) => { a.alpha = k; }, 1.6 + (n - 1) * 2.4); });
  void s.wait(8).then(() => { s.first = 'end'; hear(ctx, 'win'); s.button(0, -630, 460, 104, s.say('endButton'), 'red', L.hud, 'end', () => { music(ctx); ctx.goto('wood'); }); });
  ctx.platform.event('game_end', { tables: TABLES.length });
}

// ── A table of one's own ──
export function ownScene(ctx: Ctx): void {
  const s = new Stage(ctx), Y = 170;
  music(ctx);
  s.pic('bg-room', 0, 0, L.back);
  const cells = [['96', ''], ['40', ''], ['-', ''], ['16', ''], ['-', ''], ['-', '']].map(([t, tile]) => ({ t: +t || 0, cup: t === '-' ? 0 : 1, tile: tile }));
  const table = (): Table => setTable([0, 3].map((r) => cells.slice(r, r + 3).map((c) => (c.cup ? c.t : '-') + (c.cup === 2 ? 't' : '') + c.tile).join(' ')).join('/'), [0], false);
  let b!: Board, at = 0, pouring = false, start!: Table, past: Table[] = [], things: Actor[] = [], pick = -1, sheet = false;
  s.button(-306, 640, 84, 84, '', 'dark', L.hud, 'pause', () => pause(), 'i-pause');
  s.sign(30, 642, s.say('own'), Math.min(56, 480 / s.wide(s.say('own'))), GOLD, L.hud);
  s.sheet(0, 548, 680, 84, L.hud, '#1c1636');
  const words = s.text(0, 549, '', 30, CREAM, L.hud + 1), talk = (t: string): void => { const f = s.fold(t, 30, 630); words.setText(f); words.scaleX = words.scaleY = Math.min(1, 640 / (30 * Math.max(...f.split('\n').map((l) => s.wide(l))))); };
  const lay = (): void => { if (b) b.kill(); b = new Board(s, table(), Y); b.aim(pouring ? [] : [at], pouring ? -1 : at); };
  const cols: Record<string, [string, string][]> = { cup: [['none', 'dark'], ['cup', 'blue'], ['heavy', 'gold']], tile: [['plain', 'dark'], ['stove', 'red'], ['ice', 'blue']] };
  const controls = (): void => {
    for (const a of things) if (a.alive) a.kill();
    things = [];
    const c = cells[at], add = (x: number, y: number, w: number, h: number, t: string, k: string, tag: string, fn: () => void, icon?: string): void => { things.push(...s.button(x, y, w, h, t, k, L.hud, tag, () => { if (!sheet && !b.busy) fn(); }, icon)); };
    if (pouring) {
      add(-262, -520, 150, 104, '', past.length ? 'blue' : 'dark', 'undo', () => { const t = past.pop(); if (t) { hear(ctx, 'lift'); b.show(t); pick = -1; b.aim([]); controls(); } else { pouring = false; talk(s.say('ownNote')); lay(); controls(); } }, 'i-undo');
      const ok = good();
      add(66, -520, 460, 108, s.say('wish'), ok ? 'red' : 'dark', 'make', () => make());
      return;
    }
    const again = (): void => { lay(); controls(); hear(ctx, 'put', { volume: 0.6 }); };
    if (c.cup) { things.push(s.sheet(0, -160, 150, 84, L.hud, '#1c1636'), s.num(0, -160, c.t + '°', 52, L.hud + 1, CREAM)); add(-170, -160, 150, 88, '− 8', 'blue', 'less', () => { c.t = clamp(c.t - 8, 0, 96); again(); }); add(170, -160, 150, 88, '+ 8', 'red', 'more', () => { c.t = clamp(c.t + 8, 0, 96); again(); }); }
    cols.cup.forEach(([k], i) => add((i - 1) * 222, -276, 210, 88, s.say(k), c.cup === i ? 'gold' : 'dark', 'cup' + i, () => { c.cup = i; again(); }));
    cols.tile.forEach(([k], i) => add((i - 1) * 222, -384, 210, 88, s.say(k), ['', 's', 'i'].indexOf(c.tile) === i ? 'gold' : 'dark', 'tile' + i, () => { c.tile = ['', 's', 'i'][i]; again(); }));
    add(0, -520, 460, 108, s.say('pourIt'), cells.filter((q) => q.cup).length > 1 ? 'red' : 'dark', 'pour', () => { if (cells.filter((q) => q.cup).length < 2) { hear(ctx, 'nope'); return; } pouring = true; past = []; start = table(); talk(s.say('wishNo')); lay(); controls(); });
    add(0, -636, 380, 90, s.say('enter'), 'green', 'enter', () => enter());
  };
  /** The poured cups that would be what the guests want. */
  const good = (): number[] | null => { const w = b.t.cups.filter((c) => c && !('from' in c.brew)).map((c) => c!.brew.t / ONE); return w.length >= 1 && w.length <= 2 && w.every((v) => Number.isInteger(v)) ? w : null; };
  const make = (): void => {
    const w = good();
    if (!w) { hear(ctx, 'nope'); talk(s.say('wishNo')); return; }
    const t: Table = { ...start, wants: w, spare: left(b.t) > w.length }, code = toCode(t);
    sheet = true; s.first = 'ok'; hear(ctx, 'buy');
    const q = new Panel(s, 640, 560, s.say('code'));
    q.add(s.num(0, 86, code.slice(0, 6), 72, L.panel + 1, GOLD), s.num(0, 0, code.slice(6), 72, L.panel + 1, GOLD));
    q.text(0, -78, w.map((v) => v + '°').join('   '), 36);
    q.button(-145, -186, 270, 96, s.say('play'), 'blue', 'play', () => ctx.goto('play', { friend: t })).button(145, -186, 270, 96, s.say('ok'), 'red', 'ok', () => { q.close(); sheet = false; });
    ctx.platform.event('table_made', { cups: left(start), guests: w.length, pours: past.length });
  };
  const enter = (): void => {
    sheet = true; s.first = 'play';
    const q = new Panel(s, 640, 480, s.say('enter'), 120), note = s.text(0, 66, '', 30, GOLD, L.panel + 2);
    q.add(note);
    const field = ctx.ui.input({ anchor: 'center', dy: 150, width: 500, height: 88, size: 42, max: 16, placeholder: s.say('enterNote'), color: INK, background: '#fff6dc', onEnter: () => take() });
    const take = (): void => { const t = fromCode(field.value); if (!t) { hear(ctx, 'nope'); note.setText(s.say('badCode')); return; } field.remove(); ctx.goto('play', { friend: t }); };
    q.button(-145, -30, 270, 96, s.say('back'), 'dark', 'ok', () => { field.remove(); q.close(); sheet = false; }).button(145, -30, 270, 96, s.say('play'), 'red', 'play', take);
  };
  const pause = (): void => {
    if (sheet) return;
    sheet = true; ctx.platform.mayLeave(true); s.first = 'resume';
    const q = new Panel(s, 580, 500, s.say('paused'));
    q.button(0, 60, 440, 96, s.say('resume'), 'red', 'resume', () => { q.close(); sheet = false; ctx.platform.mayLeave(false); });
    q.button(0, -50, 440, 88, s.say('wood'), 'green', 'wood', () => ctx.goto('wood')).button(0, -154, 440, 88, s.say('toTitle'), 'dark', 'title', () => ctx.goto('title'));
  };
  talk(s.say('ownNote')); lay(); controls();
  const act = async (i: number): Promise<void> => {
    if (!pouring) { at = i; hear(ctx, 'page', { volume: 0.5 }); b.aim([at], at); controls(); return; }
    if (pick < 0 || pick === i || !b.t.cups[i]) { pick = pick === i || !b.t.cups[i] || b.t.cups[i]!.thick ? -1 : i; hear(ctx, pick < 0 ? 'nope' : 'lift', { volume: 0.5 }); b.aim(pick < 0 ? [] : b.results(pick).map((r) => r[0])); return; }
    if (!b.results(pick).some((r) => r[0] === i)) { pick = -1; hear(ctx, 'nope'); b.aim([]); return; }
    const from = pick; pick = -1; past.push(b.t); await b.pour(from, i); if (words.alive) controls();
  };
  let key = 0, drag = -1;
  s.each(() => {
    if (sheet || s.covered || b.busy) return;
    const { input } = ctx, q = input.pointer;
    if (q.pressed) { const i = b.over(q.x, q.y); if (i >= 0) { drag = pouring ? i : -1; void act(i); return; } }
    if (drag >= 0 && !q.down) { const i = b.over(q.x, q.y); if (i >= 0 && i !== drag && pick === drag) void act(i); drag = -1; return; }
    // Keys: the arrows go over the places, OK takes, T changes the cup, E pours or makes, Z back.
    if (s.dx || s.dy) { const x = clamp(key % 3 + s.dx, 0, 2), y = clamp((key / 3 | 0) - (s.dx ? 0 : s.dy), 0, 1); key = y * 3 + x; if (!pouring) void act(key); else if (pick >= 0) void act(key); else b.aim([], key); return; }
    if (input.pressed('ok')) { if (pouring) void act(key); else { const c = cells[at]; c.cup = 1; c.t = (c.t + 8) % 104; lay(); controls(); } return; }
    if (input.pressed('tools') && !pouring) { const c = cells[at]; if (c.cup === 2) { c.cup = 0; c.tile = c.tile === '' ? 's' : c.tile === 's' ? 'i' : ''; } else c.cup++; lay(); controls(); return; }
    if (input.pressed('serve')) { if (pouring) make(); else press('pour'); return; }
    if (input.pressed('back')) { if (pouring) press('undo'); else enter(); }
  });
  const press = (tag: string): void => { if (tag === 'undo') { const t = past.pop(); if (t) { b.show(t); pick = -1; b.aim([]); } else { pouring = false; talk(s.say('ownNote')); lay(); } controls(); } else if (cells.filter((q) => q.cup).length > 1) { pouring = true; past = []; start = table(); talk(s.say('wishNo')); lay(); controls(); } };
}
