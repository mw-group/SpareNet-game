// The Tailor Above the Clouds, the fitting room: the person in the middle, the shelves below, the wishes above.
import type { Ctx } from '../../../engine/api/core';
import type { Place } from './figure';
import { Doll, Figure } from './doll';
import { complete, met, type Guest } from './guests';
import { CREAM, GREY, H, INK, L, RED, Sheet, Stage, W } from './kit';
import { FITTING } from './look';
import { hear, MUSIC } from './sounds';
import { callers, openIds, progress, save, startLook } from './store';
import { anyLook, DYES, garment, GARMENTS, MAIN, PATTERNS, STUFF_NAMES, TABS, TRIMS, type Choice, type Look, type T } from './wardrobe';

export interface FitData { guest?: number; free?: boolean }

type Aspect = 'cut' | 'stuff' | 'pattern' | 'ground' | 'figure' | 'trim';
const ASPECTS: readonly Aspect[] = ['cut', 'stuff', 'pattern', 'ground', 'figure', 'trim'];
/** The person: where the feet are, and how tall with and without the wishes above. */
const SOLE = -238, FAR = { guest: 694, free: 830 };
/** How near one comes to what is being changed. */
const NEAR: Record<Place, number> = { dress: 1, top: 1.32, outer: 1.18, bottom: 1.3, shoes: 1.9, hat: 1.9, neck: 1.7 };
const NOTHING = 'none';

const same = (a: Look, b: Look) => JSON.stringify(a) === JSON.stringify(b);

export function helpPage(s: Stage, done: () => void = () => undefined): void {
  const before = s.sheet, page = new Sheet();
  s.sheet = page;
  s.depth++;
  s.box(0, 0, W + 1400, H + 600, '#33405cb0', L.sheet + 40).onTap(() => undefined);
  s.print(0, 436, s.say('help'), 46, INK, L.sheet + 42);
  let y = 366;
  for (let i = 1; i <= 4; i++) {
    s.print(-272, y - 22, String(i), 42, RED, L.sheet + 42);
    y -= s.text(35, y, s.say('help' + i), 31, INK, L.sheet + 42, { width: 510, align: 'left', top: true }).height + 36;
  }
  const low = y - 40;
  s.plate('paper', 0, (500 + low - 70) / 2, 664, 500 - low + 70, L.sheet + 41);
  s.button(0, low, 300, 92, s.say('ok'), L.sheet + 42, 'ok', () => { page.kill(); s.depth--; s.sheet = before; done(); }, { look: 'coral', back: true, first: true });
}

export function fitScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), d = (data ?? {}) as FitData;
  const wait = s.text(0, 0, s.say('wait'), 34, INK, L.top);
  void Promise.all([d.free ? null : ctx.content.get<Guest>('guests', d.guest ?? 0), ctx.load(FITTING)]).then(([guest]) => { wait.actor.kill(); room(ctx, s, d, guest); });
}

