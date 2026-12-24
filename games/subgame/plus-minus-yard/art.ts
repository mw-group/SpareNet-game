// Every picture of the game: one name, one function. A file listed in FILES wins over the drawing of the same name,
// so finished pictures go into assets/ and into FILES, and nothing else has to change.
// Style: thick ink lines, flat body colour with one soft light from the upper left. Scrap is slate grey, whatever
// walks is orange, plus is red with horns, minus is blue with notches.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';

/** Finished pictures: name to file. */
export const FILES: Record<string, string> = {};

export const PAL = { ink: '#2b2130', night: '#2a2747', dusk: '#7a4a5e', glow: '#f2a65a', earth: '#b88a55', slate: '#565a6b', orange: '#f28a2e', plus: '#e5432f', minus: '#2f86e8', cream: '#fff0d2', brass: '#e8b64c' };

/** The little of the browser's 2D drawing that is used here. */
interface Grad { addColorStop(at: number, color: string): void }
export interface Pen {
  fillStyle: string | Grad; strokeStyle: string | Grad; lineWidth: number; lineCap: string; lineJoin: string; globalAlpha: number;
  shadowColor: string; shadowBlur: number; shadowOffsetY: number; globalCompositeOperation: string;
  save(): void; restore(): void; translate(x: number, y: number): void; rotate(a: number): void; scale(x: number, y: number): void;
  beginPath(): void; closePath(): void; moveTo(x: number, y: number): void; lineTo(x: number, y: number): void;
  quadraticCurveTo(a: number, b: number, x: number, y: number): void; bezierCurveTo(a: number, b: number, c: number, d: number, x: number, y: number): void;
  arc(x: number, y: number, r: number, a: number, b: number, back?: boolean): void; ellipse(x: number, y: number, rx: number, ry: number, turn: number, a: number, b: number): void;
  fill(): void; stroke(): void; clip(): void; fillRect(x: number, y: number, w: number, h: number): void;
  createLinearGradient(a: number, b: number, c: number, d: number): Grad; createRadialGradient(a: number, b: number, c: number, d: number, e: number, f: number): Grad;
  getImageData(x: number, y: number, w: number, h: number): { data: Uint8ClampedArray };
}
declare const document: { createElement(tag: 'canvas'): { width: number; height: number; getContext(kind: '2d', o?: unknown): Pen } };

type Draw = (c: Pen, w: number, h: number) => void;
export interface Picture { w: number; h: number; draw: Draw; scale?: number }

// ───────── Tools ─────────

const TAU = Math.PI * 2;
/** A colour moved towards white (k > 0) or towards the ink (k < 0). */
export function shade(color: string, k: number): string {
  const n = parseInt(color.slice(1, 7), 16), to = k > 0 ? [255, 246, 226] : [43, 33, 48], m = Math.abs(k);
  return '#' + [n >> 16, (n >> 8) & 255, n & 255].map((v, i) => Math.round(v + (to[i] - v) * m).toString(16).padStart(2, '0')).join('');
}
function down(c: Pen, y0: number, y1: number, ...colors: string[]): Grad { const g = c.createLinearGradient(0, y0, 0, y1); colors.forEach((k, i) => g.addColorStop(i / (colors.length - 1), k)); return g; }
function glow(c: Pen, x: number, y: number, r: number, color: string, a = 'cc'): void { const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, color + a); g.addColorStop(1, color + '00'); c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2); }
function round(c: Pen, x: number, y: number, w: number, h: number, r: number): void { c.beginPath(); c.moveTo(x + r, y); c.lineTo(x + w - r, y); c.quadraticCurveTo(x + w, y, x + w, y + r); c.lineTo(x + w, y + h - r); c.quadraticCurveTo(x + w, y + h, x + w - r, y + h); c.lineTo(x + r, y + h); c.quadraticCurveTo(x, y + h, x, y + h - r); c.lineTo(x, y + r); c.quadraticCurveTo(x, y, x + r, y); c.closePath(); }
function poly(c: Pen, ...p: number[]): void { c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.closePath(); }
function ink(c: Pen, w = 4, color = PAL.ink): void { c.lineWidth = w; c.strokeStyle = color; c.lineJoin = 'round'; c.lineCap = 'round'; c.stroke(); }
/** A body: colour with light above and shade below, inked. */
function box(c: Pen, x: number, y: number, w: number, h: number, r: number, color: string, line = 4): void {
  round(c, x, y, w, h, r); c.fillStyle = down(c, y, y + h, shade(color, 0.22), color, shade(color, -0.25)); c.fill();
  if (w > 16 && h > 16) { c.save(); c.clip(); c.globalAlpha = 0.35; round(c, x + line, y + line * 0.8, w - line * 2, Math.min(h * 0.22, 9), 4); c.fillStyle = '#fff6e0'; c.fill(); c.restore(); }
  round(c, x, y, w, h, r); ink(c, line);
}
function disc(c: Pen, x: number, y: number, r: number, color: string, line = 4): void {
  const g = c.createRadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r); g.addColorStop(0, shade(color, 0.35)); g.addColorStop(0.55, color); g.addColorStop(1, shade(color, -0.3));
  c.beginPath(); c.arc(x, y, r, 0, TAU); c.fillStyle = g; c.fill(); if (line) ink(c, line);
}
function line(c: Pen, w: number, color: string, ...p: number[]): void { c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); ink(c, w, color); }
/** A limb: an inked tube. */
function limb(c: Pen, w: number, color: string, ...p: number[]): void { line(c, w + 6, PAL.ink, ...p); line(c, w, color, ...p); }
function rust(c: Pen, x: number, y: number, r: number): void { c.save(); c.globalAlpha = 0.35; c.fillStyle = '#8c4a2c'; c.beginPath(); c.ellipse(x, y, r, r * 0.6, 0.3, 0, TAU); c.fill(); c.beginPath(); c.ellipse(x + r, y + r * 0.5, r * 0.4, r * 0.3, 0, 0, TAU); c.fill(); c.restore(); }
function bolt(c: Pen, x: number, y: number, r = 3): void { c.beginPath(); c.arc(x, y, r, 0, TAU); c.fillStyle = shade(PAL.slate, 0.4); c.fill(); ink(c, 1.8); }
type Mood = 'calm' | 'angry' | 'dazed' | 'happy' | 'wide' | 'sad';
/** Two eyes with brows, looking to the right. */
function eyes(c: Pen, x: number, y: number, gap: number, r: number, mood: Mood): void {
  for (const s of [-1, 1]) {
    const ex = x + (s * gap) / 2;
    if (mood === 'dazed') { line(c, 3, PAL.ink, ex - r * 0.7, y - r * 0.7, ex + r * 0.7, y + r * 0.7); line(c, 3, PAL.ink, ex + r * 0.7, y - r * 0.7, ex - r * 0.7, y + r * 0.7); continue; }
    if (mood === 'happy') { c.beginPath(); c.arc(ex, y + r * 0.4, r * 0.8, Math.PI * 1.1, Math.PI * 1.9); ink(c, 3.4); continue; }
    c.beginPath(); c.arc(ex, y, mood === 'wide' ? r * 1.2 : r, 0, TAU); c.fillStyle = PAL.cream; c.fill(); ink(c, 2.6);
    c.beginPath(); c.arc(ex + r * 0.3, y + (mood === 'sad' ? r * 0.3 : 0), r * 0.48, 0, TAU); c.fillStyle = PAL.ink; c.fill();
    if (mood === 'angry') line(c, 3.6, PAL.ink, ex - r * 1.1, y - r * (s < 0 ? 1.5 : 0.7), ex + r * 1.1, y - r * (s < 0 ? 0.7 : 1.5));
    if (mood === 'sad') line(c, 3, PAL.ink, ex - r, y - r * (s < 0 ? 0.9 : 1.6), ex + r, y - r * (s < 0 ? 1.6 : 0.9));
  }
}
/** Legs of a walker in three postures: two steps and dangling. */
function legs(c: Pen, xs: number[], top: number, foot: number, pose: number, w = 7): void {
  xs.forEach((x, i) => { const s = pose === 2 ? (i % 2 ? 7 : -7) : (i + pose) % 2 ? 5 : -5, up = pose === 2 ? 4 : (i + pose) % 2 ? 4 : 0; limb(c, w, shade(PAL.slate, 0.1), x, top, x + s * 0.5, (top + foot) / 2 - 2, x + s, foot - up - 5); round(c, x + s - 6, foot - up - 9, 17, 9, 4); c.fillStyle = PAL.ink; c.fill(); });
}

// ───────── Scrap ─────────

