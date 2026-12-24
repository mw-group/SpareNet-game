// Everything to be seen, in flat pixels: warm colours for the inn, blue for the night. One name, one picture.
// A drawn picture with the same name in PICTURES takes the place of the painted one.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';

export const PICTURES: Record<string, string> = {};
export const PAL = { ink: '#1c1430', night: '#1f2a5e', blue: '#4a6cc0', sky: '#b4c6e6', cream: '#fff0cf', amber: '#ffb93f', orange: '#e9763a', red: '#b83a3f', wood: '#74402f', tan: '#d9a066', leaf: '#5f8a4a' };
const COL: Record<string, string> = { k: PAL.ink, n: PAL.night, b: PAL.blue, s: PAL.sky, c: PAL.cream, y: PAL.amber, o: PAL.orange, r: PAL.red, w: PAL.wood, t: PAL.tan, g: PAL.leaf, m: '#4a2838', f: '#8b2a38', h: '#9db0d8', i: '#c98a3a', j: '#3a5098', q: '#5a3024', z: '#141a40' };
const KEYS = Object.keys(COL), RGB = KEYS.map((k) => parseInt(COL[k].slice(1), 16));

/** A sheet of cells, each cell one colour of the list. */
export class Px {
  readonly c: Uint8Array;
  /** `k` = how large a cell is on the screen. */
  constructor(readonly cw: number, readonly ch: number, readonly k = 4) { this.c = new Uint8Array(cw * ch); }
  get w(): number { return this.cw * this.k; } get h(): number { return this.ch * this.k; }
  set(x: number, y: number, col: string): void { x = Math.round(x); y = Math.round(y); if (x >= 0 && y >= 0 && x < this.cw && y < this.ch) this.c[y * this.cw + x] = col === 'x' ? 0 : KEYS.indexOf(col) + 1; }
  at(x: number, y: number): number { return x >= 0 && y >= 0 && x < this.cw && y < this.ch ? this.c[y * this.cw + x] : 0; }
  /** "yd8,8,5 kr2,3,4,1": colour letter, shape letter (r rectangle, d disc, e ellipse, l line, t triangle, p points), numbers. */
  do(s: string, dx = 0, dy = 0): this {
    for (const q of s.trim().split(/\s+/)) {
      if (!q) continue; const c = q[0], o = q[1], n = q.slice(2).split(',').map(Number), S = (x: number, y: number): void => this.set(x + dx, y + dy, c);
      if (o === 'r') { for (let y = 0; y < n[3]; y++) for (let x = 0; x < n[2]; x++) S(n[0] + x, n[1] + y); }
      else if (o === 'd' || o === 'e') { const [cx, cy, rx] = n, ry = o === 'd' ? rx : n[3]; for (let y = Math.floor(cy - ry - 1); y <= cy + ry + 1; y++) for (let x = Math.floor(cx - rx - 1); x <= cx + rx + 1; x++) if (((x - cx) / (rx + 0.3)) ** 2 + ((y - cy) / (ry + 0.3)) ** 2 <= 1) S(x, y); }
      else if (o === 'l') { const [x0, y0, x1, y1, w = 1] = n, m = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), 1); for (let i = 0; i <= m; i++) for (let a = 0; a < w; a++) for (let b = 0; b < w; b++) S(Math.round(x0 + ((x1 - x0) * i) / m) + a, Math.round(y0 + ((y1 - y0) * i) / m) + b); }
      else if (o === 't') { const [ax, ay, bx, by, cx, cy] = n, e = (px: number, py: number, qx: number, qy: number, x: number, y: number): number => (qx - px) * (y - py) - (qy - py) * (x - px); for (let y = Math.min(ay, by, cy); y <= Math.max(ay, by, cy); y++) for (let x = Math.min(ax, bx, cx); x <= Math.max(ax, bx, cx); x++) { const u = e(ax, ay, bx, by, x, y), v = e(bx, by, cx, cy, x, y), w = e(cx, cy, ax, ay, x, y); if ((u >= 0 && v >= 0 && w >= 0) || (u <= 0 && v <= 0 && w <= 0)) S(x, y); } }
      else if (o === 'p') for (let i = 0; i < n.length; i += 2) S(n[i], n[i + 1]);
    } return this;
  }
  rim(col = 'k'): this { const s = this.c.slice(), { cw, ch } = this, on = (x: number, y: number): boolean => x >= 0 && y >= 0 && x < cw && y < ch && s[y * cw + x] > 0; for (let y = 0; y < ch; y++) for (let x = 0; x < cw; x++) if (!on(x, y) && (on(x - 1, y) || on(x + 1, y) || on(x, y - 1) || on(x, y + 1))) this.set(x, y, col); return this; }
  put(o: Px, x: number, y: number): this { for (let j = 0; j < o.ch; j++) for (let i = 0; i < o.cw; i++) { const v = o.at(i, j); if (v && x + i >= 0 && y + j >= 0 && x + i < this.cw && y + j < this.ch) this.c[(y + j) * this.cw + x + i] = v; } return this; }
  /** Everything in one or two colours: something not there, or only guessed. */
  only(col: string): this { const v = KEYS.indexOf(col) + 1; for (let i = 0; i < this.c.length; i++) if (this.c[i]) this.c[i] = v; return this; }
  done(): { width: number; height: number; data: Uint8ClampedArray } {
    const { cw, ch, k } = this, W = cw * k, d = new Uint8ClampedArray(W * ch * k * 4); for (let y = 0; y < ch * k; y++) for (let x = 0; x < W; x++) { const v = this.c[Math.floor(y / k) * cw + Math.floor(x / k)], i = (y * W + x) * 4; if (v) { const q = RGB[v - 1]; d[i] = q >> 16; d[i + 1] = (q >> 8) & 255; d[i + 2] = q & 255; d[i + 3] = 255; } } return { width: W, height: ch * k, data: d };
  }
}

