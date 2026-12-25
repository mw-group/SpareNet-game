// Star Catcher, a night: catch what shines, dodge what burns, fill the picture in the sky.
import type { Actor, Ctx } from '../../engine/api/core';
import type { Emitter } from '../../engine/api/fx';
import * as FX from './effects';
import { clamp, CORAL, CREAM, easeIn, easeOut, GOLD, GREY, INK, L, Stage, TEAL } from './kit';
import { DUST } from './look';
import { Bear, Chart, endlessBest, hearts, openBook, openEndless, openNight, Panel, progress, scenery } from './pieces';
import { DASH_REST, GROUND, isStone, later, RADIUS, Sky, STEP, type Happening, type Kind, type Night, type Thing } from './rules';
import { hear } from './sounds';

const FACE: Record<Kind, string> = { star: 'star', comet: 'comet', plum: 'plum-star', heart: 'heart', gift: 'bubble', rock: 'rock', big: 'rock-big', fire: 'rock-fire', ice: 'rock-ice', pebble: 'pebble' };
const CHART = { x: 0, y: 318, r: 208 };

/** `no` 0 is the endless night; `night` is what the platform handed out for it. */
export interface PlayData { no: number; night: Night }
interface View { main: Actor; more: Actor[]; mark: Actor | null; tail: Emitter | null }

