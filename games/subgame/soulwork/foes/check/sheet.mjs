// Draws the moves of the block figures as strips of pictures: node foes/check/sheet.mjs out-folder. One SVG per foe.
import { registerHooks } from 'node:module';
import { writeFileSync } from 'node:fs';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, from) });
const { BOXES, putAt } = await import('../boxes.ts');
const GREY = (await import('../../content/foes.ts')).default;
const D = Math.PI / 180, LOOK = { skin: [176, 160, 140], cloth: [104, 98, 104], lead: [66, 74, 88], stone: [140, 140, 136], iron: [186, 120, 70], face: [226, 210, 180] };
const mul = (a, b) => [0, 1, 2].map((i) => [0, 1, 2].map((j) => a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j]));
const app = (a, v) => a.map((q) => q[0] * v[0] + q[1] * v[1] + q[2] * v[2]);
const add = (a, b) => a.map((x, i) => x + b[i]);
export const rot = ([x, y, z]) => { const [a, b, c] = [x * D, y * D, z * D]; // z after y after x, as the engine turns a node
  const X = [[1, 0, 0], [0, Math.cos(a), -Math.sin(a)], [0, Math.sin(a), Math.cos(a)]], Y = [[Math.cos(b), 0, Math.sin(b)], [0, 1, 0], [-Math.sin(b), 0, Math.cos(b)]], Z = [[Math.cos(c), -Math.sin(c), 0], [Math.sin(c), Math.cos(c), 0], [0, 0, 1]];
  return mul(Y, mul(X, Z)); };
function faces(f, pose, t, lift) {
  const put = putAt(f, pose, t), world = {}, out = [];
  for (const p of f.parts) {
    const u = p.on ? world[p.on] : { r: rot([0, 0, 0]), o: [0, lift, 0] }, q = put[p.id];
    const o = add(u.o, app(u.r, add(p.at, q.m))), R = mul(u.r, rot(q.r)); world[p.id] = { r: R, o };
    if (!p.size || q.s[0] < 0.01) continue;
    const c = (p.mid ?? [0, 0, 0]).map((v, i) => v * q.s[i]), h = p.size.map((v, i) => v / 2 * q.s[i]);
    for (let ax = 0; ax < 3; ax++) for (const s of [-1, 1]) {
      const n = [0, 0, 0]; n[ax] = s; const [b, d] = [(ax + 1) % 3, (ax + 2) % 3];
      const pts = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, j]) => { const v = [...c]; v[ax] += s * h[ax]; v[b] += i * h[b]; v[d] += j * h[d]; return add(o, app(R, v)); });
      out.push({ pts, n: app(R, n), look: p.look });
    }
  }
  for (const q of f.ropes ?? []) { const a = add(world[q.from].o, app(world[q.from].r, q.a)), b = add(world[q.to].o, app(world[q.to].r, q.b)); out.push({ rope: [a, b] }); }
  return out;
}
const out = process.argv[2], only = process.argv[3];
for (const [id, f] of Object.entries(BOXES)) {
  if (only && id !== only) continue;
  const s = GREY[id], big = !!s.big, U = big ? 30 : 62, W = big ? 230 : 210, HH = big ? 260 : 240, rows = [], yaw = 38 * D, tip = 14 * D;
  let y = 0;
  for (const pose of Object.keys(f.poses)) {
    const mv = s.moves[pose], end = mv ? mv.free : f.loops[pose] ?? f.poses[pose].at(-1).t;
    const times = mv ? [0, mv.hit * 0.4, mv.lock, mv.hit - 0.03, mv.hit, (mv.hit + mv.miss) / 2, mv.miss, (mv.miss + mv.free) / 2] : [0, 0.25, 0.5, 0.75].map((q) => q * end);
    const light = id === 'swallower' && /float|swoop|drop|slap|billow|dead|open2/.test(pose), lift = big ? (light ? 1.1 : 0) : s.phases[0].lift;
    times.forEach((t, i) => {
      const cx = 90 + i * W + W / 2, gy = y + HH - 34;
      const eye = (p) => { const x = p[0] * Math.cos(yaw) - p[2] * Math.sin(yaw), z = p[0] * Math.sin(yaw) + p[2] * Math.cos(yaw); return [cx - x * U, gy - (p[1] * Math.cos(tip) - z * Math.sin(tip)) * U, z * Math.cos(tip) + p[1] * Math.sin(tip)]; };
      rows.push(`<ellipse cx="${cx}" cy="${gy}" rx="${s.radius * U}" ry="${s.radius * U * 0.25}" fill="#2c2f33"/>`);
      const all = faces(f, pose, t, lift); for (const q of all) if (q.rope) { const [a, b] = q.rope.map(eye); rows.push(`<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" stroke="#c9b48a" stroke-width="3"/>`); }
      const list = all.filter((q) => !q.rope).map((q) => { const p = q.pts.map(eye), e = eye(q.n), o = eye([0, 0, 0]); return { p, look: q.look, front: e[2] - o[2] > 0, z: p.reduce((n, v) => n + v[2], 0) / 4, l: 0.55 + 0.3 * q.n[1] + 0.2 * (e[2] - o[2]) }; }).filter((q) => q.front).sort((a, b) => a.z - b.z);
      for (const q of list) rows.push(`<polygon points="${q.p.map((v) => v[0].toFixed(1) + ',' + v[1].toFixed(1)).join(' ')}" fill="rgb(${LOOK[q.look].map((v) => Math.round(v * Math.min(1.1, q.l))).join()})" stroke="#1b1d20" stroke-width="0.7"/>`);
      const bite = mv && t >= mv.hit && t < mv.miss + 0.001 && mv.damage;
      rows.push(`<text x="${cx}" y="${y + HH - 8}" fill="${bite ? '#ff9a5a' : '#9aa0a6'}" font-size="13" text-anchor="middle">${t.toFixed(2)}${bite ? ' hit' : ''}</text>`);
    });
    rows.push(`<text x="8" y="${y + 24}" fill="#fff" font-size="16">${pose}</text>`); y += HH;
  }
  const w = 90 + 8 * W;
  writeFileSync(`${out}/${id}.svg`, `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${y}" font-family="sans-serif"><rect width="${w}" height="${y}" fill="#4a4e54"/>${rows.join('')}</svg>`);
  console.log(id, w, y);
}
