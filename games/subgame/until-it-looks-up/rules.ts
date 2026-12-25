// Seventy-two photographs in twelve rolls, how fast each one comes out of the developer, what slows it down, what is asked at the end. No drawing here.

/** Where he stands. shade: a shadow on the ground, two of them. back: turned away. self: the last photograph. */
export type Place = 'none' | 'far' | 'crowd' | 'mid' | 'glass' | 'near' | 'back' | 'shade' | 'self';
export type Twist = 'step' | 'lamp' | 'mirror' | 'bride' | 'middle' | 'here' | 'late' | 'folded';
export interface Photo {
  /** Background picture, clue picture. */
  scene: string; clue: string;
  /** Him: place, chin (from the middle of the paper, y up), size. */
  who: Place; x: number; y: number; k: number;
  /** Where the clue is and how big it is drawn. */
  cx: number; cy: number; ck: number;
  /** Seconds until the clue can be read and until he looks up, with a fresh start and nobody's finger. */
  read: number; up: number;
  star?: boolean; twist?: Twist;
}
export interface Roll { need: number; photos: Photo[]; /** Index of the right answer, and the pairs that prove it. */ right: 0 | 1 | 2; proof: [number, number][] }

const p = (scene: string, clue: string, who: Place, at: [x: number, y: number, k: number], c: [x: number, y: number, k: number], read: number, up: number, more: Partial<Photo> = {}): Photo => ({ scene, clue, who, x: at[0], y: at[1], k: at[2], cx: c[0], cy: c[1], ck: c[2], read, up, ...more });
const star = { star: true }, no: [number, number, number] = [0, 0, 1];

