// One village, season by season: what is decided (fee, door, neighbours), then what happens (paying in, bad luck, counting out, lamps), and the meeting in winter.
import type { Actor, Ctx } from '../../../engine/api/core';
import { clear, CORAL, CREAM, HOUSES, INK, spot, STRIP, SUN, TEAL } from './art';
import { clamp, easeBoth, easeOut, Sheet, Stage } from './kit';
import { begin, bill, build, canCover, coverCost, digging, group, LEAST, limit, MOST, next, offers, OWN, season, seasonOf, shares, THINGS, yearOf, type House, type Report, type Town, type Zone } from './rules';
import { hear } from './sounds';
import { ANIMAL, LOOKS, MISHAP, PEOPLE, say, SEASON, THING, USE, W, ZONE } from './words';

/** What is kept between two visits: the village on its way, and whether the winter meeting is still to come. */
export interface Going { town: Town; meet: boolean }
export const going = (ctx: Ctx): Going | null => ctx.save.get<Going | null>('going', null);
export interface Best { stars: boolean[]; lamps: number }
export const bests = (ctx: Ctx): (Best | null)[] => ctx.save.get<(Best | null)[]>('best', [null, null, null]);
export const starsOf = (t: Town): boolean[] => [!t.broken.length, t.things.slice(3).every(Boolean), t.houses.length >= 22];
export const start = (ctx: Ctx, village: number): void => { ctx.save.set('going', { town: begin(village, 1 + Math.floor(ctx.random.next() * 1e9)), meet: false }); };

const Z = { ground: 0, thing: 2, house: 4, sky: 7, veil: 9, glow: 10, sign: 12, hud: 20, card: 22, fly: 40, over: 100 } as const;
const GO = -574;
/** How large a picture stands beside a text, where it is not a face. */
const BIG: Record<string, number> = { box: 0.52, zone: 1.7, field: 1.3, lamp: 1.6, boat: 1.6, money: 1.5, says: 1.5 };
export const homePic = (h: House): string => 'house' + ((h.who * 7 + h.zone) % HOUSES);

