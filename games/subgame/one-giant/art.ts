// Every picture of the game: a small stage of clay. Nothing has an outline; a thing is a soft lump with light from the upper
// left, a dark hem below, and the ridges of a thumb. A file of the same name in assets/img takes the place of a picture: list
// it in FILES.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { blob, box, Brush, cloud, disc, down, flow, hash, line, mix, noise, path, poly, type Path } from './brush';

type Draw = (b: Brush) => void;
export interface Picture { w: number; h: number; k?: number; draw: Draw }
export const FILES: string[] = [];
export const PAL = { ink: '#4a3b33', cream: '#f3ead6', green: '#93a48c', giant: '#e2733c', wood: '#e4c17c', clay: '#b4513a', stone: '#8296aa', mine: '#efbd4a', theirs: '#5f8cae', table: '#a98764' };
const hex = (c: string): number[] => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
/** Ridges of a thumb: rings round a few places, only faintly seen. */
const thumb = (x: number, y: number, s: number): number => { const i = Math.floor(x / 74), j = Math.floor(y / 66), cx = (i + 0.2 + 0.6 * hash(i, j, s)) * 74, cy = (j + 0.2 + 0.6 * hash(i, j, s + 1)) * 66, d = Math.hypot((x - cx) * 1.25, y - cy), on = Math.max(0, 1 - d / 34) * (hash(i, j, s + 2) > 0.45 ? 1 : 0); return Math.sin(d * 1.25 + noise(x / 20, y / 20, s) * 2) * on; };
const clay = (b: Brush, p: Path, c: string, soft = 9, seed = 1, shadow = true): void => {
  const q = hex(c); if (shadow) b.shade(p, '#3a2c2450', soft * 0.7, soft * 0.25, soft * 0.45);
  b.fill(p, (x, y) => { const n = 1 + (cloud(x / 40, y / 40, seed, 2) - 0.5) * 0.14 + thumb(x, y, seed) * 0.035; return [Math.min(255, q[0] * n), Math.min(255, q[1] * n), Math.min(255, q[2] * n), 1]; });
  b.rim(p, `${mix(c, '#2c1c1c', 0.62).slice(0, 7)}90`, soft, -soft * 0.34, -soft * 0.5); b.rim(p, `${mix(c, '#fffbe8', 0.75).slice(0, 7)}a8`, soft * 0.62, soft * 0.26, soft * 0.36);
};
const dent = (b: Brush, p: Path, c = '#3a2a2450', soft = 3): void => { b.fill(p, c); b.rim(p, '#2a1a1a60', soft, 2, 2); };
const eye = (b: Brush, x: number, y: number, r: number): void => { b.fill(disc(x, y, r, r * 1.15), PAL.ink); b.fill(disc(x - r * 0.3, y - r * 0.4, r * 0.32), '#fff8ec'); };

// ───── the giant ─────
const GW = 250, GH = 330;
const giant = (mood: 'calm' | 'shut' | 'glad'): Draw => (b) => {
  const c = PAL.giant; for (const s of [-1, 1]) clay(b, blob(125 + s * 88, 150, 125 + s * 112, 200, 125 + s * 104, 252, 125 + s * 82, 262, 125 + s * 70, 210), mix(c, '#9a3a20', 0.12), 12, 3);
  clay(b, blob(125, 10, 172, 26, 192, 74, 206, 140, 222, 220, 200, 292, 125, 304, 50, 292, 28, 220, 44, 140, 58, 74, 78, 26), c, 20, 5);
  for (const s of [-1, 1]) clay(b, disc(125 + s * 62, 52, 14, 18, s * 20), mix(c, '#9a3a20', 0.1), 8, 6);
  b.fill(blob(125, 172, 168, 196, 170, 258, 125, 280, 80, 258, 82, 196), '#f0a066', 0.55); clay(b, disc(125, 104, 19, 15), mix(c, '#ffd0a0', 0.25), 9, 8);
  for (const s of [-1, 1]) { b.fill(disc(125 + s * 46, 116, 15, 10), '#f7a37c', 0.7); if (mood === 'calm') eye(b, 125 + s * 31, 82, 8.5); else b.stroke(path().move(125 + s * 31 - 11, 82).bend(125 + s * 31, mood === 'glad' ? 70 : 92, 125 + s * 31 + 11, 82), 5, PAL.ink); }
  b.stroke(mood === 'glad' ? path().move(103, 128).bend(125, 152, 147, 128) : path().move(110, 134).bend(125, 142, 140, 134), 5, PAL.ink);
  for (const [x, y] of [[104, 16], [122, 6], [142, 14]]) clay(b, disc(x, y + 4, 9, 11), '#8a4a2c', 6, 9);
};
const leg: Draw = (b) => clay(b, blob(30, 4, 52, 14, 54, 44, 64, 60, 52, 70, 14, 70, 8, 58, 10, 16), mix(PAL.giant, '#8a3218', 0.2), 10, 4);
const strap: Draw = (b) => { for (const s of [-1, 1]) b.stroke(flow([125 + s * 64, 4, 125 + s * 58, 60, 125 + s * 44, 128]), 11, '#7d5a40'); };

