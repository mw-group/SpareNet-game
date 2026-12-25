// node check-mast.mjs: the flight table of the prompt, a proof that every wreck and every night can be hit with the loads one has, and three kinds of people who play it through.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, n) => n(s.startsWith('./') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const R = await import('./rules.ts'); let bad = 0; const no = (v) => { bad++; console.log('!!', v); };
const still = { force: 0, from: 0, twist: 0, turns: false, lull: false, seed: 0 }, at = (path, far) => { for (let i = 1; i < path.length; i++) if (path[i].z >= far) { const a = path[i - 1], b = path[i], k = (far - a.z) / (b.z - a.z); return { x: a.x + (b.x - a.x) * k, y: a.y + (b.y - a.y) * k, t: (i - 1 + k) * 0.05 }; } return null; };
/** The angles of the flat flight that passes 12 m above the deck at x. */
const aim = (load, far, q = still, t0 = 0, x = 0) => {
  let side = 0, up = 8; for (let r = 0; r < 3; r++) { let lo = -6, hi = 30; for (let i = 0; i < 9; i++) { const m = (lo + hi) / 2, p = at(R.flight(m, side, load, t0, q, far), far); if (!p || p.y < 16) lo = m; else hi = m; } up = (lo + hi) / 2; const p = at(R.flight(up, side, load, t0, q, far), far); if (!p || Math.abs(p.y - 16) > 4) return null; side -= (Math.atan((p.x - x) / far) * 180) / Math.PI; if (Math.abs(p.x - x) < 0.5) break; }
  return { up, side };
};
for (const load of [0, 1, 2]) { const row = []; for (const far of [130, 180, 240, 300]) { const a = aim(load, far); if (!a) { row.push('-'); continue; } const p = at(R.flight(a.up, 0, load, 0, still, far), far), w = at(R.flight(a.up, 0, load, 0, { ...still, force: 5 }, far), far); row.push(`${far} m: ${a.up.toFixed(1)} deg ${p.t.toFixed(1)} s ${w ? w.x.toFixed(1) : '?'} m`); } console.log('load', load, row.join('  |  ')); }

const loadsAt = (i) => (i >= 10 ? [0, 1, 2] : i >= 1 ? [0, 1] : [0]);
R.WRECKS.forEach((w, i) => { let ok = 0; for (let s = 0; s < 12; s++) { const q = R.weather(w, s * 17 + i), ms = R.marks(w, s * 17 + i); let hit = false; for (const l of loadsAt(i).reverse()) for (const t0 of [2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 16, 18, 20, 23, 26, 30]) { if (hit) break; let a = aim(l, w.far, q, t0, R.middle(ms[0], t0 + 3)); if (a) { const f = at(R.flight(a.up, a.side, l, t0, q, w.far), w.far); a = f && aim(l, w.far, q, t0, R.middle(ms[0], t0 + f.t) + R.lean(w, t0 + f.t)); } if (a && a.up < 45 && R.hooks(R.flight(a.up, a.side, l, t0, q, w.far), w, ms, t0)) hit = true; } if (hit) ok++; } if (ok < 12) no(`wreck ${i + 1}: ${ok} of 12 winds can be hit`); });
for (let p = 0; p < 40; p++) { const n = R.nightOf(p), q = R.weather(n.wreck, n.seed), ms = R.marks(n.wreck, n.seed); let hit = false; for (const l of [2, 1]) for (const t0 of [2, 5, 8, 11]) { if (hit) break; const a = aim(l, n.wreck.far, q, t0, R.middle(ms[0], t0 + 3) + R.lean(n.wreck, t0 + 3)); if (a && R.hooks(R.flight(a.up, a.side, l, t0, q, n.wreck.far), n.wreck, ms, t0)) hit = true; } if (!hit) no(`night ${p + 1} cannot be hit`); }

