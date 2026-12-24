// A town: the doors that open for the name one arrived with, the scenes behind them, then a deed and somebody who walks ahead and tells it. And the road, on which the talk is kneaded out of shape.
import type { Actor, Ctx } from '../../../engine/api/core';
import { clear, CREAM, FLOOR, INK } from './art';
import { easeBoth, easeOut, Sheet, Stage } from './kit';
import { LAST, loudest, opens, plus, tell, TOWNS, type Name } from './rules';
import { SKITS } from './skits';
import { greet, hear } from './sounds';
import { doorCard, doorId, doorsSeen, hatOf, have, heroPic, into, keepWalk, knows, nameText, namesOf, newWalk, part, Pillars, rumour, sumOf, tickets, walkOf, wishes } from './state';
import { DEEDS, HATS, REMARK0, REMARKS, ROADTALK, say, TELLERS, TOWNNAMES, W, WHO } from './words';

const Z = { back: 0, folk: 5, hud: 20, text: 26, over: 100 } as const;
/** From the middle of a figure down to its soles. */
const FACE = 214;
const cap = (x: string): string => x[0].toUpperCase() + x.slice(1);

/** People of clay move as clay does: twelve pictures a second, slowly up and down, never trembling. */
export function alive(s: Stage, a: Actor, phase = 0, much = 5): void {
  const y = a.y; let t = phase, held = 0; s.sheet.add(s.ctx.world.spawn({ x: 0, y: 0, update: (_q, dt) => { t += dt; held += dt; if (held < 1 / 12 || !a.alive) return; held = 0; a.scaleY = 1 + Math.sin(t * 2.1) * 0.006 * much / 5; a.y = y + Math.sin(t * 2.1) * 0.006 * much / 5 * 214 * (a.scaleX || 1); } }));
}
/** One waits for a finger, a key or a button. */
export function pressOn(s: Stage, label: string, y = -580, z: number = Z.over + 20): Promise<void> {
  return new Promise((done) => { const mine = new Sheet(); let over = false; const go = (): void => { if (over) return; over = true; mine.kill(); done(); };
    into(s, mine, () => { const all = s.box(0, 0, 720, 1280, '#000000', z - 0.5); all.alpha = 0.001; s.press([all], 700, 1260, 'anywhere', go, { quiet: true }); s.button(0, y, 420, 92, label, z, 'go-on', go, { look: 'primary', size: 36, first: true }); }); });
}

