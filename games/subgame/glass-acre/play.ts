// The player's hands: tools, tray, cursor, what is announced, pause. The rules of the world are in box.ts.
import type { Actor, Ctx } from '../../../engine/api/core';
import { BEASTS, HOME, HOMES } from './beings';
import { BookPanel } from './book';
import { Box, type Home, type Hour, type Kept } from './box';
import { AIR, EARTH, H, SAND, STONE, W, WATER } from './ground';
import { FLOOR, PAL, TOP, cx, cy, px, py } from './look';
import { Panel, plate, still, type Button } from './panel';
import { hear } from './sounds';
import { Pouring } from './pouring';
import { View } from './view';
import { BEASTS_T, GUIDE, HELP, HOURS, KEYS, TOOLS_T, UI, type Lang } from './words';

type Tool = 'earth' | 'sand' | 'stone' | 'water' | 'rain' | 'snow' | 'seed' | 'tree' | 'spade' | 'house' | 'bridge' | 'lamp';
const TOOLS: Tool[] = ['earth', 'sand', 'stone', 'water', 'rain', 'snow', 'seed', 'tree', 'spade', 'house', 'bridge', 'lamp'];
const KINDS: Partial<Record<Tool, string[]>> = { house: ['cottage', 'stonehut', 'bluehouse', 'mill'], lamp: ['lantern', 'birdhouse', 'well', 'bench'] };
const GRAIN: Partial<Record<Tool, number>> = { earth: EARTH, sand: SAND, stone: STONE, water: WATER };
/** The tray's height on the screen, the room of one tool, and how long one step of the ground takes. */
const TRAY = -304, STEP = 88, STEPS = 1 / 120;

export class Play {
  readonly box: Box; readonly view: View;
  private hud: Panel; private menu: Panel | BookPanel | null = null; private picker: Panel | null = null;
  private tool: Tool = 'earth'; private kinds: Partial<Record<Tool, string>> = { house: 'cottage', lamp: 'lantern' };
  private slots = new Map<Tool, Button>(); private mark: Actor; private label: Actor[] = []; private labelLeft = 0;
  private last: { x: number; y: number } | null = null; private from: { x: number; y: number } | null = null; private ghost: { a: Actor; sails?: Actor } | null = null;
  private cursor = { x: 0, y: 60 }; private byKeys = false; private ring: Actor; private sowed = 0; private undos: Kept[] = [];
  private toast: { all: Actor[]; left: number } | null = null; private queue: (() => void)[] = []; private skyLeft = 0; private bare = false; private saveIn = 8;
  private guide: number; private tip: Actor[] = []; private pointer: Actor | null = null; private camera: Panel | null = null; private taking = false; private sound: Pouring;