// ───────── What somebody can have or be: sixteen by sixteen cells ─────────
export const ICON: Record<string, string> = {
  fur: 'td8,9,4 tl2,6,5,8 tl2,10,5,10 tl4,3,6,6 tl8,2,8,5 tl12,3,10,6 tl14,6,11,8 tl14,10,11,10 tl12,14,10,12 tl8,14,8,13 tl4,14,6,12 cr6,8,1,2 cr10,8,1,2',
  hat: 'rr4,3,8,8 yr4,8,8,2 rr1,11,14,2', child: 'cd8,5,3 or5,9,7,5 kr7,5,1,1 kr10,5,1,1 rr7,1,3,1 cr3,9,2,2 cr12,9,2,2', ground: 'wr2,2,12,12 nr4,4,3,2 nr9,4,3,2 yr3,9,10,5 wr7,10,2,4', attic: 'wr2,5,12,9 rt1,6,8,0,15,6 yr6,3,4,3 nr4,8,3,2 nr9,8,3,2 nr4,11,3,2 nr9,11,3,2',
  owl: 'we8,9,6,5 wt2,2,2,7,6,4 wt14,2,14,7,10,4 yd5,7,2 yd11,7,2 kr5,7,1,1 kr11,7,1,1 ot7,10,9,10,8,12', shoes: 'be5,10,3,3 br5,9,8,4 be12,11,2,2 cr2,13,13,1 cr3,5,4,3 sr8,9,2,1', slippers: 'oe4,10,2,4 oe11,10,2,4 cl3,1,3,5 cl5,1,5,5 cl10,1,10,5 cl12,1,12,5 ce4,7,2,2 ce11,7,2,2 kp3,7,5,7,10,7,12,7',
  fire: 'od8,10,4 ot4,9,7,1,10,8 ot8,8,12,4,12,10 yd8,11,2 yt6,11,8,6,10,11 cr8,11,1,2', stone: 'sr3,2,4,12 sr3,8,10,3 sr11,10,3,4 hr3,2,1,12 hr3,10,10,1', badge: 'rr2,5,12,8 rr7,2,2,3 cr4,7,8,4 kr5,8,4,1 kr5,10,6,1', circle: 'cr2,2,12,12 rd8,8,4 cd8,8,2', even: 'cr2,2,12,12 rr4,4,2,2 rr10,4,2,2 rr4,10,2,2 rr10,10,2,2',
  umbrella: 'rt1,8,8,0,15,8 ot5,8,8,0,11,8 wr7,8,1,6 wr8,13,2,1 rr1,8,14,1', wings: 'ce4,7,2,5 ce12,7,2,5 cl6,9,6,4,2 cl9,9,9,4,2 sl3,11,6,12 sl13,11,10,12 sr6,8,1,3 sr10,8,1,3', paid: 'yd8,8,6 id8,8,4 yr7,4,2,9 cp5,4,4,5', key: 'yd5,5,3 xr4,4,2,2 yr7,6,2,2 yl8,7,13,12,2 yr12,9,2,2 yr9,12,2,2',
  toothless: 'ce8,8,7,5 fe8,9,5,3 re8,11,3,1 kr4,5,1,1 kr11,5,1,1', porridge: 'or2,8,12,3 oe8,11,5,2 cr3,7,10,2 sl5,2,5,4 sl8,1,8,4 sl11,2,11,4', shadow: 'od11,4,2 or9,7,5,6 zr2,12,8,2 ze3,12,2,1', left: 'yr2,4,3,9 yr2,8,5,2 yr6,9,1,4 jr10,4,3,9 jr9,8,4,2 jr9,9,1,4 yp3,1,2,2,3,3,4,2,5,2', shell: 'td8,8,6 wd8,8,4 td8,8,3 wd9,8,1 or2,13,13,1', tub: 'wr2,6,12,7 tr2,8,12,1 tr2,11,12,1 br3,5,10,2 cr5,4,3,1',
  feet: 'ce9,11,5,2 cr10,3,4,8 cd4,9,1 sd3,4,1 sd6,2,0 sd6,6,1', socks: 'rr3,2,4,8 re5,11,3,2 rr9,2,4,8 re11,11,3,2 cr3,4,4,1 cr9,4,4,1 cr3,6,4,1 cr9,6,4,1', cook: 'cd4,5,2 cd8,4,3 cd12,5,2 cr4,6,9,7 sr4,11,9,1', queue: 'od3,6,1 or2,8,3,5 yd8,6,1 yr7,8,3,5 bd13,6,1 br12,8,3,5', rainborn: 'sd5,4,2 sd9,3,3 sd12,5,1 sr3,5,10,2 bl4,9,3,11 bl8,9,7,11 bl12,9,11,11 yp8,12,7,13,8,13,9,13,8,14', tail: 'ol2,13,6,13,2 ol7,12,10,9,2 ol10,8,10,4,2 ol8,2,10,3,2 cr6,2,2,2',
  wet: 'bt3,9,5,3,7,9 bd5,10,2 bt9,6,11,1,13,6 bd11,7,2 bt9,13,11,10,13,13 sp4,9,10,6', spark: 'yt9,0,3,8,8,8 yt6,7,12,7,5,15 yr6,7,4,2', sing: 'yr6,2,2,9 yr12,1,2,9 yl6,2,13,1,2 yd5,12,2 yd11,11,2', next: 'wr1,3,6,11 tr2,4,4,9 yr4,8,1,1 wr9,3,6,11 or10,4,4,9 yr12,8,1,1', sugar: 'cr2,8,5,5 sr2,12,5,1 cr8,8,5,5 sr8,12,5,1 cr5,2,5,5 sr5,6,5,1', salt: 'sr4,6,8,8 cr5,7,2,6 hr5,2,6,4 kp6,3,8,3,7,4,9,4 cp2,1,1,4,13,2,14,5',
  greeted: 'cr5,6,7,7 cr5,2,1,5 cr7,1,1,5 cr9,1,1,5 cr11,2,1,5 cl2,7,4,9,2 yp1,3,2,1,14,3,13,1', desk: 'wr1,10,14,4 tr1,10,14,1 ke7,8,4,2 kt2,8,3,4,5,7 kt5,7,6,4,6,8 cp12,3,13,3,13,4,12,5,13,5 yp3,8', counter: 'wr1,9,14,5 tr1,9,14,1 ye8,7,4,2 yr7,3,2,2 cr6,5,1,1', single: 'wr1,3,2,11 wr13,8,2,6 cr3,8,10,3 br6,8,7,3 cd4,7,1 wr3,11,10,1', snore: 'sr1,8,6,2 sl5,9,1,13,2 sr1,13,6,2 cr7,1,8,2 cl13,2,7,8,2 cr7,8,8,2',
  horn: 'cl2,2,3,7,2 cl4,8,6,9,2 cl13,2,12,7,2 cl11,8,9,9,2 tr4,11,8,3 td8,12,4', bell: 'yd8,7,4 yr4,7,9,4 yr2,11,13,1 ir7,12,3,2 yr7,1,3,2 cr6,5,1,3', ticket: 'yr1,4,14,8 xr1,7,1,2 xr14,7,1,2 ir10,4,1,8 rr3,6,5,1 rr3,9,4,1', stamp: 'rr2,11,12,3 wr6,2,4,5 wd8,3,2 wr4,8,8,2', clear: 'sl4,2,11,2 sl3,3,3,6 sl12,3,12,6 sl3,9,3,13 sl12,9,12,13 sr5,13,2,1 sr9,13,2,1 sr6,6,1,2 sr9,6,1,2', listed: 'cr1,3,6,10 cr9,3,6,10 wr7,3,2,11 kr2,5,4,1 kr2,7,4,1 kr2,9,3,1 kr10,5,4,1 yr10,7,4,1',
  big: 'or6,1,8,13 cr7,3,2,2 cr11,3,2,2 kr8,4,1,1 kr11,4,1,1 br1,10,3,4 cp1,11,3,11', heavy: 'jt5,5,1,14,15,14 jt5,5,10,5,14,14 jr3,10,10,4 sd8,3,2 xr7,3,2,1 cr6,9,1,3 cr9,9,2,3', back: 'wr6,1,9,13 or7,2,7,12 yr12,8,1,1 yr1,7,4,2 yt1,7,1,8,5,8 yp4,5,5,6,4,10,5,9', stripe: 'cr4,2,8,12 cr1,3,3,5 cr12,3,3,5 rr4,3,8,2 rr4,7,8,2 rr4,11,8,2 rr1,5,3,2 rr12,5,3,2', hop: 'or8,1,4,7 or8,8,3,3 re9,11,3,1 yp2,13,3,11,5,10,13,13,14,11 yl4,14,7,14', turn: 'yd8,8,6 xd8,8,4 xr9,8,6,4 yt9,8,15,8,12,12',
  dark: 'zr1,1,14,14 yd5,7,1 yd10,7,1 kr5,7,1,1 kr10,7,1,1 sl6,11,9,11 sp5,12,10,12', alone: 'jd8,8,7 cd8,5,2 cr6,8,5,4', lamp: 'yr4,4,8,8 cr6,6,4,4 rr3,3,10,1 rr3,12,10,1 wr7,1,2,2 or4,4,1,8 or11,4,1,8', knife: 'st2,9,12,1,8,10 sl3,9,12,2,2 wl8,10,11,13,2 yp8,9,9,10', bow: 'wl4,1,10,4 wl10,4,12,8 wl12,8,10,12 wl10,12,4,14 cl4,1,4,14 yl1,8,13,8 ot13,6,13,10,15,8',
  scale: 'bd4,5,2 bd9,5,2 bd13,5,1 bd6,8,2 bd11,8,2 bd4,11,2 bd9,11,2 bd13,11,1 sp4,4,9,4,6,7,11,7,4,10,9,10', broom: 'wl12,1,8,7,2 yt8,6,1,14,11,14 yt8,6,11,9,11,14 rl6,8,10,10', wood: 'wr7,8,3,6 gd8,5,4 gd5,7,2 gd12,7,2 yp6,4,10,3', water: 'bl1,5,4,3,2 bl5,4,7,6,2 bl8,5,11,3,2 bl12,4,13,5,2 sl1,11,4,9,2 sl5,10,7,12,2 sl8,11,11,9,2 sl12,10,13,11,2', button: 'od8,8,6 rd8,8,4 kr6,6,1,1 kr10,6,1,1 kr6,10,1,1 kr10,10,1,1',
  old: 'cd7,5,3 st4,7,10,7,7,13 sr4,2,7,2 wl12,5,12,14 wl10,4,12,4 kr6,5,1,1 kr8,5,1,1', deny: 'cr1,2,13,8 ct3,9,7,9,3,13 rl5,4,9,8,2 rl9,4,5,8,2', ramp: 'st1,13,14,13,14,5 hl1,13,14,13 yl3,8,9,4 yp9,6,7,4', mud: 'we8,12,7,2 we9,11,4,2 wr1,4,3,3 wr6,1,2,3 wr12,3,3,3 wr5,6,1,2 te7,11,2,0', wipe: 'gr1,8,14,6 yr2,9,12,1 yr2,12,12,1 cr5,3,2,5 cr9,3,2,5 re5,7,1,0 re10,7,1,0', climb: 'sr9,1,6,14 hr9,5,6,1 hr9,10,6,1 hr12,1,1,4 od5,5,1 or4,7,3,4 ol6,6,8,4 ol6,9,8,10 ol5,11,8,13', through: 'sr7,1,4,14 hr7,5,4,1 hr7,10,4,1 cd4,6,2 cr2,9,5,3 cr11,7,3,2 kr3,6,1,1', sign: 'cr1,9,13,5 kl3,12,9,12 bl13,1,8,9,2 sl14,1,10,6',
  three: 'cd3,6,2 cd8,4,2 cd13,6,2 or2,9,12,5 kr3,6,1,1 kr8,4,1,1 kr13,6,1,1', hungry: 'ce8,9,7,4 se8,9,4,2 hr2,3,1,5 hr13,3,1,5', breakfast: 'ce4,5,3,2 yd4,5,1 ce11,5,3,2 yd11,5,1 ce8,11,3,2 yd8,11,1', spring: 'be8,12,6,2 sl4,8,5,6 sl5,5,4,3 sl8,8,9,5 sl9,4,8,1 sl12,8,13,6 sl13,5,12,3', hair: 'kd8,10,4 cd5,6,2 cd9,4,3 cd12,7,2 sp4,5,8,3,12,6 cr6,10,5,4', towel: 'cr2,5,12,4 cr4,3,8,2 sr2,7,12,1 cr11,9,3,4 rr11,11,3,1', drink: 'wr4,2,7,3 or3,5,9,9 or5,1,5,1 cr5,7,5,4 rr6,8,3,2', snack: 'wl2,14,13,3 gd4,11,2 cd8,7,2 rd12,3,2', hands: 'sr1,2,8,2 sr7,2,2,4 br7,7,1,1 cr4,9,9,3 cr3,11,10,2 cr12,8,2,4 bp6,8,9,8', leave: 'wr2,5,12,9 tr2,8,12,1 yr7,8,2,2 wr5,2,6,1 wr5,2,1,3 wr10,2,1,3', givekey: 'cr2,10,11,3 cr10,8,4,5 yd5,4,2 xr5,4,1,1 yr7,4,6,1 yr11,5,1,2', paw: 'cr1,1,14,14 od8,10,3 od4,6,1 od7,4,1 od10,4,1 od12,7,1',
  lost: 'sl4,2,10,2 sl3,3,3,8 sl11,3,11,8 sl3,9,7,13 sp12,9,13,8 rr7,4,2,1 rr9,5,1,2 rr7,7,2,1 rr7,10,1,1', found: 'rr4,3,7,7 re7,11,3,2 rl11,8,13,6,2 yp2,2,1,3,2,4,3,3,13,1,12,2,13,3,14,2', stay: 'yd3,4,2 xd5,3,2 yd8,10,2 xd10,9,2 yd13,4,2 xd15,3,2', birthday: 'cr2,8,12,6 rr2,8,12,2 rp3,10,6,10,9,10,12,10 yr5,4,1,4 yr8,4,1,4 yr11,4,1,4 op5,2,8,2,11,2', discount: 'yt2,8,7,2,7,14 yr7,2,7,12 rl9,4,12,11 rd9,5,0 rd12,10,0 kr5,8,1,1', regular: 'rd5,6,3 rd11,6,3 rt2,8,14,8,8,14 cp4,4,5,4,4,5', porter: 'rr4,4,8,5 yr4,8,8,1 kr2,9,12,2 yd8,6,1', reads: 'ce8,8,7,4 bd8,8,3 kd8,8,1 cr7,6,1,1', boss: 'yr2,8,12,5 yt2,8,2,2,6,8 yt5,8,8,1,11,8 yt10,8,14,2,14,8 rp8,10,4,10,12,10',
};
export const ICONS = Object.keys(ICON);

