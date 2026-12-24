// A street in play: takes fingers, mouse, keys and pad, moves rules.ts on, shows and sounds what happened, says the few words that are needed.
import type { Actor, Ctx } from '../../../engine/api/core';
import { INK, ready } from './art';
import { clamp, CREAM, EDGE, inUse, keep, L, load, Menu, pic, rise, text } from './kit';
import * as R from './rules';
import { Corks, Person, sx, sy, Town } from './scene';
import { hear } from './sounds';
import { fill, HATTER, KINDS, MAYOR, ODDS, QIQI, RULE_TEXT, TEXT, TOWN_NAMES, TOWN_TIPS, type Words } from './words';
import { TOWNS } from './towns';

/** `sum`: hats knocked off so far in this town; `clean`: none of her own lost. */
export interface PlayData { town: number; street: number; hats?: number; clean?: boolean; sum?: Partial<Record<R.Kind, number>>; odd?: R.Odd; fair?: boolean }
export interface Ended extends PlayData { won: boolean; pay: number; down: number; first: boolean; record: boolean; badge: boolean }
const POP = { x: 556, y: -232 }, ROLL = { x: 556, y: -72 }, STICK = { x: -548, y: -216 };
const COAT: Record<R.Kind | 'me', string> = { me: '#2f7fd1', folk: '#c98f5a', stout: '#a05a4a', quick: '#4a4460', thief: '#6a8f5a', parasol: '#a47cc4', twogun: '#4f6fa0', hatter: '#2f8f8a', twin: '#e47a9c', mayor: '#38345a' };

