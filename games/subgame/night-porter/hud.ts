// Seven Keys Till Dawn, what lies over the stage while playing: the hour, what there is to do, what the hand could do
// here, what is carried, and short messages.

import type { Actor } from '../../../engine/api/core';
import { L, type Screen } from './kit';
import { CREAM, GOLD, H, PALE, W } from './look';
import { HOURS, LAST, LOST, type Aim, type World } from './rules';
import { spotOf, type Spot } from './spots';
import { NIGHT } from './story';
import { HELP, type Line } from './words';

const LEFT = -W / 2, TOP = H / 2;

/** What the hand would do with a spot in its present state: a word of words.ts. */
export function act(sp: Spot, state: string): string {
  switch (sp.kind) {
    case 'door': return state === 'open' ? 'a_door_shut' : 'a_door_open';
    case 'nightlamp': case 'lamp': case 'sconce': return state === 'on' ? 'a_lamp_off' : 'a_lamp_on';
    case 'fire': case 'radio': case 'candle': return `a_${sp.kind}_${state === 'on' ? 'off' : 'on'}`;
    case 'wardrobe': case 'window': case 'piano': case 'bolt': return `a_${sp.kind}_${state === 'open' ? 'shut' : 'open'}`;
    case 'exit': return 'a_leave';
    default: return 'a_' + sp.kind;
  }
}

/** About how wide a line of words is; the plate behind it need not fit to the point. */
const wideOf = (text: string, size: number, most: number): number => { let n = 0; for (const c of text) n += c < '\u2000' ? 0.53 : 1.02; return Math.min(most, n * size); };

export class Hud {
  private s: Screen;
  private world: World;
  private hour: Actor;
  private task: Actor;
  private rows: { id: string; task: Line; text: Actor }[] = [];
  private prompt: Actor;
  private back: Actor;
  private cap: Actor;
  private capText: Actor;
  private dot: Actor;
  private said: Actor;
  private saidBack: Actor;
  private left = 0;
  private items: Actor[];
  private carry: Actor;
  private rim: Actor;
  private always: Actor[] = [];
  /** The keys, shown in the first hour until each has been used. */
  private help: Actor[] = [];
  private helpBack: Actor;
  private done = [0, 0, 0, 0, 0];

  constructor(s: Screen, world: World, menu: () => void, book: () => void) {
    this.s = s; this.world = world;
    this.rim = s.pic('vignette', 0, 0, L.hud - 2); this.rim.alpha = 0.4;
    this.hour = s.sign(LEFT + 150, TOP - 44, '', 38, GOLD, L.hud, { align: 'left', width: 240 });
    this.task = s.left(LEFT + 30, TOP - 86, '', 24, CREAM, L.hud, 560);
    for (const [i, [id, , task]] of NIGHT[0].start!.entries()) this.rows.push({ id: id, task: task, text: s.left(LEFT + 54, TOP - 124 - i * 34, s.pick(task), 23, CREAM, L.hud, 480) });
    this.back = s.box(0, -214, 100, 50, '#0c100ec8', L.hud, 14); this.cap = s.box(0, -214, 36, 36, '#e8c274', L.hud + 1, 8);
    this.capText = s.text(0, -214, 'E', 22, '#33291f', L.hud + 2); this.prompt = s.text(0, -214, '', 25, CREAM, L.hud + 1, { width: 640 });
    this.dot = s.box(0, 0, 6, 6, '#f6ead0aa', L.hud, 3);
    this.saidBack = s.box(0, 196, 100, 60, '#0c100eb8', L.hud, 16); this.said = s.text(0, 196, '', 24, CREAM, L.hud + 1, { width: 800 });
    this.items = LOST.map((n) => s.pic('i-' + n, 0, -TOP + 60, L.hud, 0.8));
    this.carry = s.text(0, -TOP + 22, s.say('bring'), 18, PALE, L.hud, { width: 460 });
    const button = (image: string, x: number, tag: string, fn: () => void): void => { const a = s.ctx.world.spawn({ x: x, y: TOP - 52, image: image, size: { width: 68, height: 68 }, layer: L.hud, tags: ['button', tag] }); a.onTap(fn); this.always.push(a); };
    button('btn-menu', W / 2 - 52, 'menu', menu); button('btn-book', W / 2 - 134, 'book', book);
    this.helpBack = s.box(0, 0, 100, 100, '#0c100ea0', L.hud - 1, 14);
    this.help = HELP.keys.map(() => s.left(W / 2 - 370, 0, '', 21, CREAM, L.hud, 340));
    this.hush();
  }
  /** Something has been done once and need not be shown any more. */
  learn(what: number): void { this.done[what] = 99; }
  moved(dt: number, walks: number, runs: boolean, look: { x: number; y: number }, used: boolean): void {
    const d = this.done;
    if (walks > 0.3) { d[0] += dt / 3; if (runs) d[3] += dt / 2; }
    d[1] += (Math.abs(look.x) + Math.abs(look.y)) / 200; if (used) d[2]++;
  }

