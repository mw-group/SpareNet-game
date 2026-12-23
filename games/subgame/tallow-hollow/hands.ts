// The Last Night of Tallow Hollow, from keys, mouse, thumbs or a gamepad to a wish for the rules, with the help in aiming
// for thumbs. Used by the game for one (play.ts) and the game for two (pair.ts).

import type { Ctx } from '../../../engine/api/core';
import type { Prefs } from './kit';
import { alive, FOES, ORDER, still, type Gun, type Wish, type World } from './rules';

const RAD = Math.PI / 180;

export class Hands {
  /** The fire button has to be let go first, because it closed a panel or caught the mouse. */
  latch = true;
  touch = false;
  wish: Wish = still();
  /** How far the stick is pushed. */
  walks = 0;
  set: Prefs;
  private ctx: Ctx;
  private world: World;
  constructor(ctx: Ctx, world: World, set: Prefs) { this.ctx = ctx; this.world = world; this.set = set; }

  read(dt: number): void {
    const { input } = this.ctx, w = this.wish, p = this.world.s.player, move = input.stick('move'), len = (this.walks = Math.hypot(move.x, move.y));
    this.touch = input.device === 'touch';
    if (!input.down('fire')) this.latch = false;
    const turn = this.set.turn * (this.near() ? 0.55 : 1);
    w.x = move.x; w.z = move.y;
    w.run = input.down('run') || (this.touch && len > 0.94);
    w.fire = input.down('fire') && !this.latch;
    w.pull ||= input.pressed('fire') && !this.latch;
    w.use ||= input.pressed('use'); w.reload ||= input.pressed('reload');
    w.yaw += input.look.x * turn; w.pitch += input.look.y * turn;
    ORDER.forEach((g, i) => { if (input.pressed('gun' + (i + 1))) w.gun = g; });
    const way = (input.pressed('swap') || input.pressed('wheel') ? 1 : 0) - (input.pressed('back') ? 1 : 0);
    if (way && p.guns.length > 1) { const own = ORDER.filter((g) => p.guns.includes(g)), i = own.indexOf(p.gun); w.gun = own[(i + way + own.length) % own.length] as Gun; }
    if (this.touch && this.set.help) this.pull(dt);
  }
  /** After a step: what was pressed counts once, what is held goes on. */
  done(): void { this.wish = { ...this.wish, yaw: 0, pitch: 0, pull: false, use: false, reload: false, gun: undefined }; }
  /** The lamp burns. */
  get lamp(): boolean { const p = this.world.s.player; return p.gun === 'arc' && this.wish.fire && p.ammo.arc > 0; }

  /** Someone is right in the cross-hair: turn slower there when playing with a thumb. */
  private near(): boolean { return this.touch && this.set.help && !!this.world.meet(this.world.aim(), 22).foe; }
  /** With a thumb the view is drawn gently toward someone who is almost in the cross-hair. */
  private pull(dt: number): void {
    const { world, wish } = this, p = world.s.player;
    if (!wish.fire || !p.guns.length) return;
    let best = 9, yaw = 0, pitch = 0;
    for (const f of world.s.foes) {
      const dx = f.x - p.x, dz = f.z - p.z, d = Math.hypot(dx, dz);
      if (!alive(f) || d > 20) continue;
      const a = (((Math.atan2(dx, dz) / RAD - p.yaw + 540) % 360) + 360) % 360 - 180;
      if (Math.abs(a) >= best || !world.sees(p.x, p.z, f.x, f.z)) continue;
      best = Math.abs(a); yaw = a; pitch = Math.atan2(FOES[f.kind].height * 0.72 - 1.6, d) / RAD - p.pitch;
    }
    if (best < 9) { const k = Math.min(1, dt * 5); wish.yaw += yaw * k; if (Math.abs(pitch) < 14) wish.pitch += pitch * k; }
  }
}