export const ROLLS: Roll[] = [
  { need: 3, right: 0, proof: [[1, 2]], photos: [
    p('shop', 'sign', 'none', no, [0, 190, 1.2], 7, 99),
    p('shop', 'plate', 'far', [-190, -90, 0.5], [170, 20, 1], 8, 15),
    p('wall', 'bike', 'mid', [-150, 40, 0.8], [90, -170, 1.1], 9, 13),
    p('window', 'price', 'near', [-110, 60, 0.85], [150, -170, 1], 10, 12, star)] },
  { need: 4, right: 1, proof: [[1, 4]], photos: [
    p('gate', 'banner', 'far', [170, -110, 0.5], [0, 190, 1.2], 9, 14),
    p('class', 'gap', 'crowd', [-150, 10, 0.5], [120, 70, 1], 10, 13),
    p('class2', 'badges', 'mid', [-160, 60, 0.75], [120, -130, 1], 10, 13),
    p('room', 'board', 'none', no, [0, 130, 1.2], 9, 99),
    p('desk', 'ledger', 'near', [-20, 150, 0.95], [60, -90, 1.2], 11, 12, star)] },
  { need: 4, right: 1, proof: [[0, 3]], photos: [
    p('levee', 'trees4', 'far', [-210, -60, 0.5], [90, 90, 1.2], 10, 14),
    p('river', 'gauge', 'mid', [-170, 60, 0.75], [110, -60, 1.1], 11, 13),
    p('field', 'kite', 'far', [-120, -110, 0.55], [110, 180, 1], 11, 13, { twist: 'step' }),
    p('levee', 'trees3', 'mid', [-170, 40, 0.72], [90, 90, 1.2], 12, 12),
    p('shore', 'shoe', 'near', [-120, 110, 0.85], [130, -150, 1.1], 12, 12.2, star)] },
  { need: 4, right: 1, proof: [[1, 2]], photos: [
    p('tower', 'clock_long', 'far', [-200, -170, 0.5], [40, 130, 1.2], 10.5, 14),
    p('schoolyard', 'clock_short', 'mid', [-180, -10, 0.72], [90, 170, 1], 11, 13),
    p('schoolyard', 'lunch', 'mid', [180, -10, 0.72], [-90, -40, 1.15], 12, 12.5),
    p('wall', 'repair', 'glass', [0, 170, 0.6], [30, -90, 1.1], 13, 12),
    p('blank', 'watch', 'near', [0, 170, 1], [20, -70, 1.1], 13.5, 11.5, star)] },
  { need: 5, right: 1, proof: [[2, 5], [3, 4], [2, 4]], photos: [
    p('three', 'open3', 'far', [-60, -210, 0.5], [0, 110, 1.2], 11, 13),
    p('tailor', 'curtain_a', 'mid', [-190, -90, 0.72], [90, 90, 1.1], 11.5, 12.5),
    p('teahouse', 'curtain_b', 'mid', [-190, -90, 0.72], [90, 90, 1.1], 12, 12),
    p('three', 'lamps', 'none', no, [0, 110, 1.2], 13, 99, { twist: 'lamp' }),
    p('teahouse', 'tripod', 'glass', [-30, 130, 0.62], [130, 40, 1], 13.5, 11),
    p('pane', 'reflect', 'near', [-90, 90, 0.9], [130, -70, 1.1], 14, 10.5, star)] },
  { need: 5, right: 0, proof: [[4, 5], [3, 4]], photos: [
    p('street', 'mirrored', 'far', [-150, -130, 0.52], [110, 130, 1.1], 11.5, 13),
    p('street', 'straight', 'far', [150, -130, 0.52], [-110, 130, 1.1], 12, 12.5),
    p('street', 'both', 'mid', [170, 40, 0.72], [-60, 150, 1.1], 12.5, 12, { twist: 'mirror' }),
    p('desk', 'inkwell', 'mid', [120, 130, 0.72], [-130, -50, 1.1], 13.5, 11.5),
    p('desk', 'smudge', 'near', [-40, 190, 0.95], [40, -70, 1.25], 14, 11),
    p('blank', 'pen', 'near', [-90, 130, 0.95], [120, -90, 1.2], 14.5, 10.5, star)] },
  { need: 5, right: 2, proof: [[2, 5], [2, 4]], photos: [
    p('arch', 'names', 'far', [-190, -140, 0.5], [40, 160, 1.1], 12.5, 12.5),
    p('desk', 'invite', 'far', [-180, 210, 0.5], [60, -100, 1.2], 13, 12),
    p('class', 'last_row', 'crowd', [130, 90, 0.5], [-90, 40, 1.1], 13.5, 11.5),
    p('blank', 'ring', 'mid', [0, 160, 0.78], [60, -110, 1.2], 14.5, 11),
    p('hall', 'bride', 'crowd', [-170, 20, 0.55], [100, 40, 1.1], 15, 10.5, { twist: 'bride' }),
    p('mirror', 'camera', 'glass', [-90, 110, 0.75], [110, -40, 1.15], 15.5, 10, star)] },
  { need: 5, right: 0, proof: [[3, 4], [3, 5], [4, 5]], photos: [
    p('pier', 'sailing', 'far', [-200, -80, 0.5], [120, 130, 1.1], 13, 12.5),
    p('ground', 'umbrella_a', 'shade', [-130, 30, 0.8], [90, -150, 1.1], 13.5, 12),
    p('ground', 'umbrella_b', 'shade', [-130, 10, 0.95], [110, -150, 1.1], 14, 11.5),
    p('rain', 'bundle', 'mid', [-120, 80, 0.8], [100, -140, 1.15], 15, 10.5),
    p('shop', 'wanted', 'glass', [-100, -20, 0.62], [130, 20, 1.1], 15.5, 10),
    p('counter', 'half', 'near', [-130, 120, 0.8], [110, -120, 1.15], 16, 9.5, star)] },
  { need: 6, right: 1, proof: [[3, 4], [1, 4]], photos: [
    p('shelves', 'missing', 'far', [-210, -120, 0.5], [90, 60, 1.2], 13.5, 12.5),
    p('counter', 'bottle_new', 'mid', [-170, 90, 0.75], [120, -90, 1.15], 14, 12),
    p('counter', 'bottle_old', 'mid', [170, 90, 0.75], [-120, -90, 1.15], 14.5, 11.5),
    p('wall', 'calendar', 'mid', [-160, 40, 0.75], [110, 70, 1.2], 15, 11, { twist: 'folded' }),
    p('blank', 'edge', 'near', [0, 130, 0.95], [0, -260, 1.1], 15.5, 10.5, { twist: 'middle' }),
    p('blank', 'stain', 'near', [-70, 170, 0.95], [90, -110, 1.2], 16, 10),
    p('sink', 'pile', 'near', [-90, 140, 0.9], [100, -120, 1.2], 16.5, 9.5, star)] },
  { need: 6, right: 1, proof: [[2, 4], [4, 6], [2, 6]], photos: [
    p('door', 'door_sign', 'far', [-190, -120, 0.5], [90, 100, 1.1], 14.5, 12),
    p('dark', 'sink_left', 'mid', [150, 60, 0.75], [-130, -90, 1.15], 15, 11.5),
    p('dark', 'narrow', 'mid', [-150, 60, 0.75], [140, 40, 1.15], 15.5, 11),
    p('door', 'marks', 'near', [-120, 120, 0.8], [130, 0, 1.15], 16, 10.5),
    p('door', 'cabinet', 'mid', [-160, 50, 0.78], [100, -60, 1.15], 16.5, 10),
    p('dark', 'hung', 'mid', [-120, 20, 0.85], [60, 200, 1.1], 17, 9.5, { twist: 'here' }),
    p('gapwall', 'light', 'near', [-10, 80, 0.8], [90, -140, 1.1], 17.5, 9.5, star)] },
  { need: 6, right: 0, proof: [[3, 5], [2, 5], [2, 3]], photos: [
    p('door', 'coat', 'back', [-190, -90, 0.55], [110, 40, 1.15], 15, 11.5),
    p('blank', 'collar', 'back', [-60, 150, 0.85], [90, -80, 1.15], 15.5, 11.5),
    p('desk', 'envelope', 'back', [-140, 170, 0.75], [60, -100, 1.2], 16, 10.2),
    p('desk', 'two_lines', 'back', [140, 170, 0.75], [-40, -100, 1.2], 16.5, 9.7),
    p('pier', 'stop', 'back', [-150, 50, 0.8], [130, 110, 1.1], 17, 9.3),
    p('blank', 'ticket', 'back', [-60, 170, 0.95], [70, -130, 1.2], 17.5, 8.9),
    p('stop_bench', 'left_coat', 'none', no, [20, -80, 1.3], 18, 99, { star: true, twist: 'late' })] },
  { need: 7, right: 1, proof: [[2, 5], [2, 3], [5, 6]], photos: [
    p('studio', 'chair_back', 'far', [-210, -60, 0.5], [90, -60, 1.2], 16, 11.5),
    p('studio', 'for_me', 'mid', [-140, 90, 0.75], [100, -70, 1.2], 16.5, 11.5),
    p('desk', 'letter1', 'mid', [-150, 190, 0.7], [60, 0, 1.2], 17, 10.2),
    p('desk', 'letter2', 'mid', [-130, 180, 0.78], [60, -40, 1.2], 17.5, 9.7),
    p('desk', 'letter3', 'near', [-60, 200, 0.85], [60, -70, 1.2], 17.5, 9.3, { twist: 'folded' }),
    p('desk', 'letter4', 'near', [-20, 200, 0.95], [50, -90, 1.2], 18, 9.2),
    p('studio', 'child', 'near', [-80, 140, 0.9], [100, -30, 1.15], 18.5, 8.8, star),
    p('studio', 'none', 'self', [0, 110, 1.1], no, 99, 16)] },
];

