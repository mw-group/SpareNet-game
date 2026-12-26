// Whether he himself hides what the foe before him is about to do: on level ground, locked on, the foe straight ahead.
//   node foes/check/hidden.mjs [foe ...]
// For every blow, at three gaps between the two: how much of all that is drawn back for it cannot be seen for his back, in the last second
// before it is let loose. LOW=20: as if the eye looked down so many degrees more for every metre a foe is lower than 1.5.
import { pose, shows } from './walled.mjs';
const { Eye } = await import('../../camera.ts'), FOES = (await import('../../content/foes.ts')).default, LOW = Number(process.env.LOW ?? 0);
const ground = { ray: () => 1 }, list = process.argv.slice(2), sorts = list.length ? list : Object.keys(FOES).filter((k) => !FOES[k].boss && !FOES[k].mirrors);
for (const sort of sorts) {
  const s = FOES[sort], line = []; let bad = 0, all = 0;
  for (const mv of Object.values(s.moves)) {
    if (!mv.damage && !mv.grab || mv.reach <= 0) continue;
    const cell = [];
    for (const gap of [0.8, 1.6, 2.4]) {
      if (gap > mv.reach + Math.max(0, mv.step ?? 0) + 0.3) { cell.push(' -'); continue; }
      const h = { x: 0, y: 0, z: 0, face: 0, way: 'ground', vx: 0, vz: 0, vy: 0 }, f = { ...h, z: gap + 0.35 + s.radius, tall: s.tall, sort }, eye = new Eye(); eye.behind(h);
      for (let i = 0; i < 240; i++) eye.update(1 / 60, h, ground, f, { x: 0, y: 0 }, false);
      if (LOW && s.tall < 1.5) { eye.pitch += LOW * (1.5 - s.tall); eye.update(1e-6, h, ground, null, { x: 0, y: 0 }, false); }
      let n = 0, out = 0; for (let t = Math.max(0.05, mv.hit - 1); t < mv.hit; t += 0.1) { let p; try { p = pose(sort, 0, mv, t); } catch { break; } p[0].forEach((q, i) => { if (!p[1][i]) return; n++; if (shows(eye, h, ground, [-q[0], q[1], f.z - q[2]]) === 3) out++; }); }
      if (!n) { cell.push(' ?'); continue; } const v = Math.round(out / n * 100); all++; if (v > 66) bad++; cell.push(String(v).padStart(2));
    }
    line.push(`${mv.id} ${cell.join('/')}`);
  }
  console.log(`${sort.padEnd(13)} ${String(s.tall).padEnd(5)} hidden more than two thirds: ${bad} of ${all}   ${line.join('  ')}`);
}
