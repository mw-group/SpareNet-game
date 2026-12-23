// The Last Night of Tallow Hollow, what the game for two shows over the stage beside the usual: how the friend is and
// where, help for somebody who has fallen, waiting for each other at the way out, and a line that went silent.

import type { Actor } from '../../../engine/api/core';
import type { Bar } from '../../../engine/api/skin';
import { L, type Screen } from './kit';
import { CREAM, GOLD, H, PALE, W } from './look';
import { EYE, type World } from './rules';
import type { View } from './scene';
import type { Together } from './together';

/** LOW is where messages stand: under the middle, so that they hide neither the friend nor the dead. */
const LEFT = -W / 2, TOP = H / 2, LOW = -140;

export class Company {
  private s: Screen;
  private world: World;
  private two: Together;
  private view: View;
  private name: Actor;
  private life: Bar;
  private mark: Actor;
  private far: Actor;
  private cry: Actor;
  private big: Actor;
  private small: Actor;
  private back: Actor;
  private help: Bar;
  private shade: Actor;
  private dark = 0;
  /** The friend has left for good. */
  left = false;

  constructor(s: Screen, world: World, two: Together, view: View) {
    this.s = s; this.world = world; this.two = two; this.view = view;
    const t = L.hud + 2;
    this.name = s.left(LEFT + 26, TOP - 190, s.say('friend'), 23, PALE, t);
    this.life = s.skin.bar({ x: LEFT + 206, y: TOP - 190, width: 130, height: 18, value: 1, layer: t });
    this.mark = s.box(0, 0, 12, 12, '#7fd8cf', t, 6);
    this.far = s.text(0, 0, '', 22, '#a9ece4', t);
    this.cry = s.text(0, 0, s.say('needsHelp'), 25, '#ff9a86', t);
    this.back = s.skin.panel({ x: 0, y: LOW, width: 640, height: 116, style: 'bar', layer: L.hud });
    this.big = s.sign(0, LOW + 20, '', 36, CREAM, t);
    this.small = s.text(0, LOW - 24, '', 24, GOLD, t);
    this.help = s.skin.bar({ x: 0, y: LOW + 78, width: 320, height: 22, value: 0, layer: t });
    this.shade = s.box(0, 0, W, H, '#07050d', L.shade);
    this.shade.alpha = 0;
  }
  /** Whether a message stands where the hud would put its own. */
  get busy(): boolean { return this.back.visible; }
  /** Dark for a moment: both begin again from the candle. */
  night(): void { this.dark = 1; }

  sync(dt: number): void {
    const { s, two, world, view } = this, m = two.mate, p = world.s.player, touch = s.ctx.input.device === 'touch';
    this.dark = Math.max(0, this.dark - dt * 0.7);
    this.shade.alpha = Math.min(1, this.dark * 1.5);
    this.shade.visible = this.dark > 0;
    s.set(this.name, s.say(m.here ? 'friend' : two.line && !this.left ? 'friendAway' : 'alone'));
    this.life.actor.visible = m.here;
    this.life.value = Math.max(0.001, m.hp / 100);

    // Where the friend is, when he is not right in front of one's eyes.
    const d = Math.hypot(m.x - p.x, m.z - p.z), at = m.here ? view.stage.toScreen(m.x, m.hp > 0 ? 2.1 : 1.2, m.z) : null;
    const seen = !!at && Math.abs(at.x) < W / 2 - 40 && Math.abs(at.y) < H / 2 - 60, plain = d < 9 && m.hp > 0 && world.sees(p.x, p.z, m.x, m.z, EYE);
    this.mark.visible = seen && !plain; this.far.visible = seen && d > 4 && m.hp > 0; this.cry.visible = seen && m.hp <= 0 && !two.near;
    if (seen) { this.mark.x = this.far.x = this.cry.x = at.x; this.mark.y = at.y; this.far.y = this.cry.y = at.y + 22; s.set(this.far, Math.round(d) + ' m'); }

    let big = '', small = '', part = 0;
    if (p.hp <= 0) { big = s.say('fell'); small = s.say(m.here && m.hp > 0 ? (m.helps ? 'getsHelp' : 'waitHelp') : 'fromCandle'); }
    else if (two.near) { big = s.say(touch ? 'helpTouch' : 'helpUp') + s.key(); part = Math.max(0.001, two.help); }
    else if (two.silent > 3) { big = s.say('silent'); small = s.say('silentText'); }
    else if (world.leaving && m.here && !m.leaving) { big = s.say('waitFriend'); small = s.say(m.hp <= 0 ? 'friendLies' : 'together'); }
    s.set(this.big, big || ' '); s.set(this.small, small || ' ');
    this.big.visible = this.back.visible = big !== '';
    this.small.visible = small !== ''; this.big.y = LOW + (small ? 20 : 0);
    this.help.actor.visible = part > 0; this.help.value = part;
  }
}
