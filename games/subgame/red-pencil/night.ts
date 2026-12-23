// The Red Pencil, the night itself: rooms, talks, the notebook and the last sentence.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CASES } from './cases';
import { AMBER, CREAM, GREY, H, INK, L, RED, Sheet, Stage, W } from './kit';
import { LATER, PERSON, SIZES, SPOTS } from './look';
import { choice, filled, Night, type Saved } from './rules';
import { hear, MUSIC } from './sounds';
import { lesson, stroke } from './stroke';
import type { Card, Person, Say, Topic } from './types';
import { LESSON, ME, PEOPLE, ROOMS } from './words';

/** Middle and size of the room picture. */
const PIC = { y: 268, size: 724 };
const FLOOR = PIC.y - PIC.size / 2;
const PAGE = 5;

export function showHelp(s: Stage, done: () => void): void {
  const before = s.sheet;
  s.sheet = new Sheet();
  s.depth++;
  const page = s.sheet;
  const shade = s.box(0, 0, W + 400, H + 400, '#0b1020c8', L.sheet + 40);
  shade.onTap(() => undefined);
  s.plate('paper', 0, 10, 660, 960, L.sheet + 41);
  s.print(0, 420, s.say('help'), 46, INK, L.sheet + 42);
  s.line(0, 380, 260, L.sheet + 42);
  let y = 330;
  for (let i = 1; i <= 4; i++) {
    s.print(-275, y - 20, String(i), 42, RED, L.sheet + 42);
    y -= s.text(35, y, s.say('help' + i), 31, INK, L.sheet + 42, { width: 520, align: 'left', top: true }).height + 40;
  }
  s.button(0, -400, 300, 92, s.say('ok'), L.sheet + 42, 'ok', () => { page.kill(); s.depth--; s.sheet = before; done(); }, { look: 'red', back: true, first: true });
}

export function nightScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx);
  s.pic('desk', 0, 0, L.back);
  void ctx.load(LATER).then(() => night(ctx, s, data));
}

