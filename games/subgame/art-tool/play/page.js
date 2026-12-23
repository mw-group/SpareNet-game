// Runs inside the page, before the game: small helpers under globalThis.__pt. Reads names and places from the runtime (__rt, put there by
// the server in play.mjs) and never changes what the game does, except for its clock (see `clock`) and its chance (a fixed seed).
(() => {
  const P = (globalThis.__pt = { speed: 1, frames: 0 });
  let s = globalThis.__ptSeed >>> 0;
  const rnd = () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  Math.random = rnd;
  // The drawn picture must still be there when we read it.
  const get = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function (kind, o) { return get.call(this, kind, /webgl/.test(kind) ? { ...o, preserveDrawingBuffer: true } : o); };
  let rt = null;
  Object.defineProperty(globalThis, '__rt', { configurable: true, get: () => rt, set: (v) => { rt = v; clock(v); } });

  /** Steps the game by whole sixtieths of a second, as many as real time asks for times P.speed. On a slow computer it therefore runs at its true pace. */
  function clock(r) {
    const step = r.update; let owed = 0; r.rand = rnd;
    r.update = function (dt) { P.frames++; if (r.loaded < 1 || !r.sceneName) return step.call(r, dt); owed += Math.min(dt, 0.25) * P.speed; let n = 0; while (owed >= 1 / 61 && n < 20) { owed -= 1 / 60; n++; step.call(r, 1 / 60); } if (n === 20) owed = 0; };
  }

  const part = (n, has) => (n.components ?? n._components ?? []).find(has), size = (n) => part(n, (c) => c.contentSize && 'anchorX' in c);
  const label = (n) => part(n, (c) => typeof c.string === 'string' && 'fontSize' in c && c.enabled !== false);
  const words = (n, out = [], deep = 0) => { if (!n.active || deep > 5) return out; const l = label(n); if (l?.string.trim()) out.push(l.string.trim()); for (const c of n.children ?? []) words(c, out, deep + 1); return out; };
  /** Design units to pixels of the window. */
  const view = () => { const c = document.querySelector('canvas').getBoundingClientRect(), { width: W, height: H } = rt.def.screen, k = Math.min(c.width / W, c.height / H); return { W, H, k, x: c.left + c.width / 2, y: c.top + c.height / 2 }; };

  P.state = () => {
    const mw = globalThis.__mw, base = { scene: mw?.scene ?? '', words: [], loaded: mw?.loaded ?? 0, frames: P.frames, log: (mw?.log ?? []).filter((e) => e.type === 'event' || e.type === 'rank_submit').map((e) => (e.type === 'event' ? e.data?.name : e.type)) };
    if (!rt?.def) return { ...base, rt: false, buttons: [], pads: {}, fields: 0 };
    const v = view(), root = rt.root.worldPosition, buttons = [], cam = rt.cam;
    const add = (name, x, y, w, h, kind) => { const l = Math.max(x - w / 2, -v.W / 2), r = Math.min(x + w / 2, v.W / 2), b = Math.max(y - h / 2, -v.H / 2), t = Math.min(y + h / 2, v.H / 2); if (r - l < 6 || t - b < 6) return; buttons.push({ name: name.slice(0, 60), kind, x: v.x + ((l + r) / 2) * v.k, y: v.y - ((b + t) / 2) * v.k, w: (r - l) * v.k, h: (t - b) * v.k, wide: ((r - l) * (t - b)) / (v.W * v.H) }); };
    const flat = (list, kind) => { for (const t of list) { if (!t.node.isValid || !t.node.activeInHierarchy) continue; const q = size(t.node), p = t.node.worldPosition; add(words(t.node).join(' '), p.x - root.x + q.width * (0.5 - q.anchorX), p.y - root.y + q.height * (0.5 - q.anchorY), q.width, q.height, kind); } };
    if (rt.modal) flat(rt.modal, 'dialog');
    else {
      flat(rt.hudTaps, 'screen');
      for (const a of rt.actors) if (a.alive && a.visible && a.taps?.length) add([a.tags.join(' '), words(a.node).join(' ')].filter(Boolean).join(': '), (a.x - cam.x) * cam.zoom, (a.y - cam.y) * cam.zoom, a.width * Math.abs(a.scaleX) * cam.zoom, a.height * Math.abs(a.scaleY) * cam.zoom, 'actor');
      // Many games find their buttons themselves and only mark them with a tag.
      for (const a of rt.actors) if (a.alive && a.visible && !a.taps?.length && a.width && a.tags.some((t) => /^(button|btn)/i.test(t))) add([a.tags.join(' '), words(a.node).join(' ')].filter(Boolean).join(': '), (a.x - cam.x) * cam.zoom, (a.y - cam.y) * cam.zoom, a.width * Math.abs(a.scaleX) * cam.zoom, a.height * Math.abs(a.scaleY) * cam.zoom, 'actor');
    }
    // Many buttons carry their words on an actor of their own: those that lie on a button without words name it.
    const all = P.texts().texts.map((t) => ({ text: t.text.replace(/\s+/g, ' '), x: v.x + t.x * v.k, y: v.y - t.y * v.k, w: t.w * v.k, h: t.h * v.k })).filter((t) => Math.abs(t.x - v.x) < (v.W * v.k) / 2 && Math.abs(t.y - v.y) < (v.H * v.k) / 2);
    if (buttons.length) {
      for (const b of buttons) if (b.wide < 0.3 && !b.name.includes(': ')) { const on = all.filter((t) => Math.abs(t.x - b.x) < b.w / 2 && Math.abs(t.y - b.y) < b.h / 2).map((t) => t.text).slice(0, 3).join(' '); if (on && on !== b.name) b.name = (b.name ? b.name + ': ' : '') + on.slice(0, 60); }
    }
    const pads = {}; for (const [name, p] of Object.entries(rt.controls.layout())) if (p.visible) pads[name] = { kind: p.kind, x: v.x + p.x * v.k, y: v.y - p.y * v.k, r: p.r * v.k };
    const hero = rt.actors.find((a) => a.alive && a.visible && a.tags.some((t) => /^(hero|player|me)$/i.test(t)));
    return { ...base, rt: true, paused: rt.paused, dialog: !!rt.modal, words: all, buttons, pads, fields: rt.fields?.length ?? 0, canvas: { x: v.x - (v.W * v.k) / 2, y: v.y - (v.H * v.k) / 2, w: v.W * v.k, h: v.H * v.k },
      hero: hero ? { in: Math.abs((hero.x - cam.x) * cam.zoom) < v.W / 2 + 4 && Math.abs((hero.y - cam.y) * cam.zoom) < v.H / 2 + 4 } : null };
  };
  P.about = () => ({ scenes: Object.keys(rt.def.scenes), start: rt.def.start, screen: rt.def.screen, actions: Object.fromEntries(Object.entries(rt.def.actions).map(([n, a]) => [n, { kind: a.kind, label: a.label, axes: a.axes ?? 'both', player: a.player ?? 1, keys: a.kind === 'button' ? rt.bindings.keys(n) : a.keys ?? 'both' }])) });

  /** The picture in 96 x 96 greys; [brightness spread, greys]. */
  const small = document.createElement('canvas'); small.width = small.height = 96; const pen = small.getContext('2d', { willReadFrequently: true });
  P.look = () => {
    const c = document.querySelector('canvas'); if (!c || !c.width) return null;
    pen.drawImage(c, 0, 0, 96, 96); const d = pen.getImageData(0, 0, 96, 96).data, g = new Uint8Array(9216); let a = 0, q = 0;
    for (let i = 0; i < 9216; i++) { const v = (d[i * 4] * 3 + d[i * 4 + 1] * 6 + d[i * 4 + 2]) / 10; g[i] = v; a += v; q += v * v; }
    const was = P.was; P.was = g; let moved = 0; if (was) for (let i = 0; i < 9216; i++) if (Math.abs(was[i] - g[i]) > 10) moved++;
    return { spread: Math.sqrt(Math.max(0, q / 9216 - (a / 9216) ** 2)), moved: was ? moved / 9216 : 1 };
  };

  /** Every line of text on the screen with its box in design units, and the touch controls. */
  P.texts = () => {
    const out = [], root = rt.root.worldPosition, rs = rt.root.worldScale, { width: W, height: H } = rt.def.screen, still = Math.abs(rt.cam.x) + Math.abs(rt.cam.y) < 1 && Math.abs(rt.cam.zoom - 1) < 0.001;
    const go = (n, seen, fixed) => {
      if (!n.active) return; const o = part(n, (c) => typeof c.opacity === 'number' && !('string' in c)); seen *= (o?.opacity ?? 255) / 255; if (seen < 0.4) return;
      const l = label(n); if (l?.string.trim()) { const q = size(n), p = n.worldPosition, k = Math.abs(n.worldScale.x / rs.x), m = Math.abs(n.worldScale.y / rs.y), w = q.width * k, h = q.height * m; out.push({ id: n.uuid, text: l.string.trim().slice(0, 60), x: p.x - root.x + w * (0.5 - q.anchorX), y: p.y - root.y + h * (0.5 - q.anchorY), w, h, wraps: l.overflow !== 0, turned: Math.abs(n.angle) > 1, fixed }); }
      for (const c of n.children ?? []) go(c, seen, fixed);
    };
    go(rt.world, 1, still); go(rt.hud, 1, true);
    return { W, H, texts: out, pads: Object.entries(rt.controls.layout()).filter(([, p]) => p.visible).map(([name, p]) => ({ name, x: p.x, y: p.y, r: p.r })) };
  };
})();
