// Pages that open over a room: the question of a chest or a seal, the way to the right answer after a slip, the prize, a rest.
import type { Ctx } from '../../../engine/api/core';
import { SAY, type Ask, type Fig as Drawing } from './ask-kit';
import { kindOf } from './asks';
import { WEAPONS, type Notes, type Prize } from './dungeon';
import type { Gear } from './arena';
import { Formula } from './formula';
import { Fig, has, LAYER, Page, PAL, sfx } from './kit';
import { CHARM_NAMES, say, STORY, T, WEAPON_NAMES, type Lang } from './words';

/** A question is written into a field: sentences, formulas and, where there is one, the drawing. */
export function write(p: Page, q: Ask, x: number, y: number, w: number, h: number, color: string): void {
  const { ctx, lang } = p, left = q.fig ? x - w / 4 + 6 : x, right = q.fig ? x + w / 4 - 4 : x, room = q.fig ? w / 2 - 14 : w, formulas = q.lines.filter((l) => l.f !== undefined).length;
  if (q.fig) draw(p, q.fig, left, y, w / 2 - 30, h - 14, color);
  const made = q.lines.map((l) => (l.f !== undefined ? p.keep(new Formula(ctx, l.f, 0, 0, formulas > 1 ? 40 : q.lines.length > 1 ? 46 : 56, { w: room, h: h / Math.max(1, q.lines.length) - 2 }, { color, layer: LAYER.text + p.up, lang })) : p.flow(0, 0, say(SAY[l.s], lang, ...(l.a ?? [])), q.lines.length > 2 ? 24 : q.lines.length > 1 || q.fig ? 27 : 32, color, room)));
  const tall = made.map((m) => (m instanceof Formula ? m.h : m.height * m.scaleY)), gap = Math.min(16, (h - tall.reduce((a, b) => a + b, 0)) / (made.length + 1));
  let top = y + (tall.reduce((a, b) => a + b, 0) + gap * (made.length - 1)) / 2;
  made.forEach((m, i) => { const cy = top - tall[i] / 2; if (m instanceof Formula) m.move(right, cy); else { m.x = right; m.y = cy; } top -= tall[i] + gap; });
}