// ───────── The guests: thirty-two by forty-four cells, feet at the bottom ─────────
/** Dark ones get a second, blue rim against the night. */
const DARK = [3, 13, 15];
const eyes = (x: number, y: number, gap: number, c = 'c'): string => `${c}r${x - gap - 1},${y},3,3 ${c}r${x + gap - 1},${y},3,3 kr${x - gap},${y + 1},1,2 kr${x + gap},${y + 1},1,2`;
const legs = (c: string, x = 16, g = 4): string => `${c}r${x - g - 1},38,3,4 ${c}r${x + g - 1},38,3,4`;
export const BODY: string[] = [
  // The first fourteen come from the beginning.
  `${legs('w')} td16,24,12 td16,18,10 ${[...Array(9)].map((_, i) => `tl${3 + i * 3},${8 + Math.abs(4 - i) * 2},${5 + i * 2.6},${13 + Math.abs(4 - i)}`).join(' ')} tl2,24,5,24 tl2,30,6,29 tl29,24,26,24 tl29,30,25,29 ip8,28,12,31,18,30,22,27,14,34,20,35 ${eyes(16, 18, 5)} kr14,24,5,1`,
  `se16,16,10,11 sr6,16,21,20 xp6,36,7,36,12,36,13,36,18,36,19,36,25,36,26,36 cr8,9,2,8 ${eyes(16, 15, 4)} hd16,23,2 he9,24,2,1 he23,24,2,1 hr6,34,21,1`,
  `${legs('k')} jr5,22,22,17 yr14,24,4,3 cd7,13,5 cd25,13,5 cd16,9,6 kr12,3,9,2 kr3,8,8,2 kr21,8,8,2 ${eyes(16, 8, 3)} kp5,13,9,13,23,13,27,13 kr6,16,3,1 kr24,16,3,1 rr15,13,3,1 cr11,28,10,8 kr12,30,8,1 kr12,33,6,1`,
  `${legs('n')} ne16,27,9,11 nd16,14,9 nt6,11,7,1,14,7 nt26,11,25,1,18,7 ot8,8,8,4,11,7 ot24,8,24,4,21,7 ${eyes(16, 12, 4, 'y')} ot15,17,17,17,16,18 cl3,17,9,18 cl3,20,9,19 cl23,18,29,17 cl23,19,29,20 rr9,23,15,2 yd16,26,1 nl25,34,29,26,2 ce16,31,4,5`,
  `wr15,30,3,11 we16,41,4,1 rt2,30,16,3,30,30 ot10,30,16,3,22,30 rr2,30,29,2 cd16,20,5 kd16,20,2 cr15,18,1,1 re16,28,3,1 fr15,29,3,4 kr15,1,3,4`,
  `${legs('q')} we16,28,11,10 wd16,14,9 wd7,6,3 wd25,6,3 td16,15,7 kd11,14,2 kd21,14,2 cr10,13,2,2 cr20,13,2,2 kr15,17,3,2 te16,30,7,7 gt10,3,22,3,16,0 gr15,1,3,3`,
  `${legs('g')} ge16,28,9,10 gd16,15,8 we16,28,6,8 ie16,28,3,5 sr10,5,13,3 br11,5,11,1 kr8,8,17,2 ${eyes(16, 12, 4)} yt12,17,20,17,16,22 gl5,26,8,22,2 gl24,22,27,27,2`,
  `yr12,39,3,3 yr18,39,3,3 we16,24,12,15 wt5,10,6,2,13,8 wt27,10,26,2,19,8 td10,15,5 td22,15,5 yd10,15,3 yd22,15,3 kd10,15,1 kd22,15,1 ot14,18,18,18,16,23 ie16,31,7,6 wp12,28,16,28,20,28,14,31,18,31,12,34,16,34,20,34`,
  `${legs('r')} rt5,41,16,22,27,41 rr9,26,15,14 yr9,30,15,3 cr14,12,5,15 cd16,8,6 kd16,4,6 kr9,5,3,8 kr21,5,3,8 cr12,6,9,5 kr12,8,2,1 kr18,8,2,1 rr15,11,3,1 yr20,1,4,2`,
  `rr9,4,15,3 oe16,20,12,13 ${[10, 15, 20, 25].map((y) => `rr${y === 10 || y === 25 ? 7 : 5},${y},${y === 10 || y === 25 ? 19 : 23},1`).join(' ')} rr9,33,15,3 yd11,17,3 yd21,17,3 kd11,17,1 kd21,17,1 fe16,25,5,3 re16,27,3,1 yl13,37,13,41 yl19,37,19,41 yl16,37,16,42`,
  `${legs('r')} rr7,24,19,15 yr8,31,17,5 kr10,31,2,5 kr17,31,2,5 rd16,15,9 cl15,1,15,5,2 cp16,0 kd9,8,2 kd16,6,2 kd23,8,2 ${eyes(16, 14, 4)} cr10,20,2,3 cr21,20,2,3 kr11,20,11,1 rr4,25,3,9 rr26,25,3,9`,
  `td20,22,10 wd20,22,8 td20,22,6 wd20,22,4 td20,22,2 ce16,37,14,3 cr4,20,6,17 cl4,20,2,10 cl9,20,10,10 kr1,8,3,3 kr9,8,3,3 kr5,24,1,2 kr8,24,1,2 rr6,28,3,1`,
  `rd16,25,14 rr6,34,21,5 cd16,22,9 kr9,18,6,2 kr18,18,6,2 ${eyes(16, 21, 4)} kl9,27,12,29 kl23,27,20,29 kr14,28,5,1 yl8,36,12,32 yl24,36,20,32 yr14,34,5,4`,
  `yr12,38,2,4 yr19,38,2,4 kd16,12,8 ke16,28,9,11 nr9,23,15,14 yp16,26,16,30,16,34 ot23,11,23,15,30,13 cd18,10,2 kr18,10,1,1 kl5,24,3,35,2 kl26,24,28,35,2 rr10,20,13,2`,
  // One more for every room that is opened again.
  `be16,28,12,12 bt5,24,16,2,27,24 sl9,22,13,14,2 ${eyes(16, 24, 5)} ce16,33,3,1 sp24,30,25,28`,
  `kd16,26,12 ${[0, 1, 2, 3, 4, 5, 6].map((i) => `kl16,26,${(16 + Math.cos(i * 0.9) * 15).toFixed(0)},${(26 + Math.sin(i * 0.9) * 14).toFixed(0)},2`).join(' ')} ${eyes(16, 23, 4)} or14,31,5,1 kr9,37,3,5 kr20,37,3,5`,
  `wr11,0,2,6 wr19,0,2,6 we16,16,8,11 mt9,8,1,30,9,30 mt23,8,31,30,23,30 wd16,30,7 wt9,33,8,42,14,36 wt23,33,24,42,18,36 ${eyes(16, 27, 3)} cp14,34,18,34 kr13,33,7,1`,
  `oe16,37,15,4 ye16,34,13,3 ce14,32,6,2 ${eyes(16, 26, 5)} yr10,29,3,4 yr20,29,3,4 kr13,37,6,1`,
  `ge16,36,13,5 gd25,27,5 gd22,18,6 gd15,12,7 cr8,8,7,7 cr16,8,7,7 kr9,9,5,5 kr17,9,5,5 cr10,10,3,3 cr18,10,3,3 kr11,11,1,2 kr19,11,1,2 kr15,10,1,1 kr13,17,5,1 rr3,34,4,6 cr4,35,3,4`,
  `cd16,31,10 cd16,14,8 sr8,37,17,2 kr8,5,17,2 kr11,0,11,5 rr11,3,11,2 ${eyes(16, 12, 3)} ot15,16,16,18,22,17 kd16,26,1 kd16,31,1 wl5,28,1,20 wl27,28,31,20 rr9,21,15,3`,
  `cr11,24,11,16 ce16,40,6,2 re16,15,15,10 xr0,21,32,2 rr3,20,27,2 cd8,13,2 cd17,8,2 cd25,14,2 cr11,22,11,3 ${eyes(16, 27, 3)} kr15,33,3,1`,
  `${legs('n')} yr6,3,21,33 sr8,5,17,29 cd16,17,7 ${eyes(16, 15, 3)} kr14,21,5,1 cl9,8,13,5 cl20,32,24,27 nr3,20,3,12 nr27,20,3,12`,
  `${legs('i')} yd16,17,11 yr5,17,23,13 yr2,29,29,4 ir2,32,29,1 id16,35,2 yr14,2,5,4 cr8,11,2,8 ${eyes(17, 18, 4)} kr14,25,7,1`,
  `${legs('c')} ce16,30,9,10 cd16,17,8 cl11,2,12,11,3 cl19,2,18,11,3 oe12,6,0,4 oe20,6,0,4 rp12,16,20,16 kr12,15,2,2 kr20,15,2,2 op16,18 kl14,20,18,20 yd16,31,4 xr99,0,1,1 cd18,30,3`,
];
/** Where a hat sits on each of them. */
export const HEAD = [5, 5, 3, 5, 4, 4, 5, 8, 2, 4, 5, 9, 9, 4, 4, 13, 20, 23, 5, 1, 5, 3, 3, 9];
export const FACES = BODY.length;