const barrel: Draw = (c, w, h) => { box(c, 5, 5, w - 10, h - 9, 7, PAL.slate); for (const y of [h * 0.33, h * 0.66]) line(c, 3.5, PAL.ink, 5, y, w - 5, y); c.beginPath(); c.arc(w * 0.62, h * 0.5, 5, 0, TAU); c.fillStyle = PAL.brass; c.fill(); ink(c, 2.4); rust(c, w * 0.3, h * 0.78, 7); };
const flat: Draw = (c, w, h) => { poly(c, 4, h - 4, 8, h * 0.4, w * 0.3, h * 0.62, w * 0.5, h * 0.25, w * 0.7, h * 0.6, w - 8, h * 0.3, w - 4, h - 4); c.fillStyle = down(c, 0, h, shade(PAL.slate, 0.2), shade(PAL.slate, -0.2)); c.fill(); ink(c); };
const engine: Draw = (c, w, h) => {
  box(c, 8, h * 0.4, w - 16, h * 0.52, 7, PAL.slate);
  for (let i = 0; i < 3; i++) { box(c, 11 + i * 13.5, 6, 11, h * 0.42, 3, shade(PAL.slate, 0.16), 3.2); line(c, 2, PAL.ink, 11 + i * 13.5, 14, 22 + i * 13.5, 14); }
  disc(c, w - 13, h * 0.66, 10, shade(PAL.slate, 0.25), 3.4); bolt(c, w - 13, h * 0.66, 2.6); disc(c, 17, h * 0.68, 6, PAL.brass, 3); rust(c, w * 0.45, h * 0.8, 7);
};
const car: Draw = (c, w, h) => {
  const col = '#6b6f82';
  c.beginPath(); c.moveTo(8, h * 0.74); c.quadraticCurveTo(6, h * 0.46, 22, h * 0.44); c.lineTo(36, h * 0.42); c.quadraticCurveTo(46, 8, 62, 7); c.lineTo(82, 7); c.quadraticCurveTo(96, 9, 102, h * 0.42); c.lineTo(114, h * 0.46); c.quadraticCurveTo(122, h * 0.5, 120, h * 0.76); c.closePath();
  c.fillStyle = down(c, 6, h * 0.8, shade(col, 0.32), col, shade(col, -0.25)); c.fill(); ink(c, 4.5);
  poly(c, 44, h * 0.42, 54, 15, 68, 14, 68, h * 0.42); c.fillStyle = '#2f3350'; c.fill(); ink(c, 3); poly(c, 75, h * 0.42, 75, 14, 86, 16, 94, h * 0.42); c.fillStyle = '#2f3350'; c.fill(); ink(c, 3);
  line(c, 2.4, '#a9b4d6', 50, h * 0.36, 60, 19); line(c, 2.6, PAL.ink, 71, h * 0.46, 71, h * 0.74); line(c, 3, PAL.ink, 77, h * 0.54, 84, h * 0.54);
  disc(c, 114, h * 0.58, 5, PAL.cream, 2.6); rust(c, 26, h * 0.6, 9); rust(c, 98, h * 0.64, 6);
  for (const x of [32, 98]) { disc(c, x, h * 0.78, 13, '#3a3646', 4); disc(c, x, h * 0.78, 5, shade(PAL.slate, 0.4), 2.4); }
};
const pipe: Draw = (c, w, h) => { disc(c, w / 2, h / 2, w / 2 - 4, '#7d7c88', 4.5); c.beginPath(); c.arc(w / 2, h / 2, w * 0.26, 0, TAU); c.fillStyle = '#2f2a3c'; c.fill(); ink(c, 4); line(c, 2.4, shade('#7d7c88', -0.3), 14, 20, 20, 16, 18, 26); line(c, 2.4, shade('#7d7c88', -0.3), w - 16, h - 20, w - 12, h - 28); };
const cube: Draw = (c, w, h) => { box(c, 4, 4, w - 8, h - 8, 5, '#4c4f61', 5); const l: number[][] = [[8, 20, 30, 28, 52, 16, w - 8, 26], [8, 44, 24, 38, 46, 50, w - 8, 42], [8, 62, 34, 58, 56, 66, w - 8, 58], [30, 28, 24, 38, 34, 58], [52, 16, 46, 50, 56, 66]]; for (const p of l) line(c, 2.6, '#2f3142', ...p); disc(c, 60, 32, 5, PAL.brass, 2.4); box(c, 14, 48, 16, 8, 2, '#8a5a48', 2.4); };

// ───────── Machines: pose 0 and 1 walk, 2 is hurt ─────────

