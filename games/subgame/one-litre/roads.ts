// The twelve roads, what is for sale, and the road without an end.
import type { Road, Wind, Zone } from './truck';

const z = (from: number, to: number, limit: number): Zone => ({ from, to, limit }), w = (from: number, to: number, v: number): Wind => ({ from, to, v });
export type Land = 'field' | 'dam' | 'town' | 'hill' | 'tea' | 'snow' | 'city';
export const ROADS: (Road & { land: Land; light: 'dawn' | 'day' | 'dusk' })[] = [
  { land: 'field', light: 'dawn', parts: [[700, 0], [700, 4], [800, -3.5], [900, 0], [600, 4], [900, -3], [600, 0]], limit: 70, zones: [z(2600, 5200, 60)], winds: [], time: 88, need: 520 },
  { land: 'dam', light: 'day', parts: [[2800, 0], [700, 5], [800, -4.5], [1600, 0]], limit: 70, zones: [z(4250, 4700, 50)], winds: [w(200, 2800, 6)], time: 108, need: 350 },
  { land: 'town', light: 'dawn', parts: [[1400, 0], [800, 5], [700, -5.5], [500, 0], [700, 4], [900, -3], [800, 0]], limit: 70, zones: [z(700, 1200, 30), z(2900, 3400, 30)], winds: [], time: 114, need: 385 },
  { land: 'hill', light: 'day', parts: [[600, 0], [700, 5], [600, -5], [400, 0], [700, 5], [600, -5], [1400, 0]], limit: 70, zones: [z(1850, 2350, 40), z(3550, 3950, 40)], winds: [], time: 96, need: 445 },
  { land: 'dam', light: 'dusk', parts: [[1800, 0], [800, 5], [800, -5], [1600, 0], [700, 5], [800, -5], [500, 0]], limit: 70, zones: [], winds: [w(100, 2600, -5), w(3400, 6500, 5)], time: 126, need: 400 },
  { land: 'hill', light: 'dawn', parts: [[500, 0], [600, 5], [500, -6], [600, 5], [600, -6], [700, 5], [500, -6], [700, 0]], limit: 70, zones: [z(500, 1100, 45), z(1100, 1600, 35), z(1600, 2200, 45), z(2200, 2800, 35), z(2800, 3500, 45), z(3500, 4000, 35)], winds: [], time: 96, need: 365 },
  { land: 'field', light: 'day', parts: [[700, 0], [800, 4], [900, -4], [700, 0], [700, 5], [800, -4.5], [1300, 0]], limit: 70, zones: [z(2100, 2600, 50), z(4300, 4800, 45)], winds: [], time: 108, need: 430, mass: 900 },
  { land: 'town', light: 'dusk', parts: [[1000, 0], [800, 5], [700, -6], [500, 0], [800, 5], [800, -5], [1100, 0]], limit: 70, zones: [z(500, 850, 30), z(2500, 2900, 30), z(4600, 5000, 30)], winds: [], time: 122, need: 395 },
  { land: 'snow', light: 'day', parts: [[700, 0], [800, 5], [900, -5], [700, 0], [800, 4], [900, -4], [900, 0]], limit: 60, zones: [z(2050, 2450, 40), z(4450, 4900, 40)], winds: [], time: 110, need: 460, roll: 1.35 },
  { land: 'city', light: 'dusk', parts: [[700, 0], [800, 6], [800, -6], [500, 0], [900, 5], [900, -5], [900, 0], [700, 3], [900, -3]], limit: 70, zones: [z(2100, 2500, 40), z(4300, 4700, 40), z(4900, 5250, 30)], winds: [w(0, 700, 3), w(4700, 6200, 3)], time: 136, need: 300 },
  { land: 'tea', light: 'dawn', parts: [[400, 0], [900, 6], [500, -6], [700, 6], [400, -3], [600, 5], [1600, -5.5], [700, 0]], limit: 70, zones: [z(3700, 5100, 45)], winds: [], time: 104, need: 445 },
  { land: 'tea', light: 'dusk', parts: [[500, 0], [1500, 5.5], [400, 0], [1800, -5.5], [600, 5], [700, -5], [1200, 0]], limit: 70, zones: [z(2500, 4200, 45), z(5000, 5500, 45)], winds: [], time: 122, need: 385 },
];
export const PRICES = { tyres: [250, 380, 560, 800], nose: [250, 380, 560, 800], body: [300, 480, 700] };
export type Part = keyof typeof PRICES;
export const LAMP = 300, LIFT = 40;
/** A road that nobody has driven yet: flat pieces, hills and signs without an end (twenty kilometres are more than anybody gets). */
export function endless(rnd: () => number = Math.random): Road & { land: Land; light: 'dawn' | 'day' | 'dusk' } {
  const parts: [number, number][] = [[600, 0]], zones: Zone[] = []; let x = 600;
  while (x < 20000) { const up = 3 + Math.round(rnd() * 6) / 2, down = 3 + Math.round(rnd() * 6) / 2, a = 500 + Math.round(rnd() * 5) * 100, b = Math.round((a * up) / down / 50) * 50, flat = Math.round(rnd() * 5) * 200; parts.push([a, up], [b, -down]); if (rnd() < 0.4) zones.push(z(x + a + b - 250, x + a + b + 200, [40, 45, 50][Math.floor(rnd() * 3)])); if (flat) parts.push([flat, 0]); x += a + b + flat; }
  return { parts, limit: 70, zones, winds: [], time: 0, need: 0, land: (['field', 'hill', 'tea', 'dam'] as Land[])[Math.floor(rnd() * 4)], light: (['dawn', 'day', 'dusk'] as const)[Math.floor(rnd() * 3)] };
}
