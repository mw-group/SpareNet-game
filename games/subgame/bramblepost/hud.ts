// Bramblepost, the flat screen while playing: seals, breath, stamps, the strip that shows directions, marks over people and
// places, what the hand can do, things found, first steps, and the sheet on which people speak.

import type { Actor } from '../../../engine/api/core';
import type { Stage3D } from '../../../engine/api/stage3d';
import { SORTS } from './foes';
import { L, type Screen } from './kit';
import { CREAM, GOLD, INK, RED } from './look';
import { SPOTS, type Spot } from './things';
import type { World } from './world';

const DEG = 180 / Math.PI, STRIP = 430, TOP = 326;
/** First steps: what the player learns, in this order when there is room. */
const STEPS: Record<string, string> = { 'try-move': 'move', 'try-jump': 'jump', 'try-light': 'light', 'try-dodge': 'dodge', 'try-heavy': 'heavy', 'try-bark': 'heavy', 'try-climb': 'move', 'try-sprint': 'dodge', 'try-gust': 'dodge', 'try-parry': 'light' };

export class Hud {
  private s: Screen; private w: World; private stage: Stage3D;
  private seals: Actor[] = []; private stamps: Actor; private purse: Actor; private had = -1; private purseT = 0;
  private breathBack: Actor; private breath: Actor; private breathA = 0; private flameBack: Actor; private flame: Actor;
  private strip: Actor; private ways: { a: Actor; yaw: number }[] = []; private star: Actor; private goalMark: Actor; private envelopes: Actor[] = []; private boxes: Actor[] = [];
  private goalPlate: Actor; private goal: Actor; private goalT = 14; private goalKey = ''; private stood = 0;
  private hand: Actor; private handIcon: Actor; private handText: Actor;
  private note: Actor; private noteText: Actor; private noteT = 0;
  private step: Actor; private stepText: Actor; private stepNow = ''; private stepT = 0;
  private cards: Actor[] = []; private cardT = 0; private queue: { icon: string; title: string; text: string }[] = [];
  private bars: { back: Actor; fill: Actor }[] = [];
  private veil: Actor; private veilA = 0; private readonly all: Actor[] = [];

  constructor(s: Screen, w: World, stage: Stage3D, map: () => void, menu: () => void, use: () => void) {
    this.s = s; this.w = w; this.stage = stage; const keep = (a: Actor): Actor => { this.all.push(a); return a; };
    this.veil = s.box(0, 0, 2600, 1200, '#c2302a', L.mark - 2); this.veil.alpha = 0;
    for (let i = 0; i < 14; i++) { const a = keep(s.pic('seal', -596 + i * 46, 322, L.hud, 0.48)); this.seals.push(a); }
    this.purse = keep(s.pic('stamp', -596, 272, L.hud, 0.42)); this.stamps = keep(s.left(-570, 272, '0', 28, CREAM, L.hud, 120));
    this.breathBack = s.box(0, 0, 14, 84, '#2a1b1ccc', L.mark, 6); this.breath = s.box(0, 0, 8, 78, '#8fd45c', L.mark + 1, 3);
    this.flameBack = s.box(0, 0, 14, 84, '#2a1b1ccc', L.mark, 6); this.flame = s.box(0, 0, 8, 78, '#ffb648', L.mark + 1, 3);
    this.strip = keep(s.plate(0, TOP, STRIP + 60, 46, L.hud));
    for (const [k, yaw] of [['north', 0], ['east', 90], ['south', 180], ['west', 270]] as const) this.ways.push({ a: keep(s.sign(0, TOP, s.say(k), 24, CREAM, L.hud + 1)), yaw });
    for (let i = 0; i < 7; i++) this.boxes.push(keep(s.pic('m-box', 0, TOP, L.hud + 1, 0.42)));
    for (let i = 0; i < 4; i++) this.envelopes.push(keep(s.pic('letter', 0, TOP, L.hud + 2, 0.36)));
    this.star = keep(s.pic('m-goal', 0, TOP, L.hud + 3, 0.6)); this.goalMark = s.pic('m-goal', 0, 0, L.mark, 0.62);
    this.goalPlate = s.plate(0, TOP - 48, 480, 44, L.hud); this.goal = s.text(0, TOP - 48, ' ', 23, CREAM, L.hud + 1);
    this.hand = s.plate(0, -196, 300, 66, L.hud); this.handIcon = s.pic('do-use', 0, -196, L.hud + 1, 0.56); this.handText = s.text(0, -196, ' ', 28, CREAM, L.hud + 1); this.hand.onTap(use);
    this.note = s.plate(0, TOP - 50, 460, 50, L.hud); this.noteText = s.text(0, TOP - 50, ' ', 26, GOLD, L.hud + 1);
    this.step = s.plate(0, -318, 700, 54, L.hud); this.stepText = s.text(0, -318, ' ', 25, CREAM, L.hud + 1);
    keep(s.pic('btn-map', 526, 312, L.hud, 0.66)).onTap(map); keep(s.pic('btn-menu', 600, 312, L.hud, 0.66)).onTap(menu);
    for (let i = 0; i < 4; i++) this.bars.push({ back: s.box(0, 0, 66, 11, '#2a1b1ccc', L.mark, 4), fill: s.box(0, 0, 60, 6, '#ff6a7c', L.mark + 1, 2) });
  }

