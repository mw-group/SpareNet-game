// Everything that is seen in Where the Shadow Falls. Each thing has one name; `art.get(name)` gives a picture for it: the file of
// that name if there is one (have.ts), otherwise the painting below. Look: big flat shapes of a desert evening, no lines anywhere.
// People are bright, the shadow folk are the colour of a shadow with two lit eyes.

import type { Ctx } from '../../../engine/api/core';
import { paint, type Paint } from '../../../engine/api/paint';
import { box, oval, Sheet, smooth, type Pt } from './brush';
import { HAVE } from './have';

export const C = { night: '#24173c', plum: '#4a2350', wine: '#83284a', orange: '#e36a37', amber: '#f2a94b', sand: '#fbdca6', cream: '#fff4dc', ours: '#24317a', theirs: '#8f1f3d', teal: '#2d6f68', leaf: '#4c9382', pale: '#cdb9d8', red: '#d8433f' };
type How = (s: Sheet) => void | Generator<undefined>;
type Row = [w: number, h: number, k: number, how: How];
const flip = (p: Pt[]): Pt[] => p.map(([x, y]) => [-x, y]);
const round = (x: number, y: number, r: number): Pt[] => Array.from({ length: 120 }, (_, i) => [x + r * Math.cos(i * Math.PI / 60), y + r * Math.sin(i * Math.PI / 60)] as Pt);
/** A flat shape, and the half that turns away from the light a little darker. */
const cut = (s: Sheet, p: Pt[], tone: string, dark = ''): void => { s.fill(p, tone); if (dark) { const w = Math.max(...p.map((v) => v[0])) - Math.min(...p.map((v) => v[0])); s.lay(s.area(p.map(([x, y]) => [x + w * 0.55, y] as Pt)), dark, { within: s.area(p) }); } };
const eyes = (s: Sheet, x: number, y: number, d: number, r: number, tone: string): void => { for (const k of [-1, 1]) s.fill(oval(x + k * d, y, r, r * 1.2), tone); };

// ───────── people ─────────

const skin = '#e9b27c', brown = '#33203a';
const legs = (s: Sheet, tone: string, w = 13): void => { for (const k of [-1, 1]) s.fill(box(k * w, -112, 16, 30, 6), tone); };
const head = (s: Sheet, y: number, r = 34): void => { cut(s, oval(0, y, r, r * 0.98), skin, '#d6935f'); eyes(s, 0, y - 3, r * 0.36, r * 0.1, brown); };
const PEOPLE: Record<string, (s: Sheet) => void> = {
  yan: (s) => { legs(s, brown); cut(s, smooth([[-26, 14], [-46, -60], [-52, -102], [52, -102], [46, -60], [26, 14]]), '#3553a8', '#2a4390'); s.fill(box(0, -40, 74, 14, 4), C.cream); head(s, 44); s.fill(smooth([[-37, 40], [-40, 74], [-10, 92], [26, 88], [40, 62], [36, 40], [22, 62], [-14, 64]]), brown); s.fill(oval(4, 98, 14, 13), brown); s.fill([[-20, 104], [28, 92], [26, 88], [-22, 100]], C.amber); s.fill(box(48, -46, 20, 44, 5), brown); s.fill(oval(-46, -44, 11), skin); s.fill(oval(44, -30, 11), skin); },
  chun: (s) => { legs(s, '#7a3142'); cut(s, smooth([[-24, 12], [-56, -64], [-62, -100], [62, -100], [56, -64], [24, 12]]), '#e8566a', '#d04158'); head(s, 40); s.fill(smooth([[-36, 26], [-44, 60], [-24, 84], [24, 84], [44, 60], [36, 26], [30, 58], [-26, 62]]), '#51263a'); for (const k of [-1, 1]) s.fill(oval(k * 40, 34, 11, 18), '#51263a'); s.fill(box(0, 88, 92, 12, 6), C.amber); for (const [x, t] of [[-32, C.cream], [-12, C.red], [10, C.amber], [30, C.cream]] as [number, string][]) { s.fill(oval(x, 102, 13), t); s.fill(oval(x, 102, 5), C.orange); } for (const k of [-1, 1]) s.fill(oval(k * 46, -40, 11), skin); },
  geng: (s) => { legs(s, brown); cut(s, smooth([[-30, 14], [-44, -50], [-48, -102], [48, -102], [44, -50], [30, 14]]), '#4b8a6c', '#397258'); head(s, 40, 32); s.fill(smooth([[-22, 24], [-26, 8], [0, -10], [26, 8], [22, 24], [0, 16]]), C.cream); s.fill([[-62, 62], [0, 108], [62, 62]], '#d9a14c'); s.fill([[0, 108], [62, 62], [14, 62]], '#bf8537'); s.fill(box(56, 0, 7, 150, 3), brown); s.fill(box(56, 74, 34, 40, 9), C.amber); s.fill(box(56, 74, 18, 24, 6), C.cream); s.fill(oval(50, -34, 11), skin); s.fill(oval(-44, -38, 11), skin); },
  mo: (s) => { for (const k of [-1, 1]) s.fill(box(k * 24, -114, 26, 28, 8), brown); cut(s, smooth([[-44, 30], [-82, -30], [-78, -104], [78, -104], [82, -30], [44, 30]]), '#f1e3c8', '#ddc8a4'); s.fill(box(0, -56, 156, 18, 5), '#a4583b'); head(s, 56, 36); s.fill(smooth([[-38, 60], [-34, 90], [0, 100], [34, 90], [38, 60], [0, 82]]), '#a4583b'); s.fill(smooth([[-20, 40], [0, 46], [20, 40], [12, 26], [-12, 26]]), brown); s.fill(oval(0, 34, 7, 4), skin); for (const k of [-1, 1]) s.fill(oval(k * 78, -44, 15), skin); },
  keeper: (s) => { cut(s, smooth([[-28, 16], [-58, -60], [-66, -118], [66, -118], [58, -60], [28, 16]]), '#6d4a86', '#5a3a72'); s.fill(box(0, -58, 100, 12, 4), C.amber); head(s, 42, 33); s.fill(smooth([[-26, 34], [-24, -2], [0, -34], [24, -2], [26, 34], [0, 22]]), '#e9e2ee'); s.fill(smooth([[-36, 44], [-30, 76], [0, 86], [30, 76], [36, 44], [0, 64]]), '#e9e2ee'); s.fill(oval(0, 92, 30, 10), C.amber); s.fill([[-4, 92], [22, 92], [-4, 122]], C.amber); for (const k of [-1, 1]) s.fill(oval(k * 50, -50, 11), skin); },
};