export function townScene(ctx: Ctx, data: unknown): void {
  const s = new Stage(ctx), L = s.lang, t = (line: string, ...v: (string | number)[]): string => say(line, L, ...v), given = data as { work?: boolean } | undefined;
  const walk = walkOf(ctx) ?? newWalk(), town = walk.picks.length, here = TOWNS[town], names = namesOf(walk), name = names[town];
  keepWalk(ctx, walk);
  ctx.save.set('reached', Math.max(ctx.save.get<number>('reached', 0), town));
  clear(ctx, 'town' + town); ctx.audio.music(null, { fade: 1 }); ctx.platform.event('level_start', { level: town + 1 });
  s.pic('town' + town, 0, 0, Z.back);
  let page = new Sheet(), busy = false;

  const bar = (): void => {
    s.button(-304, 588, 88, 78, '', Z.hud, 'menu', () => pause(), { icon: 'menu', back: true });
    s.plate('wood', -20, 588, 440, 78, Z.hud); s.print(-20, 590, t(TOWNNAMES[town]), 42, CREAM, Z.text, 410);
    s.plate('card', 284, 588, 128, 78, Z.hud); s.pic('ticket', 248, 590, Z.text, 0.7); s.text(306, 590, String(tickets(ctx)), 34, INK, Z.text, { width: 70, max: 1 });
  };
  const pause = (): void => {
    ctx.platform.mayLeave(true);
    s.open((close) => {
      s.plate('veil', 0, 0, 724, 1284, Z.over); s.print(0, 420, t(W.paused), 56, CREAM, Z.over + 2, 660); s.pic(heroPic(ctx), 0, 170, Z.over + 2, 0.8);
      s.text(0, -40, t(W.walkSum, sumOf(walk)) + '\n' + t(W.doors, doorsSeen(ctx).length), 28, CREAM, Z.over + 2, { width: 620 });
      s.button(0, -160, 460, 104, t(W.resume), Z.over + 2, 'resume', () => close(), { look: 'primary', size: 42, first: true, back: true });
      ([['stall', 'stall'], ['book', 'book'], ['road', 'road']] as const).forEach(([k, scene], i) => s.button((i - 1) * 220, -290, 206, 116, t(W[k]), Z.over + 2, k, () => ctx.goto(scene, { from: 'town' }), { icon: k === 'stall' ? 'ticket' : k, stack: true, size: 26 }));
      s.button(0, -420, 380, 84, t(W.quit), Z.over + 2, 'quit', () => ctx.goto('title'), { size: 29 });
    }, () => ctx.platform.mayLeave(false));
  };
  const show = (fn: () => void): void => { page.kill(); page = new Sheet(); into(s, page, fn); };

  // ───────── Arriving: the doors ─────────

  const doors = (first: boolean): void => show(() => {
    const seen = doorsSeen(ctx), fits = here.doors.map((d) => opens(d, name)), any = fits.some(Boolean), fresh = fits.map((f, i) => f && !seen.includes(doorId(town, i))), left = fresh.some(Boolean);
    bar();
    s.pic('banner', 0, 458, Z.hud); s.text(0, 455, any ? t(W.welcome, rumour(name, L)) : say(WHO[town], L), 31, INK, Z.text, { width: 580, max: 3 });
    const all: { shut: Actor; open: Actor; i: number }[] = [];
    here.doors.forEach((_d, i) => {
      const x = (i - 1) * 230; s.pic('thing' + doorId(town, i), x, 218, 3, 0.9); doorCard(s, town, i, x, 322, Z.hud, fits[i], seen.includes(doorId(town, i)));
      const shut = s.pic('shut' + i, x, FLOOR + 143, 3.5), open = s.pic('open' + i, x, FLOOR + 143, 3.5); open.visible = fits[i] && !first; shut.visible = !open.visible; all.push({ shut: shut, open: open, i: i });
      s.press([open], 190, 290, 'door-' + (i + 1), () => { if (!busy) (fresh[i] ? skit : peek)(i); }, { first: fresh[i] && !fresh.slice(0, i).some(Boolean) });
    });
    const me = s.pic(heroPic(ctx), 238, FLOOR - 190, Z.folk + 3, 0.62), goal = me.x; if (first) { me.x = -460; void s.run(1.1, (k) => { if (!me.alive) return; me.x = -460 + (goal + 460) * easeBoth(k); me.angle = Math.round(Math.sin(k * 16) * 2) * 1.2 * (1 - k); }).then(() => { if (me.alive) me.angle = 0; }); }
    new Pillars(s, t(W.now), name, -240, -330, Z.hud, 1, 'card', true);
    let words = new Sheet(); const line = (text: string): void => { words.kill(); words = part(s, page, () => { s.plate('say', 16, -330, 268, 270, Z.hud); s.text(16, -330, text, 27, INK, Z.text, { width: 236 }); }); };
    const ready = (): void => {
      line(left ? t(W.tapDoor) : any ? t(W.expected) : t(W.noDoor));
      if (left) { const i = fresh.indexOf(true); if (seen.length < 3) finger((i - 1) * 230 + 30, -40); return; }
      into(s, page, () => { s.button(0, -572, 520, 104, t(town === LAST ? W.play : W.toWork), Z.hud, 'work', () => { if (town === LAST) ctx.goto('stage'); else enterWork(); }, { look: 'primary', size: 40, first: true }); });
    };
    const peek = (i: number): void => { hear(ctx, 'pop', { volume: 0.4 }); const k = SKITS[doorId(town, i)]; line(say(k.again, L)); into(s, page, () => { const a = s.pic('host' + doorId(town, i), (i - 1) * 230 + 14, FLOOR + 116, 3.7, 0.5); a.alpha = 0; void s.run(0.25, (q) => { if (a.alive) a.alpha = q; }).then(() => s.run(0.3, () => undefined, 3)).then(() => { if (a.alive) a.kill(); }); }); };
    const skit = (i: number): void => { busy = true; void scene(i).then(() => { busy = false; doors(false); }); };
    if (!first) { ready(); return; }
    busy = true;
    void (async () => {
      await s.run(0.9, () => undefined); void greet(ctx, (sec) => s.run(sec, () => undefined), town, name);
      for (const d of all) { await s.run(0.5, () => undefined); if (!d.shut.alive) return; if (fits[d.i]) { hear(ctx, 'door', { volume: 0.5, rate: 0.9 + d.i * 0.12 }); d.open.visible = true; d.shut.visible = false; } else hear(ctx, 'nope', { volume: 0.3 }); }
      await s.run(0.3, () => undefined); busy = false; ready();
    })();
  });

  /** Behind a door: they take you for somebody, you play along. */
  const scene = (i: number): Promise<void> => new Promise((done) => {
    const id = doorId(town, i), k = SKITS[id], prize = here.doors[i].tickets;
    hear(ctx, 'step', { volume: 0.4 });
    clear(ctx, 'town' + town, 'room' + town);
    const close = s.open(() => {
      const mine = s.sheet; s.pic('room' + town, 0, 0, Z.over);
      const host = s.pic('host' + id, -168, FLOOR - 150 + FACE, Z.over + 3, 1), me = s.pic(heroPic(ctx), 176, FLOOR - 150 + FACE * 0.94, Z.over + 3, 0.94); alive(s, host, 0); alive(s, me, 2);
      s.pic('thing' + id, 4, -262, Z.over + 4, 1.15);
      s.plate('wood', 0, 578, 690, 88, Z.over + 5); s.print(0, 580, say(k.sign, L), 40, CREAM, Z.over + 6, 640);
      let talk = new Sheet(); const speak = (text: string, by: 'host' | 'tale'): void => { talk.kill(); talk = part(s, mine, () => { s.plate(by === 'host' ? 'say' : 'cloth', 0, 408, 680, 200, Z.over + 5); s.text(0, 408, text, 32, INK, Z.over + 6, { width: 620, max: 4 }); }); hear(ctx, by === 'host' ? 'pop' : 'page', { volume: 0.35, rate: by === 'host' ? 0.8 + (id % 5) * 0.12 : 1 }); };
      const nod = (a: Actor): void => { const x = a.x; void s.run(0.5, (q) => { if (a.alive) { a.angle = Math.round(Math.sin(q * Math.PI) * 5) * (a === me ? 1 : -1); a.x = x; } }); };
      const onward = (): Promise<void> => new Promise((ok) => { const b = new Sheet(); into(s, b, () => { let over = false; const go = (): void => { if (over) return; over = true; b.kill(); ok(); }; const all = s.box(0, 0, 720, 1280, '#000000', Z.over + 7); all.alpha = 0.001; s.press([all], 700, 1260, 'anywhere', go, { quiet: true }); s.button(0, -520, 380, 96, t(W.onward), Z.over + 8, 'go-on', go, { look: 'primary', size: 36, first: true }); mine.actors.push(...b.actors); }); });
      speak(say(k.open, L), 'host'); nod(host);
      const pick = new Sheet(); into(s, pick, () => { [k.a, k.b].forEach((x, q) => s.button(0, -424 - q * 118, 620, 100, say(x, L), Z.over + 8, 'answer-' + (q + 1), () => { void answer(q); }, { size: 32, look: q ? 'teal' : 'primary', first: !q })); mine.actors.push(...pick.actors); });
      const answer = async (q: number): Promise<void> => {
        pick.kill(); nod(me); speak(say(q ? k.rb : k.ra, L), 'tale'); await onward();
        const l = loudest(name); speak(l < 0 ? say(REMARK0, L) : say(REMARKS[l][name[l] > 0 ? 0 : 1][(id + q) % 4], L), 'host'); nod(host); await onward();
        speak(say(k.end, L), 'tale');
        const seen = doorsSeen(ctx); if (!seen.includes(id)) { ctx.save.set('doors', [...seen, id]); into(s, mine, () => { for (let n = 0; n < prize; n++) { const a = s.pic('ticket', (n - (prize - 1) / 2) * 104, 190, Z.over + 9, 1.4), y = a.y; a.alpha = 0; void s.run(0.4, (e) => { if (a.alive) { a.alpha = e; a.y = y - 60 * (1 - easeOut(e)); } }, n * 0.16); } }); for (let n = 0; n < prize; n++) setCoin(n); }
        await onward(); close(); clear(ctx, 'town' + town); done();
      };
      const setCoin = (n: number): void => { void s.run(0.05, () => undefined, 0.1 + n * 0.16).then(() => hear(ctx, 'coin', { volume: 0.5, rate: 1 + n * 0.12 })); };
    });
  });

  // ───────── The day's work: a deed and a teller ─────────

  let deed = -1, teller = -1, hint = '', fingerOn: Sheet = new Sheet();
  const finger = (x: number, y: number): void => { fingerOn.kill(); fingerOn = part(s, page, () => { const a = s.pic('finger', x, y - 30, 60, 0.9); let c = 0; s.sheet.add(ctx.world.spawn({ x: 0, y: 0, update: (_q, dt) => { c += dt; if (a.alive) a.y = y - 30 - Math.max(0, Math.sin(c * 2.6)) * 16; } })); }); };
  const signFor = (heard: Name | null): void => {
    const next = town + 1, seen = doorsSeen(ctx);
    s.plate('wood', 0, 430, 708, 218, 10); s.print(0, 510, t(W.next, t(TOWNNAMES[next])), 34, CREAM, 12, 660);
    TOWNS[next].doors.forEach((d, i) => { const face = doorCard(s, next, i, (i - 1) * 230, 412, 12, !!heard && opens(d, heard), seen.includes(doorId(next, i))); s.press([face], 218, 112, 'sign-' + (i + 1), () => { hint = stepBack(next, i, heard); hear(ctx, 'page', { volume: 0.3 }); work(); }); });
    const two = town + 2, all = two <= LAST && have(ctx).includes('scope'), one = town === 3 || town === 4;
    if (all || (one && !all)) {
      const list = all ? [0, 1, 2] : town === 3 ? [2] : [], at = town === 3 || all ? two : -1; if (at < 0) return;
      s.plate('wood', 0, 282, 708, 62, 10); s.text(all ? -236 : -120, 282, t(all ? W.far : W.farDoor, t(TOWNNAMES[at])), 24, CREAM, 12, { width: all ? 210 : 420, max: 2 });
      list.forEach((i, q) => { const x = all ? -40 + q * 166 : 236; s.plate('card', x, 283, 160, 50, 11); wishes(s, TOWNS[at].doors[i], x, 283, 13, 0.92); });
    }
  };
  /** The road sign draws one step backwards: what the name must be before a teller sets out. */
  const stepBack = (next: number, i: number, heard: Name | null): string => {
    const d = TOWNS[next].doors[i];
    if (heard && opens(d, heard)) return t(W.hintYes);
    for (let k = 0; k < here.tellers.length; k++) for (let q = 0; q < here.deeds.length; q++) { const m = plus(name, here.deeds[q]); if (opens(d, tell(here.tellers[k], m))) return t(W.hintWith, t(TELLERS[here.tellers[k]].name), nameText(m, L)); }
    return t(W.hintNo);
  };
  const work = (): void => { const focus = s.where(); show(() => {
    const mid = deed < 0 ? null : plus(name, here.deeds[deed]), heard = mid && teller >= 0 ? tell(here.tellers[teller], mid) : null, learn = town === 0 && doorsSeen(ctx).length === 0;
    fingerOn.kill(); bar(); if (!learn || teller >= 0) signFor(heard);
    const me = s.pic(heroPic(ctx), teller < 0 ? 0 : -52, FLOOR + FACE * 0.6 - 4, Z.folk, 0.6); alive(s, me);
    if (teller >= 0) alive(s, s.pic(here.tellers[teller], 64, FLOOR + FACE * 0.52 - 12, Z.folk + 1, 0.52), 1.4);
    new Pillars(s, t(mid ? W.before : W.now), mid ?? name, -250, 88, 8, 1, 'card', true);
    if (heard) new Pillars(s, t(W.there), heard, 250, 88, 8, 1, 'fits');
    // Deeds.
    const n = here.deeds.length, step = n > 3 ? 66 : 84, h = step - 3;
    here.deeds.forEach((d, i) => {
      const y = -126 - step / 2 - i * step, face = s.plate(i === deed ? 'pick' : 'card', 0, y, 704, h, Z.hud), parts = d.map((v, q) => [v, q]).filter(([v]) => v);
      const wide = 700 - 34 - parts.length * 92; s.text(-334, y + 3, say(DEEDS[town][i].name, L), n > 3 && L === 0 ? 24 : 26, INK, Z.text, { align: 'left', width: wide, max: 2 });
      parts.forEach(([v, q], c) => { const x = 336 - (parts.length - c) * 92 + 46; s.pic('fame' + q, x - 20, y, Z.text, 0.56); s.text(x + 22, y, (v > 0 ? '+' : '\u2212') + Math.abs(v), 29, INK, Z.text, { width: 60, max: 1 }); });
      s.press([face], 704, h, 'deed-' + (i + 1), () => { deed = i; hint = ''; hear(ctx, 'pop', { volume: 0.4, rate: 1.1 }); work(); }, { quiet: true, first: deed < 0 && !i });
    });
    // What to do, or how the chosen one tells it.
    const text = hint || (town === 1 && deed < 0 && walk.picks.length === 1 && !have(ctx).length ? t(W.firstSign) : learn && deed < 0 ? t(W.firstDeed) : teller >= 0 ? (learn ? t(W.firstTeller) : cap(t(TELLERS[here.tellers[teller]].name)) + t(': |：|：') + t(TELLERS[here.tellers[teller]].rule)) : t(deed < 0 ? W.pickDeed : W.pickTeller));
    s.plate('dark', 0, -426, 704, 66, Z.hud); s.text(0, -426, text, 26, CREAM, Z.text, { width: 670, max: 2 });
    // The very first time one thing comes after the other: the deed, the teller, the sign.
    if (!learn || deed >= 0) here.tellers.forEach((k, i) => {
      const w = 226, x = (i - (here.tellers.length - 1) / 2) * 236, face = s.plate(i === teller ? 'pick' : 'card', x, -512, w, 94, Z.hud);
      s.pic(k, x - 74, -512, Z.text, 0.2); s.text(x + 38, -487, t(TELLERS[k].name).replace(/^the /, ''), 26, INK, Z.text, { width: 140, max: 1 }); s.pic('rule-' + k, x + 38, -528, Z.text, 0.94);
      s.press([face], w, 94, 'teller-' + (i + 1), () => { teller = i; hint = ''; hear(ctx, 'pop', { volume: 0.4, rate: 0.9 }); work(); }, { quiet: true, first: deed >= 0 && teller < 0 && !i });
    });
    const ok = deed >= 0 && teller >= 0, plan = have(ctx).includes('pencil') && town < LAST - 1, back = walk.back && town > 0, x0 = -352 + (back ? 96 : 0) + (plan ? 152 : 0), w = 352 - x0;
    if (back) s.button(-308, -601, 86, 74, '', Z.hud, 'undo', () => goBack(), { icon: 'undo' });
    if (plan) s.button(x0 - 80, -601, 142, 74, t(W.plan), Z.hud, 'plan', () => planSheet(heard), { icon: 'pencil', size: 25 });
    if (!learn || ok) s.button(x0 + w / 2, -601, w - 6, 76, t(ok ? W.send : deed < 0 ? W.chooseDeed : W.chooseTeller), Z.hud, 'send', () => { if (ok) void send(); else { hear(ctx, 'nope', { volume: 0.3 }); } }, { look: ok ? 'primary' : 'dull', size: 34, first: ok });
    if (learn) { if (deed < 0) finger(-40, -190); else if (teller < 0) finger(20, -530); else finger(90, -610); }
  }); if (focus) s.focus(focus); };
  const goBack = (): void => { walk.picks.pop(); walk.back = false; keepWalk(ctx, walk); ctx.goto('town', { work: true }); };
  const send = async (): Promise<void> => {
    if (busy) return; busy = true;
    const d = deed, k = teller; show(() => { bar(); const me = s.pic(heroPic(ctx), 0, FLOOR + FACE * 0.86 - 30, Z.folk, 0.86); alive(s, me); s.plate('cloth', 0, -300, 690, 170, Z.hud); s.text(0, -300, say(DEEDS[town][d].did, L), 33, INK, Z.text, { width: 630, max: 4 }); });
    hear(ctx, 'clap', { volume: 0.25 }); s.sheet = page; await pressOn(s, t(W.onward), -540);
    walk.picks.push({ deed: d, teller: k }); walk.back = true; keepWalk(ctx, walk); ctx.goto('way');
  };
  /** With a pencil the next town can be tried out on the back of the sign. */
  const planSheet = (heard: Name | null): void => {
    s.open((close) => {
      const next = town + 1, there = TOWNS[next]; let a = -1, b = -1, inner = new Sheet(); const mine = s.sheet;
      s.plate('veil', 0, 0, 724, 1284, Z.over); s.print(0, 580, t(W.planTitle), 38, CREAM, Z.over + 2, 680);
      s.button(0, -590, 300, 84, t(W.resume), Z.over + 3, 'close', () => close(), { back: true, size: 30, look: 'primary' });
      const draw = (): void => { inner.kill(); inner = part(s, mine, () => {
        if (!heard) { s.text(0, 100, t(W.planFirst), 34, CREAM, Z.over + 2, { width: 560 }); return; }
        const m = a < 0 ? null : plus(heard, there.deeds[a]), h = m && b >= 0 ? tell(there.tellers[b], m) : null, z = Z.over + 3;
        new Pillars(s, t(TOWNNAMES[next]), m ?? heard, -170, 382, z, 1, 'card', true); if (h) new Pillars(s, t(TOWNNAMES[next + 1]), h, 170, 382, z, 1, 'fits');
        s.text(0, 206, t(W.planThen, t(TOWNNAMES[next])), 28, CREAM, z, { width: 640, max: 1 });
        const n = there.deeds.length, step = 70; there.deeds.forEach((d, i) => { const y = 146 - i * step, face = s.plate(i === a ? 'pick' : 'card', 0, y, 690, 64, z), parts = d.map((v, q) => [v, q]).filter(([v]) => v); s.text(-326, y + 2, say(DEEDS[next][i].name, L), 24, INK, z + 2, { align: 'left', width: 666 - parts.length * 90, max: 2 }); parts.forEach(([v, q], c) => { const x = 330 - (parts.length - c) * 90 + 45; s.pic('fame' + q, x - 20, y, z + 2, 0.54); s.text(x + 22, y, (v > 0 ? '+' : '\u2212') + Math.abs(v), 28, INK, z + 2, { width: 60, max: 1 }); }); s.press([face], 690, 64, 'pdeed-' + (i + 1), () => { a = i; draw(); }, { first: a < 0 && !i }); });
        const y1 = 146 - n * step - 24; there.tellers.forEach((k, i) => { const x = (i - (there.tellers.length - 1) / 2) * 232, face = s.plate(i === b ? 'pick' : 'card', x, y1, 222, 92, z); s.pic(k, x - 72, y1, z + 2, 0.2); s.text(x + 38, y1 + 25, t(TELLERS[k].name).replace(/^the /, ''), 26, INK, z + 2, { width: 140, max: 1 }); s.pic('rule-' + k, x + 38, y1 - 16, z + 2, 0.94); s.press([face], 222, 92, 'pteller-' + (i + 1), () => { b = i; draw(); }); });
        const two = next + 1, y2 = y1 - 170, seen = doorsSeen(ctx);
        if (knows(ctx, two)) TOWNS[two].doors.forEach((d, i) => doorCard(s, two, i, (i - 1) * 230, y2, z, !!h && opens(d, h), seen.includes(doorId(two, i)))); else s.text(0, y2, t(W.planBlind), 28, CREAM, z, { width: 600 });
        s.text(0, y2 + 84, t(TOWNNAMES[two]) + t(' - |・|·') + t(W.planDoors), 26, CREAM, z, { width: 640, max: 1 });
      }); };
      draw();
    });
  };

  let sign = 0;
  ctx.world.spawn({ x: 0, y: 0, update: () => {
    if (busy || s.depth) return;
    if (town < LAST && deedPhase) { if (ctx.input.pressed('undo') && walk.back && town) goBack(); if (ctx.input.pressed('look')) { const mid = deed < 0 ? null : plus(name, here.deeds[deed]); hint = stepBack(town + 1, sign % 3, mid && teller >= 0 ? tell(here.tellers[teller], mid) : null); sign++; work(); } }
  } });
  let deedPhase = false;
  const enterWork = (): void => { deedPhase = true; work(); };
  if (town === 0 || given?.work) enterWork(); else doors(true);
}