// ───────── Tools ─────────

export type Tool = 'dev' | 'glove' | 'lens' | 'stop' | 'board' | 'filter';
export const TOOLS: Record<Tool, { cost: number[]; from: number }> = { dev: { cost: [40, 90, 170, 280], from: 1 }, glove: { cost: [50, 110, 210], from: 1 }, lens: { cost: [60, 140], from: 2 }, stop: { cost: [80, 180], from: 4 }, board: { cost: [120, 240], from: 5 }, filter: { cost: [160], from: 7 } };
export type Kit = Record<Tool, number>;
export const bare = (): Kit => ({ dev: 0, glove: 0, lens: 0, stop: 0, board: 0, filter: 0 });
export const DEV = [1, 0.94, 0.88, 0.83, 0.79], LENS = [1, 0.95, 0.9], AFTER = [1.2, 0.8, 0.45];
export const pay = (roll: number): number => 8 + roll, bonus = (roll: number): number => 25 + 7 * roll;

// ───────── One sheet in the tray ─────────

export const REACH = 84;
/** How well a finger at (x, y) covers a point: 1 near the middle of its shadow, 0 outside. */
export const cover = (x: number, y: number, px: number, py: number): number => Math.max(0, Math.min(1, (REACH * 1.5 - Math.hypot(x - px, y - py)) / (REACH * 0.75)));
export type State = 'wet' | 'after' | 'clear' | 'half' | 'black';
export interface Press { x: number; y: number }

