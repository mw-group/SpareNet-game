// The Last Night of Tallow Hollow, what lies over the stage while playing: health, goal, ammunition, cross-hair, Ada's voice.

import type { Actor } from '../../../engine/api/core';
import type { Bar } from '../../../engine/api/skin';
import { L, type Screen } from './kit';
import { CREAM, GOLD, H, PALE, RED, SIZES, W } from './look';
import { FOES, GUNS, LEVELS, mid, ORDER, type Gun, type World } from './rules';
import type { View } from './scene';
import { GOALS, RADIO } from './words';

const LEFT = -W / 2, TOP = H / 2;

export class Hud {
  private s: Screen;
  private world: World;
  private view: View;
  private life: Bar;
  private lifeText: Actor;
  private goal: Actor;
  private ammo: Actor;
  private clip: Actor;
  private icons = {} as Record<Gun, Actor>;
  private keys: Actor;
  private keyText: Actor;
  private cross: Actor[];
  private mark: Actor[];
  private marked = 0;
  private prompt: Actor;
  private promptBack: Actor;
  private hint = '';
  /** With two: something else stands where the prompts are. */
  quiet = false;
  private pointer: Actor;
  private pointerText: Actor;
  private voice: Actor[] = [];
  private face: Actor;
  private line: Actor;
  private up = false;
  private queue: string[] = [];
  private talk = 0;
  private notice: Actor;
  private noticeFor = 0;
  private edge: Actor;
  private hurt = 0;
  private hits: { a: Actor; from: [number, number]; t: number }[] = [];
  private boss: { bar: Bar; parts: Actor[] } | null = null;
  /** How to play, one thing after the other: walk, look around, fire once there is a gun, and the rest. */
  private how: Actor;
  private step = 1;
  private stepFor = 0;
  /** Degrees turned in all, however small each turn was. */
  private turned = 0;
  private from: [number, number, number, number];
  private plate: Actor;

  constructor(s: Screen, world: World, view: View, onPause: () => void) {
    this.s = s; this.world = world; this.view = view;
    const { x, z, yaw, guns } = world.s.player;
    this.from = [x, z, yaw, world.s.shots];
    // Whoever has a gun already knows how to play.
    if (guns.length) this.step = 5;
    const t = L.hud + 2;
    s.skin.panel({ x: LEFT + 176, y: TOP - 46, width: 316, height: 64, style: 'bar', layer: L.hud });
    s.pic('icon-heart', LEFT + 48, TOP - 46, t, 0.72);
    this.life = s.skin.bar({ x: LEFT + 178, y: TOP - 46, width: 190, height: 26, value: 1, layer: t });
    this.lifeText = s.sign(LEFT + 300, TOP - 45, '100', 25, CREAM, t);
    this.goal = s.left(LEFT + 26, TOP - 106, '', 27, CREAM, t);
    this.keys = s.pic('icon-key', LEFT + 44, TOP - 146, t, 0.72);
    this.keyText = s.left(LEFT + 72, TOP - 146, '', 25, GOLD, t);

    const menu = s.pic('btn-menu', W / 2 - 50, TOP - 48, t, 0.9);
    s.ctx.world.spawn({ x: menu.x, y: menu.y, tags: ['button', 'pause'] });
    menu.onTap(onPause);
    this.plate = s.skin.panel({ x: W / 2 - 236, y: TOP - 46, width: 272, height: 64, style: 'bar', layer: L.hud });
    for (const g of ORDER) this.icons[g] = s.pic('icon-' + g, W / 2 - 304, TOP - 45, t, g === 'coach' ? 0.54 : 0.62);
    this.clip = s.sign(W / 2 - 200, TOP - 44, '', 34, CREAM, t);
    this.ammo = s.sign(W / 2 - 146, TOP - 47, '', 22, PALE, t);

    // Four short lines round the middle; they turn red on someone who can be hit.
    this.cross = [[0, 13, 2.5, 10], [0, -13, 2.5, 10], [13, 0, 10, 2.5], [-13, 0, 10, 2.5]].map(([x, y, w, h]) => s.box(x, y, w, h, '#ffffff', t, 1));
    this.mark = [45, 135].map((angle) => { const a = s.box(0, 0, 26, 3, '#ffe2a0', t, 1); a.angle = angle; a.visible = false; return a; });
    this.promptBack = s.skin.panel({ x: 0, y: -150, width: 420, height: 58, style: 'bar', layer: L.hud });
    this.prompt = s.text(0, -149, '', 25, CREAM, t);
    this.pointer = s.box(0, 0, 13, 13, GOLD, L.hud, 2);
    this.pointer.angle = 45;
    this.pointerText = s.text(0, 0, '', 24, GOLD, L.hud);

    const [fw] = SIZES.ada;
    this.voice = [s.skin.panel({ x: 0, y: -TOP + 88, width: 780, height: 128, layer: L.hud }), (this.face = s.pic('ada', -326, -TOP + 88, t, 96 / fw)), s.left(-256, -TOP + 126, s.say('ada'), 21, GOLD, t), (this.line = s.left(-256, -TOP + 76, '', 23, CREAM, t, 596))];
    this.notice = s.text(0, 128, '', 26, CREAM, t);
    this.how = s.text(0, -215, '', 30, CREAM, t);
    this.edge = s.pic('vignette', 0, 0, L.hud - 1);
    this.edge.alpha = 0;
    this.sync(0, false);
  }