type Pose = 0 | 1 | 2;
const dog = (p: Pose): Draw => (c, w, h) => {
  legs(c, [16, 27, 41], h * 0.6, h - 3, p, 6); limb(c, 4, PAL.slate, 9, h * 0.44, 3, h * 0.26 - p * 3);
  box(c, 7, h * 0.3, 42, h * 0.38, 12, PAL.orange); bolt(c, 15, h * 0.5);
  const o = p === 2 ? 0.5 : 0.22 - p * 0.12;
  for (const s of [-1, 1]) { c.save(); c.translate(43, h * 0.45); c.rotate(s * o); c.beginPath(); c.moveTo(-4, 0); c.quadraticCurveTo(12, s * 24, 30, s * 6); c.lineTo(27, s * 2); for (let i = 0; i < 3; i++) { c.lineTo(23 - i * 7, s * 7); c.lineTo(20 - i * 7, s * 1.5); } c.closePath(); c.fillStyle = s < 0 ? shade(PAL.slate, 0.35) : shade(PAL.slate, 0.1); c.fill(); ink(c, 3.6); c.restore(); }
  eyes(c, 34, h * 0.36, 13, 5.4, p === 2 ? 'dazed' : 'angry');
};
const drum = (p: Pose): Draw => (c, w, h) => {
  legs(c, [24, 42], h * 0.74, h - 2, p, 8);
  limb(c, 6, shade(PAL.orange, -0.2), 12, h * 0.46, 4, h * (p === 2 ? 0.28 : 0.6)); limb(c, 6, shade(PAL.orange, -0.2), w - 12, h * 0.46, w - 4, h * (p === 2 ? 0.3 : 0.56 + p * 0.06));
  box(c, 10, h * 0.17, w - 20, h * 0.62, 8, PAL.orange, 4.5); for (const y of [0.33, 0.64]) line(c, 3.4, PAL.ink, 10, h * y, w - 10, h * y);
  box(c, 14, 5, w - 28, h * 0.13, 5, shade(PAL.orange, -0.28)); line(c, 3.6, PAL.ink, w / 2, 5, w / 2, 1);
  eyes(c, w / 2 + 3, h * 0.44, 19, 6.4, p === 2 ? 'dazed' : 'angry'); line(c, 3, PAL.ink, w / 2 - 6, h * 0.57, w / 2 + 12, h * (p === 2 ? 0.6 : 0.56));
};
const dozer = (p: Pose): Draw => (c, w, h) => {
  box(c, 10, h * 0.28, 74, h * 0.42, 9, PAL.orange, 5); box(c, 18, 6, 38, h * 0.34, 7, PAL.orange, 5); box(c, 25, 13, 26, h * 0.2, 4, '#3a3f66', 3.4); box(c, 66, h * 0.1, 9, h * 0.22, 3, PAL.slate, 3.4);
  box(c, 6, h * 0.64, 82, h * 0.32, 14, '#4a4658', 5); for (let i = 0; i < 4; i++) disc(c, 20 + i * 18, h * 0.8, 7.5, shade(PAL.slate, 0.3), 3); for (let i = 0; i < 6; i++) line(c, 3, PAL.ink, 14 + i * 13 + p * 5, h * 0.64, 14 + i * 13 + p * 5, h * 0.68);
  limb(c, 7, shade(PAL.slate, 0.1), 82, h * 0.6, 98, h * 0.6); c.beginPath(); c.moveTo(w - 22, h * 0.24); c.quadraticCurveTo(w - 10, h * 0.6, w - 3, h * 0.94); c.lineTo(w - 24, h * 0.94); c.quadraticCurveTo(w - 30, h * 0.6, w - 22, h * 0.24); c.closePath(); c.fillStyle = down(c, h * 0.2, h, shade(PAL.slate, 0.5), PAL.slate); c.fill(); ink(c, 5);
  eyes(c, 62, h * 0.44, 20, 7, p === 2 ? 'dazed' : 'angry');
};
const rubber = (p: Pose): Draw => (c, w, h) => {
  legs(c, [24, 42], h * 0.8, h - 2, p, 7);
  const y = h * 0.46, sq = p === 1 ? 1 : 0; c.beginPath(); c.ellipse(w / 2, y + sq, w / 2 - 5, h * 0.4 - sq, 0, 0, TAU); c.fillStyle = down(c, 4, h * 0.9, '#6a5a72', '#443a50'); c.fill(); ink(c, 4.5);
  for (let i = 0; i < 12; i++) { const a = (i / 12) * TAU + p * 0.2; line(c, 3, PAL.ink, w / 2 + Math.cos(a) * (w / 2 - 6), y + Math.sin(a) * h * 0.38, w / 2 + Math.cos(a) * (w / 2 - 13), y + Math.sin(a) * h * 0.3); }
  disc(c, w / 2, y, w * 0.28, PAL.orange, 4); eyes(c, w / 2 + 2, y - 2, 15, 5.6, p === 2 ? 'dazed' : 'calm'); c.beginPath(); c.arc(w / 2 + 2, y + 6, 6, 0.2, Math.PI - 0.2); ink(c, 2.8);
  c.save(); c.globalAlpha = 0.55; c.beginPath(); c.ellipse(w * 0.27, h * 0.2, 9, 4, -0.7, 0, TAU); c.fillStyle = '#fff'; c.fill(); c.restore();
};
const plusbot = (p: Pose): Draw => (c, w, h) => {
  legs(c, [26, 44], h * 0.76, h - 2, p, 7);
  for (const s of [-1, 1]) { c.save(); c.translate(w / 2, h * 0.24); c.scale(s, 1); poly(c, 8, 4, 28, -14, 24, 8); c.fillStyle = PAL.plus; c.fill(); ink(c, 3.6); c.restore(); }
  box(c, w / 2 - 9, 3, 18, 12, 3, PAL.brass, 3.4); box(c, 11, h * 0.18, w - 22, h * 0.62, 10, PAL.orange, 4.5);
  c.save(); round(c, 13, h * 0.56, w - 26, h * 0.22, 7); c.clip(); c.fillStyle = PAL.plus; c.fillRect(0, h * 0.57, w, h * 0.3); c.restore(); line(c, 3, PAL.ink, 11, h * 0.57, w - 11, h * 0.57);
  line(c, 6, PAL.cream, w / 2 - 7, h * 0.67, w / 2 + 7, h * 0.67); line(c, 6, PAL.cream, w / 2, h * 0.67 - 7, w / 2, h * 0.67 + 7);
  eyes(c, w / 2 + 3, h * 0.38, 20, 6.6, p === 2 ? 'dazed' : 'wide');
};
const rat = (p: Pose): Draw => (c, w, h) => {
  c.beginPath(); c.moveTo(14, h * 0.66); c.bezierCurveTo(-4, h * 0.7, 2, h * 0.2, 14 + p * 3, h * 0.16); ink(c, 6); c.beginPath(); c.moveTo(14, h * 0.66); c.bezierCurveTo(-4, h * 0.7, 2, h * 0.2, 14 + p * 3, h * 0.16); ink(c, 2.6, PAL.brass);
  legs(c, [22, 40], h * 0.66, h - 1, p, 4);
  c.beginPath(); c.moveTo(12, h * 0.74); c.quadraticCurveTo(10, h * 0.26, 34, h * 0.28); c.quadraticCurveTo(48, h * 0.3, w - 3, h * 0.7); c.quadraticCurveTo(40, h * 0.88, 12, h * 0.74); c.closePath(); c.fillStyle = down(c, h * 0.2, h * 0.9, shade(PAL.orange, 0.25), shade(PAL.orange, -0.2)); c.fill(); ink(c, 3.8);
  disc(c, 30, h * 0.26, 8, shade(PAL.orange, 0.1), 3.4); disc(c, 30, h * 0.26, 3.4, '#8a4a3a', 0); eyes(c, 45, h * 0.5, 9, 3.8, p === 2 ? 'dazed' : 'wide'); disc(c, w - 4, h * 0.7, 3, PAL.ink, 0); line(c, 2, PAL.ink, w - 9, h * 0.74, w - 13, h * 0.9);
};
const tower: Draw = (c, w, h) => {
  for (const s of [-1, 1]) limb(c, 6, PAL.orange, w / 2 + s * 6, 52, w / 2 + s * 26, h - 6); for (let i = 0; i < 3; i++) { const y = 80 + i * 32, d = 11 + i * 4.6; line(c, 5, PAL.ink, w / 2 - d, y, w / 2 + d + 4, y + 26); line(c, 5, PAL.ink, w / 2 + d, y, w / 2 - d - 4, y + 26); }
  for (let i = 0; i < 3; i++) box(c, w / 2 - 22 + i * 3, 54 - i * 9, 44 - i * 6, 9, 4, i % 2 ? PAL.slate : shade(PAL.minus, 0.1), 3.2);
  disc(c, w / 2, 24, 19, PAL.minus, 4.5); eyes(c, w / 2 + 1, 22, 15, 5.4, 'angry'); box(c, w / 2 - 34, h - 12, 68, 11, 4, PAL.slate);
};
const truck = (full: boolean, hurt = false): Draw => (c, w, h) => {
  c.save(); c.translate(6, h * 0.62); c.rotate(full ? 0 : -0.16);
  if (full) for (let i = 0; i < 4; i++) box(c, 12 + i * 23, -62 + (i % 2) * 6, 24, 24, 4, PAL.slate, 3.4);
  poly(c, 0, -46, 104, -46, 98, 0, 10, 0); c.fillStyle = down(c, -46, 0, shade(PAL.orange, 0.2), shade(PAL.orange, -0.15)); c.fill(); ink(c, 5); for (const x of [28, 52, 76]) line(c, 3.6, PAL.ink, x, -42, x + 1, -4); c.restore();
  box(c, 106, h * 0.24, 46, h * 0.5, 9, PAL.orange, 5); box(c, 122, h * 0.31, 26, h * 0.18, 4, '#3a3f66', 3.4); eyes(c, 136, h * 0.59, 16, 6, hurt ? 'dazed' : 'angry'); box(c, 4, h * 0.63, w - 8, h * 0.12, 5, '#4a4658', 4);
  for (const x of [30, 62, 130]) { disc(c, x, h * 0.83, 15, '#3a3646', 4.5); disc(c, x, h * 0.83, 6, shade(PAL.slate, 0.4), 2.6); }
};

// ───────── The great ones ─────────

