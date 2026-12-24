// Every picture of the game: one name, one function. A file listed in IMAGES under the same name takes its place.
// Manner: watercolour on rough paper with a thin brown pencil line. Seven colours: brick, plaster, leaf, kudzu, sky, petal, lamp.

import { all, blob, box, circle, fade, fbm, glow, grow, hash, join, line, lum, minus, mix, move, noise, oval, poly, rough, Sheet, smooth, wash, type Form, type Ink, type P, type PutOptions } from './brush';

/** Pictures from files, once they exist: name → file. */
export const IMAGES: Record<string, string> = {};

export interface Art { w: number; h: number; k?: number; draw: (s: Sheet) => void }

export const C = { ink: '#54403a', brick: '#d99a7c', brick2: '#c97f63', plaster: '#f6ead8', leaf: '#7fa650', young: '#b5cf62', deep: '#4f7540', kudzu: '#8b9a90', kudzu2: '#64756e', sky: '#cfe3e4', petal: '#e98a9b', lamp: '#f9dc8e', stone: '#a9a49c', wood: '#a9785a', soil: '#86634f' };

export const STYLE = {
  ink: C.ink, dim: '#4a3a3466', ring: '#e2674f',
  /** The sign font's digits are hard to read: signs with a number take the body font. */
  digits: true,
  /** Smallest letters anywhere. */
  least: 24,
  buttons: {
    main: { ink: '#fffaf0', font: 'body', outline: '#4f7540', lift: 3 },
    quiet: { ink: '#54403a', font: 'body', lift: 3 },
    red: { ink: '#fffaf0', font: 'body', outline: '#a84f45', lift: 3 },
    bare: { ink: '#54403a', font: 'body' },
  } as Record<string, { ink: string; font?: string; outline?: string; lift?: number }>,
};

// ───────── Two hands: brush and pencil ─────────
const pencil = (s: Sheet, f: Form, w = 1.6, a = 0.7): Sheet => s.put({ d: (x, y) => Math.abs(f.d(x, y) + (noise(x / 9, y / 9, 3) - 0.5) * 1.6) - w / 2 * (0.6 + noise(x / 14, y / 14, 5) * 0.8), x0: f.x0 - 3, y0: f.y0 - 3, x1: f.x1 + 3, y1: f.y1 + 3 }, C.ink, { alpha: a });
const brush = (s: Sheet, f: Form, ink: Ink, o: PutOptions & { line?: number; wob?: number } = {}): Sheet => {
  const g = rough(f, o.wob ?? 1.2, 16, 2);
  s.put(g, typeof ink === 'string' ? wash(ink, { size: 26, rim: 4 }) : ink, o);
  return o.line === 0 ? s : pencil(s, f, o.line ?? 1.6);
};
const shade = (s: Sheet, f: Form, dx: number, dy: number, a = 0.22, soft = 5): Sheet => s.put(move(f, dx, dy), '#54403a', { soft, alpha: a });

const leafForm = (l: number, w: number): Form => blob([[0, 0], [l * 0.3, w * 0.5], [l * 0.68, w * 0.36], [l, 0], [l * 0.68, -w * 0.36], [l * 0.3, -w * 0.5]]);
const leaf = (s: Sheet, l: number, w: number, c: string, to: string): void => {
  brush(s, leafForm(l, w), wash(c, { to, size: 14, rim: 3 }), { line: 1.1, wob: 0.6 });
  s.put(line([[2, 0], [l * 0.55, w * 0.04], [l * 0.9, 0]], [1.4, 0.5]), C.deep, { alpha: 0.55 });
};
const heart = (r: number): Form => blob([[0, -r], [r * 0.95, -r * 0.05], [r * 0.6, r * 0.75], [0, r * 0.45], [-r * 0.6, r * 0.75], [-r * 0.95, -r * 0.05]]);

// ───────── The wall ─────────
/** A wall of w x h bricks, one brick to a place, each a little different; round it plaster, capped with tiles. */
export function wall(w: number, h: number, cell: number): Art {
  const W = w * cell, H = h * cell, m = 26;
  return {
    w: W + m * 2, h: H + m * 2, k: 1.25, draw: (s) => {
      const body = rough(box(0, 0, W + 22, H + 22, 14), 4, 30, 9);
      shade(s, body, 4, -6, 0.3, 9);
      s.put(body, wash('#efdcc4', { size: 60, blotch: 0.1, rim: 10 }));
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
        const r = hash(x, y, 4), q = hash(x, y, 8), cx = (x + 0.5) * cell - W / 2, cy = (y + 0.5) * cell - H / 2;
        const c = mix(mix(C.brick, C.brick2, r), '#e9bd9c', q > 0.8 ? 0.6 : 0), hex = '#' + c.slice(0, 3).map((v) => Math.round(v).toString(16).padStart(2, '0')).join('');
        const f = rough(box(cx + (r - 0.5) * 2, cy, cell - 7, cell - 8, 6), 2, 12, x + y * 20);
        s.put(f, wash(hex, { size: 34, blotch: 0.13, rim: 6, edge: 0.13, seed: x * 3 + y }), { alpha: 0.88 });
        if (q < 0.16) s.put(line([[cx - cell * 0.3, cy + cell * 0.2], [cx - cell * 0.05, cy - 2], [cx + cell * 0.18, cy - cell * 0.25]], [1.6, 0.4]), C.ink, { alpha: 0.22 });
      }
      pencil(s, box(0, 0, W + 22, H + 22, 14), 1.6, 0.4);
      // Moss at the foot, light from the upper left.
      for (let i = 0; i < w * 3; i++) s.put(oval((hash(i, 1) - 0.5) * W, -H / 2 + hash(i, 2) * 10 - 4, 14 + hash(i, 3) * 20, 5 + hash(i, 4) * 6), C.leaf, { alpha: 0.18, soft: 4 });
      s.put(all(W + 60, H + 60), (x, y) => [255, 246, 220, 0.16 * smooth((y / H - x / W) * 0.8 + 0.3)], { mode: 'atop' });
      s.put(all(W + 60, H + 60), (x, y) => [84, 64, 90, 0.16 * smooth((x / W - y / H) * 0.8 + 0.1)], { mode: 'atop' });
      s.grain(0.035);
    },
  };
}

