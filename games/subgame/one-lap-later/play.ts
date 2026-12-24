// A planet in play: takes fingers, keys and pad, moves rules.ts on, tells what happened, and says the few words that are needed.
import type { Actor, Ctx } from '../../../engine/api/core';
import { fx } from '../../../engine/api/fx';
import { PAL, PICTURES, POSES, ready, SMALL } from './art';
import { clamp, coatsOf, EDGE, inUse, keep, L, load, Menu, pic, rise, text } from './kit';
import { PLANETS } from './planets';
import * as R from './rules';
import { BeanView, BugView, Globe, HIGH, LOW } from './scene';
import { hear } from './sounds';
import { fill, KINDS, STARS, TEXT, type Words, XIAOMAN_SAYS } from './words';

export interface PlayData { no: number; endless?: boolean }
export interface Ended { no: number; endless: boolean; won: boolean; badges: [boolean, boolean, boolean]; cores: number; longest: number; reds: number; time: number; laps: number; hearts: number }
const HOT = ['#ffffff', '#ffd23f', '#ff4a35'], PADS = -508;
const BITS: Record<R.Kind, string[]> = {
  fuzz: ['#9a62b8', '#b883d2', '#fff1d6'], shield: ['#e58aa2', '#4f7f8c', '#ffc94d'], flea: ['#63b36a', '#2c5b40'], drill: ['#c98a3e', '#c9d0dc'], lamp: ['#ffb347', '#ffe9a6', '#bcd9f4'], clump: ['#9a62b8', '#7d4f9c'],
  sucker: ['#3f97a8', '#a5dbd8'], gnaw: ['#e2694f', '#7a3a3a', '#ffb0b8'], mirror: ['#6a6fb0', '#d9f2ff', '#c9973a'], moth: ['#b7a7ee', '#8a7bc8', '#fff0b8'],
};
interface Pad { name: string; x: number; back: Actor; key: Actor; down: boolean; was: boolean }