  /** A short line in the upper half. */
  tell(text: string, seconds = 2.6): void { this.noteT = seconds; this.s.set(this.noteText, text); this.fitPlate(this.note, 'noteW', text, 26); }
  private widths = new Map<Actor, number>();
  /** The plates keep their size on one axis only by being drawn anew, so they are scaled between close sizes. */
  private fitPlate(a: Actor, _tag: string, text: string, size: number): void { const base = this.widths.get(a) ?? a.width; this.widths.set(a, base); let wide = 0; for (const c of text) wide += c < '\u2000' ? 0.52 : 1; a.scaleX = Math.max(0.35, Math.min(1.9, (wide * size + 70) / base)); }
  /** Something found: a card that stays a while and stops nobody. */
  card(icon: string, title: string, text: string): void { this.queue.push({ icon, title, text }); }
  private showCard(): void {
    const c = this.queue.shift()!, s = this.s, y = -214, l = L.hud + 4; this.cardT = 5.2;
    this.cards = [s.skin.panel({ x: 0, y, width: 720, height: 138, style: 'talk', layer: l }), s.pic(c.icon, -284, y, l + 1, 0.92), s.left(-216, y + 28, c.title, s.fit(c.title, 32, 540), RED, l + 1, 540), s.left(-216, y - 20, c.text, 23, INK, l + 1, 540)];
    s.run(0.25, (k) => { for (const a of this.cards) if (a.alive) a.alpha = k; }).catch(() => undefined);
  }
  wound(): void { this.veilA = 0.2; }
  /** Shows how something is done, once in a journey. */
  teach(id: string): void { if (this.w.did(id) || this.stepNow === id) return; if (this.stepNow) this.w.mark(this.stepNow); this.stepNow = id; this.stepT = 0; }
  learned(id: string): void { if (this.stepNow === id && this.stepT > 1.2) { this.w.mark(id); this.stepNow = ''; } else if (this.stepNow !== id) this.w.mark(id); }
  remind(): void { this.goalT = 9; }

  private along(a: Actor, yaw: number, heading: number, pin: boolean): void {
    let d = ((((yaw - heading) % 360) + 540) % 360) - 180; const out = Math.abs(d) > 95; if (out && !pin) { a.visible = false; return; }
    d = Math.max(-95, Math.min(95, d)); a.visible = true; a.x = (d / 95) * (STRIP / 2); a.alpha = out ? 0.6 : Math.min(1, (100 - Math.abs(d)) / 22);
  }
  private over(a: Actor, x: number, y: number, z: number, dx = 0): boolean { const p = this.stage.toScreen(x, y, z); if (!p || Math.abs(p.x) > 700 || Math.abs(p.y) > 380) { a.visible = false; return false; } a.visible = true; a.x = p.x + dx; a.y = p.y; return true; }

