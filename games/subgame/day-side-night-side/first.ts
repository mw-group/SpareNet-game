// The first short day: a table with a leg missing, a log that is too short, a dusk that comes only once so fast, and what lies on the
// table when it is over. Nobody is seen; but somebody has been there.
import type { Actor, Ctx } from '../../../engine/api/core';
import { pic, prepare } from './art';
import { Hands, Hint, View } from './field';
import { add, gap, idle, len, mod, near, newWorld, step, type World } from './planet';
import { hear, tune } from './sounds';
import { load, store } from './store';
import { H, say } from './words';

const TAB = 42, LOG = 35;
export class First {
  private w: World; private v: View; private hands: Hands; private hint: Hint; private at: 'walk' | 'carry' | 'short' | 'dusk' | 'night' | 'dawn' | 'cup' | 'end' = 'walk'; private t = 0; private knocks = 0; private lamp: Actor | null = null; private shown = false; private far = 0;
  constructor(private ctx: Ctx) {
    const w = (this.w = newWorld()); w.mini = { L: 100, T: 100 }; w.work = 99; w.slots = []; w.sources = []; w.things = []; w.stop = true; w.people[0].s = 31.5; w.people[1].s = 80; w.D = 12; add(w, 'log', LOG, 0.4); this.v = new View(ctx, w); this.v.cam = 36; this.hands = new Hands(ctx, 1); this.hint = new Hint(ctx); tune(ctx, load(ctx).sound, 'day'); hear(ctx, 'page'); this.view(0); void prepare(ctx, ['p-day-a', 'p-day-b', 'p-day-up', 'p-day-stand~n', 'w-table-2~n', 't-lame~n', 'm-log~n', 'm-cup', 'tree-0~n', 'tree-1~n', 'tree-2~n', 'hut~n']);
  }
  private view(dt: number): void {
    const { v, w, ctx } = this, me = w.people[0], t = w.still, busy = this.at === 'dusk' || this.at === 'night' || this.at === 'dawn'; v.cam += (gap(w, v.cam, busy ? TAB : (me.s + TAB) / 2) || 0) * Math.min(1, dt * 3); v.ground(); v.country(); const mended = this.at === 'dawn' || this.at === 'cup' || this.at === 'end' || (this.at === 'night' && this.t > 3.4); v.show('tab', mended ? 'w-table-2' : 't-lame', TAB, 0.62); for (const o of w.things) v.show('t' + o.id, 'm-' + o.kind, o.s, o.y, { k: o.kind === 'cup' ? 0.62 : 0.82, up: o.kind === 'cup' ? 74 : 0, layer: o.kind === 'cup' ? 40 : undefined });
    if (this.at !== 'night') { const img = 'p-day-' + (me.hands.length ? 'up' : Math.abs(me.vx) > 0.4 ? (Math.floor(t * 6) % 2 ? 'a' : 'b') : 'stand'); v.show('ring', 'me', me.s, me.y, { flat: true, layer: 11, up: 2 }); v.show('p', img, me.s, me.y, { face: me.face }); me.hands.forEach((k, i) => v.show('h' + i, 'm-' + k, me.s, me.y, { up: 126, k: 0.68, layer: 45 })); }
    const to = this.at === 'walk' ? { s: LOG, y: 0.4, up: 110 } : this.at === 'carry' ? { s: TAB, y: 0.62, up: 160 } : this.at === 'cup' ? { s: TAB, y: 0.62, up: 180 } : null; if (to) v.show('fing', 'finger', to.s, to.y, { flat: true, up: to.up + Math.sin(t * 5) * 10, layer: 68, keep: true }); v.done(); void ctx;
  }
  update(dt: number): void {
    const { ctx, w } = this, me = w.people[0]; dt = Math.min(dt, 0.05); this.t += dt; const go = (at: First['at']): void => { this.at = at; this.t = 0; this.shown = false; }; const walks = this.at === 'walk' || this.at === 'carry' || this.at === 'cup'; let h = this.hands.read(); if (walks) this.hands.stroll(h, this.v, me, [...w.things.filter((q) => q.kind === 'log'), { s: TAB, y: 0.62 }], dt); if (this.at === 'walk') this.hands.show(dt); const n = near(w, me), close = Math.abs(gap(w, me.s, TAB)) < 2.6;
    if (this.at === 'walk' || this.at === 'carry' || this.at === 'cup') { h.work = h.down = false; if ((me.s < 27 && h.x < 0) || (me.s > 52 && h.x > 0)) h.x = 0; } else h = { ...idle(), chalk: false };
    if (this.at === 'walk') { this.hint.set(say(ctx, n.thing ? H.take : ctx.input.device === 'touch' ? H.walkT : H.walk)); if (me.hands.includes('log')) { hear(ctx, 'take'); go('carry'); } }
    else if (this.at === 'carry') { this.far -= dt; this.hint.set(say(ctx, this.far > 0 ? H.near : H.leg)); if (h.take) { h.take = false; if (close) { me.hands = []; add(w, 'log', TAB + 0.35, 0.36); hear(ctx, 'put'); go('short'); } else { hear(ctx, 'no', 0.6); this.far = 1.8; } } }
    else if (this.at === 'short') { this.hint.set(say(ctx, H.short)); if (this.t > 2.4) { hear(ctx, 'dusk'); go('dusk'); } }
    else if (this.at === 'dusk') { this.hint.set(say(ctx, H.dusk)); w.D += dt * 4.4; h.x = this.t > 0.8 ? 1 : 0; if (w.D > TAB + 13) { tune(ctx, load(ctx).sound, 'night', 2); go('night'); } }
    else if (this.at === 'night') { this.hint.set(''); w.D += dt * 2; const k = [1.2, 1.9, 2.6, 3.4][this.knocks]; if (k !== undefined && this.t > k) { this.knocks++; hear(ctx, this.knocks > 3 ? 'part' : 'knock'); this.v.spark('spark', TAB, 0.6, 4); if (this.knocks === 1) { this.lamp = ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'disc'), size: { width: 420, height: 420 }, layer: 12 }); this.lamp.alpha = 0.45; } } if (this.lamp?.alive) { this.lamp.x = this.v.at(TAB) * 56; this.lamp.y = -60; if (this.t > 4.6) { this.lamp.kill(); this.lamp = null; } } if (this.t > 5.4) { w.things = []; add(w, 'cup', TAB, 0.62); w.D = TAB - 15 + len(w) / 2; me.s = mod(TAB - 16, len(w)); me.face = 1; hear(ctx, 'dawn'); tune(ctx, load(ctx).sound, 'day', 2); go('dawn'); } }
    else if (this.at === 'dawn') { w.D += dt * 4.6; h.x = this.t > 1 ? 1 : 0; if (gap(w, me.s, TAB) < 3.4 || this.t > 9) go('cup'); }
    else if (this.at === 'cup') { this.far -= dt; this.hint.set(say(ctx, this.far > 0 ? H.near : H.who)); if (h.take) { h.take = false; if (close) { w.things = []; hear(ctx, 'cup'); go('end'); } else this.far = 1.8; } }
    else { this.hint.set(say(ctx, H.who2)); if (this.t > 3 && !this.shown) { this.shown = true; const k = load(ctx); k.w = newWorld(); k.side = 0; store(ctx, k); ctx.goto('field', { mode: 'play' }); return; } }
    if (this.at === 'dawn' && w.things.length) for (const o of w.things) o.t = 0; const p = w.people[0]; if (this.at === 'dusk' || this.at === 'dawn') p.nap = 0; step(w, dt, [h, null], () => ctx.random.next()); this.hands.on = this.at === 'walk' || this.at === 'carry' || this.at === 'cup'; const hot = this.at === 'walk' ? !!n.thing : close; this.hands.dress([this.at === 'carry' ? 'm-log' : this.at === 'cup' ? 'm-cup' : n.thing ? 'm-log' : 'i-hand'], [hot], this.at === 'carry'); this.view(dt);
  }
}