const press = (open: boolean, hurt = false): Draw => (c, w, h) => {
  box(c, 10, 6, w - 20, 46, 10, PAL.orange, 6); for (const x of [18, w - 40]) box(c, x, 44, 22, h - 60, 5, shade(PAL.orange, -0.18), 5);
  const jaw = open ? 60 : 98; box(c, w / 2 - 12, 46, 24, jaw - 36, 3, shade(PAL.slate, 0.4), 4.5);
  c.fillStyle = '#231c30'; c.fillRect(44, jaw + 26, w - 88, h - jaw - 62);
  box(c, 40, jaw, w - 80, 34, 6, shade(PAL.slate, 0.2), 5); box(c, 28, h - 46, w - 56, 40, 7, PAL.slate, 6);
  for (let i = 0; i < 6; i++) { const x = 46 + i * ((w - 92) / 6), t = (w - 92) / 6; poly(c, x, jaw + 34, x + t, jaw + 34, x + t / 2, jaw + 46); c.fillStyle = PAL.cream; c.fill(); ink(c, 3); poly(c, x, h - 46, x + t, h - 46, x + t / 2, h - 58); c.fillStyle = PAL.cream; c.fill(); ink(c, 3); }
  if (open) glow(c, w / 2, h - 74, 60, PAL.glow, '99');
  eyes(c, w / 2, 30, 54, 12, hurt ? 'dazed' : 'angry'); for (const x of [22, w - 22]) bolt(c, x, 22, 5); rust(c, 40, 42, 12);
};
/** One foot of the crane, with its hook; the sign of the hook is laid over it by the game. */
const crane = (hurt: boolean): Draw => (c, w, h) => {
  for (const s of [-1, 1]) limb(c, 10, PAL.orange, w / 2 + s * 16, 40, w / 2 + s * 46, h - 8); for (let i = 0; i < 4; i++) { const y = 70 + i * 44, d = 20 + i * 8; line(c, 6, PAL.ink, w / 2 - d, y, w / 2 + d + 7, y + 38); line(c, 6, PAL.ink, w / 2 + d, y, w / 2 - d - 7, y + 38); }
  box(c, w / 2 - 44, 8, 88, 54, 12, PAL.orange, 6); eyes(c, w / 2, 34, 36, 10, hurt ? 'dazed' : 'angry'); box(c, w / 2 - 62, h - 16, 124, 14, 5, PAL.slate, 5);
};
const hook: Draw = (c, w, h) => { line(c, 7, PAL.ink, w / 2, 0, w / 2, h * 0.4); line(c, 3, shade(PAL.slate, 0.5), w / 2, 0, w / 2, h * 0.4); box(c, w / 2 - 34, h * 0.36, 68, 22, 8, PAL.slate, 5); for (const s of [-1, 1]) box(c, w / 2 + s * 24 - 9, h * 0.52, 18, h * 0.42, 5, shade(PAL.slate, 0.3), 5); };
const beam: Draw = (c, w, h) => { for (let x = 10; x < w - 30; x += 40) { line(c, 5, PAL.ink, x, h - 8, x + 20, 10); line(c, 5, PAL.ink, x + 20, 10, x + 40, h - 8); } box(c, 2, 3, w - 4, 11, 4, PAL.orange, 4); box(c, 2, h - 14, w - 4, 11, 4, PAL.orange, 4); };
const coil = (sign: number, dead = false): Draw => (c, w, h) => {
  const col = dead ? '#6a6472' : sign > 0 ? PAL.plus : PAL.minus; if (!dead) glow(c, w / 2, 30, 46, col, '88');
  for (let i = 0; i < 4; i++) box(c, w / 2 - 14 - i * 3, 40 + i * 13, 28 + i * 6, 11, 5, i % 2 ? shade(PAL.slate, 0.35) : '#e9d9c0', 3.6); disc(c, w / 2, 26, 17, col, 4.5);
  box(c, 8, h * 0.62, w - 16, h * 0.35, 8, dead ? '#7a6a62' : PAL.orange, 5); eyes(c, w / 2, h * 0.76, 26, 7.5, dead ? 'dazed' : 'angry');
  if (sign && !dead) { line(c, 5, PAL.cream, w / 2 - 7, 26, w / 2 + 7, 26); if (sign > 0) line(c, 5, PAL.cream, w / 2, 19, w / 2, 33); }
};
const furnace = (open: boolean): Draw => (c, w, h) => {
  for (const x of [22, 98]) { box(c, x, 4, 28, 74, 5, '#8a5648', 5); line(c, 4, PAL.ink, x, 20, x + 28, 20); }
  box(c, 6, 60, w - 12, h - 66, 14, PAL.orange, 6); for (const x of [18, w - 18]) for (const y of [76, h - 22]) bolt(c, x, y, 4); eyes(c, w / 2, 86, 40, 10, open ? 'wide' : 'angry');
  round(c, 30, 104, w - 60, 62, 12); c.fillStyle = '#2a1c26'; c.fill(); ink(c, 5);
  if (open) { glow(c, w / 2, 140, 48, '#ff9a3c', 'ff'); for (let i = 0; i < 4; i++) { const x = 44 + i * 18; c.beginPath(); c.moveTo(x - 9, 164); c.quadraticCurveTo(x - 6, 134, x + 2, 118 + (i % 2) * 10); c.quadraticCurveTo(x + 12, 142, x + 9, 164); c.closePath(); c.fillStyle = i % 2 ? '#ffd35c' : '#ff7a35'; c.fill(); } }
  else { box(c, 32, 106, w / 2 - 34, 58, 5, PAL.slate, 4); box(c, w / 2 + 2, 106, w / 2 - 34, 58, 5, PAL.slate, 4); disc(c, w / 2 - 9, 135, 3.4, PAL.brass, 2); disc(c, w / 2 + 9, 135, 3.4, PAL.brass, 2); }
};

// ───────── Signs ─────────

/** Plus: a red disc with three horns. Minus: a blue disc with three bites. Told apart without colour. */
const badge = (sign: number): Draw => (c, w, h) => {
  const x = w / 2, y = h / 2, r = w * 0.33; c.beginPath();
  for (let i = 0; i < 3; i++) {
    const a = -Math.PI / 2 + (i / 3) * TAU, b = 0.38;
    if (i === 0) c.moveTo(x + Math.cos(a - b) * r, y + Math.sin(a - b) * r);
    if (sign > 0) c.lineTo(x + Math.cos(a) * r * 1.42, y + Math.sin(a) * r * 1.42); else c.lineTo(x + Math.cos(a) * r * 0.62, y + Math.sin(a) * r * 0.62);
    c.lineTo(x + Math.cos(a + b) * r, y + Math.sin(a + b) * r); c.arc(x, y, r, a + b, a + TAU / 3 - b);
  }
  c.closePath(); const col = sign > 0 ? PAL.plus : PAL.minus; c.fillStyle = down(c, y - r, y + r, shade(col, 0.28), col, shade(col, -0.18)); c.fill(); ink(c, w * 0.06);
  const s = r * 0.5; line(c, w * 0.11, '#fffaf0', x - s, y, x + s, y); if (sign > 0) line(c, w * 0.11, '#fffaf0', x, y - s, x, y + s);
};
/** The time left on a sign: n of twelve parts of a ring. */
const ring = (sign: number, n: number): Draw => (c, w) => { c.beginPath(); c.arc(w / 2, w / 2, w / 2 - 5, -Math.PI / 2, -Math.PI / 2 + (n / 12) * TAU - 0.001); ink(c, 7); c.beginPath(); c.arc(w / 2, w / 2, w / 2 - 5, -Math.PI / 2, -Math.PI / 2 + (n / 12) * TAU - 0.001); ink(c, 3.6, sign > 0 ? '#ff8a6e' : '#8cc4ff'); };
const aim: Draw = (c, w) => { for (let i = 0; i < 4; i++) { c.save(); c.translate(w / 2, w / 2); c.rotate((i * TAU) / 4 + TAU / 8); c.beginPath(); c.arc(0, 0, w / 2 - 7, -0.42, 0.42); ink(c, 9); c.beginPath(); c.arc(0, 0, w / 2 - 7, -0.42, 0.42); ink(c, 4.6, PAL.cream); c.restore(); } };
const aura = (sign: number): Draw => (c, w) => { glow(c, w / 2, w / 2, w / 2, sign > 0 ? '#ff6a4a' : '#5aa8ff', '99'); };
const dot = (color: string): Draw => (c, w) => { c.beginPath(); c.arc(w / 2, w / 2, w / 2 - 2, 0, TAU); c.fillStyle = color; c.fill(); ink(c, 2); };
const shadow: Draw = (c, w, h) => { c.save(); c.translate(w / 2, h / 2); c.scale(1, h / w); glow(c, 0, 0, w / 2, '#1c1428', 'aa'); c.restore(); };
const weight: Draw = (c, w, h) => { c.beginPath(); c.arc(w / 2, h * 0.24, w * 0.16, 0, TAU); ink(c, 3); poly(c, w * 0.28, h * 0.34, w * 0.72, h * 0.34, w * 0.92, h * 0.92, w * 0.08, h * 0.92); c.fillStyle = PAL.brass; c.fill(); ink(c, 3); };

// ───────── Gate, gun and the two of them ─────────