// ───────── The inn ─────────
function hall(): Px {
  const p = new Px(320, 180, 4); p.do('nr0,0,320,180'); for (let i = 0; i < 46; i++) p.do(`${i % 5 ? 's' : 'y'}r${(i * 71) % 318},${(i * 37) % 84},1,1`); p.do('yd34,22,9 nd38,19,8');
  p.do('jt0,98,46,58,110,98 jt70,98,140,50,226,98 zt170,98,250,64,320,98'); for (let i = 0; i < 24; i++) p.do(`zt${i * 14 - 6},100,${i * 14 + 1},${78 + ((i * 5) % 9)},${i * 14 + 8},100`);
  // The road in front, then a porch of boards.
  p.do('mr0,96,320,84 wr0,97,320,3'); for (let y = 0; y < 6; y++) { p.do(`qr0,${101 + y * 14},320,13`); for (let x = 0; x < 9; x++) p.do(`mr${x * 40 + (y % 2) * 20},${101 + y * 14},1,13`); p.do(`wr0,${101 + y * 14},320,1`); }
  // The front of the house at the right with its door.
  p.do('tr268,14,52,86 ir268,14,52,2 wr266,10,54,5 rr262,4,58,7 fr262,9,58,2 wr268,14,4,86 mr276,30,40,70 yr279,33,34,67 or279,33,34,3 cr282,40,28,60 yr282,40,28,2'); return p;
}
function front(): Px {
  const p = new Px(320, 180, 4); p.do('nr0,0,320,180'); for (let i = 0; i < 60; i++) p.do(`${i % 5 ? 's' : 'y'}r${(i * 71) % 318},${(i * 37) % 120},1,1`); p.do('yd292,20,10 nd296,17,9 zt-40,180,60,110,190,180 zr0,160,320,20 jt200,180,300,120,360,180 mr0,166,320,14 qr0,167,320,2');
  p.do('tr8,30,190,136 ir8,96,190,2 rt-4,32,30,10,30,32 rr28,10,152,22 rt178,10,212,32,178,32 fr-4,30,216,4'); for (let i = 0; i < 26; i++) p.do(`fl${26 + i * 6},12,${22 + i * 6.5},30`); p.do('wr8,34,4,132 wr194,34,4,132 wr100,34,3,64 ir8,62,190,1');
  // The front door below, the ten windows are put on by the page.
  return p;
}
/** What stands in each of the ten closed rooms; 34 × 28 cells. */
const ROOMS = ['sr0,0,34,28 br0,20,34,8 cr6,22,8,1 cr20,24,9,1 hr15,0,3,9 hr12,8,9,2 bl16,11,16,18', 'mr0,0,34,28 qr8,4,18,24 kr11,12,12,16 or13,20,8,8 yr15,23,4,5 rr6,2,22,3', 'nr0,0,34,28 wr4,0,2,5 wr28,0,2,5 wr4,3,26,3 cr6,6,22,4 rr14,6,14,4 yd8,20,3 nd9,19,2', 'or0,0,34,28 wr0,0,34,17 qr0,16,34,1 yr4,22,10,4 cr4,21,4,2 kr26,20,5,8 yr27,21,3,6', 'wr0,0,34,28 kr2,2,30,7 kr2,11,30,7 kr2,20,30,7 rr3,3,3,6 cr7,4,2,5 br10,3,4,6 yr15,4,3,5 gr20,3,3,6 cr4,13,4,5 rr9,12,3,6 or22,12,4,6 br27,13,3,5 yr5,22,4,5 gr12,21,3,6 rr24,22,5,5', 'sr0,0,34,28 ct2,0,6,0,4,10 ct9,0,14,0,11,14 ct18,0,22,0,20,8 ct26,0,32,0,29,13 br0,24,34,4 cr8,20,14,4', 'gr0,0,34,28 wr0,22,34,6 rt6,18,10,11,14,18 cr9,18,3,5 ot18,16,23,8,28,16 cr22,16,3,7 yd30,5,2', 'jr0,0,34,28 yr3,3,12,20 sr5,5,8,16 yr19,3,12,20 sr21,5,8,16 cl6,14,10,8 cl22,14,26,8', 'nr0,0,34,28 wr0,2,34,3 yd17,14,7 yr9,14,17,6 yr7,20,21,2 id17,23,1 wr16,4,3,4', 'zr0,0,34,28 yd23,10,7 zd26,8,5 sp4,4,9,9,14,3,6,18,30,22 cr3,24,28,4 rr3,24,10,4'];

