// The Last Night of Tallow Hollow, the game scene: buttons and mouse in, rules one step on, pictures and sounds out.

import type { Ctx } from '../../../engine/api/core';
import * as E from './effects';
import { Hud } from './hud';
import { L, Panel, prefsOf, Screen } from './kit';
import { CREAM, INK, PALE, W } from './look';
import { AREAS, areaOf } from './maps';
import { settings } from './menu';
import { alive, FOES, fresh, ORDER, still, TOUGH, World, type Event, type Gun, type Level, type State, type Wish } from './rules';
import { View } from './scene';
import { NOTES } from './words';

export interface PlayData { area?: string; level?: Level; from?: State['player']; saved?: State; tally?: Tally }
/** What is counted over all areas. */
export interface Tally { time: number; kills: number; deaths: number }
export interface Saved { state: State; tally: Tally }

const STEP = 1 / 60;
const RAD = Math.PI / 180;

export function playScene(): { enter(ctx: Ctx, data?: unknown): void; update(ctx: Ctx, dt: number): void } {
  let world: World, view: View, hud: Hud, s: Screen, tally: Tally, prefs = prefsOf;
  /** wait: until the first touch or click. note: a paper is held up. panel: a menu lies over the picture. */
  let mode: 'wait' | 'run' | 'note' | 'panel' | 'over' = 'wait', panel: Panel | null = null;
  let sign: ReturnType<Screen['sign']> | null = null;
  let touch = false, wasCaught = false, latch = false, pressedAt = -1, set = { turn: 1, bob: false, help: true };
  let rest = 0, tired = 0, steps = 0, reloadAt = -1, hum = 0, hidden: Panel | null = null;
  let pending: Wish = still();

  const sound = (ctx: Ctx, e: Event): void => {
    const p = world.s.player, near = (x: number, z: number): number => Math.max(0, 1 - Math.hypot(x - p.x, z - p.z) / 24);
    const at = (name: string, x: number, z: number, volume = 1): void => { const v = near(x, z) * volume; if (v > 0.03) ctx.audio.play(name, { volume: v, rate: ctx.random.range(0.94, 1.06) }); };
    const foe = 'foe' in e ? world.s.foes[e.foe] : null;
    if (e.t === 'shot') ctx.audio.play('shot-' + e.gun, { volume: 0.7, rate: ctx.random.range(0.97, 1.03) });
    else if (e.t === 'strike') ctx.audio.play('swing', { volume: 0.6 });
    else if (e.t === 'reload') ctx.audio.play('reload-' + e.gun, { volume: 0.7 });
    else if (e.t === 'swap' || e.t === 'loaded') ctx.audio.play('click', { volume: 0.5 });
    else if (e.t === 'hit') at(e.wax ? 'clink' : 'hit', e.x, e.z, 0.8);
    else if (e.t === 'wall') {
      if (/^(lantern|bell|lamppost)$/.test(e.what)) ctx.audio.play('clink', { volume: near(e.x, e.z) * 0.5, rate: e.what === 'bell' ? 0.5 : 0.85 });
      else if (e.prop >= 0 && world.area.props[e.prop].what in TOUGH) at('hit', e.x, e.z, 0.4);
    } else if (e.t === 'broke') { if (e.what === 'crate') at('crack', e.x, e.z, 0.7); }
    else if (e.t === 'crack') at('crack', foe!.x, foe!.z);
    else if (e.t === 'dead') at('melt', foe!.x, foe!.z, 0.8);
    else if (e.t === 'burst') at('burst', e.x, e.z);
    else if (e.t === 'splash') at('splash', e.x, e.z, 0.9);
    else if (e.t === 'throw') at('swing', e.x, e.z);
    else if (e.t === 'wake') at(foe!.kind === 'chandler' ? 'roar' : foe!.kind === 'drip' ? 'moan-high' : 'moan', foe!.x, foe!.z, 0.8);
    else if (e.t === 'rise') at('bubble', foe!.x, foe!.z, 0.8);
    else if (e.t === 'swing') at('swing', foe!.x, foe!.z, 0.7);
    else if (e.t === 'phase') ctx.audio.play('roar', { volume: 0.8 });
    else if (e.t === 'hurt') ctx.audio.play('hurt', { volume: 0.6 });
    else if (e.t === 'take') ctx.audio.play(e.what.startsWith('gun') || e.what.startsWith('key') ? 'find' : e.what === 'heal' ? 'heal' : 'take', { volume: 0.6 });
    else if (e.t === 'door') ctx.audio.play(world.area.doors[e.door].look === 'wax' ? 'melt' : world.area.doors[e.door].look === 'wood' ? 'door' : 'gate', { volume: 0.7 });
    else if (e.t === 'locked') ctx.audio.play('locked', { volume: 0.6 });
    else if (e.t === 'flag') ctx.audio.play(e.what.startsWith('valve') ? 'steam' : 'kindle', { volume: 0.7 });
    else if (e.t === 'candle') ctx.audio.play('kindle', { volume: 0.7 });
    else if (e.t === 'note') ctx.audio.play('paper', { volume: 0.6 });
    else if (e.t === 'goal') ctx.audio.play('goal', { volume: 0.4 });
  };

  const store = (ctx: Ctx): void => ctx.save.set('candle', { state: world.copy(), tally: tally } satisfies Saved);
  const total = (): Tally => ({ time: tally.time + world.s.time, kills: tally.kills + world.s.kills, deaths: tally.deaths });

  const handle = (ctx: Ctx, e: Event): void => {
    sound(ctx, e);
    view.on(e);
    if (e.t === 'hit') { const f = world.s.foes[e.foe]; hud.hit(e.head, !alive(f)); }
    else if (e.t === 'hurt') hud.wound(e.amount, e.x, e.z);
    else if (e.t === 'say') hud.say(e.line);
    else if (e.t === 'take') hud.tell(s.say(e.what, e.amount));
    else if (e.t === 'candle') { store(ctx); hud.tell(s.say('saved')); }
    else if (e.t === 'locked') { const d = world.area.doors[e.door]; if (d.key === 'gun-pistol') hud.sayNow('unarmed'); else hud.tell(s.say(d.look === 'wax' ? 'needWax' : d.flags ? 'needFlag' : 'needKey')); }
    else if (e.t === 'note') {
      mode = 'note';
      panel = new Panel(s, 620, 460, '', 'paper');
      panel.text(0, 24, s.pick(NOTES[e.id]), 27, INK, 480);
      panel.text(0, -178, s.say('close') + (touch ? '' : '   E'), 21, INK);
      tired = 0.35;
    }
  };

  const close = (): void => { panel?.close(); panel = null; };
  const retry = (ctx: Ctx): void => {
    const saved = ctx.save.get<Saved | null>('candle', null);
    const deaths = total().deaths + 1;
    if (saved) { saved.tally.deaths = deaths; ctx.save.set('candle', saved); ctx.goto('play', { saved: saved.state, tally: saved.tally } satisfies PlayData); } else ctx.goto('title');
  };
  const pause = (ctx: Ctx): void => {
    if (mode === 'over' || mode === 'panel') return;
    close();
    hidden?.close(); hidden = null;
    mode = 'panel';
    ctx.input.capture(false);
    const p = (panel = new Panel(s, 520, 520, s.say('paused')));
    const back = (): void => { close(); resume(ctx); };
    p.button(0, 82, 360, 84, s.say('go'), 'red', 'go', back);
    p.button(0, -12, 360, 78, s.say('settings'), 'blue', 'settings', () => { close(); panel = settings(s, () => { set = prefs(ctx); mode = 'run'; pause(ctx); }); });
    p.button(0, -102, 360, 78, s.say('again'), 'blue', 'again', () => retry(ctx));
    p.button(0, -192, 360, 78, s.say('leave'), 'blue', 'leave', () => ctx.goto('title'));
  };
  const resume = (ctx: Ctx): void => { mode = 'run'; latch = true; wasCaught = false; ctx.input.capture(true); if (!touch) begin(); };
  /** On a computer the mouse has to be caught by a click before one can look around. */
  const begin = (): void => {
    mode = 'wait'; pressedAt = -1;
    hidden = new Panel(s, 640, 120, '');
    hidden.sign(0, 0, s.say('click'), 30, CREAM);
  };

  const finish = (ctx: Ctx): void => {
    mode = 'over';
    ctx.input.capture(false);
    const t = total(), over = world.s.over;
    if (over === 'exit') {
      const next = AREAS[AREAS.findIndex((a) => a.id === world.area.id) + 1];
      const shade = s.box(0, 0, W, 720, '#07050d', L.panel + 5);
      shade.alpha = 0;
      ctx.audio.play('goal', { volume: 0.6 });
      void s.run(0.9, (k) => { shade.alpha = k; }).then(async () => { await ctx.platform.ads.break(); ctx.goto('play', { area: next.id, level: world.s.level, from: world.s.player, tally: t } satisfies PlayData); });
      return;
    }
    const won = over === 'won';
    hud.hush();
    ctx.audio.music(null, { fade: 1.2 });
    ctx.audio.play(won ? 'win' : 'lose', { volume: 0.7 });
    ctx.platform.event('level_end', { won: won, area: world.area.id, level: world.s.level, time: Math.round(t.time) });
    if (won) { ctx.save.set('candle', null); ctx.save.set('won', Math.max(ctx.save.get('won', -1), world.s.level)); }
    ctx.time.after(won ? 2.6 : 1.2, () => {
      const p = (panel = new Panel(s, 760, won ? 440 : 400, s.say(won ? 'won' : 'dead')));
      p.text(0, 52, s.say(won ? 'wonText' : 'deadText'), 25, CREAM, 620);
      if (won) {
        const clock = `${Math.floor(t.time / 60)}:${String(Math.floor(t.time % 60)).padStart(2, '0')}`;
        p.text(0, -36, s.say('tally', clock).replace('$', String(t.kills)).replace('%', String(t.deaths)), 23, PALE);
        p.button(0, -140, 340, 86, s.say('leave'), 'gold', 'leave', () => ctx.goto('title'));
      } else {
        p.button(-172, -100, 320, 86, s.say('again'), 'red', 'again', () => retry(ctx));
        p.button(172, -100, 320, 86, s.say('leave'), 'blue', 'leave', () => ctx.goto('title'));
      }
    });
  };

  return {
    enter(ctx, data) {
      const d = (data ?? {}) as PlayData, area = areaOf(d.saved?.area ?? d.area ?? 'town');
      s = new Screen(ctx);
      const state = d.saved ?? fresh(area, d.level ?? 1, d.from);
      tally = d.tally ?? { time: 0, kills: 0, deaths: 0 };
      world = new World(area, state, () => ctx.random.next());
      set = prefs(ctx);
      view = new View(ctx, s, area, world);
      hud = new Hud(s, world, view, () => pause(ctx));
      // The start of an area counts as a candle.
      if (!d.saved) store(ctx);
      const boss = world.s.foes.some((f) => f.kind === 'chandler' && f.state !== 'idle' && alive(f));
      ctx.audio.music(boss ? 'boss' : area.id, { volume: 0.4, fade: 1.5 });
      s.fx.emitter(E.motes, { x: 0, y: 0, rate: 3 });
      const title = (sign = s.sign(0, 185, s.say(area.id), 60, CREAM, L.hud + 3));
      void s.run(1, (k) => { title.alpha = 1 - k; }, 2.6).then(() => { if (title.alive) title.kill(); });
      ctx.input.capture(true);
      ctx.platform.event('level_start', { area: area.id, level: state.level });
      pending = still(); rest = 0; latch = true; wasCaught = false; panel = null; hidden = null;
      if (touch) mode = 'run'; else begin();
      view.update(0, false, false);
    },
    update(ctx, dt) {
      const input = ctx.input;
      if (input.captured) { touch = false; if (!wasCaught) latch = true; }
      if (mode === 'wait') {
        const s1 = input.stick('move');
        if (input.pointer.pressed && pressedAt < 0) pressedAt = ctx.time.now;
        // A click that does not catch the mouse is a finger.
        const finger = pressedAt >= 0 && ctx.time.now - pressedAt > 0.5 && !input.captured;
        if (input.captured || finger || Math.hypot(s1.x, s1.y) > 0.3) { if (finger) touch = true; mode = 'run'; latch = true; hidden?.close(); hidden = null; }
      }
      if (wasCaught && !input.captured && mode === 'run') { wasCaught = false; pause(ctx); }
      wasCaught = input.captured;
      if (input.pressed('menu')) { if (mode === 'panel') { close(); resume(ctx); } else pause(ctx); }
      if (mode === 'note') {
        tired -= dt;
        if (tired <= 0 && (input.pressed('use') || input.pressed('fire') || input.pointer.pressed)) { close(); mode = 'run'; latch = true; }
      }

      if (mode === 'run') {
        const move = input.stick('move'), len = Math.hypot(move.x, move.y), p = world.s.player;
        if (!input.down('fire')) latch = false;
        const turn = set.turn * (help() ? 0.55 : 1);
        pending.x = move.x; pending.z = move.y;
        pending.run = input.down('run') || (touch && len > 0.94);
        pending.fire = input.down('fire') && !latch;
        pending.pull ||= input.pressed('fire') && !latch;
        pending.use ||= input.pressed('use'); pending.reload ||= input.pressed('reload');
        pending.yaw += input.look.x * turn; pending.pitch += input.look.y * turn;
        ORDER.forEach((g, i) => { if (input.pressed('gun' + (i + 1))) pending.gun = g; });
        const way = (input.pressed('swap') || input.pressed('wheel') ? 1 : 0) - (input.pressed('back') ? 1 : 0);
        if (way && p.guns.length > 1) { const own = ORDER.filter((g) => p.guns.includes(g)), i = own.indexOf(p.gun); pending.gun = own[(i + way + own.length) % own.length] as Gun; }
        if (touch && set.help) pull(dt);

        // The rules always run in steps of a sixtieth, whatever the screen does.
        rest = Math.min(rest + dt, 0.1);
        while (rest >= STEP && mode === 'run') {
          rest -= STEP;
          world.step(STEP, pending);
          pending = { ...pending, yaw: 0, pitch: 0, pull: false, use: false, reload: false, gun: undefined };
          const list = world.events;
          world.events = [];
          for (const e of list) handle(ctx, e);
          if (world.s.over) finish(ctx);
        }
        // Steps on the ground, and the hum of the lamp.
        steps += len > 0.2 ? dt * (pending.run ? 2.9 : 2.1) : 0;
        if (steps >= 1) { steps -= 1; ctx.audio.play('step', { volume: 0.22, rate: ctx.random.range(0.9, 1.1) }); }
        hum -= dt;
        if (p.gun === 'arc' && pending.fire && p.ammo.arc > 0 && hum <= 0) { hum = 0.2; ctx.audio.play('arc', { volume: 0.35 }); }
        const boss = world.s.foes.find((f) => f.kind === 'chandler');
        if (boss && boss.state !== 'idle' && alive(boss) && reloadAt < 0) { reloadAt = 1; ctx.audio.music('boss', { volume: 0.45, fade: 1 }); }
        if (!boss || boss.state === 'idle') reloadAt = -1;
      }
      view.update(mode === 'run' || mode === 'over' ? dt : 0, set.bob, mode === 'run' && pending.fire);
      hud.sync(mode === 'run' || mode === 'over' ? dt : 0, touch);
      // On a phone what is said stands at the top, so the name of the place goes below it.
      if (sign?.alive) sign.y = touch ? 40 : 185;
    },
  };

  /** Someone is right in the cross-hair: turn slower there when playing with a thumb. */
  function help(): boolean { return touch && set.help && !!world.meet(world.aim(), 22).foe; }
  /** With a thumb the view is drawn gently toward someone who is almost in the cross-hair. */
  function pull(dt: number): void {
    const p = world.s.player;
    if (!pending.fire || !p.guns.length) return;
    let best = 9, yaw = 0, pitch = 0;
    for (const f of world.s.foes) {
      const dx = f.x - p.x, dz = f.z - p.z, d = Math.hypot(dx, dz);
      if (!alive(f) || d > 20) continue;
      const a = (((Math.atan2(dx, dz) / RAD - p.yaw + 540) % 360) + 360) % 360 - 180;
      if (Math.abs(a) >= best || !world.sees(p.x, p.z, f.x, f.z)) continue;
      best = Math.abs(a); yaw = a; pitch = Math.atan2(FOES[f.kind].height * 0.72 - 1.6, d) / RAD - p.pitch;
    }
    if (best < 9) { const k = Math.min(1, dt * 5); pending.yaw += yaw * k; if (Math.abs(pitch) < 14) pending.pitch += pitch * k; }
  }
}
