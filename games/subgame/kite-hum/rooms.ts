// Everything on the ground: the hill of the title, the sixteen songs and their pages, kites and tails, a song of one's own.

import type { Actor, Ctx } from '../../../engine/api/core';
import { pic } from './art';
import { AMBER, clamp, Heap, INK, PAPER, SLATE, SOFT, Stage, wrap, Z } from './kit';
import { Flight, flyable, fromCode, heightAt, KITES, noteAt, notesOf, phrases, SONGS, SPEEDS, TAILS, toCode, unitsOf, type KiteId, type Own, type TailId } from './rules';
import { Aloft, cloth, INKS, outdoors, Picture, Y } from './sky';
import { hear, rateOf } from './sounds';
import { cost, current, load, make, open, save, total } from './state';
import { KITE, NAME_A, NAME_B, SEASON, SONG, TAIL } from './words';

/** The red ink of a finished corner, one colour for each season. */
const TINT = ['#dcebc4', '#cfe8ee', '#f3dfc0', '#e8edf4'];
function head(s: Stage, title: string, to: string): void { s.sign(0, 312, title, 46, INK, Z.hud); s.button({ x: -586, y: 312, w: 92, h: 64, label: '<', size: 34, layer: Z.hud, tag: 'back', go: () => s.ctx.goto(to) }); s.onBack = () => s.ctx.goto(to); }
function purse(s: Stage, x: number, text: string, icon: string): Actor { s.panel(x, 312, 176, 62, Z.hud, SLATE); pic(s.ctx, icon, x - 56, 313, Z.hud + 1, icon === 'star' ? 0.72 : 0.95); return s.text(x + 18, 312, text, 30, INK, Z.hud + 1, { font: 'title', room: 110 }); }

export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), now = current(g), season = g.ended ? new Date().getSeconds() % 4 : SONGS[now].season;
  cloth(s, () => {
    outdoors(s, season); const boy = pic(ctx, 'aman-pull' + season, -486, -112, Z.water, 0.82); void boy;
    const f = new Flight(KITES.find((k) => k.id === g.kite)!, false, g.tail), a = new Aloft(s, g.kite, g.tail ?? 'ribbon', () => ({ x: -438, y: -84 }), 1.35); a.settle(-130, Y(4.6) - 36); let t = 0;
    s.each((dt) => { t += dt; f.power = 100; f.step(dt, true, 4.6 + 1.5 * Math.sin(t * 0.8) + 0.8 * Math.sin(t * 1.7)); a.set(-130 + 36 * Math.sin(t * 0.5), Y(f.h) - 36, dt, true, 100); });
    s.sign(316, 184, s.say('title'), s.lang === 'en' ? 70 : s.lang === 'ja' ? 88 : 104, INK, Z.hud); s.panel(300, 84, s.lang === 'en' ? 640 : 600, 54, Z.hud, SLATE); s.text(300, 84, s.say('tagline'), s.lang === 'en' ? 24 : 26, INK, Z.hud + 1);
    s.button({ x: 300, y: -30, w: 400, h: 104, label: s.say('start'), main: true, size: 40, layer: Z.hud, tag: 'start', go: () => (g.stars[0] ? ctx.goto('songs') : ctx.goto('fly', { song: 0 })) });
    const row: [string, string, () => void][] = [[s.say('evening'), 'evening', () => ctx.goto('fly', { evening: true })], [s.say('kites'), 'kites', () => ctx.goto('kites')], [s.say('write'), 'write', () => ctx.goto('write')]];
    if (g.stars[0]) row.forEach(([label, tag, go], i) => s.button({ x: 300 + (i - 1) * 206, y: -140, w: 196, h: 82, label: label, size: 26, layer: Z.hud, tag: tag, off: tag === 'write' && !g.stars[15], go: go })); s.lead('start');
  });
}