const box = (w: number, h: number, s: string, k = 4, rim = true): (() => Px) => () => { const p = new Px(w, h, k).do(s); return rim ? p.rim() : p; };
export const MAKE: Record<string, () => Px> = {
  hall, front, moon: box(20, 20, 'yd10,10,7'),
  // The other side of an unknown thing: a cloth pinned over it.
  cloth: () => { const p = new Px(20, 20, 4).do('jr1,1,18,18 br2,2,16,15 jl4,3,4,15 jl10,3,10,16 jl15,3,15,15 yd4,2,1 yd15,2,1'); return p.rim(); },
  plate: box(20, 20, 'wr1,1,18,18 cr2,2,16,16', 4), off: box(20, 20, 'mr1,1,18,18 jr2,2,16,16', 4), ask: box(10, 14, 'yr3,1,5,2 yr7,2,2,4 yr5,5,3,2 yr4,7,2,2 yr4,11,2,2 yr1,2,2,3'),
  no: box(20, 20, 'rl3,3,16,16,2 rl4,3,17,16,1', 4, false), tick: box(14, 12, 'yl2,6,5,9,2 yl5,9,12,2,2'), frown: box(18, 16, 'od8,7,6 kr4,4,3,1 kr10,4,3,1 kp4,5,12,5 kr5,6,1,2 kr11,6,1,2 kl5,11,8,9 kl8,9,11,11'), calm: box(18, 16, 'jd8,7,6 kr5,6,1,2 kr11,6,1,2 kr6,10,5,1'),
  coin: box(12, 12, 'yd5,5,4 ir5,3,1,5'), tea: box(16, 14, 'cr3,5,8,7 cr11,6,3,1 cr13,6,1,4 cr11,9,3,1 or4,5,6,1 sl5,1,5,3 sl8,1,8,3'), pause: box(12, 12, 'cr2,2,3,8 cr7,2,3,8', 4, false), lampon: box(20, 26, 'wr9,0,2,6 rr5,6,10,2 yr4,8,12,12 cr7,10,6,8 rr5,20,10,2'),
  arrow: box(18, 12, 'yr1,4,9,4 yt10,1,10,10,16,5'), arrowb: box(24, 12, 'yr6,4,12,4 yt7,1,7,10,1,5 yt17,1,17,10,22,5'), plus: box(10, 10, 'cr4,1,2,8 cr1,4,8,2'), or: box(8, 14, 'cl6,1,1,12,2'), ban: () => { const p = new Px(20, 20, 4).do('rd9,9,9 xd9,9,7 rl3,3,14,14,2'); return p.rim(); },
  hand: box(18, 20, 'cr6,1,3,11 cr9,6,3,7 cr12,7,3,7 cr3,9,3,5 cr5,11,10,7 rr5,17,10,2'), finger: box(12, 12, 'yd5,5,4'), dust: box(5, 5, 'td2,2,1', 4, false), lock: box(14, 16, 'sr3,2,2,5 sr9,2,2,5 sr4,1,6,2 yr2,7,10,8 kr6,9,2,4'), pen: box(16, 16, 'rl13,1,5,9,3 cl3,11,5,9,2 kr1,13,2,2'),
  // The landlady, a very small beaver, and the old cat of the house.
  host: box(40, 44, 'we20,34,12,8 wd20,18,11 wd9,8,3 wd31,8,3 td20,20,8 cr11,14,5,5 cr23,14,5,5 kr13,15,2,3 kr25,15,2,3 kr17,19,6,3 cr17,24,3,4 cr20,24,3,4 kr20,24,1,4 rr8,30,24,4 yr18,30,4,4 qe34,38,5,3 cr9,36,22,6'), cat: box(28, 26, 'oe15,16,8,7 od8,10,6 ot3,8,3,1,8,5 ot13,8,13,1,8,5 kr5,9,2,1 kr10,9,2,1 cr7,12,3,2 rr7,12,2,1 ol22,14,26,5,2 or9,22,3,3 or17,22,3,3 yl12,11,17,10'),
  win: () => { const p = new Px(38, 32, 4).do('wr1,1,36,30 zr3,3,32,26 jl8,20,14,8 jl12,22,20,8 wr18,3,2,26 wr3,15,32,2'); return p.rim(); }, winon: box(38, 32, 'wr1,1,36,30 yr2,2,34,28'),
};
for (const n of ICONS) { MAKE['i.' + n] = () => { const p = new Px(20, 20, 4); p.do(ICON[n], 2, 2); return p.rim(); }; MAKE['j.' + n] = () => { const p = new Px(20, 20, 4); p.do(ICON[n], 2, 2); return p.only('j').rim('h'); }; }
BODY.forEach((b, i) => { MAKE['g.' + i] = () => { const p = new Px(34, 46, 4); p.do(b, 1, 1); p.rim(); return DARK.includes(i) ? p.rim('j') : p; }; });

ROOMS.forEach((r, i) => { MAKE['r.' + i] = box(34, 28, r, 4, false); });

const made = new Set<string>();
/** The name to use as `image`: the drawn file when there is one, else painted now (once) under a name of its own. */
export function pic(ctx: Ctx, name: string): string { if (PICTURES[name]) return name; const id = 'art.' + name; if (!made.has(id)) { const p = MAKE[name](); paint(ctx).write(id, p.done(), { width: p.w, height: p.h }); made.add(id); } return id; }