/** The drawing of a question, with its measures. */
function draw(p: Page, g: Drawing, x: number, y: number, w: number, h: number, color: string): void {
  const line = (x1: number, y1: number, x2: number, y2: number, t = 3): void => { const len = Math.hypot(x2 - x1, y2 - y1), a = p.keep(p.ctx.world.spawn({ x: (x1 + x2) / 2, y: (y1 + y2) / 2, shape: { kind: 'rect', width: len + t, height: t, color, radius: t / 2 }, layer: LAYER.text + p.up })); a.angle = (Math.atan2(y2 - y1, x2 - x1) * 180) / Math.PI; };
  const label = (s: string | number, lx: number, ly: number): void => { p.text(lx, ly, String(s), 23, s === '?' ? PAL.gold : color, 120, { one: true, font: 'maths', bold: true }); };
  const arc = (cx: number, cy: number, r: number, from: number, to: number): void => { const n = Math.max(3, Math.round(Math.abs(to - from) / 14)); for (let i = 0; i < n; i++) { const a = ((from + ((to - from) * i) / n) * Math.PI) / 180, b = ((from + ((to - from) * (i + 1)) / n) * Math.PI) / 180; line(cx + Math.cos(a) * r, cy + Math.sin(a) * r, cx + Math.cos(b) * r, cy + Math.sin(b) * r, 2.5); } };
  if (g.k === 'rect') {
    const k = Math.min((w - 50) / g.w, (h - 40) / g.h), a = (g.w * k) / 2, b = (g.h * k) / 2, cx = x + 12, cy = y + 12;
    line(cx - a, cy - b, cx + a, cy - b); line(cx + a, cy - b, cx + a, cy + b); line(cx + a, cy + b, cx - a, cy + b); line(cx - a, cy + b, cx - a, cy - b);
    label(g.w, cx, cy - b - 17); label(g.h, cx - a - 20, cy);
  } else if (g.k === 'tri') {
    const k = Math.min((w - 30) / g.b, (h - 40) / g.h), a = Math.max(66, (g.b * k) / 2), b = Math.max(34, (g.h * k) / 2), cy = y + 12, tip = x - a * 0.3;
    line(x - a, cy - b, x + a, cy - b); line(x + a, cy - b, tip, cy + b); line(tip, cy + b, x - a, cy - b);
    for (let i = 0; i < 5; i++) line(tip, cy + b - (2 * b * (i + 0.15)) / 5, tip, cy + b - (2 * b * (i + 0.65)) / 5, 2);
    label(g.b, x, cy - b - 17); label(g.h, tip + 21, cy - b * 0.4);
  } else if (g.k === 'circle') { const r = Math.min(w, h) / 2 - 6; arc(x, y, r, 0, 360); line(x, y, x + r, y); label(g.r, x + r / 2, y + 16); }
  else if (g.k === 'line') {
    const a = w / 2 - 4, cy = y - h * 0.26, t = (g.a * Math.PI) / 180, l = Math.min(a, h * 0.7);
    line(x - a, cy, x + a, cy); line(x, cy, x + Math.cos(t) * l, cy + Math.sin(t) * l);
    arc(x, cy, 26, 0, g.a); arc(x, cy, 34, g.a, 180);
    const m = (d: number): [number, number] => [x + Math.cos((d * Math.PI) / 180) * 56, cy + Math.max(14, Math.sin((d * Math.PI) / 180) * 50)];
    label(`${g.a}°`, ...m(g.a / 2)); label('?', ...m((g.a + 180) / 2));
  } else {
    const k = Math.min((w - 44) / g.b, (h - 38) / g.a), a = (g.a * k) / 2, b = (g.b * k) / 2, cx = x + 10, cy = y + 12, name = (id: 'a' | 'b' | 'c'): string => (g.ask === id ? '?' : String(g[id]));
    line(cx - b, cy - a, cx + b, cy - a); line(cx - b, cy - a, cx - b, cy + a); line(cx - b, cy + a, cx + b, cy - a); line(cx - b + 12, cy - a, cx - b + 12, cy - a + 12, 2); line(cx - b, cy - a + 12, cx - b + 12, cy - a + 12, 2);
    label(name('b'), cx, cy - a - 17); label(name('a'), cx - b - 19, cy); label(name('c'), cx + 16, cy + 18);
  }
}

/** The way to the right answer, short and kind. `done` runs when the player has read it. */
export function explain(ctx: Ctx, lang: Lang, lines: string[], tip: string, done: () => void): Page {
  const p = new Page(ctx, lang), last = Math.min(4, lines.length) - 1;
  const rows = lines.slice(0, 4).map((l, i) => p.formula(l, 0, 0, 38, 420, 104, i === last ? '#1f6a48' : PAL.ink)), h = 242 + rows.reduce((s, r) => s + Math.max(34, r.h) + 22, 0), top = h / 2;
  p.shade('c0'); p.panel(0, 0, 480, h);
  let y = top - 78;
  for (const r of rows) { const tall = Math.max(34, r.h) + 22; r.move(0, y - tall / 2); y -= tall; }
  p.text(0, top - 44, say(T.almost, lang), 28, PAL.soft, 420, { one: true, bold: true });
  p.flow(0, -top + 128, tip, 21, PAL.soft, 400);
  p.button(0, -top + 56, 220, 60, say(T.gotIt, lang), () => { p.kill(); done(); }, 'main');
  p.first(0);
  return p;
}

