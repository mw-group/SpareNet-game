// The Unfallen Snow: talking. A sheet of paper with the words, the face of who speaks, answers to choose from,
// and everything said so far to read back.

import type { Actor } from '../../../engine/api/core';
import { clamp, CREAM, easeOut, Heap, HUE, INK, L, lengthOf, SOFT, wrap, type Stage } from './kit';
import { SIZES } from './look';
import { hear } from './sounds';
import type { Line } from './words';
import { NAMES } from './words';
import { taste } from './state';

const SIZE = 29, GAP = 43, Y = -236;

export class Talk {
  private s: Stage;
  private heap = new Heap();
  private rows: Actor[] = [];
  private full: string[] = [];
  private shown = 0;
  private total = 0;
  private next: (() => void) | null = null;
  private open = false;
  private face: Actor | null = null;
  private faceName = '';
  private arrow: Actor | null = null;
  /** Goes on by itself. */
  auto = false;
  private idle = 0;
  /** Lines are passed over until the event ends. */
  skipping = false;
  /** Everything said, newest last. */
  log: { who: string; text: string }[] = [];

  constructor(s: Stage) {
    this.s = s;
    s.each((dt) => this.tick(dt));
  }
  get busy(): boolean { return this.open; }

  private tick(dt: number): void {
    if (!this.open || !this.next || this.s.deep > this.depth) return;
    if (this.shown < this.total) {
      const speed = [26, 48, 9999][taste(this.s.ctx).speed] ?? 48, was = Math.floor(this.shown);
      this.shown = Math.min(this.total, this.shown + dt * speed);
      if (Math.floor(this.shown) !== was) this.type();
      this.idle = 0;
    } else {
      this.idle += dt;
      if (this.auto && this.idle > 0.9 + this.total * 0.045) this.go();
    }
    if (this.arrow) this.arrow.visible = this.shown >= this.total;
  }
  private depth = 0;

  private type(): void {
    let left = Math.floor(this.shown);
    this.rows.forEach((r, i) => {
      const n = clamp(left, 0, this.full[i].length);
      left -= this.full[i].length;
      const part = this.full[i].slice(0, n);
      if (r.state.said !== part) { r.state.said = part; r.setText(part); }
    });
  }
  /** The first press shows the whole line, the second goes on. */
  go(): void {
    if (!this.next) return;
    if (this.shown < this.total) { this.shown = this.total; this.type(); return; }
    const n = this.next;
    this.next = null;
    hear(this.s.ctx, 'page', { volume: 0.35 });
    n();
  }

  /** One line. Resolves when it has been read. */
  async say(who: string, line: Line): Promise<void> {
    const s = this.s, name = who.split(':')[0], text = s.line(line);
    this.log.push({ who: name, text: text });
    if (this.log.length > 120) this.log.shift();
    this.last = [who, line];
    if (this.skipping) return;
    this.draw(who, line);
    await new Promise<void>((done) => { this.next = done; });
  }
  private last: [string, Line] | null = null;

  private draw(who: string, line: Line): void {
    const s = this.s, name = who.split(':')[0], text = s.line(line);
    this.begin();
    this.heap.clear();
    this.rows = [];
    const pic = this.portrait(who);
    this.show(pic, name);
    const left = pic ? -250 : -520, width = pic ? 800 : 1040;
    if (name && NAMES[name]) {
      const label = s.line(NAMES[name]), w = Math.max(150, lengthOf(label, 26) + 60);
      this.heap.add(s.box(left + w / 2 - 14, Y + 92, w, 44, HUE[name] ?? SOFT, L.talk + 2, 10));
      this.heap.add(s.sign(left + w / 2 - 14, Y + 92, label, 25, CREAM, L.talk + 3));
    }
    const teller = !name;
    this.full = wrap(text, SIZE, width).split('\n');
    const top = Y + (teller ? 0 : -8) + ((this.full.length - 1) * GAP) / 2;
    this.full.forEach((_t, i) => {
      const a = this.heap.add(s.ctx.world.spawn({ x: teller ? 0 : left + (width + 80) / 2, y: top - i * GAP, layer: L.talk + 2, text: { text: '', size: SIZE, color: INK, font: 'body', align: teller ? 'center' : 'left', width: width + 80 } }));
      this.rows.push(a);
    });
    this.total = this.full.reduce((n, t) => n + t.length, 0);
    this.shown = 0;
    this.idle = 0;
    this.arrow = this.heap.add(s.box(536, Y - 66, 16, 16, HUE[name] ?? SOFT, L.talk + 3, 3));
    this.arrow.angle = 45;
    this.arrow.visible = false;
  }