  /** A short message in the upper middle. */
  tell(text: string, seconds = 3.2): void { this.s.set(this.said, text); this.left = seconds + text.length * 0.02; }
  hush(): void { this.left = 0; this.said.visible = this.saidBack.visible = false; }
  /** Everything away, for the last hour and the end. */
  hide(): void { for (const a of [this.hour, this.task, this.dot, this.prompt, this.back, this.cap, this.capText, this.carry, ...this.rows.map((r) => r.text), ...this.items, ...this.help, this.helpBack]) a.visible = false; }

  sync(dt: number, aim: Aim | null, playing: boolean, unrest: number): void {
    const { s, world } = this, st = world.s;
    for (const a of this.always) a.visible = playing || st.hour === LAST;
    this.rim.alpha += (0.4 + unrest * 0.45 - this.rim.alpha) * Math.min(1, dt);
    this.left -= dt;
    this.said.visible = this.saidBack.visible = this.left > 0;
    if (this.left > 0) { const k = Math.min(1, this.left * 2); this.said.alpha = this.saidBack.alpha = k; this.saidBack.scaleX = (wideOf(String(this.said.state.said), 24, 800) + 56) / 100; this.saidBack.scaleY = (this.said.height + 24) / 60; }
    if (st.hour === LAST) { this.hide(); return; }
    const first = st.hour === 0, done = first && !world.left.length;
    const h = HOURS[st.hour];
    s.set(this.hour, s.lang === 'en' ? (h ? `${h > 12 ? h - 12 : h} ${h > 12 ? 'pm' : 'am'}` : 'Midnight') : s.say('hour', h));
    this.hour.visible = true;
    s.set(this.task, s.say(!first ? 'rounds' : done ? 'ring' : 'evening')); this.task.visible = true;
    for (const r of this.rows) { const ok = !(r.id in st.wrong); r.text.visible = first && !done; r.text.alpha = ok ? 0.4 : 1; s.set(r.text, (ok ? '✓ ' : '· ') + s.pick(r.task)); }
    const device = s.ctx.input.device, open = this.help.filter((a, i) => { a.visible = first && playing && this.done[i] < 1; if (a.visible) s.set(a, s.pick(HELP[device === 'touch' || device === 'pad' ? device : 'keys'][i])); return a.visible; });
    open.forEach((a, i) => { a.y = TOP - 130 - i * 32; });
    this.helpBack.visible = open.length > 0; this.helpBack.scaleX = 3.7; this.helpBack.scaleY = (open.length * 32 + 20) / 100; this.helpBack.x = W / 2 - 205; this.helpBack.y = TOP - 130 - (open.length - 1) * 16;
    // What the hand could do.
    const sp = aim?.spot, key = !playing || !aim ? '' : aim.lost ? 'take' : act(sp!, sp!.kind === 'door' && world.isOpen(sp!.id) ? 'open' : world.state(sp!));
    const text = key ? s.say(key) : '', cap = s.key(), touch = s.ctx.input.device === 'touch', y = touch ? -150 : -214;
    this.dot.visible = playing; this.dot.alpha = key ? 1 : 0.5;
    for (const a of [this.prompt, this.back]) a.visible = !!key;
    this.cap.visible = this.capText.visible = !!key && !!cap;
    if (key) {
      s.set(this.prompt, text); s.set(this.capText, cap || ' ');
      const wide = wideOf(text, 25, 640), more = cap ? 50 : 0;
      this.prompt.x = more / 2; this.cap.x = this.capText.x = -wide / 2 - 4; this.back.scaleX = (wide + more + 40) / 100;
      for (const a of [this.prompt, this.back, this.cap, this.capText]) a.y = y;
    }
    const n = st.carried.length;
    this.items.forEach((a, i) => { const at = st.carried.indexOf(i); a.visible = at >= 0 && playing; a.x = (at - (n - 1) / 2) * 78; });
    this.carry.visible = n > 0 && playing;
  }
}

/** The names of the spots that are left, for the bell. */
export const placesOf = (ids: string[], world: World): Set<string> => new Set(ids.map((id) => world.place(spotOf(id)).room));
