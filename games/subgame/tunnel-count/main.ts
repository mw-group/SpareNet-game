// Count Me Through: tap the song's beat, and go on when a tunnel takes the song away.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { PAL, PICTURES, pic, wearNo } from './art';
import { Rails } from './clock';
import { after, ending, how, map, nextStop, room, week, weekly, type After, type Go } from './pages';
import { Ride, type Job } from './play';
import { BPM, GATE, MOST_OIL, STRETCHES, TWO_FROM, WOKEN, fare, type Stretch } from './rules';
import { ROUND, SONGS, SOUNDS, songOf } from './sounds';
import { load, passed, store, total } from './state';
import { Page, dress, fill } from './ui';
import { T, langOf, say, type Line } from './words';

type Data = { no: number; shut?: boolean };
let page: Page | null = null, ride: Ride | null = null, sheet: Page | null = null, corner: Page | null = null, wait = 0, told = false, data: Data = { no: 0 }, todo: string[] = [], calib: Tuning | null = null, rest = 0;

function jobOf(ctx: Ctx, d: Data): Job {
  const k = load(ctx); if (d.no < 0) { const w = weekly(), stretch: Stretch = { line: w.line, tunnels: [], light: 8, noise: w.noise }; return { no: -1, stretch, oil: MOST_OIL, worn: k.worn, shut: false, teach: false, shift: k.shift }; }
  return { no: d.no, stretch: STRETCHES[d.no], oil: k.oil, worn: k.worn, shut: !!d.shut, teach: d.no === 0 && k.best[0] === 0, shift: k.shift };
}
function pause(ctx: Ctx): void {
  if (sheet || !ride) return; corner?.kill(); corner = null; const lang = langOf(ctx), p = (sheet = new Page(ctx, 200)); ctx.platform.mayLeave(true); const shut = (): void => { ctx.platform.mayLeave(false); ctx.goto('ride', data); };
  // A ride cannot be taken up in the middle of a tunnel: whoever stops begins the stretch anew.
  ride.halt(); p.shade(0.6); p.panel(0, 0, 600, 640); p.text(0, 234, say(T.paused, lang), 52, '#b23a2c', { font: 'title', room: 540 }); p.button(0, 108, 440, 112, say(T.again, lang), shut, 'main', 40); p.button(0, -24, 440, 92, say(T.how, lang), () => { p.kill(); sheet = how(ctx, () => { sheet?.kill(); sheet = null; back(ctx); }); }, 'side', 32); p.button(0, -140, 440, 92, say(T.quit, lang), () => ctx.goto('map'), 'side', 32); p.back = shut; if (ctx.input.device !== 'touch') p.point();
}
function back(ctx: Ctx): void { ctx.goto('ride', data); }
function over(ctx: Ctx): void {
  if (!ride) return; corner?.kill(); corner = null; const k = load(ctx), r = ride, won = r.ended === 'there', stars = r.stars, no = data.no; ctx.platform.event(won ? 'level_complete' : 'level_fail', { stretch: no + 1, stars, sleep: r.sleep, oil: r.oil, uneven: Math.round(r.uneven * 1000), shut: !!data.shut });
  const a: After = { stars, coins: 0, gift: -1, news: [], stamp: false, last: no < 0, record: false }, lines = GATE.filter((g) => total(k) >= g).length, two = passed(k) >= TWO_FROM; k.beats += r.taps; k.rides++; if (r.uneven) k.curve = [...k.curve, Math.round(r.uneven * 1000)].slice(-120);
  if (no < 0) { a.record = r.far > k.last; k.last = Math.max(k.last, r.far); if (k.week[0] !== week()) k.week = [week(), 0]; k.week[1] = Math.max(k.week[1], r.far); }
  else if (won) { a.coins = fare(stars, k.best[no], r.oil, r.halves); if (stars === 3 && k.best[no] < 3) a.gift = no; k.best[no] = Math.max(k.best[no], stars); if (data.shut) { k.shut[no] = true; a.stamp = true; } k.stuck = [-1, -1, 0]; if (GATE.filter((g) => total(k) >= g).length > lines) a.news.push(T.newline); if (passed(k) >= TWO_FROM && !two) a.news.push(T.newpocket); }
  else { a.coins = WOKEN; const t = r.fallen?.tunnel ?? 0; k.stuck = k.stuck[0] === no && k.stuck[1] === t ? [no, t, k.stuck[2] + 1] : [no, t, 1]; } k.coins += a.coins; store(ctx, k);
  sheet = after(ctx, r, a, (w) => { const q = load(ctx); if (w === 'again') { ctx.goto('ride', data); return; } if (won && no === 29 && !q.ended) { q.ended = true; store(ctx, q); ctx.goto('end'); return; } if (w === 'next' && no >= 0 && no < 29 && !data.shut && nextStop(q) === no + 1 && (no + 1) % 5 && !(no === 1)) { ctx.goto('ride', { no: no + 1 }); return; } if (w === 'next' && no % 5 === 4) void ctx.platform.ads.break().then(() => ctx.goto('map')); else ctx.goto('map'); });
}