function night(ctx: Ctx, s: Stage, data?: unknown): void {
  const index = data as number, c = CASES[index];
  const n = new Night(c, ctx.save.get<Saved | null>('night-' + c.id, null));
  const keep = (): void => ctx.save.set('night-' + c.id, n.save());
  if (MUSIC.inn) ctx.audio.music('inn', { volume: 0.5, fade: 1 });

  /** The room with its desk below, drawn anew whenever something has changed. */
  let ground = new Sheet();
  let toast = new Sheet();
  /** The people standing in the room: out of sight while one of them is seen large. */
  let figures: Actor[] = [];

  const within = <R>(sheet: Sheet, fn: () => R): R => {
    const before = s.sheet;
    s.sheet = sheet;
    const r = fn();
    s.sheet = before;
    return r;
  };

  // ───────── A small slip that tells what was noted ─────────

  const tell = (text: string, red = false, y = 560): void => {
    toast.kill();
    toast = new Sheet();
    within(toast, () => {
      const words = s.text(0, y, text, 29, red ? RED : INK, L.sheet + 31, { width: 580 });
      const plate = s.plate('slip', 0, y, 650, words.height + 44, L.sheet + 30);
      const all = [plate, words.actor], mine = toast;
      void s.fade(all, 0.2).then(() => s.run(0.4, (k) => { for (const a of all) if (a.alive) a.alpha = 1 - k; }, 1.6 + text.length * 0.03)).then(() => mine.kill());
    });
  };
  const noted = (cards: Card[]): void => {
    if (!cards.length) return;
    hear(ctx, 'note', { volume: 0.8 });
    tell(s.say('noted', cards.map((k) => s.t(k.name)).join(s.lang ? '、' : ', ')));
  };

  /** While somebody speaks, the buttons below the picture are out of sight. */
  const cover = (): void => { s.box(0, FLOOR - 400, W + 60, 800, '#1a100c', L.top - 1); };

  // ───────── Reading what is said ─────────

  /** Shows one line after another over the room, with the face of whoever speaks. */
  const read = (lines: Say[], done: () => void): void => {
    toast.kill();
    const sheet = new Sheet();
    let i = -1, inner = new Sheet(), face = '';
    s.depth++;
    const deep = s.depth;
    const faces = new Sheet();
    within(sheet, () => {
      const all = s.box(0, 0, W + 200, H + 200, '#0b102001', L.top + 9);
      s.box(0, 0, W + 200, H + 200, '#0b1020', L.shade).alpha = 0.62;
      cover();
      s.press([all], 0, 0, 'next', () => next(), { quiet: true, first: true });
    });
    const next = (): void => {
      if (s.depth !== deep) return;
      i++;
      inner.kill();
      if (i >= lines.length) {
        sheet.kill(); faces.kill();
        s.depth--;
        done();
        return;
      }
      const [who, en, ja, zh] = lines[i];
      const text = [en, ja, zh][s.lang], person = who.replace('*', '') as Person;
      if (who && who !== 'me' && who !== face) {
        face = who;
        faces.kill();
        within(faces, () => {
          const [, h] = SIZES[person], k = 1.22;
          void s.fade([s.pic(who.endsWith('*') ? person + '-b' : person, 0, -60 + (h * k) / 2, L.person, k)], 0.18);
        });
      }
      if (!who) { face = ''; faces.kill(); }
      hear(ctx, 'page', { volume: 0.3 });
      inner = new Sheet();
      within(inner, () => {
        const size = s.lang ? 35 : 34, body = s.text(0, -165, text, size, who === 'me' ? '#2f4a7c' : INK, L.top + 2, { width: 590, align: 'left', top: true });
        const h = Math.max(230, body.height + 120);
        const all: Actor[] = [body.actor, s.plate('paper', 0, -98 - h / 2, 690, h, L.top)];
        if (who) {
          const name = s.t(who === 'me' ? ME : PEOPLE[person].name);
          all.push(s.plate(who === 'me' ? 'btn-red' : 'btn-night', -190, -100, 250, 66, L.top + 3), s.print(-190, -98, name, 30, CREAM, L.top + 4, 210));
        }
        all.push(s.text(290, -98 - h + 34, `${i + 1}/${lines.length}`, 22, GREY, L.top + 2, { width: 90 }).actor);
        void s.fade(all, 0.14);
      });
    };
    next();
  };

  // ───────── The room ─────────

  const enterRoom = (): void => {
    ground.kill();
    ground = new Sheet();
    s.sheet = ground;
    const room = n.room;
    void s.fade([s.pic('bg-' + room, 0, PIC.y, L.room, PIC.size / 760)], 0.25);
    // Plain strips above and below keep the picture's edges straight.
    s.box(0, 654, W + 60, 64, '#141c30', L.desk);
    s.print(0, 654, s.t(ROOMS[room]), 34, CREAM, L.desk + 1, 300);
    s.print(-280, 654, n.clock, 32, AMBER, L.desk + 1, 130);
    s.button(292, 654, 110, 56, '?', L.desk + 1, 'help', () => showHelp(s, () => undefined), { size: 30 });

    for (const [r, name, x, y, size] of c.props ?? []) if (r === room) s.pic(name, x, PIC.y + y, L.thing - 1, size / SIZES[name][0]);
    for (const card of n.things(room)) {
      const seen = n.has(card.id), icon = card.icon ?? card.id, [w, h] = SIZES[icon] ?? [130, 130], k = (card.size ?? w) / w;
      const a = s.pic(icon, card.x!, PIC.y + card.y!, L.thing, k);
      if (!seen) {
        // Something new gives a slow, soft shine now and then.
        const glow = s.fx.emitter({ look: 'star', life: [1.2, 1.8], speed: [4, 14], area: w * k * 0.35, size: [2, 26], color: '#ffe9b0', alpha: [0, 0.85, 0], glow: true }, { follow: a, rate: 1.3, layer: L.thing + 2 });
        glow.on = true;
      }
      s.press([a], w * k, h * k, 'thing-' + card.id, () => {
        const fresh = n.look(card);
        keep();
        read(card.look ?? [['', ...card.text]], () => { if (fresh.length) enterRoom(); noted(fresh); });
      });
    }

    const people = n.people(room);
    figures = [];
    people.forEach((p, i) => {
      const x = SPOTS[room][people.length === 1 ? 0 : i + 1], k = PERSON, h = SIZES[p][1] * k;
      const body = s.pic(p, x, FLOOR - 26 + h / 2, L.person, k);
      figures.push(body);
      const plate = s.plate(n.news(p) ? 'btn-lit' : 'btn-night', x, FLOOR - 52, 230, 68, L.desk + 2);
      const name = s.print(x, FLOOR - 50, s.t(PEOPLE[p].name), 30, n.news(p) ? INK : CREAM, L.desk + 3, 190);
      s.press([body, name], 230, h, 'talk-' + p, () => talk(p));
      s.press([plate, name], 230, 68, 'name-' + p, () => talk(p));
    });

    // Doors to the other rooms; an amber dot where something is new.
    const rooms = n.rooms(), per = rooms.length > 6 ? 4 : 3, width = per === 4 ? 166 : 222;
    rooms.forEach((r, i) => {
      const row = Math.floor(i / per), inRow = Math.min(per, rooms.length - row * per), x = ((i % per) - (inRow - 1) / 2) * (width + 6), y = -242 - row * 88;
      s.button(x, y, width, 78, s.t(ROOMS[r]), L.desk + 1, 'room-' + r, () => {
        if (r === n.room) return;
        hear(ctx, 'door', { volume: 0.6 });
        n.room = r;
        keep();
        enterRoom();
      }, { look: r === room ? 'lit' : 'night', size: 28 });
      if (r !== room && n.fresh(r)) s.sheet.add(ctx.world.spawn({ x: x + width / 2 - 22, y: y + 24, shape: { kind: 'circle', radius: 8, color: AMBER }, layer: L.desk + 4 }));
    });

    const total = c.clashes.length, struck = total - n.open.length;
    s.text(0, -426, s.say('struck', struck, total), 27, CREAM, L.desk + 1);
    s.button(-110, -506, 440, 108, s.say('notebook'), L.desk + 1, 'notebook', () => notebook(), { look: 'red', size: 38, first: true });
    s.button(230, -506, 220, 108, s.say('hint'), L.desk + 1, 'hint', hint, { size: 32 });
    if (n.clean) s.button(0, -618, 660, 92, s.say('write'), L.desk + 1, 'write', () => write(), { look: 'lit', size: 34 });
    else s.pic('pencil', 0, -618, L.desk + 1, 1.1);
  };

  const hint = (): void => {
    const { hint: h, exact } = n.hint();
    keep();
    enterRoom();
    let text: string;
    if (h.kind === 'clash') text = exact ? s.say('hintClash2', s.t(h.say.name), s.t(h.proof.name)) : s.say('hintClash1', s.t(PEOPLE[h.say.who!].name), s.t(h.say.name));
    else if (h.kind === 'find') text = exact ? s.say('hintFind2', s.t(ROOMS[h.room]) + (s.lang ? '、' : ', ') + s.t(h.card.name)) : s.say('hintFind1', s.t(ROOMS[h.room]));
    else if (h.kind === 'ask') text = exact ? s.say('hintAsk2', s.t(PEOPLE[h.topic.who].name), s.t(h.topic.ask)) : s.say('hintAsk1', s.t(PEOPLE[h.topic.who].name));
    else text = s.say('hintWrite');
    const lines: Say[] = [['', text, text, text]];
    if (!exact && h.kind !== 'write') { const cost = s.say('hintCost'); lines[0] = ['', ...([text, text, text].map((q) => q + '\n' + cost) as [string, string, string])]; }
    read(lines, () => undefined);
  };

  // ───────── Talking ─────────

  const talk = (who: Person): void => {
    const sheet = new Sheet();
    s.depth++;
    const close = (): void => { sheet.kill(); s.depth--; s.sheet = ground; enterRoom(); };
    s.sheet = sheet;
    s.box(0, 0, W + 200, H + 200, '#0b1020', L.shade).alpha = 0.55;
    cover();
    const [, h] = SIZES[who], k = 1.22;
    const body = s.pic(who, 0, -60 + (h * k) / 2, L.person, k);
    void s.fade([body], 0.18);
    const topics = n.topics(who), high = 84, tall = topics.length * high + 190;
    s.plate('paper', 0, -98 - tall / 2, 700, tall, L.top);
    s.plate('btn-night', -170, -100, 290, 66, L.top + 2);
    s.print(-170, -98, s.t(PEOPLE[who].name), 32, CREAM, L.top + 3, 250);
    s.text(150, -138, s.t(PEOPLE[who].what), 25, GREY, L.top + 1, { width: 330 });
    topics.forEach((t, i) => {
      const y = -200 - i * high, done = n.has(t.id);
      s.button(0, y, 630, 76, s.t(t.ask), L.top + 1, 'ask-' + t.id, () => ask(t), { look: done ? 'slip' : 'night', size: 30, first: !done && !topics.slice(0, i).some((q) => !n.has(q.id)) });
      if (done) s.line(-270, y, 30, L.top + 3, 4);
    });
    s.button(0, -200 - topics.length * high - 4, 300, 74, s.say('leave'), L.top + 1, 'leave', close, { look: 'lit', size: 28, back: true, first: topics.every((q) => n.has(q.id)) });
    const ask = (t: Topic): void => {
      const fresh = n.ask(t);
      keep();
      sheet.kill();
      s.depth--;
      read(t.says, () => { talk(who); noted(fresh); });
    };
  };

  // ───────── The notebook ─────────

  const chosen: string[] = [];
  let tab: 'say' | 'find' = 'say', page = 0;
  const notebook = (): void => {
    const sheet = new Sheet();
    s.depth++;
    s.sheet = sheet;
    const again = (): void => { sheet.kill(); s.depth--; notebook(); };
    toast.kill();
    const close = (): void => { sheet.kill(); s.depth--; s.sheet = ground; enterRoom(); };
    s.pic('desk', 0, 0, L.sheet);
    s.plate('paper', 0, 6, 712, 1336, L.sheet + 1);
    s.text(0, 632, s.t(c.question), 29, GREY, L.sheet + 2, { width: 620, max: 1 });

    // Two lines side by side, one above the other.
    const middle = [0, 0];
    [0, 1].forEach((i) => {
      const id = chosen[i], y = 520 - i * 186;
      const plate = s.plate('slip', 0, y, 664, 176, L.sheet + 2);
      if (!id) { s.text(0, y, s.say(i ? 'pickSecond' : 'pickFirst'), 29, GREY, L.sheet + 3, { width: 560 }); return; }
      const card = n.card(id);
      const head = card.who ? s.t(PEOPLE[card.who].name) : s.say('yours');
      s.text(-10, y + 78, head + (s.lang ? '　' : ' · ') + s.t(card.name), 23, RED, L.sheet + 3, { width: 600, align: 'left', top: true, max: 1 });
      middle[i] = y + 48 - s.text(-10, y + 48, s.t(card.text), 27, INK, L.sheet + 3, { width: 600, align: 'left', top: true, max: 4 }).height / 2;
      s.press([plate], 664, 176, 'slot-' + i, () => { chosen.splice(i, 1); again(); });
    });
    const b = s.button(0, 188, 600, 92, s.say('disagree'), L.sheet + 2, 'strike', () => strike(), { look: chosen.length === 2 ? 'red' : 'slip', size: 32, first: chosen.length === 2 });
    if (chosen.length < 2) for (const a of b) a.alpha = 0.55;

    (['say', 'find'] as const).forEach((kind, i) => {
      s.button(i ? 168 : -168, 96, 326, 72, `${s.say(kind === 'say' ? 'says' : 'finds')}  ${n.notes(kind).length}`, L.sheet + 2, 'tab-' + kind, () => { tab = kind; page = 0; again(); }, { look: tab === kind ? 'lit' : 'night', size: 29 });
    });
    const notes = n.notes(tab), pages = Math.max(1, Math.ceil(notes.length / PAGE));
    page = Math.min(page, pages - 1);
    if (!notes.length) s.text(0, -120, s.say('empty'), 30, GREY, L.sheet + 2, { width: 520 });
    notes.slice(page * PAGE, page * PAGE + PAGE).forEach((card, i) => {
      const y = 6 - i * 112, on = chosen.includes(card.id), struck = n.struck(card.id);
      const plate = s.plate(on ? 'btn-lit' : 'slip', 0, y, 664, 104, L.sheet + 2);
      const pic = card.who ?? card.icon ?? card.id, [w, h] = SIZES[pic] ?? [100, 100];
      s.pic(pic, -278, y, L.sheet + 3, 84 / Math.max(w, h));
      if (card.who) s.text(45, y + 26, s.t(PEOPLE[card.who].name), 23, on ? INK : GREY, L.sheet + 3, { width: 510, align: 'left', max: 1 });
      s.text(45, card.who ? y - 12 : y, s.t(card.name), 32, INK, L.sheet + 3, { width: 510, align: 'left', max: 1 });
      if (struck) s.line(35, y - 12, 520, L.sheet + 4, 5);
      s.press([plate], 664, 104, 'card-' + card.id, () => {
        const at = chosen.indexOf(card.id);
        if (at >= 0) chosen.splice(at, 1);
        else { if (chosen.length === 2) chosen.pop(); chosen.push(card.id); }
        hear(ctx, 'page', { volume: 0.4 });
        again();
      }, { quiet: true });
    });
    const foot = -590;
    if (pages > 1) {
      s.button(-270, foot, 110, 78, '<', L.sheet + 2, 'prev', () => { page = (page + pages - 1) % pages; again(); }, { size: 34 });
      s.button(270, foot, 110, 78, '>', L.sheet + 2, 'more', () => { page = (page + 1) % pages; again(); }, { size: 34 });
      s.text(0, foot + 52, `${page + 1}/${pages}`, 22, GREY, L.sheet + 2);
    }
    s.button(0, foot - 8, 300, 80, s.say('close'), L.sheet + 2, 'close', close, { size: 30, back: true });

    const strike = (): void => {
      if (chosen.length < 2) return;
      const result = n.strike(chosen[0], chosen[1]);
      keep();
      if (result === 'same' || result === 'done') { tell(s.say(result), false, -480); return; }
      if (result === 'wrong') { hear(ctx, 'wrong', { volume: 0.8 }); again(); tell(s.say('wrong'), true, -480); return; }
      // The red line is drawn through the false sentence, then its speaker is faced with it.
      const y = middle[chosen.indexOf(result.strikes)];
      s.sheet = sheet;
      s.depth++;
      s.box(0, -205, 664, 860, '#f9e6c1', L.sheet + 12);
      stroke(s, y, 600, 120, () => {
        chosen.length = 0;
        sheet.kill();
        s.depth -= 2;
        s.sheet = ground;
        ctx.platform.event('struck', { case: c.id, line: result.strikes });
        read(result.talk, () => { enterRoom(); noted((result.gives ?? []).map((id) => n.card(id))); });
      });
    };
  };

  // ───────── The last sentence ─────────

  const picks: string[] = c.slots.map(() => '');
  let slot = 0;
  const write = (): void => {
    toast.kill();
    const sheet = new Sheet();
    s.depth++;
    s.sheet = sheet;
    const again = (): void => { sheet.kill(); s.depth--; write(); };
    const close = (): void => { sheet.kill(); s.depth--; s.sheet = ground; enterRoom(); };
    s.pic('desk', 0, 0, L.sheet);
    s.plate('paper', 0, 6, 712, 1336, L.sheet + 1);
    s.print(0, 610, s.say('write'), 40, INK, L.sheet + 2, 600);
    s.text(0, 556, s.say('writeHelp'), 26, GREY, L.sheet + 2, { width: 620, max: 1 });
    s.plate('slip', 0, 420, 664, 210, L.sheet + 2);
    const words = picks.map((p, i) => (p ? s.t(choice(c, i, p)) : s.lang ? '＿＿＿' : '_____'));
    s.text(0, 420, filled(s.t(c.sentence), words), 34, INK, L.sheet + 3, { width: 600, max: 5 });
    c.slots.forEach((q, i) => {
      const width = 212;
      s.button((i - (c.slots.length - 1) / 2) * (width + 8), 262, width, 76, s.t(q.ask), L.sheet + 2, 'slot-' + i, () => { slot = i; again(); }, { look: i === slot ? 'lit' : 'night', size: 27 });
    });
    c.slots[slot].options.forEach((o, i) => {
      const on = picks[slot] === o.id;
      s.button(0, 164 - i * 88, 620, 80, s.t(o.name), L.sheet + 2, 'pick-' + o.id, () => {
        picks[slot] = o.id;
        const open = picks.findIndex((p) => !p);
        if (open >= 0) slot = open;
        again();
      }, { look: on ? 'red' : 'slip', size: 31 });
    });
    const full = picks.every((p) => p);
    if (full) s.button(120, -590, 400, 96, s.say('writeIt'), L.sheet + 2, 'write-it', () => finish(), { look: 'red', size: 34, first: true });
    s.button(full ? -210 : 0, -590, 230, 84, s.say('close'), L.sheet + 2, 'close', close, { size: 30, back: true });

    const finish = (): void => {
      const bad = n.write(picks);
      keep();
      sheet.kill();
      s.depth--;
      if (bad) {
        hear(ctx, 'wrong', { volume: 0.8 });
        picks[c.slots.findIndex((q) => q.options.includes(bad))] = '';
        slot = Math.max(0, picks.findIndex((p) => !p));
        const line = (i: 0 | 1 | 2): string => bad.no![i];
        const not = s.say('not') + (s.lang ? '' : ' '), after = '\n' + s.say('twenty');
        read([['me', not + line(0) + after, not + line(1) + after, not + line(2) + after]], () => write());
        return;
      }
      hear(ctx, 'solved', { volume: 0.9 });
      ctx.audio.music('dawn', { volume: 0.5, fade: 1.5 });
      s.sheet = ground;
      read(c.end, () => ctx.goto('done', { index: index, pencils: n.pencils, clock: n.clock, lost: n.lost }));
    };
  };

  // N or X opens the notebook from the room.
  ctx.world.spawn({ x: 0, y: 0, update: () => {
    for (const f of figures) if (f.alive) f.visible = s.depth === 0;
    if (ctx.input.pressed('book') && s.depth === 0) notebook();
  } });

  // ───────── Beginning ─────────

  enterRoom();
  if (!n.has('begun')) {
    n.marks.add('begun');
    keep();
    ctx.platform.event('level_start', { level: index + 1 });
    read(c.intro, () => {
      if (index) return;
      const sheet = new Sheet();
      s.depth++;
      within(sheet, () => lesson(s, LESSON, sheet, () => { s.depth--; read(LESSON.after, () => undefined); }));
    });
  }
}