/** A sheet that comes out: the clue and the man have clocks of their own, and a finger slows what lies under it. */
export class Sheet {
  photo: Photo; kit: Kit; clue = 0; him = 0; second = 0; t = 0; after = 0; state: State = 'wet';
  /** Paper board on the picture, half that the filter slows, whether the lens is held over it. */
  board: Press | null = null; side: -1 | 0 | 1 = 0; lens = false; x: number; y: number; wave = 0;
  constructor(photo: Photo, kit: Kit, shift = 0) { this.photo = photo; this.kit = kit; this.y = photo.y; this.x = photo.who === 'far' || photo.who === 'mid' ? Math.max(-215, Math.min(215, photo.x + [0, 34, -34][shift % 3] * (photo.x > 0 ? -1 : 1))) : photo.x; }
  /** Where the finger has to be to hold him. In the mirrored street only the man in the window counts. */
  get hold(): Press { return this.photo.twist === 'mirror' ? { x: this.x - 262, y: this.y + 92 } : { x: this.x, y: this.y }; }
  /** The second shadow, and the woman behind the counter. */
  get other(): Press | null { return this.two ? { x: this.x + (this.photo.who === 'shade' ? 150 : 185), y: this.y - 34 } : null; }
  get two(): boolean { return this.photo.who === 'shade' || this.photo.clue === 'half'; }
  /** Share of time the clue needs less with better developer; the lens helps while it is held. */
  get reads(): number { return this.photo.read * DEV[this.kit.dev] * (this.lens ? LENS[this.kit.lens] : 1); }
  slow(px: number, py: number, finger: Press | null): number { let s = finger ? (0.22 + 0.09 * this.kit.glove) * cover(finger.x, finger.y, px, py) : 0; if (this.board) s += 0.1 * this.kit.board * cover(this.board.x, this.board.y, px, py); if (this.kit.filter && this.side && Math.sign(px) === this.side) s += 0.09; return s; }
  /** 0 bowed, 1 chin off the chest, 2 nose, 3 eyes under the hair, 4 he looks. */
  get lifted(): number { const h = Math.max(this.him, this.second); return h >= 1 ? 4 : h >= 0.8 ? 3 : h >= 0.56 ? 2 : h >= 0.3 ? 1 : 0; }
  /** How far the last sounds are gone; without him the room falls silent as well. */
  get hush(): number { return this.photo.who === 'none' ? Math.min(3, Math.floor(this.clue * 3.3)) : Math.min(3, this.lifted); }
  /** Something only shows when he is one step away. */
  get peek(): boolean { return !!this.photo.star && (this.photo.who === 'none' ? this.clue >= 0.96 : this.him >= 0.78 && this.him < 1); }
  lift(): void { if (this.state === 'wet') { this.state = 'after'; this.after = AFTER[this.kit.stop]; } }
  step(dt: number, finger: Press | null): void {
    if (this.state !== 'wet' && this.state !== 'after') return; const f = this.state === 'wet' ? finger : null, ph = this.photo; this.t += dt;
    if (ph.clue !== 'none') { let run = dt / (this.reads * (1 + this.slow(ph.cx, ph.cy, f))); if (ph.twist === 'late') run *= this.clue < 0.75 ? 1.25 : 0.625; this.clue = Math.min(1.2, this.clue + run); }
    if (ph.who !== 'none') { const h = this.hold, o = this.other, a = this.slow(h.x, h.y, f), b = o ? this.slow(o.x, o.y, f) : 0; this.him += (dt / (ph.up * (1 + a))) * (o && f && b > a + 0.12 ? 1.12 : 1); if (o) this.second += (dt / (ph.up * 1.08 * (1 + b))) * (f && a > b + 0.12 ? 1.12 : 1); if (ph.twist === 'step' && this.him > 0.45) this.x = Math.min(ph.x + 90, this.x + 60 * dt); }
    if (ph.who === 'self') { if (this.him >= 1) { this.him = 1; this.state = 'clear'; } else if (this.state === 'after' && (this.after -= dt) <= 0) this.state = 'clear'; return; }
    if (this.him >= 1 || this.second >= 1) { this.state = 'black'; return; }
    if (this.state === 'after' && (this.after -= dt) <= 0) this.state = this.clue >= 1 ? 'clear' : this.clue >= 0.62 ? 'half' : 'half';
  }
}

