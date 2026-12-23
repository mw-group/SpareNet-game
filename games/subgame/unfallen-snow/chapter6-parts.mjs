#!/usr/bin/env node
// Second lot for chapter 6 and the epilogue: the first snow in walk.ts. Can be deleted afterwards.
//
//   node games/subgame/unfallen-snow/chapter6-parts.mjs [folder]        without a folder: its own
//
// Every old text must stand in its file exactly once, or nothing at all is written.
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
const dir = process.argv[2] ?? fileURLToPath(new URL('.', import.meta.url));

const EDITS = {
  'walk.ts': [
    [`    this.above = null;\n    this.signs.clear();\n`, `    this.above = null;\n    // No snow is carried into a house.\n    s.fx.clear();\n    this.signs.clear();\n`],
    // The very first flake is one that can be followed with the eyes, down to the ground.
    [`if (x.snow === 1) this.s.fx.burst(FX.air.snow, 40, 300, { layer: L.air }); }`, `if (x.snow === 1) void this.flake(); }`],
    [`  private play(name: string | null): void {\n`, `  private async flake(): Promise<void> {
    const { s } = this, a = this.back.add(s.ctx.world.spawn({ x: 0, y: 400, shape: { kind: 'circle', radius: 6, color: '#ffffff' }, layer: L.air + 1 })), end = this.place.floor[0] - 60;
    await s.run(6, (k) => { if (a.alive) { a.y = 372 + (end - 372) * k; a.x = -30 + Math.sin(k * 7) * 34; } });
    await s.run(1.2, (k) => { if (a.alive) a.alpha = 1 - k; });
    if (a.alive) a.kill();
  }

  private play(name: string | null): void {\n`],
    [`(this.snow === 2 ? 0.9 : 0.18)`, `(this.snow === 2 ? 0.45 : this.snow === 3 ? 0.07 : 0.18)`],
  ],
};

const out = {}, bad = [];
for (const [file, list] of Object.entries(EDITS)) {
  let t = readFileSync(join(dir, file), 'utf8');
  list.forEach(([a, b], i) => {
    if (t.includes(b)) return;
    const n = t.split(a).length - 1;
    if (n !== 1) bad.push(`${file}, part ${i + 1}: the old text stands there ${n} times: ${a.slice(0, 70)}`);
    else t = t.replace(a, () => b);
  });
  out[file] = t;
}
if (bad.length) { console.error(bad.join('\n') + '\nnothing written'); process.exit(1); }
for (const [file, t] of Object.entries(out)) writeFileSync(join(dir, file), t);
console.log(`${Object.keys(out).length} files done`);
