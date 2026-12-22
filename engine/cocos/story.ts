// Cocos implementation of the story module.
// Built from the core's own UI items and actors, so it ports to another base engine unchanged.

import type { UIBar, UIText } from '../api/core';
import type { Line, Story, StoryOpts } from '../api/story';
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
  let choice: { rows: { bar: UIBar; text: UIText; y: number }[]; rowW: number; rowH: number; done: (i: number) => void } | null = null;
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

  function endChoice() {
    if (!choice) return;
    for (const r of choice.rows) { r.bar.remove(); r.text.remove(); }
    choice = null;
  }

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
      const rowH = Math.round(size * 2.4), rowW = Math.min(boxW, Math.round(W * 0.78)), gap = Math.round(size * 0.5);
      const total = list.length * rowH + (list.length - 1) * gap;
      // The answers sit in the space above the box.
      const middle = (margin + boxH) / 2 + (prompt !== undefined ? 0 : -boxH / 4);
      const rows = list.map((label, i) => {
        const y = middle + total / 2 - rowH / 2 - i * (rowH + gap);
        return {
          y,
          bar: ui.bar({ anchor: 'center', dy: y, width: rowW, height: rowH, color: '#2b3566f2', value: 1 }),
          text: ui.text({ anchor: 'center', dy: y, text: label, size: Math.round(size * 0.95), color: ink, font }),
        };
      });
      const picked = await new Promise<number>((done) => { choice = { rows, rowW, rowH, done }; });
      endChoice();
      showBox(false);
      return picked;
    },
    get busy() { return !!line || !!choice; },
    clear() { setPortrait('left', null); setPortrait('right', null); },
  };

  const buttons = () => opts.advance ?? Object.entries(rt.def.actions).filter(([, a]) => a.kind === 'button').map(([name]) => name);

  return {
    api,
    update(dt: number) {
      placePortraits();
      const input = rt.ctx.input, p = input.pointer;
      const pressed = p.pressed || buttons().some((b) => input.pressed(b));
      if (swallow) { swallow = false; return; }

      if (choice) {
        if (!p.pressed) return;
        // UI items do not move with the camera; bring the pointer into screen coordinates.
        const cam = rt.ctx.camera, sx = (p.x - cam.x) * cam.zoom, sy = (p.y - cam.y) * cam.zoom;
        const hit = choice.rows.findIndex((r) => Math.abs(sx) <= choice!.rowW / 2 && Math.abs(sy - r.y) <= choice!.rowH / 2);
        if (hit >= 0) { const done = choice.done; swallow = true; done(hit); }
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