/** Sixteen songs on four strips of paper, one for each season. */
export function songsScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), now = current(g); ctx.platform.mayLeave(true);
  cloth(s, () => {
    outdoors(s, SONGS[now].season); head(s, s.say('songs'), 'title'); purse(s, 356, String(total(g)), 'star'); purse(s, 545, String(g.paper), 'sheet');
    for (let q = 0; q < 4; q++) {
      const y = 196 - q * 134; s.panel(0, y, 1256, 124, Z.thing + 2, { ...PAPER, color: TINT[q], color2: TINT[q] }); s.sign(-588, y, s.line(SEASON[q]), s.lang === 'en' ? 20 : 40, INK, Z.thing + 3);
      for (let k = 0; k < 4; k++) {
        const i = q * 4 + k, x = -400 + k * 283, may = open(g, i), stars = g.stars[i], paper = s.panel(x, y, 270, 106, Z.thing + 3, i === now ? { ...PAPER, border: { color: AMBER, width: 4 } } : PAPER); if (!may) paper.alpha = 0.45;
        const icon = pic(ctx, `p-${SONGS[i].id}-${[2, 0, 5, 0, 0, 1, 0, 0, 3, 0, 1, 7, 0, 1, 1, 6][i]}`, x - 88, y, Z.thing + 4, 1), big = Math.min(82 / icon.width, 86 / icon.height); icon.scaleX = icon.scaleY = big; icon.alpha = may ? (stars ? 1 : 0.5) : 0.18;
        const label = wrap(s.line(SONG[i]), 25, 172), two = label.includes('\n'); s.text(x + 42, y + (two ? 18 : 22), label, two ? 23 : 26, may ? INK : SOFT, Z.thing + 5);
        if (may) for (let v = 0; v < 3; v++) pic(ctx, v < stars ? 'star' : 'star-off', x + 4 + v * 38, y - (two ? 33 : 24), Z.thing + 5, two ? 0.48 : 0.56); else s.text(x + 42, y - 24, s.say('stars', SONGS[i].need), 24, SOFT, Z.thing + 5);
        s.spot({ x: x, y: y, w: 270, h: 110, layer: Z.thing + 3, tag: i === now ? 'now' : 's' + (i + 1), alive: () => true, go: () => { if (may) { hear(ctx, 'tap'); ctx.goto('page', i); } else { hear(ctx, 'nope'); s.float(x, y + 20, s.say('need', SONGS[i].need), 28, AMBER); } } });
      }
    }
    s.lead('now');
  });
}

/** A page: the picture of a song as far as it was flown, to look at, to listen to, to fly. */
export function pageScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = load(ctx), i = (data as number) ?? 0, song = SONGS[i], d = g.drawn[i]; ctx.platform.mayLeave(true);
  cloth(s, () => {
    outdoors(s, song.season, -40); head(s, s.line(SONG[i]), 'songs'); for (let v = 0; v < 3; v++) pic(ctx, v < g.stars[i] ? 'star' : 'star-off', 440 + v * 64, 312, Z.hud, 0.95);
    const p = new Picture(s, i, Z.thing + 1, 0.12); d?.fits.forEach((f, n) => { p.parts[n].alpha = f ? 1 : 0.32; }); if (d) p.remember(d, INKS[g.kite], Z.water);
    // Only listening: the wind hums the whole song and points at each part as it goes.
    const list = phrases(i), voice = ctx.audio.loop('wind', { volume: 0 }); let on = false, n = 0, t = 0, beat = -1; const leaf = pic(ctx, 'leaf', 0, 0, Z.hud, 1.2); leaf.visible = false;
    const listen = s.button({ x: -190, y: -296, w: 280, h: 92, label: s.say('hear'), size: 30, layer: Z.hud, tag: 'hear', go: () => { on = !on; n = 0; t = -0.3; voice.volume = 0; leaf.visible = on; } }); void listen;
    s.each((dt) => { if (!on) return; t += dt; const q = list[n].options[0], len = unitsOf(q) / song.speed, u = t * song.speed, a = p.parts[n]; if (t >= 0 && t < len) { const h = heightAt(q, u), k = noteAt(q, u), from = unitsOf(q.slice(0, k)), age = (u - from) / song.speed; voice.rate = rateOf(h); voice.volume = 0.55 * clamp(age / 0.05, 0.12, 1); leaf.x = a.x - a.width * 0.4 + a.width * 0.8 * (t / len); leaf.y = a.y + a.height * 0.3 + (h - 4) * 9; if (Math.floor(u) !== beat) { beat = Math.floor(u); hear(ctx, 'pluck', { volume: 0.3, rate: [0.6674, 1, 0.8909, 1][beat & 3] }); } } else voice.volume = 0; if (t > len + 0.35) { t = 0; beat = -1; n++; if (n >= list.length) { on = false; leaf.visible = false; } } });
    s.button({ x: 150, y: -296, w: 340, h: 100, label: s.say('fly'), main: true, size: 38, layer: Z.hud, tag: 'fly', go: () => ctx.goto('fly', { song: i }) });
    for (const q of [-1, 1]) { const j = i + q; if (j >= 0 && j < 16 && open(g, j)) s.button({ x: q * 560, y: -296, w: 110, h: 84, label: q < 0 ? '<' : '>', size: 34, layer: Z.hud, tag: q < 0 ? 'before' : 'after', go: () => ctx.goto('page', j) }); }
    if (d) { s.panel(-420, -296, 150, 60, Z.hud, SLATE); s.text(-420, -296, `${d.fits.filter(Boolean).length} / ${d.fits.length}`, 28, INK, Z.hud + 1); }
    s.lead('fly');
  });
}