const gate: Draw = (c, w, h) => {
  for (const x of [4, w - 30]) box(c, x, 14, 26, h - 14, 4, '#7a5a4a', 5);
  for (const s of [0, 1]) { const x = 30 + s * (w / 2 - 30), dw = w / 2 - 30; box(c, x, 40, dw, h - 42, 3, '#a5744c', 5); for (let i = 1; i < 4; i++) line(c, 2.6, shade('#a5744c', -0.35), x + (dw * i) / 4, 46, x + (dw * i) / 4, h - 6); }
  box(c, 0, 8, w, 30, 6, '#5a4a5c', 5); for (let i = 0; i < 9; i++) { poly(c, 12 + i * 24, 34, 24 + i * 24, 34, 32 + i * 24, 13, 20 + i * 24, 13); c.fillStyle = PAL.brass; c.fill(); } round(c, 0, 8, w, 30, 6); ink(c, 5);
};
const plate: Draw = (c, w, h) => { box(c, 3, 3, w - 6, h - 6, 4, '#8d93a8', 4); for (const x of [10, w - 10]) for (const y of [10, h - 10]) bolt(c, x, y, 2.6); line(c, 2.4, '#c6ccdf', 18, h * 0.42, w - 18, h * 0.36); };
const seat: Draw = (c, w, h) => { box(c, w / 2 - 46, h - 26, 92, 22, 6, PAL.slate, 5); box(c, w / 2 - 12, h - 44, 24, 24, 3, shade(PAL.slate, -0.1), 4.5); c.beginPath(); c.arc(w / 2, h - 44, 32, Math.PI, 0); c.closePath(); c.fillStyle = down(c, h - 76, h - 44, shade(PAL.brass, 0.3), PAL.brass, shade(PAL.brass, -0.25)); c.fill(); ink(c, 5); };
/** The gun points up; the game turns it round its lower end. Five coats of paint. */
const gun = (coat: string): Draw => (c, w, h) => { box(c, w / 2 - 13, 26, 26, h - 34, 6, coat, 5); for (let i = 0; i < 3; i++) box(c, w / 2 - 18, 40 + i * 17, 36, 9, 4, i % 2 ? shade(PAL.slate, 0.3) : shade(coat, -0.2), 3.6); c.beginPath(); c.moveTo(w / 2 - 22, 4); c.lineTo(w / 2 - 22, 18); c.quadraticCurveTo(w / 2 - 20, 34, w / 2, 34); c.quadraticCurveTo(w / 2 + 20, 34, w / 2 + 22, 18); c.lineTo(w / 2 + 22, 4); c.lineTo(w / 2 + 10, 4); c.lineTo(w / 2 + 10, 14); c.quadraticCurveTo(w / 2, 24, w / 2 - 10, 14); c.lineTo(w / 2 - 10, 4); c.closePath(); c.fillStyle = shade(PAL.slate, 0.45); c.fill(); ink(c, 5); };
export const COATS = ['#8a5b8c', '#3f8f7a', '#c9503c', '#3b6fb0', '#e0a92e', '#3a3646'];
/** A-Man, the keeper: grey moustache, cap, lamp-lit cheeks. */
const aman = (mood: Mood): Draw => (c, w, h) => {
  c.beginPath(); c.moveTo(8, h - 3); c.quadraticCurveTo(10, h * 0.62, w / 2, h * 0.6); c.quadraticCurveTo(w - 10, h * 0.62, w - 8, h - 3); c.closePath(); c.fillStyle = down(c, h * 0.6, h, '#5d7f8c', '#3c5563'); c.fill(); ink(c, 5); line(c, 3, PAL.ink, w / 2, h * 0.72, w / 2, h - 5);
  round(c, w * 0.22, h * 0.24, w * 0.56, h * 0.46, w * 0.22); c.fillStyle = down(c, h * 0.2, h * 0.7, '#f4c79a', '#d99a6c'); c.fill(); ink(c, 5);
  c.save(); c.globalAlpha = 0.4; for (const x of [0.32, 0.68]) { c.beginPath(); c.arc(w * x, h * 0.52, w * 0.06, 0, TAU); c.fillStyle = '#e0603e'; c.fill(); } c.restore();
  eyes(c, w / 2 + 2, h * 0.41, w * 0.24, w * 0.055, mood); disc(c, w / 2 + 3, h * 0.49, w * 0.06, '#e0986c', 3.4);
  for (const s of [-1, 1]) { c.beginPath(); c.moveTo(w / 2, h * 0.54); c.quadraticCurveTo(w / 2 + s * w * 0.14, h * 0.5, w / 2 + s * w * 0.25, h * (mood === 'sad' ? 0.64 : 0.57)); c.quadraticCurveTo(w / 2 + s * w * 0.12, h * 0.65, w / 2, h * 0.59); c.closePath(); c.fillStyle = '#e9e2d8'; c.fill(); ink(c, 3.6); }
  c.beginPath(); c.moveTo(w * 0.17, h * 0.3); c.quadraticCurveTo(w * 0.2, h * 0.05, w / 2, h * 0.05); c.quadraticCurveTo(w * 0.8, h * 0.05, w * 0.82, h * 0.28); c.lineTo(w * 0.96, h * 0.32); c.quadraticCurveTo(w * 0.7, h * 0.36, w * 0.17, h * 0.3); c.closePath(); c.fillStyle = down(c, 0, h * 0.35, '#7d6a94', '#51446a'); c.fill(); ink(c, 5); disc(c, w * 0.56, h * 0.17, w * 0.06, PAL.brass, 3.4);
};
/** Zero, a pocket calculator with a face on its display: five faces to collect. */
const zero = (face: number): Draw => (c, w, h) => {
  line(c, 5, PAL.ink, w * 0.7, h * 0.12, w * 0.8, 2); disc(c, w * 0.8, 5, 4.5, PAL.plus, 3); box(c, 5, h * 0.1, w - 10, h * 0.86, 9, '#e9dcc4', 5); box(c, 12, h * 0.18, w - 24, h * 0.36, 5, '#25382f', 4);
  const g = '#8dffb0', x = w / 2, y = h * 0.35, e = w * 0.15, l = (...p: number[]) => line(c, 4, g, ...p), eye = (s: number) => { c.beginPath(); c.arc(x + s * e, y - 3, 3.4, 0, TAU); c.fillStyle = g; c.fill(); };
  if (face === 0) { eye(-1); eye(1); l(x - 6, y + 8, x + 6, y + 8); }
  if (face === 1) { eye(-1); eye(1); c.beginPath(); c.arc(x, y + 3, 7, 0.2, Math.PI - 0.2); ink(c, 4, g); }
  if (face === 2) { for (const s of [-1, 1]) l(x + s * e - 5, y, x + s * e, y - 6, x + s * e + 5, y); c.beginPath(); c.arc(x, y + 4, 8, 0, Math.PI); c.closePath(); ink(c, 3.4, g); }
  if (face === 3) { l(x - e - 5, y - 3, x - e + 5, y - 3); l(x - e, y - 8, x - e, y + 2); l(x + e - 5, y - 3, x + e + 5, y - 3); l(x - 5, y + 9, x + 5, y + 7); }
  if (face === 4) { for (const s of [-1, 1]) { l(x + s * e - 5, y - 7, x + s * e + 5, y + 2); l(x + s * e + 5, y - 7, x + s * e - 5, y + 2); } c.beginPath(); c.arc(x, y + 9, 4.5, 0, TAU); ink(c, 3.4, g); }
  if (face === 5) { for (const s of [-1, 1]) { c.beginPath(); for (let i = 0; i < 5; i++) { const a = -Math.PI / 2 + (i * TAU * 2) / 5; if (i) c.lineTo(x + s * e + Math.cos(a) * 8, y - 3 + Math.sin(a) * 8); else c.moveTo(x + s * e + Math.cos(a) * 8, y - 3 + Math.sin(a) * 8); } c.closePath(); c.fillStyle = g; c.fill(); } c.beginPath(); c.arc(x, y + 5, 8, 0, Math.PI); c.closePath(); c.fillStyle = g; c.fill(); }
  const keys = ['#e5432f', '#8a8494', '#2f86e8', '#8a8494', '#8a8494', '#e8b64c']; keys.forEach((k, i) => box(c, 13 + (i % 3) * ((w - 28) / 3 + 1), h * 0.61 + Math.floor(i / 3) * h * 0.15, (w - 34) / 3, h * 0.11, 3, k, 2.6));
};

// ───────── The yard behind ─────────