/** On the road: the one who tells walks ahead, and the talk above his head is kneaded until it fits him. Then you follow and overhear. */
export function wayScene(ctx: Ctx): void {
  const s = new Stage(ctx), L = s.lang, t = (line: string, ...v: (string | number)[]): string => say(line, L, ...v), walk = walkOf(ctx)!, town = walk.picks.length, was = town - 1, pick = walk.picks[was], names = namesOf(walk), mid = plus(names[was], TOWNS[was].deeds[pick.deed]), end = names[town], who = TOWNS[was].tellers[pick.teller], T = TELLERS[who];
  clear(ctx, 'way' + town); s.pic('way' + town, 0, 0, 0);
  // Trees and stones go by.
  const move: Actor[] = [s.pic('roadTree', 300, 20, 2, 1), s.pic('roadTree', -120, 30, 2, 0.8), s.pic('roadStone', 480, -250, 7, 1), s.pic('roadStone', -240, -262, 7, 0.8)]; 
  let going = true, clock = 0, held = 0;
  s.sheet.add(ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => { clock += dt; held += dt; if (held < 1 / 12) return; if (going) for (const [i, a] of move.entries()) { a.x -= held * (i < 2 ? 70 : 150); if (a.x < -470) a.x += 940; } held = 0; } }));
  const walker = (a: Actor): void => { const y = a.y; let last = 0; s.sheet.add(ctx.world.spawn({ x: 0, y: 0, update: () => { if (!a.alive || clock - last < 1 / 12) return; last = clock; const p = going ? Math.sin(clock * 6.4) : 0; a.angle = p * 2.2; a.y = y + Math.abs(p) * 5; } })); };
  const page = new Sheet(); let blob: Actor | null = null, words: Actor | null = null;
  const him = s.pic(who, -10, -186 + FACE * 0.84, 5, 0.84); walker(him);
  const bubble = (i: number, text: string, size = 34): void => { into(s, page, () => { blob?.kill(); words?.kill(); blob = s.pic('talk' + i, 10, 400, 8, 1.14); words = s.text(10, 416, text, size, INK, 10, { width: i > 3 ? 420 : 470, max: 4 }).actor; hear(ctx, 'knead', { volume: 0.4, rate: 0.85 + i * 0.07 }); const b = blob; void s.run(0.22, (k) => { if (b.alive) { b.scaleX = 1.07 - 0.07 * k; b.scaleY = 0.92 + 0.08 * k; } }); }); };
  s.plate('wood', 0, 604, 690, 62, 12); s.text(0, 605, t(W.next, t(TOWNNAMES[town])), 29, CREAM, 13, { width: 640, max: 1 });
  s.plate('dark', 0, -420, 724, 440, 11);
  const P = new Pillars(s, t(W.before), mid, -236, -386, 12, 1, 'card', true);
  s.text(106, -262, cap(t(T.name)), 32, CREAM, 13, { width: 430, max: 1 }); s.text(106, -350, t(T.rule), 27, '#f2d5a8', 13, { width: 440, max: 4 });
  const line = s.text(106, -462, say(T.lines[(town * 2 + pick.deed) % T.lines.length], L), 28, CREAM, 13, { width: 440, max: 3 }).actor; line.alpha = 0;
  void (async () => {
    let skip = false; const tap = s.box(0, 0, 720, 1280, '#000000', 30); tap.alpha = 0.001; s.press([tap], 700, 1260, 'faster', () => { skip = true; }, { quiet: true, first: true });
    const wait = async (sec: number): Promise<void> => { for (let c = 0; c < sec && !skip; c += 0.1) await s.run(0.1, () => undefined); };
    bubble(0, say(DEEDS[was][pick.deed].name, L), 31); await wait(1.9);
    bubble(1, say(DEEDS[was][pick.deed].name, L), 31); void s.run(0.4, (k) => { if (line.alive) line.alpha = k; }); await wait(0.7);
    bubble(2, say(T.lines[(town * 2 + pick.deed) % T.lines.length], L), 32); await wait(1.7);
    bubble(3, '...'); await wait(0.5); bubble(4, '... ...'); await wait(0.5);
    bubble(5, rumour(end, L), 40); hear(ctx, 'pop', { volume: 0.5 });
    if (tap.alive) tap.kill();
    await P.turn(end); P.rename(t(W.there)); await pressOn(s, t(W.onward), -586, 40);
    // He is gone ahead, you follow.
    hear(ctx, 'step', { volume: 0.35 }); await s.run(0.7, (k) => { him.x = -10 + 520 * k * k; if (blob) blob.x = him.x + 20; if (words) words.x = him.x + 20; });
    page.kill(); him.kill(); const me = s.pic(heroPic(ctx), -460, -186 + FACE * 0.8, 5, 0.8); walker(me); await s.run(0.7, (k) => { me.x = -460 + 340 * easeOut(k); });
    const a = s.pic(['pedlar', 'granny', 'carter', 'kid'][town % 4], 470, -170 + FACE * 0.62, 4, 0.62), b = s.pic(['kid', 'story', 'granny', 'mute'][town % 4], 560, -160 + FACE * 0.58, 3.9, 0.58); await s.run(0.6, (k) => { a.x = 470 - 330 * easeOut(k); b.x = 560 - 310 * easeOut(k); }); going = false;
    s.plate('say', 60, 330, 560, 170, 9); s.text(60, 330, hatOf(ctx) >= 0 && town % 2 ? say(HATS[hatOf(ctx)].say, L) : say(ROADTALK[was], L), 33, INK, 10, { width: 510, max: 4 }); hear(ctx, 'pop', { volume: 0.4, rate: 0.9 });
    await pressOn(s, t(W.onward), -586, 40); ctx.goto('town');
  })();
}