/** Eight kites and five tails, each made of paper earned in the air. */
export function kitesScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), h = new Heap(); ctx.platform.mayLeave(true);
  cloth(s, () => {
    outdoors(s, SONGS[current(g)].season); head(s, s.say('kites'), g.stars[0] ? 'songs' : 'title'); const money = purse(s, 545, '', 'sheet');
    let pick: KiteId | TailId = g.kite;
    const draw = (): void => {
      h.clear(); money.setText(String(g.paper));
      KITES.forEach((k, i) => { const x = -545 + (i % 4) * 172, y = 172 - Math.floor(i / 4) * 178, have = g.kites.includes(k.id); h.add(s.panel(x, y, 164, 168, Z.thing + 2, pick === k.id ? { ...PAPER, border: { color: AMBER, width: 4 } } : PAPER)); const a = h.add(pic(ctx, 'k-' + k.id, x, y + 18, Z.thing + 3, 0.78)); if (!have) a.alpha = 0.42; if (g.kite === k.id) h.add(s.text(x, y - 62, s.say('used'), 24, AMBER, Z.thing + 4)); else if (!have) h.add(s.text(x, y - 62, String(k.cost), 26, INK, Z.thing + 4, { font: 'title' })); s.spot({ x: x, y: y, w: 164, h: 168, layer: Z.thing + 2, tag: 'kite', alive: () => a.alive, go: () => { pick = k.id; hear(ctx, 'tap'); draw(); } }); });
      TAILS.forEach((k, i) => { const x = -559 + i * 137.5, y = -196, have = g.tails.includes(k.id), a = h.add(s.panel(x, y, 130, 164, Z.thing + 2, pick === k.id ? { ...PAPER, border: { color: AMBER, width: 4 } } : PAPER)); for (let n = 0; n < 4; n++) { const b = h.add(pic(ctx, 't-' + k.id, x - 30 + n * 20, y + 44 - n * 16, Z.thing + 3, 1.1)); b.angle = k.id === 'bell' ? 0 : -38; if (!have) b.alpha = 0.45; } h.add(s.text(x, y - 60, g.tail === k.id ? s.say('used') : have ? '' : String(k.cost), 24, g.tail === k.id ? AMBER : INK, Z.thing + 4)); s.spot({ x: x, y: y, w: 130, h: 164, layer: Z.thing + 2, tag: 'tail', alive: () => a.alive, go: () => { pick = k.id; hear(ctx, 'tap'); draw(); } }); });
      const isTail = TAILS.some((t) => t.id === pick), info = isTail ? TAIL[pick as TailId] : KITE[pick as KiteId], have = isTail ? g.tails.includes(pick as TailId) : g.kites.includes(pick as KiteId), used = isTail ? g.tail === pick : g.kite === pick, c = cost(pick), can = g.paper >= c;
      h.add(s.panel(392, -10, 440, 534, Z.thing + 2, PAPER)); if (isTail) for (let n = 0; n < 6; n++) { const b = h.add(pic(ctx, 't-' + pick, 300 + n * 36, 170 - n * 17, Z.thing + 3, 1.9)); b.angle = pick === 'bell' ? 0 : -25; } else h.add(pic(ctx, 'k-' + pick, 392, 130, Z.thing + 3, 1.55)); h.add(s.sign(392, -10, s.line(info.name), 38, INK, Z.thing + 3)); h.add(s.text(392, -84, wrap(s.line(info.text), 27, 390), 27, SOFT, Z.thing + 3));
      if (!have) h.add(s.button({ x: 392, y: -206, w: 360, h: 88, label: s.say('fold', c), main: can, off: !can, size: 29, layer: Z.thing + 4, tag: 'make', go: () => { if (make(ctx, g, pick)) { ctx.platform.event('buy', { what: pick }); hear(ctx, 'buy'); s.fx.burst({ look: 'soft', count: 18, life: [0.5, 1], speed: [70, 200], drag: 2, size: [14, 4], color: ['#fff3c4', '#ffffff'], pickColor: true, alpha: [1, 0] }, 392, 130); draw(); } } }));
      else h.add(s.button({ x: 392, y: -206, w: 360, h: 88, label: s.say(used ? (isTail ? 'off' : 'used') : 'use'), main: !used, off: used && !isTail, size: 29, layer: Z.thing + 4, tag: 'use', go: () => { if (isTail) g.tail = used ? null : (pick as TailId); else g.kite = pick as KiteId; save(ctx); draw(); } }));
    };
    draw(); s.lead('kite');
  });
}