/** Skies: dusk, deep night, early light. */
const SKIES = [['#2f2a55', '#7b4766', '#e58a52', '#f7b768'], ['#191a3a', '#2f2f5e', '#5d4a72', '#a9656a'], ['#39507c', '#7f7fa0', '#e3a78a', '#ffdca0']];
const HORIZON = 470;
const yard = (no: number): Draw => (c, w, h) => {
  const s = SKIES[no]; let seed = 40 + no * 7; const r = (): number => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  c.fillStyle = down(c, 0, HORIZON, ...s); c.fillRect(0, 0, w, HORIZON + 4);
  for (let i = 0; i < (no === 2 ? 14 : 70); i++) { c.globalAlpha = 0.25 + r() * 0.5; c.beginPath(); c.arc(r() * w, r() * 230, 0.8 + r() * 1.4, 0, TAU); c.fillStyle = '#fff4dc'; c.fill(); } c.globalAlpha = 1;
  if (no < 2) { glow(c, 1010, 110, 150, '#ffe9b8', '55'); disc(c, 1010, 110, 38, '#ffe6b0', 0); c.globalAlpha = 0.25; for (const [x, y, q] of [[1000, 98, 8], [1022, 118, 11], [998, 126, 5]]) { c.beginPath(); c.arc(x, y, q, 0, TAU); c.fillStyle = '#c98f5c'; c.fill(); } c.globalAlpha = 1; }
  for (let i = 0; i < 5; i++) { const y = 130 + i * 50, x = r() * w; c.globalAlpha = 0.16; c.beginPath(); c.ellipse(x, y, 190 + r() * 120, 12 + r() * 9, 0, 0, TAU); c.ellipse(x + 90, y - 9, 100, 13, 0, 0, TAU); c.fillStyle = s[3]; c.fill(); } c.globalAlpha = 1;
  // Hills with the town: a few lit windows that say what the gate is for.
  c.beginPath(); c.moveTo(0, 400); c.bezierCurveTo(240, 330, 420, 370, 640, 345); c.bezierCurveTo(880, 320, 1050, 385, w, 350); c.lineTo(w, HORIZON); c.lineTo(0, HORIZON); c.closePath(); c.fillStyle = down(c, 330, HORIZON, shade(s[1], -0.15), shade(s[2], -0.35)); c.fill();
  for (let i = 0; i < 26; i++) { const x = 440 + i * 16 + r() * 8, bh = 16 + r() * 28, y = 352 - bh + r() * 8; c.fillStyle = shade(s[1], -0.42); c.fillRect(x, y, 14, bh + 20); poly(c, x - 2, y, x + 7, y - 8, x + 16, y); c.fill(); if (r() < 0.75) { c.fillStyle = '#ffd98a'; c.fillRect(x + 4, y + 7, 4, 5); } }
  // Heaps of old iron.
  const heap = (x: number, top: number, wide: number, k: number): void => { c.fillStyle = shade(PAL.slate, k); c.beginPath(); c.moveTo(x - wide, HORIZON); let q = x - wide; while (q < x + wide) { const e = 1 - Math.abs(q - x) / wide; c.lineTo(q, HORIZON - top * e - r() * 16); q += 12 + r() * 20; c.lineTo(q, HORIZON - top * (1 - Math.abs(q - x) / wide) - r() * 16); } c.lineTo(x + wide, HORIZON); c.closePath(); c.fill(); };
  heap(110, 180, 210, -0.55); heap(1190, 200, 230, -0.55); heap(300, 100, 170, -0.4); heap(980, 110, 180, -0.4);
  // The fence of corrugated sheets.
  for (let x = -10, i = 0; x < w; x += 58, i++) { const top = 356 + (i % 3) * 5, col = ['#86624f', '#7a5f5a', '#93694c'][i % 3]; c.fillStyle = down(c, top, HORIZON, shade(col, 0.12), shade(col, -0.35)); c.fillRect(x, top, 57, HORIZON - top + 8); c.globalAlpha = 0.28; for (let k = 0; k < 6; k++) { c.fillStyle = k % 2 ? '#2b2130' : '#ffe0b0'; c.fillRect(x + 3 + k * 9.4, top + 3, 3.4, HORIZON - top); } c.globalAlpha = 1; line(c, 3.4, PAL.ink, x, top, x + 57, top); line(c, 3, PAL.ink, x, top, x, HORIZON); if (i % 4 === 1) rust(c, x + 26, top + 40, 15); }
  // Ground: ochre dirt, brighter where the lamps shine.
  c.fillStyle = down(c, HORIZON, h, '#8f6a4a', '#b98c58', '#a4764a', '#5f4438'); c.fillRect(0, HORIZON, w, h - HORIZON); line(c, 5, PAL.ink, 0, HORIZON, w, HORIZON);
  for (const x of [220, 640, 1060]) { c.save(); c.translate(x, 566); c.scale(1, 0.24); glow(c, 0, 0, 300, '#ffdf9a', '88'); c.restore(); }
  for (let i = 0; i < 90; i++) { const y = HORIZON + 12 + r() * 230; c.globalAlpha = 0.3; c.beginPath(); c.ellipse(r() * w, y, 2 + r() * 7, 1.4 + r() * 2.4, 0, 0, TAU); c.fillStyle = r() < 0.5 ? '#6b4b38' : '#e0b67c'; c.fill(); } c.globalAlpha = 0.22;
  for (const y of [604, 624, 662]) for (let x = 0; x < w; x += 22) line(c, 5, '#5c3f34', x + (y % 13), y + Math.sin(x / 90) * 5, x + 10 + (y % 13), y + 4 + Math.sin(x / 90) * 5); c.globalAlpha = 1;
  for (const [x, y, q] of [[330, 640, 70], [930, 668, 92]]) { c.beginPath(); c.ellipse(x, y, q, q * 0.17, 0, 0, TAU); c.fillStyle = down(c, y - 14, y + 14, s[1], s[2]); c.fill(); ink(c, 3, shade(PAL.earth, -0.5)); line(c, 2.4, '#ffe9c4', x - q * 0.4, y - 4, x + q * 0.1, y - 5); }
  // Lamp posts.
  for (const x of [220, 1060]) { line(c, 9, PAL.ink, x, HORIZON + 6, x, 210, x + (x < 640 ? 46 : -46), 196); line(c, 4, '#7d6f80', x, HORIZON + 6, x, 210, x + (x < 640 ? 46 : -46), 196); const q = x + (x < 640 ? 46 : -46); glow(c, q, 206, 120, '#ffe2a0', '77'); poly(c, q - 20, 208, q + 20, 208, q + 10, 192, q - 10, 192); c.fillStyle = PAL.brass; c.fill(); ink(c, 3.6); }
};
/** Darkness of the yard without power: black with a soft hole; the signs shine above it. */
const dark: Draw = (c, w, h) => { c.fillStyle = '#0c0a1c'; c.globalAlpha = 0.86; c.fillRect(0, 0, w, h); };
const belt: Draw = (c, w, h) => { box(c, 0, 2, w, h - 4, 6, '#4a4658', 4); for (let x = 8; x < w; x += 40) { poly(c, x, h - 9, x + 14, h / 2, x, 9, x + 8, 9, x + 22, h / 2, x + 8, h - 9); c.fillStyle = PAL.brass; c.fill(); } };
const cable: Draw = (c, w, h) => { line(c, 7, PAL.ink, w / 2, 0, w / 2, h); line(c, 2.6, shade(PAL.slate, 0.4), w / 2, 0, w / 2, h); };
const claw: Draw = (c, w, h) => { box(c, w / 2 - 15, 2, 30, 16, 5, PAL.brass, 4); for (const s of [-1, 1]) { c.beginPath(); c.moveTo(w / 2 + s * 10, 18); c.quadraticCurveTo(w / 2 + s * 34, 24, w / 2 + s * 22, h - 4); ink(c, 9); c.beginPath(); c.moveTo(w / 2 + s * 10, 18); c.quadraticCurveTo(w / 2 + s * 34, 24, w / 2 + s * 22, h - 4); ink(c, 4, shade(PAL.slate, 0.4)); } };

// ───────── Paper, tin and tags for the pages ─────────