export function villageScene(ctx: Ctx): void {
  const s = new Stage(ctx), L = s.lang, t = (line: string, ...v: (string | number)[]): string => say(line, L, ...v), G = going(ctx) ?? { town: begin(0, 7), meet: false }, T = G.town;
  const name = (h: House): string => t(PEOPLE[h.who][0]), into = (sheet: Sheet, fn: () => void): Sheet => { const below = s.sheet; s.sheet = sheet; fn(); s.sheet = below; return sheet; };
  ctx.audio.music('town', { fade: 1 }); ctx.platform.mayLeave(true); ctx.platform.event('level_start', { level: T.village + 1, turn: T.turn });
  const keep = (): void => ctx.save.set('going', G), wait = (sec: number): Promise<void> => s.run(sec, () => undefined);
  const lesson = T.village === 0 ? T.turn : 9;

  // ───────── The village ─────────

  interface Home { h: House; slot: number; all: Actor[]; glow: Actor; x: number; y: number }
  const homes: Home[] = [], base = s.sheet; let ground: Actor | null = null, field: Actor | null = null, built = new Sheet();
  const veil = s.box(0, 270, 724, 546, '#141d3c', Z.veil); veil.alpha = 0;
  function land(): void {
    const k = 'ground' + seasonOf(T), old = ground; if (old && old.state.k === k) return;
    into(base, () => { ground = s.pic(k, 0, 0, Z.ground); }); ground!.state.k = k; if (old) { const g = ground!; g.layer = Z.ground + 0.5; g.alpha = 0; void s.run(0.9, (q) => { g.alpha = easeBoth(q); }).then(() => { old.kill(); g.layer = Z.ground; clear(ctx, k); }); } else clear(ctx, k);
  }
  function stand(): void {
    built.kill(); built = into(new Sheet(), () => {
      ([0, 1, 2] as Zone[]).forEach((z) => { s.pic('zone' + z, -328, STRIP[z] + (z === 2 ? 46 : 56), Z.thing + 1, 0.74); });
      if (T.things[0]) s.pic('thing0', -30, STRIP[0] - 52, Z.house + 1.5); if (T.things[1]) s.pic('thing1', -24, STRIP[1] + 60, Z.thing); if (T.things[2]) s.pic('thing2', -30, STRIP[2] + 72, Z.thing);
      if (T.things[3]) s.pic('thing3', -322, STRIP[1] - 22, Z.house, 0.72); if (T.things[4]) s.pic('thing4', 304, STRIP[2] + 18, Z.house, 0.98); if (T.things[5]) s.pic('thing5', 302, STRIP[0] - 48, Z.house + 1.6, 1); if (T.things[6]) s.pic('thing6', 302, STRIP[1] + 6, Z.house, 0.98);
      field = s.pic('field' + (seasonOf(T) === 2 ? T.crop : 3), -326, STRIP[0] - 24, Z.thing, 0.78); field.visible = seasonOf(T) !== 3;
    });
  }
  function settle(h: House, soft: boolean): Home {
    let slot = 0; while (homes.some((q) => q.h.zone === h.zone && q.slot === slot)) slot++;
    const [x, y] = spot(h.zone, slot), z = Z.house + (slot > 6 ? 1 : 0), all: Actor[] = []; let glow: Actor;
    into(base, () => { all.push(s.pic(homePic(h), x, y, z, 0.96)); all.push(s.pic('pet' + PEOPLE[h.who][2], x + 27, y - 25, z + 0.3, 0.46)); glow = s.pic('glow', x, y, Z.glow, 0.96); glow.alpha = 0; });
    const home: Home = { h: h, slot: slot, all: all, glow: glow!, x: x, y: y }; homes.push(home);
    if (soft) { const w = all.map((a) => a.scaleX); void s.run(0.5, (k) => all.forEach((a, i) => { const q = k < 0.7 ? easeOut(k / 0.7) * 1.12 : 1.12 - 0.12 * ((k - 0.7) / 0.3); if (a.alive) a.scaleX = a.scaleY = w[i] * q; })); }
    return home;
  }
  const homeOf = (h: House): Home | undefined => homes.find((q) => q.h === h || q.h.who === h.who);
  async function leave(h: House): Promise<void> { const q = homeOf(h); if (!q) return; homes.splice(homes.indexOf(q), 1); q.glow.kill(); await s.run(0.9, (k) => q.all.forEach((a) => { if (a.alive) a.alpha = 1 - k; })); q.all.forEach((a) => a.alive && a.kill()); }
  const hop = (q: Home, high = 12): Promise<void> => s.run(0.32, (k) => q.all.forEach((a, i) => { if (a.alive) a.y = q.y - (i ? 25 : 0) + Math.sin(k * Math.PI) * high; }));

  // ───────── The box ─────────

  const BX = -190, BY = -384; let boxed = new Sheet(), money: Actor[] = [], amount: Actor, purse = T.box, per = 2, lines = new Sheet();
  const floor = BY - 72, level = (v: number): number => clamp(floor + ((v / per) / 10) * 15, floor, BY + 76);
  function chest(): void {
    boxed.kill(); money = []; per = Math.max(2, (shares(T) * 40) / 90);
    boxed = into(new Sheet(), () => { s.pic('box', BX, BY, Z.hud); s.plate('dark', BX, BY - 94, 170, 48, Z.hud + 4); amount = s.text(BX, BY - 94, String(Math.round(purse)), 34, SUN, Z.hud + 5, { width: 160, max: 1 }).actor; });
    fill(purse);
  }
  function fill(v: number): void {
    purse = v; const n = Math.min(100, Math.ceil(v / per)); if (amount?.alive) amount.setText(String(Math.round(v)));
    while (money.length > n) money.pop()!.kill();
    into(boxed, () => { while (money.length < n) { const i = money.length, row = Math.floor(i / 10); money.push(s.pic('coin', BX - 113 + (i % 10) * 25 + (row % 2) * 3, floor + 5 + row * 15, Z.hud + 1 + (row + 1) * 0.02)); } });
  }
  /** Two marks in the box: enough for one cow at a time, and enough for the worst place on its worst day. */
  function marks(): void {
    lines.kill(); if (T.turn < 2) return;
    lines = into(new Sheet(), () => {
      const small = Math.max(OWN, shares(T) * 6), big = Math.max(...([0, 1, 2] as Zone[]).map((z) => bill(T, z, T.cover[z] && canCover(T)))) + small;
      for (const [v, c, icon] of [[small, '#ffffff', 'pet0'], [big, CORAL, 'zone' + ([0, 1, 2] as Zone[]).reduce((a, z) => (bill(T, z, T.cover[z] && canCover(T)) > bill(T, a, T.cover[a] && canCover(T)) ? z : a), 0 as Zone)]] as const) { const y = level(v) + 4; for (let i = 0; i < 11; i++) s.box(BX - 114 + i * 21, y, 13, 4, c, Z.hud + 3, 2); s.plate('chip', BX + 122, y, 46, 40, Z.hud + 5); s.pic(icon, BX + 122, y, Z.hud + 6, icon === 'pet0' ? 0.6 : 0.52); }
    });
  }
  /** Beside the box: what came in this season and what went out, line by line. */
  let book = new Sheet(), notes: [string, number][] = [];
  function note(icon: string, v: number): void {
    notes.push([icon, v]); book.kill();
    book = into(new Sheet(), () => {
      s.plate('card', 168, BY, 352, 212, Z.hud); const list = notes.length > 6 ? [...notes.slice(0, 5), ['', notes.slice(5).reduce((a, n) => a + n[1], 0)] as [string, number]] : notes, two = list.length > 3;
      list.forEach(([i, n], k) => { const x = two ? 86 + Math.floor(k / 3) * 166 : 168, y = BY + 62 - (k % 3) * 62; if (i) s.pic(i, x - 46, y, Z.hud + 1, i.startsWith('pet') ? 0.8 : i === 'money' ? 0.9 : 0.8); s.text(x + 22, y, (n > 0 ? '+' : '−') + Math.abs(Math.round(n)), 34, n > 0 ? '#3d7d4a' : '#b8402c', Z.hud + 1, { width: 110, max: 1 }); });
    });
  }
  let fresh = 0;
  /** Coins run from one place to another. */
  function fly(from: [number, number], to: [number, number], n: number, span = 0.5, gap = 0.05): Promise<void> {
    const all: Promise<void>[] = [];
    into(base, () => { for (let i = 0; i < n; i++) { const a = s.pic('coin', from[0], from[1], Z.fly, 1.1), bend = 40 + (i % 3) * 22; a.alpha = 0; all.push(s.run(span, (k) => { if (!a.alive) return; const e = easeBoth(k); a.alpha = k < 0.05 ? 0 : 1; a.x = from[0] + (to[0] - from[0]) * e; a.y = from[1] + (to[1] - from[1]) * e + Math.sin(k * Math.PI) * bend; }, i * gap).then(() => { a.kill(); if (++fresh % 2) hear(ctx, 'coin', { volume: 0.22, rate: 1.25 - 0.45 * clamp(purse / (shares(T) * 40), 0, 1) }); })); } });
    return Promise.all(all).then(() => undefined);
  }

  // ───────── The board at the top ─────────

  let hud = new Sheet(), lamps: Actor;
  function head(): void {
    hud.kill(); hud = into(new Sheet(), () => {
      s.button(-308, 594, 88, 78, '', Z.hud, 'menu', menu, { icon: 'menu', back: true }); s.print(-8, 596, t(W.year, yearOf(T) + 1, t(SEASON[seasonOf(T)])), 42, CREAM, Z.hud + 1, 440);
      s.pic('lamp', 252, 596, Z.hud + 1, 0.95); lamps = s.text(312, 594, String(T.houses.length), 38, SUN, Z.hud + 1, { width: 80, max: 1 }).actor;
    });
  }

  // ───────── Talking, and a button to go on ─────────

  let low = new Sheet();
  const pressOn = (label: string, tag = 'next', look = 'primary'): Promise<void> => new Promise((done) => { let b = new Sheet(); b = into(new Sheet(), () => { s.button(0, GO, 520, 100, label, Z.card, tag, () => { b.kill(); done(); }, { look: look, size: 38, first: true }); }); low.actors.push(...b.actors); });
  function speak(face: string, text: string, who?: string): Sheet { return into(new Sheet(), () => { s.plate('card', 0, -138, 700, 224, Z.card); s.pic(face, -270, -140, Z.card + 1, BIG[face.replace(/[0-9]+.*$/, '')] ?? 1.22); if (who) s.print(62, -62, who, 30, TEAL, Z.card + 1, 500); s.text(62, who ? -152 : -138, text, 31, INK, Z.card + 1, { width: 500, max: who ? 4 : 5 }); }); }
  async function talk(face: string, text: string, who?: string, label = t(W.next)): Promise<void> { const c = speak(face, text, who); await s.fade(c.actors.slice(), 0.2); await pressOn(label); c.kill(); }
  let toastSheet = new Sheet(); function toast(text: string): void { toastSheet.kill(); const q = into(new Sheet(), () => { s.plate('dark', 0, 40, 690, 76, Z.fly); s.text(0, 40, text, 28, CREAM, Z.fly + 1, { width: 660, max: 2 }); }); toastSheet = q; void s.run(3.2, () => undefined).then(() => q.kill()); }

  // ───────── Deciding ─────────

  let held = -1, ghost: Actor | null = null, hx = 0, hy = 0;
  ctx.world.spawn({ x: 0, y: 0, update: () => {
    const p = ctx.input.pointer; if (p.pressed && s.depth === 0 && lesson >= 1 && plan.actors.length && Math.abs(p.y + 190) < 73) { held = clamp(Math.round(p.x / 234) + 1, 0, 2); hx = p.x; hy = p.y; }
    if (held < 0 || !plan.actors.some((a) => a.alive)) { ghost?.kill(); ghost = null; held = -1; return; }
    const h = T.door[held]; if (!h) { held = -1; return; }
    if (p.down && !ghost && Math.hypot(p.x - hx, p.y - hy) > 30) into(base, () => { ghost = s.pic('face' + h.who + '-' + h.purse, p.x, p.y, Z.fly); });
    if (p.down && ghost) { ghost.x = p.x; ghost.y = p.y + 20; }
    if (!p.down) { if (ghost) { ghost.kill(); ghost = null; if (p.y > 0) { if (T.took !== held) { T.took = held; hear(ctx, 'door', { volume: 0.35 }); decide(); } } else toast(t('Bring them into the village.|村の中まで連れていこう。|带到村子里再松手。')); } held = -1; }
  } });
  let quick: Record<string, () => void> = {};
  ctx.world.spawn({ x: 0, y: 0, update: () => { if (s.depth === 0 && plan.actors.some((a) => a.alive)) for (const k of Object.keys(quick)) if (ctx.input.pressed(k)) { quick[k](); return; } } });
  let plan = new Sheet(), finger: Actor | null = null;
  function decide(): void {
    const at = s.where(); plan.kill(); marks(); quick = {};
    plan = into(new Sheet(), () => {
      const sky = lesson >= 2, fee = lesson >= 1;
      if (sky) ([0, 1, 2] as Zone[]).forEach((z, i) => {
        const x = (i - 1) * 234, on = T.cover[group(T, z)[0]], here = shares(T, z) > 0, can = canCover(T) && here, face = s.plate(on && can ? 'asked' : 'card', x, -58, 226, 104, Z.card);
        s.pic('zone' + z, x - 78, -58, Z.card + 1, 0.8); s.pic('says' + T.says[z], x - 14, -56, Z.card + 1, 0.95);
        if (can) { s.pic('boat', x + 66, -42, Z.card + 1, 0.72); if (on) s.pic('tick', x + 92, -24, Z.card + 2, 0.6); s.pic('coin', x + 46, -88, Z.card + 1, 0.8); s.text(x + 80, -88, String(coverCost(T, group(T, z)[0])), 27, INK, Z.card + 1, { width: 60, max: 1 }); }
        s.press([face], 226, 104, 'cover-' + z, quick[['river', 'slope', 'sea'][z]] = () => { if (can) { const g = group(T, z); g.forEach((q) => { T.cover[q] = !on; }); hear(ctx, on ? 'pop' : 'bell', { volume: 0.35 }); if (!on) toast(t(LOOKS[T.says[z]]) + ' ' + t(W.covHint)); decide(); } else toast(canCover(T) ? t(LOOKS[T.says[z]]) : t(W.noBoat)); });
      });
      if (fee) T.door.forEach((h, i) => {
        const x = (i - 1) * 234, on = T.took === i, face = s.plate(on ? 'picked' : 'card', x, -190, 226, 146, Z.card); s.pic('face' + h.who + '-' + h.purse, x - 60, -192, Z.card + 1, 0.92); s.print(x + 52, -142, name(h), 28, INK, Z.card + 1, 112);
        s.pic('zone' + h.zone, x + 24, -190, Z.card + 1, 0.66); s.pic('pet' + PEOPLE[h.who][2], x + 78, -190, Z.card + 1, 0.74); for (let q = 0; q < h.shares; q++) s.pic('coin', x + 52 + (q - (h.shares - 1) / 2) * 34, -234, Z.card + 1, 1.05);
        s.press([face], 226, 146, 'door-' + i, quick['guest' + (i + 1)] = () => { T.took = on ? -1 : i; hear(ctx, on ? 'pop' : 'door', { volume: 0.35 }); decide(); });
      });
      s.plate('card', 168, BY, 352, 212, Z.card); s.text(168, BY + 78, t('Each share pays|ひと口あたり|每份收'), 27, '#6a6f8a', Z.card + 1, { width: 320, max: 1 }); s.print(168, BY + 22, String(T.fee), 78, INK, Z.card + 1, 130);
      if (fee) { const step = (d: number): void => { const v = clamp(T.fee + d, LEAST, MOST); if (v === T.fee) { hear(ctx, 'nope', { volume: 0.3 }); return; } T.fee = v; hear(ctx, 'bead', { volume: 0.4, rate: 0.8 + v * 0.04 }); decide(); }; quick.less = () => step(-1); quick.more = () => step(1); s.button(168 - 118, BY + 20, 88, 88, '', Z.card + 1, 'less', () => step(-1), { icon: 'minus', quiet: true }); s.button(168 + 118, BY + 20, 88, 88, '', Z.card + 1, 'more', () => step(1), { icon: 'plus', quiet: true }); }
      const d = fee ? digging(T).length : 0; s.text(168, BY - 44, t(W.takes, shares(T) * T.fee), 27, INK, Z.card + 1, { width: 330, max: 1 }); if (fee) { if (d) s.pic('pocket', 168 - 142, BY - 78, Z.card + 1, 0.62); s.text(168 + (d ? 18 : 0), BY - 80, d ? t(W.digs, d) : t(W.digsNone), 25, d ? '#b8402c' : '#3d7d4a', Z.card + 1, { width: d ? 280 : 330, max: 1 }); }
      s.button(0, GO, 560, 100, t(W.go), Z.card, 'go', () => { void turn(); }, { look: 'primary', size: 40, first: true });
      if (lesson === 0 && T.turn === 0) finger = s.pic('finger', 150, GO - 40, Z.fly, 0.9); else finger = null;
    });
    pockets(); if (at) s.focus(at); if (finger) { const f = finger, y = f.y, beat = (): void => { if (f.alive) void s.run(1.4, (k) => { if (f.alive) f.y = y + Math.sin(k * Math.PI) * 16; }).then(beat); }; beat(); }
  }
  /** Houses that would have to dig deep show their pocket already while the beads are moved. */
  let bags = new Sheet(); function pockets(): void { bags.kill(); if (lesson < 1) return; bags = into(new Sheet(), () => { for (const h of digging(T)) { const q = homeOf(h); if (q) s.pic('pocket', q.x - 24, q.y + 32, Z.sign, 0.54); } }); }

  // ───────── One season runs ─────────

  async function turn(): Promise<void> {
    if (finger?.alive) finger.kill(); plan.kill(); bags.kill(); lines.kill(); toastSheet.kill(); notes = []; low = new Sheet(); s.steer = false;
    const door = T.door[T.took], frown = T.says.slice(), fee = T.fee, crop = T.crop, sn = seasonOf(T), r = season(T), many = T.turn >= 4;
    if (r.joined && door) { settle(door, true); hear(ctx, 'door', { volume: 0.4 }); lamps.setText(String(homes.length)); fill(purse + 5 * door.shares); await talk('face' + door.who + '-' + door.purse, t(PEOPLE[door.who][1]), name(door)); }
    // Everybody walks to the box. Whoever has to dig is slower.
    const list = homes.slice(), gap = Math.min(0.16, 2.2 / list.length); let slow = 0;
    const paying = list.map(async (q, i) => { await wait(0.05 + i * gap); const hard = fee > limit(q.h.purse, sn, crop); void hop(q); await fly([q.x, q.y], [BX, BY + 40], hard ? 1 : Math.min(3, 1 + q.h.shares), 0.5); if (hard) { slow++; let bag: Actor; into(base, () => { bag = s.pic('pocket', q.x - 24, q.y + 34, Z.sign, 0.6); }); await wait(0.9); await fly([q.x, q.y], [BX, BY + 40], 1, 0.9); bag!.kill(); } fill(purse + fee * q.h.shares); });
    await Promise.all(paying); note('money', list.reduce((a, q) => a + fee * q.h.shares, 0)); if (r.paidCover) { note('boat', -r.paidCover); hear(ctx, 'bell', { volume: 0.3 }); await fly([BX, BY + 40], [380, 40], 4, 0.6); fill(purse - r.paidCover); }
    if (slow && T.turn > 0 && !ctx.save.get('dug', false)) { ctx.save.set('dug', true); await talk('pocket', t(W.dig1)); }
    // Bad luck of single houses, one after the other.
    const pay = async (h: House, cost: number): Promise<void> => { const q = homeOf(h), give = Math.min(purse, cost); if (!q) return; if (give > 0) { hear(ctx, 'coins', { volume: 0.25 }); const n = Math.min(6, Math.max(2, Math.round(give / 12))); const go = fly([BX, BY + 30], [q.x, q.y], n, 0.5, 0.06); fill(purse - give); await go; await hop(q, 16); } if (give < cost) into(marked, () => { s.pic('cross', q.x, q.y + 38, Z.sign, 0.7); }); };
    const marked = new Sheet(); let first = true;
    for (const x of r.own) {
      const q = homeOf(x.house); let ring: Actor | null = null; if (q) into(marked, () => { ring = s.plate('picked', q.x, q.y, 92, 96, Z.house - 0.5); });
      const c = speak('face' + x.house.who + '-' + x.house.purse, t(MISHAP[x.what], name(x.house), t(ANIMAL[PEOPLE[x.house.who][2]])), t(W.coins, x.cost)); if (many && !first) await wait(1.1); else await pressOn(many && r.own.length > 1 ? t(W.payAll, r.own.reduce((a, o) => a + o.cost, 0)) : t(W.pay, x.cost), 'pay'); first = false;
      note('pet' + PEOPLE[x.house.who][2], -x.cost); await pay(x.house, x.cost); await wait(many ? 0.1 : 0.4); c.kill(); if (ring) (ring as Actor).kill();
    }
    // Then what comes to a whole place at once.
    for (const x of r.sky) {
      ctx.audio.music(null, { fade: 0.6 }); const wet = x.zones[0] === 0, sound = ctx.audio.loop(wet ? 'water' : 'wind', { volume: 0.4 }), hit = homes.filter((q) => x.zones.includes(q.h.zone)); if (!wet) hear(ctx, 'chime', { volume: 0.3 });
      const cloth = new Sheet(); into(cloth, () => { for (const z of x.zones) { const a = s.pic('sky' + z, 0, STRIP[z] - (z === 0 ? 120 : 0), Z.sky); a.alpha = 0; const y = STRIP[z] + (z === 0 ? -14 : 14); void s.run(1.8, (k) => { a.alpha = z === 0 ? 0.86 * Math.min(1, k * 2) : easeOut(k); if (z === 0) a.y = y - 100 * (1 - easeOut(k)); else a.y = y + 24 * (1 - easeOut(k)); if (z === 2) a.x = -40 + 40 * easeOut(k); }); } });
      await wait(1.6); into(marked, () => { for (const q of hit) s.plate('picked', q.x, q.y, 90, 92, Z.house - 0.5); });
      const line = t(x.zones.length > 1 ? W.sky12 : [W.sky0, W.sky1, W.sky2][x.zones[0]], t(W.houses, hit.length)); await talk('zone' + x.zones[0], line, t(W.coins, x.cost));
      await talk(x.neighbours > 0 ? 'boat' : 'says2', (x.neighbours > 0 ? t(W.neighbours, x.neighbours) : t(W.alone)) + (x.zones.some((z) => T.things[z]) ? ' ' + t(W.wall) : '') + (ctx.save.get('seen', 0) < 2 ? '\n' + t(W.one) : ''), undefined, t(W.payAll, x.cost)); ctx.save.set('seen', ctx.save.get('seen', 0) + 1);
      note('zone' + x.zones[0], -x.cost); const each = x.cost / Math.max(1, hit.reduce((a, q) => a + q.h.shares, 0)); await Promise.all(hit.map(async (q, i) => { await wait(i * 0.22); await pay(q.h, Math.min(each * q.h.shares, Math.max(0, purse))); })); if (r.need <= r.had) fill(Math.max(0, purse));
      sound.stop(); await s.run(1, (k) => cloth.actors.forEach((a) => { if (a.alive) a.alpha *= 1 - k * 0.3; })); cloth.kill();
    }
    fill(r.after); marked.kill();
    // Evening: one lamp for each house.
    const gone = r.left.map((x) => x.house); 
    void s.run(0.8, (k) => { veil.alpha = 0.5 * k; }); const lit = homes.filter((q) => !gone.some((h) => h.who === q.h.who)); await Promise.all(lit.map((q, i) => s.run(0.35, (k) => { if (q.glow.alive) q.glow.alpha = k; }, 0.3 + i * 0.05)));
    const short = r.need > r.had, spared = !r.sky.length && frown.some((v) => v === 2) && !short; hear(ctx, short ? 'sigh' : 'chime', { volume: 0.35 });
    if (short) await talk('box', t(W.short, Math.round(r.need - r.had))); else if (T.turn < 6 || r.sky.length) await talk('lamp', t(r.need ? W.full : W.quiet)); else toast(t(spared ? W.passed : r.need ? W.full : W.quiet));
    for (const why of ['price', 'empty', 'full'] as const) { const q = r.left.filter((x) => x.why === why).map((x) => x.house); if (!q.length) continue; const names = q.slice(0, 2).map(name).join(t(', |、|、')) + (q.length > 2 ? t(W.more, q.length - 2) : ''); hear(ctx, 'sigh', { volume: 0.3 }); void Promise.all(q.map(leave)); await talk('face' + q[0].who + '-' + q[0].purse, t(why === 'price' ? W.leftPrice : why === 'empty' ? W.leftEmpty : W.leftFull, names) + (why === 'empty' ? ' ' + t(W.back) : '')); lamps.setText(String(homes.length)); }
    await advice(r); if (!r.sky.length && !short) await wait(0.7); ctx.audio.music('town', { fade: 2 });
    if (seasonOf(T) === 3) { G.meet = true; keep(); await meeting(); }
    dawn();
  }
  /** Two people come by when the same thing went wrong twice running. */
  async function advice(r: Report): Promise<void> {
    const b = T.broken, two = (a: number | undefined): boolean => a === T.turn - 1;
    if (b.length > 1 && b[b.length - 1].turn === T.turn && two(b[b.length - 2].turn)) await talk('clerk', t(W.clerk, t(ZONE[([0, 1, 2] as Zone[]).reduce((a, z) => (shares(T, z) > shares(T, a) ? z : a), 0 as Zone)])), t(W.clerkName));
    if (r.left.some((x) => x.why === 'price')) { if (ctx.save.get('priced', -9) === T.turn - 1) await talk('face0-0', t(W.notWant), t(PEOPLE[0][0])); ctx.save.set('priced', T.turn); }
  }
  function dawn(): void {
    G.meet = false; if (!next(T)) { ctx.save.set('ended', T); ctx.save.set('going', null); ctx.goto('end'); return; }
    keep(); void s.run(0.8, (k) => { veil.alpha = 0.5 * (1 - k); homes.forEach((q) => { if (q.glow.alive) q.glow.alpha = 1 - k; }); }); if (T.village === 0 && T.turn < 5) { ctx.goto('village'); return; } morningShow();
  }
  function morningShow(): void { land(); stand(); head(); chest(); void hello(); }
  async function hello(): Promise<void> {
    low = new Sheet(); book.kill(); marks(); const sn = seasonOf(T), v = T.village === 0;
    if (v && T.turn < 5) await talk(['box', 'money', 'oldman', 'thing3', 'field0'][T.turn], t([W.s1, W.s2, W.s3, W.s4, W.s5][T.turn]));
    else if (!v && T.turn === 0) await talk('oldman', t([W.s1, W.noBoat, W.twin][T.village]), t(W.oldName));
    else if (sn === 2) await talk('field' + T.crop, t([W.poor, W.even, W.rich][T.crop]) + ' ' + t(W.autumn));
    if (!v && T.turn === 0) T.fee = 10;
    const worst = Math.max(...T.says); if (T.turn >= 2 && worst > 0 && (T.turn < 10 || worst === 2)) await talk('oldman', t(LOOKS[worst]), t(W.oldName) + t(': |：|：') + ([0, 1, 2] as Zone[]).filter((z) => T.says[z] === worst).map((z) => t(ZONE[z])).join(t(', |、|、')));
    decide();
  }

  // ───────── Winter ─────────

  function meeting(): Promise<void> {
    return new Promise((done) => {
      let pick = -1; const draw = (close: () => void): void => { page.kill(); page = into(new Sheet(), () => {
        const list = offers(T), per1 = (v: number): number => Math.floor(v / Math.max(1, shares(T))); s.print(0, 560, t(W.meeting), 46, CREAM, Z.over + 1, 660); s.pic('money', -78, 484, Z.over + 1, 0.8); s.text(20, 484, String(Math.round(T.box)), 40, SUN, Z.over + 1, { width: 160, max: 1 });
        list.forEach((i, k) => { const y = 380 - k * 152, can = T.box >= THINGS[i].cost, face = s.plate(pick === i ? 'picked' : 'card', 0, y, 690, 142, Z.over + 1); if (!can) face.alpha = 0.62; s.pic('thing' + i, i < 3 ? -262 : -276, y, Z.over + 2, i < 3 ? 0.2 : 0.95).visible = i > 2; if (i < 3) { s.pic('zone' + i, -276, y, Z.over + 2, 1.1); } s.print(-24, y + 34, t(THING[i]), 36, INK, Z.over + 2, 380); s.text(-24, y - 24, t(USE[i]), 26, '#5a607a', Z.over + 2, { width: 390, max: 2 }); s.pic('coin', 222, y, Z.over + 2, 1.2); s.text(284, y, String(THINGS[i].cost), 36, can ? INK : '#a05a4a', Z.over + 2, { width: 100, max: 1 }); s.press([face], 690, 142, 'thing-' + i, () => { if (!can) { hear(ctx, 'nope', { volume: 0.4 }); return; } pick = pick === i ? -1 : i; draw(close); }); });
        const after = pick < 0 ? T.box : T.box - THINGS[pick].cost, each = per1(after), note = !list.some((i) => T.box >= THINGS[i].cost) && pick < 0 ? t(W.cannot, Math.round(T.box)) : t(W.leaves, Math.round(after), each) + '\n' + t(each < 14 ? W.thin : W.okay); s.plate('dark', 0, -296, 690, 130, Z.over + 1); s.text(0, -296, note, 30, each < 14 && pick >= 0 ? '#ffb8a0' : CREAM, Z.over + 2, { width: 640, max: 3 });
        if (pick >= 0) s.button(0, -430, 520, 104, t(THING[pick]), Z.over + 1, 'build', () => { const i = pick; if (!build(T, i)) return; hear(ctx, 'build', { volume: 0.5 }); keep(); pick = -1; stand(); fill(T.box); draw(close); }, { look: 'primary', size: 42, first: true });
        s.button(0, -560, 520, 100, t(W.keep), Z.over + 1, 'keep', () => { close(); done(); }, { look: pick < 0 ? 'primary' : undefined, size: 34, first: pick < 0 });
      }); };
      let page = new Sheet(); s.open((close) => { s.plate('veil', 0, 0, 724, 1284, Z.over); draw(close); }, () => page.kill());
    });
  }
  function menu(): void {
    let sure = false; s.open((close) => {
      s.plate('veil', 0, 0, 724, 1284, Z.over); s.pic('box', 0, 420, Z.over + 1, 0.9); s.pic('lid', 0, 526, Z.over + 2, 0.9); s.print(0, 240, t(W.paused), 46, CREAM, Z.over + 1, 660);
      s.button(0, 60, 480, 108, t(W.resume), Z.over + 1, 'resume', close, { look: 'primary', size: 42, first: true, back: true }); s.button(0, -80, 480, 96, t(W.quit), Z.over + 1, 'quit', () => ctx.goto('choose'), { size: 32 }); let say1: Actor | null = null;
      s.button(0, -204, 480, 96, t(W.restart), Z.over + 1, 'restart', () => { if (!sure) { sure = true; if (say1) say1.visible = true; return; } start(ctx, T.village); ctx.goto('village'); }, { size: 32 }); say1 = s.text(0, -290, t(W.sure), 28, SUN, Z.over + 1, { width: 600 }).actor; say1.visible = false;
      s.plate('dark', 0, -430, 680, 130, Z.over + 1); s.text(0, -430, t(W.line), 28, CREAM, Z.over + 2, { width: 620, max: 3 });
    });
  }

  // ─────────

  land(); stand(); head(); chest(); for (const h of T.houses) settle(h, false);
  if (G.meet) void meeting().then(dawn); else void hello();
}