const blank = (): Own => ({ season: 0, kite: 0, speed: 1, name: Math.floor(Math.random() * 256), lines: [[1, 2, 3, 3, 2, 2], [3, 4, 5, 5, 3, 3], [5, 4, 3, 2, 3, 3], [2, 1, 2, 3, 1, 1]] });
let draft: Own | null = null;
/** Six squares a line, eight high: a finger drawn across them writes a line of a song. */
export function writeScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), h = new Heap(), low = new Heap(); ctx.platform.mayLeave(true); const o = (draft ??= g.own[0] ? (JSON.parse(JSON.stringify(g.own[0])) as Own) : blank()); let at = 0, playing = false, t = 0, n = 0, beat = -1;
  cloth(s, () => {
    outdoors(s, o.season); s.button({ x: -586, y: 312, w: 92, h: 64, label: '<', size: 34, layer: Z.hud, tag: 'back', go: () => { keep(); ctx.goto('title'); } }); s.onBack = () => { keep(); ctx.goto('title'); };
    const CW = 88, CH = 47, X0 = -560 + 44, Y0 = -178, voice = ctx.audio.loop('voice', { volume: 0 });
    s.panel(-296, -14, 560, 410, Z.thing + 2, PAPER); for (let c = 0; c < 6; c++) for (let r = 0; r < 8; r++) s.box(X0 + c * CW, Y0 + r * CH, CW - 6, CH - 6, r > 5 ? '#f3e2d8' : r % 2 ? '#eef2ec' : '#e6ece8', Z.thing + 3, 5);
    s.panel(-296, 232, 560, 56, Z.thing + 2, SLATE); s.text(-296, 232, s.say('draw'), s.lang === 'en' ? 24 : 26, INK, Z.thing + 3);
    const keep = (): void => { const i = g.own.findIndex((v) => v.name === o.name); if (i >= 0) g.own.splice(i, 1); g.own.unshift(JSON.parse(JSON.stringify(o)) as Own); g.own.length = Math.min(16, g.own.length); save(ctx); };
    const field = ctx.ui.input({ anchor: 'center', dx: 300, dy: -256, width: 540, height: 62, size: 24, max: 120, color: INK, background: '#fffdf8', placeholder: s.say('enter'), onEnter: (v) => { const q = fromCode(v); if (q) { keep(); draft = q; hear(ctx, 'buy'); ctx.goto('write'); } else { hear(ctx, 'nope'); s.float(300, -200, s.say('wrong'), 28, AMBER); } } });
    const cells = (): void => { low.clear(); const l = o.lines[at]; notesOf(l).reduce((c, v) => { const a = low.add(s.box(X0 + (c + (v.units - 1) / 2) * CW, Y0 + (v.from - 1) * CH, v.units * CW - 14, CH - 14, INKS[KITES[o.kite].id], Z.thing + 4, 14)); a.alpha = 0.92; return c + v.units; }, 0); };
    const draw = (): void => {
      h.clear(); const ok = flyable(o), enough = o.lines.length >= 4;
      h.add(s.sign(-60, 312, `${s.line(NAME_A[o.name >> 4])}${s.lang === 'en' ? ' ' : ''}${s.line(NAME_B[o.name & 15])}`, 44, INK, Z.hud)); h.add(s.button({ x: 230, y: 312, w: 92, h: 60, label: '↻', size: 32, layer: Z.hud, tag: 'name', go: () => { o.name = (o.name + 37) % 256; draw(); } }));
      o.lines.forEach((l, i) => { const x = 62 + (i % 8) * 68, y = 226 - Math.floor(i / 8) * 76, f = h.add(s.panel(x, y, 62, 70, Z.thing + 2, i === at ? { ...PAPER, border: { color: AMBER, width: 4 } } : PAPER)); l.forEach((v, c) => h.add(s.box(x - 22 + c * 8.8, y - 24 + v * 5.6, 8, 5, INKS[KITES[o.kite].id], Z.thing + 3, 2))); s.spot({ x: x, y: y, w: 64, h: 72, layer: Z.thing + 2, tag: 'line', alive: () => f.alive, go: () => { at = i; hear(ctx, 'tap', { volume: 0.5 }); draw(); } }); });
      h.add(s.button({ x: 170, y: 72, w: 266, h: 62, label: s.say('add'), size: 25, off: o.lines.length >= 16, layer: Z.hud, tag: 'add', go: () => { o.lines.splice(at + 1, 0, [...o.lines[at]]); at++; draw(); } })); h.add(s.button({ x: 446, y: 72, w: 266, h: 62, label: s.say('drop'), size: 25, off: o.lines.length < 2, layer: Z.hud, tag: 'drop', go: () => { o.lines.splice(at, 1); at = Math.min(at, o.lines.length - 1); draw(); } }));
      const wheel = (y: number, label: string, value: string, go: (d: number) => void, tag: string): void => { h.add(s.panel(308, y, 540, 62, Z.thing + 2, PAPER)); h.add(s.text(160, y, label, 26, SOFT, Z.thing + 3)); h.add(s.text(394, y, value, 26, INK, Z.thing + 3)); for (const d of [-1, 1]) h.add(s.button({ x: 394 + d * 150, y: y, w: 62, h: 52, label: d < 0 ? '<' : '>', size: 28, layer: Z.hud, tag: tag + (d < 0 ? '-' : '+'), go: () => { go(d); draw(); } })); };
      wheel(-4, s.say('speed'), s.say('fast', SPEEDS[o.speed]), (d) => { o.speed = clamp(o.speed + d, 0, 7); }, 'speed'); wheel(-72, s.say('season'), s.line(SEASON[o.season]), (d) => { o.season = (o.season + d + 4) % 4; }, 'season'); wheel(-140, s.say('kites').split(/と|和| /)[0], s.line(KITE[KITES[o.kite].id].name), (d) => { o.kite = (o.kite + d + 8) % 8; cells(); }, 'kite');
      if (!field.focused) field.value = ok && enough ? toCode(o) : ''; if (!ok || !enough) h.add(s.text(308, -196, s.say(!ok ? 'top' : 'few'), 25, AMBER, Z.thing + 3)); else h.add(s.text(308, -196, `${s.say('send')} · ${s.say('pass')}`, 24, INK, Z.thing + 3));
      h.add(s.button({ x: -430, y: -300, w: 260, h: 88, label: s.say('try'), size: 29, layer: Z.hud, tag: 'try', go: () => { playing = !playing; n = 0; t = 0; at = 0; if (playing) draw(); voice.volume = 0; } })); h.add(s.button({ x: -150, y: -300, w: 260, h: 92, label: s.say('fly'), main: ok && enough, off: !ok || !enough, size: 32, layer: Z.hud, tag: 'fly', go: () => { keep(); ctx.platform.event('write_song', { lines: o.lines.length }); ctx.goto('fly', { own: JSON.parse(JSON.stringify(o)) }); } })); cells();
    };
    s.each((dt) => {
      const p = ctx.input.pointer; if (p.down && !s.deep && Math.abs(p.x + 296) < 280 && p.y > Y0 - 26 && p.y < Y0 + 8 * CH) { const c = clamp(Math.round((p.x - X0) / CW), 0, 5), r = clamp(Math.round((p.y - Y0) / CH) + 1, 1, 8); if (o.lines[at][c] !== r) { o.lines[at][c] = r; voice.rate = rateOf(r); quiet = 0.22; cells(); dirty = true; } }
      if (!p.down && dirty) { dirty = false; draw(); } if (quiet > 0) { quiet -= dt; voice.volume = quiet > 0 ? 0.4 : 0; }
      if (playing) { t += dt; const u = t * SPEEDS[o.speed], q = notesOf(o.lines[n]); if (u < 6) { voice.rate = rateOf(heightAt(q, u)); voice.volume = 0.42 * clamp(((u % 1) / SPEEDS[o.speed]) / 0.04, noteAt(q, u) === noteAt(q, Math.max(0, u - 0.1)) ? 1 : 0.15, 1); if (Math.floor(u) !== beat) { beat = Math.floor(u); hear(ctx, 'pluck', { volume: 0.3, rate: [0.6674, 1, 0.8909, 1][beat & 3] }); } } else { t = 0; beat = -1; n++; if (n >= o.lines.length) { playing = false; voice.volume = 0; } else { at = n; draw(); } } }
    }); let quiet = 0, dirty = false; draw(); s.lead('try');
  });
}