// ───────── the shadow folk ─────────

const dark = '#421437', deep = '#300c2b', lit = '#ffb35a';
const FOLK: Record<string, (s: Sheet) => void> = {
  tile: (s) => { cut(s, smooth([[-46, -112], [-54, -60], [-40, -34], [40, -34], [54, -60], [46, -112]]), dark, deep); s.fill([[-78, -44], [-50, 4], [50, 4], [78, -44]], deep); for (const x of [-44, -15, 15, 44]) s.fill(oval(x, -44, 16, 12), dark); eyes(s, 0, -74, 17, 6, lit); },
  pole: (s) => { for (const x of [-9, 9]) s.fill(box(x, -100, 8, 40, 4), deep); cut(s, box(0, -4, 34, 200, 12), dark, deep); for (const y of [-52, 4, 60]) s.fill(box(0, y, 42, 8, 4), deep); s.fill(smooth([[14, 70], [46, 96], [58, 92], [40, 70]]), dark); s.fill(smooth([[-14, 30], [-44, 50], [-56, 46], [-40, 26]]), dark); eyes(s, 0, 34, 8, 5, lit); },
  door: (s) => { for (const k of [-1, 1]) s.fill(box(k * 34, -114, 20, 20, 4), deep); cut(s, box(0, -20, 140, 176, 8), dark, deep); s.fill(box(0, 42, 140, 12), deep); s.fill(box(0, -72, 140, 12), deep); s.fill(oval(46, -20, 9), lit); eyes(s, -6, 8, 20, 7, lit); },
  lamp: (s) => { s.fill([[-22, -80], [-44, -118], [-26, -118], [-6, -84]], deep); s.fill([[16, -80], [44, -104], [52, -92], [28, -70]], deep); cut(s, smooth([[-36, -80], [-54, -30], [-36, 22], [36, 22], [54, -30], [36, -80]]), dark, deep); s.fill(smooth([[-26, -66], [-38, -30], [-26, 8], [26, 8], [38, -30], [26, -66]]), '#a8364a'); s.fill(box(0, 26, 52, 10, 3), deep); s.fill(box(0, -82, 52, 10, 3), deep); s.lay(s.line(oval(0, 40, 20, 18, 0, 0, 180), 6), deep); eyes(s, 0, -26, 14, 6, C.cream); },
  tower: (s) => { cut(s, [[-70, -120], [-52, -20], [52, -20], [70, -120]], dark, deep); s.fill([[-80, -26], [-50, 2], [50, 2], [80, -26]], deep); cut(s, box(0, 28, 72, 56), dark, deep); s.fill([[-62, 50], [-36, 78], [36, 78], [62, 50]], deep); cut(s, box(0, 94, 44, 36), dark, deep); s.fill([[-40, 108], [0, 140], [40, 108]], deep); s.fill(box(0, -84, 34, 60, 14), deep); eyes(s, 0, 28, 16, 7, lit); },
  brolly: (s) => { s.fill(box(0, -70, 10, 90, 4), deep); s.fill(box(0, -114, 34, 10, 4), deep); cut(s, smooth([[-84, -20], [-66, 40], [-26, 74], [0, 82], [26, 74], [66, 40], [84, -20], [56, -8], [28, -22], [0, -8], [-28, -22], [-56, -8]]), dark, deep); s.fill(box(0, 90, 8, 20, 3), deep); s.fill(oval(0, 26, 20, 17), C.cream); s.fill(oval(4, 24, 9, 11), brown); s.fill(smooth([[-16, -6], [16, -6], [10, -38], [0, -44], [-8, -36]]), '#c43f52'); },
  dial: (s) => { cut(s, smooth([[-34, 6], [-72, -60], [-84, -128], [84, -128], [72, -60], [34, 6]]), dark, deep); s.fill(oval(0, 48, 88, 88), deep); s.fill(oval(0, 48, 76, 76), dark); for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; s.fill(oval(Math.cos(a) * 64, 48 + Math.sin(a) * 64, i % 3 ? 4 : 7), lit); } s.fill([[-6, 48], [8, 40], [44, 96]], lit); eyes(s, 0, 24, 22, 8, C.cream); s.fill(box(0, -70, 90, 10, 3), lit); },
};