function room(ctx: Ctx, s: Stage, d: FitData, guest: Guest | null): void {
  const p = progress(ctx), free = !guest, everybody = callers(ctx);
  const have = openIds(ctx, free);
  const open = (id: string): boolean => have.has(id);
  /** What came with the last parcel is marked on the shelf. */
  const fresh = new Set<string>(!free && d.guest ? everybody[d.guest - 1].gift : []);
  let who = free ? p.freeWho : guest!.id;
  let look: Look = free ? p.freeLook ?? startLook() : p.now?.guest === guest!.id ? p.now.look : guest!.own;
  look = JSON.parse(JSON.stringify(look)) as Look;
  const past: string[] = [];
  let place: Place = look.dress ? 'dress' : 'top', aspect: Aspect = 'cut';
  let got: boolean[] = guest ? met(guest, look) : [];
  /** The other half of the choice between a dress and two pieces, to return to. */
  const aside: { dress?: Choice; top?: Choice; bottom?: Choice } = {};
  if (MUSIC.shop) ctx.audio.music('shop', { volume: 0.5, fade: 1 });

  // ───────── The person ─────────
  const doll = new Doll(ctx, 'me');
  const all = s.sheet;
  let figure: Figure | null = null;
  // The view: all of the person, or nearer to the head or to the feet. The wall moves along.
  const far = free ? FAR.free : FAR.guest, home = SOLE + far * 586 / 1240, ceiling = free ? 600 : 452;
  const wall = s.pic('bg-fit', 0, 249, L.back), wallScale = wall.scaleX;
  const view = { y: home, high: far };
  const aim = (): { y: number; high: number } => {
    const high = far * NEAR[place];
    if (place === 'shoes' || place === 'bottom' || place === 'dress') return { high, y: SOLE + high * 586 / 1240 };
    return { high, y: ceiling - 14 - high * 600 / 1240 };
  };
  const see = (dt: number): void => {
    const to = aim(), k = 1 - Math.exp(-dt * 5.5);
    view.y += (to.y - view.y) * k; view.high += (to.high - view.high) * k;
    const z = view.high / far;
    wall.y = view.y + (249 - home) * z; wall.scaleX = wall.scaleY = wallScale * z;
    if (figure) { figure.y = view.y; figure.high = view.high; }
  };
  s.box(0, ceiling + 300, W + 1400, 600, '#f3e6cc', L.desk - 1);
  s.box(0, ceiling, W + 1400, 4, '#dcc9a2', L.desk - 1);
  const keep = (): void => save(ctx, (q) => { if (free) { q.freeWho = who; q.freeLook = look; } else q.now = { guest: guest!.id, look }; });
  const redraw = async (): Promise<void> => {
    keep();
    if (!(await doll.show(who, look))) return;
    if (!figure) {
      s.sheet = all;
      const f = figure = new Figure(s, doll, 0, view.y, view.high, L.person);
      f.alpha = 0;
      void s.run(0.25, (k) => { f.alpha = k; });
    }
  };
  // Touching what is worn chooses it below.
  const touch = s.box(0, (ceiling - 262) / 2, 420, ceiling + 262, '#ffffff01', L.person + 1);
  touch.onTap(() => {
    if (s.depth || s.calm > 0 || !figure) return;
    const [u, v] = figure.spot(ctx.input.pointer.x, ctx.input.pointer.y), hit = u > 0 && u < 1 && v > 0 && v < 1 ? doll.at(u, v) : null;
    if (!hit || hit === place) return;
    place = hit; aspect = 'cut';
    hear(ctx, 'tap', { volume: 0.6 });
    shelves();
  });

  // ───────── Above: the wishes, or who and where ─────────
  s.button(-282, 640, 128, 58, s.say('back'), L.paper, 'back', () => ctx.goto('title'), { size: 25, look: 'cream', back: true });
  s.button(292, 640, 104, 58, '?', L.paper, 'help', () => helpPage(s), { size: 30, look: 'cream' });
  const head = s.print(0, 640, '', 32, INK, L.paper, 380);
  let strip = new Sheet();
  let spoken = 0;
  const inStrip = (fn: () => void): void => { const b = s.sheet; strip.kill(); strip = new Sheet(); s.sheet = strip; fn(); s.sheet = b; };
  const wishes = (): void => inStrip(() => {
    if (!guest) return;
    s.plate('paper', 0, 528, 700, 150, L.paper);
    guest.wishes.forEach((w, i) => {
      const y = 572 - i * 44;
      s.pic(got[i] ? 'knob' : 'knob-off', -308, y, L.text, 0.4);
      s.text(-282 + 300, y, s.t(w.note), 27, got[i] ? GREY : INK, L.text, { width: 600, align: 'left', max: 1 });
    });
  });
  /** The guest says something; after a while the wishes are back. */
  const speak = (text: string, golden: boolean): void => {
    const mine = ++spoken;
    inStrip(() => {
      s.plate('paper', 0, 528, 700, 150, L.paper);
      const face = golden ? [s.pic('knob', -296, 528, L.text, 0.72)] : [];
      const line = s.text(golden ? 40 : 0, 528, text, 31, INK, L.text, { width: golden ? 560 : 630, max: 3 }).actor;
      void s.fade([line, ...face], 0.18);
      void s.run(golden ? 3.2 : 6, () => undefined).then(() => { if (mine === spoken) wishes(); });
    });
  };

  // ───────── Changing ─────────
  const change = (next: Look, sound: string): void => {
    if (same(next, look)) return;
    past.push(JSON.stringify(look));
    if (past.length > 40) past.shift();
    look = next;
    hear(ctx, sound, { volume: 0.7 });
    after();
  };
  const after = (): void => {
    void redraw();
    figure?.glance();
    if (guest) {
      const now = met(guest, look), i = now.findIndex((v, k) => v && !got[k]), changed = now.some((v, k) => v !== got[k]);
      got = now;
      if (i >= 0) {
        spoken++;
        hear(ctx, 'glad', { volume: 0.8 });
        figure?.smile();
        speak(now.every(Boolean) ? s.t(guest.wishes[i].glad) + ' ' + s.say('allMet') : s.t(guest.wishes[i].glad), true);
      } else if (changed) { spoken++; wishes(); }
    }
    side();
    shelves();
  };
  const put = (c: Choice): void => {
    const next: Look = { ...look, [place]: c };
    if (place === 'dress') { if (look.top) aside.top = look.top; if (look.bottom) aside.bottom = look.bottom; delete next.top; delete next.bottom; }
    if (place === 'top' || place === 'bottom') {
      if (look.dress) aside.dress = look.dress;
      delete next.dress;
      // Two pieces belong together: the other one comes from last time, or plain from the shelf.
      const other = place === 'top' ? 'bottom' : 'top';
      if (!next[other]) next[other] = aside[other] ?? { id: other === 'top' ? 't-shirt' : 'b-long', stuff: 'cotton', pattern: 'plain', a: 'cream', b: c.a === 'cream' ? 'ink' : c.a, trim: 'none' };
    }
    // A hem is to be seen: a trimmed top hangs out.
    if (place === 'top' && c.trim !== 'none' && c.trim !== look.top?.trim) next.untucked = true;
    change(next, look[place]?.id === c.id ? 'cloth' : 'wear');
  };
  /** What a new piece at this place would be made of. */
  const base = (): Choice => look[place] ?? aside[place as 'dress'] ?? { id: '', stuff: 'cotton', pattern: 'plain', a: place === 'shoes' ? 'walnut' : 'cream', b: 'ink', trim: 'none' };

  const undo = (): void => {
    if (!past.length || s.depth || s.calm > 0) return;
    look = JSON.parse(past.pop()!) as Look;
    if (!look[place] && MAIN.includes(place)) place = look.dress ? 'dress' : 'top';
    hear(ctx, 'off', { volume: 0.6 });
    after();
  };
  all.add(ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => { see(dt); if (ctx.input.pressed('undo')) undo(); } }));

  // ───────── Beside the person ─────────
  let edge = new Sheet();
  const side = (): void => {
    const b = s.sheet;
    edge.kill(); edge = new Sheet(); s.sheet = edge;
    const small = (y: number, right: boolean, label: string, tag: string, go: () => void): void => { s.button(right ? 280 : -280, y, 146, 64, label, L.paper, tag, go, { look: 'cream', size: 25 }); };
    if (past.length) small(330, false, s.say('undo'), 'undo', undo);
    if (look.top && look.bottom) small(246, false, s.say(look.untucked ? 'tuckIn' : 'tuckOut'), 'tuck', () => change({ ...look, untucked: !look.untucked }, 'cloth'));
    if (guest && !got.every(Boolean)) small(330, true, s.say('ask'), 'ask', () => { const i = got.findIndex((v) => !v); if (i >= 0) speak(s.t(guest.wishes[i].hint), false); });
    if (free) {
      small(330, true, s.say('dice'), 'dice', () => { change(anyLook((n) => ctx.random.int(0, n - 1), open), 'wear'); place = look.dress ? 'dress' : 'top'; shelves(); });
      small(246, true, s.say('person'), 'person', () => { who = everybody[(everybody.findIndex((g) => g.id === who) + 1) % everybody.length].id; label(); void redraw(); });
    }
    const all3 = !guest || got.every(Boolean);
    s.button(268, -196, 176, 88, s.say(free ? 'shoot' : 'done'), L.paper, 'done', finish, { look: all3 ? 'coral' : 'blue', size: free ? 28 : 32 });
    s.sheet = b;
  };
  const label = (): void => {
    const g = everybody.find((v) => v.id === who)!;
    head.setText(s.t(g.name));
  };
  const finish = (): void => {
    if (!complete(look)) { speak(s.say('noShoes'), false); return; }
    if (!guest) { ctx.goto('photo', { free: true }); return; }
    const n = got.filter(Boolean).length;
    if (!n) { speak(s.say('notYet', s.t(guest.wishes[0].hint)), false); return; }
    if (n === 3) { ctx.goto('photo', { guest: d.guest }); return; }
    void ctx.ui.dialog({ title: s.say('leaveTitle'), text: s.say('leaveText', n), buttons: [s.say('stay'), s.say('leave')], back: 0 }).then((b) => { if (b === 1) ctx.goto('photo', { guest: d.guest }); });
  };

  // ───────── Below: the shelves ─────────
  s.plate('paper', 0, -478, 740, 416, L.desk);
  s.box(0, -478, W + 1400, 408, '#f3e6cc', L.desk - 1);
  s.box(0, -1080, W + 1400, 800, '#f3e6cc', L.desk - 1);
  let shelf = new Sheet();
  const shelves = (): void => {
    const b = s.sheet;
    shelf.kill(); shelf = new Sheet(); s.sheet = shelf;
    TABS.forEach((t, i) => {
      const x = (i - 3) * 99, on = t.place === place, w = 94;
      const face = s.plate(on ? 'btn-coral' : 'btn-cream', x, -326, w, 86, L.paper);
      const icon = s.sheet.add(ctx.world.spawn({ x, y: -314, image: 'th-' + (look[t.place]?.id ?? t.icon), size: { width: 50, height: 50 }, layer: L.text }));
      icon.alpha = look[t.place] ? 1 : 0.6;
      const word = s.print(x, -352, s.t(t.name), 22, on ? CREAM : INK, L.text, w - 12);
      s.press([face, icon, word], w, 86, 'tab-' + t.place, () => { if (place !== t.place) { place = t.place; aspect = 'cut'; shelves(); } });
    });
    const now = look[place], main = MAIN.includes(place);
    const shown = ASPECTS.filter((a) => a === 'cut' || (now && (a !== 'trim' || main)));
    if (!shown.includes(aspect)) aspect = 'cut';
    if (now) shown.forEach((a, i) => {
      const w = 690 / shown.length, x = -345 + w * (i + 0.5), on = a === aspect;
      s.button(x, -402, w - 6, 52, s.say(a), L.paper, 'aspect-' + a, () => { aspect = a; shelves(); }, { look: on ? 'blue' : 'cream', size: 23 });
    });
    if (aspect === 'cut') cuts(); else swatches(now!);
    s.sheet = b;
  };
  const cell = (x: number, y: number, w: number, h: number, on: boolean, id: string, picture: string, size: number, go: () => void, name = ''): void => {
    const back = s.box(x, y, w, h, on ? '#cf5a4a' : '#ffffff80', L.paper, 14);
    const inner = on ? [s.box(x, y, w - 8, h - 8, '#fdf5e4', L.paper + 1, 11)] : [];
    const im = s.sheet.add(ctx.world.spawn({ x, y: name ? y + 14 : y, image: picture, size: { width: size, height: size }, layer: L.text }));
    const more = name ? [s.print(x, y - h / 2 + 18, name, 20, INK, L.text, w - 10)] : [];
    if (fresh.has(id)) more.push(s.pic('knob', x + w / 2 - 14, y + h / 2 - 14, L.text + 1, 0.28));
    s.press([back, ...inner, im, ...more], w, h, 'pick-' + id, go, { quiet: true });
  };
  const title = (text: T): void => { s.text(0, -648, s.t(text), 26, GREY, L.text, { width: 660, max: 1 }); };
  const cuts = (): void => {
    const list = GARMENTS.filter((v) => v.place === place && open(v.id)), now = look[place];
    const take = place === 'outer' || place === 'hat' || place === 'neck';
    const n = list.length + (take ? 1 : 0), per = n <= 5 ? n : Math.ceil(n / 2), rows = Math.ceil(n / per);
    const w = Math.min(132, 690 / per - 8), h = rows > 1 ? 96 : 150;
    const at = (i: number): [number, number] => {
      const r = Math.floor(i / per), inRow = r === rows - 1 ? n - per * (rows - 1) : per;
      return [((i % per) - (inRow - 1) / 2) * (w + 8), rows > 1 ? -486 - r * 102 : -530];
    };
    const size = rows > 1 ? 86 : 126;
    if (take) { const [x, y] = at(0); cell(x, y, w, h, !now, NOTHING, 'i-none', size - 10, () => { if (now) { const next = { ...look }; delete next[place]; change(next, 'off'); } }); }
    list.forEach((v, i) => {
      const [x, y] = at(i + (take ? 1 : 0));
      cell(x, y, w, h, now?.id === v.id, v.id, 'th-' + v.id, size, () => put({ ...base(), id: v.id }));
    });
    if (now) title(garment(now.id).name); else if (take) title([s.say('none'), s.say('none'), s.say('none')]);
  };
  const swatches = (now: Choice): void => {
    const grid = <V extends { id: string; name: T }>(list: readonly V[], key: keyof Choice, make: (v: V) => Choice): void => {
      const two = list.length > 8, per = two ? 8 : list.length, w = two ? 82 : Math.min(116, 690 / per - 8);
      list.forEach((v, i) => {
        const x = ((i % per) - (per - 1) / 2) * (w + (two ? 4 : 8)), y = two ? -474 - Math.floor(i / 8) * 86 : -526;
        const name = `sw-${key}-${v.id}`;
        doll.swatch(name, make(v));
        cell(x, y, w, two ? 82 : 140, now[key] === v.id, v.id, name, two ? 68 : 84, () => put({ ...now, [key]: v.id }), two ? '' : s.t(v.name));
      });
      const on = list.find((v) => v.id === now[key]);
      if (on && two) title(on.name);
    };
    if (aspect === 'stuff') grid(STUFF_NAMES.filter((v) => open(v.id)), 'stuff', (v) => ({ ...now, stuff: v.id, pattern: 'plain' }));
    else if (aspect === 'pattern') grid(PATTERNS.filter((v) => open(v.id)), 'pattern', (v) => ({ ...now, pattern: v.id }));
    else if (aspect === 'ground') grid(DYES, 'a', (v) => ({ ...now, a: v.id, pattern: 'plain' }));
    else if (aspect === 'figure') grid(DYES, 'b', (v) => ({ ...now, a: v.id, pattern: 'plain' }));
    else trims(now);
  };
  const trims = (now: Choice): void => {
    const list = TRIMS.filter((v) => open(v.id)), w = Math.min(104, 690 / list.length - 8);
    list.forEach((v, i) => {
      const x = (i - (list.length - 1) / 2) * (w + 8), name = 'sw-trim-' + v.id;
      doll.trimSwatch(name, { ...now, trim: v.id });
      cell(x, -526, w, 140, now.trim === v.id, v.id, name, Math.min(84, w - 10), () => put({ ...now, trim: v.id }), s.t(v.name));
    });
  };

  label();
  wishes();
  side();
  shelves();
  void redraw();
  if (!p.helped) { save(ctx, (q) => { q.helped = true; }); helpPage(s); }
}