export function enterPlay(ctx: Ctx, raw?: unknown): void {
  const data = (raw as PlayData | undefined) ?? { town: 0, street: 0 }, { town, street } = data, lang = L(ctx), saved = load(ctx), gear = inUse(saved), seen = new Set(saved.seen), special = !!data.odd || !!data.fair;
  const w = special ? R.openFair(gear, Math.floor(Math.random() * 1e6), data.odd) : R.openStreet(town, street, gear, data.hats ?? R.hatsOf(gear), Math.floor(Math.random() * 1e6)), most = R.hatsOf(gear), lesson = !special && town === 0 && street === 0 && !seen.has('lesson');
  const scene = new Town(ctx, w, special ? 0 : TOWNS[town].look), corks = new Corks(ctx), me = new Person(ctx, 'me', saved.wear), men = new Map<number, Person>(), music = special || street === 2 ? 'fast' : 'song'; ctx.audio.music(music, { volume: 0.34, fade: 0.8 });
  ctx.platform.event(data.fair ? 'start_endless' : data.odd ? 'start_odd' : 'level_start', { level: special ? 0 : town * 3 + street + 1 }); ctx.platform.mayLeave(false);

  // ───────── The signs above ─────────
  const seven = Array.from({ length: w.n }, () => pic(ctx, 'cork', 0, 326, 41)), hole = Array.from({ length: w.n }, (_, i) => pic(ctx, 'cork_off', (i - (w.n - 1) / 2) * 46, 326, 40.5)); for (const h of hole) h.alpha = 0;
  pic(ctx, 'hat_' + saved.wear, -300, 328, 41); pic(ctx, 'hat_folk', 300, 328, 41); const count = text(ctx, 474, 328, '', 32, 41, { font: 'num' }); pic(ctx, 'folk_d0', 404, 330, 41, { width: 60, height: 60 }); pic(ctx, 'coin', -596, 327, 41); const coin = text(ctx, -532, 328, '0', 32, 41, { font: 'num' });
  const steps = special ? [] : [0, 1, 2].map((i) => { const a = pic(ctx, 'dot', -446 + i * 30, 327, 41, { width: 20, height: 20 }); a.alpha = i < street ? 0.95 : i === street ? 1 : 0.25; if (i === street) a.scaleX = a.scaleY = 1.35; return a; }); void steps;
  pic(ctx, 'pause', 604, 326, 41); const donkey = pic(ctx, 'donkey0', -572, 60, 30);
  // The seven circles: hers on the left, those that lie in the middle, those of the others on the right.
  const tally = (dt: number): void => { const mine = w.me.held, theirs = w.men.reduce((n, m) => n + m.held, 0); seven.forEach((c, i) => { const side = i < mine ? 0 : i >= w.n - theirs ? 2 : 1, x = side === 0 ? -252 + i * 40 : side === 2 ? 252 - (w.n - 1 - i) * 40 : (i - (mine + (w.n - theirs - mine - 1) / 2)) * 40; c.x += (x - c.x) * Math.min(1, dt * 14); }); };

  // ───────── Words ─────────
  let note: Actor[] = [], noteIs = '', noteLeft = 0, noteRank = 0, banner: Actor[] = [];
  /** One line at a time under the bar. A higher rank may push a lower one away. */
  const say = (words: string, seconds: number, rank = 1, hat = ''): void => {
    if (words === noteIs) { noteLeft = Math.max(noteLeft, seconds); return; } if (noteIs && rank < noteRank) return; for (const a of note) a.kill(); noteIs = words; noteLeft = seconds; noteRank = rank; note = []; if (!words) { noteRank = 0; return; }
    const wide = clamp(words.length * (lang === 'en' ? 17 : 31) + 90, 260, 980); note = [pic(ctx, 'plate', 0, 252, 46, { width: wide, height: 60 }), text(ctx, hat ? 30 : 0, 255, words, 30, 47)]; if (hat) note.push(pic(ctx, 'hat_' + hat, -wide / 2 + 40, 258, 47)); for (const a of note) { const y = a.y; a.y += 24; a.alpha = 0; void a.tween({ y, alpha: 1 }, 0.16, 'out'); }
  };
  const hush = (rank = 99): void => { if (noteRank <= rank) say('', 0, 99); };
  const speak = (t: Words, who: string): void => say(t[lang], 3, 1, who);
  const shout = (big: string, small = '', stay = 2): void => {
    for (const a of banner) a.kill(); const l = [text(ctx, 0, 96, big, 84, 48, { font: 'sign', outline: { color: INK, width: 14 } })]; if (small) { const wide = clamp(small.length * (lang === 'en' ? 17 : 31) + 90, 260, 1000); l.push(pic(ctx, 'plate', 0, 14, 47, { width: wide, height: 60 }), text(ctx, 0, 17, small, 30, 48)); } banner = l;
    for (const a of l) { const y = a.y; a.y += 30; a.alpha = 0; void a.tween({ y, alpha: 1 }, 0.2, 'out'); } if (stay) ctx.time.after(stay, () => { for (const a of l) if (a.alive) void a.tween({ alpha: 0 }, 0.3).then(() => a.kill()); });
  };
  const saw = (id: string): boolean => { if (seen.has(id)) return false; seen.add(id); const s = load(ctx); s.seen = [...new Set([...s.seen, id])]; keep(ctx, s); return true; };
  const by = (t: string, k: string, p: string): string => (ctx.input.device === 'touch' ? t : ctx.input.device === 'pad' ? p : k);
  if (special) shout(data.odd ? ODDS[data.odd][lang] : TEXT.fair[lang], data.odd === 'catch' ? TEXT.catchHint[lang] : ''); else shout(TOWN_NAMES[town][lang], street === 0 && !lesson ? TOWN_TIPS[town][lang] : fill(TEXT.street, lang, street + 1), street === 0 && !lesson ? 2.8 : 1.7);

  // ───────── Thumbs ─────────
  const base = pic(ctx, 'stick', STICK.x, STICK.y, 42), knob = pic(ctx, 'knob', STICK.x, STICK.y, 43), padPop = pic(ctx, 'pad_pop', POP.x, POP.y, 42, { width: 144, height: 144 }), padRoll = pic(ctx, 'pad_roll', ROLL.x, ROLL.y, 42), aimMark = pic(ctx, 'aim', 0, 0, 22), endMark = pic(ctx, 'end', 0, 0, 5), dots = Array.from({ length: 26 }, () => pic(ctx, 'dot', 0, 0, 20.5)), hand = pic(ctx, 'hand', 0, 0, 60); ready(ctx, ['pad_pop_on', 'pad_roll_on']); hand.visible = aimMark.visible = endMark.visible = false; for (const d of dots) d.visible = false;
  let walkId = -1, wx = 0, wy = 0, popId = -1, popT = 0, px = 0, py = 0, rollId = -1, mouse = false, mx = 0, my = 0, soon = 0, soonAng: number | null = null, rollSoon = 0;
  const nearest = (): number => { const t = R.target(w); return t ? Math.atan2(t.y - w.me.y, t.x - w.me.x) : w.me.face; };
  let leftIs = '', downIs = 0, slow = 0, stopped = false, over = 0, menu: Menu | null = null, panel: Actor[] = [], step = lesson ? 1 : 9, clock = 0;

  // ───────── What the player does ─────────
  const hands = (dt: number): { dx: number; dy: number; aim: number | null } => {
    const input = ctx.input, s = input.stick('move'); let dx = s.x, dy = -s.y, aim: number | null = null, shot: number | null | undefined, roll = input.pressed('roll'); const touch = input.device === 'touch';
    for (const a of [base, knob, padPop, padRoll]) a.visible = touch;
    if (Math.hypot(input.pointer.x - mx, input.pointer.y - my) > 3) { mx = input.pointer.x; my = input.pointer.y; mouse = input.device === 'keys'; } if (input.pressed('pop')) mouse = false;
    for (const f of input.pointers) {
      if (f.pressed && Math.hypot(f.x - 604, f.y - 326) < 60) { halt(); return { dx: 0, dy: 0, aim: null }; }
      if (!touch) { if (f.pressed && input.device === 'keys') { mouse = true; mx = f.x; my = f.y; shot = Math.atan2(sy(w.me.y) - f.y, f.x - sx(w.me.x)); } continue; }
      if (f.pressed && f.y < 280) {
        if (f.x < 0) { walkId = f.id; wx = clamp(f.x, -540, -80); wy = clamp(f.y, -264, 180); }
        // The right half belongs to two buttons; the thumb takes the nearer one.
        else if (Math.hypot(f.x - ROLL.x, f.y - ROLL.y) < 76) { rollId = f.id; roll = true; } else if (Math.hypot(f.x - POP.x, f.y - POP.y) < 118 || f.x > 300) { popId = f.id; popT = 0; px = f.x; py = f.y; }
      }
      if (f.id === walkId) { if (f.down) { const u = f.x - wx, v = f.y - wy, d = Math.hypot(u, v), k = Math.min(1, d / 56); if (d > 10) { dx = (u / d) * k; dy = -(v / d) * k; } if (d > 90) { wx += (u / d) * (d - 90); wy += (v / d) * (d - 90); } knob.x = wx + (u / (d || 1)) * Math.min(d, 64); knob.y = wy + (v / (d || 1)) * Math.min(d, 64); } else walkId = -1; }
      if (f.id === popId) { popT += dt; const u = f.x - px, v = f.y - py, pulled = Math.hypot(u, v) > 22, ang = pulled ? Math.atan2(-v, u) : null; if (f.down) { if (popT > 0.2 || pulled) aim = ang ?? nearest(); } else { popId = -1; shot = ang; } }
      if (f.id === rollId && !f.down) rollId = -1;
    }
    if (walkId < 0) { base.x += (STICK.x - base.x) * Math.min(1, dt * 12); base.y += (STICK.y - base.y) * Math.min(1, dt * 12); knob.x = base.x; knob.y = base.y; } else { base.x = wx; base.y = wy; }
    padPop.setImage(popId >= 0 ? 'pad_pop_on' : 'pad_pop'); padRoll.setImage(rollId >= 0 ? 'pad_roll_on' : 'pad_roll'); padPop.alpha = w.me.held ? 1 : 0.5; padRoll.alpha = w.me.rest > 0 ? 0.5 : 1; base.alpha = walkId < 0 ? 0.7 : 1;
    if (input.device === 'keys' && mouse && w.me.held) aim = Math.atan2(sy(w.me.y) - my, mx - sx(w.me.x));
    if (input.device === 'pad') { const a = input.stick('aim'); if (Math.hypot(a.x, a.y) > 0.4) aim = Math.atan2(-a.y, a.x); }
    if (input.pressed('pop') || input.pressed('rb') || input.pressed('rt')) shot = input.device === 'pad' ? aim : null;
    if (shot !== undefined) { soon = 0.25; soonAng = shot; } soon -= dt; if (soon > 0 && w.me.held && R.shoot(w, soonAng ?? nearest())) soon = 0;
    rollSoon = roll ? 0.2 : rollSoon - dt; if (rollSoon > 0 && R.roll(w, dx, dy)) rollSoon = 0; return { dx, dy, aim };
  };
  /** The dotted way of the cork, and the ring where it would stop. Without aiming: a frame round the one a quick shot would go for. */
  const show = (aim: number | null): void => {
    const on = aim !== null && w.me.held > 0 && !over; for (const d of dots) d.visible = false; endMark.visible = false; const t = w.me.held && !over && !on ? R.target(w) : null; aimMark.visible = !!t; if (t) { aimMark.x = sx(t.x); aimMark.y = sy(t.y) + 24; } if (!on) return;
    const { path, hit } = R.preview(w, aim!); let i = 0, rest = 0.7; for (let k = 1; k < path.length; k++) { const [a, b] = path[k - 1], [c, d] = path[k], l = Math.hypot(c - a, d - b); while (rest < l && i < dots.length) { const q = dots[i++]; q.visible = true; q.x = sx(a + ((c - a) * rest) / l); q.y = sy(b + ((d - b) * rest) / l); q.alpha = 1 - i / 34; rest += 0.5; } rest -= l; }
    if (hit) { aimMark.visible = true; aimMark.x = sx(hit.x); aimMark.y = sy(hit.y) + 24; } else { const [a, b] = path[path.length - 1]; endMark.visible = true; endMark.x = sx(a); endMark.y = sy(b); }
  };

  // ───────── What happened ─────────
  const bits = (x: number, y: number, n: number, colors: string[], far = 60): void => { for (let i = 0; i < n; i++) { const a = Math.random() * 6.283, r = far * (0.4 + Math.random() * 0.6), s = Math.random() < 0.4 ? 12 : 8, b = ctx.world.spawn({ x, y, layer: 22, shape: { kind: 'rect', width: s, height: s, color: colors[i % colors.length] } }); void b.tween({ x: x + Math.cos(a) * r, y: y + Math.sin(a) * r * 0.7 }, 0.3 + Math.random() * 0.2, 'out').then(() => b.tween({ alpha: 0 }, 0.12)).then(() => b.kill()); } };
  const lying: Actor[] = []; let tick: (() => boolean)[] = [];
  /** A hat sails off in a bow and stays in the street. */
  const sail = (kind: string, x: number, y: number, ang: number, high: number): void => { const a = pic(ctx, 'hat_' + kind, x, y + high, 23), far = 90 + Math.random() * 70, tx = clamp(x + Math.cos(ang) * far, -480, 480), ty = clamp(y - Math.sin(ang) * far, -330, 270), t0 = clock, h = 70 + Math.random() * 40, turn = Math.random() < 0.5 ? 1 : -1; tick.push(() => { if (!a.alive || a.layer === 4) return false; const k = Math.min(1, (clock - t0) / 0.6); if (k >= 1 && a.layer !== 4) { a.layer = 4; a.angle = 0; a.alpha = 0.75; } if (a.layer === 4) return false; a.x = x + (tx - x) * k; a.y = y + high * (1 - k) + (ty - y) * k + Math.sin(k * Math.PI) * h; a.angle = turn * k * 360; return true; }); lying.push(a); if (lying.length > 40) lying.shift()!.kill(); };
  const plus = (x: number, y: number): void => { const a = pic(ctx, 'coin', x, y + 60, 24); void a.tween({ y: y + 110 }, 0.25, 'out').then(() => a.tween({ x: -596, y: 327 }, 0.45, 'in')).then(() => a.kill()); };
  const loud = (x: number): number => 0.55 + 0.45 * (1 - Math.min(1, Math.abs(x - w.me.x) / 12)); let talked = 0, lines = 0, bray = 0;
  const tell = (e: R.Happening): void => {
    switch (e.what) {
      case 'pick': hear(ctx, 'pick', e.who ? 0.3 : 0.8, e.who ? 0.8 : 1); if (!e.who) { bits(sx(e.x), sy(e.y), 5, ['#ff2f2a', CREAM], 36); if (step === 1) { step = 2; w.spawn = 0.2; hush(3); } if (w.me.held === 2 && saw('two')) say(TEXT.two[lang], 3.2, 4); } break;
      case 'pop': hear(ctx, 'pop', loud(e.x) * (e.who ? 0.7 : 0.9), e.who ? 0.86 : 1); bits(sx(e.x + Math.cos(e.ang) * 0.7), sy(e.y + Math.sin(e.ang) * 0.7) + 10, 5, [CREAM, '#e0c48e'], 30); if (!e.who && step === 3) { step = 4; hush(3); } break;
      case 'hat': { const x = sx(e.x), y = sy(e.y); hear(ctx, 'hat', 0.9); hear(ctx, 'boing', 0.5, 0.9 + Math.random() * 0.25); sail(e.kind ?? saved.wear, x, y, e.ang, 60 + e.left * 16); bits(x, y + 50, 10, [COAT[e.kind ?? 'me'], CREAM, '#ffc93c'], 80); if (e.who) plus(x, y); else { hear(ctx, 'ouch', 0.8); slow = Math.max(slow, 0.12); }
        if (e.kind === 'hatter' && e.left > 0 && e.left % 2 === 0) speak(HATTER[e.left === 4 ? 0 : 1], 'hatter'); if (e.kind === 'mayor' && (e.left === 6 || e.left === 3)) speak(MAYOR[e.left === 6 ? 1 : 2], 'mayor'); break; }
      case 'out': men.get(e.who)?.home(e.x); men.delete(e.who); if (e.kind === 'hatter') speak(HATTER[2], 'hatter'); break;
      case 'tock': hear(ctx, 'tock', 0.45 * loud(e.x)); bits(sx(e.x), sy(e.y), 3, ['#e0c48e'], 24); break;
      case 'brim': hear(ctx, e.kind === 'quick' ? 'spur' : 'brim', 0.75); if (!special && saw('brim')) { slow = 1.1; say(`${TEXT.brim[lang]} (${by(TEXT.rollTouch[lang], TEXT.rollKeys[lang], TEXT.rollPad[lang])})`, 2.6, 5); if (ctx.input.device === 'touch') point(ROLL.x - 10, ROLL.y - 40, 2.4); } break;
      case 'shield': hear(ctx, 'shield', 0.8); bits(sx(e.x), sy(e.y), 5, ['#a47cc4', CREAM], 30); break;
      case 'come': { const p = new Person(ctx, e.kind); men.set(e.who, p); hear(ctx, 'step', 0.4); if (e.kind === 'mayor') speak(MAYOR[0], 'mayor'); else if (e.kind !== 'folk' && !special && saw('kind_' + e.kind)) say(KINDS[e.kind][lang], 1.8, 2, e.kind); break; }
      case 'roll': hear(ctx, 'roll', 0.7); bits(sx(w.me.x), sy(w.me.y) - 24, 6, ['#e0c48e', '#d9b06e'], 40); break;
      case 'catch': hear(ctx, 'catch', 1);  bits(sx(w.me.x), sy(w.me.y), 12, ['#ffc93c', CREAM, '#ff2f2a'], 90); break;
      case 'fall': scene.moved(e.x, e.y, e.tx, e.ty); hear(ctx, 'fall', 0.6); break;
      case 'look': donkey.setImage('donkey1'); if (!e.who) { hear(ctx, 'look', 0.7); say(TEXT.donkey[lang], 2.8, 4); } bray = 3.2; break;
      case 'bray': donkey.setImage('donkey2'); hear(ctx, 'bray', 0.8); bray = 1; break;
      case 'bell': hear(ctx, 'bell', 0.9); if (saw('train')) say(TEXT.train[lang], 3, 4); break;
      case 'train': hear(ctx, 'train', 0.8); break;
      case 'spill': hear(ctx, 'spill', 0.8); break;
      case 'rule': scene.weather(); hear(ctx, 'street', 0.8); shout(RULE_TEXT[e.rule][lang], '', 1.8); break;
      case 'won': finish(true); break;
      case 'lost': finish(false); break;
    }
  };
  const point = (x: number, y: number, s: number): void => { hand.visible = true; hand.x = x; hand.y = y; handLeft = s; }; let handLeft = 0;

  // ───────── The end of a street, a rest ─────────
  const bank = (): void => { const s = load(ctx); s.coins += w.down; for (const [k, n] of Object.entries(w.hats) as [R.Kind, number][]) s.hats[k] += n; w.hats = { ...w.hats }; keep(ctx, s); };
  const total = (): Partial<Record<R.Kind, number>> => { const a = { ...(data.sum ?? {}) }; for (const [k, n] of Object.entries(w.hats) as [R.Kind, number][]) a[k] = (a[k] ?? 0) + n; return a; };
  const finish = (won: boolean): void => {
    over = 0.01; hush(); bank(); const s = load(ctx);
    if (data.fair) { hear(ctx, 'lost'); const record = w.down > s.best; if (record) s.best = w.down; keep(ctx, s); ctx.platform.rank.submit(w.down); ctx.platform.event('end_endless', { score: w.down }); ctx.time.after(1.3, () => ctx.goto('result', { ...data, won: false, pay: 0, down: w.down, first: false, record, badge: false } satisfies Ended)); shout(TEXT.lost[lang], '', 0); return; }
    if (!won) { hear(ctx, 'lost'); ctx.platform.event('level_fail', { level: special ? 0 : town * 3 + street + 1 }); shout(TEXT.lost[lang], TEXT.lostTip[lang], 0); ctx.time.after(0.9, () => { menu = new Menu(ctx, [{ x: 0, y: -110, w: 400, h: 112, size: 36, image: 'btn_main', label: special ? TEXT.once[lang] : TEXT.again[lang], pick: () => ctx.goto('play', { ...data, hats: undefined, clean: false } satisfies PlayData) }, { x: -150, y: -226, w: 270, h: 92, image: 'btn_side', label: TEXT.shop[lang], pick: () => ctx.goto('shop', special ? undefined : { ...data, hats: undefined, clean: false }) }, { x: 150, y: -226, w: 270, h: 92, image: 'btn_side', label: TEXT.map[lang], pick: () => ctx.goto('map') }]); }); return; }
    hear(ctx, 'won'); if (step < 9) saw('lesson'); const pay = data.odd ? (s.odd.includes(data.odd) ? 0 : 100) : R.streetPay(town) + (street === 2 ? 30 : 0), clean = (data.clean ?? true) && w.lostHats === 0; s.coins += pay; if (data.odd && !s.odd.includes(data.odd)) s.odd.push(data.odd);
    ctx.platform.event('level_complete', { level: special ? 0 : town * 3 + street + 1 }); shout(TEXT.won[lang], !special && street < 2 && w.me.hats < most ? TEXT.oneHat[lang] : '', 0); const wide: Ended = { ...data, sum: total(), won: true, pay, down: Object.values(total()).reduce((a, b) => a + (b ?? 0), 0), first: false, record: false, badge: false };
    if (!special && street < 2) { keep(ctx, s); ctx.time.after(1.9, () => ctx.goto('play', { town, street: street + 1, hats: Math.min(most, w.me.hats + 1), clean, sum: total() } satisfies PlayData)); return; }
    if (!special) { wide.first = s.won <= town; s.won = Math.max(s.won, town + 1); wide.badge = clean && !s.donkeys[town]; if (clean) s.donkeys[town] = true; wide.clean = clean; } keep(ctx, s); ctx.time.after(1.9, () => ctx.goto('result', wide));
  };
  const halt = (): void => {
    if (stopped || over) return; stopped = true; hear(ctx, 'tap'); ctx.platform.mayLeave(true); panel = [ctx.world.spawn({ x: 0, y: 0, layer: 55, shape: { kind: 'rect', width: 1400, height: 800, color: INK + 'aa' } }), pic(ctx, 'sheet_t', 0, 10, 56, { width: 504, height: 552 }), text(ctx, 0, 220, TEXT.sound[lang], 52, 57, { font: 'sign', color: '#3b2440' })]; const go = (): void => { stopped = false; menu?.remove(); menu = null; for (const a of panel) a.kill(); panel = []; ctx.platform.mayLeave(false); };
    menu = new Menu(ctx, [{ x: 0, y: 104, w: 400, h: 108, size: 34, image: 'btn_main', label: TEXT.on[lang], stay: true, pick: go }, { x: 0, y: -18, w: 400, h: 100, image: 'btn_side', label: special ? TEXT.once[lang] : TEXT.again[lang], pick: () => { bank(); ctx.goto('play', { ...data, hats: undefined, clean: false } satisfies PlayData); } }, { x: 0, y: -134, w: 400, h: 100, image: 'btn_side', label: special ? TEXT.back[lang] : TEXT.leave[lang], pick: () => { bank(); ctx.goto(special ? 'fair' : 'map', { at: town }); } }], 0, go);
  };

  // ───────── The lesson, and every frame ─────────
  if (lesson) w.spawn = 1e9;
  const teach = (): void => {
    if (step === 1) { const c = w.corks.filter((q) => q.st === 'rest').sort((a, b) => Math.hypot(a.x - w.me.x, a.y - w.me.y) - Math.hypot(b.x - w.me.x, b.y - w.me.y))[0]; if (clock > 1.7 && c) { say(TEXT.first[lang], 1, 3); point(sx(c.x) + 14, sy(c.y) - 56 - Math.abs(Math.sin(clock * 2.4)) * 10, 0.2); } }
    else if (step === 2 && w.men.some((m) => m.born <= 0)) step = 3;
    else if (step === 3 && w.me.held) { say(by(TEXT.popTouch[lang], TEXT.popKeys[lang], TEXT.popPad[lang]), 1, 3); if (ctx.input.device === 'touch') point(POP.x - 6, POP.y - 40, 0.2); }
    else if (step === 4 && w.down >= 2 && ctx.input.device === 'touch' && !noteIs) { step = 5; say(TEXT.hold[lang], 4, 2); }
  };
  ctx.world.spawn({ x: 0, y: 0, update: (_a: Actor, dt: number) => {
    menu?.step(dt); if (stopped) return; if (ctx.input.pressed('pause') && !over) { halt(); return; } clock += dt; slow -= dt; if (noteIs && (noteLeft -= dt) <= 0) hush(); if ((handLeft -= dt) <= 0) hand.visible = false; if (bray > 0 && (bray -= dt) <= 0) donkey.setImage('donkey0');
    if (!over) { const { dx, dy, aim } = hands(dt); if (stopped) return; const k = dt * (slow > 0 ? 0.35 : 1); for (let left = Math.min(k, 0.1); left > 0; left -= 0.025) R.step(w, Math.min(left, 0.025), dx, dy); show(aim); teach(); const c = R.count(w); if (c !== w.n) ctx.platform.event('corks_wrong', { n: c }); } else { over += dt; show(null); }
    for (const e of w.events.splice(0)) tell(e); if (w.me.held >= R.pocketOf(w) && !over && w.corks.some((c) => c.st === 'rest' && Math.hypot(c.x - w.me.x, c.y - w.me.y) < 0.5) && saw('full')) say(TEXT.full7[lang], 2.4, 3);
    me.hero(w, dt); for (const m of w.men) men.get(m.id)?.man(m, dt); corks.step(w, dt); scene.step(dt); tally(dt); const left = String(data.fair ? w.down : w.queue.length + w.men.length); if (left !== leftIs) count.setText((leftIs = left)); if (w.down !== downIs) coin.setText(String((downIs = w.down))); tick = tick.filter((f) => f());
    if (!special && clock - talked > 24 && !noteIs && w.down > 3 && lines < 1) { talked = clock; lines++; speak(QIQI[(town + street) % QIQI.length], saved.wear); }
  } });
  rise(ctx); void EDGE;
}
