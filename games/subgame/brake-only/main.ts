// Brake Only: two cars on one cable, no motor. Whoever is heavier sinks; the player only lets go of the brake, pours water
// into the higher car and opens the doors.
//
// lift.ts is the law of the house and knows no pictures, days.ts the twelve days, the prices and the endless day (check.mjs
// plays them), dry.ts the riddles (made by dry-make.mjs), view.ts shows the house, play.ts one day, panel.ts the keys and the
// tool room, store.ts what is remembered, words.ts all texts, art.ts and brush.ts all pictures, sound-make.py the effects.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { FILES, PAL, prepare } from './art';
import { FAIR, nextGuest, dice } from './days';
import { Lift } from './lift';
import { FONTS, STYLE } from './look';
import { Plate } from './panel';
import { Play, type Setup } from './play';
import { helpSheet } from './sheets-ui';
import { MUSIC, SOUNDS, hear, music } from './sounds';
import { memory, nextDay } from './store';
import { Panel, dress } from './ui';
import { View } from './view';
import { TEXT, langOf } from './words';

const open = (ctx: Ctx): void => { dress(ctx, STYLE, (c) => hear(c, 'tap', { volume: 0.5 })); music(ctx); };
let now: { update(dt: number): void } | null = null;

/** The first page: the house works by itself behind the name. */
class Title {
  private panel: Panel;
  private over: Panel | null = null;
  private lift = new Lift(4, { ...FAIR, door: 0.5 });
  private view: View;
  private flow = { id: 0, at: 0, rnd: dice(4) };
  private to = -1;
  private rest = 1;
  constructor(ctx: Ctx) {
    const lang = langOf(ctx), w = TEXT[lang], mem = memory(ctx), n = nextDay(mem), begun = Object.keys(mem.days).length > 0; ctx.platform.mayLeave(true); this.fill(); this.lift.step(0.1); this.lift.news.length = 0; this.view = new View(ctx, this.lift);
    const size = { zh: 128, ja: 78, en: 92 }[lang], p = (this.panel = new Panel(ctx, 40, 0.2)), gap = size * 1.22, mid = 270; p.plate(0, mid + (lang === 'en' ? 0 : 4), 640, gap * 2 + 60, 'main', -2);
    w.title.forEach((t, k) => { const mk = (dx: number, dy: number, color: string, up: number): Actor => p.text(dx, mid + gap / 2 - k * gap + dy, t, size, { color, font: 'title', fit: 590 }, up); mk(6, -6, '#b9780f', 3); mk(0, 0, k ? PAL.wine : PAL.ink, 5); });
    const t = p.text(0, mid - gap - 82, w.line, 28, { color: PAL.cream, width: 600 }); p.plate(0, t.y, t.width + 44, t.height + 30, 'strip');
    p.button(0, -430, 460, 118, 'main', () => ctx.goto(n >= 0 ? 'play' : 'panel', n >= 0 ? { day: n } : {}), begun ? w.go : w.start, 48); p.button(-118, -556, 224, 84, 'side', () => ctx.goto('panel'), w.panel, 29); p.button(118, -556, 224, 84, 'side', () => { this.over = helpSheet(ctx, () => { this.over = null; }); }, w.help, 29);
  }
  private fill(): void { const f = this.flow; while (f.at < this.lift.time + 20) { const g = nextGuest(f.id, f.at, 4, f.rnd); f.id += g.length; f.at = g[0].at + 1; this.lift.coming.push(...g); } }
  update(dt: number): void {
    if (this.over) this.over.update(dt); else this.panel.update(dt); if (now !== this) return; const l = this.lift; this.fill();
    if (l.state === 'open' && l.idle && (this.rest -= dt) < 0) { l.pour = false; const d = l.pull, up = l.high; if (this.to < 0) this.to = l.a > 1.5 ? 0 : 3; const right = this.to > l.a ? d : -d; if (right > 60) l.go = true; else if ((up === 0) === (this.to < l.a)) l.pour = true; else this.to = 3 - this.to; } else if (l.state === 'stop') l.door();
    if (l.go) { const left = Math.abs(this.to - l.a); if (left < 0.06 + (l.v * l.v) / 2 / l.kit.brake) { l.go = false; l.wish = true; this.to = -1; this.rest = 0.8; } }
    l.step(Math.min(dt, 0.1)); for (const n of l.news.splice(0)) if (n.what === 'come' || n.what === 'in' || n.what === 'out' || n.what === 'walk') this.view.tell(n); this.view.update(dt);
  }
}
type Data = Setup | { dry?: boolean } | undefined;
export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`])), fonts: FONTS, sounds: SOUNDS, music: MUSIC },
  // In the order of a gamepad's buttons: A, X, B, Y. The same button A runs the lift and presses in the menus.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, ok: { kind: 'button', label: 'A', keys: ['Space', 'Enter', 'NumpadEnter'] }, water: { kind: 'button', label: 'X', keys: ['KeyQ'] }, back: { kind: 'button', label: 'B', keys: ['Backspace'] }, door: { kind: 'button', label: 'Y', keys: ['KeyE'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] } },
  start: 'title',
  scenes: {
    title: { controls: 'none', enter(ctx) { open(ctx); now = new Title(ctx); }, update(_, dt) { now?.update(dt); }, leave() { now = null; } },
    panel: { controls: 'none', enter(ctx, data: Data) { open(ctx); now = new Plate(ctx, (data as { dry?: boolean } | undefined) ?? {}); }, update(_, dt) { now?.update(dt); }, leave() { now = null; } },
    play: { controls: 'none', enter(ctx, data: Data) { open(ctx); now = new Play(ctx, (data as Setup | undefined) ?? { day: 0 }); }, update(_, dt) { now?.update(dt); }, leave() { now = null; } },
  },
});
