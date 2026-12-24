// Pull One Nail, a picture being hung: wind, try, and let the customer pull every nail.

import type { Actor, Ctx } from '../../../engine/api/core';
import { CREAM, INK } from './art';
import { Board } from './board';
import { clamp, easeBack, easeInOut, easeOut, L, Panel, Stage } from './kit';
import { LEVELS, SPARE, type Level } from './levels';
import { music, ropeRow, showHelp, wall } from './pieces';
import { allowance, count, isHung, load, next, open, ropes, store, type Job } from './progress';
import { gapX, nailX } from './rope';
import { mustFall, toText, toWord, ways, wrongWay, type Task, type Word } from './rules';
import { hear } from './sounds';
import { WAYS } from './ways';
import { THANKS, WISHES } from './words';

const NAILS = 196, CHIPS = -468, BUTTONS = -624;
/** What grandfather shows when somebody is stuck: a relation of the picture, never the picture itself. */
const LIKE: Record<string, string> = {
  key: 'a', leaf: 'a', stamp: 'ab', bowls: 'ab', sweets: 'abc', frog: 'abc', cat: 'abcABC', trees: 'abAB', umbrella: 'abcBC', lighthouse: 'abcBC',
  chairs: 'abcBC', boat: 'abAB', kite: 'abAB', table: 'abcBC', fishbowl: 'abAcBC', stairs: 'abcABC', mittens: 'abcBC', train: 'abAcBC', dinner: 'abcABC',
  crossroads: 'abAB', washing: 'abAcBC', door: 'abAB', family: 'abAcBC',
};

