// `node check.mjs [evenings per night] [nights, as 1-8 or 9] [charms]`: five kinds of players walk whole nights by the rules of the game.
// good looks many darts ahead, usual two, clumsy only at the next one and overlooks things; near always puts the nearest one awake to sleep.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, at, next) => next(name.startsWith('./') && !/\.\w+$/.test(name) ? name + '.ts' : name, at) });
const { blow, copy, dice, over, sing, meets, twice, SLEEP, WEIGHT, lasts } = await import('./rules.ts'), { NIGHTS, clearing } = await import('./nights.ts'), { find, moves, worth, start, laid, fires } = await import('./solve.ts');
const CHARMS = ['herb', 'soft', 'long', 'strong', 'shoes', 'spare', 'song'], LIKE = { good: ['herb', 'long', 'song', 'soft', 'shoes', 'strong', 'spare'], usual: ['herb', 'long', 'song', 'soft', 'shoes', 'strong', 'spare'] };
const cache = new Map(), field = (n, i, seed) => { const k = n + '/' + i + '/' + seed; if (!cache.has(k)) cache.set(k, laid(clearing(n, i), seed * 131 + n * 17 + i, n >= 8)); return cache.get(k); };

function choose(kind, f, s, rnd) {
  if (kind === 'near') { const up = s.all.map((a, i) => [a, i]).filter(([a]) => !a.n).sort(([a], [b]) => a.y - b.y || Math.abs(a.x - s.me) - Math.abs(b.x - s.me)); for (const [, i] of up) { let best = null; for (const m of moves(f)) if (meets(f, s, m[0], m[1])[0] === i && !(s.all[i].kind === 'hog' && !m[1])) { const far = Math.abs(m[0] - s.me); if (!best || far < best[1]) best = [m, far]; } if (best) return best[0]; } return [s.me, 0]; }
  if (kind === 'good') { const w = find(f, s, Math.min(s.darts, 14), 60); if (w) return w[0]; }
  let best = -1e9, pick = [s.me, 0]; for (const m of moves(f)) { if (kind === 'clumsy' && rnd() < 0.25) continue; if (!meets(f, s, m[0], m[1]).length) continue; const t = copy(s); blow(f, t, m[0], m[1]); let v = worth(f, t); if (kind !== 'clumsy' && !t.done && t.darts > 0) { let deep = -1e9; for (const q of moves(f)) { if (!meets(f, t, q[0], q[1]).length) continue; const u = copy(t); blow(f, u, q[0], q[1]); deep = Math.max(deep, worth(f, u)); } v = deep + v * 0.2; } v += rnd() * (kind === 'clumsy' ? 2.5 : 0.3); if (v > best) { best = v; pick = m; } } return pick;
}
function evening(n, kind, seed, gifts, love) {
  const rnd = dice(seed * 7 + n), charms = [], offer = () => { const all = CHARMS.slice(), three = []; while (three.length < 3) three.push(all.splice(Math.floor(rnd() * all.length), 1)[0]); if (love && three.includes(love)) charms.push(love); else if (LIKE[kind]) charms.push(three.sort((a, b) => LIKE[kind].indexOf(a) - LIKE[kind].indexOf(b))[0]); else charms.push(three[0]); };
  for (let i = 0; i < gifts; i++) offer(); let cakes = 3, flute = true, woke = 0, darts = 0;
  for (let i = 0; i < NIGHTS[n % 8].length; i++) {
    for (;;) {
      const o = clearing(n, i), l = field(n, i, seed), { f, s } = start(o, l, charms, cakes);
      if (n >= 8) { if (kind === 'good') { let b = 99; for (const p of fires(o, l.all)) { f.fire = p; const w = find(f, s, 12, 12); if (w && w.length < b) { b = w.length; f.keep = p; } } f.fire = f.keep ?? l.fire; } else { const all = fires(o, l.all), c = (p) => l.all.filter((a) => Math.abs(a.x - p[0]) < 2 && Math.abs(a.y - p[1]) < 2).length; f.fire = kind === 'usual' ? all.sort((a, b) => c(b) - c(a))[0] : kind === 'near' ? all.sort((a, b) => a[1] - b[1])[0] : all[Math.floor(rnd() * all.length)]; } }
      while (!over(s)) { if (s.song && s.all.filter((a) => a.n).length >= Math.max(2, s.all.length - 2)) sing(s); const m = choose(kind, f, s, rnd); blow(f, s, m[0], m[1]); } darts += l.few + o.more - s.darts;
      if (over(s) === 'won') { cakes = s.cakes; woke += s.woke; break; } if (!flute) return { won: false, at: i }; flute = false; woke += 9;
    }
    offer();
  }
  return { won: true, clean: woke === 0, darts };
}

const N = +(process.argv[2] ?? 30), span = (process.argv[3] ?? '1-16').split('-').map(Number), A = span[0], Z = span[1] ?? A; let faults = 0; const pct = (v, n = N) => String(Math.round(v / n * 100)).padStart(4);
if (process.argv.includes('charms')) { for (let n = A - 1; n < Z; n++) console.log('night', n + 1, CHARMS.map((c) => { let w = 0; for (let g = 0; g < N; g++) if (evening(n, 'usual', g + 1, 0, c).won) w++; return c + pct(w); }).join('  ')); process.exit(0); }
console.log('night  good usual clumsy %   clumsy on average/most   nobody woke good usual %   only the nearest %   fewest darts   ms');
for (let n = A - 1; n < Z; n++) {
  const t0 = Date.now(); let few = 0, k = 0; for (let g = 1; g <= N; g++) for (let i = 0; i < NIGHTS[n % 8].length; i++) { const l = field(n, i, g); few += l.few; k++; } const ms = (Date.now() - t0) / k, r = {};
  for (const kind of ['good', 'usual', 'clumsy', 'near']) { const all = Array.from({ length: kind === 'good' ? Math.min(N, 30) : N }, (_, g) => evening(n, kind, g + 1, 0)); r[kind] = [pct(all.filter((v) => v.won).length, all.length), pct(all.filter((v) => v.clean).length, all.length), all]; }
  const tries = Array.from({ length: Math.min(N, 30) }, (_, g) => { for (let t = 0; ; t++) if (t > 25 || evening(n, 'clumsy', g * 40 + t + 1, Math.max(0, Math.min(3, t))).won) return t + 1; });
  console.log(String(n + 1).padStart(3), ' ', r.good[0], r.usual[0], r.clumsy[0], '     ', (tries.reduce((a, b) => a + b, 0) / tries.length).toFixed(1) + '/' + Math.max(...tries), '         ', r.good[1], r.usual[1], '       ', r.near[0], '        ', (few / k).toFixed(1), '  ', ms.toFixed(0));
  if (+r.good[0] < 90) { faults++; console.log('   FAULT: a good player should nearly always get home'); }
}
console.log(faults + ' faults'); process.exit(faults ? 1 : 0);
