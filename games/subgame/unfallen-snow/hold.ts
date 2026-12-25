// The Unfallen Snow: the last trial as it is seen. The rules are in holdrules.ts.
// The snow is above, the four stand below, and from every valley a red cord comes up and is tied to one of them.

import type { Actor } from '../../../engine/api/core';
import { holds } from './chapters';
import * as FX from './effects';
import { Hold, SAYS, TOP, TRIAL, type Helper } from './holdrules';
import { CREAM, easeOut, Figure, GOLD, Heap, HUE, INK, L, lengthOf, THREAD, type Stage } from './kit';
import { SIZES } from './look';
import { explain, halt } from './menu';
import { hear } from './sounds';
import { has, type Game } from './state';
import { VOWS_TEXT, type Line } from './words';

const PLACES = [-420, -140, 140, 420], WHO = ['iori', 'doran', 'piri', 'pell'], TALL = [220, 246, 216, 250], GROUND = -200;
const HELP: Line = [
  'A cord comes from everyone whose promise you have kept. Tie each to one of you, best where the snow is heaviest. It cannot be beaten. It only has to be held.',
  '約束を守ってもらった人たちから、ひもがとどく。四人のだれかに結ぼう。雪がいちばん重いところがいい。勝たなくていい。持ちこたえればいい。',
  '你们为谁兑现过承诺，谁的绳子就会来。把它系到四个人当中的一个身上，最好是雪最重的地方。不用打赢，撑住就行。'];
const TIE: Line = ['Whom do you tie it to?', 'だれに結ぶ？', '系到谁身上？'];
const PRESS: Line = ['Hold!', '持ちこたえる', '撑住！'];
const AGAIN: Line = ['Nobody has let go. Once more.', 'だれも、手をはなしていない。もう一度。', '谁也没有放手。再来一次。'];
const NOTES: Record<string, Line> = {
  whole: ['Nothing sinks', 'しずまない', '这次不下沉'],
  stand: ['Strength is shared', '力を分けあう', '力气分着用'],
  back: ['Stronger next time', '次は、強くなる', '下次更有力'],
  arrive: ['The snow rises', '雪が、上がる', '雪升回去一点'],
};
const found = (h: Helper): string => h.pic.filter((p) => SIZES[p])[0] ?? 'knot';
const came = (g: Game) => (when: string): boolean => holds(when, (f) => has(g, f));
/** Every picture the trial needs in this game. */
export const holdPics = (g: Game): string[] => ['x-snow', ...TRIAL.helpers.filter((h) => came(g)(h.when)).map(found)];

/** `leave` goes to the title; the trial then starts anew the next time. */
export async function hold(s: Stage, g: Game, leave: () => void): Promise<void> {
  for (let tries = 0; ; tries++) if (await new Trial(s, g, tries, leave).play()) return;
}

class Trial {
  private s: Stage; private g: Game; private h: Hold;
  private all = new Heap(); private strip = new Heap();
  private four: Figure[] = [];
  private snow!: Actor; private rope: Actor[] = []; private balls: Actor[] = []; private weights: Actor[] = []; private holding: Actor[] = [];
  /** Where the lower edge of the snow is, and how far it is pressed down for the moment. */
  private y = 0; private low = 0;
  private live = true;

  constructor(s: Stage, g: Game, tries: number, private leave: () => void) { this.s = s; this.g = g; this.h = new Hold(came(g), tries); this.y = this.edge() + 260; }
  private edge(): number { return 46 + (this.h.height / TOP) * 150; }