  private beat = false; private wasShown = false;
  private directions(heading: number, to: Spot | null): void {
    const { w } = this, h = w.hero, d = w.deeds;
    for (const q of this.ways) this.along(q.a, q.yaw, heading, false);
    const way = (q: { x: number; z: number }): number => Math.atan2(q.x - h.x, q.z - h.z) * DEG;
    if (to) { this.along(this.star, way(to), heading, true); const far = Math.hypot(to.x - h.x, to.z - h.z); if (far > 90 || far < 2.4 || !this.over(this.goalMark, to.x, w.yOf(to) + (to.kind === 'gate' ? 9 : 2.6), to.z)) this.goalMark.visible = false; } else this.star.visible = this.goalMark.visible = false;
    const waiting = SPOTS.filter((q) => q.kind === 'person' && d.bag.includes(q.id)); this.envelopes.forEach((a, i) => { const q = waiting[i]; if (q) this.along(a, way(q), heading, false); else a.visible = false; });
    const near = SPOTS.filter((q) => q.kind === 'letterbox' && d.seen.includes(q.id)); this.boxes.forEach((a, i) => { const q = near[i]; if (q && Math.hypot(q.x - h.x, q.z - h.z) > 8) this.along(a, way(q), heading, false); else a.visible = false; });
  }
  update(dt: number, heading: number, shown: boolean): void {
    const { s, w } = this, h = w.hero, d = w.deeds;
    if (shown !== this.wasShown) { this.wasShown = shown; for (const a of this.all) a.visible = shown; this.beat = false; }
    this.veilA = Math.max(0, this.veilA - dt * 0.35); this.veil.alpha = this.veilA; this.veil.visible = this.veilA > 0;
    if (!shown) { for (const a of [this.breathBack, this.breath, this.flameBack, this.flame, this.goalMark, this.goalPlate, this.goal, this.hand, this.handIcon, this.handText, this.note, this.noteText, this.step, this.stepText, ...this.bars.flatMap((b) => [b.back, b.fill])]) a.visible = false; for (const a of this.cards) a.visible = false; return; }
    for (const a of this.cards) a.visible = true;
    // Seals, stamps.
    this.seals.forEach((a, i) => { a.visible = i < h.most; a.x = -596 + i * Math.min(46, 330 / (h.most - 1)); const on = i < h.seals; if (a.state.on !== on) { a.state.on = on; a.setImage(on ? 'seal' : 'seal-off'); } });
    if (this.had !== d.stamps) { if (this.had >= 0) this.purseT = 0.3; this.had = d.stamps; s.set(this.stamps, String(d.stamps)); }
    this.purseT = Math.max(0, this.purseT - dt); const big = 1 + Math.sin((this.purseT / 0.3) * Math.PI) * 0.2; this.purse.scaleX = this.purse.scaleY = big;
    // Breath stands beside the courier while it is not full.
    this.breathA = Math.max(0, Math.min(1, this.breathA + (h.breath < h.lungs - 0.5 ? dt * 6 : -dt * 2))); const long = h.lungs / 160, k = h.breath / h.lungs;
    if (this.breathA > 0 && this.over(this.breathBack, h.x, h.y + 1.15, h.z, 58)) { const b = this.breathBack, f = this.breath, full = 78 * long; b.scaleY = (full + 6) / 84; b.alpha = this.breathA; f.visible = true; f.x = b.x; f.scaleY = Math.max(0.02, k * long); f.y = b.y - (full * (1 - k)) / 2; f.alpha = this.breathA; const c = h.tired || k < 0.25; if (f.state.low !== c) { f.state.low = c; f.kill(); this.breath = s.box(f.x, f.y, 8, 78, c ? '#ff8a4a' : '#8fd45c', L.mark + 1, 3); this.breath.state.low = c; } } else this.breathBack.visible = this.breath.visible = false;
    // What the land measures, such as the flame in the hand, stands on the other side.
    const k2 = w.bar; if (k2 > 0 && this.over(this.flameBack, h.x, h.y + 1.15, h.z, -58)) { const b = this.flameBack; this.flame.visible = true; this.flame.x = b.x; this.flame.scaleY = Math.max(0.02, k2); this.flame.y = b.y - 39 * (1 - k2); } else this.flameBack.visible = this.flame.visible = false;
    // Directions, in every second frame.
    const goal = w.goal, to = goal.spot ? SPOTS.find((q) => q.id === goal.spot)! : null; this.beat = !this.beat;
    if (this.beat) this.directions(heading, to);
    // The line of the story shows itself when it is new and to those who stand and think.
    if (goal.key !== this.goalKey) { this.goalKey = goal.key; this.goalT = 13; const t = s.say(goal.key); s.set(this.goal, t); this.fitPlate(this.goalPlate, 'goal', t, 23); }
    this.stood = h.speed < 0.5 ? this.stood + dt : 0; if (this.stood > 5) this.goalT = Math.max(this.goalT, 1); this.goalT = Math.max(0, this.goalT - dt);
    const g = Math.min(1, this.goalT * 2, Math.max(0, 1 - this.noteT * 3)); this.goalPlate.visible = this.goal.visible = g > 0; this.goalPlate.alpha = this.goal.alpha = g;
    // What the hand can do here.
    const n = w.near, free = !this.cards.length; this.hand.visible = this.handIcon.visible = this.handText.visible = !!n && free;
    if (n) { const what = s.say(w.handOf(n)), t = s.ctx.input.device === 'touch' ? what : `${s.key('use')}   ${what}`; s.set(this.handText, t); this.fitPlate(this.hand, 'hand', t + '......', 28); const wide = this.hand.width * 0.5; this.handIcon.x = -Math.min(170, Math.max(70, wide - 34)); this.handText.x = 22; }
    // Lines, cards, first steps.
    this.noteT = Math.max(0, this.noteT - dt); const q = Math.min(1, this.noteT * 3); this.note.visible = this.noteText.visible = q > 0; this.note.alpha = this.noteText.alpha = q;
    if (this.cards.length) { this.cardT -= dt; if (this.cardT < 0.3) for (const a of this.cards) a.alpha = Math.max(0, this.cardT / 0.3); if (this.cardT <= 0) { for (const a of this.cards) a.kill(); this.cards = []; } } else if (this.queue.length) this.showCard();
    this.stepT += dt; if (this.stepNow && this.stepT > 9) { w.mark(this.stepNow); this.stepNow = ''; }
    const st = this.stepNow; this.step.visible = this.stepText.visible = !!st;
    if (st) { const t = s.say(st, s.key(STEPS[st]), s.key('look')); s.set(this.stepText, t); this.fitPlate(this.step, 'step', t, 25); }
    // Wounded brambles.
    const hurt = w.foes.filter((f) => f.alive && f.awake && (f.hp < SORTS[f.kind].hp || f.bark < SORTS[f.kind].bark) && Math.hypot(f.x - h.x, f.z - h.z) < 18).map((f) => ({ x: f.x, y: f.y + SORTS[f.kind].tall + 0.35, z: f.z, k: f.hp / SORTS[f.kind].hp })).concat(w.rules.bars?.(w) ?? []);
    this.bars.forEach((b, i) => { const f = hurt[i]; if (!f || !this.over(b.back, f.x, f.y, f.z)) { b.back.visible = b.fill.visible = false; return; } const v = Math.max(0.02, f.k); b.fill.visible = true; b.fill.scaleX = v; b.fill.x = b.back.x - 30 * (1 - v); b.fill.y = b.back.y; });
  }
}