export function playScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), { no, night: first } = data as PlayData, free = no === 0;
  let night = first, round = 0;
  const again = (): void => ctx.goto('play', { no: no, night: first });
  const sky = new Sky(night, () => ctx.random.range(0, 1));
  const leave = (): void => { if (free) ctx.goto('title'); else openBook(ctx); };
  let leavePlace = scenery(s, night.place);
  let chart = new Chart(s, night, night.goal, CHART.x, CHART.y, CHART.r, L.chart);
  const bear = new Bear(s, 0);
  const calm = (): void => ctx.audio.music(night.place < 2 && !free ? 'night' : 'shower', { volume: 0.5, fade: 1.2 });
  calm();
  ctx.platform.event('level_start', { night: no });

  // ── the upper edge ──
  const showHearts = hearts(s);
  const score = s.sign(0, 632, '0', 50, CREAM, L.hud);
  const count = s.sign(0, 578, '', 34, GOLD, L.hud);
  s.icon('btn-pause', 296, 618, 1, L.hud, 'pause', () => pause());
  const chainText = s.sign(0, 0, s.say('chain', 2), 40, GOLD, L.fly);
  chainText.visible = false;

  // ── the lower edge: what helps now, and the dash ──
  const paw = s.pic('icon-dash', 286, -590, L.hud, 1.12);
  ctx.world.spawn({ x: 286, y: -590, tags: ['button', 'dash'] });
  const helpers = (['umbrella', 'lodestone', 'clock'] as const).map((name, i) => {
    const a = s.pic(name, -300 + i * 96, -590, L.hud, 0.9);
    a.alpha = 0;
    return { name, a };
  });
  const guide = s.text(-40, -590, '', 27, CREAM, L.hud);
  let taught = 0, dashed = false, ran = 0;

  let state: 'wait' | 'run' | 'end' = 'wait', panel: Panel | null = null, rest = 0, lit = 0, tapped = 0;
  const views = new Map<number, View>(), fires = new Map<number, Emitter>();
  let rush: Emitter | null = null;

  // ───────── panels ─────────
  const open = (p: Panel): Panel => { panel = p; return p; };
  const start = (): void => {
    const p = open(new Panel(s, 840, s.say('night', no) + '  ' + s.pick(night.name)));
    p.sign(0, 296, s.say('goal', night.goal), 38, CORAL);
    const goals = [s.say('medal1'), s.say('medal2'), s.say('medal3', night.chain)];
    const mine = progress(ctx).stars[no - 1] ?? 0;
    goals.forEach((g, i) => {
      const star = p.pic('star', -216, 226 - i * 54, 0.62);
      if (!((mine >> i) & 1)) star.alpha = 0.35;
      p.left(-180, 226 - i * 54, g, 27);
    });
    if (night.fresh) {
      const face: Record<string, string> = { dash: 'rock', comet: 'comet', big: 'rock-big', gift: 'bubble', wind: 'star', ice: 'rock-ice', plum: 'plum-star', fire: 'rock-fire' };
      p.pic(face[night.fresh], -206, 14, night.fresh === 'big' ? 0.68 : 1);
      if (night.fresh === 'gift') p.pic('umbrella', -206, 14, 0.62);
      p.text(56, 14, s.say('new-' + night.fresh), 28, INK);
    }
    p.text(0, night.fresh ? -134 : -40, s.say(ctx.input.device), 28, no > 3 ? GREY : INK);
    p.button(0, -312, 340, 104, s.say('go'), CORAL, 'go', () => { p.close(); begin(); });
  };
  const begin = (): void => { panel = null; state = 'run'; rest = 0; };
  /** Closes the pause panel, while it is open. */
  let goOn: (() => void) | null = null;
  const pause = (): void => {
    if (state !== 'run' || panel) return;
    const p = open(new Panel(s, 620, s.say('paused')));
    p.button(0, 130, 380, 104, s.say('resume'), CORAL, 'resume', () => goOn?.());
    goOn = () => { goOn = null; p.close(); panel = null; ctx.platform.mayLeave(false); };
    ctx.platform.mayLeave(true);
    p.button(0, 6, 380, 92, s.say('again'), TEAL, 'again', again);
    p.button(0, -110, 380, 92, s.say('back'), TEAL, 'back', leave);
    p.text(0, -226, s.say(ctx.input.device), 26, GREY);
  };

  const won = async (): Promise<void> => {
    state = 'end';
    clearSky();
    bear.show('cheer', 4);
    ctx.audio.music(null, { fade: 0.6 });
    hear(ctx, 'win', { volume: 0.8 });
    await s.run(0.8, () => undefined);
    s.fx.burst(FX.whole, CHART.x, CHART.y);
    await chart.join(1.5);
    if (free) { void onward(); return; }
    const got = sky.medals(), saved = progress(ctx), bits = got.reduce((sum, v, i) => sum + (v ? 1 << i : 0), 0);
    // The platform opens the next night; the stars stay on the device, for nights it took as won.
    const verdict = await ctx.content.result('nights', no - 1, { won: true });
    if (verdict.ok) { saved.stars[no - 1] = (saved.stars[no - 1] ?? 0) | bits; ctx.save.set('book', saved); }
    ctx.platform.event('level_complete', { night: no, score: sky.score, hits: sky.hits });
    await s.run(1, () => undefined);
    const p = open(new Panel(s, 1010, s.pick(night.name)));
    const small = new Chart(s, night, night.goal, 0, 240, 150, L.panel + 1, 0);
    small.dots.forEach((_, i) => small.light(i));
    void small.join(0, '#e0a63c');
    p.text(0, 24, night.tale ? s.pick(night.tale) : '', 31, INK);
    [s.say('medal1'), s.say('medal2'), s.say('medal3', night.chain)].forEach((g, i) => {
      const y = -92 - i * 58, star = p.pic('star', -216, y, 0.66);
      p.left(-176, y, g, 27, got[i] ? INK : GREY);
      star.alpha = got[i] ? 1 : 0.25;
      if (got[i]) void s.run(0.35, (k) => { if (star.alive) star.scaleX = star.scaleY = 1 + 0.4 * Math.sin(k * Math.PI); }, 0.35 + i * 0.3).then(() => hear(ctx, 'catch', { volume: 0.5, rate: 1 + i * 0.12 }));
    });
    const last = no === ctx.content.count('nights');
    if (last) p.button(0, -308, 380, 100, s.say('endless'), CORAL, 'next', () => openEndless(ctx));
    else if (verdict.reached >= no) p.button(0, -308, 380, 100, s.say('next'), CORAL, 'next', () => openNight(ctx, no + 1));
    p.button(-126, -424, 236, 84, s.say('again'), TEAL, 'again', again);
    p.button(126, -424, 236, 84, s.say('book'), TEAL, 'book', () => openBook(ctx));
  };

  /** The endless night: the finished picture sinks back into the sky and the next place comes. */
  const onward = async (): Promise<void> => {
    round++;
    const count = ctx.content.count('endless'), at = Math.min(count, round) - 1;
    const gone = s.run(0.8, (k) => { chart.fade(0.8 * (1 - k)); }, 0.5);
    await ctx.content.result('endless', at, { won: true });
    const [next, picture] = await Promise.all([ctx.content.get<Night>('endless', Math.min(count - 1, round)), ctx.content.get<Night>('endless', round % count), gone]);
    night = round < count ? next : later(next, count, picture, round);
    chart.kill();
    const old = leavePlace;
    leavePlace = scenery(s, night.place);
    old();
    chart = new Chart(s, night, night.goal, CHART.x, CHART.y, CHART.r, L.chart);
    lit = 0;
    s.shout(0, 40, s.pick(night.name), 54, CREAM, 0.9);
    sky.carryOn(night);
    showHearts(sky.hearts);
    calm();
    state = 'run';
  };

  const lost = async (): Promise<void> => {
    state = 'end';
    clearSky();
    bear.show('sit', 99);
    ctx.audio.music(null, { fade: 0.8 });
    hear(ctx, 'lose', { volume: 0.7 });
    const best = endlessBest(ctx), record = free && sky.score > best;
    // The best score and the ranking are kept by the platform.
    if (free) await ctx.content.result('endless', Math.min(ctx.content.count('endless') - 1, round), { won: false, score: sky.score, rank: sky.score });
    else await ctx.content.result('nights', no - 1, { won: false });
    ctx.platform.event('game_over', { night: no, score: sky.score, time: Math.round(sky.time) });
    await s.run(1.7, () => undefined);
    await ctx.platform.ads.break();
    const p = open(new Panel(s, 660, s.say('tired')));
    if (free) {
      p.sign(0, 178, s.say('score', sky.score), 52, CORAL);
      p.text(0, 104, record ? s.say('record') : s.say('best', best), 32, INK);
      p.text(0, 50, s.say('pictures', round), 28, GREY);
      if (record) hear(ctx, 'best', { volume: 0.6 });
    } else {
      p.sign(0, 176, sky.lights + ' / ' + night.goal, 54, CORAL);
      p.text(0, 90, s.say('tiredText'), 29, INK);
    }
    p.button(0, -70, 380, 104, s.say('again'), CORAL, 'again', again);
    p.button(-126, -196, 236, 84, s.say('back'), TEAL, 'back', leave);
    p.button(126, -196, 236, 84, s.say('ranking'), TEAL, 'ranking', () => ctx.platform.rank.show());
  };

  // ───────── things ─────────
  const show = (t: Thing): View => {
    const layer = t.kind === 'big' ? L.thing + 1 : L.thing, main = s.pic(FACE[t.kind], t.x, t.y, layer), more: Actor[] = [ctx.world.spawn({ x: t.x, y: t.y, tags: ['fall-' + t.kind] })];
    if (t.kind === 'gift') { const a = s.pic(t.gift!, t.x, t.y, layer - 0.5, 0.74); more.push(a); }
    // Where a stone will land: a soft shadow that grows. Stars have none.
    let mark: Actor | null = null;
    if (isStone(t.kind) && t.kind !== 'pebble') { mark = s.box(t.land, GROUND + 3, RADIUS[t.kind] * 2.3, 16, '#d8402e', L.shadow, 8); mark.alpha = 0; }
    const size = RADIUS[t.kind] * 2;
    const tail = t.kind === 'pebble' || t.kind === 'heart' || t.kind === 'gift' ? null
      : isStone(t.kind) ? s.fx.emitter(FX.tail(size, t.kind === 'ice'), { follow: main, dy: size * 0.3, rate: t.kind === 'big' ? 15 : 12, layer: L.thing - 1 })
        : s.fx.emitter(FX.trail(FX.HUE[t.kind]), { follow: main, dy: 14, rate: t.kind === 'comet' ? 28 : 9, layer: L.thing - 1 });
    return { main, more, mark, tail };
  };
  const drop = (id: number): void => {
    const v = views.get(id);
    if (!v) return;
    v.tail?.stop();
    for (const a of [v.main, ...v.more, v.mark]) if (a?.alive) a.kill();
    views.delete(id);
  };
  const clearSky = (): void => {
    for (const [id, v] of views) { s.fx.burst(FX.faded('#fff5e2'), v.main.x, v.main.y); drop(id); }
    sky.things = [];
    sky.flames = [];
    for (const f of fires.values()) f.stop();
    fires.clear();
  };
  const sync = (dt: number): void => {
    const here = new Set(sky.things.map((t) => t.id));
    for (const id of [...views.keys()]) if (!here.has(id)) drop(id);
    for (const t of sky.things) {
      let v = views.get(t.id);
      if (!v) { v = show(t); views.set(t.id, v); }
      v.main.x = t.x;
      v.main.y = t.y;
      for (const a of v.more) { a.x = t.x; a.y = t.y; }
      // It comes out of the haze under the counter, so that nothing passes over the numbers.
      const seen = clamp((560 - t.y) / 70, 0, 1);
      if (v.main.alpha !== seen) { v.main.alpha = seen; for (const a of v.more) a.alpha = seen; }
      if (v.tail) v.tail.on = seen > 0.5;
      if (isStone(t.kind)) v.main.angle -= dt * (t.kind === 'big' ? 14 : 40) * Math.sign(t.vx || 1) * (t.slide > 0 ? 0 : 1);
      else v.main.angle = 9 * Math.sin(t.t * 2.1 + t.sway);
      if (v.mark) {
        const k = clamp(1 - (t.y - GROUND) / 1100, 0, 1);
        v.mark.scaleX = 0.35 + 0.65 * k;
        v.mark.alpha = t.slide > 0 ? 0 : 0.2 + 0.55 * k;
      }
    }
    const burning = new Set(sky.flames.map((f) => f.id));
    for (const [id, e] of fires) if (!burning.has(id)) { e.stop(); fires.delete(id); }
    for (const f of sky.flames) if (!fires.has(f.id)) fires.set(f.id, s.fx.emitter(FX.flame, { x: f.x, y: GROUND + 12, rate: 16, layer: L.bear - 1 }));
  };

  /** A caught star flies from the basket to its place in the picture. */
  const sendUp = (x: number, y: number, n: number, color: string): void => {
    for (let i = 0; i < n && lit < chart.spots.length; i++) {
      const at = lit++, [tx, ty] = chart.spots[at], mine = chart;
      const a = s.pic('star', x, y, L.fly - 1, 0.5), way = tx > x ? 1 : -1;
      const glow = s.fx.emitter(FX.flight(color), { follow: a, rate: 26, layer: L.fly - 2 });
      a.alpha = 0;
      void s.run(0.75, (k) => {
        const e = k * k * (3 - 2 * k);
        a.alpha = Math.min(1, k * 6);
        a.x = x + (tx - x) * e - way * 90 * Math.sin(k * Math.PI);
        a.y = y + (ty - y) * easeOut(k);
        a.angle = -way * 60 * (1 - k);
        a.scaleX = a.scaleY = 1 - 0.25 * k;
      }, i * 0.12).then(() => {
        glow.stop();
        a.kill();
        if (mine !== chart) return;
        chart.light(at);
        s.fx.burst(FX.placed(color), tx, ty, { layer: L.chart + 1 });
        hear(ctx, 'link', { volume: 0.22 });
      });
    }
  };

  const tell = (n: Happening): void => {
    switch (n.e) {
      case 'catch': {
        const color = FX.HUE[n.kind], step = Math.min(8, n.chain - 1);
        // The pitch climbs a major scale while the chain grows.
        hear(ctx, 'catch', { volume: 0.55, rate: Math.pow(2, [0, 2, 4, 5, 7, 9, 11, 12, 12][step] / 12) });
        if (n.kind !== 'star') hear(ctx, 'comet', { volume: 0.5 });
        s.fx.burst(FX.caught(color, Math.min(5, n.chain)), n.x, GROUND + 160, { layer: L.effect });
        s.shout(n.x, GROUND + 252, '+' + n.points, 30 + Math.min(12, n.chain * 2), color, 0.2);
        bear.dip();
        if (Math.abs(sky.vx) < 200) bear.show('glad', 0.5);
        if (n.chain > 1) {
          chainText.setText(s.say('chain', n.chain));
          chainText.visible = true;
          void s.run(0.25, (k) => { chainText.scaleX = chainText.scaleY = 1 + 0.25 * Math.sin(k * Math.PI); });
        }
        sendUp(n.x, GROUND + 170, n.lights, color);
        break;
      }
      case 'heart': hear(ctx, 'heart', { volume: 0.6 }); showHearts(sky.hearts); s.fx.burst(FX.mended, n.x, GROUND + 100); break;
      case 'gift': hear(ctx, 'gift', { volume: 0.6 }); s.fx.burst(FX.popped, n.x, n.y); s.shout(0, -20, s.say(n.gift), s.lang === 'en' ? 34 : 40, CREAM, 1.1); break;
      case 'giftEnd': hear(ctx, 'gift-end', { volume: 0.4 }); break;
      case 'through': hear(ctx, 'through', { volume: 0.6 }); s.fx.burst(FX.through, n.x, n.y); s.shout(clamp(n.x, -200, 200), GROUND + 280, s.say('through') + ' +20', 32, GOLD, 0.35); break;
      case 'block': hear(ctx, 'block', { volume: 0.6 }); s.fx.burst(FX.popped, n.x, n.y + 60); break;
      case 'hurt': hear(ctx, 'hurt', { volume: 0.7 }); showHearts(sky.hearts); s.fx.burst(FX.bumped, n.x, n.y); bear.show('hurt', 0.7); bear.dip(1.6); break;
      case 'land': {
        const big = n.kind === 'big';
        if (n.kind === 'ice') { hear(ctx, 'ice', { volume: 0.45 }); s.fx.burst(FX.icy, n.x, GROUND + 20); }
        else {
          hear(ctx, big ? 'land-big' : n.kind === 'fire' ? 'fire' : 'land', { volume: big ? 0.6 : n.kind === 'pebble' ? 0.14 : 0.32 });
          s.fx.burst(FX.landed(big ? 1.9 : n.kind === 'pebble' ? 0.5 : 1, DUST[night.place]), n.x, GROUND + 8);
        }
        break;
      }
      case 'lost': if (n.kind !== 'gift' && n.kind !== 'heart') hear(ctx, 'drop', { volume: 0.3 }); s.fx.burst(FX.faded(FX.HUE[n.kind]), n.x, GROUND + 16); break;
      case 'dash': dashed = true; hear(ctx, 'dash', { volume: 0.5 }); break;
      case 'shower': hear(ctx, 'warn', { volume: 0.6 }); s.shout(0, 60, s.say('shower'), 44, CREAM, 1.7); if (night.place < 2 && !free) ctx.audio.music('shower', { volume: 0.5, fade: 0.8 }); break;
      case 'showerEnd': calm(); break;
      case 'chainEnd': void s.run(0.3, (k) => { chainText.alpha = 1 - k; }).then(() => { chainText.visible = sky.chain > 1; chainText.alpha = 1; }); break;
      case 'won': void won(); break;
      case 'over': void lost(); break;
    }
  };

  // ───────── the clockwork ─────────
  /** Which finger leads the bear, and where bear and finger were when it came down. */
  let lead: { id: number; from: number; bear: number; t: number; far: number } | null = null;
  const wish = (dt: number): { move: number; to: number | null; dash: number } => {
    const input = ctx.input, st = input.stick('move');
    let dash = input.pressed('dash') ? 2 : 0;
    if (tapped) { dash = tapped; tapped = 0; }
    for (const f of input.pointers) {
      if (f.pressed && f.y < 540) {
        // The badge dashes the way the bear looks; a second finger dashes to its own side at once.
        if (Math.hypot(f.x - 286, f.y + 590) < 74) dash = 2;
        else if (lead) dash = f.x < sky.x ? -1 : 1;
        else lead = { id: f.id, from: f.x, bear: sky.x, t: 0, far: 0 };
      } else if (lead?.id === f.id) {
        lead.t += dt;
        lead.far = Math.max(lead.far, Math.abs(f.x - lead.from));
        if (!f.down) { if (lead.t < 0.25 && lead.far < 22) dash = lead.from < sky.x ? -1 : 1; lead = null; }
      }
    }
    if (lead && !input.pointers.some((f) => f.id === lead!.id)) lead = null;
    const finger = lead && input.pointers.find((f) => f.id === lead!.id);
    let to: number | null = null;
    if (lead && finger && (lead.far >= 10 || lead.t > 0.25)) {
      to = clamp(lead.bear + (finger.x - lead.from) * 1.3, -302, 302);
      // A finger beyond the edge does not have to come all the way back.
      if (Math.abs(lead.bear + (finger.x - lead.from) * 1.3) > 302) { lead.bear = to; lead.from = finger.x; }
    }
    return { move: Math.abs(st.x) > 0.15 ? st.x : 0, to: Math.abs(st.x) > 0.15 ? null : to, dash };
  };

  const teach = (dt: number): void => {
    if (taught > 1) return;
    ran += Math.abs(sky.vx) * dt;
    taught += (dashed && ran > 500) || sky.time > 26 ? dt : 0;
    const free3 = !sky.umbrella && !sky.lodestone && !sky.clock;
    guide.visible = no <= 2 && free3;
    guide.setText(s.say(ctx.input.device));
    guide.alpha = clamp(1 - taught, 0, 1);
  };

  let left = 0;
  s.each((dt) => {
    if (ctx.input.pressed('pause')) { if (goOn) goOn(); else pause(); }
    s.menus = !!panel;
    if (state === 'run' && !panel) {
      if (rest < 1) { rest += dt; }
      const w = wish(dt);
      left = Math.min(0.1, left + dt);
      while (left >= STEP && !sky.done) { left -= STEP; sky.step(w); w.dash = 0; }
      if (w.dash) tapped = w.dash;
      teach(dt);
      for (const n of sky.news.splice(0)) tell(n);
      if (state === 'run') sync(dt);
    }
    const quiet = state !== 'run' || !!panel;
    bear.at(sky.x, GROUND, quiet ? 0 : sky.vx, sky.face, dt, !quiet && sky.dash > 0, sky.done ? 0 : sky.safe);
    if (sky.dash > 0 && !rush && !quiet) rush = s.fx.emitter(FX.rush, { follow: bear.body, rate: 45, layer: L.bear - 1, angle: sky.face > 0 ? 90 : -90 });
    else if (sky.dash <= 0 && rush) { rush.stop(); rush = null; }
    score.setText(String(sky.score));
    count.setText(`${sky.lights} / ${night.goal}`);
    chainText.x = clamp(sky.x, -250, 250);
    chainText.y = GROUND + 196;
    const k = 1 - sky.rest / DASH_REST;
    paw.alpha = 0.35 + 0.65 * easeIn(k);
    paw.scaleX = paw.scaleY = 0.88 + 0.12 * k;
    for (const h of helpers) {
      const v = h.name === 'umbrella' ? (sky.umbrella ? 1 : 0) : Math.min(1, sky[h.name] / 1.5);
      h.a.alpha += (v - h.a.alpha) * Math.min(1, dt * 8);
    }
  });
  if (free) { state = 'run'; s.shout(0, 40, s.say('endless'), 54, CREAM, 0.9); } else start();
}