/** Sixteen taps along with the song: the middle one of their distances is what this device adds. */
class Tuning {
  private rails: Rails; private all: number[] = []; private p: Page; private ring: Actor; private n: Actor; done = false;
  constructor(private ctx: Ctx, private leave: () => void) { const lang = langOf(ctx); this.rails = new Rails(ctx, [{ beat: 0, bpm: BPM[0] }], ROUND[0], (b) => songOf(0, b)); this.p = new Page(ctx, 40).awake(); ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'table'), layer: -20 }); this.p.image(0, -40, pic(ctx, 'plate'), 1.2, 1); this.ring = this.p.image(0, -40, pic(ctx, 'beat'), 1, 2); this.n = this.p.text(0, 220, '0 / 16', 60, PAL.honey, { font: 'title' }); this.p.text(0, 470, say(T.calib, lang), 56, PAL.cream, { font: 'title', room: 640 }); const f = fill(say(T.calibL, lang), 32, 600, 100); this.p.text(0, 356, f.text, f.size, PAL.cream, { room: 640 }); this.p.back = leave; const b = this.p.panel(0, -520, 300, 92, 'side'); this.p.text(0, -520, say(T.back, lang), 32, PAL.cream); b.onTap(leave); }
  update(dt: number): void {
    const { input } = this.ctx, b = this.rails.beat; this.rails.update(false); const f = b - Math.floor(b); this.ring.scaleX = this.ring.scaleY = 1.9 - f * 0.85; this.ring.alpha = 0.2 + f * 0.7; if (input.pressed('pause')) { this.leave(); return; } if (this.done) { if ((rest -= dt) < 0) this.leave(); return; }
    if (b > 0.5 && (input.pressed('a') || input.pressed('ok') || (input.pointer.pressed && input.pointer.y > -460))) { const x = b - ((input.pressed('a') ? input.age('a') : input.pressed('ok') ? input.age('ok') : input.age()) * BPM[0]) / 60; this.ctx.audio.play('knock2', { volume: 0.7 }); this.all.push((x - Math.round(x)) * (60000 / BPM[0])); this.n.setText(`${this.all.length} / 16`); if (this.all.length >= 16) this.finish(); } if (b > 60 && !this.done) this.leave();
  }
  private finish(): void { const l = this.all.slice(3).sort((a, b) => a - b), mid = Math.round(l[l.length >> 1]), wide = l[Math.floor(l.length * 0.8)] - l[Math.floor(l.length * 0.2)], lang = langOf(this.ctx); if (wide > 110) { this.all = []; this.n.setText(say(T.calibX, lang)); return; } const k = load(this.ctx); k.shift = Math.max(-80, Math.min(300, mid)); store(this.ctx, k); this.n.setText(say(T.calibD, lang, k.shift)); this.done = true; rest = 1.8; this.ctx.audio.play('bell', { volume: 0.7 }); }
  dispose(): void { this.rails.stop(0.2); this.p.kill(); }
}
function go(ctx: Ctx): Go { return { ride: (no, shut) => ctx.goto('ride', { no, shut }), last: () => ctx.goto('ride', { no: -1 }), map: () => ctx.goto('map'), room: (tab, pick = -1) => ctx.goto('room', { tab, pick }), title: () => ctx.goto('title') }; }
const NEEDS = (no: number, oil: number): string[] => ['cabin', 'desk', 'sky.' + STRETCHES[no].line, 'land.' + STRETCHES[no].line, 'rock', 'dark', 'light', 'plate', 'beat', 'beatg', 'knock', 'lamp', 'bottle.' + oil, 'dropon', 'dropoff', `who.${no}.0`, 'body.' + wearNo(no), 'blanket.' + STRETCHES[no].line, 'halo', 'white', 'finger', `who.${no}.1`, `who.${no}.2`, 'table', 'ticket', 'star', 'staroff'];
/** Paints one picture ahead of time, so that no ride begins with an empty sheet. */
const ahead = (ctx: Ctx, dt: number): void => { if ((rest -= dt) < 0 && todo.length) { rest = 0.05; pic(ctx, todo.shift()!); } };

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: PICTURES, sounds: SOUNDS, music: SONGS, fonts: { title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' } } },
  // In this order a gamepad has them on A, X, B, Y.
  actions: {
    move: { kind: 'stick', label: 'Choose', keys: 'both' }, a: { kind: 'button', label: 'Tap', keys: ['Space'] }, x: { kind: 'button', label: 'X', keys: ['KeyX'] }, b: { kind: 'button', label: 'Back', keys: ['Backspace'] },
    ok: { kind: 'button', label: 'OK', keys: ['NumpadEnter'] }, enter: { kind: 'button', label: 'Enter', keys: ['Enter'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) {
        dress(ctx); const lang = langOf(ctx), k = load(ctx), p = (page = new Page(ctx, 40).awake()); ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'poster'), layer: -20 }); todo = NEEDS(nextStop(k), k.oil); rest = 0.5;
        p.text(0, 520, say(T.title, lang), lang === 2 ? 100 : lang === 1 ? 88 : 72, PAL.cream, { font: 'title', room: 660, shadow: { color: '#0a0d22', dy: -7, blur: 0 } }); const f = fill(say(T.under, lang), 30, 620, 40); p.text(0, 432, f.text, f.size, PAL.honey, { room: 660 });
        const start = (): void => { while (todo.length) pic(ctx, todo.shift()!); if (!k.rides) ctx.goto('ride', { no: 0 }); else ctx.goto('map'); }; p.button(0, -430, 440, 124, say(T.start, lang), start, 'main', 50); const tune = (): void => ctx.goto('tune'); p.button(0, -564, 300, 80, say(T.how, lang), () => { p.kill(); page = how(ctx, () => ctx.goto('title'), tune); }, 'side', 30); if (ctx.input.device !== 'touch') p.point();
      },
      update(ctx, dt) { page?.update(dt); ahead(ctx, dt); }, leave() { page?.kill(); page = null; },
    },
    tune: { controls: 'none', enter(ctx) { dress(ctx); calib = new Tuning(ctx, () => ctx.goto('title')); }, update(_c, dt) { calib?.update(dt); }, leave() { calib?.dispose(); calib = null; } },
    map: { controls: 'none', enter(ctx) { dress(ctx); const k = load(ctx); page = map(ctx, go(ctx)); todo = NEEDS(nextStop(k), k.oil); rest = 0.4; }, update(ctx, dt) { page?.update(dt); ahead(ctx, dt); }, leave() { page?.kill(); page = null; } },
    room: { controls: 'none', enter(ctx, d) { dress(ctx); const q = d as { tab: number; pick: number }; page = room(ctx, go(ctx), q.tab, q.pick); }, update(_c, dt) { page?.update(dt); }, leave() { page?.kill(); page = null; } },
    ride: {
      controls: 'none',
      enter(ctx, d) { dress(ctx); data = d as Data; told = false; wait = 0; ride = new Ride(ctx, jobOf(ctx, data)); ctx.platform.event('level_start', { stretch: data.no + 1, shut: !!data.shut }); corner = new Page(ctx, 90).awake(); corner.button(300, 588, 92, 84, '', () => pause(ctx), 'side'); corner.image(300, 588, pic(ctx, 'pause'), 1, 5); todo = data.no >= 0 && data.no < 29 ? NEEDS(data.no + 1, ride.job.oil) : []; },
      update(ctx, dt) {
        if (sheet) { sheet.update(dt); ride?.update(dt, false); if (told) ahead(ctx, dt); return; } if (!ride) return; if (ctx.input.pressed('pause') && !ride.ended) { pause(ctx); return; }
        ride.update(dt, true); if (ride.ended && !told && (wait += dt) > (ride.ended === 'there' ? 1.5 : 1.9)) { told = true; rest = 1.2; over(ctx); }
      },
      leave() { sheet?.kill(); sheet = null; corner?.kill(); corner = null; ride?.dispose(); ride = null; },
    },
    end: { controls: 'none', enter(ctx) { dress(ctx); page = ending(ctx, () => ctx.goto('map')); }, update(_c, dt) { page?.update(dt); }, leave() { page?.kill(); page = null; } },
  },
});
export type { Line };
