// The Last Night of Tallow Hollow, the game scene for two over the net. The picture, the buttons and the sounds are those
// of the game for one (play.ts); what differs is that nothing stops the night, that together.ts keeps both machines
// agreed, and that somebody who falls can be helped up. Every area is a round of the room.
//
// The host fetches the plan of an area from the platform and sends it to the friend as the first message of the round,
// so only the host needs to have come that far. A result counts for whoever the area is open to.

import type { Ctx } from '../../../engine/api/core';
import { net, type Peer, type Room } from '../../../engine/api/net';
import { Company } from './company';
import * as E from './effects';
import { Hands } from './hands';
import { Hud } from './hud';
import { L, Panel, prefsOf, Screen } from './kit';
import { CREAM, INK, PALE, W } from './look';
import { lay, numbers, PLACES } from './maps';
import { settings } from './menu';
import type { Tally } from './play';
import { alive, LEVEL, settled, still, World, type Event, type Plan, type Player } from './rules';
import { View } from './scene';
import { Ears } from './sounds';
import { begin, crowd, Together, type Kept } from './together';

/** What the host starts a round with. */
export interface Night { area: string; tally: Tally }
const STEP = 1 / 60;

export function pairScene(): { enter(ctx: Ctx, data?: unknown): Promise<void>; leave(): void; update(ctx: Ctx, dt: number): void } {
  let world: World, two: Together, ears: Ears, view: View, hud: Hud, company: Company, hands: Hands, s: Screen, night: Night;
  let room: Room | null = null;
  let mode: 'wait' | 'run' | 'note' | 'panel' | 'over' = 'wait', panel: Panel | null = null, hidden: Panel | null = null;
  let sign: ReturnType<Screen['sign']> | null = null;
  let wasCaught = false, pressedAt = -1, rest = 0, tired = 0, bossOn = false, begins = 0, saving = 0, shots = 0, walked = 0, there = false;
  let entered = 0, ready = false;
  /** Settled when the platform has heard that the way out was reached. */
  let told: Promise<void> = Promise.resolve();
  /** The dark at the way out. */
  let veil: ReturnType<Screen['box']> | null = null;

  const store = (ctx: Ctx): void => ctx.save.set('pair', two.keep());
  const total = (): Tally => ({ time: night.tally.time + world.s.time, kills: night.tally.kills + two.rested, deaths: night.tally.deaths + two.falls });
  const close = (): void => { panel?.close(); panel = null; };
  const leave = (ctx: Ctx): void => { ctx.save.set('pair', null); ctx.save.set('room', ''); net(ctx).room?.leave(); ctx.goto('title', 'home'); };

  const handle = (ctx: Ctx, e: Event): void => {
    ears.hear(e);
    view.on(e);
    if (e.t === 'hit') { const f = world.s.foes[e.foe]; hud.hit(e.head, !alive(f)); }
    else if (e.t === 'hurt') hud.wound(e.amount, e.x, e.z);
    else if (e.t === 'say') hud.say(e.line);
    else if (e.t === 'take') hud.tell(s.say(e.what, e.amount));
    else if (e.t === 'candle') { store(ctx); hud.tell(s.say('saved')); }
    else if (e.t === 'down') { if (mode === 'note') { close(); mode = 'run'; } }
    else if (e.t === 'locked') { const d = world.area.doors[e.door]; if (d.key === 'gun-pistol') hud.sayNow('unarmed'); else hud.tell(s.say(d.look === 'wax' ? 'needWax' : d.flags ? 'needFlag' : 'needKey')); }
    else if (e.t === 'note') {
      mode = 'note';
      panel = new Panel(s, 620, 460, '', 'paper');
      panel.text(0, 24, s.pick(world.area.notes[e.id]), 27, INK, 480);
      panel.text(0, -178, s.say('close') + s.key(), 26, INK);
      tired = 0.35;
    }
  };

  /** The menu. The night goes on behind it. */
  const pause = (ctx: Ctx): void => {
    if (mode === 'over' || mode === 'panel') return;
    close();
    hidden?.close(); hidden = null;
    mode = 'panel'; ctx.platform.mayLeave(true);
    ctx.input.capture(false);
    const p = (panel = new Panel(s, 560, 480, s.say('menu')));
    p.text(0, 108, s.say('goesOn'), 23, PALE, 460);
    p.button(0, 38, 360, 84, s.say('go'), 'red', 'go', () => { close(); resume(ctx); });
    p.button(0, -58, 360, 78, s.say('settings'), 'blue', 'settings', () => { close(); panel = settings(s, () => { hands.set = prefsOf(ctx); mode = 'run'; pause(ctx); }); });
    p.button(0, -148, 360, 78, s.say('leaveFriend'), 'blue', 'leave', () => leave(ctx));
  };
  const resume = (ctx: Ctx): void => { mode = 'run'; ctx.platform.mayLeave(false); hands.latch = true; wasCaught = false; ctx.input.capture(true); start(); };
  const start = (): void => {
    if (s.ctx.input.device !== 'keys') { mode = 'run'; return; }
    mode = 'wait'; pressedAt = -1;
    hidden = new Panel(s, 640, 120, '');
    hidden.sign(0, 0, s.say('click'), 30, CREAM);
  };

  const tell = async (ctx: Ctx, place: number): Promise<void> => { if (ctx.content.open('areas', place)) await ctx.content.result('areas', place, { won: true }); };
  /** The friend had opened this place and is gone, and it is not open to this player. */
  const stop = (ctx: Ctx): void => {
    mode = 'over'; ctx.input.capture(false); ctx.input.controls('none');
    close(); veil?.kill(); veil = null;
    const p = (panel = new Panel(s, 760, 360, ''));
    p.text(0, 50, s.say('notYours'), 25, CREAM, 620);
    p.button(0, -90, 340, 86, s.say('leave'), 'gold', 'leave', () => leave(ctx));
  };
  /** On to the next place: the one who leads the room fetches it, so it has to be open to him. */
  const onward = (ctx: Ctx, place: number, tally: Tally): void => {
    const next: Night = { area: PLACES[place + 1], tally: tally };
    if (!ctx.content.open('areas', place + 1)) stop(ctx);
    else if (!two.line || !room) ctx.goto('pair', next);
    else room.finish(next);
  };

  const finish = (ctx: Ctx): void => {
    mode = 'over';
    close(); hidden?.close(); hidden = null;
    ctx.input.capture(false);
    const won = world.s.over === 'won', t = total(), i = PLACES.indexOf(world.area.id);
    ctx.platform.event('level_end', { won: won, area: world.area.id, level: world.s.level, players: 2, time: Math.round(t.time) });
    ctx.save.set('pair', null);
    told = tell(ctx, i);
    if (!won) {
      // What one carries stays with this machine; the health of somebody who lay is made good by `begin`.
      ctx.save.set('pairKit', world.s.player);
      ctx.save.set('pairArea', Math.max(ctx.save.get('pairArea', 0), i + 1));
      const shade = (veil = s.box(0, 0, W, 720, '#07050d', L.panel + 5));
      shade.alpha = 0;
      ctx.audio.play('goal', { volume: 0.6 });
      void Promise.all([s.run(0.9, (k) => { shade.alpha = k; }), told]).then(() => { if (!two.line || two.lead) onward(ctx, i, t); });
      return;
    }
    hud.hush();
    ctx.audio.music(null, { fade: 1.2 });
    ctx.audio.play('win', { volume: 0.8 });
    ctx.save.set('won', Math.max(ctx.save.get('won', -1), world.s.level));
    ctx.save.set('room', '');
    ctx.time.after(2.6, () => {
      const p = (panel = new Panel(s, 760, 440, s.say('won')));
      p.text(0, 52, s.say('wonTwo'), 25, CREAM, 620);
      const clock = `${Math.floor(t.time / 60)}:${String(Math.floor(t.time % 60)).padStart(2, '0')}`;
      p.text(0, -36, s.say('tallyTwo', clock).replace('$', String(t.kills)).replace('%', String(t.deaths)), 23, PALE);
      p.button(0, -140, 340, 86, s.say('leave'), 'gold', 'leave', () => leave(ctx));
    });
  };

  return {
    async enter(ctx, data) {
      room = net(ctx).room;
      const round = room?.round ?? null;
      if (!round && !data) { ctx.goto('lobby'); return; }
      night = (round?.data ?? data) as Night;
      const turn = ++entered, place = PLACES.indexOf(night.area), was = ctx.save.get<Kept | null>('pair', null), kept = round && was?.at === round.at ? was : null;
      ready = false; panel = null; hidden = null; veil = null;
      if (kept) { settled(kept.state); settled(kept.mark); }
      s = new Screen(ctx);
      const wait = s.text(0, 0, s.say('connecting'), 28, PALE, L.hud);
      // Whatever the room tells while the plan is on its way must not get lost.
      const early: [deed: unknown, seat: number][] = [];
      let lost = false, asked = false, arrive: (plan: Plan | null) => void = () => undefined;
      const coming = new Promise<Plan | null>((done) => { arrive = done; });
      /** Fetches the plan and gives it to both. */
      const fetch = (): void => {
        if (asked) return;
        asked = true;
        if (!ctx.content.open('areas', place)) { arrive(null); return; }
        void ctx.content.get<Plan>('areas', place).then((plan) => { if (turn !== entered) return; if (room && round && !lost) room.send('area', plan); arrive(plan); });
      };
      let off = (): void => undefined;
      if (room && round) {
        room.on('area', (d) => arrive(d as Plan));
        off = room.on('d', (d, from: Peer) => { early.push([d, from.seat]); });
        room.onFinish((d) => { const n = d as Night; if (n?.area && room!.me.host) room!.start(n); });
        room.onStart(() => ctx.goto('pair'));
        room.onHost(() => {
          if (!ready) { if (room!.me.host) fetch(); return; }
          // The one who should have gone on is out: this one leads now.
          if (mode === 'over' && !world.s.over && room!.me.host && room!.phase === 'playing') { const t = total(); void told.then(() => { if (turn === entered) onward(ctx, place, t); }); }
        });
        room.onGone(() => { if (!ready) return; company.left = true; hud.tell(s.say('friendLeft'), 4); });
        room.onLine((l) => { if (l === 'lost') lost = true; if (!ready) { if (lost) fetch(); } else if (l !== 'back') hud.tell(s.say(l === 'lost' ? 'lineLost' : 'lineDown'), 4); });
        // After the page was opened again the plan comes once more with all that was said in the round.
        if (room.me.host && !kept) fetch();
      } else fetch();
      const [plan] = await Promise.all([coming, numbers(ctx)]);
      if (turn !== entered) return;
      wait.kill();
      if (!plan) { stop(ctx); return; }
      const area = crowd(lay(plan));
      world = new World(area, kept?.state ?? begin(area, LEVEL, room?.me.seat ?? 0, night.area === 'town' ? undefined : ctx.save.get<Player | null>('pairKit', null) ?? undefined), () => ctx.random.next());
      off();
      two = new Together(world, round && !lost ? room : null, round?.at ?? 0, kept);
      hands = new Hands(ctx, world, prefsOf(ctx));
      ears = new Ears(ctx, world);
      view = new View(ctx, s, area, world);
      view.company(two.mate);
      hud = new Hud(s, world, view, () => pause(ctx));
      company = new Company(s, world, two, view);
      two.again = () => { view.renew(); hud.hush(); company.night(); hud.tell(s.say('again'), 3); if (mode === 'note') { close(); mode = 'run'; } store(ctx); };
      begins = kept || !round ? 0 : round.at;
      if (room && round) store(ctx);
      ctx.audio.music(area.id, { volume: 0.38, fade: 1.5 });
      s.fx.emitter(E.motes, { x: 0, y: 0, rate: 3 });
      const title = (sign = s.sign(0, 185, s.say(area.id), 60, CREAM, L.hud + 3));
      void s.run(1, (k) => { title.alpha = 1 - k; }, 2.6).then(() => { if (title.alive) title.kill(); });
      ctx.input.capture(true);
      if (!kept) ctx.platform.event('level_start', { area: area.id, level: LEVEL, players: 2 });
      rest = 0; saving = 0; bossOn = false; wasCaught = false; shots = 0; walked = 0; there = false;
      ready = true;
      start();
      for (const [deed, seat] of early) two.hears(deed, seat);
      view.update(0, false, false);
    },
    leave() { entered++; ready = false; },
    update(ctx, dt) {
      if (!ready) return;
      const input = ctx.input;
      hands.touch = input.device === 'touch';
      if (input.captured && !wasCaught) hands.latch = true;
      if (mode === 'wait') {
        const st = input.stick('move');
        if (input.pointer.pressed && pressedAt < 0) pressedAt = ctx.time.now;
        const finger = pressedAt >= 0 && ctx.time.now - pressedAt > 0.5 && !input.captured;
        if (input.captured || finger || Math.hypot(st.x, st.y) > 0.3) { mode = 'run'; hands.latch = true; hidden?.close(); hidden = null; }
      }
      if (wasCaught && !input.captured && mode === 'run') { wasCaught = false; pause(ctx); }
      wasCaught = input.captured;
      if (input.pressed('menu')) { if (mode === 'panel') { close(); resume(ctx); } else pause(ctx); }
      if (mode === 'note') {
        tired -= dt;
        if (tired <= 0 && (input.pressed('use') || input.pressed('fire') || input.pointer.pressed)) { close(); mode = 'run'; hands.latch = true; }
      }
      if (mode === 'run') hands.read(dt);
      const waits = !!room && room.now() < begins;

      if (mode !== 'over' && !waits) {
        two.lamp = mode === 'run' && hands.lamp && world.s.player.hp > 0;
        two.update(dt, mode === 'run' && input.down('use'));
        if (two.near) hands.wish.use = false;
        rest = Math.min(rest + dt, 0.1);
        while (rest >= STEP && !world.s.over && !two.over) {
          rest -= STEP;
          world.step(STEP, mode === 'run' ? hands.wish : still());
          hands.done();
        }
        const list = world.events;
        world.events = [];
        for (const e of list) handle(ctx, e);
        if (world.s.over || two.over) finish(ctx);
        saving += dt;
        if (saving > 0.5 && !world.s.over && !two.over) { saving = 0; if (two.line) store(ctx); }

        const up = mode === 'run' && world.s.player.hp > 0, m = two.mate;
        ears.update(dt, up ? hands.walks : 0, hands.wish.run, two.lamp);
        if (m.here && !there) { shots = m.shots; walked = m.walked; }
        there = m.here;
        if (m.shots > shots) ears.friend(m.gun === 1 ? 'coach' : 'pistol', m.x, m.z);
        shots = m.shots;
        if (m.walked - walked > 1.9) { walked = m.walked; ears.friend('step', m.x, m.z); }
        const boss = world.s.foes.find((f) => f.kind === 'chandler'), awake = !!boss && boss.state !== 'idle' && alive(boss);
        if (awake !== bossOn && !(boss && !alive(boss))) { bossOn = awake; ctx.audio.music(awake ? 'boss' : world.area.id, { volume: 0.4, fade: 1 }); }
      } else if (mode === 'over' && !world.s.over) two.update(dt, false);
      view.update(dt, hands.set.bob, mode === 'run' && hands.wish.fire && world.s.player.hp > 0);
      hud.quiet = company.busy;
      hud.sync(dt, hands.touch);
      company.sync(dt);
      if (sign?.alive) sign.y = hands.touch ? 40 : 185;
    },
  };
}