const paper = (s: Sheet, top: string, bottom: string): void => { s.put(all(s.w, s.h), (x, y) => lum(mix(top, bottom, 0.5 - y / s.h + (fbm(x / 160, y / 160) - 0.5) * 0.35), 1 + (fbm(x / 60, y / 60, 4) - 0.5) * 0.06)); };
const cloud = (s: Sheet, x: number, y: number, r: number): void => { for (const [a, b, c] of [[0, 0, 1], [-0.9, -0.2, 0.7], [0.95, -0.15, 0.75], [0.3, 0.35, 0.7]]) s.put(circle(x + a * r, y + b * r, r * c), '#ffffff', { soft: r * 0.5, alpha: 0.5 }); };
const roofs = (s: Sheet, y: number, seed: number, a: number, c: string): void => {
  for (let x = -s.w / 2 - 40, i = 0; x < s.w / 2 + 60; i++) {
    const w = 80 + hash(i, seed) * 90, h = 50 + hash(i, seed + 1) * 120;
    const f = poly([[x, y - 400], [x, y + h], [x + w / 2, y + h + 26 + hash(i, 3) * 20], [x + w, y + h], [x + w, y - 400]]);
    s.put(rough(f, 2), wash(c, { size: 70, seed: i, rim: 8, edge: 0.12 }), { alpha: a });
    x += w + 4;
  }
};

/** A house of the street with three window holes; the windows themselves are pictures of their own. */
const house = (n: number): Art => ({
  w: 330, h: 252, k: 1.5, draw: (s) => {
    const col = ['#e8c3a4', '#d9c9a0', '#c9d3b6', '#e3b0a0', '#c5d0d4', '#e6d3b4', '#d8b9b4', '#c8c4b0'][n], roof = ['#a8604e', '#7d6a62', '#8c5b4b', '#6f7f7b', '#9c6a50', '#7a5f6c', '#5f7480', '#94604a'][n];
    const b = box(0, -22, 312, 196, 5);
    shade(s, b, 5, -5, 0.25, 7);
    brush(s, b, wash(col, { size: 60, blotch: 0.14, rim: 9 }), { wob: 2 });
    for (let i = 0; i < 16; i++) s.put(rough(box((hash(i, n) - 0.5) * 280, -22 + (hash(i, n + 9) - 0.5) * 180, 24, 11, 3), 1), C.brick2, { alpha: 0.18 });
    const t = n % 3 === 0 ? poly([[-164, 74], [-130, 118], [130, 118], [164, 74]], 3) : n % 3 === 1 ? poly([[-164, 74], [-164, 94], [0, 121], [164, 94], [164, 74]], 3) : box(0, 92, 322, 34, 6);
    brush(s, t, wash(roof, { size: 24, blotch: 0.2, rim: 5 }), { wob: 1.6 });
    for (let x = -150; x < 160; x += 20) s.put(line([[x, 78], [x + 3, 108]], 1.2), C.ink, { alpha: 0.2, within: t });
    s.put(box(0, 70, 312, 10), '#54403a', { alpha: 0.18, soft: 5 });
    s.grain(0.03);
  },
});