/** The sheet on which somebody speaks. */
export class Talk {
  private parts: Actor[] = []; private body: Actor; private go: Actor; private s: Screen; private pages: string[]; private at = 0; private shown = 0; private t = 0; private done: () => void; private wide: number; private names: string[]; private turned?: (i: number) => void; private who: Actor;
  constructor(s: Screen, name: string, pages: string[], done: () => void, names: string[] = [], turned?: (i: number) => void) {
    this.s = s; this.names = names; this.turned = turned; this.pages = pages; this.done = done; const y = -232, l = L.panel; this.wide = 650;
    this.parts = [s.skin.panel({ x: -10, y, width: 780, height: 206, style: 'talk', layer: l }), (this.who = s.left(-330, y + 50, name || ' ', 29, RED, l + 1, 600)), (this.go = s.sign(306, y - 62, '▼', 22, RED, l + 1, { font: 'body' }))];
    this.body = s.ctx.world.spawn({ x: -4, y: y - 18, layer: l + 1, text: { text: ' ', size: 27, color: INK, font: 'body', align: 'left', width: this.wide } }); this.parts.push(this.body);
    this.page();
  }
  private page(): void { this.shown = 0; if (this.names.length) this.s.set(this.who, this.names[this.at] || ' '); this.turned?.(this.at); this.s.ctx.audio.play('talk' + (1 + (this.at % 3))); }
  update(dt: number): void {
    const { input } = this.s.ctx, text = this.pages[this.at], full = this.shown >= text.length;
    this.t += dt; if (!full) { this.shown = Math.min(text.length, this.shown + dt * (this.s.lang === 'en' ? 62 : 34)); const n = Math.ceil(this.shown / 2) * 2; this.s.set(this.body, text.slice(0, n) || ' '); }
    this.go.visible = full; this.go.alpha = 0.65 + 0.35 * Math.sin(this.t * 3);
    if (this.t < 0.25 || !(input.pressed('use') || input.pressed('jump') || input.pressed('light') || input.pressed('dodge') || input.pressed('menu') || input.pointer.pressed)) return;
    this.t = 0.12;
    if (!full) { this.shown = text.length; this.s.set(this.body, text); return; }
    if (++this.at < this.pages.length) { this.page(); return; }
    for (const a of this.parts) a.kill();
    this.done();
  }
}