/** From spring to spring: all sixteen lines of pictures, small, side by side. */
export function doneScene(ctx: Ctx): void {
  const s = new Stage(ctx); ctx.platform.mayLeave(true);
  cloth(s, () => {
    outdoors(s, 0); pic(ctx, 'aman-glad0', -486, -112, Z.water, 0.82); hear(ctx, 'end'); const p = new Picture(s, 15, Z.far, 0); p.parts.forEach((_, n) => { void s.wait(0.5 + n * 0.28).then(() => { p.show(n, 1, 1.4); hear(ctx, 'pluck', { volume: 0.4, rate: [0.6674, 0.8409, 1, 1.1225, 1.3348][n % 5] }); }); });
    const t = wrap(s.say('done'), 32, 760); s.panel(60, -250, 840, 40 + t.split('\n').length * 44, Z.hud, PAPER); s.text(60, -250, t, 32, INK, Z.hud + 1); void s.wait(3).then(() => { s.button({ x: 470, y: 306, w: 260, h: 84, label: s.say('write'), main: true, size: 30, layer: Z.hud, tag: 'write', go: () => ctx.goto('write') }); s.button({ x: 210, y: 306, w: 230, h: 84, label: s.say('songs'), size: 27, layer: Z.hud, tag: 'songs', go: () => ctx.goto('songs') }); s.lead('write'); }); s.onBack = () => ctx.goto('songs');
  });
}