const pane = (s: Sheet, lit: number): void => {
  const f = box(0, 2, 74, 70, 5);
  shade(s, box(0, 0, 88, 84, 7), 2, -4, 0.35, 5);
  brush(s, box(0, 1, 86, 82, 6), wash('#f3e4cc', { size: 20, rim: 3 }));
  s.put(f, lit ? glow(0, 0, 60, '#fff3c4', '#eeb765') : fade('#6f8d95', '#4d666f', 36, -34));
  if (!lit) for (const [x, w] of [[-14, 9], [2, 5]]) s.put(poly([[x - 12, -33], [x + 14, 37], [x + 14 + w, 37], [x - 12 + w, -33]]), '#ffffff', { alpha: 0.18 });
  // Curtains and the cross of the frame.
  for (const q of [-1, 1]) s.put(blob([[q * 37, 37], [q * 14, 37], [q * 22, 10], [q * 26, -14], [q * 37, -20]]), wash(lit ? '#f4efe4' : '#c9d2cf', { size: 9, blotch: 0.2, rim: 3 }), { alpha: 0.92, within: f });
  s.put(box(0, 2, 5, 72), '#f3e4cc').put(box(0, 8, 76, 5), '#f3e4cc');
  pencil(s, f, 1.3, 0.55);
  brush(s, box(0, -39, 96, 11, 4), wash('#e6cfae', { size: 12 }));
};
const pot = (glaze: number): Art => ({
  w: 92, h: 100, draw: (s) => {
    const col = ['#c98261', '#7fa3a8', '#d7b35f', '#b98aa3', '#86a074', '#f1ebdf'][glaze];
    const b = blob([[-26, 4], [-22, -26], [-14, -40], [14, -40], [22, -26], [26, 4]]);
    shade(s, b, 4, -3, 0.35, 5);
    s.put(line([[-20, 6], [0, 46], [20, 6]], 1.8), C.ink, { alpha: 0.6 });
    s.put(circle(0, 46, 3.4), C.ink, { alpha: 0.8 });
    brush(s, b, wash(col, { to: glaze === 5 ? '#cfc4b2' : undefined, size: 15, blotch: 0.24, rim: 5 }));
    s.put(oval(-11, -14, 4, 13, 12), '#ffffff', { alpha: 0.35, soft: 3 });
    if (glaze === 3 || glaze === 5) for (const x of [-15, -5, 5, 15]) s.put(circle(x, -18, 2.6), glaze === 5 ? '#6d92ab' : '#f4e3ea');
    brush(s, box(0, 6, 60, 15, 6), wash(col, { size: 12, rim: 4 }));
    s.put(oval(0, 12, 22, 5), C.soil);
    s.put(line([[0, 10], [2, 22]], 3), C.leaf); s.push(1, 24, 0.5, 70); leaf(s, 26, 18, C.young, C.leaf); s.pop();
    s.push(0, 20, 0.45, 130); leaf(s, 26, 18, C.leaf, C.deep); s.pop();
  },
});
const FLOWERS = [['#e98a9b', '#f7c4c8'], ['#f0a25f', '#fbdc9c'], ['#9d8fd0', '#d8cff0'], ['#f4f0e2', '#f7e3a8'], ['#dd6a5f', '#f3a58c'], ['#86aede', '#d3e4f4']];
const flower = (n: number): Art => ({
  w: 84, h: 84, draw: (s) => {
    const [a, b] = FLOWERS[n], many = 5 + (n % 3) * 2;
    for (let r = 0; r < 2; r++) for (let i = 0; i < many; i++) {
      s.push(0, 0, r ? 0.66 : 1, (i + r * 0.5) * 360 / many);
      const p = blob([[0, 0], [16, 11], [32, 8], [36, 0], [32, -8], [16, -11]]);
      s.put(rough(p, 1.4, 8, i), (x, y, d) => lum(mix(b, a, x / 34 + (fbm(x / 9, y / 9, i) - 0.5)), d > -3 ? 0.88 : 1));
      pencil(s, p, 0.9, 0.35); s.pop();
    }
    brush(s, circle(0, 0, 8), wash('#f2c44f', { size: 5, blotch: 0.4, rim: 3 }), { line: 1 });
  },
});