// ───────── things ─────────

const sign = (how: (s: Sheet) => void): Row => [64, 64, 2, how];
const bell = (s: Sheet, tone: string, low: string): void => { cut(s, smooth([[-10, 26], [-19, 10], [-21, -10], [-29, -20], [29, -20], [21, -10], [19, 10], [10, 26]]), tone, low); s.fill(oval(0, 27, 6), tone); s.fill(oval(0, -24, 7, 5), low); };
export const PAINTINGS: Record<string, Row> = {
  ...Object.fromEntries(Object.entries(PEOPLE).map(([n, how]) => ['s-' + n, [190, 260, 1.4, how] as Row])), ...Object.fromEntries(Object.entries(FOLK).map(([n, how]) => ['f-' + n, [190, 290, 1.4, how] as Row])),
  tree: [130, 150, 1.6, (s) => { s.fill(box(0, -48, 16, 44, 5), '#7a4038'); cut(s, smooth([[-54, -20], [-60, 20], [-30, 58], [22, 62], [58, 26], [54, -18], [0, -34]]), C.leaf, C.teal); s.fill(oval(-22, 26, 20, 13), '#6db097'); }],
  tree2: [130, 150, 1.6, (s) => { s.fill(box(0, -44, 14, 56, 5), '#7a4038'); cut(s, smooth([[-46, -26], [-34, 10], [-48, 12], [-24, 40], [0, 72], [24, 40], [48, 12], [34, 10], [46, -26]], true), C.teal, '#23585a'); s.fill(smooth([[-22, 6], [-8, 44], [-2, 22]]), C.leaf); }],
  stand: [110, 130, 1.6, (s) => { s.glow(0, 12, 54, C.amber, 0.7); s.fill([[-8, -8], [8, -8], [26, -58], [16, -58], [0, -20], [-16, -58], [-26, -58]], brown); s.fill(smooth([[-24, -8], [-32, 16], [-20, 40], [20, 40], [32, 16], [24, -8]]), C.amber); s.fill(oval(0, 14, 13, 17), C.cream); s.fill(box(0, 42, 34, 8, 3), brown); s.fill(box(0, -10, 34, 8, 3), brown); }],
  sun: [160, 160, 1.4, (s) => { s.fill(round(0, 0, 60), C.cream); s.fill(round(0, 0, 50), '#ffd879'); }], moon: [90, 90, 1.6, (s) => { s.fill(oval(0, 0, 34), C.cream); s.fill(oval(9, 5, 7), '#e3d3cb'); s.fill(oval(-11, -10, 5), '#e3d3cb'); }],
  bell: sign((s) => bell(s, C.wine, '#651c3c')), eye: sign((s) => { s.fill(smooth([[-28, 0], [0, 18], [28, 0], [0, -18]]), C.cream); s.fill(oval(0, 0, 11), C.plum); s.fill(oval(3, 3, 4), C.cream); }), undo: sign((s) => { s.lay(s.line(oval(2, -4, 17, 17, 0, -60, 170), 7), C.cream); s.fill([[-28, 0], [-4, 2], [-15, -18]], C.cream); }), bars: sign((s) => { for (const k of [-1, 1]) s.fill(box(k * 9, 0, 9, 34, 3), C.cream); }), left: sign((s) => { s.fill([[-22, 0], [8, 24], [16, 16], [0, 0], [16, -16], [8, -24]], C.cream); }),
  coin: sign((s) => { s.fill(oval(0, 0, 25), '#b9683a'); s.fill(oval(-3, 3, 21), '#e19a55'); s.fill(box(0, 0, 13, 13), '#8a4327'); }), lock: sign((s) => { s.lay(s.line(oval(0, 4, 12, 16, 0, 0, 180), 6), C.pale); s.fill(box(0, -10, 38, 28, 5), C.pale); }), tick: sign((s) => { s.lay(s.line([[-18, 0], [-5, -14], [20, 16]], 9), C.cream); }), finger: [82, 100, 1.6, (s) => { s.fill(smooth([[-10, 44], [-14, -4], [-28, -14], [-22, -28], [-2, -44], [24, -42], [32, -12], [26, 2], [8, 4], [8, 42]]), C.cream); }],
  sealA: sign((s) => { s.fill(oval(0, 0, 29), C.wine); for (const [x, y] of [[-11, -2], [11, -2], [0, 6]] as Pt[]) { s.fill(oval(x, y + 6, 6), C.cream); s.fill(smooth([[x - 9, y - 12], [x, y + 1], [x + 9, y - 12]]), C.cream); } }), sealB: sign((s) => { s.fill(oval(0, 0, 29), C.ours); bell(s, C.cream, C.pale); }), sealO: sign((s) => { s.fill(oval(0, 0, 29), C.night, { alpha: 0.35 }); }),
  stripes: [88, 88, 1.4, (s) => { for (let i = -6; i < 7; i++) s.lay(s.line([[i * 15 - 44, -44], [i * 15 + 44, 44]], 5), C.theirs, { within: s.area(box(0, 0, 88, 88)) }); }],
  hat: sign((s) => { s.fill([[-30, -16], [30, -16], [0, 28]], C.amber); s.fill([[0, 28], [30, -16], [6, -16]], '#c98434'); }), pad: sign((s) => { for (const k of [-1, 1]) { s.fill(smooth([[k * 4, -6], [k * 10, 16], [k * 28, 10], [k * 30, -14]]), C.red); s.fill(oval(k * 18, 2, 5), C.cream); } }), clogs: sign((s) => { for (const x of [-13, 13]) { s.fill(box(x, 0, 19, 48, 8), '#b9683a'); s.lay(s.line([[x - 7, -2], [x, 12], [x + 7, -2]], 4), C.cream); } }), coat: sign((s) => { cut(s, [[-14, 26], [-30, 8], [-24, -4], [-18, 0], [-20, -28], [20, -28], [18, 0], [24, -4], [30, 8], [14, 26]], '#4b8a6c', '#397258'); s.fill(box(0, -4, 5, 44), C.cream); }), cape: sign((s) => { s.fill(smooth([[-8, 26], [-32, -24], [-16, -20], [0, -28], [16, -20], [32, -24], [8, 26]]), '#d9a14c'); for (const x of [-14, 0, 14]) s.fill([[x - 2, 10], [x + 2, 10], [x * 1.4 + 2, -20], [x * 1.4 - 2, -20]], '#a86d2f'); }),
  /** Dunes that take the colour of the hour lying behind them. */
  dunes: [1660, 760, 0.8, (s) => { s.fill([[-830, 170], ...smooth([[-830, 170], [-560, 250], [-300, 190], [60, 260], [420, 180], [830, 250]] as Pt[], false, 6), [830, -380], [-830, -380]], C.wine, { alpha: 0.16 }); s.fill([[-830, 60], ...smooth([[-830, 60], [-460, 150], [-100, 60], [300, 130], [830, 50]] as Pt[], false, 6), [830, -380], [-830, -380]], C.plum, { alpha: 0.18 }); }],
  city: [1660, 760, 0.8, function* (s) { s.fill(box(0, 0, 1700, 800), C.orange); for (const [r, t] of [[560, '#ea8142'], [420, '#f09a4c'], [290, '#f6b75c']] as [number, string][]) { s.fill(round(330, 40, r), t); yield; } s.fill(round(330, 40, 170), C.cream); yield; const roof = (x: number, y: number, w: number, h: number, t: string): void => { s.fill(box(x, y + h / 2 - 200, w, h + 400), t); s.fill([[x - w * 0.62, y + h], [x - w * 0.36, y + h + w * 0.3], [x + w * 0.36, y + h + w * 0.3], [x + w * 0.62, y + h]], t); }; for (const [x, w, h] of [[-760, 150, 160], [-560, 110, 90], [-380, 170, 130], [-160, 90, 220], [20, 150, 80], [560, 130, 110], [720, 180, 170]]) roof(x, -110, w, h, '#b8475a'); yield; for (const [x, w, h] of [[-830, 120, 70], [-660, 130, 40], [-470, 90, 90], [-260, 120, 40], [660, 90, 60], [800, 120, 90]]) roof(x, -140, w, h, C.wine); yield; s.fill([[-830, -150], ...smooth([[-830, -150], [-300, -110], [300, -170], [830, -120]] as Pt[], false, 6), [830, -380], [-830, -380]], C.plum); }],
  dialface: [640, 640, 1, (s) => { s.fill(round(0, 0, 316), C.plum); s.fill(round(0, 0, 296), '#f6cf93'); s.fill(round(0, 0, 210), '#f0bd77'); s.fill([[-14, -6], [14, 6], [150, 190]], C.plum); }],
};

