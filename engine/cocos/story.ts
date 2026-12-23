// Cocos implementation of the story module.
// Built from the core's own UI items and actors, so it ports to another base engine unchanged.

import type { UIBar, UIItem, UIText } from '../api/core';
import type { Line, Said as Logged, Slot, Slots, Story, StoryOpts } from '../api/story';
import { registerModule, type ActorImpl, type Runtime } from './runtime';

type Said = { text: string; name?: string; portrait?: string | null; side?: 'left' | 'right' };
const asSaid = (l: Line): Said => (typeof l === 'string' ? { text: l } : l);

function create(rt: Runtime, opts: StoryOpts = {}) {
  const ui = rt.ctx.ui, { width: W, height: H } = rt.def.screen;
  const size = Math.max(20, Math.min(34, Math.round(Math.min(W, H) * 0.045)));
  const margin = 20, pad = Math.round(size * 0.8);
  const boxW = W - margin * 2, boxH = Math.max(140, Math.round(size * 6.2));
  const ink = opts.ink ?? '#ffffff', font = opts.font;
  const speed = opts.speed ?? 40;

  // Everything is made on first use and hidden in between, so a scene that never talks pays nothing.
  let box: UIBar | null = null, nameText: UIText | null = null, bodyText: UIText | null = null, more: UIText | null = null;
  const portraits: Record<'left' | 'right', ActorImpl | null> = { left: null, right: null };
  let line: { chars: string[]; shown: number; done: () => void } | null = null;
  let choice: { rows: { bar: UIBar; text: UIText; y: number }[]; rowW: number; rowH: number; done: (i: number) => void; back: number; dead: boolean[]; extra: UIItem[] } | null = null;
  // The paged panel of read() and showLog().
  let book: { pages: string[]; at: number; body: UIText; foot: UIText; items: UIItem[]; done: () => void } | null = null;
  let log: Logged[] = [];
  const remember = (name: string | undefined, text: string) => { log.push(name ? { name, text } : { text }); if (log.length > 200) log.shift(); };
  // The press that answered a choice or closed a line must not also act on what comes next.
  let swallow = false;

  function ensure() {
    if (box) return;
    box = ui.bar({ anchor: 'bottom', dy: margin, width: boxW, height: boxH, color: opts.color ?? '#101425e6', value: 1 });
    const top = -(H - margin - boxH) - pad;
    nameText = ui.text({ anchor: 'top-left', dx: margin + pad, dy: top, text: '', size: Math.round(size * 0.85), color: opts.nameInk ?? '#ffd54a', font, align: 'left' });
    bodyText = ui.text({ anchor: 'top-left', dx: margin + pad, dy: top, text: '', size, color: ink, font, align: 'left', width: boxW - pad * 2 });
    more = ui.text({ anchor: 'bottom-right', dx: -margin - pad, dy: margin + Math.round(pad * 0.5), text: '▼', size: Math.round(size * 0.7), color: ink, font });
  }
  function showBox(on: boolean) {
    for (const item of [box, nameText, bodyText, more]) if (item) item.visible = on;
    if (more && on) more.visible = false;
  }

  function setPortrait(side: 'left' | 'right', image: string | null) {
    portraits[side]?.kill();
    portraits[side] = null;
    if (!image) return;
    portraits[side] = rt.spawn({ x: 0, y: 0, image, layer: 9000 });
    placePortraits();
  }
  // Portraits are actors, so they are put back in front of the camera every frame:
  // 45% of the screen tall, standing on the box, the right one mirrored.
  function placePortraits() {
    const cam = rt.ctx.camera;
    for (const side of ['left', 'right'] as const) {
      const a = portraits[side];
      if (!a || !a.alive) continue;
      const k = (H * 0.45) / (a.height || 1);
      a.scaleY = k / cam.zoom;
      a.scaleX = (side === 'right' ? -k : k) / cam.zoom;
      const sx = (side === 'left' ? -1 : 1) * (W / 2 - margin - pad - (a.width * k) / 2);
      const sy = -H / 2 + margin + boxH + (a.height * k) / 2;
      a.x = cam.x + sx / cam.zoom;
      a.y = cam.y + sy / cam.zoom;
    }
  }

  function start(said: Said): Promise<void> {
    remember(said.name, said.text);
    ensure();
    showBox(true);
    if (said.portrait !== undefined) setPortrait(said.side ?? 'left', said.portrait);
    const hasName = !!said.name;
    nameText!.set(said.name ?? '');
    nameText!.visible = hasName;
    // The words sit one line lower when a name stands above them.
    bodyText!.remove();
    const top = -(H - margin - boxH) - pad - (hasName ? Math.round(size * 1.25) : 0);
    bodyText = ui.text({ anchor: 'top-left', dx: margin + pad, dy: top, text: '', size, color: ink, font, align: 'left', width: boxW - pad * 2 });
    return new Promise((done) => {
      const chars = Array.from(said.text);
      line = { chars, shown: speed > 0 ? 0 : chars.length, done };
      if (speed <= 0) { bodyText!.set(said.text); more!.visible = true; }
    });
  }

  // Lists and pages also answer to the keyboard and the gamepad: the arrow keys, W and S, and the game's first
  // stick (which brings its own keys, the gamepad's stick and its cross) move; any button of the game, Enter or
  // Space confirm; Escape or Backspace go back where a list offers that.
  let cursor = -1, mark: UIBar | null = null, held = 0, wait = 0;
  const firstStick = Object.entries(rt.def.actions).find(([, a]) => a.kind === 'stick')?.[0];
  /** -1 or 1 once when a direction is pushed, and again and again while it is held. */
  function step(dt: number, back: string[], on: string[], axis: 'x' | 'y'): number {
    const v = firstStick ? rt.ctx.input.stick(firstStick)[axis] : 0, dir = v > 0.5 ? 1 : v < -0.5 ? -1 : 0;
    if (dir !== held) { held = dir; wait = 0.4; if (dir) return dir; }
    if (dir) {
      wait -= dt;
      if (wait > 0) return 0;
      wait = 0.16;
      return dir;
    }
    // The plain keys count only while the stick rests: a game whose stick uses the same keys would move twice.
    for (const k of back) if (rt.keyPressed(k)) return -1;
    for (const k of on) if (rt.keyPressed(k)) return 1;
    return 0;
  }
  function point(at: number) {
    cursor = at;
    mark?.remove();
    mark = null;
    if (!choice || at < 0) return;
    const w = Math.max(6, Math.round(size * 0.42));
    mark = ui.bar({ anchor: 'center', dx: -choice.rowW / 2 + w / 2, dy: choice.rows[at].y, width: w, height: choice.rowH, color: opts.nameInk ?? '#ffd54a', value: 1 });
  }
  /** The next row that can be picked, going up or down from the marked one and round the ends. */
  function next(by: number): number {
    if (!choice) return -1;
    const n = choice.rows.length;
    let at = cursor < 0 ? (by > 0 ? -1 : n) : cursor;
    for (let i = 0; i < n; i++) { at = (at + by + n) % n; if (!choice.dead[at]) return at; }
    return -1;
  }
  /** A list opens with its first row marked, except on a touch screen, where a mark would only be in the way. */
  function opened() { cursor = -1; held = 0; if (rt.ctx.input.device !== 'touch') point(next(1)); }

  function endChoice() {
    point(-1);
    if (!choice) return;
    for (const r of choice.rows) { r.bar.remove(); r.text.remove(); }
    for (const item of choice.extra) item.remove();
    choice = null;
  }

  // Rows to pick from, used by choose (above the box) and by pick (over the whole screen).
  function rowsOf(labels: string[], middle: number, room: number, dead: boolean[] = []) {
    const gap = Math.round(size * 0.5);
    const rowH = Math.min(Math.round(size * 2.4), Math.floor((room - (labels.length - 1) * gap) / labels.length));
    const rowW = Math.min(boxW, Math.round(W * 0.78));
    const total = labels.length * rowH + (labels.length - 1) * gap;
    const rows = labels.map((label, i) => {
      const y = middle + total / 2 - rowH / 2 - i * (rowH + gap);
      return {
        y,
        bar: ui.bar({ anchor: 'center', dy: y, width: rowW, height: rowH, color: dead[i] ? '#22284af2' : '#2b3566f2', value: 1 }),
        text: ui.text({ anchor: 'center', dy: y, text: label, size: Math.round(Math.min(size * 0.95, rowH * 0.42)), color: dead[i] ? '#8088a8' : ink, font }),
      };
    });
    return { rows, rowW, rowH };
  }

  // How many rows of text a paragraph takes, by a careful guess: wide letters (Chinese, Japanese, Korean)
  // count as one letter size, the others as a good half. Guessing high only leaves a page a little emptier.
  const wide = (ch: string) => (ch.codePointAt(0)! >= 0x2e80 ? 1 : ch === ' ' ? 0.35 : /[A-Z0-9MWmw]/.test(ch) ? 0.68 : 0.56);
  function paginate(text: string, perRow: number, rowsPerPage: number): string[] {
    const pages: string[] = [];
    let page: string[] = [], used = 0;
    // A page neither begins nor ends with an empty row.
    const flush = () => { const text = page.join('\n').replace(/^\n+|\n+$/g, ''); if (text) pages.push(text); page = []; used = 0; };
    for (const para of text.replace(/\r/g, '').split('\n')) {
      if (!para && !page.length) continue;
      // Cut the paragraph into rows the way the label will, roughly: at a space when there is one.
      const rows: string[] = [];
      let row = '', w = 0, lastSpace = -1;
      for (const ch of Array.from(para)) {
        const cw = wide(ch);
        if (w + cw > perRow && row) {
          if (lastSpace > 0 && ch !== ' ') { rows.push(row.slice(0, lastSpace)); row = row.slice(lastSpace + 1); w = Array.from(row).reduce((s, c) => s + wide(c), 0); }
          else { rows.push(row); row = ''; w = 0; }
          lastSpace = -1;
          if (ch === ' ') continue;
        }
        if (ch === ' ') lastSpace = row.length;
        row += ch; w += cw;
      }
      rows.push(row);
      // A paragraph stays whole on a page when it fits; a longer one runs on to the next page.
      if (used + rows.length > rowsPerPage && rows.length <= rowsPerPage) flush();
      const glue = /[\u2e80-\uffff]/.test(para) ? '' : ' ';
      let piece: string[] = [];
      for (const r of rows) {
        if (used >= rowsPerPage) { if (piece.length) page.push(piece.join(glue)); piece = []; flush(); }
        piece.push(r); used++;
      }
      page.push(piece.join(glue));
    }
    flush();
    return pages.length ? pages : [''];
  }

  function openBook(text: string, title: string | undefined, atEnd: boolean): Promise<void> {
    const panelW = W - margin * 2, panelH = H - margin * 2;
    const titleH = title ? Math.round(size * 1.6) : 0, footH = Math.round(size * 1.3);
    const perRow = ((panelW - pad * 2) / size) * 0.94;
    const rowsPerPage = Math.max(2, Math.floor((panelH - pad * 2 - titleH - footH) / Math.round(size * 1.2)));
    const pages = paginate(text, perRow, rowsPerPage);
    const items: UIItem[] = [ui.bar({ anchor: 'center', width: panelW, height: panelH, color: opts.color ?? '#101425f5', value: 1 })];
    if (title) items.push(ui.text({ anchor: 'top-left', dx: margin + pad, dy: -(margin + pad), text: title, size: Math.round(size * 0.95), color: opts.nameInk ?? '#ffd54a', font, align: 'left' }));
    const body = ui.text({ anchor: 'top-left', dx: margin + pad, dy: -(margin + pad + titleH), text: '', size, color: ink, font, align: 'left', width: panelW - pad * 2 });
    const foot = ui.text({ anchor: 'bottom-right', dx: -margin - pad, dy: margin + Math.round(pad * 0.5), text: '', size: Math.round(size * 0.7), color: ink, font });
    items.push(body, foot);
    return new Promise((done) => {
      book = { pages, at: atEnd ? pages.length - 1 : 0, body, foot, items, done };
      turn(0);
      swallow = true;
    });
  }
  function turn(by: number) {
    if (!book) return;
    const at = book.at + by;
    if (at >= book.pages.length) { const b = book; book = null; for (const item of b.items) item.remove(); swallow = true; b.done(); return; }
    book.at = Math.max(0, at);
    book.body.set(book.pages[book.at]);
    book.foot.set(`${book.at + 1} / ${book.pages.length}  ▼`);
  }

  const two = (n: number) => (n < 10 ? '0' + n : '' + n);
  const stamp = (at: number) => { const d = new Date(at); return `${d.getFullYear()}-${two(d.getMonth() + 1)}-${two(d.getDate())} ${two(d.getHours())}:${two(d.getMinutes())}`; };

  const api: Story = {
    async say(lines) {
      for (const l of Array.isArray(lines) ? lines : [lines]) await start(asSaid(l));
      showBox(false);
    },
    async choose(options, prompt) {
      const list = options.slice(0, 4);
      if (prompt !== undefined) {
        // The prompt types out and then stays while the answers are offered.
        const said = asSaid(prompt);
        void start(said);
        line!.shown = line!.chars.length;
        bodyText!.set(said.text);
        line = null;
      }
      // The answers sit in the space above the box.
      const middle = (margin + boxH) / 2 + (prompt !== undefined ? 0 : -boxH / 4);
      const made = rowsOf(list, middle, H);
      const picked = await new Promise<number>((done) => { choice = { ...made, done, back: -1, dead: [], extra: [] }; opened(); });
      endChoice();
      showBox(false);
      remember(undefined, '> ' + list[picked]);
      return picked;
    },
    get busy() { return !!line || !!choice || !!book; },
    clear() { setPortrait('left', null); setPortrait('right', null); },

    async pick(options, o = {}) {
      const labels = options.slice(0, 6), dead = (o.dead ?? []).slice(0, labels.length);
      if (o.back !== undefined) labels.push(o.back);
      const extra: UIItem[] = [ui.bar({ anchor: 'center', width: W, height: H, color: '#060814d9', value: 1 })];
      const titleH = o.title ? Math.round(size * 2.2) : 0;
      if (o.title) extra.push(ui.text({ anchor: 'top', dy: -(margin + Math.round(size * 0.6)), text: o.title, size: Math.round(size * 1.1), color: opts.nameInk ?? '#ffd54a', font }));
      const made = rowsOf(labels, -titleH / 2, H - margin * 2 - titleH, dead);
      swallow = true;
      const picked = await new Promise<number>((done) => { choice = { ...made, done, back: o.back !== undefined ? labels.length - 1 : -1, dead, extra }; opened(); });
      endChoice();
      return picked;
    },
    read(text, o = {}) { return openBook(text, o.title, false); },
    get log() { return log; },
    setLog(list) { log = list.slice(-200).map((l) => (l.name ? { name: String(l.name), text: String(l.text) } : { text: String(l.text) })); },
    showLog(o = {}) { return openBook(log.map((l) => (l.name ? `${l.name}: ${l.text}` : l.text)).join('\n\n'), o.title, true); },

    slots<T>(count = 3, key = 'slot'): Slots<T> {
      const save = rt.ctx.save;
      return {
        count,
        get: (i) => save.get<Slot<T> | null>(`${key}.${i}`, null),
        put: (i, label, data) => { if (i >= 0 && i < count) save.set(`${key}.${i}`, { label, at: Date.now(), data }); },
        erase: (i) => save.set(`${key}.${i}`, null),
      };
    },
    pickSlot(slots, o = {}) {
      const found = Array.from({ length: Math.min(6, slots.count) }, (_, i) => slots.get(i));
      const labels = found.map((s, i) => `${i + 1}   ` + (s ? `${s.label}   ${stamp(s.at)}` : o.none ?? '-'));
      return api.pick(labels, { title: o.title, back: o.back, dead: o.empty === 'dead' ? found.map((s) => !s) : [] });
    },
  };

  const buttons = () => opts.advance ?? Object.entries(rt.def.actions).filter(([, a]) => a.kind === 'button').map(([name]) => name);

  return {
    api,
    update(dt: number) {
      placePortraits();
      const input = rt.ctx.input, p = input.pointer;
      const pressed = p.pressed || buttons().some((b) => input.pressed(b));
      if (swallow) { swallow = false; return; }

      const enter = rt.keyPressed('Enter') || rt.keyPressed('NumpadEnter') || rt.keyPressed('Space');
      if (choice) {
        const take = (hit: number) => { const c = choice!; swallow = true; c.done(hit === c.back ? -1 : hit); };
        if (p.pressed) {
          // UI items do not move with the camera; bring the pointer into screen coordinates.
          const cam = rt.ctx.camera, sx = (p.x - cam.x) * cam.zoom, sy = (p.y - cam.y) * cam.zoom;
          const hit = choice.rows.findIndex((r) => Math.abs(sx) <= choice!.rowW / 2 && Math.abs(sy - r.y) <= choice!.rowH / 2);
          if (hit >= 0 && !choice.dead[hit]) take(hit);
          return;
        }
        // The stick's y runs upward and the rows run downward.
        const by = -step(dt, ['ArrowDown', 'KeyS'], ['ArrowUp', 'KeyW'], 'y');
        if (by) { const at = next(by); if (at >= 0) point(at); return; }
        if (choice.back >= 0 && (rt.keyPressed('Escape') || rt.keyPressed('Backspace'))) { take(choice.back); return; }
        // The first confirming press on a list without a mark only brings the mark.
        if (pressed || enter) { if (cursor < 0) point(next(1)); else take(cursor); }
        return;
      }
      if (book) {
        if (p.pressed) { const cam = rt.ctx.camera; turn((p.x - cam.x) * cam.zoom < -W / 6 && book.at > 0 ? -1 : 1); return; }
        const by = step(dt, ['ArrowLeft', 'KeyA'], ['ArrowRight', 'KeyD'], 'x');
        if (by < 0) { if (book.at > 0) turn(-1); }
        else if (by > 0 || pressed || enter) turn(1);
        return;
      }
      if (!line) return;
      const full = line.chars.length;
      if (line.shown < full) {
        line.shown = pressed ? full : Math.min(full, line.shown + speed * dt);
        bodyText!.set(line.chars.slice(0, Math.floor(line.shown)).join(''));
        if (line.shown >= full) more!.visible = true;
        return;
      }
      if (pressed) { const done = line.done; line = null; more!.visible = false; swallow = true; done(); }
    },
  };
}

registerModule('story', (rt, opts) => create(rt, opts as StoryOpts | undefined));