/** The open question of a chest or a seal. `answer` gives the next one after a slip, or null when the lock is done with. */
export function askSheet(ctx: Ctx, lang: Lang, title: string, first: Ask, lens: boolean, answer: (i: number) => Ask | null, leave: () => void, show: (p: Page) => void, done: () => void): Page {
  const open = (q: Ask): Page => {
    const p = new Page(ctx, lang);
    p.shade('b0'); p.panel(0, 44, 500, 592);
    p.text(0, 296, title, 25, PAL.soft, 420, { one: true, bold: true });
    p.panel(0, 164, 450, 200, 'slate');
    write(p, q, 0, 164, 400, 160, PAL.cream);
    const out = lens && q.opts.length > 2 ? q.opts.findIndex((_, i) => i !== q.right) : -1, shown = q.opts.map((_, i) => i).filter((i) => i !== out), wide = shown.length > 3;
    let busy = false;
    shown.forEach((i, k) => {
      const x = wide ? (k % 2 ? 112 : -112) : (k - (shown.length - 1) / 2) * 152, y = wide ? (k < 2 ? 6 : -92) : -40, w = wide ? 208 : 142;
      p.button(x, y, w, 86, { f: q.opts[i] }, () => {
        if (busy) return;
        busy = true;
        const good = i === q.right;
        sfx(ctx, good ? 'right' : 'wrong');
        p.panel(x, y, w + 4, 90, good ? 'good' : 'bad', 20); p.formula(q.opts[i], x, y + 1, 38, w - 26, 70);
        if (!good) { const r = shown.indexOf(q.right), rx = wide ? (r % 2 ? 112 : -112) : (r - (shown.length - 1) / 2) * 152, ry = wide ? (r < 2 ? 6 : -92) : -40; p.panel(rx, ry, w + 4, 90, 'good', 20); p.formula(q.opts[q.right], rx, ry + 1, 38, w - 26, 70); }
        ctx.time.after(good ? 0.55 : 0.9, () => {
          if (p.closed) return;
          p.kill();
          const next = answer(i);
          if (good) done(); else show(explain(ctx, lang, q.why, say(kindOf(q.kind).tip, lang), () => { if (next) show(open(next)); else done(); }));
        });
      }, 'card', 38);
    });
    p.button(0, -192, 190, 54, say(T.close, lang), () => { if (busy) return; p.kill(); leave(); done(); }, 'side', 23);
    return p;
  };
  return open(first);
}

export function prizeSheet(ctx: Ctx, lang: Lang, prize: Prize, done: () => void): Page {
  const p = new Page(ctx, lang), arm = 'weapon' in prize, [name, what] = arm ? WEAPON_NAMES[prize.weapon] : CHARM_NAMES[prize.charm];
  p.shade('b0'); p.panel(0, 20, 460, 480);
  p.text(0, 216, say(T.took, lang), 24, PAL.soft, 400, { one: true });
  const pic = p.image(0, 110, arm ? 'w-' + prize.weapon : 'c-' + prize.charm, arm ? 2 : 1.9);
  if (arm && prize.weapon !== 'fan' && prize.weapon !== 'square') pic.put(0, 110, 1, 1, 1, 18);
  p.text(0, 14, say(name, lang), 38, PAL.ink, 400, { one: true, bold: true });
  p.flow(0, -36, say(what, lang), 24, PAL.soft, 400);
  if (arm) p.flow(0, -84, say(T.newTool, lang), 18, PAL.soft, 400);
  p.button(0, -154, 220, 62, say(T.resume, lang), () => { p.kill(); done(); }, 'main');
  p.first(0);
  return p;
}

export function pauseSheet(ctx: Ctx, lang: Lang, gear: Gear, change: () => void, done: () => void, book: () => void, quit: () => void): Page {
  const p = new Page(ctx, lang), n = gear.owned.length;
  p.shade('b0'); p.panel(0, 10, 490, 690);
  p.text(0, 306, say(T.pause, lang), 34, PAL.ink, 420, { one: true, bold: true });
  p.button(0, 236, 300, 64, say(T.resume, lang), () => { p.kill(); done(); }, 'main', 28);
  p.text(0, 176, say(T.swap, lang), 20, PAL.soft, 420, { one: true });
  gear.owned.forEach((id, i) => {
    const row = Math.floor(i / 4), inRow = Math.min(4, n - row * 4), x = ((i % 4) - (inRow - 1) / 2) * 112, y = 112 - row * 92, box = p.panel(x, y, 104, 84, id === gear.weapon ? 'good' : 'card', 10);
    p.image(x, y, 'w-' + id, 0.85);
    p.key(x, y, 104, 84, () => { gear.weapon = id; p.kill(); change(); }, box);
  });
  const [name, what] = WEAPON_NAMES[gear.weapon], low = n > 4 ? -46 : 40;
  p.text(0, low, say(name, lang) + '  ' + '★'.repeat(WEAPONS[gear.weapon].stars), 23, PAL.ink, 430, { one: true, bold: true });
  p.text(0, low - 30, say(what, lang), 19, PAL.soft, 430, { one: true });
  gear.charms.forEach((c, i) => { const x = (i - (gear.charms.length - 1) / 2) * 62; p.image(x, -116, 'c-' + c, 0.72); });
  p.button(-114, -190, 214, 60, say(T.notebook, lang), () => { p.kill(); book(); }, 'side', 24);
  p.button(114, -190, 214, 60, say(T.quit, lang), () => { p.kill(); quit(); }, 'side', 24);
  p.flow(0, -254, say(T.how, lang).split('|')[['touch', 'keys', 'pad'].indexOf(ctx.input.device)], 19, PAL.ink, 420);
  p.text(0, -302, say(T.kept, lang), 17, PAL.soft, 420, { one: true });
  p.first(0);
  return p;
}