// ───────── the plates ─────────

const PLATES: Record<string, [string, string]> = { button: [C.plum, '#371a45'], main: [C.amber, '#d6822f'], dark: [C.night, C.night], paper: [C.cream, '#ecd3a4'], soft: ['#5d3a68', '#5d3a68'], blue: [C.ours, '#1a2460'], light: [C.sand, '#eabd7d'] };
export class Art {
  private brush: Paint; private names = new Map<string, string>();
  constructor(ctx: Ctx) { this.brush = paint(ctx); }
  get(name: string): string { const had = this.names.get(name); if (had) return had; if (HAVE[name]) { this.names.set(name, name); return name; } const row = PAINTINGS[name]; if (!row) throw new Error('no picture ' + name); const s = new Sheet(row[0], row[1], row[2]), g = row[3](s); if (g) while (!g.next().done); return this.keep(name, s, row); }
  /** Pictures begun, each with its own place: two in work at once must not start each other again. */ private work = new Map<string, { s: Sheet; g: Generator<undefined> }>();
  part(name: string, ms: number): boolean {
    if (this.has(name)) return true; if (HAVE[name]) { this.names.set(name, name); return true; } const row = PAINTINGS[name], end = Date.now() + ms; let now = this.work.get(name); if (!now) { const s = new Sheet(row[0], row[1], row[2]), g = row[3](s); if (!g) { this.keep(name, s, row); return true; } now = { s: s, g: g }; this.work.set(name, now); }
    while (Date.now() < end) if (now.g.next().done) { this.keep(name, now.s, row); this.work.delete(name); return true; } return false;
  }
  has(name: string): boolean { return this.names.has(name); }
  private keep(name: string, s: Sheet, [w, h]: Row): string { const made = 'ls-' + name; this.brush.write(made, s.pixels(), { width: w, height: h }); this.names.set(name, made); return made; }
  plate(kind: string, w: number, h: number): string { const key = `plate-${kind}-${Math.round(w)}x${Math.round(h)}`, had = this.names.get(key); if (had) return had; const [t, low] = PLATES[kind], s = new Sheet(w, h, 1.4), r = Math.min(26, h * 0.32); if (low !== t) { s.fill(box(0, -2, w - 2, h - 6, r), low); s.fill(box(0, 3, w - 2, h - 8, r), t); } else s.fill(box(0, 0, w - 2, h - 2, r), t); return this.keep(key, s, [w, h, 1, () => undefined]); }
}