// ───── what is carried, and where it comes from ─────
const log = (b: Brush, x: number, y: number, l: number, r: number, seed = 2): void => { clay(b, box(x, y, l, r * 2, r), PAL.wood, 9, seed); clay(b, disc(x + l - r * 0.7, y + r, r * 0.8, r), '#f4dfae', 5, 4, false); b.stroke(disc(x + l - r * 0.7, y + r, r * 0.4, r * 0.5), 2.4, '#b98f4e'); };
const load = (m: string): Draw => (b) => { if (m === 'wood') { log(b, 14, 58, 190, 20); log(b, 34, 24, 180, 19, 6); } else if (m === 'clay') { clay(b, blob(110, 6, 160, 22, 190, 64, 176, 96, 110, 102, 44, 96, 30, 62, 62, 20), PAL.clay, 14, 3); dent(b, disc(92, 46, 13, 9), '#7a2c2060'); dent(b, disc(130, 62, 15, 10), '#7a2c2060'); } else { clay(b, blob(66, 14, 128, 4, 178, 30, 190, 76, 150, 104, 72, 104, 30, 80, 34, 38), PAL.stone, 13, 8); b.stroke(line(74, 26, 92, 54, 82, 84), 3, '#52647a', 0.6); b.stroke(line(140, 20, 132, 48), 3, '#52647a', 0.5); } };
const site = (m: string): Draw => (b) => {
  if (m === 'wood') { clay(b, blob(98, 120, 112, 120, 116, 206, 124, 222, 86, 222, 94, 206), '#a9784c', 8, 3); for (const [x, y, r] of [[106, 128, 60], [70, 96, 44], [142, 92, 46], [106, 56, 50]]) clay(b, disc(x, y, r, r * 0.82), mix('#7f9a5a', '#c9c26a', (y % 40) / 60), 14, x | 0); log(b, 128, 194, 72, 13, 5); }
  else if (m === 'clay') { clay(b, blob(14, 214, 40, 160, 82, 128, 116, 122, 158, 154, 200, 214, 106, 224), PAL.clay, 14, 4); dent(b, blob(82, 214, 86, 176, 112, 168, 132, 184, 136, 214), '#7a2c2070'); clay(b, disc(168, 206, 17, 13), '#c4634a', 7, 2); clay(b, disc(48, 210, 13, 10), '#c4634a', 6, 2); }
  else { clay(b, blob(20, 216, 26, 160, 66, 130, 96, 146, 104, 216), '#74879b', 13, 4); clay(b, blob(76, 218, 84, 138, 130, 106, 170, 128, 194, 176, 190, 218), PAL.stone, 14, 7); b.stroke(line(118, 122, 128, 160, 116, 196), 3.4, '#52647a', 0.6); clay(b, disc(64, 212, 17, 12), '#9aacbc', 6, 2); }
};
const icon = (m: string): Draw => (b) => b.at(0, 0, 0.27, 0, () => b.at(0, 50, 1, 0, () => load(m)(b)));
const spare = (m: string): Draw => (b) => { if (m === 'wood') { log(b, 4, 40, 70, 10); log(b, 10, 20, 64, 10, 4); } else if (m === 'clay') { clay(b, blob(26, 62, 28, 38, 40, 32, 52, 38, 54, 62), PAL.clay, 6); clay(b, disc(40, 22, 13), PAL.clay, 6); eye(b, 35, 21, 2.4); eye(b, 45, 21, 2.4); } else { clay(b, box(10, 34, 60, 28, 10), PAL.stone, 7); clay(b, box(4, 24, 72, 15, 7), '#9aacbc', 5); } };