// ───────── People: twenty-four heads out of a few parts ─────────
export interface Head { skin: string; hair: string; cut: 'bun' | 'short' | 'bob' | 'long' | 'bald' | 'curl' | 'cap' | 'tail'; cloth: string; specs?: boolean; beard?: string; mood?: 'glad' | 'calm' | 'wide'; more?: 'phones' | 'scarf' | 'bow' | 'flower' }
const SKIN = ['#f3cfb0', '#e6b48f', '#c98d66', '#9b6748'];
const h = (skin: number, hair: string, cut: Head['cut'], cloth: string, o: Partial<Head> = {}): Head => ({ skin: SKIN[skin], hair, cut, cloth, ...o });
export const HEADS: Head[] = [
  h(0, '#d9d5cd', 'bun', '#a7799a', { specs: true, mood: 'glad' }), h(1, '#3e3431', 'short', '#5e86a3', { more: 'phones', mood: 'calm' }), h(2, '#2d2624', 'curl', '#e2a44f', { mood: 'wide' }),
  h(0, '#a8683f', 'tail', '#7fa650', { mood: 'glad' }), h(1, '#8e8a84', 'bald', '#c26d57', { beard: '#d9d5cd', mood: 'glad' }), h(3, '#241d1b', 'long', '#f0d58c', { mood: 'calm' }),
  h(0, '#5b4638', 'cap', '#6d8f86', { mood: 'wide' }), h(1, '#c9b08a', 'bob', '#cf8fa0', { specs: true }), h(2, '#4a3b34', 'short', '#f1ebdf', { beard: '#4a3b34' }),
  h(0, '#c35d3f', 'curl', '#6f7fa8', { mood: 'glad' }), h(1, '#33302f', 'bob', '#d86f5d', { more: 'bow', mood: 'wide' }), h(0, '#e8e4dc', 'short', '#8a9b6c', { specs: true, mood: 'calm' }),
  h(3, '#2b2320', 'bun', '#d59a4c', { mood: 'glad', more: 'scarf' }), h(1, '#54423a', 'long', '#8fb2b8', { mood: 'glad', more: 'flower' }), h(0, '#7c5a42', 'cap', '#b9574c', { beard: '#a08066' }),
  h(2, '#3a2c28', 'tail', '#bcaad4', { specs: true }), h(0, '#efe9df', 'curl', '#7d9fb0', { mood: 'glad' }), h(1, '#2f2a2c', 'short', '#e6c24e', { mood: 'wide' }),
  h(0, '#b98a52', 'long', '#a9594c', { mood: 'calm' }), h(3, '#6a6461', 'bald', '#6f9a84', { specs: true, mood: 'glad' }), h(1, '#8d3f34', 'bob', '#54708a', { mood: 'glad', more: 'scarf' }),
  h(2, '#dcd6cc', 'bun', '#c5863f', { mood: 'calm' }), h(0, '#4b3f3c', 'cap', '#94a65c', { mood: 'glad' }), h(1, '#403533', 'curl', '#db8a86', { mood: 'wide', more: 'flower' }),
];
const head = (n: number): Art => ({
  w: 120, h: 120, draw: (s) => {
    const p = HEADS[n], old = p.cut === 'bun' || p.hair > '#cc';
    const hair = wash(p.hair, { size: 9, blotch: 0.28, rim: 4 }), face = oval(0, 6, 25, 28);
    const backHair: Record<Head['cut'], Form | null> = {
      bun: circle(0, 42, 13), short: null, bald: null, cap: null, bob: blob([[-32, 18], [-20, 38], [20, 38], [32, 18], [33, -14], [20, -20], [-20, -20], [-33, -14]]),
      long: blob([[-31, 20], [-18, 39], [18, 39], [31, 20], [36, -30], [26, -46], [-26, -46], [-36, -30]]), curl: join(...[0, 1, 2, 3, 4, 5, 6].map((i) => circle(Math.cos(i * 0.62 - 0.3) * 30, 12 + Math.sin(i * 0.62 - 0.3) * 27, 14))),
      tail: join(circle(30, 22, 13), blob([[24, 26], [40, 16], [42, -12], [32, -24], [28, 0]])),
    };
    const b = backHair[p.cut]; if (b) brush(s, b, hair, { wob: 2 });
    const body = blob([[-46, -60], [-40, -34], [-14, -24], [14, -24], [40, -34], [46, -60]]);
    brush(s, body, p.cloth);
    brush(s, box(0, -22, 17, 16, 5), wash(p.skin, { rim: 2 }), { line: 0 });
    if (p.more === 'scarf') brush(s, blob([[-22, -20], [0, -30], [22, -20], [18, -34], [0, -40], [-18, -34]]), '#e8d9b0');
    brush(s, join(circle(-25, 4, 5), circle(25, 4, 5)), wash(p.skin, { rim: 2 }));
    brush(s, face, wash(p.skin, { size: 20, blotch: 0.08, rim: 6, edge: 0.12 }), { wob: 0.6 });
    for (const q of [-1, 1]) s.put(circle(q * 14, -4, 7), '#e4766a', { soft: 6, alpha: 0.35 });
    // Eyes, brows, mouth
    const m = p.mood ?? 'calm';
    for (const q of [-1, 1]) {
      if (m === 'glad') s.put(line([[q * 10 - 5, 5], [q * 10, 9], [q * 10 + 5, 5]], 2.4), C.ink);
      else { s.put(oval(q * 10, 6, m === 'wide' ? 3.6 : 3, m === 'wide' ? 4.6 : 3.6), C.ink); s.put(circle(q * 10 + 1, 7.6, 1.1), '#ffffff'); }
      s.put(line([[q * 10 - 5, 15 + (q > 0 ? 1 : 0)], [q * 10, 17], [q * 10 + 5, 15 + (q > 0 ? 0 : 1)]], 1.7), C.ink, { alpha: 0.6 });
    }
    s.put(line([[1, 3], [3, -2], [0, -3]], 1.4), C.ink, { alpha: 0.5 });
    if (p.beard) brush(s, blob([[-19, -6], [-8, -8], [0, -6], [8, -8], [19, -6], [13, -24], [0, -30], [-13, -24]]), wash(p.beard, { size: 7, blotch: 0.3 }), { line: 1 });
    if (m === 'wide') brush(s, oval(0, -11, 4.5, 5), '#a84f45', { line: 1 }); else s.put(line([[-6, -10], [0, m === 'glad' ? -14 : -11.5], [6, -10]], 2), '#8a3f38');
    if (old) for (const q of [-1, 1]) s.put(line([[q * 17, 1], [q * 20, -1]], 1), C.ink, { alpha: 0.4 });
    // Hair in front
    const front: Record<Head['cut'], Form | null> = {
      bun: blob([[-27, 10], [-24, 30], [0, 38], [24, 30], [27, 10], [16, 22], [0, 26], [-16, 22]]), short: blob([[-27, 8], [-27, 28], [-6, 39], [18, 36], [28, 22], [26, 8], [18, 20], [2, 18], [-14, 23]]),
      bald: null, bob: blob([[-29, 2], [-28, 28], [0, 40], [28, 28], [29, 2], [20, 18], [0, 17], [-20, 18]]), long: blob([[-28, 0], [-26, 28], [0, 40], [26, 28], [28, 0], [14, 24], [2, 30], [-12, 24]]),
      curl: join(circle(-18, 27, 10), circle(-4, 32, 10), circle(10, 31, 10), circle(21, 24, 9)), cap: null, tail: blob([[-27, 6], [-25, 28], [0, 38], [25, 28], [27, 12], [10, 26], [-8, 20], [-18, 14]]),
    };
    const f = front[p.cut]; if (f) brush(s, f, hair, { wob: 1.5 });
    if (p.cut === 'bald') brush(s, join(circle(-26, 14, 6), circle(26, 14, 6)), hair, { line: 1 });
    if (p.cut === 'cap') { brush(s, join(circle(-24, 8, 6), circle(24, 8, 6)), hair, { line: 1 }); brush(s, blob([[-29, 20], [-22, 40], [0, 46], [22, 40], [29, 20], [0, 24]]), lighter(p.cloth)); brush(s, blob([[-31, 21], [0, 27], [36, 20], [34, 14], [0, 19], [-30, 15]]), p.cloth); }
    if (p.specs) for (const q of [-1, 1]) { s.put(circle(q * 11, 5, 8), '#ffffff', { alpha: 0.25 }); pencil(s, circle(q * 11, 5, 8), 2, 0.9); }
    if (p.more === 'phones') { s.put(line([[-29, 6], [-24, 34], [0, 44], [24, 34], [29, 6]], 4), '#54403a'); brush(s, join(box(-29, 3, 11, 19, 5), box(29, 3, 11, 19, 5)), '#e2674f'); }
    if (p.more === 'bow') brush(s, join(poly([[8, 40], [-8, 48], [-8, 32]], 3), poly([[8, 40], [24, 48], [24, 32]], 3)), '#e2674f');
    if (p.more === 'flower') { s.push(20, 32, 0.34); flower(n % 6).draw(s); s.pop(); }
  },
});
const lighter = (c: string): string => '#' + mix(c, '#ffffff', 0.25).slice(0, 3).map((v) => Math.round(v).toString(16).padStart(2, '0')).join('');