  async play(): Promise<boolean> {
    const { s, h } = this, was = { steer: s.steer, use: s.onUse, back: s.onBack, ground: s.onGround };
    s.deep++;
    s.steer = true;
    s.onUse = s.onGround = null;
    s.onBack = halt(s, this.all, this.leave);
    this.snow = this.all.add(s.pic('x-snow', 0, 700, L.fight, 1));
    for (let i = 0; i < 2; i++) this.rope.push(this.all.add(s.pic('cord', i ? 330 : -330, 0, L.fight + 2, 1.12)));
    this.all.add(s.box(0, -292, 1700, 156, '#1a242cf0', L.panel - 4));
    PLACES.forEach((x, i) => {
      const f = new Figure(s, 'h-' + WHO[i], TALL[i], L.fighter + 6);
      f.x = x; f.y = GROUND;
      this.four.push(f);
      // From the hands up to the snow.
      this.rope.push(this.all.add(s.box(x + 34, 0, 7, 100, THREAD, L.fighter + 2, 3)));
      this.balls.push(this.all.add(s.ctx.world.spawn({ x: x, y: 0, shape: { kind: 'circle', radius: 50, color: '#f7fbff' }, layer: L.fighter + 30 })));
      this.weights.push(this.all.add(s.text(x, 0, '', 30, INK, L.fighter + 31)));
      this.all.add(s.pic('knot', x - 70, GROUND + 22, L.fighter + 30, 0.86));
      this.holding.push(this.all.add(s.sign(x - 70, GROUND + 22, '', 27, CREAM, L.fighter + 31)));
    });
    let wait = 0;
    s.each((dt) => {
      this.y += (this.edge() - this.low - this.y) * Math.min(1, dt * 2.2);
      this.snow.y = this.y + 224;
      this.rope[0].y = this.rope[1].y = this.y + 8;
      PLACES.forEach((x, i) => {
        const r = this.rope[i + 2], from = GROUND + 128, to = this.y + 6;
        r.y = (from + to) / 2; r.scaleY = Math.max(0.02, (to - from) / 100);
        this.balls[i].x = this.weights[i].x = x - 26; this.balls[i].y = this.y - 14; this.weights[i].y = this.y - 13;
      });
      if ((wait -= dt) < 0) { wait = 0.3; s.fx.burst(FX.air.snow, s.ctx.random.range(-620, 640), this.y - 10, { layer: L.effect }); }
    }, () => this.live);
    this.count();
    await s.wait(1.6);
    if (!has(this.g, 'help:hold')) { this.g.flags['help:hold'] = 1; await explain(s, s.line(HELP)); }
    let end: boolean | null = null;
    while (end === null) {
      this.count();
      for (const who of h.coming()) await this.tie(who);
      await this.words();
      end = await this.press();
    }
    if (end) {
      hear(s.ctx, 'lift', { volume: 0.9 });
      for (const f of this.four) s.fx.burst(FX.kept, f.x, f.mid + 60);
      await s.wait(2.6);
    } else await this.again();
    this.live = false;
    for (const f of this.four) f.kill();
    this.all.clear();
    this.strip.clear();
    s.deep--;
    s.steer = was.steer; s.onUse = was.use; s.onBack = was.back; s.onGround = was.ground;
    return end;
  }

  /** The snow's weight and what holds against it, on every place. */
  private count(): void {
    const { h } = this;
    h.weight.forEach((n, i) => {
      const over = n > h.holding(i);
      this.weights[i].setText(String(n));
      this.balls[i].scaleX = this.balls[i].scaleY = 0.42 + n * 0.035;
      this.balls[i].alpha = over ? 1 : 0.55;
      this.holding[i].setText(String(h.holding(i)));
    });
  }

