// Prints length, sharpest bend, steepest slope and crossings of every track, and that roads never cut through each other:
//   node --experimental-strip-types see-tracks.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, ctx, next) => next(/^\.\/[a-z]+$/.test(name) ? name + '.ts' : name, ctx) });
const { ORDER, track } = await import('./tracks.ts');
for (const id of ORDER) {
  const t = track(id), m = t.marks, n = m.length, bends = m.map((q) => Math.abs(q.bend)), cross = [];
  let tight = 99;
  for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) {
    const far = Math.min(j - i, n - j + i) * 2; if (far < 44) continue;
    const d = Math.hypot(m[i].x - m[j].x, m[i].z - m[j].z), high = Math.abs(m[i].y - m[j].y);
    if (high < 4.2) tight = Math.min(tight, d - m[i].half - m[j].half - m[i].soft - m[j].soft); else if (d < 2.2) cross.push([i * 2, j * 2, high.toFixed(1)]);
  }
  console.log(id.padEnd(6), Math.round(t.length), 'm, tightest radius', (1 / Math.max(...bends)).toFixed(1), 'inside edge', Math.min(...m.map((q) => 1 / Math.max(Math.abs(q.bend), 1e-4) - q.half - q.soft)).toFixed(1), 'steepest', Math.max(...m.map((q) => Math.abs(q.rise))).toFixed(2), 'room to the next road', tight.toFixed(1), 'crossings', JSON.stringify(cross.slice(0, 3)), 'slowest', Math.min(...t.pace).toFixed(0));
}