// ───── rice ─────
const rice = (b: Brush, x: number, y: number, w: number, h: number): void => { const p = path().move(x - w, y).curve(x - w * 0.9, y - h * 1.4, x + w * 0.9, y - h * 1.4, x + w, y).close(); clay(b, p, '#fffaf0', 6, 2); for (let i = 0; i < 16; i++) { const a = hash(i, 3) * 2 - 1, q = hash(i, 4); b.stroke(line(x + a * w * 0.7, y - q * h * 0.75, x + a * w * 0.7 + 4, y - q * h * 0.75 - 1.5), 2.6, '#e2d6bd'); } };
const bowl = (c: string): Draw => (b) => { rice(b, 32, 28, 23, 19); clay(b, path().move(4, 26).curve(6, 52, 20, 58, 24, 60).line(40, 60).curve(44, 58, 58, 52, 60, 26).close(), c, 7, 3); b.stroke(line(7, 28, 57, 28), 4, mix(c, '#fffbe8', 0.6)); };
const nest = (c: string): Draw => (b) => { clay(b, path().move(2, 4).curve(4, 22, 12, 27, 15, 28).line(29, 28).curve(32, 27, 40, 22, 42, 4).close(), c, 5, 3); b.fill(disc(22, 5, 19, 3.4), '#fffaf0'); };
const pot = (c: string): Draw => (b) => { rice(b, 80, 44, 54, 34); clay(b, path().move(12, 42).curve(4, 100, 34, 128, 52, 130).line(108, 130).curve(126, 128, 156, 100, 148, 42).close(), '#5d4a42', 13, 6); clay(b, box(4, 34, 152, 18, 9), '#75604f', 7, 2); clay(b, box(26, 72, 108, 44, 14), c, 6, 4, false); };
const cloth: Draw = (b) => { const p = path().move(6, 16); for (let i = 0; i <= 8; i++) p.line(6 + i * 48.5, 10 + (i % 2) * 7); p.line(398, 78); for (let i = 8; i >= 0; i--) p.line(6 + i * 48.5, 84 + (i % 2) * 8); p.close(); clay(b, p, '#8fa7b8', 10, 5); for (let i = 0; i < 8; i++) { b.stroke(flow([30 + i * 48, 18, 26 + i * 48, 50, 32 + i * 48, 84]), 5, '#6d879a', 0.4); if (i % 2) b.fill(disc(54 + i * 47, 50, 7), '#e9efe9', 0.8); } };

