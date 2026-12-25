// Early Is On Time: other songs want you exactly on the beat. Here exactly on the beat is late.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { PICTURES, pic } from './art';
import { INK, PAL } from './look';
import { After, Canopy, End, OwnPage, Pier, Shop, backdrop, type Won } from './pages';
import { River, X, Y, shoreline, type Outcome, type Setup } from './river';
import { BARE, LOST, NIGHTS, ownNight, wages } from './rules';
import { keep, open, type Save } from './save';
import { SOUNDS } from './sounds';
import { Page, dress, langOf, say, type Line } from './ui';
import { T } from './words';

interface Part { update(dt: number): void; kill(): void }
let part: Part | null = null, sheet: Part | null = null, river: River | null = null, k: Save, now = 0, mine = false;
const shut = (): void => { sheet?.kill(); sheet = null; part?.kill(); part = null; river?.kill(); river = null; };
const base = (ctx: Ctx): void => { dress(ctx); k = open(ctx); };
const close = (): void => { sheet?.kill(); sheet = null; };

/** What is new on a night, said at its beginning. */
const HINT: Record<number, Line> = { 1: T.far, 4: T.two, 8: T.driftT, 9: T.wrap, 10: T.fast, 12: T.softT, 14: T.three, 16: T.windT, 23: T.four };
function how(ctx: Ctx, back: () => void): Page {
  const p = new Page(ctx, 220), lang = langOf(ctx), d = ctx.input.device; p.shade(0.6); p.panel(0, 0, 1180, 690, 'card'); p.text(0, 300, say(T.how, lang), 44, PAL.gold, { font: 'title' }); let y = 254; ([[T.h1, 'icon.sound'], [T.h2, 'lamp.on'], [T.h3, 'icon.boat'], [T.h4, 'icon.foot']] as [Line, string][]).forEach(([l, im]) => { const a = p.text(56, 0, say(l, lang), 27, INK, { align: 'left', wrap: 960 }), h = Math.max(88, a.height + 14); a.x = -440 + (a.width * a.scaleX) / 2; a.y = y - h / 2; p.image(-510, a.y, pic(ctx, im), im === 'lamp.on' ? 1.5 : 1.1); y -= h + 8; });
  p.text(0, -206, say(d === 'touch' ? T.kT : d === 'pad' ? T.kP : T.kK, lang), 26, PAL.sky, { wrap: 1060 }); p.button(0, -296, 300, 76, say(T.back, lang), back, 'main', 32); p.back = back; if (d !== 'touch') p.point(); return p;
}
/** Eight taps with the foot, for devices that show or sound late. */
class Lag implements Part {
  private p: Page; private t = -1.2; private man: Actor; private lamps: Actor[] = []; private off: number[] = []; private last = -1; private end = 0; private num: Actor | null = null;
  constructor(readonly ctx: Ctx, readonly back: () => void) { const p = this.p = new Page(ctx, 220), lang = langOf(ctx); p.shade(0.7); p.panel(0, 0, 900, 560, 'card'); p.text(0, 210, say(T.lagT, lang), 30, INK, { wrap: 800 }); this.man = p.image(0, 20, pic(ctx, 'dance.0.0'), 2.3); for (let i = 0; i < 8; i++) this.lamps.push(p.image(-196 + i * 56, -150, pic(ctx, 'lamp.off'), 1.4)); p.button(0, -228, 260, 70, say(T.back, lang), back, 'side', 28); p.back = back; p.easy = false; }
  update(dt: number): void {
    const { ctx } = this, B = 0.6; this.t += dt; if (this.end) { this.end -= dt; if (this.end <= 0) this.back(); return; } const n = Math.floor(this.t / B), part = this.t / B - n; if (n !== this.last) { this.last = n; if (n >= 0) ctx.audio.play('step', { volume: 0.7 }); } this.man.setImage(pic(ctx, `dance.0.${part < 0.3 ? 3 : part > 0.5 ? (n % 2 ? 1 : 2) : 0}`));
    const hit = ctx.input.pointer.pressed && ctx.input.pointer.y > -190 ? ctx.input.age() : ctx.input.pressed('hard') ? ctx.input.age('hard') : -1; if (hit >= 0 && this.t > 0.3) { const t = this.t - hit, o = t - Math.round(t / B) * B; this.off.push(o); this.lamps[this.off.length - 1]?.setImage(pic(ctx, 'lamp.on')); ctx.audio.play('drum.soft', { volume: 0.4 }); if (this.off.length >= 8) { const s = [...this.off].sort((a, b) => a - b), m = (s[3] + s[4]) / 2; k.lag = Math.round(Math.max(0, Math.min(0.25, m)) * 1000) / 1000; keep(ctx, k); this.num?.kill(); this.num = this.p.text(0, 130, say(T.lagOk, langOf(ctx), Math.round(k.lag * 1000)), 34, PAL.good); this.end = 1.6; ctx.audio.play('light', { volume: 0.5 }); return; } } this.p.update(dt);
  }
  kill(): void { this.p.kill(); }
}
function pause(ctx: Ctx, at = 0): void {
  const lang = langOf(ctx), p = new Page(ctx, 200), go = (): void => { close(); ctx.platform.mayLeave(false); if (river) river.o.lag = k.lag; }; sheet = p; ctx.platform.mayLeave(true); p.shade(0.75); p.panel(0, 0, 820, 680, 'card'); p.text(0, 290, say(T.paused, lang), 38, PAL.gold, { font: 'title', room: 740 }); p.button(0, 206, 560, 86, say(T.resume, lang), go, 'main', 36); p.button(0, 112, 560, 74, say(T.how, lang), () => { close(); sheet = how(ctx, () => { close(); pause(ctx, 1); }); }, 'side', 28);
  p.button(0, 28, 700, 74, say(T.lag, lang), () => { close(); sheet = new Lag(ctx, () => { close(); pause(ctx, 2); }); }, 'side', 26); ([['rings', T.early2], ['words', T.names]] as ['rings' | 'words', Line][]).forEach(([key, l], i) => p.button(0, -56 - i * 84, 700, 74, `${say(l, lang)}　${say(k[key] ? T.on : T.off, lang)}`, () => { k[key] = !k[key]; keep(ctx, k); if (river) river.o[key] = k[key]; close(); pause(ctx, 3 + i); }, k[key] ? 'on' : 'side', 26)); p.button(0, -248, 560, 74, say(T.quit, lang), () => { ctx.goto(mine ? 'own' : 'pier'); }, 'side', 28); p.first(at); p.back = go; if (ctx.input.device !== 'touch') p.point();
}
const start = (ctx: Ctx, n: number): void => { now = n; mine = false; ctx.platform.event('level_start', { level: n + 1 }); ctx.goto('river'); };
function settle(ctx: Ctx, r: Outcome): Won {
  if (mine) { if (r.won && (!k.ownBest || r.rounds < k.ownBest.r)) k.ownBest = { x: r.at[0], y: r.at[1], r: r.rounds }; keep(ctx, k); return { n: 0, won: r.won, rounds: r.rounds, coins: 0, ribbon: false, own: true, first: false }; }
  const n = now, first = r.won && n >= k.done, coins = r.won ? (first ? wages(r.rounds) : 4) : LOST, ribbon = r.won && r.rounds <= 4 && !k.ribbons.includes(n); k.coins += coins; k.nights++; if (r.won) { k.done = Math.max(k.done, n + 1); if (!k.best[n] || r.rounds < k.best[n]!) k.best[n] = r.rounds; } if (ribbon) k.ribbons.push(n); keep(ctx, k); ctx.platform.event(r.won ? 'level_end' : 'game_over', { level: n + 1, rounds: r.rounds }); return { n, won: r.won, rounds: r.rounds, coins, ribbon, own: false, first };
}

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: PICTURES, sounds: SOUNDS, fonts: { title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text.ttf' }, num: { ja: 'fonts/text.ttf', zh: 'fonts/text.ttf', en: 'fonts/text.ttf' } } },
  // In this order a gamepad has the buttons on A, X, B, Y, RB, LB.
  actions: { move: { kind: 'stick', label: 'Row', keys: 'wasd' }, look: { kind: 'stick', label: 'Row', keys: 'arrows' }, hard: { kind: 'button', label: 'Drum', keys: ['Space'] }, soft: { kind: 'button', label: 'Soft', keys: ['KeyJ'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] }, ok: { kind: 'button', label: 'OK', keys: ['Enter', 'NumpadEnter'] }, next: { kind: 'button', label: '>', keys: ['KeyE'] }, last: { kind: 'button', label: '<', keys: ['KeyQ'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] }, ...Object.fromEntries([1, 2, 3, 4].map((n) => ['b' + n, { kind: 'button' as const, label: String(n), keys: [`Digit${n}`, `Numpad${n}`] }])) },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) {
        base(ctx); ctx.audio.loop('water', { volume: 0.4 }); shoreline(ctx, 3, []); const lang = langOf(ctx), W = ctx.screen.full.width / 2; const p = new Page(ctx, 60).awake(); const set = (n: string, x: number, y: number, s: number, l = 0): Actor => p.image(x, y, pic(ctx, n), s, l - 40);
        const rings = [0, 1, 2, 3].map(() => set('ring.2', 330, -64, 0.1)); const men = [-1, 0, 1].map((i) => set(`dance.${i + 1}.0`, 330 + i * 62, 246, 1.35, 1)); set('boat', 330, -66, 1.5, 2); const ling = set('ling.0', 348, -16, 1.38, 2.2); set('canopy', 276, -40, 1.5, 2.4); if (k.paint >= 0) set(`paint.${k.paint}`, 276, -43, 1.08, 2.6); set('drum', 393, -40, 1.5, 2.5); set('wu.0', 213, -22, 1.29, 1.8);
        p.text(-210, 176, say(T.title, lang), lang === 0 ? 92 : lang === 1 ? 118 : 116, PAL.cream, { font: 'title', room: 720, outline: { color: '#101d3e', width: 12 } }); p.panel(-210, 72, lang === 0 ? 660 : 620, 56, 'note', 1); p.text(-210, 72, say(T.under, lang), 27, INK, { room: 600 });
        p.button(-210, -80, 440, 116, say(k.begun ? T.resume : T.start, lang), () => { if (!k.begun) { k.begun = true; keep(ctx, k); start(ctx, 0); } else ctx.goto('pier'); }, 'main', 46); p.button(-210, -196, 300, 80, say(T.how, lang), () => { sheet = how(ctx, close); }, 'side', 28); if (ctx.input.device !== 'touch') p.point(); let t = 0, last = -1; void W;
        part = { update: (dt) => { p.update(dt); t += dt; const n = Math.floor(t / 0.8), f = t / 0.8 - n; rings.forEach((a, i) => { const e = ((t / 0.8 + i) % 4) * 0.8, r = e * 300; a.scaleX = a.scaleY = Math.max(0.01, r / 400); a.alpha = Math.max(0, 0.9 - e * 0.3); }); if (n !== last) { last = n; men.forEach((a, i) => a.setImage(pic(ctx, `dance.${i}.3`))); ling.setImage(pic(ctx, `ling.${1 + (n % 2)}`)); } if (f > 0.4) { men.forEach((a, i) => a.setImage(pic(ctx, `dance.${i}.${n % 2 ? 1 : 2}`))); ling.setImage(pic(ctx, 'ling.0')); } }, kill: () => p.kill() };
      },
      update(_ctx, dt) { if (sheet) sheet.update(dt); else part?.update(dt); }, leave: shut,
    },
    pier: { controls: 'none', enter(ctx) { base(ctx); backdrop(ctx); ctx.audio.loop('water', { volume: 0.25 }); part = new Pier(ctx, k, { go: (n) => start(ctx, n), page: (n) => ctx.goto(n), title: () => ctx.goto('title') }); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
    river: {
      controls: 'none',
      enter(ctx) { base(ctx); const night = mine ? ownNight(k.own) : NIGHTS[now], o: Setup = { night, no: mine ? 5 : now, kit: mine ? { ...BARE, float: k.kit.float } : k.kit, paint: k.paint, ribbons: k.ribbons.length, first: !mine && now === 0 && !k.best[0], hint: mine ? (k.friend ? T.friendAt : null) : !k.best[now] ? (HINT[now] ?? null) : null, rings: k.rings, words: k.words, lag: k.lag, friend: mine && k.friend ? { x: k.friend.x, y: k.friend.y } : null }; river = new River(ctx, o, { pause: () => { if (!sheet) pause(ctx); }, done: (r) => ctx.goto('after', settle(ctx, r)) }); },
      update(ctx, dt) { if (sheet) { sheet.update(dt); return; } river?.update(dt); void ctx; }, leave: shut,
    },
    after: { controls: 'none', enter(ctx, data) { base(ctx); backdrop(ctx); const w = data as Won, end = w.first && w.n === 23 && !k.ended; ctx.audio.play(w.won ? 'bell' : 'page', { volume: 0.4 }); if (end) { k.ended = true; keep(ctx, k); } part = new After(ctx, k, w, () => { void ctx.platform.ads.break().then(() => ctx.goto(end ? 'end' : w.own ? 'own' : 'pier')); }, () => { if (!w.own) { now = w.n; ctx.platform.event('level_start', { level: w.n + 1 }); } ctx.goto(end ? 'end' : 'river'); }); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
    shop: { controls: 'none', enter(ctx) { base(ctx); backdrop(ctx); part = new Shop(ctx, k, () => ctx.goto('pier')); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
    paint: { controls: 'none', enter(ctx) { base(ctx); backdrop(ctx); part = new Canopy(ctx, k, () => ctx.goto('pier')); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
    own: { controls: 'none', enter(ctx) { base(ctx); backdrop(ctx); part = new OwnPage(ctx, k, () => { mine = true; ctx.goto('river'); }, () => ctx.goto('pier')); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
    end: { controls: 'none', enter(ctx) { base(ctx); const a = ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'river'), layer: 0 }); a.scaleX = Math.max(1, ctx.screen.full.width / 1700); const b = ctx.world.spawn({ x: 0, y: 297, image: pic(ctx, 'land.n'), layer: 1 }); b.scaleX = a.scaleX; const c = ctx.world.spawn({ x: 0, y: -297, image: pic(ctx, 'land.s'), layer: 1 }); c.scaleX = a.scaleX; ctx.platform.event('game_over', { ended: 1 }); part = new End(ctx, k, () => ctx.goto('pier')); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
  },
});
void X; void Y;