  say(line: string): void { for (const l of RADIO[line] ?? []) this.queue.push(this.s.pick(l)); }
  /** Words that answer what the player just did; not again while they are heard. */
  sayNow(line: string): void { if (this.talk <= 0) this.say(line); }
  /** Saved words are not said again after going back to a candle. */
  hush(): void { this.queue = []; this.talk = 0; }
  tell(text: string, seconds = 2.2): void { this.s.set(this.notice, text); this.noticeFor = seconds; }
  hit(head: boolean, dead: boolean): void { this.marked = dead ? 0.3 : 0.16; for (const m of this.mark) m.scaleX = m.scaleY = dead ? 1.35 : head ? 1.15 : 0.9; }
  wound(amount: number, x: number, z: number): void {
    this.hurt = Math.min(1, this.hurt + 0.3 + amount / 40);
    const a = this.s.box(0, 0, 74, 7, RED, L.hud + 2, 3);
    this.hits.push({ a: a, from: [x, z], t: 1.1 });
  }

  sync(dt: number, touch: boolean): void {
    const { s, world, view } = this, p = world.s.player, high = world.s.level;
    const hp = Math.ceil(p.hp);
    this.life.value = p.hp / 100;
    s.set(this.lifeText, String(hp));
    s.set(this.goal, s.pick(GOALS[world.s.goal]));
    this.keys.visible = this.keyText.visible = p.keys.length > 0;
    if (p.keys.length) s.set(this.keyText, p.keys.map((k) => s.say(k)).join('   '));
    const g = p.gun, has = p.guns.length > 0;
    this.plate.visible = has;
    for (const k of ORDER) this.icons[k].visible = has && k === g;
    s.set(this.clip, !has ? '' : g === 'arc' ? String(Math.ceil(p.ammo.arc)) : String(p.clip[g]));
    s.set(this.ammo, !has || g === 'arc' ? '' : '/ ' + p.ammo[g]);

    // The cross-hair opens with the spread of the gun.
    const aim = world.meet(world.aim(), GUNS[g].range), gap = g === 'coach' ? 30 : 12;
    this.cross.forEach((c, i) => { c.visible = has; c.alpha = aim.foe ? 1 : 0.72; if (i < 2) c.y = i ? -gap : gap; else c.x = i === 2 ? gap : -gap; });
    this.marked -= dt;
    for (const m of this.mark) m.visible = this.marked > 0;

    // What the use button would do.
    const at = world.reach();
    let hint = '';
    if (at?.door !== undefined) {
      const d = world.area.doors[at.door];
      hint = d.look === 'wax' ? s.say('needWax') : d.flags ? s.say('needFlag') : world.shut(d) ? s.say(d.key === 'gun-pistol' ? 'needGun' : 'needKey') : s.say('use') + s.key();
    } else if (at) {
      const what = world.area.items[at.item!].what;
      hint = s.say(what.startsWith('note') ? 'read' : what.startsWith('valve') ? 'turn' : 'light') + s.key();
    }
    if (hint !== this.hint) { this.hint = hint; s.set(this.prompt, hint); }
    this.prompt.visible = this.promptBack.visible = hint !== '' && !this.quiet;

    // Where to go: a small lozenge with the distance, not on the dark level.
    const goals = world.area.goals[world.s.goal] ?? [];
    let near: [number, number] | null = null, best = 1e9;
    for (const [x, z] of goals) {
      const i = world.area.items.findIndex((it) => it.x === x && it.z === z);
      if (i >= 0 && world.s.taken.includes(i)) continue;
      const d = Math.hypot(mid(x) - p.x, mid(z) - p.z);
      if (d < best) { best = d; near = [mid(x), mid(z)]; }
    }
    const to = near && high < 2 && best > 4 ? view.stage.toScreen(near[0], 1.9, near[1]) : null, seen = !!to && Math.abs(to.x) < W / 2 - 40 && Math.abs(to.y) < H / 2 - 110;
    this.pointer.visible = this.pointerText.visible = seen;
    if (seen) { this.pointer.x = this.pointerText.x = to!.x; this.pointer.y = to!.y; this.pointerText.y = to!.y - 24; s.set(this.pointerText, Math.round(best) + ' m'); }

    // Ada speaks one line after the other, long enough to read it.
    this.talk -= dt;
    if (this.talk <= 0 && this.queue.length) {
      const text = this.queue.shift()!;
      s.set(this.line, text);
      this.talk = 2.4 + text.length * (s.lang === 'en' ? 0.055 : 0.14);
      s.ctx.audio.play('radio', { volume: 0.45 });
    }
    const talking = this.talk > 0;
    // Below the middle a thumb would lie on it, so with touch it moves up.
    if (touch !== this.up) { this.up = touch; for (const v of this.voice) v.y += (touch ? 1 : -1) * (H - 288); }
    for (const v of this.voice) { v.visible = talking; v.alpha = Math.min(1, this.talk * 3); }
    this.noticeFor -= dt;
    this.notice.visible = this.noticeFor > 0;
    this.notice.alpha = Math.min(1, this.noticeFor * 2);
    this.teach(dt, touch, talking);

    // Red at the edges after a blow, and faintly while there is little life left.
    this.hurt = Math.max(0, this.hurt - dt * 0.9);
    this.edge.alpha = Math.max(this.hurt * 0.8, p.hp < 30 ? 0.35 : 0);
    this.hits = this.hits.filter((h) => {
      h.t -= dt;
      if (h.t <= 0) { h.a.kill(); return false; }
      const a = (Math.atan2(h.from[0] - p.x, h.from[1] - p.z) * 180) / Math.PI - p.yaw, r = (a * Math.PI) / 180;
      h.a.x = Math.sin(r) * 120; h.a.y = Math.cos(r) * 120; h.a.angle = -a; h.a.alpha = Math.min(0.85, h.t);
      return true;
    });

    const big = world.s.foes.find((f) => f.kind === 'chandler');
    if (big && big.state !== 'idle' && big.state !== 'puddle' && big.state !== 'dead') {
      const x = 0, y = TOP - 60;
      if (!this.boss) this.boss = { bar: s.skin.bar({ x: x, y: y, width: 420, height: 22, value: 1, color: RED, layer: L.hud + 2 }), parts: [s.sign(x, y + 28, s.say('chandler'), 24, GOLD, L.hud + 2)] };
      this.boss.bar.value = Math.max(0, big.hp / (FOES.chandler.hp * LEVELS[high].foe * world.big));
    } else if (this.boss) { this.boss.bar.remove(); for (const a of this.boss.parts) a.kill(); this.boss = null; }
  }