// ───── people ─────
export interface Look { skin: string; hair: string; coat: string; top: 'cap' | 'bun' | 'bald' | 'scarf' | 'straw' | 'hood' | 'short' | 'band' | 'knot'; beard?: boolean; old?: boolean; twin?: boolean; round?: number }
const S1 = '#e9b48c', S2 = '#d99f78', S3 = '#c98a62';
export const PEOPLE: Record<string, Look> = {
  man: { skin: S1, hair: '#54382c', coat: PAL.mine, top: 'band' }, e1: { skin: S2, hair: '#e8e2d4', coat: '#7d8f6a', top: 'cap', beard: true, old: true, round: 1.1 }, e2: { skin: S1, hair: '#6a4630', coat: '#5f8cae', top: 'short', twin: true }, e3: { skin: S2, hair: '#5a2f28', coat: '#b4513a', top: 'scarf' }, e4: { skin: S3, hair: '#8c9094', coat: '#6e8092', top: 'short', beard: true, round: 1.2 },
  e5: { skin: S3, hair: '#d9d3c8', coat: '#4f7f8a', top: 'straw', old: true }, e6: { skin: S1, hair: '#40302c', coat: '#c98f4a', top: 'cap', round: 0.94 }, e7: { skin: S2, hair: '#3f4a52', coat: '#6fa0a4', top: 'knot' }, e8: { skin: S3, hair: '#5c4a34', coat: '#66794f', top: 'hood', beard: true }, e9: { skin: S1, hair: '#7a5a3c', coat: '#8a6a9a', top: 'bald', round: 1.12 },
  e10: { skin: S3, hair: '#2f2a2c', coat: '#7a5a48', top: 'hood', round: 1.2 }, e11: { skin: S1, hair: '#8a3c30', coat: '#3f6a62', top: 'bun' }, e12: { skin: S2, hair: '#eeeae0', coat: '#9a5a6a', top: 'bun', old: true },
};
const head = (b: Brush, x: number, y: number, r: number, l: Look): void => {
  const k = l.hair, back = (): void => clay(b, disc(x, y - r * 0.1, r * 1.12, r * 1.08), k, 8, 2);
  if (l.top === 'bun' || l.top === 'knot') { clay(b, disc(x, y - r * 1.22, r * 0.42), k, 6, 3); back(); } else if (l.top === 'hood') clay(b, blob(x, y - r * 1.4, x + r * 1.1, y - r * 0.6, x + r * 1.25, y + r * 0.7, x, y + r * 1.15, x - r * 1.25, y + r * 0.7, x - r * 1.1, y - r * 0.6), l.coat, 9, 3); else if (l.top !== 'bald') back();
  clay(b, disc(x, y + r * 0.08, r, r * 0.96), l.skin, 9, 4);
  if (l.top === 'cap') { clay(b, path().move(x - r * 1.04, y - r * 0.32).curve(x - r, y - r * 1.4, x + r, y - r * 1.4, x + r * 1.04, y - r * 0.32).close(), mix(l.coat, '#2a2020', 0.2), 7, 6); clay(b, box(x - r * 1.2, y - r * 0.46, r * 2.4, r * 0.24, r * 0.12), mix(l.coat, '#2a2020', 0.3), 4, 3); }
  if (l.top === 'scarf') { clay(b, path().move(x - r * 1.08, y - r * 0.2).curve(x - r, y - r * 1.4, x + r, y - r * 1.4, x + r * 1.08, y - r * 0.2).bend(x, y - r * 0.66, x - r * 1.08, y - r * 0.2).close(), '#f0dcae', 7, 6); clay(b, disc(x + r * 1.06, y - r * 0.1, r * 0.2), '#f0dcae', 4); }
  if (l.top === 'straw') { clay(b, disc(x, y - r * 0.5, r * 1.62, r * 0.34), '#dcbd72', 7, 6); clay(b, path().move(x - r * 0.84, y - r * 0.54).curve(x - r * 0.6, y - r * 1.5, x + r * 0.6, y - r * 1.5, x + r * 0.84, y - r * 0.54).close(), '#e6ca84', 6, 3); }
  if (['short', 'band', 'bun', 'knot'].includes(l.top)) clay(b, path().move(x - r, y - r * 0.08).curve(x - r * 1.05, y - r * 1.2, x + r * 1.05, y - r * 1.2, x + r, y - r * 0.08).bend(x + r * 0.2, y - r * 0.74, x - r, y - r * 0.08).close(), k, 6, 5, false);
  if (l.top === 'band') { b.stroke(path().move(x - r * 1.02, y - r * 0.3).bend(x, y - r * 0.98, x + r * 1.02, y - r * 0.3), r * 0.2, '#d8543c'); clay(b, disc(x + r * 1.12, y - r * 0.24, r * 0.18), '#d8543c', 4); }
  for (const s of [-1, 1]) { eye(b, x + s * r * 0.36, y + r * 0.1, r * 0.11); b.fill(disc(x + s * r * 0.6, y + r * 0.36, r * 0.18, r * 0.12), '#e8866a', 0.5); if (l.old) b.stroke(path().move(x + s * r * 0.18, y - r * 0.18).bend(x + s * r * 0.4, y - r * 0.3, x + s * r * 0.58, y - r * 0.12), r * 0.1, k === '#54382c' ? k : '#efe9dc'); }
  clay(b, disc(x, y + r * 0.28, r * 0.13, r * 0.1), mix(l.skin, '#b05a3a', 0.25), 3, 1, false);
  if (l.beard) clay(b, blob(x - r * 0.62, y + r * 0.46, x, y + r * 0.4, x + r * 0.62, y + r * 0.46, x + r * 0.4, y + r * 1.1, x, y + r * 1.3, x - r * 0.4, y + r * 1.1), k, 7, 8); else b.stroke(path().move(x - r * 0.24, y + r * 0.56).bend(x, y + r * 0.74, x + r * 0.24, y + r * 0.56), r * 0.09, PAL.ink);
};
const person = (l: Look): Draw => (b) => { const one = (x: number, k: number): void => { const w = 42 * (l.round ?? 1) * k; clay(b, path().move(x - w, 166).curve(x - w * 1.05, 118, x - w * 0.5, 96, x, 96).curve(x + w * 0.5, 96, x + w * 1.05, 118, x + w, 166).close(), l.coat, 11, 3); clay(b, disc(x - w * 0.62, 142, 10 * k, 12 * k), l.skin, 5); clay(b, disc(x + w * 0.62, 142, 10 * k, 12 * k), l.skin, 5); head(b, x, 62 + (1 - k) * 34, 34 * k, l); }; if (l.twin) { one(38, 0.8); one(102, 0.8); } else one(70, 1); };