  constructor(private ctx: Ctx, private lang: Lang, private slot: number, kept: Kept | null, fill: (b: Box) => void, guide: boolean, private leave: () => void) {
    this.box = new Box(new Set(ctx.save.get<string[]>('known', [])));
    if (kept) this.box.open(kept); else fill(this.box);
    this.view = new View(ctx, this.box); this.guide = guide ? 0 : -1; this.sound = new Pouring(ctx); this.sound.hour(this.box.hour);
    const m = (this.hud = new Panel(ctx, 60, 0));
    m.board(0, TRAY, 1108, 100, 'tray');
    TOOLS.forEach((t, i) => { const x = this.toolX(i); this.slots.set(t, m.area(x, TRAY, STEP, 100, () => this.choose(t), [m.still(x, TRAY + 1, 'tools', i, 70, 70, 6)])); });
    this.mark = m.board(this.toolX(0), TRAY, 82, 84, 'mark', 2);
    const side = (x: number, y: number, frame: number, fn: () => void): void => { m.button(x, y, 62, 62, 'slot', fn).parts.push(m.still(x, y, 'tools', frame, 48, 48, 6)); };
    side(604, 280, 13, () => this.openBook()); side(604, 206, 14, () => this.look(true)); side(-604, 280, 12, () => this.turnHour()); side(-604, 206, 15, () => this.undo());
    const p = m.button(604, 100, 62, 62, 'slot', () => this.pause()); for (const d of [-8, 8]) p.parts.push(m.rect(604 + d, 100, 7, 26, PAL.ink, 3, 5));
    this.ring = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'circle', radius: 15, color: '#fff6d8aa' }, layer: 58 }); this.ring.visible = false;
    this.choose(guide ? 'water' : 'earth', true); if (guide) this.showGuide();
  }
  private toolX(i: number): number { return (i - (TOOLS.length - 1) / 2) * STEP; }
  private tr(t: Record<Lang, string>): string { return t[this.lang]; }

  // ───────── Tools ─────────

  private choose(t: Tool, quiet = false): void {
    if (!quiet) hear(this.ctx, 'tap');
    if (t === 'rain' || t === 'snow') { const on = this.box.sky !== t; this.box.sky = on ? t : 'clear'; this.skyLeft = on ? 30 : 0; this.sound.sky(on ? t : null); this.say(this.tr(TOOLS_T[t])); return; }
    const again = this.tool === t, open = !!this.picker; this.tool = t; this.mark.x = this.toolX(TOOLS.indexOf(t)); this.closePicker();
    if (KINDS[t] && !quiet && !(again && open)) { this.openPicker(t); return; }
    if (!quiet) this.say(this.tr(TOOLS_T[KINDS[t] ? this.kinds[t]! : t]));
  }
  private openPicker(t: Tool): void {
    const list = KINDS[t]!, m = (this.picker = new Panel(this.ctx, 70, 0)), x0 = Math.min(this.toolX(TOOLS.indexOf(t)), 640 - 236), y = TRAY + 112;
    m.board(x0, y, 424, 112, 'plaque');
    list.forEach((id, i) => {
      const x = x0 + (i - 1.5) * 100; if (this.kinds[t] === id) m.board(x, y, 92, 92, 'mark', 1);
      m.still(x, y, 'builds', HOMES[HOME[id]].frame, 84, 84); m.area(x, y, 98, 104, () => { hear(this.ctx, 'tap'); this.kinds[t] = id; this.closePicker(); this.say(this.tr(TOOLS_T[id])); });
    });
  }
  private closePicker(): void { this.picker?.close(); this.picker = null; }
  /** Keys and gamepad go through all tools and all their kinds. */
  private next(by: number): void {
    const list = TOOLS.flatMap((t): (readonly [Tool, string])[] => (KINDS[t] ? KINDS[t]!.map((k) => [t, k] as const) : t === 'rain' || t === 'snow' ? [] : [[t, ''] as const]));
    const at = list.findIndex(([t, k]) => t === this.tool && (!k || this.kinds[t] === k)), [t, k] = list[(at + by + list.length) % list.length];
    if (k) this.kinds[t] = k;
    this.choose(t, true); hear(this.ctx, 'tap'); this.say(this.tr(TOOLS_T[k || t]));
  }
  private turnHour(): void { hear(this.ctx, 'evening', { volume: 0.7 }); this.box.hour = ((this.box.hour + 1) % 4) as Hour; this.sound.hour(this.box.hour); this.say(this.tr(HOURS[this.box.hour])); }
  private snap(): void { this.undos.push(this.box.keep('')); if (this.undos.length > 12) this.undos.shift(); }
  private undo(): void {
    const k = this.undos.pop(); hear(this.ctx, k ? 'back' : 'tap'); if (!k) return;
    // The animals stay where they are; only the ground, the plants and the houses go back.
    const { guests, hour, sky } = this.box; this.box.open({ ...k, guests: [] }); this.box.guests = guests; this.box.hour = hour; this.box.sky = sky;
  }

  // ───────── The hand in the box ─────────

  private hand(x: number, y: number, down: boolean, pressed: boolean, dt: number): void {
    const { box, ctx, tool } = this, inside = x > px(0) && x < px(W) && y < TOP && y > FLOOR;
    const gx = Math.max(0, Math.min(W - 1, cx(x))), gy = Math.max(0, Math.min(H - 1, cy(y)));
    if (pressed && inside) {
      this.closePicker();
      const who = this.byKeys ? null : this.view.guestAt(x, y), id = who && BEASTS[who.s].id;
      if (id) this.say(this.tr(BEASTS_T[id][0]), this.tr(BEASTS_T[id][2]));
      this.snap(); this.from = { x: gx, y: gy }; this.last = { x: gx, y: gy }; this.sowed = 0;
      if (tool === 'spade') { const h = box.homeAt(gx, gy); if (h) { box.tear(h); hear(ctx, 'dig'); this.from = null; } }
    }
    if (!this.from) { this.sound.pour(null); return; }
    const last = this.last!;
    if (down) {
      const grain = GRAIN[tool];
      if (grain !== undefined || tool === 'spade') {
        const far = Math.hypot(gx - last.x, gy - last.y), n = Math.max(1, Math.min(24, Math.ceil(far / 3)));
        for (let k = 1; k <= n; k++) {
          const ax = last.x + ((gx - last.x) * k) / n, ay = last.y + ((gy - last.y) * k) / n;
          if (tool === 'spade') { if (box.dig(ax, ay, 4.4) && (this.sowed -= dt / n) <= 0) { this.sowed = 0.34; hear(ctx, 'dig', { volume: 0.8 }); } } else box.ground.pour(ax, ay, 4, grain!, Math.min(0.5, (tool === 'water' ? 9 : 7) * dt) / Math.sqrt(n) + 0.02);
        }
        this.sound.pour(tool);
      } else if (tool === 'seed') { if ((this.sowed -= dt) <= 0) { this.sowed = 0.16; box.sow(Math.max(1, Math.min(W - 2, gx + (Math.random() - 0.5) * 9)), gy, false); hear(ctx, 'seed', { volume: 0.5 }); } }
      else if (tool === 'tree') { if (pressed) { box.sow(gx, gy, true); hear(ctx, 'seed'); } }
      else this.preview(gx, gy);
      this.last = { x: gx, y: gy };
      return;
    }
    // Let go: what was held is set down.
    if (this.ghost) this.setDown(last.x, last.y);
    this.from = null; this.last = null; this.sound.pour(null);
  }
  private held(x: number, y: number): Home {
    if (this.tool === 'bridge') return this.span(this.from!.x, x, this.from!.y);
    const k = HOME[this.kinds[this.tool]!], g = this.box.ground, c = Math.round(x); let q = Math.round(y);
    while (q > 0 && g.at(c, q) !== AIR && g.at(c, q) !== WATER) q--;
    return { k, x: c, y: Math.min(H, g.top(c, q)), long: 0, id: 0 };
  }
  /** A bridge from here to there: it comes down onto the higher bank and reaches out until its other end finds ground too. */
  private span(from: number, to: number, y: number): Home {
    const g = this.box.ground, open = (x: number, q: number): boolean => { const m = g.at(x, q); return m === AIR || m === WATER; };
    const long = Math.max(16, Math.min(110, Math.abs(to - from))), dir = Math.sign(to - from) || 1; let a = Math.round(dir > 0 ? from : from - long), b = a + Math.round(long), q = Math.round(y);
    a = Math.max(1, a); b = Math.min(W - 2, b);
    const bank = (x: number): number => { let t = Math.min(H - 1, q); while (t > 0 && !open(x, t)) t--; return g.top(x, t); }, near = Math.min(bank(a), bank(b));
    if (near - q < 34) q = near - 1;
    for (let n = 0; n < 26 && a > 1 && b - a < 110 && open(a, q + 1) && open(a, q + 2); n++) a--;
    for (let n = 0; n < 26 && b < W - 2 && b - a < 110 && open(b, q + 1) && open(b, q + 2); n++) b++;
    return { k: HOME.bridge, x: (a + b) / 2, y: q, long: b - a, id: 0 };
  }
  private preview(x: number, y: number): void {
    const h = this.held(x, y);
    if (this.ghost && this.tool === 'bridge') { this.ghost.a.kill(); this.ghost = null; }
    if (!this.ghost) { this.ghost = this.view.homePicture(h, 48); this.ghost.a.alpha = 0.65; if (this.ghost.sails) this.ghost.sails.alpha = 0.65; }
    this.view.placeHome(this.ghost, h);
  }
  private setDown(x: number, y: number): void {
    const h = this.held(x, y); this.ghost?.a.kill(); this.ghost?.sails?.kill(); this.ghost = null;
    const made = this.box.build(h.k, h.x, this.tool === 'bridge' ? h.y : y, h.long);
    hear(this.ctx, made ? 'build' : 'no'); if (!made) this.say(this.tr(this.box.homes.length >= 24 ? UI.full : UI.spot));
  }

  // ───────── Words over the box ─────────

  /** A line above the tray: the tool in the hand, the name of an animal. */
  private say(text: string, more = ''): void {
    for (const a of this.label) a.kill();
    const word = (y: number, t: string, size: number, color: string): Actor => this.ctx.world.spawn({ x: 0, y, text: { text: t, size, color, font: 'text' }, layer: 73 });
    const a = word(more ? TRAY + 92 : TRAY + 78, text, 24, PAL.ink), b = more ? word(TRAY + 63, more, 23, PAL.soft) : null;
    this.label = [plate(0, TRAY + 78, Math.max(a.width, b?.width ?? 0) + 52, more ? 70 : 42, 'plaque', 72), a, ...(b ? [b] : [])]; this.labelLeft = more ? 5 : 1.8;
  }
  private announce(s: number, first: boolean): void {
    const { ctx } = this, b = BEASTS[s], text = this.tr(UI.came).replace('#', this.tr(BEASTS_T[b.id][0]));
    const y = TOP - 46, a = ctx.world.spawn({ x: 34, y: first ? y - 13 : y, text: { text, size: 27, color: PAL.ink, font: 'text' }, layer: 73 }), wide = a.width + 150, all = [plate(0, y, wide, 74, 'plaque', 72), a];
    if (first) all.push(ctx.world.spawn({ x: 34, y: y + 19, text: { text: this.tr(UI.first), size: 22, color: PAL.warm, font: 'text' }, layer: 73 }));
    all.push(b.way === 'glow' ? ctx.world.spawn({ x: -wide / 2 + 48, y, shape: { kind: 'circle', radius: 9, color: '#d8e04a' }, layer: 73 }) : still(ctx, -wide / 2 + 50, y, b.sheet, b.row * 4, 74, 60, 73));
    for (const q of all) { const to = q.alpha; q.alpha = 0; void q.tween({ alpha: to }, 0.3); }
    this.toast = { all, left: first ? 4.5 : 2.6 }; hear(ctx, first ? 'new' : 'came', { volume: 0.8 });
  }
  private showGuide(): void {
    for (const a of this.tip) a.kill();
    this.tip = []; this.pointer?.kill(); this.pointer = null;
    if (this.guide < 0 || this.guide >= GUIDE.length) return;
    const a = this.ctx.world.spawn({ x: 0, y: TOP - 130, text: { text: this.tr(GUIDE[this.guide]), size: 27, color: PAL.ink, font: 'text' }, layer: 71 });
    this.tip = [plate(0, TOP - 130, a.width + 70, 58, 'plaque', 70), a];
    if (this.guide === 0) this.pointer = this.ctx.world.spawn({ x: px(168), y: py(84), shape: { kind: 'circle', radius: 24, color: '#fff2bf99' }, layer: 56 });
  }
  private advance(): void {
    if (this.guide === 0 && this.box.offer.pool > 260) { this.guide = 1; this.choose('seed', true); this.showGuide(); }
    else if (this.guide === 1 && this.box.plants.length >= 5) { this.guide = 2; this.showGuide(); }
    else if (this.guide === 2 && this.box.guests.length) { this.guide = -1; this.ctx.save.set('guided', true); this.showGuide(); }
  }

  // ───────── Panels ─────────

  private put(m: Panel | BookPanel): void { this.closePicker(); this.menu?.close(); this.menu = m; this.ctx.platform.mayLeave(false); }
  private shut = (): void => { hear(this.ctx, 'tap'); this.menu?.close(); this.menu = null; this.ctx.platform.mayLeave(false); };
  private openBook(): void { hear(this.ctx, 'page'); this.put(new BookPanel(this.ctx, this.lang, this.box.known, this.shut)); }
  private pause(): void {
    const { ctx } = this, m = new Panel(ctx, 80); hear(ctx, 'tap');
    m.shade(); m.board(0, 0, 960, 680); m.title(0, 250, this.tr(UI.pause), 42);
    m.button(-210, 168, 370, 76, 'main', this.shut, this.tr(UI.go), 30); m.button(210, 168, 370, 76, 'side', () => { this.save(); this.leave(); }, this.tr(UI.toShelf), 26);
    [KEYS[ctx.input.device], ...HELP].forEach((l, i) => m.text(-425, 84 - i * 80, this.tr(l), 25, i ? PAL.soft : PAL.ink, 'left', 850));
    m.back = this.shut; this.put(m); ctx.platform.mayLeave(true);
  }
  /** Only the box, for looking at it and for a picture to keep. */
  private look(on: boolean): void {
    const { ctx } = this; this.bare = on; hear(ctx, 'tap'); this.closePicker(); this.labelLeft = 0; for (const a of this.label) a.kill(); this.label = [];
    for (const a of [...this.hud.all, ...(this.toast?.all ?? []), ...this.tip]) a.visible = !on;
    if (this.pointer) this.pointer.visible = !on;
    this.ring.visible = false; this.camera?.close(); this.camera = null; if (!on) return;
    const m = (this.camera = new Panel(ctx, 80));
    m.button(-190, TRAY, 350, 78, 'main', () => void this.photo(), this.tr(UI.photo), 28); m.button(190, TRAY, 350, 78, 'side', () => this.look(false), this.tr(UI.tools), 26);
    m.back = () => this.look(false);
  }
  /** The box with its frame, without anything that lies around it. */
  private async photo(): Promise<void> {
    if (this.taking) return;
    this.taking = true; hear(this.ctx, 'page'); for (const a of this.label) a.kill(); this.label = []; this.labelLeft = 0;
    const low = FLOOR - 42, kept = await this.ctx.platform.photo({ rect: { x: -588, y: low, width: 1176, height: TOP + 24 - low }, name: 'glass-acre' }).catch(() => false);
    this.taking = false; if (kept && this.bare) this.say(this.tr(UI.saved));
  }
  save(): void { this.ctx.save.set('box' + this.slot, this.box.keep('')); this.ctx.save.set('known', [...this.box.known]); }

  // ───────── Every frame ─────────

  private late = 0;
  update(dt: number): void {
    const { ctx, box, menu } = this, { input } = ctx, p = input.pointer;
    if (menu) { this.sound.pour(null); this.sound.update(dt); menu.update(dt); return; }
    // The ground goes on in steps of its own; a slow device drops some instead of falling behind.
    this.late = Math.min(this.late + dt, 4 * STEPS); while (this.late >= STEPS) { this.late -= STEPS; box.ground.step(); }
    box.update(Math.min(dt, 0.05)); this.view.update(dt); this.sound.update(dt); if (!this.bare) this.advance();
    for (const n of box.take()) {
      if (n.what === 'came') { const s = n.guest.s, first = n.first; this.queue.push(() => this.announce(s, first)); if (first) ctx.platform.event('new_guest', { guest: BEASTS[s].id }); }
      else if (n.what === 'left') this.say(this.tr(UI.left).replace('#', this.tr(BEASTS_T[BEASTS[n.s].id][0]))); else if (n.what === 'sprout') hear(ctx, 'sprout', { volume: 0.35 });
    }
    if (this.toast) { if ((this.toast.left -= dt) <= 0) { for (const a of this.toast.all) void a.tween({ alpha: 0 }, 0.3).then(() => a.kill()); this.toast = null; } } else if (!this.bare) this.queue.shift()?.();
    if (this.labelLeft > 0 && (this.labelLeft -= dt) <= 0) { for (const a of this.label) a.kill(); this.label = []; }
    if (this.skyLeft > 0 && (this.skyLeft -= dt) <= 0) { box.sky = 'clear'; this.sound.sky(null); }
    if (this.pointer) { const s = 1 + 0.18 * Math.sin(ctx.time.now * 2.2); this.pointer.scaleX = this.pointer.scaleY = s; }
    if ((this.saveIn -= dt) <= 0) { this.saveIn = 12; this.save(); }
    for (const t of ['rain', 'snow'] as const) this.slots.get(t)!.parts[0].alpha = box.sky === 'clear' || box.sky === t ? 1 : 0.5;
    if (this.bare) { this.camera?.update(dt); return; }
    if (input.pressed('pause')) { this.pause(); return; }
    if (input.pressed('book')) { this.openBook(); return; }
    if (input.pressed('undo')) this.undo();
    if (input.pressed('next')) this.next(1);
    if (input.pressed('prev')) this.next(-1);
    if (input.pressed('hour')) this.turnHour();
    if (input.pressed('rain')) this.choose('rain');
    if (input.pressed('snow')) this.choose('snow');
    const s = input.stick('move');
    if (Math.hypot(s.x, s.y) > 0.2 || input.pressed('act')) this.byKeys = true;
    if (p.pressed) this.byKeys = false;
    this.ring.visible = this.byKeys;
    if (this.byKeys) {
      const c = this.cursor; c.x = Math.max(px(1), Math.min(px(W - 1), c.x + s.x * 460 * dt)); c.y = Math.max(FLOOR + 4, Math.min(TOP - 4, c.y + s.y * 460 * dt));
      this.ring.x = c.x; this.ring.y = c.y; this.hand(c.x, c.y, input.down('act'), input.pressed('act'), dt); return;
    }
    if (p.pressed && !this.from && (this.picker?.press(p.x, p.y) || this.hud.press(p.x, p.y))) { this.sound.pour(null); return; }
    this.hand(p.x, p.y, p.down, p.pressed, dt);
  }
}