/** All kinds of questions of the year, with what went well and what did not. */
export function bookSheet(ctx: Ctx, lang: Lang, notes: Notes, kinds: string[], title: string, done: () => void): Page {
  const p = new Page(ctx, lang), step = Math.min(84, 660 / kinds.length);
  p.shade('d0'); p.panel(0, 10, 510, 860);
  p.text(0, 394, `${say(T.notebook, lang)}  ${title}`, 30, PAL.ink, 440, { one: true, bold: true });
  p.text(0, 360, say(T.bookLine, lang), 17, PAL.soft, 440, { one: true });
  kinds.forEach((id, i) => {
    const y = 316 - i * step, k = kindOf(id), b = notes.book[id];
    p.text(-218, y + (b ? 17 : 12), say(k.name, lang), 22, b ? PAL.ink : '#a598a8', 320, { one: true, align: 'left', bold: true });
    const due = notes.due.some((e) => e.kind === id), line = b ? say(due ? T.bookBack : k.tip, lang) : say(T.bookEmpty, lang), color = due ? '#a8602a' : PAL.soft, low = p.text(-218, y - 15, line, 17, color, 9999, { one: true, align: 'left' });
    // A long tip takes two lines, so that it can still be read on a phone.
    if (low.width > 380) { low.kill(); const a = p.text(-28, y - 16, line, 17, color, 380, { align: 'left' }); if (a.height > 46) { const m = 46 / a.height; a.scaleX = a.scaleY = m; a.x = -218 + 190 * m; } }
    if (b) { p.text(196, y + 8, String(b[0]), 25, PAL.green, 60, { one: true, align: 'right', bold: true }); p.text(226, y + 8, String(b[1]), 25, PAL.red, 60, { one: true, align: 'right', bold: true }); }
    p.panel(0, y - step / 2 + 4, 440, 2, 'line', 1);
  });
  p.button(0, -372, 200, 58, say(T.back, lang), () => { p.kill(); done(); }, 'main', 25);
  p.first(0);
  return p;
}

/** A few lines of the story, one after another; a tap goes on. */
export function storySheet(ctx: Ctx, lang: Lang, part: number, head: string, done: () => void, over = true): Page {
  const p = new Page(ctx, lang), lines = STORY[part];
  if (over) {
    // The tower hall of the title, dark, behind the words.
    p.keep(ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 900, height: 1350, color: '#171430' }, layer: LAYER.shade - 0.6 }));
    if (has('title')) p.keep(new Fig(ctx, 'title', LAYER.shade - 0.5).put(0, 0));
  }
  const back = p.shade(over ? 'b4' : '88', '#171430');
  if (head) p.text(0, 300, head, 40, PAL.gold, 480, { one: true, font: 'title' });
  lines.forEach((l, i) => { const a = p.flow(0, (lines.length - 1) * 62 - i * 124 + 10, say(l, lang), 25, PAL.cream, 430); a.alpha = 0; ctx.time.after(0.25 + i * 0.7, () => { if (a.alive) void a.tween({ alpha: 1 }, 0.5); }); });
  const go = (): void => { p.kill(); done(); };
  p.button(0, -330, 220, 62, say(T.resume, lang), go, 'main');
  let ready = false;
  ctx.time.after(0.5, () => { ready = true; });
  back.onTap(() => { if (ready && !p.closed) go(); });
  p.first(0);
  return p;
}