// ───── the twelve works ─────
const W = PAL.wood, C = PAL.clay, S = PAL.stone;
const post = (b: Brush, x: number, y: number, w: number, h: number, c: string, r = 6, s = 1): void => clay(b, box(x, y, w, h, r), c, 7, s);
const WORK: Draw[] = [
  (b) => { b.fill(blob(20, 176, 90, 150, 170, 150, 190, 180, 90, 192), '#6fa0a4'); post(b, 8, 130, 184, 22, W, 9); post(b, 30, 148, 16, 34, '#c79f5c'); post(b, 152, 148, 16, 34, '#c79f5c'); post(b, 24, 92, 10, 42, W); post(b, 164, 92, 10, 42, W); b.stroke(flow([29, 98, 100, 112, 169, 98]), 5, '#8a6a48'); },
  (b) => { for (const x of [28, 158]) post(b, x, 74, 15, 110, '#c79f5c'); clay(b, poly(4, 82, 100, 22, 196, 82, 188, 96, 12, 96), '#d6b06a', 10, 4); post(b, 46, 146, 108, 16, W, 8); post(b, 56, 158, 13, 26, '#c79f5c'); post(b, 132, 158, 13, 26, '#c79f5c'); },
  (b) => { clay(b, path().move(20, 186).curve(14, 60, 186, 60, 180, 186).close(), C, 14, 4); dent(b, path().move(70, 186).line(70, 150).curve(72, 122, 128, 122, 130, 150).line(130, 186).close(), '#4a1c1cc0'); b.fill(blob(82, 186, 88, 160, 100, 148, 112, 162, 118, 186), '#f3a94a'); post(b, 124, 34, 26, 54, '#c4634a', 8); post(b, 16, 100, 60, 13, W, 6); },
  (b) => { clay(b, box(36, 122, 128, 64, 22), S, 12, 5); for (let i = 0; i < 6; i++) dent(b, box(46 + (i % 3) * 38, 136 + Math.floor(i / 3) * 24, 30, 16, 7), '#52647a50'); post(b, 40, 44, 11, 84, W); post(b, 150, 44, 11, 84, W); clay(b, poly(18, 56, 100, 12, 182, 56, 172, 68, 28, 68), '#c79f5c', 8); b.stroke(line(100, 64, 100, 112), 3.4, '#6a5040'); clay(b, box(86, 98, 28, 26, 8), W, 6); },
  (b) => { for (const [x, k] of [[60, 1], [140, 0.92]]) { clay(b, blob(x - 24 * k, 92, x + 24 * k, 92, x + 46 * k, 130, x + 26 * k, 184, x - 26 * k, 184, x - 46 * k, 130), C, 13, x); clay(b, box(x - 30 * k, 78, 60 * k, 17, 8), '#c4634a', 6); b.stroke(flow([x - 36 * k, 124, x, 134, x + 36 * k, 124]), 5, '#7a2c20', 0.6); } },
  (b) => { b.fill(blob(6, 182, 100, 160, 194, 182, 100, 196), '#6fa0a4'); clay(b, path().move(4, 128).curve(50, 84, 150, 84, 196, 128).line(196, 150).curve(150, 110, 50, 110, 4, 150).close(), W, 10, 3); for (const x of [30, 84, 148]) post(b, x, 108, 13, 74, '#c79f5c'); b.stroke(flow([12, 92, 100, 48, 188, 92]), 8, '#8a6a48'); for (const x of [28, 100, 170]) post(b, x - 5, x === 100 ? 48 : 78, 10, 44, W); clay(b, disc(100, 40, 12), C, 6); },
  (b) => { clay(b, poly(0, 186, 0, 128, 60, 108, 140, 130, 200, 108, 200, 186), S, 12, 4); b.fill(flow([4, 140, 60, 122, 140, 144, 196, 124, 196, 156, 140, 172, 60, 150, 4, 168], true), '#6fa8b0'); b.stroke(flow([20, 146, 60, 134, 110, 146]), 4, '#cfe4e2', 0.8); post(b, 86, 60, 12, 84, W); post(b, 128, 60, 12, 84, W); post(b, 80, 58, 66, 13, '#c79f5c'); clay(b, box(96, 92, 34, 40, 5), C, 7); },
  (b) => { clay(b, poly(66, 186, 78, 74, 122, 74, 134, 186), S, 11, 4); clay(b, poly(68, 80, 100, 42, 132, 80), C, 8); dent(b, box(88, 150, 24, 36, 10), '#3a2a2490'); for (let i = 0; i < 4; i++) b.at(100, 84, 1, 22 + i * 90, () => { post(b, -4, -74, 8, 74, '#8a6a48', 3); clay(b, box(3, -72, 24, 52, 5), '#f0e2c0', 5); }); clay(b, disc(100, 84, 9), W, 5); },
  (b) => { clay(b, poly(58, 188, 64, 96, 136, 96, 142, 188), S, 11, 4); for (const x of [62, 126]) post(b, x, 50, 12, 52, W); clay(b, poly(44, 56, 100, 8, 156, 56, 148, 66, 52, 66), C, 9, 3); clay(b, path().move(84, 92).curve(86, 62, 114, 62, 116, 92).close(), '#e2b04a', 7); clay(b, disc(100, 94, 6), '#b98330', 4); dent(b, box(86, 140, 28, 48, 13), '#3a2a2490'); },
  (b) => { clay(b, blob(20, 186, 26, 110, 70, 84, 136, 84, 176, 112, 182, 186), S, 13, 6); for (const [x, y] of [[44, 120], [90, 104], [140, 122], [40, 156], [156, 158]]) dent(b, disc(x, y, 17, 10), '#52647a50'); clay(b, blob(18, 98, 60, 56, 140, 54, 186, 98, 100, 106), C, 11, 3); dent(b, box(82, 134, 38, 52, 17), '#3a2a24a0'); clay(b, box(136, 34, 20, 36, 7), S, 6); },
  (b) => { for (const x of [30, 92, 154]) post(b, x, 154, 16, 32, S); clay(b, box(16, 84, 168, 74, 12), W, 11, 3); for (let i = 0; i < 5; i++) b.stroke(line(30, 98 + i * 13, 170, 98 + i * 13), 3, '#b98f4e', 0.6); clay(b, poly(2, 92, 40, 34, 160, 34, 198, 92, 190, 102, 10, 102), C, 11, 5); clay(b, box(80, 108, 40, 50, 6), '#a9784c', 6); clay(b, disc(150, 178, 18, 13), '#f0e2c0', 7); clay(b, disc(174, 180, 14, 11), '#f0e2c0', 6); },
  (b) => { clay(b, box(14, 78, 44, 110, 8), S, 11, 4); clay(b, box(142, 78, 44, 110, 8), S, 11, 6); clay(b, poly(-2, 82, 100, 22, 202, 82, 190, 98, 10, 98), C, 12, 5); post(b, 54, 98, 92, 18, W, 7); clay(b, disc(100, 62, 17), '#e2b04a', 8); for (const s of [-1, 1]) { b.stroke(line(100 + s * 32, 116, 100 + s * 32, 126), 3, '#6a5040'); if (s) clay(b, disc(100 + s * 32, 138, 11, 14), '#d8543c', 6); } b.fill(disc(100, 190, 60, 8), '#d9c9a6'); },
];