const cat: Art = {
  w: 100, h: 110, draw: (s) => {
    const fur = wash('#e9a45e', { size: 12, blotch: 0.2, rim: 5 });
    shade(s, oval(0, -40, 32, 8), 0, -4, 0.4, 5);
    s.put(line([[22, -38], [42, -30], [42, -6], [34, 6]], [11, 10, 8, 6]), fur); 
    brush(s, blob([[-24, -44], [-22, -12], [-10, 8], [12, 8], [24, -14], [26, -44]]), fur);
    s.put(blob([[-10, -44], [-10, -16], [2, -4], [12, -18], [12, -44]]), '#fdf3e2', { alpha: 0.9 });
    brush(s, join(poly([[-26, 30], [-24, 50], [-8, 40]], 2), poly([[26, 30], [24, 50], [8, 40]], 2)), fur);
    brush(s, oval(0, 22, 28, 22), fur);
    s.put(oval(0, 14, 13, 9), '#fdf3e2');
    for (const x of [-8, 0, 8]) s.put(line([[x, 42], [x * 0.8, 33]], [3, 1]), '#b96f34', { alpha: 0.8 });
    for (const q of [-1, 1]) { s.put(line([[q * 12 - 6, 23], [q * 12, 20], [q * 12 + 6, 23]], 2.4), C.ink); for (const y of [12, 16]) s.put(line([[q * 15, y], [q * 34, y + 2 + (y - 14)]], 0.9), C.ink, { alpha: 0.6 }); }
    s.put(poly([[-3, 18], [3, 18], [0, 14]], 1), '#c26d57'); s.put(line([[-7, 12], [-3, 9.5], [0, 13], [3, 9.5], [7, 12]], 1.6), C.ink);
    for (const x of [-9, 11]) brush(s, oval(x, -44, 9, 6), '#fdf3e2', { line: 1.2 });
  },
};

const scissors = (s: Sheet, open: number): void => {
  for (const q of [-1, 1]) {
    s.push(0, 0, 1, q * open);
    brush(s, blob([[0, -4], [5 * q, 20], [2 * q, 44], [-3 * q, 20]]), '#c9ced0', { line: 1.4 });
    s.put(line([[-1 * q, -2], [-9 * q, -20]], 6), '#c26d57');
    s.put(minus(oval(-13 * q, -33, 12, 15), oval(-13 * q, -33, 6.5, 9.5)), wash('#d9705f', { size: 8, rim: 3 })); pencil(s, oval(-13 * q, -33, 12, 15), 1.2, 0.6);
    s.pop();
  }
  s.put(circle(0, 0, 3.4), C.ink);
};

const ico = (draw: (s: Sheet) => void): Art => ({ w: 72, h: 72, draw });
const arrow = (s: Sheet, pts: P[], a: number, c = C.ink): void => { const [x, y] = pts[pts.length - 1]; s.put(line(pts, 6), c); s.push(x, y, 1, a); s.put(poly([[12, 0], [-6, 11], [-6, -11]], 2), c); s.pop(); };