export function enterPlay(ctx: Ctx, raw?: unknown): void {
  const data = (raw as PlayData | undefined) ?? { no: 0 }, endless = !!data.endless, no = endless ? Math.floor(Math.random() * 12) : data.no, lang = L(ctx), saved = load(ctx), seen = new Set(saved.seen), coat = Math.min(saved.coat, coatsOf(saved) - 1);
  const w = endless ? R.openEndless(inUse(saved), Math.floor(Math.random() * 1e6)) : R.openPlanet(no, inUse(saved), Math.floor(Math.random() * 900)), lesson = no === 0 && !endless && !seen.has('lesson');
  ready(ctx, SMALL); ready(ctx, POSES.map((p) => `xiaoman${coat}_${p}`)); pic(ctx, `sky${endless ? 1 : Math.floor(no / 4)}`, 0, 0, 0);
  ctx.audio.music('song', { volume: 0.34, fade: 0.8 }); ctx.platform.event(endless ? 'start_endless' : 'level_start', { level: no + 1 }); ctx.platform.mayLeave(false);
  const globe = new Globe(ctx, no), sparks = fx(ctx, { layer: 30, limit: 420 }); globe.peel(w.peel);
  let clock = 0;

  // ───────── Head-up signs ─────────
  pic(ctx, 'plate', -172, 592, 40, { width: 330, height: 108 });
  const hearts = Array.from({ length: 4 }, (_, i) => pic(ctx, 'heart', -302 + i * 46, 616, 41)), rinds = w.peel.map((_, i) => pic(ctx, 'rind', -302 + i * 42, 568, 41));
  const dots = endless ? [] : Array.from({ length: 5 }, (_, i) => pic(ctx, 'tail1', 48 + i * 38, 598, 41, { width: 22, height: 22 })), laps = endless ? text(ctx, 128, 598, '0', 46, 41, { font: 'num', outline: EDGE }) : null;
  pic(ctx, 'plate_s', 306, 594, 40, { width: 88, height: 84 }); pic(ctx, 'pause', 306, 597, 41, { width: 46, height: 46 });
  const barBack = pic(ctx, 'plate', 0, -258, 40, { width: 420, height: 52 }), bar = ctx.world.spawn({ x: 0, y: -256, layer: 41, shape: { kind: 'rect', width: 380, height: 18, color: PAL.gold, radius: 9 } }); barBack.visible = bar.visible = false;

  // ───────── Buttons for the thumbs ─────────
  const spots: [string, number, string][] = [['left', -276, ''], ['right', -122, ''], ['jump', 122, 'Space'], ['fire', 276, 'J']];
  const pads: Pad[] = spots.map(([name, x, k]) => ({ name, x, back: pic(ctx, `pad_${name}`, x, PADS, 42), key: text(ctx, x, PADS - 92, k, 24, 43, { font: 'num', outline: EDGE }), down: false, was: false }));
  const stock = Array.from({ length: w.limit }, (_, i) => pic(ctx, 'bean1', 276 + (i - (w.limit - 1) / 2) * Math.min(26, 124 / w.limit), PADS + 92, 43, { width: 40, height: 40 })), inHand = [0, 1].map(() => pic(ctx, 'bean2', 0, 0, 17, { width: 46, height: 46 }));

  // ───────── The player ─────────
  const size = { width: PICTURES.xiaoman0_stand.w * 0.86, height: PICTURES.xiaoman0_stand.h * 0.86 }, girl = pic(ctx, `xiaoman${coat}_stand`, 0, 0, 16, size), shade = pic(ctx, 'shadow', 0, 0, 8, { width: 74, height: 18 }), arrow = pic(ctx, 'up', 0, 0, 28, { width: 58, height: 58 }), hand = pic(ctx, 'hand', 0, 0, 60);
  arrow.visible = hand.visible = false; for (const h of inHand) h.visible = false;
  let face: number = w.dir, walked = 0, pose = '', squash = 0, glad = 0, fell = 0;

  // ───────── Words ─────────
  let hint: Actor[] = [], hintIs = '', hintLeft = 0, banner: Actor[] = [];
  const show = (words: string, seconds = 0): void => {
    hintLeft = seconds; if (words === hintIs) return; hintIs = words; for (const a of hint) a.kill(); hint = []; if (!words) return;
    const long = words.length * (lang === 'en' ? 15.5 : 31), two = long > 590;
    hint = [pic(ctx, two ? 'plate_t' : 'plate_l', 0, -346, 46, two ? undefined : { width: clamp(long + 90, 260, 660), height: 72 }), text(ctx, 0, -343, words, 31, 47, two ? { width: 600 } : {})];
    for (const a of hint) { a.scaleX = a.scaleY = 0.8; void a.tween({ scaleX: 1, scaleY: 1 }, 0.2, 'back'); }
  };
  const saw = (id: string): void => { if (seen.has(id)) return; seen.add(id); const s = load(ctx); s.seen = [...seen]; keep(ctx, s); };
  const shout = (words: string, small = ''): void => {
    for (const a of banner) a.kill(); const edge = { color: '#1b1f3f', width: 9 }, l = [text(ctx, 0, 500, words, words.length > 9 ? 46 : 60, 48, { font: 'sign', outline: edge })]; if (small) l.push(text(ctx, 0, 442, small, 30, 48, { outline: EDGE })); banner = l;
    for (const a of l) { const y = a.y; a.alpha = 0; a.y -= 20; void a.tween({ alpha: 1, y }, 0.25, 'out'); }
    ctx.time.after(2.1, () => { for (const a of l) if (a.alive) void a.tween({ alpha: 0 }, 0.4).then(() => a.kill()); });
  };
  shout(endless ? TEXT.endless[lang] : STARS[no][lang], endless ? '' : fill(TEXT.star, lang, no + 1));

  // ───────── What the player does ─────────
  let stopped = false, ending = -1, held = 0, heldDir = 0, fireHeld = 0, jumpSoon = 0, fireSoon = 0, step = lesson ? 1 : 9, slow = 0, warned = seen.has('jump3') ? 3 : 0, arrowFor = 0, up = false;
  const steer = (dt: number): R.Dir | 0 => {
    const input = ctx.input, s = input.stick('move'); let dir = s.x > 0.4 ? 1 : s.x < -0.4 ? -1 : 0, jump = input.pressed('jump') || (s.y > 0.7 && !up), fire = input.pressed('fire'), firing = input.down('fire'); up = s.y > 0.7;
    for (const p of pads) { p.was = p.down; p.down = false; }
    for (const f of input.pointers) {
      if (f.pressed && Math.hypot(f.x - 306, f.y - 594) < 60) { halt(); return 0; }
      if (!f.down) continue;
      // The thumb is on the button whose middle is nearest; the whole lower part of the screen belongs to them.
      if (f.y < PADS + 120) { const p = pads.reduce((a, b) => (Math.abs(b.x - f.x) < Math.abs(a.x - f.x) ? b : a)); if (Math.abs(p.x - f.x) < 95) p.down = true; }
      else if (input.device === 'keys') { if (f.pressed) fire = true; firing = true; }
    }
    for (const p of pads) if (p.down) { if (p.name === 'left') dir = -1; if (p.name === 'right') dir = 1; if (p.name === 'jump' && !p.was) jump = true; if (p.name === 'fire') { firing = true; if (!p.was) fire = true; } }
    const lit = [dir < 0, dir > 0, input.down('jump') || pads[2].down, firing]; pads.forEach((p, i) => p.back.setImage(`pad_${p.name}${lit[i] ? '_on' : ''}`));
    // A tap only turns; walking starts after a moment, at once when she already looks that way.
    if (dir !== heldDir) { held = dir && w.dir === dir ? 1 : 0; heldDir = dir; if (dir) R.turn(w, dir as R.Dir); } else held += dt;
    jumpSoon = jump ? 0.14 : jumpSoon - dt; if (jumpSoon > 0 && R.jump(w)) jumpSoon = 0;
    fireHeld = firing ? fireHeld + dt : 0; fireSoon = fire ? 0.3 : fireSoon - dt;
    if (fire && R.catchable(w)) { R.fire(w); fireSoon = 0; }
    else if (fireSoon > 0 && w.wait <= 0 && !R.catchable(w)) { R.fire(w); fireSoon = 0; }
    else if (firing && fireHeld > 0.4 && w.wait <= 0 && !R.catchable(w) && R.inAir(w) < w.limit) R.fire(w, true);
    return dir && held > 0.12 ? (dir as R.Dir) : 0;
  };

  // ───────── What happened ─────────
  const views = new Map<number, BugView>(), beans = new Map<number, BeanView>();
  const at = (a: number, h: number): [number, number] => [globe.x(a, h), globe.y(a, h)], laneH = (l: R.Lane): number => (l ? HIGH : LOW + 8);
  const points = (a: number, h: number, words: string, s: number, color: string): void => { const t = text(ctx, ...at(a, h), words, s, 34, { font: 'num', color, outline: { color: '#1b1f3f', width: 6 } }), y = t.y; t.scaleX = t.scaleY = 0.4; void t.tween({ scaleX: 1, scaleY: 1, y: y + 34 }, 0.22, 'back').then(() => t.tween({ alpha: 0, y: y + 58 }, 0.4)).then(() => t.kill()); };
  const scraps = (a: number, h: number, colors: string[], n: number): void => { sparks.burst([{ look: 'paper', count: n, life: [0.5, 1], speed: [90, 330], size: [22, 12], color: colors, pickColor: true, spin: [120, 500], gravity: 260, alpha: [1, 1, 0] }], ...at(a, h)); };
  const tell = (e: R.Happening): void => {
    switch (e.what) {
      case 'shot': hear(ctx, 'shoot', 0.7); squash = 0.12; sparks.burst([{ look: 'soft', count: 3, life: 0.16, speed: 40, size: [30, 6], color: '#ffffff' }], ...at(e.a + e.dir * 13, e.lane ? HIGH : LOW + 10)); if (step === 1) { step = 2; show(''); } break;
      case 'jump': hear(ctx, 'jump', 0.5); if (arrowFor > 0) { arrowFor = 0; show(''); slow = 0; } break;
      case 'dry': hear(ctx, 'nope', 0.35); break;
      case 'hot': hear(ctx, e.heat > 2 ? 'red' : 'hot', 0.32); sparks.burst([{ look: 'ring', count: 1, life: 0.3, size: [20, 80], color: HOT[e.heat - 1], alpha: [0.8, 0] }], ...at(e.a, laneH(e.lane))); break;
      case 'split': hear(ctx, 'split', 0.4); sparks.burst('magic', ...at(e.a, 60), { scale: 0.5 }); break;
      case 'hit': hear(ctx, 'hit', 0.5 + e.damage * 0.12, 0.95 + e.heat * 0.07); points(e.a, (views.get(e.bug)?.middle ?? 40) + 40, String(e.damage), 28 + e.heat * 9, HOT[e.heat - 1]); sparks.burst('hit', ...at(e.a, laneH(e.lane)), { scale: 0.4 + e.heat * 0.2, color: HOT[e.heat - 1] }); break;
      case 'dead': { const big = R.isBoss(e.kind), h = views.get(e.bug)?.middle ?? 30; scraps(e.a, h, BITS[e.kind], big ? 44 : 13); hear(ctx, big ? 'bigdead' : 'pop', big ? 1 : 0.8); if (big) { sparks.burst('explosion', ...at(e.a, h), { scale: 1.3 }); slow = 0.7; } if (e.heat === 3) glad = 0.5; break; }
      case 'clang': hear(ctx, 'clang', 0.55); sparks.burst('sparks', ...at(e.a, 40), { scale: 0.7 }); break;
      case 'gulp': hear(ctx, 'gulp', 0.7); break;
      case 'crack': hear(ctx, 'crack'); scraps(e.a, 60, ['#d9f2ff', '#ffffff', '#c9973a'], 26); slow = 0.35; break;
      case 'plop': hear(ctx, 'plop', 0.25); sparks.burst('dust', ...at(e.a, 6), { scale: 0.4 }); break;
      case 'catch': hear(ctx, 'catch'); glad = 0.3; sparks.burst('pickup', ...at(w.a, 50), { scale: 0.7 }); break;
      case 'land': { hear(ctx, 'thump', 0.45); sparks.burst('dust', ...at(e.a, 4), { scale: 0.8 }); const n = KINDS[e.kind]; if (!seen.has('kind_' + e.kind) && step === 9) { saw('kind_' + e.kind); show(`${n.name[lang]}${lang === 'en' ? ': ' : '：'}${n.tip[lang]}`, 5.5); } if (R.isBoss(e.kind)) { shout(n.name[lang]); barBack.visible = bar.visible = true; } break; }
      case 'fall': if (R.isBoss(e.kind)) ctx.audio.music('boss', { volume: 0.36, fade: 0.6 }); break;
      case 'ouch': hear(ctx, 'ouch'); fell = 0.7; sparks.burst('hit', ...at(w.a, 50), { color: PAL.red, scale: 0.9 }); slow = 0.25; if (e.own && !seen.has('own')) { saw('own'); show(XIAOMAN_SAYS[0][lang], 3); } break;
      case 'eaten': hear(ctx, 'eaten', 0.9); globe.peel(w.peel); scraps(((e.piece + 0.5) * 360) / w.peel.length, -20, ['#f0803a', '#ffb765', '#fff1d6'], 18); break;
      case 'heal': if (e.heart || e.peel) hear(ctx, 'heal', 0.7); globe.peel(w.peel); if (e.heart) sparks.burst('pickup', hearts[clamp(w.hearts - 1, 0, 3)].x, 616); break;
      case 'wave': hear(ctx, 'wave', 0.4); if (e.n === 4 && !endless && !PLANETS[no].boss) ctx.audio.music('boss', { volume: 0.34, fade: 1 }); if (e.n === 3 && step === 9) show(XIAOMAN_SAYS[1 + (no % 2)][lang], 2.6); break;
      case 'change': hear(ctx, 'change', 0.6); shout([TEXT.calm, TEXT.back2, TEXT.small, TEXT.swap][e.rule + 1][lang]); globe.want = e.rule === 1 ? 172 : 205; break;
      case 'won': case 'lost': {
        ending = 0; show(''); arrowFor = 0; hand.visible = false; ctx.audio.music(null, { fade: 0.6 }); hear(ctx, e.what === 'won' ? 'win' : 'lose'); shout(TEXT[e.what === 'won' ? 'won' : w.hearts <= 0 ? 'faint' : 'lost'][lang]);
        if (e.what === 'won') for (let i = 0; i < 4; i++) ctx.time.after(0.2 + i * 0.35, () => sparks.burst('confetti', -240 + i * 160, 260)); break;
      }
      default:
    }
  };

  // ───────── Pause ─────────
  let menu: Menu | null = null, sheet: Actor[] = [];
  const close = (): void => { menu?.remove(); menu = null; for (const a of sheet) a.kill(); sheet = []; stopped = false; ctx.platform.mayLeave(false); };
  function halt(): void {
    if (stopped || ending >= 0) return; stopped = true; hear(ctx, 'tap'); ctx.platform.mayLeave(true); ready(ctx, ['sheet']);
    const veil = ctx.world.spawn({ x: 0, y: 0, layer: 70, shape: { kind: 'rect', width: 1000, height: 1500, color: '#0d1130' } }); veil.alpha = 0.6;
    sheet = [veil, pic(ctx, `xiaoman${coat}_glad`, 0, 356, 70.5, { width: 150, height: 160 }), pic(ctx, 'sheet', 0, 20, 71, { width: 540, height: 580 }), text(ctx, 0, 212, TEXT.pause[lang], 54, 72, { font: 'sign', color: '#33284a' })];
    const acts: [Words, () => void][] = [[TEXT.resume, close], [TEXT.retry, () => ctx.goto('play', data)], [TEXT.leave, () => ctx.goto(endless ? 'title' : 'map', { at: no })]];
    menu = new Menu(ctx, acts.map(([words, act], i) => ({ x: 0, y: 100 - i * 116, w: 380, h: 104, size: 32, label: words[lang], image: i ? 'btn_side' : 'btn_main', pick: act })), 0, close, 73);
  }
  const leave = (): void => {
    const won = w.over === 'won', cores = endless ? Math.round(w.laps * 1.5) : Math.round(R.prize(no) * (won ? 1 : 0.5 * R.progress(w)));
    ctx.goto('result', { no, endless, won, badges: R.badgesOf(w), cores, longest: w.longest, reds: w.reds, time: w.t, laps: w.laps, hearts: w.hearts } satisfies Ended);
  };

  /** Until the first shot no bug comes nearer than arm's length: the lesson can take as long as she needs. */
  const waits = (): boolean => step === 1 && w.bugs.some((b) => b.falling <= 0 && Math.abs(R.gap(w.a, b.a)) < 34);
  /** The first minute: shoot what is in front, turn to what is behind, jump over what comes back. */
  const teach = (dt: number): void => {
    let over: Pad | null = null; const down = w.bugs.filter((b) => b.falling <= 0), b = down[0], d = b ? R.gap(w.a, b.a) : 0;
    if (step === 1 && b) { const right = Math.sign(d) === w.dir; show(TEXT[right ? 'fireHint' : 'turnHint'][lang]); over = right ? pads[3] : pads[d < 0 ? 0 : 1]; }
    if (step === 2) { if (w.wave >= 1) { step = 9; show(''); saw('lesson'); } else if (b && down.length === 1 && Math.sign(d) !== w.dir && Math.abs(d) < 150) { show(TEXT.turnHint[lang]); over = pads[d < 0 ? 0 : 1]; } else if (hintIs === TEXT.turnHint[lang]) show(''); }
    hand.visible = !!over && ctx.input.device !== 'pad';
    if (over) { const k = clock % 1.3, u = k < 0.4 ? 1 - k / 0.4 : k < 0.7 ? 0 : Math.min(1, (k - 0.7) / 0.4); hand.x = over.x + 26 + u * 18; hand.y = PADS - 46 - u * 30; hand.scaleX = hand.scaleY = u === 0 ? 0.9 : 1; }
    // The first three times a bean comes back she is told, and time holds its breath.
    if (arrowFor > 0) { arrowFor -= dt; if (arrowFor <= 0) show(''); return; }
    if (warned >= 3 || w.air >= 0) return;
    if (w.beans.some((o) => !o.gone && o.lane === 0 && o.flown > 200 && R.arrives(w, o) < 0.5 && R.arrives(w, o) > 0.1)) { warned++; arrowFor = 1.2; slow = warned === 1 ? 1.2 : 0.6; show(TEXT.jumpHint[lang]); hear(ctx, 'near', 0.6); if (warned === 3) saw('jump3'); }
  };

  // ───────── Every frame ─────────
  const person = (dt: number, moved: number, walking: boolean): void => {
    walked += moved; squash = Math.max(0, squash - dt); glad = Math.max(0, glad - dt); fell = Math.max(0, fell - dt); const h = R.height(w), won = w.over === 'won', lost = w.over === 'lost';
    const p = won ? 'glad' : fell > 0 || lost ? 'hurt' : h > 0 ? 'jump' : walking ? `walk${Math.floor(walked / 5) % 2}` : glad > 0 ? 'glad' : 'stand'; if (p !== pose) { pose = p; girl.setImage(`xiaoman${coat}_${p}`); }
    face += (w.dir - face) * Math.min(1, dt * 26); const hop = won ? Math.abs(Math.sin(clock * 6)) * 0.3 : 0, breathe = Math.sin(clock * 3) * 0.012, s = squash ? 1 : 0;
    globe.set(girl, w.a, size.height / 2 - 3 + (h + hop) * 104, lost ? 70 * w.dir : 0); girl.scaleX = (Math.abs(face) < 0.12 ? 0.12 : face) * (1 + s * 0.08 - breathe); girl.scaleY = 1 - s * 0.05 + breathe + (h > 0 ? 0.04 : 0); girl.alpha = w.safe > 0 && fell <= 0 && !w.over ? 0.62 : 1;
    globe.set(shade, w.a, 2); shade.scaleX = 1 - h * 0.35; shade.alpha = 1 - h * 0.4;
    arrow.visible = arrowFor > 0; if (arrow.visible) globe.set(arrow, w.a, 152 + Math.sin(clock * 9) * 8);
    inHand.forEach((b, i) => { b.visible = i < w.hand.length; if (b.visible) { b.setImage(`bean${w.hand[i]}`); globe.set(b, w.a - w.dir * (9 + i * 9), 88 + h * 104); } });
  };
  const furnish = (): void => {
    let left = w.peel.filter(Boolean).length; const free = w.limit - R.inAir(w), boss = w.bugs.find((b) => R.isBoss(b.kind)), keys = ctx.input.device === 'keys';
    hearts.forEach((a, i) => a.setImage(i < w.hearts ? 'heart' : 'heart_off')); rinds.forEach((a) => a.setImage(left-- > 0 ? 'rind' : 'rind_off'));
    dots.forEach((d, i) => { d.setImage(i < w.wave ? 'tail2' : 'tail1'); d.alpha = i <= w.wave ? 1 : 0.35; d.scaleX = d.scaleY = i === w.wave ? 1.4 : 1; }); laps?.setText(String(Math.floor(w.laps)));
    stock.forEach((s, i) => { s.alpha = i < free ? 1 : 0.2; }); for (const p of pads) p.key.visible = keys;
    if (boss) { const k = clamp(boss.hp / boss.max, 0.01, 1); bar.scaleX = k; bar.x = -190 * (1 - k); } else barBack.visible = bar.visible = false;
  };
  ctx.world.spawn({
    x: 0, y: 0,
    update(_self: Actor, dt: number) {
      if (menu) { menu.step(dt); return; }
      clock += dt; if (ctx.input.pressed('pause')) { halt(); return; }
      const walk = ending < 0 ? steer(dt) : 0; if (stopped) return;
      slow = Math.max(0, slow - dt); const was = w.a, pace = Math.min(dt, 0.05) * (slow > 0 ? 0.35 : waits() ? 0 : 1);
      if (ending < 0) { teach(dt); R.step(w, pace, walk); }
      globe.follow(w.a, dt);
      for (const b of w.bugs) if (!views.has(b.id)) views.set(b.id, new BugView(ctx, b));
      for (const b of w.beans) if (!beans.has(b.id)) beans.set(b.id, new BeanView(ctx, b));
      for (const e of w.events.splice(0)) tell(e);
      const here = new Set(w.bugs.map((b) => b.id)), fly = new Set(w.beans.map((b) => b.id));
      for (const [id, v] of views) if (here.has(id)) v.draw(globe, w, pace); else { v.kill(); views.delete(id); }
      for (const [id, v] of beans) if (fly.has(id)) v.draw(globe, w, pace); else { v.kill(); beans.delete(id); }
      person(dt, Math.abs(R.gap(was, w.a)), walk !== 0); furnish();
      if (hintLeft > 0 && (hintLeft -= dt) <= 0) show('');
      if (ending >= 0 && (ending += dt) > 2.4) { ending = -1e9; stopped = true; leave(); }
    },
  });
  rise(ctx);
}