// ───── the stage ─────
const valley: Draw = (b) => {
  b.fill(box(0, 0, 1680, 560), down(0, 560, '#c9d3c4', '#e9e6d2', '#f3e9d2')); const hill = (y: number, a: number, seed: number, c: string): void => { const xy: number[] = []; for (let x = -40; x <= 1680 + 40; x += 84) xy.push(x, y - a * noise(x / 230, seed, seed) + (Math.abs(x - 1680 / 2) < 460 ? 0 : -a * 0.3)); const p = flow(xy); p.parts[0].push([1680 + 130, y], [1680 + 130, 990], [-60, 990]); clay(b, p.close(), c, 16, seed); };
  for (const [x, y, r] of [[330, 170, 60], [400, 186, 44], [1240, 130, 64], [1318, 146, 46], [860, 96, 36]]) clay(b, disc(x, y, r * 1.5, r * 0.55), '#f6f2e4', 12, 3);
  hill(430, 150, 3, '#b3c0ac'); hill(500, 130, 9, '#9fb096'); hill(560, 90, 5, '#8c9f82');
  for (const [s, wall, lamp] of [[-1, '#e6d3ae', PAL.mine], [1, '#d5d8cf', PAL.theirs]] as [number, string, string][]) for (let i = 0; i < 4; i++) { const x = 840 + s * (560 + i * 86 - (i % 2) * 20), y = 436 - (i % 2) * 50; clay(b, box(x - 34, y - 46, 68, 56, 6), wall, 8, i); clay(b, poly(x - 44, y - 42, x, y - 84, x + 44, y - 42), s < 0 ? '#b8765a' : '#6f7f8c', 8, i + 3); b.shade(box(x - 11, y - 28, 22, 22, 4), `${lamp}90`, 6); b.fill(box(x - 11, y - 28, 22, 22, 4), lamp); }
  const g = flow([-40, 548, 200, 536, 500, 552, 840, 544, 1180, 552, 1480, 536, 1720, 548]); g.parts[0].push([1740, 980], [-40, 980]); clay(b, g.close(), '#a9ad83', 14, 7); for (let i = 0; i < 90; i++) { const x = hash(i, 1) * 1680, y = 566 + hash(i, 2) * 90; b.stroke(path().move(x, y).bend(x + 3, y - 6, x + 7, y - 9), 2.6, i % 3 ? '#8d9468' : '#c3c08e', 0.7); }
  b.fill(flow([180, 596, 500, 588, 840, 594, 1180, 588, 1500, 596, 1500, 640, 1180, 632, 840, 638, 500, 632, 180, 640], true), '#d3c49a', 0.75);
};
const table: Draw = (b) => { const p = flow([-30, 22, 300, 14, 840, 20, 1400, 13, 1710, 22]); p.parts[0].push([1720, 360], [-40, 360]); clay(b, p.close(), PAL.table, 14, 6); for (const y of [92, 196]) b.stroke(flow([0, y, 420, y + 5, 900, y - 2, 1680, y + 3]), 4, '#7d6046', 0.45); for (let i = 0; i < 26; i++) { const x = hash(i, 8) * 1680, y = 40 + hash(i, 9) * 260; b.stroke(path().move(x, y).bend(x + 40, y + 4, x + 90 + hash(i, 5) * 60, y), 2.4, '#8a6b4e', 0.45); } };
const snowy: Draw = (b) => { for (let i = 0; i < 26; i++) { const x = 20 + i * 66 + hash(i, 1) * 24, y = 34 + hash(i, 2) * 74; b.fill(disc(x, y, 60 + hash(i, 3) * 34, 9 + hash(i, 4) * 8), '#fffdf6', 0.92); b.shade(disc(x, y + 6, 58, 7), '#8f9cae38', 5); } };
const road: Draw = (b) => { b.fill(box(0, 0, b.w, b.h), down(0, b.h, '#d9dcc6', '#c4c9a6', '#aeb48c')); for (let i = 0; i < 11; i++) clay(b, blob(...[0, 1, 2, 3, 4, 5].flatMap((k) => { const a = (k / 6) * 6.283, r = 120 + hash(i, k) * 70, cx = hash(i, 21) * 1680, cy = 60 + hash(i, 22) * 860; return [cx + Math.cos(a) * r * 1.5, cy + Math.sin(a) * r * 0.45]; })), mix('#b9c096', '#d8d3ac', hash(i, 9)), 16, i, false); const w = flow([-60, 420, 300, 410, 700, 424, 1100, 408, 1430, 440, 1520, 560, 1400, 660, 1000, 672, 600, 656, 300, 668, 100, 700, -60, 780]); b.stroke(w, 74, '#a08a60', 0.45); b.stroke(w, 64, '#dcc99a'); b.stroke(w, 40, '#e8d9b0', 0.7); for (let i = 0; i < 60; i++) { const t = w.parts[0][Math.floor(hash(i, 4) * w.parts[0].length)]; b.fill(disc(t[0] + hash(i, 5) * 40 - 20, t[1] + hash(i, 6) * 40 - 20, 5, 3.4), '#bfa877', 0.7); } };
const curtain: Draw = (b) => { b.fill(box(0, 0, b.w, b.h), (x, y) => { const f = Math.sin(x / 38 + noise(x / 90, 1, 2) * 2), n = 0.86 + f * 0.13 + thumb(x, y, 3) * 0.02; const q = hex('#8c4a3c'); return [q[0] * n, q[1] * n, q[2] * n, 1]; }); b.stroke(line(0, 900, 1680, 900), 16, '#d9ac54'); };
const glow: Draw = (b) => b.fill(disc(75, 26, 74, 25), { at: [75, 26], r: 74, stops: [[0, '#fff3c0f0'], [0.55, '#ffe08ac0'], [1, '#ffe08a00']] });
const hand: Draw = (b) => { const p = blob(28, 16, 38, 10, 46, 18, 46, 48, 66, 52, 78, 62, 74, 88, 58, 100, 38, 96, 14, 68, 20, 60, 30, 66); clay(b, p, '#fff4e2', 9, 2); b.stroke(line(48, 56, 48, 68), 3, '#c9b59a'); b.stroke(line(60, 60, 60, 70), 3, '#c9b59a'); };
const mark = (n: string): Draw => (b) => { const c = PAL.ink; if (n === 'pause') { b.fill(box(11, 8, 7, 26, 3), c); b.fill(box(24, 8, 7, 26, 3), c); } else if (n === 'book') { clay(b, box(5, 6, 32, 31, 4), '#b4513a', 4); b.fill(box(11, 10, 22, 22, 2), '#fff6e2'); b.stroke(line(15, 17, 29, 17), 2.6, c); b.stroke(line(15, 24, 25, 24), 2.6, c); } else if (n === 'seal') { clay(b, disc(21, 21, 18), '#c8442e', 5); b.stroke(path().move(11, 20).curve(12, 32, 30, 32, 31, 20).close(), 3.4, '#fff1dc'); b.fill(disc(21, 17, 8, 4), '#fff1dc'); } else if (n === 'grain') { for (const [x, y, a] of [[14, 22, -20], [27, 18, 25], [21, 30, 0]]) clay(b, disc(x, y, 5.5, 9.5, a), '#e6b64c', 4); } else if (n === 'up') { b.fill(poly(21, 5, 37, 25, 27, 25, 27, 37, 15, 37, 15, 25, 5, 25), '#c8442e'); } else if (n === 'downward') { b.fill(poly(21, 37, 37, 17, 27, 17, 27, 5, 15, 5, 15, 17, 5, 17), '#4a7a98'); } else if (n === 'flake') { for (let i = 0; i < 3; i++) b.at(21, 21, 1, i * 60, () => b.stroke(line(-16, 0, 16, 0), 4.4, '#ffffff')); } };
const cap = (n: string): string => n;
export const ART: Record<string, Picture> = {
  valley: { w: 1680, h: 960, k: 0.8, draw: valley }, table: { w: 1680, h: 330, k: 0.8, draw: table }, snow: { w: 1680, h: 130, k: 1, draw: snowy }, road: { w: 1680, h: 960, k: 0.8, draw: road }, curtain: { w: 1680, h: 960, k: 0.5, draw: curtain },
  giant: { w: GW, h: GH, draw: giant('calm') }, 'giant-shut': { w: GW, h: GH, draw: giant('shut') }, 'giant-glad': { w: GW, h: GH, draw: giant('glad') }, leg: { w: 68, h: 76, draw: leg }, strap: { w: 250, h: 132, draw: strap },
  ...Object.fromEntries(['wood', 'clay', 'stone'].flatMap((m) => [[`load-${m}`, { w: 220, h: 110, draw: load(m) }], [`site-${m}`, { w: 214, h: 230, k: 1.6, draw: site(m) }], [`icon-${m}`, { w: 60, h: 60, draw: icon(m) }], [`spare-${m}`, { w: 80, h: 66, draw: spare(m) }]])),
  bowl0: { w: 64, h: 64, draw: bowl(PAL.mine) }, bowl1: { w: 64, h: 64, draw: bowl(PAL.theirs) }, nest0: { w: 44, h: 32, draw: nest(PAL.mine) }, nest1: { w: 44, h: 32, draw: nest(PAL.theirs) }, pot0: { w: 160, h: 136, draw: pot(PAL.mine) }, pot1: { w: 160, h: 136, draw: pot(PAL.theirs) }, cloth: { w: 404, h: 96, draw: cloth },
  ...Object.fromEntries(Object.entries(PEOPLE).map(([n, l]) => [n, { w: 140, h: 172, draw: person(l) }])), ...Object.fromEntries(WORK.map((d, i) => [`work${i + 1}`, { w: 200, h: 200, draw: d }])),
  glow: { w: 150, h: 52, draw: glow }, hand: { w: 90, h: 108, draw: hand }, ...Object.fromEntries(['pause', 'book', 'seal', 'grain', 'up', 'downward', 'flake'].map((n) => [cap(n), { w: 42, h: 42, draw: mark(n) }])),
};
const ready = new Set<string>();
/** Paints the named pictures that are not there yet. */
export function prepare(ctx: Ctx, names: string[]): void { for (const n of names) if (!ready.has(n) && !FILES.includes(n)) { const p = ART[n], b = new Brush(p.w, p.h, p.k ?? 2); p.draw(b); paint(ctx).write(n, b.done(), { width: p.w, height: p.h }); ready.add(n); } }
/** The picture for the list of games: no words in it. */
export const COVER: Picture = { w: 640, h: 640, k: 2, draw: (b) => { const part = (n: string, x: number, y: number, k = 1): void => { b.at(x, y, k, 0, () => ART[n].draw(b)); }; b.at(-520, -20, 1, 0, () => valley(b)); b.at(0, 0, 1, 0, () => b.fill(box(0, 0, 640, 640), down(0, 640, '#fff6dc00', '#fff6dc00', '#c98f5a30'))); part('site-wood', -30, 270, 1.05); part('site-stone', 450, 280, 1); part('load-wood', 176, 66, 1.32); part('leg', 208, 470, 1.4); part('leg', 330, 470, 1.4); part('giant', 146, 98, 1.4); part('strap', 146, 104, 1.4); b.at(-520, 540, 1, 0, () => table(b)); part('man', 8, 410, 1.12); part('e1', 474, 410, 1.12); b.at(-520, 566, 1, 0, () => table(b)); for (let i = 0; i < 3; i++) { part('bowl0', 40 + i * 74, 548, 1.2); part('bowl1', 530 - i * 74, 548, 1.2); } } };