export const ART: Record<string, Art> = {
  'bg-day': { w: 720, h: 1280, k: 1, draw: (s) => { paper(s, C.sky, '#fbf1df'); cloud(s, -210, 520, 60); cloud(s, 220, 430, 46); roofs(s, 60, 3, 0.35, '#d9c3b4'); roofs(s, -90, 8, 0.45, '#cdb39e'); s.put(box(0, -520, 760, 330, 0), wash('#cbb492', { size: 120, rim: 1, edge: 0 })); s.put(box(0, -352, 760, 26), '#a58a6c', { soft: 10, alpha: 0.5 }); for (let i = 0; i < 60; i++) s.put(oval((hash(i, 1) - 0.5) * 720, -380 - hash(i, 2) * 260, 26 + hash(i, 3) * 26, 9), '#a88d70', { alpha: 0.16, soft: 3 }); s.grain(0.03); } },
  'bg-title': { w: 720, h: 1280, k: 1, draw: (s) => {
    paper(s, '#bfdde4', '#fdf0da'); cloud(s, -190, 560, 70); cloud(s, 200, 470, 56); s.put(circle(230, 560, 60), '#fff3c4', { soft: 60, alpha: 0.8 });
    roofs(s, 120, 5, 0.3, '#d6bfb4');
    // The big old wall that fills the lower half.
    const b = rough(box(0, -250, 640, 860, 16), 5, 40, 3);
    shade(s, b, 6, -8, 0.3, 12); s.put(b, wash('#efdcc4', { size: 90 }));
    for (let y = 0; y < 13; y++) for (let x = -1; x < 6; x++) {
      const r = hash(x, y, 14), cx = -260 + x * 118 + (y % 2) * 59, cy = 145 - y * 62;
      s.put(rough(box(cx, cy, 108, 53, 7), 2.4, 14, x + y * 9), wash(r > 0.7 ? '#e3b192' : r > 0.35 ? C.brick : C.brick2, { size: 40, seed: x + y, rim: 7, edge: 0.14 }), { alpha: 0.9, within: box(0, -250, 622, 842, 10) });
    }
    s.put(all(720, 1280), (x, y) => [255, 246, 220, 0.2 * smooth((y / 900 - x / 700) + 0.4)], { mode: 'atop' });
    s.put(box(0, -640, 760, 120), wash(C.soil, { size: 50 })); s.put(box(0, -578, 760, 20), C.leaf, { soft: 12, alpha: 0.5 }); s.grain(0.03);
  } },
  goal: { w: 210, h: 210, k: 1, draw: (s) => { s.put(circle(0, 0, 104), glow(0, 0, 100, '#fff6c8', '#fff0a800')); s.put(circle(0, 0, 58), '#fffbe0', { soft: 26, alpha: 0.7 }); } },
  pane: { w: 104, h: 104, draw: (s) => pane(s, 0) },
  'pane-lit': { w: 104, h: 104, draw: (s) => pane(s, 1) },
  shutter: { w: 104, h: 104, draw: (s) => { shade(s, box(0, 0, 88, 84, 7), 2, -4, 0.35, 5); for (const q of [-1, 1]) { const f = box(q * 21, 1, 41, 80, 4); brush(s, f, wash('#8da39a', { size: 18, rim: 4 })); for (let y = -30; y < 36; y += 9) s.put(box(q * 21, y, 31, 3, 1), C.ink, { alpha: 0.28 }); } brush(s, box(0, -43, 96, 9, 4), '#e6cfae'); } },
  stone: { w: 100, h: 100, draw: (s) => { const f = blob([[-42, -20], [-38, 22], [-14, 41], [22, 40], [42, 18], [40, -24], [16, -41], [-22, -40]]); shade(s, f, 3, -5, 0.4, 5); brush(s, f, wash(C.stone, { size: 22, blotch: 0.24, rim: 9, edge: 0.3 }), { wob: 2 }); s.put(oval(-12, 18, 20, 9, 20), '#ffffff', { alpha: 0.3, soft: 8 }); s.put(line([[-6, 30], [2, 8], [-4, -10], [6, -30]], [2, 1, 1.6, 0.4]), C.ink, { alpha: 0.4 }); for (let i = 0; i < 5; i++) s.put(oval(-26 + i * 12, -32 + hash(i, 3) * 8, 9, 5), C.leaf, { alpha: 0.4, soft: 4 }); } },
  root: { w: 130, h: 70, draw: (s) => { s.put(oval(0, -16, 58, 15), wash(C.soil, { size: 14 })); s.put(oval(-14, -12, 24, 6), '#a88468', { soft: 6, alpha: 0.6 }); for (const [x, w] of [[-34, 5], [-16, 7], [14, 7], [32, 5]]) s.put(line([[0, 8], [x * 0.6, -6], [x, -16]], [10, w, 2]), wash('#7a8648', { size: 9 })); s.put(line([[0, 35], [1, 16], [0, -8]], [13, 16, 20]), wash('#7a8648', { size: 9, rim: 3 })); for (let i = 0; i < 8; i++) { s.push((i < 4 ? -56 : 26) + (i % 4) * 10, -18, 0.7, 60 + hash(i, 4) * 60); leaf(s, 26, 14, C.leaf, C.deep); s.pop(); } } },
  leaf: { w: 52, h: 34, draw: (s) => { s.push(-22, 0); leaf(s, 44, 26, C.leaf, '#93b657'); s.pop(); } },
  'leaf-young': { w: 52, h: 34, draw: (s) => { s.push(-22, 0); leaf(s, 42, 22, C.young, '#d2de87'); s.pop(); } },
  'leaf-cold': { w: 52, h: 34, draw: (s) => { s.push(-22, 0); leaf(s, 44, 26, '#d8b04a', '#c9844a'); s.pop(); } },
  'leaf-kudzu': { w: 70, h: 60, draw: (s) => { for (const [a, k] of [[62, 0.8], [-62, 0.8], [0, 1]]) { s.push(-20, 0, k, a); brush(s, blob([[0, 0], [14, 15], [34, 12], [44, 0], [34, -12], [14, -15]]), wash(C.kudzu, { to: C.kudzu2, size: 12, rim: 3 }), { line: 1.2 }); s.put(line([[3, 0], [38, 0]], [1.4, 0.4]), '#dfe6df', { alpha: 0.6 }); s.pop(); } } },
  tip: { w: 60, h: 60, draw: (s) => { s.put(circle(0, 0, 24), '#fffbe6', { soft: 12, alpha: 0.6 }); s.push(-14, 0); leaf(s, 38, 20, '#cfe07a', C.young); s.pop(); s.push(-12, 0, 0.6, 40); leaf(s, 30, 18, C.young, C.leaf); s.pop(); s.push(-12, 0, 0.6, -40); leaf(s, 30, 18, C.young, C.leaf); s.pop(); } },
  'tip-shut': { w: 60, h: 60, draw: (s) => { s.push(-12, 0, 0.8); leaf(s, 34, 22, C.deep, '#3f6238'); s.pop(); s.put(circle(-12, 0, 7), wash(C.deep, { size: 6 })); } },
  'tip-kudzu': { w: 60, h: 60, draw: (s) => { s.put(line([[-20, 0], [0, 3], [12, 12], [18, 4], [12, -2]], [9, 7, 5, 3, 2]), C.kudzu2); s.push(-14, 0, 0.7, -35); leaf(s, 30, 20, C.kudzu, C.kudzu2); s.pop(); } },
  drop: { w: 30, h: 38, draw: (s) => { const f = blob([[0, 17], [8, -1], [7, -10], [0, -14], [-7, -10], [-8, -1]]); s.put(f, wash('#8cc7de', { to: '#5fa3c7', size: 9, rim: 3 })); pencil(s, f, 1.3, 0.7); s.put(circle(-2.5, -5, 2.6), '#ffffff', { alpha: 0.9 }); } },
  pick: { w: 110, h: 110, draw: (s) => { for (let i = 0; i < 12; i++) { s.push(0, 0, 1, i * 30); s.put(line([[44, -7], [46, 0], [44, 7]], [3, 5, 3]), '#e2674f'); s.pop(); } s.put(circle(0, 0, 46), '#fffbe6', { soft: 10, alpha: 0.25, mode: 'under' }); } },
  dot: { w: 16, h: 16, draw: (s) => { s.put(circle(0, 0, 6.6), '#fffdf2').put(circle(0, 0, 4.6), '#8fbf45'); } },
  'dot-kudzu': { w: 16, h: 16, draw: (s) => { s.put(circle(0, 0, 6.6), '#fffdf2').put(circle(0, 0, 4.6), C.kudzu2); } },
  'dot-end': { w: 34, h: 34, draw: (s) => { s.put(minus(circle(0, 0, 14), circle(0, 0, 8)), '#fffdf2').put(minus(circle(0, 0, 12.5), circle(0, 0, 9.5)), '#6f9a36'); } },
  aim: { w: 12, h: 12, draw: (s) => { s.put(circle(0, 0, 4.4), '#e2674f').put(circle(0, 0, 2.4), '#fffdf2'); } },
  warn: { w: 110, h: 110, draw: (s) => { s.put(minus(circle(0, 0, 50), circle(0, 0, 43)), '#e2674f', { alpha: 0.9 }); s.put(circle(0, 0, 44), '#e2674f', { alpha: 0.18 }); } },
  mark: { w: 40, h: 40, draw: (s) => { for (const a of [45, -45]) { s.push(0, 0, 1, a); s.put(rough(line([[-13, 0], [13, 0]], [3, 5]), 0.8, 5), '#fff8e6'); s.put(rough(line([[-11, 0], [11, 0]], [1.6, 3]), 0.8, 5), '#c26d57'); s.pop(); } } },
  scissors: { w: 90, h: 100, draw: (s) => scissors(s, 17) },
  'scissors-shut': { w: 90, h: 100, draw: (s) => scissors(s, 3) },
  can: { w: 100, h: 80, draw: (s) => { brush(s, box(8, -8, 44, 44, 8), '#7fa3a8'); s.put(line([[-12, -16], [-28, 8], [-40, 22]], [8, 6, 5]), '#6b9197'); brush(s, oval(-41, 24, 9, 5, 40), '#7fa3a8'); pencil(s, minus(oval(30, -4, 16, 20), oval(30, -4, 11, 15)), 1.5); s.put(line([[-4, 14], [8, 34], [22, 14]], 5), '#6b9197'); } },
  cat,
  day: { w: 40, h: 40, draw: (s) => { s.push(-13, -10, 0.86, 40); leaf(s, 40, 26, C.young, C.leaf); s.pop(); } },
  'day-gone': { w: 40, h: 40, draw: (s) => { s.push(-13, -10, 0.86, 40); s.put(leafForm(40, 26), C.ink, { alpha: 0.14 }); s.pop(); } },
  petal: { w: 44, h: 44, draw: (s) => { s.push(0, 0, 1, 14); brush(s, heart(17), wash(C.petal, { to: '#f7c4c8', size: 10 }), { line: 1.3 }); s.pop(); } },
  hand: { w: 90, h: 110, draw: (s) => { const f = join(line([[-6, 44], [-4, 0]], 17), blob([[-20, 8], [-8, 14], [8, 12], [26, 6], [32, -10], [28, -36], [10, -50], [-10, -46], [-24, -24], [-36, -8], [-30, 2]])); shade(s, f, 4, -5, 0.35, 6); s.put(grow(f, 3), C.ink); s.put(f, wash('#fdeed8', { size: 18, blotch: 0.06, rim: 6 })); for (const x of [6, 17]) s.put(line([[x, 8], [x + 2, -8]], 2.2), C.ink, { alpha: 0.6 }); brush(s, box(8, -50, 44, 12, 4), '#e2674f', { line: 1.4 }); } },
  bubble: { w: 640, h: 128, k: 1.5, draw: (s) => { const f = join(box(26, 0, 560, 104, 26), poly([[-250, 14], [-290, -10], [-250, -18]], 2)); shade(s, f, 3, -5, 0.22, 7); brush(s, f, wash('#fffaf0', { size: 80, blotch: 0.04, rim: 8, edge: 0.06 }), { line: 1.8 }); } },
  'i-again': ico((s) => { s.put({ ...minus(circle(0, 0, 25), circle(0, 0, 18)), d: (x, y) => Math.max(Math.abs(Math.hypot(x, y) - 21) - 3.5, x > 0 && y > 0 && y > x * 0.35 ? 4 : -9) }, C.ink); s.push(18, 11, 1, 125); s.put(poly([[13, 0], [-8, 12], [-8, -12]], 2), C.ink); s.pop(); }),
  'i-before': ico((s) => { s.push(12, -2, 0.62, 0); scissors(s, 17); s.pop(); arrow(s, [[4, -26], [-14, -26], [-22, -26]], 180); s.put(line([[-28, 14], [-28, -10]], 5), C.ink); }),
  'i-menu': ico((s) => { for (const y of [15, 0, -15]) s.put(rough(box(0, y, 40, 7, 3), 1), C.ink); }),
  'i-back': ico((s) => arrow(s, [[24, 0], [0, 2], [-14, 0]], 180)),
  'i-lock': ico((s) => { s.put(minus(circle(0, 8, 15), circle(0, 8, 9)), C.ink); brush(s, box(0, -10, 40, 30, 6), '#d7b35f'); s.put(circle(0, -8, 4), C.ink); }),
  'i-rice': ico((s) => { brush(s, blob([[-28, 8], [-20, -20], [0, -28], [20, -20], [28, 8]]), '#7fa3a8'); brush(s, oval(0, 8, 28, 10), wash('#fdf8ea', { size: 8 })); for (const x of [-10, 2, 12]) s.put(oval(x, 8 + (x % 3), 4, 1.6, 20), '#dccfae'); s.put(line([[-8, 20], [-4, 27], [-8, 33]], 2), '#ffffff', { alpha: 0.9 }); }),
  'i-twine': ico((s) => { brush(s, circle(-3, 0, 24), wash('#d7b07a', { size: 10, blotch: 0.3 })); for (let i = -3; i < 4; i++) s.put(line([[-24, i * 6 - 6], [-3, i * 6 + 5], [18, i * 6 - 3]], 1.6), '#8f6438', { alpha: 0.7, within: circle(-3, 0, 23) }); s.put(line([[12, -18], [28, -22], [26, -10], [33, -4]], 3), '#b98a52'); }),
  'i-bud': ico((s) => { s.put(line([[-26, -22], [-4, -14], [24, -20]], 9), wash('#6f7d42', { size: 9 })); s.put(line([[-2, -14], [2, 4]], 5), C.leaf); s.push(2, 2, 1, 65); leaf(s, 28, 18, C.young, '#d2de87'); s.pop(); s.push(2, 0, 0.9, 125); leaf(s, 28, 18, C.young, C.leaf); s.pop(); }),
  'i-stone': ico((s) => { s.push(0, 0, 0.62); ART['stone'].draw(s); s.pop(); }),
  'i-pane': ico((s) => { s.push(0, 0, 0.62); pane(s, 0); s.pop(); }),
  'i-pot': ico((s) => { s.push(0, 0, 0.66); pot(0).draw(s); s.pop(); }),
  'i-kudzu': ico((s) => { s.push(0, 0, 0.95); ART['leaf-kudzu'].draw(s); s.pop(); }),
  'i-rub': ico((s) => { s.push(0, 0, 1, 25); brush(s, box(8, 0, 26, 28, 4), '#f1ebdf'); brush(s, box(-14, 0, 20, 28, 4), '#e98a9b'); s.pop(); }),
  'i-cut': ico((s) => { s.push(0, -2, 0.7, -20); scissors(s, 17); s.pop(); }),
};
for (let i = 0; i < 8; i++) ART['house-' + i] = house(i);
for (let i = 0; i < 6; i++) { ART['pot-' + i] = pot(i); ART['flower-' + i] = flower(i); }
for (let i = 0; i < 24; i++) ART['head-' + i] = head(i);