  /** Two or three answers; resolves to the one chosen. */
  async ask(options: Line[]): Promise<number> {
    const s = this.s;
    // Whoever skipped the talk still sees what is being answered.
    if (this.skipping && this.last) { this.draw(...this.last); this.shown = this.total; this.type(); }
    this.begin();
    this.skipping = false;
    this.next = null;
    if (this.arrow) this.arrow.visible = false;
    const heap = new Heap();
    const w = Math.min(860, Math.max(420, ...options.map((o) => lengthOf(s.line(o), 28) + 90)));
    s.deep++;
    const n = await new Promise<number>((done) => {
      options.forEach((o, i) => heap.add(s.button({ x: 60, y: 90 - i * 88 + (options.length - 1) * 44, w: w, h: 74, label: s.line(o), layer: L.talk + 20, tag: 'answer' + i, go: () => done(i) })));
      if (s.ctx.input.device !== 'touch') s.lead('answer0');
    });
    s.deep--;
    heap.clear();
    this.log.push({ who: 'iori', text: s.line(options[n]) });
    return n;
  }

  private sheet: Heap = new Heap();
  private begin(): void {
    if (this.open) return;
    const s = this.s;
    this.open = true;
    this.depth = s.deep;
    this.sheet.add(s.panel('ui-paper', 0, Y, 1190, 206, L.talk));
    // A press anywhere goes on; the small buttons lie above.
    s.spot({ x: 0, y: 0, w: 1400, h: 800, layer: L.talk - 1, go: () => this.go(), tag: 'talk', alive: () => this.open });
    const small = (x: number, key: string, go: () => void): void => {
      const b = this.sheet.add(s.button({ x: x, y: Y + 128, w: 118, h: 46, label: s.say(key), size: 21, layer: L.talk + 5, tag: key, go: go }));
      if (key === 'auto') this.sheet.add({ kill: () => undefined }), s.each(() => { b.all[0].alpha = this.auto ? 1 : 0.75; }, () => b.all[0].alive);
    };
    small(520, 'skip', () => { const n = this.next; if (!n) return; this.skipping = true; this.next = null; n(); });
    small(394, 'auto', () => { this.auto = !this.auto; });
    small(268, 'log', () => this.onLog?.());
  }
  onLog: (() => void) | null = null;

  /** The picture for this speaker, if there is one. */
  private portrait(who: string): string {
    const [name, mood] = who.split(':');
    if (!name) return '';
    const p = 'p-' + name + (mood ? '-' + mood : '');
    return SIZES[p] ? p : SIZES['p-' + name] ? 'p-' + name : '';
  }
  private show(pic: string, _name: string): void {
    if (pic === this.faceName) return;
    const s = this.s, old = this.face;
    if (old) old.kill();
    this.faceName = pic;
    this.face = null;
    if (!pic) return;
    const a = s.pic(pic, -432, Y + 90, L.talk + 1, 0.92);
    this.face = a;
    void s.run(0.18, (k) => { if (a.alive) { a.alpha = k; a.x = -432 - 14 * (1 - easeOut(k)); } });
  }

  /** The sheet is put away. */
  end(): void {
    this.skipping = false;
    if (!this.open) return;
    this.open = false;
    this.next = null;
    this.heap.clear();
    this.sheet.clear();
    this.show('', '');
  }
}