// People: errors of the hand and of reading the wind, less with practice; after a miss they correct by the buoy. Some always hold, some let go in time.
const gauss = (d) => { let s = 0; for (let i = 0; i < 6; i++) s += d(); return (s - 3) * 1.41; };
function haulAll(d, w, secs, two, waves, t, wise) { const trip = new R.Trip({ secs, two, waves }); let n = 0; const alert = d() < wise; while (!trip.done && n++ < 4000) { let pull = 1; if (alert) { if (R.strain(t + 0.02) > R.TAUT) pull = 0; for (let r = 0; r < 2; r++) for (const c of waves) { const s = c + r * R.GAP - t, dist = R.REEFS[r] - R.ZONE - trip.p; if (dist >= -0.01 && dist < 0.03 && s > -R.BURST && s < 1.4) pull = 0; } } trip.step(0.05, t, pull); t += 0.05; } return { t, wear: (two ? 2 : 1) + trip.wear }; }
export function campaign(skill, wise, seed, full) {
  const d = R.dice(seed); let own = full ? { bench: 3, winch: 3, rest: 2, flags: 2, wax: 2, beam: 1, fire: 2, twin: 1 } : { ...R.BARE }, bank = 0, total = 0, tides = 0, log = [], practice = 0;
  for (let i = 0; i < 18; i++) {
    const w = R.WRECKS[i]; let left = w.pair ? [w.people / 2, w.people / 2] : [w.people], n = 0, first = 0;
    while (left[0] + (left[1] ?? 0) > 0 && n < 12) {
      n++; tides++; const end = R.tideOf(w, own); let t = 3, home = 0, k = seed * 13 + i * 100 + n * 10;
      while (t < end && left[0] + (left[1] ?? 0) > 0) {
        k++; const q = R.weather(w, k), ms = R.marks(w, k), load = i >= 10 ? 2 : i >= 1 ? 1 : 0, eye = skill * (1 - 0.45 * Math.min(1, practice / 60)) * (w.night && !own.beam ? 1.25 : 1); let errU = gauss(d) * 1.35 * eye, errS = gauss(d) * 1.45 * eye + gauss(d) * eye * [1, 0.65, 0.45][own.flags] * (w.far / 180) * 0.9, hit = null; const want = ms.length > 1 && (left[0] === 0 || left[1] > left[0]) ? 1 : 0;
        while (t < end && !hit) { t += 3 + d() * 2; const a = aim(load, w.far, q, t, R.middle(ms[want], 0)); if (!a) { t += 2; continue; } const shake = R.tremble(own, w.wind) * 0.5; const path = R.flight(a.up + errU + gauss(d) * shake, a.side + errS + gauss(d) * shake, load, t, q, w.far); hit = R.hooks(path, w, ms, t); practice++; t += path.length * 0.05; errU *= 0.5; errS *= 0.5; if (!hit) t += R.reload(own) + (w.logs ? 3 : 0); }
        if (!hit) break; t += 3; let life = R.strands(own) + (hit.between ? 1 : 0); const waves = R.crests(k);
        while (life >= 0.75 && left[hit.mark] > 0 && t < end) { const two = !!own.twin && left[hit.mark] > 1 && life >= 1.6, secs = R.trip(own, w.far, two), r = haulAll(d, w, secs, two, waves, t, wise); t = r.t + secs * R.BACK + (w.cold && home === 3 && t > 40 ? 4 : 0); if (life - r.wear < -0.4) { life = 0; t += 4; break; } life -= r.wear; const m = two ? 2 : 1; left[hit.mark] -= m; home += m; }
        t += R.reload(own);
      }
      total += Math.min(t, end) + 28; if (n === 1) first = home / w.people; bank += home * 10;
    }
    bank += R.pay(i, true, n === 1, 0); log.push([n, first]); total += 25; for (const g of ['bench', 'winch', 'rest', 'flags', 'wax', 'beam', 'fire', 'twin']) { const q = R.GEAR.find((v) => v.id === g); while (own[g] < q.price.length && i + 1 >= q.from && bank >= q.price[own[g]]) { bank -= q.price[own[g]]; own[g]++; } }
  }
  return { total, tides, log, own, bank };
}
if (!process.argv.includes('quick')) for (const [name, skill, wise] of [['good', 0.55, 0.95], ['usual', 1, 0.7], ['new', 1.6, 0.35]]) {
  const N = 8, runs = Array.from({ length: N }, (_, i) => campaign(skill, wise, i + 1)), avg = (f) => runs.reduce((a, r) => a + f(r), 0) / N;
  console.log(name, 'minutes', (avg((r) => r.total) / 60).toFixed(0), 'tides', avg((r) => r.tides).toFixed(1), 'left over', avg((r) => r.bank).toFixed(0)); console.log('   tides per wreck', R.WRECKS.map((_, i) => avg((r) => r.log[i][0]).toFixed(1)).join(' ')); console.log('   first tide home ', R.WRECKS.map((_, i) => Math.round(avg((r) => r.log[i][1]) * 100)).join(' ')); if (avg((r) => Math.max(...r.log.map((q) => q[0]))) > 6) no(`${name} needs too many tides`);
}
{ const runs = Array.from({ length: 8 }, (_, i) => campaign(0.35, 1, i + 50, true)), one = R.WRECKS.map((_, i) => runs.filter((r) => r.log[i][0] === 1).length); console.log('steady hand, everything bought: in one tide, of 8:', one.join(' ')); one.forEach((n, i) => { if (!n) no(`no star possible at wreck ${i + 1}`); }); }
console.log(bad ? `${bad} faults` : 'all good');