/** Faces of buttons and sheets, made to size. */
export function plate(kind: string, w: number, hh: number): Art {
  return {
    w: w + 16, h: hh + 16, k: w * hh > 200000 ? 1.25 : 2, draw: (s) => {
      if (kind === 'sheet') {
        const f = box(0, 0, w, hh, 20);
        shade(s, f, 0, -6, 0.4, 8); brush(s, f, wash('#fdf5e4', { size: 120, blotch: 0.05, rim: 16, edge: 0.07 }), { wob: 2, line: 2 });
        pencil(s, grow(f, -12), 1.2, 0.25); s.grain(0.025); return;
      }
      if (kind === 'tile') { const f = box(0, 0, w, hh, 14); shade(s, f, 0, -4, 0.25, 5); brush(s, f, wash('#fffaf0', { size: 50, blotch: 0.05, rim: 7, edge: 0.08 })); return; }
      const [a, b] = kind === 'main' ? ['#8fb458', '#6f9a4a'] : kind === 'red' ? ['#e58a76', '#cf6a5a'] : kind === 'bare' ? ['#fffaf0', '#f3e6cf'] : ['#fbf0db', '#ecd9b8'];
      const f = box(0, 2, w - 4, hh - 8, Math.min(hh * 0.36, 26)), dark = kind === 'main' ? '#4f7540' : kind === 'red' ? '#a84f45' : '#b99a76';
      if (kind !== 'bare') { shade(s, f, 0, -7, 0.3, 5); s.put(rough(move(f, 0, -5), 1), dark); }
      brush(s, f, wash(a, { to: b, y1: hh / 2, y0: -hh / 2, size: 34, blotch: 0.12, rim: 7, edge: 0.12 }), { line: 1.8 });
      s.put(line([[-w / 2 + 26, hh / 2 - 13], [0, hh / 2 - 11], [w / 2 - 34, hh / 2 - 13]], [2, 6, 2]), '#ffffff', { alpha: 0.35, soft: 2 });
    },
  };
}
