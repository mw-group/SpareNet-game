// The ten seconds of theatre after a good evening: the curtain opens, two players, one thing, two lines.

import type { Actor } from '../../../engine/api/core';
import { pic } from './art';
import { easeOut, Heap, INK, PAPER, Stage, wrap, Z } from './kit';
import { hear, loop } from './sounds';
import { PLAYS } from './words';

const BACK = ['#2f8a90', '#d9651c', '#3a6a4a', '#8a3a5a', '#2a4f9c', '#7a2f8c'];
export async function perform(s: Stage, play: number, curtain: number): Promise<void> {
  const c = s.ctx, h = new Heap(), L = Z.menu, p = PLAYS[play], put = (a: Actor): Actor => h.add(a);
  s.deep++; const was = s.onBack; let over = false, go: () => void = () => undefined; const skip = new Promise<void>((done) => { go = () => { over = true; done(); }; }); s.onBack = go;
  const keep = put(s.box(0, 0, 2600, 1500, '#1c0f2e', L - 1)); s.spot({ x: 0, y: 0, w: 1400, h: 800, layer: L, tag: 'skip', alive: () => keep.alive && !over, go: go });
  put(s.box(0, 40, 1300, 700, BACK[play % BACK.length], L)); put(s.box(0, -270, 1300, 190, '#a5552a', L + 0.2)); for (let i = -6; i < 7; i++) put(s.box(i * 104, -270, 5, 190, '#7a3a20', L + 0.3)); const beam = put(pic(c, 'beam', 0, 20, L + 0.4, 2.2)); beam.alpha = 0.8;
  const thing = put(pic(c, 'p' + (play + 1), 0, -40, L + 1, 1.7)), a = put(pic(c, 'actA', -900, -70, L + 2, 1.15)), b = put(pic(c, 'actB', 900, -88, L + 2, 1.15)); b.scaleX = -1; put(pic(c, 'valance' + curtain, 0, 318, L + 6, 1.5));
  const left = put(pic(c, 'drape' + curtain, -325, 0, L + 5)), right = put(pic(c, 'drape' + curtain, 325, 0, L + 5)), music = loop(c, 'play' + (play % 3), 0.42); hear(c, 'gong', { volume: 0.5 });
  const pull = (open: boolean): Promise<void> => { hear(c, 'curtain', { volume: 0.5 }); const from = left.x, to = open ? -870 : -325; return s.run(0.9, (k) => { if (!left.alive) return; const q = k * k * (3 - 2 * k); left.x = from + (to - from) * q; right.x = -left.x; }); };
  const walk = (q: Actor, x: number, span: number): Promise<void> => { const x0 = q.x, y0 = q.y; return s.run(span, (k) => { if (!q.alive) return; q.x = x0 + (x - x0) * k; q.y = y0 + Math.abs(Math.sin(k * Math.PI * 4)) * 12; q.angle = Math.sin(k * Math.PI * 8) * 3; }); };
  const line = (text: string, x: number): void => { const t = wrap(text, 38, 430), n = t.split('\n').length; put(s.panel(x, 176, 490, 50 + n * 50, L + 3, PAPER)); put(s.text(x, 176, t, 38, INK, L + 4)); hear(c, 'say', { volume: 0.4, rate: x < 0 ? 0.9 : 1.2 }); };
  /** What the thing in the middle does while they talk: each play has its own way. */
  const act = (k: number): void => {
    if (!thing.alive) return; const w = Math.sin(k * Math.PI * 2);
    switch (play % 6) { case 0: thing.angle = w * 9; break; case 1: thing.y = -40 + Math.abs(w) * 46; break; case 2: thing.scaleY = 1 - 0.1 * Math.abs(w); thing.scaleX = 1 + 0.07 * Math.abs(w); break; case 3: thing.x = w * 70; break; case 4: thing.scaleX = Math.cos(k * Math.PI * 2); break; default: thing.y = -40 + Math.sin(k * Math.PI) * 60; thing.angle = k * 360; }
  };
  const nod = (q: Actor): void => { void s.run(0.7, (k) => { if (q.alive) q.angle = Math.sin(k * Math.PI * 2) * 7; }); };
  const show = async (): Promise<void> => {
    await s.wait(0.5); await pull(true); if (over) return; void walk(a, -390, 1); await walk(b, 390, 1.1); if (over) return;
    line(s.line(p.a), -268); nod(a); void s.run(1.6, act, 0.4); await s.wait(2.5); if (over) return; line(s.line(p.b), 268); nod(b); void s.run(1.6, act, 0.5); await s.wait(2.5); if (over) return;
    hear(c, 'applause', { volume: 0.55 }); void s.run(0.8, (k) => { for (const q of [a, b]) if (q.alive) { q.angle = 0; q.scaleY = 1 - 0.13 * Math.sin(k * Math.PI); } }); await s.wait(1); if (over) return; await pull(false); go();
  };
  void show(); await skip; music.stop(); const veil = s.box(0, 0, 2600, 1500, '#1c0f2e', Z.top - 1); veil.alpha = 0; await s.run(0.18, (k) => { veil.alpha = k; }); h.clear(); s.deep--; s.onBack = was; void s.run(0.25, (k) => { veil.alpha = 1 - easeOut(k); }).then(() => veil.kill());
}