/** A riveted tin sign, for the title and the headings. */
const tin = (color: string): Draw => (c, w, h) => { c.shadowColor = '#00000088'; c.shadowBlur = 14; c.shadowOffsetY = 7; round(c, 8, 6, w - 16, h - 20, 12); c.fillStyle = color; c.fill(); c.shadowColor = '#00000000'; box(c, 8, 6, w - 16, h - 20, 12, color, 5); round(c, 17, 15, w - 34, h - 38, 7); ink(c, 2.6, shade(color, 0.5)); for (const x of [25, w - 25]) for (const y of [23, h - 31]) bolt(c, x, y, 4); rust(c, w * 0.85, h - 34, 15); rust(c, w * 0.12, h * 0.5, 9); };
/** A button of thick painted steel; `lit` is the chosen one. */
const button = (color: string, lit: boolean): Draw => (c, w, h) => { round(c, 5, 12, w - 10, h - 17, 12); c.fillStyle = shade(color, -0.55); c.fill(); ink(c, 5); box(c, 5, 5, w - 10, h - 19, 12, color, 5); if (lit) { round(c, 11, 11, w - 22, h - 31, 7); ink(c, 3.4, PAL.cream); } };
/** A yard's tag on its wire. */
const tag = (state: 'open' | 'shut' | 'boss' | 'next'): Draw => (c, w, h) => {
  const col = state === 'shut' ? '#6d6676' : state === 'boss' ? '#c9503c' : state === 'next' ? PAL.brass : '#d9b98a';
  c.beginPath(); c.arc(w / 2, 9, 6, 0, TAU); ink(c, 4); c.beginPath(); c.moveTo(26, 14); c.lineTo(w - 26, 14); c.lineTo(w - 6, 34); c.lineTo(w - 6, h - 8); c.lineTo(6, h - 8); c.lineTo(6, 34); c.closePath(); c.fillStyle = down(c, 14, h, shade(col, 0.25), col, shade(col, -0.18)); c.fill(); ink(c, 4.5); c.beginPath(); c.arc(w / 2, 24, 5, 0, TAU); c.fillStyle = PAL.ink; c.fill();
};
const star = (on: boolean): Draw => (c, w) => { c.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + (i * TAU) / 10, r = i % 2 ? w * 0.22 : w * 0.43; if (i) c.lineTo(w / 2 + Math.cos(a) * r, w / 2 + Math.sin(a) * r + 1); else c.moveTo(w / 2, w / 2 - r + 1); } c.closePath(); c.fillStyle = on ? down(c, 0, w, '#fff0a8', PAL.brass) : '#5b5266'; c.fill(); ink(c, w * 0.08); };
const lock: Draw = (c, w, h) => { c.beginPath(); c.arc(w / 2, h * 0.42, w * 0.24, Math.PI, 0); ink(c, 6); box(c, w * 0.16, h * 0.42, w * 0.68, h * 0.48, 5, PAL.brass, 3.6); c.beginPath(); c.arc(w / 2, h * 0.64, 3.4, 0, TAU); c.fillStyle = PAL.ink; c.fill(); };
/** Copper wire, the money. */
const copper: Draw = (c, w) => { for (const r of [w * 0.4, w * 0.29, w * 0.18]) { c.beginPath(); c.arc(w / 2, w / 2, r, 0, TAU); ink(c, w * 0.13); c.beginPath(); c.arc(w / 2, w / 2, r, 0, TAU); ink(c, w * 0.07, '#e88a4e'); } line(c, w * 0.12, PAL.ink, w * 0.82, w * 0.6, w * 0.94, w * 0.9); line(c, w * 0.06, '#e88a4e', w * 0.82, w * 0.6, w * 0.94, w * 0.9); };
/** Workbench of the parts page. */
const bench: Draw = (c, w, h) => { c.fillStyle = down(c, 0, h, '#5a4038', '#7a5644', '#4c342f'); c.fillRect(0, 0, w, h); let s = 9; const r = (): number => { s = (s * 16807) % 2147483647; return s / 2147483647; }; for (let y = 0; y < h; y += 90) { line(c, 4, '#36242a', 0, y, w, y); c.globalAlpha = 0.25; for (let i = 0; i < 9; i++) { const x = r() * w, k = y + 12 + r() * 66; line(c, 2, '#2e1e22', x, k, x + 90 + r() * 170, k + r() * 6 - 3); } c.globalAlpha = 1; } glow(c, 640, 250, 620, '#ffcf8a', '4a'); };
/** Board with the wires the tags hang on. */
const board: Draw = (c, w, h) => { yard(0)(c, w, h); c.globalAlpha = 0.62; c.fillStyle = '#211a35'; c.fillRect(0, 0, w, h); c.globalAlpha = 1; for (const y of [176, 340, 504]) { c.beginPath(); c.moveTo(-10, y - 18); c.quadraticCurveTo(w / 2, y + 22, w + 10, y - 18); ink(c, 6); c.beginPath(); c.moveTo(-10, y - 18); c.quadraticCurveTo(w / 2, y + 22, w + 10, y - 18); ink(c, 2.4, '#c9b79a'); } };
/** Squared paper with a spiral: the book of six shots. */
const book: Draw = (c, w, h) => { c.shadowColor = '#00000088'; c.shadowBlur = 22; c.shadowOffsetY = 9; round(c, 24, 14, w - 48, h - 44, 10); c.fillStyle = '#f7ead0'; c.fill(); c.shadowColor = '#00000000'; round(c, 24, 14, w - 48, h - 44, 10); ink(c, 5); c.globalAlpha = 0.5; for (let x = 48; x < w - 30; x += 24) line(c, 1, '#b9cbd0', x, 18, x, h - 34); for (let y = 36; y < h - 36; y += 24) line(c, 1, '#b9cbd0', 28, y, w - 28, y); c.globalAlpha = 1; for (let y = 40; y < h - 50; y += 34) { disc(c, 44, y, 6, '#4a3f58', 0); c.beginPath(); c.arc(30, y, 13, -0.4, Math.PI * 1.3, true); ink(c, 5, '#8a8494'); } };
/** The time card a shift ends on. */
const card: Draw = (c, w, h) => { c.shadowColor = '#00000099'; c.shadowBlur = 24; c.shadowOffsetY = 10; round(c, 24, 18, w - 48, h - 52, 14); c.fillStyle = '#f3e2bf'; c.fill(); c.shadowColor = '#00000000'; round(c, 24, 18, w - 48, h - 52, 14); c.fillStyle = down(c, 18, h, '#fbeed2', '#ecd6ab'); c.fill(); ink(c, 5); c.save(); round(c, 24, 18, w - 48, h - 52, 14); c.clip(); c.fillStyle = PAL.plus; c.fillRect(24, 18, w - 48, 12); c.restore(); c.globalAlpha = 0.45; for (let y = 170; y < h - 60; y += 44) line(c, 2, '#b08a5c', 56, y, w - 56, y); c.globalAlpha = 1; disc(c, w / 2, 48, 10, PAL.ink, 0); };
const bubble: Draw = (c, w, h) => { round(c, 6, 5, w - 12, h - 24, 18); c.fillStyle = '#fffaf0'; c.fill(); ink(c, 5); poly(c, 44, h - 21, 72, h - 21, 48, h - 3); c.fillStyle = '#fffaf0'; c.fill(); line(c, 5, PAL.ink, 44, h - 18, 48, h - 3, 72, h - 18); };
const slab: Draw = (c, w, h) => { round(c, 3, 3, w - 6, h - 6, 20); c.fillStyle = '#211a35d8'; c.fill(); ink(c, 3); };
/** A work glove with one finger out: the tip is at 30, 6. */
const hand: Draw = (c) => { c.beginPath(); c.moveTo(20, 60); c.lineTo(20, 15); c.quadraticCurveTo(20, 5, 30, 5); c.quadraticCurveTo(40, 5, 40, 15); c.lineTo(40, 40); c.quadraticCurveTo(52, 34, 56, 44); c.quadraticCurveTo(68, 39, 70, 50); c.quadraticCurveTo(79, 48, 78, 60); c.lineTo(75, 78); c.lineTo(30, 78); c.quadraticCurveTo(12, 66, 6, 50); c.quadraticCurveTo(7, 40, 16, 46); c.closePath(); c.fillStyle = down(c, 5, 80, '#fff6e2', '#f0cf98'); c.fill(); ink(c, 5); line(c, 3, PAL.ink, 41, 44, 41, 54); line(c, 3, PAL.ink, 56, 47, 56, 56); box(c, 26, 76, 54, 20, 6, PAL.plus); };
const strip: Draw = (c, w, h) => { round(c, 3, 3, w - 6, h - 6, h / 2 - 4); c.fillStyle = '#211a35d8'; c.fill(); ink(c, 3); };
const round_ = (color: string): Draw => (c, w) => { c.beginPath(); c.arc(w / 2, w / 2 + 4, w / 2 - 8, 0, TAU); c.fillStyle = shade(color, -0.55); c.fill(); ink(c, 5); disc(c, w / 2, w / 2 - 1, w / 2 - 8, color, 5); };
const pause: Draw = (c, w, h) => { for (const x of [0.36, 0.64]) line(c, w * 0.15, PAL.cream, w * x, h * 0.3, w * x, h * 0.7); };
const turn: Draw = (c, w) => { for (const s of [0, Math.PI]) { c.save(); c.translate(w / 2, w / 2); c.rotate(s); c.beginPath(); c.arc(0, 0, w * 0.3, -0.2, Math.PI * 0.72); ink(c, w * 0.17); c.beginPath(); c.arc(0, 0, w * 0.3, -0.2, Math.PI * 0.72); ink(c, w * 0.09, PAL.cream); poly(c, w * 0.16, -w * 0.1, w * 0.46, -w * 0.1, w * 0.3, -w * 0.3); c.fillStyle = PAL.cream; c.fill(); ink(c, 3); c.restore(); } };
const spade: Draw = (c, w) => { line(c, w * 0.14, PAL.ink, w * 0.5, w * 0.12, w * 0.5, w * 0.5); line(c, w * 0.07, PAL.cream, w * 0.5, w * 0.12, w * 0.5, w * 0.5); poly(c, w * 0.24, w * 0.52, w * 0.76, w * 0.52, w * 0.5, w * 0.84); c.fillStyle = PAL.cream; c.fill(); ink(c, 3.4); line(c, 4, PAL.cream, w * 0.16, w * 0.92, w * 0.84, w * 0.92); };
const wire: Draw = (c, w) => { line(c, w * 0.09, PAL.cream, w * 0.5, w * 0.12, w * 0.5, w * 0.5); for (const [y, k] of [[0.5, 0.32], [0.65, 0.21], [0.8, 0.1]]) line(c, w * 0.09, PAL.cream, w * (0.5 - k), w * y, w * (0.5 + k), w * y); };
/** Little pictures of the parts. */
const part = (id: string): Draw => (c, w) => {
  if (id === 'coil') { for (let i = 0; i < 5; i++) { c.beginPath(); c.ellipse(w * 0.5, w * (0.24 + i * 0.13), w * 0.3, w * 0.08, 0, 0, TAU); ink(c, 8); c.beginPath(); c.ellipse(w * 0.5, w * (0.24 + i * 0.13), w * 0.3, w * 0.08, 0, 0, TAU); ink(c, 4, '#e88a4e'); } }
  if (id === 'load') { for (let i = 0; i < 3; i++) { c.save(); c.translate(w * (0.24 + i * 0.26), w * 0.5); c.scale(0.4, 0.4); c.translate(-w / 2, -w / 2); badge(i % 2 ? -1 : 1)(c, w, w); c.restore(); } line(c, 6, PAL.ink, w * 0.14, w * 0.78, w * 0.8, w * 0.78); poly(c, w * 0.78, w * 0.68, w * 0.78, w * 0.88, w * 0.94, w * 0.78); c.fillStyle = PAL.ink; c.fill(); }
  if (id === 'hold') { disc(c, w * 0.5, w * 0.54, w * 0.32, PAL.cream, 5); line(c, 5, PAL.ink, w * 0.5, w * 0.34, w * 0.5, w * 0.54, w * 0.64, w * 0.62); box(c, w * 0.43, w * 0.1, w * 0.14, w * 0.12, 3, PAL.brass, 4); }
  if (id === 'plates') for (let i = 0; i < 3; i++) { c.save(); c.translate(w * (0.12 + i * 0.07), w * (0.18 + i * 0.17)); plate(c, w * 0.62, w * 0.3); c.restore(); }
  if (id === 'again') { c.save(); c.translate(w * 0.08, w * 0.08); c.scale(0.84, 0.84); turn(c, w, w); c.restore(); }
  if (id === 'earth') { c.save(); disc(c, w / 2, w / 2, w * 0.38, '#5d7f8c', 5); wire(c, w, w); c.restore(); }
  if (id === 'chain') { for (const i of [0, 1]) { c.save(); c.translate(w * (0.36 + i * 0.28), w * (0.4 + i * 0.18)); c.rotate(0.6); round(c, -w * 0.2, -w * 0.12, w * 0.4, w * 0.24, w * 0.12); ink(c, 13); ink(c, 6, shade(PAL.slate, 0.4)); c.restore(); } }
};
/** The cover, and the heart of the title page: a car comes down on a dog. */
export const cover: Draw = (c, w, h) => {
  c.save(); c.scale(w / 1280, h / 720); yard(0)(c, 1280, 720);
  const at = (d: Draw, x: number, y: number, pw: number, ph: number, k: number, turnBy = 0, flip = 1): void => { c.save(); c.translate(x, y); c.rotate(turnBy); c.scale(k * flip, k); c.translate(-pw / 2, -ph / 2); d(c, pw, ph); c.restore(); };
  at(car, 470, 330, 128, 64, 3.1, 0.22); at(badge(1), 520, 250, 64, 64, 2.4); at(dog(2), 700, 610, 74, 60, 2.6, 0, -1); at(badge(-1), 780, 520, 64, 64, 2.2); at(drum(0), 1090, 560, 66, 78, 2.6, 0, -1); at(engine, 180, 620, 58, 52, 2.3, -0.1);
  for (let i = 0; i < 9; i++) at(dot(i % 2 ? '#ff8a6e' : '#8cc4ff'), 575 + i * 21, 325 + i * 20, 16, 16, 1.3); c.restore();
};