  /** Somebody has come: his cord is tied to one of the four. */
  private async tie(who: Helper): Promise<void> {
    const { s, h, strip } = this, pic = found(who), size = SIZES[pic], k = Math.min(134 / size[1], 170 / size[0]);
    strip.clear();
    hear(s.ctx, 'thread', { volume: 0.5 });
    const face = strip.add(s.pic(pic, -540, -290, L.panel, k)), name = s.line(who.name), line = s.line(who.say);
    const words = [strip.add(s.text(-440, -256, name, 26, GOLD, L.panel, 'left')), strip.add(s.text(-440, -304, line, Math.min(32, 640 / Math.max(1, lengthOf(line, 1))), CREAM, L.panel, 'left'))];
    const ask = strip.add(s.text(430, -290, s.line(TIE), 28, '#c9d2d6', L.panel));
    void s.run(0.35, (t) => { for (const a of [face, ...words, ask]) if (a.alive) a.alpha = t; });
    const need = h.weight.map((n, i) => n - h.holding(i)), worst = need.indexOf(Math.max(...need));
    let open = true;
    const to = await new Promise<number>((done) => {
      PLACES.forEach((x, i) => s.spot({ x: x, y: -30, w: 262, h: 360, layer: L.fighter, tag: 'place' + i, alive: () => open && this.live, go: () => { if (open) { open = false; done(i); } } }));
      if (s.ctx.input.device !== 'touch') s.lead('place' + worst);
    });
    s.at = null;
    // It comes up from below, out of the valley.
    const n = h.tied[to].length, x = PLACES[to] + (n % 2 ? 1 : -1) * (18 + 13 * Math.ceil(n / 2)), top = GROUND + 118, cord = this.all.add(s.box(x, -360, 5, 100, THREAD, L.fighter + 1, 2));
    hear(s.ctx, 'cordtight', { volume: 0.7 });
    h.tie(who, to);
    await s.run(0.35, (t) => { const long = (top + 360) * easeOut(t); cord.scaleY = Math.max(0.01, long / 100); cord.y = -360 + long / 2; });
    s.fx.burst(FX.kept, PLACES[to], top);
    this.count();
    await s.wait(0.25);
  }

  /** Before the snow presses, one of the four may say his words, once. */
  private async words(): Promise<void> {
    const { s, h, strip } = this;
    strip.clear();
    if (!h.over().some((n) => n > 0) || h.said.every((v) => v)) return;
    await new Promise<void>((done) => {
      SAYS.forEach((id, i) => strip.add(s.button({
        x: -515 + i * 246, y: -290, w: 238, h: 96, label: s.line(VOWS_TEXT[id][0]), note: s.line(NOTES[id]), size: 21, off: h.said[i], layer: L.panel, tag: 'say-' + id,
        go: () => { h.say(i); hear(s.ctx, 'vow', { volume: 0.8 }); void this.speak(i); strip.clear(); done(); },
      })));
      strip.add(s.button({ x: 512, y: -290, w: 210, h: 96, label: s.line(PRESS), red: true, layer: L.panel, tag: 'press', go: () => { strip.clear(); done(); } }));
      if (s.ctx.input.device !== 'touch') s.lead('press');
    });
    s.at = null;
    if (h.now) await s.wait(1.1);
  }
  private async speak(i: number): Promise<void> {
    const { s } = this, text = s.line(VOWS_TEXT[SAYS[i]][0]), w = lengthOf(text, 30) + 60, h = new Heap();
    const a = [h.add(s.box(PLACES[i] * 0.9, 62, w, 58, HUE[WHO[i]], L.effect + 12, 14)), h.add(s.text(PLACES[i] * 0.9, 63, text, 30, CREAM, L.effect + 13))];
    await s.run(0.15, (k) => a.forEach((v) => { v.alpha = k; }));
    await s.run(0.3, (k) => a.forEach((v) => { v.alpha = 1 - k; }), 1.3);
    h.clear();
  }

  private async press(): Promise<boolean | null> {
    const { s, h } = this, sinks = h.over().reduce((a, b) => a + b, 0);
    this.strip.clear();
    await s.wait(0.3);
    hear(s.ctx, 'snowpress', { volume: sinks ? 0.9 : 0.6 });
    this.low = 26;
    await s.wait(0.9);
    this.low = 0;
    const r = h.press();
    if (sinks) for (const f of this.four) s.fx.burst(FX.hit, f.x, this.y);
    await s.wait(0.9);
    return r;
  }

  /** It came down. Nobody is hurt, and everybody is still there. */
  private async again(): Promise<void> {
    const { s } = this, h = new Heap(), white = h.add(s.box(0, 0, 1700, 1000, '#e9f0f4', L.panel + 20));
    await s.run(1.2, (k) => { white.alpha = k; });
    h.add(s.text(0, 60, s.line(AGAIN), 34, INK, L.panel + 21));
    await new Promise<void>((done) => {
      h.add(s.button({ x: 0, y: -50, w: 260, h: 76, label: s.say('ok'), red: true, layer: L.panel + 21, tag: 'ok', go: () => done() }));
      if (s.ctx.input.device !== 'touch') s.lead('ok');
    });
    h.clear();
  }
}