// ───────── The question on the rope ─────────

export type Verdict = 'right' | 'answer' | 'proof';
export function judge(roll: number, answer: number, a: number, b: number): Verdict { const r = ROLLS[roll]; if (answer !== r.right) return 'answer'; return r.proof.some(([p1, p2]) => (p1 === a && p2 === b) || (p1 === b && p2 === a)) ? 'right' : 'proof'; }
/** Something on the rope still proves the right answer. */
export const provable = (roll: number, clear: boolean[]): boolean => ROLLS[roll].proof.some(([a, b]) => clear[a] && clear[b]);

// ───────── Rolls that guests bring ─────────

export const GUESTS = 20;
const VIEWS: [scene: string, clues: string[]][] = [['shop', ['sign', 'plate', 'wanted']], ['wall', ['bike', 'calendar', 'repair']], ['levee', ['trees4', 'trees3']], ['river', ['gauge']], ['field', ['kite']], ['shore', ['shoe']], ['schoolyard', ['lunch', 'clock_short']], ['tailor', ['curtain_a']], ['teahouse', ['curtain_b', 'tripod']], ['counter', ['bottle_new', 'bottle_old', 'stove', 'dog']], ['door', ['coat', 'marks', 'cabinet']], ['pier', ['sailing', 'stop']], ['room', ['board', 'toy']], ['street', ['straight', 'dog']], ['studio', ['chair_back', 'child']], ['desk', ['envelope', 'invite', 'inkwell', 'ledger']]];
/** What each guest looks for: a clue picture. */
export const SOUGHT = ['dog', 'stove', 'plate', 'kite', 'marks', 'toy', 'bike', 'child', 'coat', 'shoe', 'curtain_a', 'invite', 'trees4', 'calendar', 'chair_back', 'envelope', 'lunch', 'bottle_old', 'gauge', 'sign'];
const dice = (n: number): number => { const v = Math.sin(n * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); };
export interface GuestRoll { photos: Photo[]; target: number }
export function guestRoll(g: number): GuestRoll {
  const want = SOUGHT[g], home = VIEWS.find((v) => v[1].includes(want))!, target = Math.floor(dice(g + 3) * 5), others = VIEWS.filter((v) => v !== home).sort((a, b) => dice(g * 31 + VIEWS.indexOf(a)) - dice(g * 31 + VIEWS.indexOf(b))), tight = g / 20;
  const photos = Array.from({ length: 5 }, (_, i): Photo => { const v = i === target ? home : others[i], clue = i === target ? want : v[1].filter((c) => c !== want)[Math.floor(dice(g * 7 + i) * v[1].filter((c) => c !== want).length)], who: Place = (['mid', 'far', 'none', 'near', 'mid'] as Place[])[(i + g) % 5], left = dice(g + i * 5) < 0.5 ? -1 : 1, size = who === 'near' ? 0.85 : who === 'mid' ? 0.75 : 0.52; return p(v[0], clue, who, [left * 150, who === 'near' ? 110 : who === 'mid' ? 50 : -100, size], [-left * 100, who === 'near' ? -110 : 40, 1.15], 13 + tight * 3 + dice(g * 3 + i), who === 'none' ? 99 : 12.6 - tight * 1.6 - dice(g + i) * 0.8); });
  return { photos, target };
}