// ───────── The list ─────────

const P: Record<string, Picture> = {};
const add = (name: string, w: number, h: number, draw: Draw, scale?: number): void => { P[name] = { w, h, draw, scale }; };
add('barrel', 44, 50, barrel); add('barrel_flat', 50, 22, flat); add('engine', 58, 52, engine); add('car', 128, 64, car); add('pipe', 68, 68, pipe); add('cube', 82, 80, cube);
for (const p of [0, 1, 2] as Pose[]) { add(`dog${p}`, 74, 60, dog(p)); add(`drum${p}`, 66, 78, drum(p)); add(`dozer${p}`, 126, 94, dozer(p)); add(`rubber${p}`, 66, 74, rubber(p)); add(`plusbot${p}`, 70, 84, plusbot(p)); add(`rat${p}`, 60, 44, rat(p)); }
add('tower', 80, 178, tower); add('truck_full', 164, 116, truck(true)); add('truck_empty', 164, 116, truck(false)); add('truck_hurt', 164, 116, truck(false, true));
add('press_shut', 210, 230, press(false)); add('press_open', 210, 230, press(true)); add('press_hurt', 210, 230, press(false, true));
add('crane', 140, 262, crane(false)); add('crane_hurt', 140, 262, crane(true)); add('hook', 90, 90, hook); add('beam', 680, 46, beam, 1.5);
add('coil_plus', 90, 160, coil(1)); add('coil_minus', 90, 160, coil(-1)); add('coil_dead', 90, 160, coil(0, true)); add('furnace_shut', 150, 184, furnace(false)); add('furnace_open', 150, 184, furnace(true));
add('plus', 64, 64, badge(1)); add('minus', 64, 64, badge(-1)); add('aura_plus', 160, 160, aura(1), 1); add('aura_minus', 160, 160, aura(-1), 1); add('aim', 96, 96, aim); add('dot_plus', 14, 14, dot('#ff8a6e')); add('dot_minus', 14, 14, dot('#8cc4ff')); add('dot_line', 12, 12, dot(PAL.cream)); add('shadow', 120, 26, shadow, 1); add('weight', 20, 20, weight);
for (let n = 1; n <= 12; n++) { add(`ring_plus${n}`, 60, 60, ring(1, n)); add(`ring_minus${n}`, 60, 60, ring(-1, n)); }
add('gate', 232, 210, gate); add('plate', 64, 34, plate); add('seat', 110, 84, seat); COATS.forEach((k, i) => add(`gun${i}`, 60, 108, gun(k)));
for (const m of ['calm', 'happy', 'sad', 'wide'] as Mood[]) add(`aman_${m}`, 110, 120, aman(m)); for (let i = 0; i < 6; i++) add(`zero${i}`, 74, 96, zero(i));
for (const i of [0, 1, 2]) add(`yard${i}`, 1280, 720, yard(i), 1.5);
add('dark', 64, 36, dark, 1); add('belt', 200, 26, belt); add('cable', 12, 200, cable, 1); add('claw', 80, 46, claw);
add('tin', 620, 170, tin('#c4553f')); add('tin_small', 420, 92, tin('#5d6f8c')); add('board', 1280, 720, board, 1.5); add('bench', 1280, 720, bench, 1); add('book', 1080, 560, book, 1.5); add('card', 620, 560, card, 1.5); add('bubble', 420, 96, bubble); add('strip', 420, 54, strip); add('strip_s', 170, 50, strip); add('strip_l', 980, 54, strip); add('slab', 470, 124, slab); add('hand', 84, 100, hand);
for (const [n, k] of [['main', PAL.plus], ['side', '#5d6f8c'], ['good', '#4f9468']]) { add(`btn_${n}`, 260, 76, button(k, false)); add(`btn_${n}_on`, 260, 76, button(k, true)); }
for (const s of ['open', 'shut', 'boss', 'next'] as const) add(`tag_${s}`, 150, 124, tag(s)); add('star', 40, 40, star(true)); add('star_off', 40, 40, star(false)); add('lock', 40, 44, lock); add('copper', 40, 40, copper);
add('round', 92, 92, round_('#5d6f8c')); add('round_red', 92, 92, round_(PAL.plus)); add('pause', 40, 40, pause); add('turn', 54, 54, turn); add('spade', 50, 50, spade); add('wire', 50, 50, wire);
for (const id of ['coil', 'load', 'hold', 'plates', 'again', 'earth', 'chain']) add(`part_${id}`, 90, 90, part(id));
export const PICTURES = P;

/** Paints what is not there yet. Pictures live until the game ends, so a second visit costs nothing. */
const done = new Set<string>();
export function ready(ctx: Ctx, names: string[]): void {
  const tool = paint(ctx);
  for (const name of names) {
    if (done.has(name) || FILES[name]) continue;
    done.add(name);
    const p = P[name], k = p.scale ?? 2, el = document.createElement('canvas');
    el.width = Math.round(p.w * k); el.height = Math.round(p.h * k);
    const c = el.getContext('2d', { willReadFrequently: true });
    c.scale(k, k); p.draw(c, p.w, p.h);
    tool.write(name, { width: el.width, height: el.height, data: c.getImageData(0, 0, el.width, el.height).data }, { width: p.w, height: p.h });
  }
}
/** Everything but the big page backgrounds, which each page asks for itself. */
export const SMALL = Object.keys(P).filter((n) => !/^(yard|board|bench|book|card)/.test(n));