  /** The line at the bottom that teaches the controls. Each stays until it was done, and makes room for Ada. */
  private teach(dt: number, touch: boolean, talking: boolean): void {
    if (this.step > 4) { this.how.visible = false; return; }
    const { x, z, yaw, guns } = this.world.s.player, [fx, fz, turn, shots] = this.from;
    this.turned += Math.min(30, Math.abs(yaw - turn));
    this.from[2] = yaw;
    // With a gun in the hand it is time to say how it fires.
    if (guns.length && this.step < 3) { this.step = 3; this.stepFor = 0; }
    const done = this.step === 1 ? Math.hypot(x - fx, z - fz) > 1.5 : this.step === 2 ? this.turned > 40 : this.step === 3 ? this.world.s.shots > shots : this.stepFor > 7;
    const ready = this.step < 3 || guns.length > 0;
    if (ready && !(talking && !touch)) this.stepFor += dt;
    if (done && this.stepFor > 1.5) { this.step++; this.stepFor = 0; this.from = [x, z, yaw, this.world.s.shots]; }
    // On a phone every button carries its name.
    if (touch && this.step === 4) this.step = 5;
    this.how.visible = ready && this.step < 5 && !(talking && !touch) && !this.quiet;
    if (this.how.visible) { this.s.set(this.how, this.s.say((touch ? 'thumb' : this.s.ctx.input.device === 'pad' ? 'pad' : 'how') + this.step)); this.how.alpha = Math.min(1, this.stepFor * 2.5); }
  }
}
