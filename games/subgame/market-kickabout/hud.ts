// Market Kickabout, what stands over the match: the score board, the bars above the figures, great words, hints.

import type { Actor } from '../../../engine/api/core';
import { clamp, L, type Screen } from './kit';
import { CREAM, EDGE_COLOR, GOLD, H, MINE, W, type Stall } from './look';
import type { Sure } from './link';
import { GOLDEN, LASTS } from './rules';

const FULL = 0.62, MOST = 0.8;

/** Two thin bars over a head: how far the shot is drawn back, and how much breath is left. */
class Bars {
  private parts: Actor[]; private charge: Actor; private breath: Actor; private mark: Actor;
  constructor(s: Screen) {
    const back = s.box(0, 0, 96, 16, EDGE_COLOR + 'dd', L.hud - 6, 6);
    this.charge = s.box(0, 0, 90, 10, '#ffffff', L.hud - 5, 3);
    this.mark = s.box(0, 0, 3, 16, CREAM, L.hud - 4);
    this.breath = s.box(0, 0, 60, 6, '#7fe07a', L.hud - 5, 3);
    this.parts = [back, this.charge, this.mark, this.breath];
  }
  show(at: { x: number; y: number } | null, charge: number, breath: number): void {
    const on = !!at && charge > 0.02, tired = !!at && breath < 0.97, [back, , , ] = this.parts;
    back.visible = this.charge.visible = this.mark.visible = on; this.breath.visible = tired;
    if (!at) return;
    const k = clamp(charge / MOST, 0.03, 1);
    back.x = at.x; back.y = this.charge.y = this.mark.y = at.y + 14;
    this.charge.scaleX = k; this.charge.x = at.x - 45 + 45 * k; this.mark.x = at.x - 45 + 90 * (FULL / MOST);
    this.breath.scaleX = Math.max(0.02, breath); this.breath.x = at.x - 30 + 30 * breath; this.breath.y = at.y; this.breath.alpha = breath < 0.25 ? 0.6 : 1;
  }
}

/** A pointer at the edge of the picture to someone or something that has left it. */
class Edge {
  private parts: Actor[];
  constructor(s: Screen, color: string) {
    this.parts = [s.box(0, 0, 42, 42, EDGE_COLOR, L.hud + 2, 21), s.box(0, 0, 32, 32, color, L.hud + 3, 16), s.box(0, 0, 22, 8, color, L.hud + 3, 3), s.box(0, 0, 22, 8, color, L.hud + 3, 3)];
    this.show(null);
  }
  show(at: { x: number; y: number } | null): void {
    const w = W / 2 - 58, h = H / 2 - 58, out = !!at && (Math.abs(at.x) > W / 2 - 6 || Math.abs(at.y) > H / 2 - 6);
    for (const a of this.parts) a.visible = out;
    if (!at || !out) return;
    const k = Math.min(w / Math.max(1, Math.abs(at.x)), h / Math.max(1, Math.abs(at.y)), 1), x = at.x * k, y = at.y * k, d = Math.atan2(at.y, at.x), [back, dot, one, two] = this.parts;
    back.x = dot.x = x; back.y = dot.y = y;
    for (const [bar, side] of [[one, 1], [two, -1]] as const) { bar.x = x + Math.cos(d) * 30 - Math.sin(d) * side * 6; bar.y = y + Math.sin(d) * 30 + Math.cos(d) * side * 6; bar.angle = (d * 180) / Math.PI - side * 45; }
  }
}

export class Hud {
  private s: Screen; private left: Actor; private right: Actor; private clock: Actor; private word: Actor; private line: Actor; private lineBack: Actor;
  private bars: Bars[]; private edges: Edge[]; private lost: Edge; private names: Actor[]; private wordFor = 0; private lineFor = 0;
  constructor(s: Screen, stalls: [Stall, Stall], people: number, names: string[]) {
    this.s = s;
    s.skin.panel({ x: 0, y: H / 2 - 48, width: 430, height: 78, style: 'plate', layer: L.hud });
    s.pic('badge-' + stalls[0], -246, H / 2 - 50, L.hud + 1, 0.64); s.pic('badge-' + stalls[1], 246, H / 2 - 50, L.hud + 1, 0.64);
    this.left = s.sign(-142, H / 2 - 48, '0', 46, CREAM, L.hud + 1); this.right = s.sign(142, H / 2 - 48, '0', 46, CREAM, L.hud + 1);
    this.clock = s.sign(0, H / 2 - 48, '3:00', 34, GOLD, L.hud + 1);
    this.word = s.sign(0, 96, '', 92, GOLD, L.hud + 6); this.word.visible = false;
    this.lineBack = s.box(-26, -H / 2 + 52, 760, 80, EDGE_COLOR + 'd8', L.hud, 20); this.lineBack.visible = false;
    this.line = s.text(-26, -H / 2 + 52, '', 24, CREAM, L.hud + 1, { width: 745 }); this.line.visible = false;
    this.bars = Array.from({ length: people }, () => new Bars(s));
    this.edges = Array.from({ length: people }, (_, p) => new Edge(s, MINE[p])); this.lost = new Edge(s, '#ffffff');
    this.names = names.map((n, p) => { const a = s.text(0, 0, n, 17, MINE[p], L.hud - 4, { outline: { color: EDGE_COLOR, width: 4 } }); a.visible = false; return a; });
  }
  update(dt: number, sure: Sure): void {
    const { s } = this;
    s.set(this.left, String(sure.score[0])); s.set(this.right, String(sure.score[1]));
    const left = Math.max(0, Math.ceil((sure.golden ? LASTS + GOLDEN : LASTS) - sure.clock));
    s.set(this.clock, Math.floor(left / 60) + ':' + String(left % 60).padStart(2, '0'));
    if (this.wordFor > 0) { this.wordFor -= dt; this.word.alpha = clamp(this.wordFor / 0.4, 0, 1); if (this.wordFor <= 0) this.word.visible = false; }
    if (this.lineFor > 0) { this.lineFor -= dt; this.line.alpha = clamp(this.lineFor / 0.4, 0, 1); this.lineBack.alpha = this.line.alpha; if (this.lineFor <= 0) this.line.visible = this.lineBack.visible = false; }
  }
  /** A great word in the middle; it grows a little and fades. */
  shout(text: string, seconds = 1.6): void {
    const w = this.word; this.s.set(w, text); w.visible = true; w.alpha = 1; this.wordFor = seconds;
    void this.s.run(0.25, (k) => { if (w.alive) w.scaleX = w.scaleY = 0.8 + 0.2 * (1 - (1 - k) * (1 - k)); });
  }
  /** A quiet line at the lower edge, between the stick and the buttons of a phone. */
  tell(text: string, seconds = 4): void { this.s.set(this.line, text); this.line.visible = this.lineBack.visible = true; this.lineFor = seconds; }
  /** The line has done its work. */
  hush(): void { this.lineFor = Math.min(this.lineFor, 0.8); }
  bar(p: number, at: { x: number; y: number } | null, charge: number, breath: number): void { this.bars[p]?.show(at, charge, breath); }
  /** Where a person's figure and the ball are, in case they are outside the picture. */
  edge(p: number, at: { x: number; y: number } | null): void { (p < 0 ? this.lost : this.edges[p])?.show(at); }
  name(p: number, at: { x: number; y: number } | null): void { const a = this.names[p]; if (!a) return; a.visible = !!at; if (at) { a.x = at.x; a.y = at.y + 34; } }
}