export function playScene(ctx: Ctx, job?: Job): void {
  const s = new Stage(ctx), save = load(ctx), friend = job?.friend, index = friend ? 0 : job?.level ?? next(save);
  const level: Level | null = friend ? null : LEVELS[index], task: Task = friend ? friend.task : LEVELS[index], n = task.nails;
  const limit = level ? allowance(save, level) : 20, begun = level ? toWord(level.begun) : [];
  music(ctx);
  wall(s, friend ? count(save) : index >> 2);
  let style = Math.min(save.rope, ropes(save) - 1);
  const make = (): Board => new Board(s, { y: NAILS, nails: n, image: level ? 'pic-' + level.id : 'pic-blank', rope: style, begun: begun.length });
  let b = make();
  let losses = 0, wrong = 0, state: 'play' | 'test' | 'sheet' | 'end' = 'play', grab: { x: number; y: number; touch: boolean } | null = null, choose = false;

  // ── Above: pause, title, rope, the customer and the wish ──
  s.button(-306, 640, 84, 84, '', 'wood', L.hud, 'pause', () => pause(), 'i-pause');
  const heading = level ? `${index + 1} / ${LEVELS.length}` : s.say('friend');
  s.sign(-20, 642, heading, 38, CREAM, L.hud);
  s.sheet(268, 640, 150, 66, L.hud);
  s.pic('spool', 226, 641, L.hud + 1, 0.86);
  const leftText = s.text(292, 640, '', 38, INK, L.hud + 1);
  const guest = level ? level.guest : 'girl', face = s.pic('guest-' + guest, -280, 538, L.hud, 0.86);
  s.sheet(74, 548, 520, 104, L.hud);
  const speech = s.text(74, 548, '', 29, INK, L.hud + 1);
  const talk = (text: string): void => { const t = s.fold(text, 29, 480), k = Math.min(1, 484 / (29 * Math.max(...t.split('\n').map((l) => s.wide(l))))); speech.setText(t); speech.scaleX = speech.scaleY = k; void s.run(0.16, (v) => { if (speech.alive) speech.alpha = 0.3 + 0.7 * v; }); };
  const wish = level ? s.pick(WISHES[level.id]) : s.say('friendWon', friend?.length);
  talk(wish);

  // ── The cards ──
  const all = ways(n), per = all.length > 7 ? 7 : all.length, rows = Math.ceil(all.length / per);
  const cards = all.map((m, i) => {
    const row = Math.floor(i / per), inRow = row < rows - 1 ? per : all.length - per * row;
    const x = ((i % per) - (inRow - 1) / 2) * 98, y = rows > 1 ? 440 - row * 87 : 406, k = rows > 1 ? 1 : 1.14;
    const face2 = ctx.world.spawn({ x: x, y: y, image: s.art.card(task, m), layer: L.hud });
    face2.scaleX = face2.scaleY = k;
    const good = s.pic('tick', x + 36 * k, y + 32 * k, L.hud + 2), bad = s.pic('cross', x + 36 * k, y + 32 * k, L.hud + 2);
    good.visible = bad.visible = false;
    return { m: m, face: face2, k: k, good: good, bad: bad };
  });
  const judge = (gone: number, fell: boolean): void => {
    const c = cards.find((q) => q.m === gone);
    if (!c) return;
    const right = fell === mustFall(task, gone), mark = right ? c.good : c.bad;
    c.good.visible = right; c.bad.visible = !right;
    void s.run(0.25, (k) => { if (mark.alive) { mark.scaleX = mark.scaleY = Math.max(0.01, easeBack(k)); c.face.scaleX = c.face.scaleY = c.k * (1 + 0.07 * Math.sin(k * Math.PI)); } });
  };
  const forget = (): void => cards.forEach((c) => { c.good.visible = c.bad.visible = false; });

  // ── Below: the steps in a row and the buttons ──
  let chips: Actor[] = [], shownAs = '?';
  const row = (): void => {
    const w = b.word, key = toText(w) + '/' + b.lit;
    leftText.setText(String(Math.max(0, limit - w.length)));
    if (key === shownAs) return;
    shownAs = key;
    for (const c of chips) c.kill();
    const gap = Math.min(50, 660 / Math.max(1, w.length));
    chips = w.map((step, i) => {
      const a = s.pic(`step-${Math.abs(step) - 1}${step > 0 ? 'r' : 'l'}`, (i - (w.length - 1) / 2) * gap, CHIPS + (i === b.lit ? 8 : 0), L.hud, Math.min(1, gap / 42) * (i === b.lit ? 1.15 : 1));
      if (i < begun.length) a.alpha = 0.55;
      a.onTap(() => { if (state === 'play' && !b.pulled) { b.lit = b.lit === i ? -1 : i; b.refresh(); row(); } });
      return a;
    });
  };
  let foot: Actor[] = [], footAs = '';
  const buttons = (): void => {
    const now = state === 'test' ? 'test' : b.pulled ? 'pulled' : 'wind';
    if (now === footAs) return;
    footAs = now;
    for (const a of foot) if (a.alive) a.kill();
    foot = [];
    if (now === 'test') return;
    if (now === 'pulled') foot.push(...s.button(-120, BUTTONS, 440, 104, s.say('call'), 'red', L.hud, 'call', () => void deliver()), ...s.button(232, BUTTONS, 212, 104, s.say('hangBack'), 'gold', L.hud, 'hang', () => void toggle(0)));
    else {
      foot.push(...s.button(-120, BUTTONS, 440, 104, s.say('call'), 'red', L.hud, 'call', () => void deliver()));
      foot.push(...s.button(232, BUTTONS, 212, 104, level ? s.say('ask') : s.say('clear'), level ? 'teal' : 'wood', L.hud, level ? 'hint' : 'clear', () => { if (level) void hint(); else void clear(); }, level ? 'hat' : undefined));
    }
  };
  // A slip of paper over the pillows.
  let slip: Actor[] = [], slipTurn = 0;
  const note = (text: string, span = 1.7): void => {
    for (const a of slip) if (a.alive) a.kill();
    const mine = ++slipTurn, w = Math.min(660, Math.ceil((s.wide(text) * 30 + 80) / 20) * 20);
    slip = [s.sheet(0, -530, w, 60, L.nail + 6, '#fff6dc'), s.text(0, -530, text, 29, INK, L.nail + 7)];
    void s.wait(span).then(() => { if (mine === slipTurn) for (const a of slip) if (a.alive) a.kill(); });
  };

  const listen = (): void => {
    b.limit = limit;
    b.onStep = () => { b.lit = -1; forget(); row(); if (index === 0 && level && b.word.length === 1 && !isHung(save, level)) note(s.say('firstPull'), 4); };
    b.onStop = (why) => { if (slipTurn && slip[0]?.alive) return; hear(ctx, 'nope'); note(s.say(why === 'begun' ? 'begunStop' : 'noMore')); };
  };
  listen();
  b.set(begun);
  row(); buttons();

  // ── What the player does ──
  const toggle = async (gone: number): Promise<void> => {
    if (state !== 'play' || b.busy) return;
    if (!b.word.length) { hear(ctx, 'nope'); note(s.say('notYet')); return; }
    b.lit = -1; row();
    const fell = await b.pull(gone);
    if (!b.alive) return;
    if (gone) judge(gone, fell);
    if (gone && level && index === 0 && !isHung(save, level) && fell) note(s.say('firstCall'), 4);
    buttons();
  };
  const clear = async (): Promise<void> => {
    if (state !== 'play' || b.busy || b.pulled) return;
    while (b.alive && b.word.length > begun.length) await b.undo();
  };
  const saved = (): number => level && !level.own ? clamp(limit - b.word.length - losses, 0, SPARE) : 0;

  const deliver = async (): Promise<void> => {
    if (state !== 'play' || b.busy) return;
    if (b.pulled) await toggle(0);
    await b.settle();
    if (!b.word.length) { hear(ctx, 'nope'); note(s.say('notYet')); return; }
    state = 'test'; b.lit = -1; grab = null; choose = false; b.mark = -1; row(); forget(); buttons();
    const bad = wrongWay(task, b.word);
    for (const m of all) {
      b.rate = pace();
      const fell = await b.pull(m);
      if (!face.alive) return;
      judge(m, fell);
      if (m === bad) {
        b.rate = 1;
        hear(ctx, 'wrong');
        losses = Math.min(SPARE, losses + 1); wrong++;
        talk(s.say(mustFall(task, m) ? 'shouldFall' : 'shouldHold'));
        void s.run(0.4, (k) => { if (face.alive) face.angle = -7 * Math.sin(k * Math.PI); });
        ctx.platform.event('level_fail', { level: index + 1, steps: b.word.length, tries: wrong });
        note(s.say('frayed'), 2.4);
        await s.wait(1.4);
        state = 'play'; buttons();
        if (wrong % 3 === 0 && level) void gift();
        return;
      }
      hear(ctx, 'tick', { volume: 0.5, rate: 0.9 + 0.03 * all.indexOf(m) });
      await s.wait(0.16 / pace());
    }
    b.rate = 1;
    await b.pull(0);
    if (face.alive) await win();
  };
  const pace = (): number => (ctx.input.pointer.down || ctx.input.down('ok') ? 3.2 : 1.25) * (all.length > 7 ? 1.25 : 1);

  const win = async (): Promise<void> => {
    state = 'end';
    const used = b.word.length;
    hear(ctx, 'win');
    face.setImage(s.art.need(`guest-${guest}-glad`));
    void s.run(0.7, (k) => { if (face.alive) face.y = 538 + 16 * Math.abs(Math.sin(k * Math.PI * 2)) * (1 - k); });
    talk(s.pick(THANKS[guest][used % 2]));
    for (let i = 0; i < 3; i++) s.fx.burst({ look: 'star', count: 9, life: [0.7, 1.3], speed: [90, 260], angle: 90, spread: 140, gravity: 260, drag: 1.4, area: 130, size: [26, 6], color: ['#fff2b8', '#e3a834', '#f8ecd2'], spin: [40, 160] }, (i - 1) * 110, NAILS - 230);
    const before = ropes(save);
    let first = false, better = false;
    if (level) {
      first = !isHung(save, level);
      const v = level.own ? Math.min(limit, used + losses) : saved(), old = save.hung[level.id];
      better = first || (level.own ? v < old : v > old);
      if (better) save.hung[level.id] = v;
      if (first || used < save.used[level.id]) save.used[level.id] = used;
      if (ropes(save) > before) save.rope = ropes(save) - 1;
      store(ctx, save);
      ctx.platform.event('level_end', { level: index + 1, won: true, steps: used, mistakes: wrong, saved: level.own ? 0 : v });
    }
    await s.wait(1.5);
    if (!face.alive) return;
    if (level?.id === 'family' && !save.ended) { save.ended = true; store(ctx, save); ctx.goto('end'); return; }
    result(used, ropes(save) > before);
  };

  /** The result stands under the picture, which goes on hanging: a visiting card with the spool. */
  const result = (used: number, newRope: boolean): void => {
    const p = new Panel(s, 670, 490, '', -440), y = -440, best = level ? used <= level.short : false;
    s.first = 'next';
    p.add(s.sign(0, y + 196, s.say('won'), Math.min(44, 590 / s.wide(s.say('won'))), '#e3a834', L.panel + 1));
    p.text(-150, y + 116, s.say('used', used), 34);
    if (level) {
      const v = level.own ? Math.min(limit, used + losses) : saved(), spool = s.pic('spool', 74, y + 118, L.panel + 1, 1.05), t = s.text(170, y + 116, (level.own ? '−' : '+') + v, 44, level.own ? '#a8402c' : '#3f7a4c', L.panel + 1);
      p.add(spool, t);
      void s.run(0.9, (k) => { if (spool.alive) spool.angle = 360 * easeOut(k); });
      p.text(0, y + 52, newRope ? s.say('newRope') : best ? s.say('gold') : '', 28, 'center', '#8a5a1c');
      if (newRope) {
        hear(ctx, 'gift');
        for (let i = 0; i < 26; i++) { const a = s.pic('rope-' + (ropes(save) - 1), -156 + i * 12.4, y + 8 + 9 * Math.sin(i * 0.7), L.panel + 2); a.scaleX = 1.5; a.scaleY = 1.4; a.angle = 26 * Math.cos(i * 0.7); p.add(a); }
      }
      const to = next(save), done = count(save) >= LEVELS.length;
      if (best) b.gild();
      p.button(0, y - 66, 440, 96, done ? s.say('wall') : s.say('next'), 'red', 'next', () => { if (done) ctx.goto('wall'); else go(ctx, to); });
      p.button(-155, y - 176, 290, 84, s.say('wall'), 'wood', 'wall', () => ctx.goto('wall'));
      p.button(155, y - 176, 290, 84, s.say('again'), 'teal', 'again', () => ctx.goto('play', { level: index }));
    } else {
      p.text(150, y + 116, s.say('friendWon', friend?.length ?? 0), 30);
      p.button(0, y - 66, 440, 96, s.say('own'), 'red', 'next', () => ctx.goto('own'));
      p.button(0, y - 176, 290, 84, s.say('wall'), 'wood', 'wall', () => ctx.goto('wall'));
    }
  };

  // ── Grandfather ──
  const hint = async (): Promise<void> => {
    if (state !== 'play' || b.busy || !level || b.pulled) return;
    const list = WAYS[level.id].split(' '), mine = toText(b.word);
    let same = 0, best = list[0];
    for (const w of list) { let k = 0; while (k < w.length && w[k] === mine[k]) k++; if (k > same) { same = k; best = w; } }
    let text: string, move: number | null = null;
    if (mine.length === same && same === best.length) text = s.say('hintDone');
    else if (mine.length > same) text = s.say('hintBack', mine.length - same);
    else { move = toWord(best[same])[0]; text = s.say('hintGo'); }
    const costs = text !== s.say('hintDone');
    if (costs) losses = Math.min(SPARE, losses + 1);
    hear(ctx, 'hint');
    face.setImage(s.art.need('guest-grandpa'));
    talk(text);
    if (costs) note(s.say('hintCost'));
    ctx.platform.event('hint', { level: index + 1, steps: mine.length });
    if (move !== null) await show(move);
    else { if (mine.length > same) { b.lit = same; b.refresh(); row(); } await s.wait(2.6); }
    if (!face.alive || state !== 'play') return;
    face.setImage(s.art.need('guest-' + guest)); talk(wish);
  };
  /** A hand draws the step in the air. */
  const show = async (step: number): Promise<void> => {
    const x = nailX(Math.abs(step) - 1, n), d = Math.sign(step), hand = s.pic('hand', 0, 0, L.nail + 8);
    const bow = (k: number): [number, number] => [x + d * 74 * (2 * k - 1), NAILS - 60 + 132 * Math.sin(k * Math.PI)];
    for (let t = 0; t < 2; t++) await s.run(0.95, (k) => { if (!hand.alive) return; const [u, v] = bow(easeInOut(k)); hand.x = u + 16; hand.y = v - 26; hand.alpha = Math.min(1, 6 * k, 6 * (1 - k)); if (b.busy || b.held) hand.alpha = 0; });
    if (hand.alive) hand.kill();
  };
  /** After three wrong tries: a relation of this picture, wound and pulled before the player's eyes. */
  const gift = async (): Promise<void> => {
    if (!level || state !== 'play') return;
    state = 'test'; buttons();
    if (b.pulled) await b.pull(0);
    const word = toWord(LIKE[level.id]), nails = Math.max(...word.map(Math.abs));
    face.setImage(s.art.need('guest-grandpa')); talk(s.say('gift')); hear(ctx, 'gift');
    cards.forEach((c) => { c.face.alpha = 0.25; }); forget();
    for (const c of chips) c.kill(); chips = []; shownAs = '?';
    b.hidden = true;
    const d = new Board(s, { y: NAILS, nails: nails, image: 'pic-blank', rope: style });
    await s.wait(0.6);
    for (const step of word) { if (!d.alive) return; await d.wind(step, 0.55); await s.wait(0.12); }
    await d.settle();
    for (const m of ways(nails)) { if (!d.alive) return; await d.pull(m); await s.wait(0.45); }
    if (!d.alive) return;
    d.kill(); b.hidden = false; b.refresh();
    cards.forEach((c) => { c.face.alpha = 1; });
    face.setImage(s.art.need('guest-' + guest)); talk(wish);
    state = 'play'; row(); buttons();
  };

  // ── Pause ──
  const pause = (): void => {
    if (state !== 'play' || s.covered) return;
    state = 'sheet'; grab = null; b.held = false; ctx.platform.mayLeave(true); s.first = 'resume';
    const p = new Panel(s, 600, 760, s.say('paused')), done = (): void => { p.close(); state = 'play'; ctx.platform.mayLeave(false); };
    ropeRow(s, p, 176, (i) => { style = i; b.dress(i); });
    p.button(0, 60, 440, 92, s.say('resume'), 'red', 'resume', done);
    p.button(0, -42, 440, 80, s.say('clear'), 'teal', 'clear', () => { done(); void toggle(0).then(clear); });
    p.button(0, -132, 440, 80, s.say('help'), 'teal', 'help', () => { p.close(); showHelp(s, () => { state = 'play'; ctx.platform.mayLeave(false); }); });
    p.button(0, -222, 440, 80, s.say('wall'), 'wood', 'wall', () => ctx.goto('wall'));
    p.button(0, -312, 440, 80, s.say('toTitle'), 'wood', 'title', () => ctx.goto('title'));
  };

  // ── Hand and keys ──
  const teach = level !== null && index === 0 && !isHung(save, level);
  const keysNote = !teach && ctx.input.device === 'keys' && index === 1;
  if (teach) note(s.say('first'), 6);
  if (keysNote) { const t = s.text(0, -694 + 26, s.say('keys').split('\n')[0], 20, CREAM, L.hud); void s.wait(14).then(() => { if (t.alive) t.kill(); }); }
  let hand: Actor | null = null, lesson = 25;
  s.each((dt) => {
    const { input } = ctx, p = input.pointer;
    // Next door somebody practises and never gets past the same bar.
    if ((lesson -= dt) < 0) { lesson = 55 + 40 * Math.random(); hear(ctx, 'piano', { volume: 0.22 }); }
    if (teach) {
      const want = state === 'play' && !b.word.length && !b.held && !b.busy;
      if (want && !hand) hand = s.pic('hand', 0, 0, L.nail + 8);
      if (hand) { const k = ctx.time.now * 0.55 % 1, e = easeInOut(Math.min(1, k * 1.25)); hand.visible = want; hand.x = gapX(0, n) + 168 * e + 16; hand.y = NAILS - 66 + 140 * Math.sin(e * Math.PI) - 26; hand.alpha = Math.min(1, 8 * k, 8 * (1 - k)); }
    }
    if (state !== 'play' || s.covered) return;
    if (p.pressed && !b.busy) {
      const touch = input.device === 'touch';
      if (!b.pulled && b.nearBead(p.x, p.y, touch ? 62 : 46)) { grab = { x: b.head[0] - p.x, y: b.head[1] + NAILS - p.y, touch: touch }; b.held = true; hear(ctx, 'page', { volume: 0.5 }); choose = false; b.mark = -1; }
      else { const i = b.nailAt(p.x, p.y); if (i >= 0) { void toggle(b.gone ^ 1 << i); return; } }
    }
    if (grab) {
      if (p.down) {
        // Under a finger the bead moves up out of its way.
        const to = grab.touch ? 58 : 0, k = Math.min(1, dt * 9);
        grab.x -= grab.x * k; grab.y += (to - grab.y) * k;
        b.moveTo(p.x + grab.x, p.y + grab.y - NAILS);
      } else { grab = null; b.held = false; void b.settle(); }
      return;
    }
    if (b.busy) return;
    if (input.pressed('pause')) return;
    for (let i = 0; i < n; i++) if (input.pressed('n' + (i + 1))) { void toggle(b.gone ^ 1 << i); return; }
    if (input.pressed('hint')) { void hint(); return; }
    if (input.pressed('pull')) {
      if (choose && !b.pulled) { choose = false; b.mark = -1; } else if (choose) { choose = false; b.mark = -1; void toggle(0); } else { choose = true; b.mark = 0; }
      return;
    }
    if (choose) {
      if (s.dx) { b.mark = clamp(b.mark + s.dx, 0, n - 1); hear(ctx, 'page', { volume: 0.4 }); }
      if (input.pressed('ok')) void toggle(b.gone ^ 1 << b.mark);
      if (input.pressed('back')) { choose = false; b.mark = -1; if (b.pulled) void toggle(0); }
      return;
    }
    if (input.pressed('back')) { if (b.pulled) void toggle(0); else void b.undo(); return; }
    if (input.pressed('ok')) { if (b.pulled) void toggle(0); else void deliver(); return; }
    if (s.dx && !b.pulled) void b.hop(s.dx, input.stick('move').y < -0.4);
  });
}

/** Opens a picture; a big job only when the spool is long enough. */
export function go(ctx: Ctx, i: number): void {
  const p = load(ctx), l = LEVELS[i];
  if (!open(p, i) || allowance(p, l) < l.short) { ctx.goto('wall', { look: i }); return; }
  ctx.platform.event('level_start', { level: i + 1 });
  ctx.goto('play', { level: i });
}
