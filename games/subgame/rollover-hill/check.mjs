// Lets stand-ins live on the giant: node check.mjs [lives]. Each decides a few times a day, as a person would, and none looks ahead.
import { CAMP, COST, Hill, LEFT, PRICE, RIGHT, TASK, TASKS, colOf, fresh, isWild, priceOf, rowOf } from './hill.ts';
export const rng = (seed) => { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
export const KINDS = { good: { every: 0.12, slip: 0, spare: 1.15, pack: 1.25 }, usual: { every: 0.3, slip: 0.12, spare: 1, pack: 1 }, clumsy: { every: 0.55, slip: 0.3, spare: 0.9, pack: 0.72 } };
export const WAYS = { sway: () => 0, round: () => 1, mixed: (n) => (n >= 6 ? 1 : 0) };
export function bot(kind, r, way = WAYS.mixed) {
  let wait = 0, clicks = 0;
  const me = (h, dt) => {
    if ((wait -= dt) > 0) return; wait = kind.every * (0.7 + r() * 0.6); const s = h.s, n = h.n, land = h.land, left = s.days - s.day, did = (ok) => { if (ok) clicks++; return ok; };
    // Everything that stands empty gets something; houses first, then a field for every eight people.
    const free = land.flatMap((p, i) => (p.k ? [] : [i])), late = left < 1.4, side = () => { const [a, b] = h.pull, want = way(s.turn) ? (s.last || 1) : -(s.last || 1); return want > 0 ? 1 : 0; };
    const spot = (k) => { if (!free.length) return -1; const w = side(), c = [...free].sort((a, b) => (k === 'house' && s.turn >= 4 ? Number(colOf(b) >= 3 === !!w) - Number(colOf(a) >= 3 === !!w) : 0) || land[b].black * (k === 'field' ? 1 : -1) - land[a].black * (k === 'field' ? 1 : -1) || rowOf(b) - rowOf(a)); const i = c[0]; free.splice(free.indexOf(i), 1); return i; };
    const put = (k) => { if (!h.can(k)) return false; const i = spot(k); return i >= 0 && did(h.build(k, i)); };
    if (!late) {
      while (s.cart.length && free.length) { if (!put(s.cart[0])) break; } const fields = land.filter((p) => p.k === 'field').length, needF = Math.min(4, Math.ceil(n / 7)); for (let i = fields; i < needF; i++) put('field');
      if (r() >= kind.slip) { if (s.turn >= 2 && s.side !== 3 && !land.some((p) => p.k === 'trough')) put('trough'); if (s.turn >= 1 && s.stuff > 40 && !land.some((p) => p.k === 'rack')) put('rack'); if (h.harm === 'stones' && !land.some((p) => p.k === 'shelter')) put('shelter'); if (h.harm === 'sneeze' && !land.some((p) => p.k === 'wall') && fields) put('wall'); if (way(s.turn) && s.turn >= 5 && s.fuel > h.burns * 4 + 14) put('wood'); if (way(s.turn) && s.turn >= 6 && s.stuff > 70) put('brick'); }
      // Growth: hands first, but never more mouths than beds and food allow.
      const c = { house: s.owned < PRICE.house[2] && s.tired < 2 ? priceOf('house', s.owned) : 1e9, seeds: s.levels.seeds < 7 ? priceOf('seeds', s.levels.seeds) * 1.12 : 1e9, tools: s.levels.tools < 8 ? priceOf('tools', s.levels.tools) * 0.95 : 1e9, rope: s.levels.rope < 5 && s.turn > 1 ? priceOf('rope', s.levels.rope) * 1.35 : 1e9 }, k = Object.keys(c).sort((a, b) => c[a] - c[b])[0]; if (k === 'house') { if (h.can('house')) put('house'); } else if (s.stuff >= priceOf(k, s.levels[k])) did(h.buy(k));
    }
    // Who does what: enough food and wood for the days that are left, then the new thing, then stuff.
    const pace = h.pace, open = (k) => land.flatMap((p, i) => (p.k === k && p.built ? [i] : [])), foodJobs = [...open('field'), ...open('bush')], per = foodJobs.length ? h.yield(land[foodJobs[0]]) * pace : 2 * pace, target = n * (left + (kind.spare)) - s.food, eatN = Math.max(0, Math.ceil(target / Math.max(0.4, left) / per * kind.spare)), burn = h.burns * (left + kind.spare * 1.2) - s.fuel, burnN = Math.max(0, Math.ceil(burn / Math.max(0.4, left) / (4 * pace)));
    const want = new Map(), give = (jobs, k) => { for (const j of jobs) { const m = Math.min(k, h.hands(j) - (want.get(j) ?? 0)); if (m > 0) { want.set(j, (want.get(j) ?? 0) + m); k -= m; } if (k <= 0) break; } return k; }; let hands = n; const use = (jobs, k) => { const m = Math.max(0, Math.min(k, hands)); const rest = give(jobs, m); hands -= m - rest; return rest; };
    const site = land.flatMap((p, i) => (p.k && !p.built ? [i] : [])), pack = h.loose.reduce((a, i) => a + h.tieWork(land[i]), 0) / pace; if (left < 2.2) for (const i of h.loose) if (land[i].k === 'house' || land[i].k === 'rack') land[i].leave = false;
    if (left < 1.8 && pack > 0) use([CAMP], Math.ceil((pack / Math.max(0.15, left - 0.12)) / kind.pack * (1.15 + (r() < kind.slip ? -0.5 : 0)))); if (!late) use(site, Math.min(site.length, Math.ceil(n * 0.6))); use(foodJobs, eatN); use(open('tree'), burnN);
    const t = TASKS[s.turn]; if (t && !s.done[s.turn] && t.work) { const k = (t.work - s.task) / pace / Math.max(0.3, left - 0.8); use([TASK], Math.ceil(k * (r() < kind.slip ? 0.5 : 1))); }
    if (s.turn >= 4) { const d = side(), [a, b] = h.pull, short = d ? a - b : b - a; if (short >= 0 && left < 3.6) use([d ? LEFT : RIGHT], Math.ceil((short + 1) / 2 / Math.max(0.4, left - 0.2))); }
    use(open('mark'), 1); use(open('rock'), hands); use(open('tree'), hands); if (hands > 0) use(foodJobs, hands);
    // Only those are moved who have to be.
    const have = new Map(); for (const p of s.people) { const k = have.get(p.job) ?? 0; if (p.job >= 0 && k < (want.get(p.job) ?? 0)) have.set(p.job, k + 1); else p.free = true; } for (const p of s.people) if (p.free) { let j = -1; for (const [w, k] of want) if ((have.get(w) ?? 0) < k) { j = w; break; } if (p.job !== j) { p.job = j; p.there = false; if (j >= 0) clicks++; } if (j >= 0) have.set(j, (have.get(j) ?? 0) + 1); delete p.free; }
    if (h.mayHum && s.day > 2.2 && ((pack > left * n * 0.4) || s.tired >= 2 || (t && t.work && !s.done[s.turn] && (t.work - s.task) / pace > (left - 0.4) * n * 0.7))) { h.hum(); clicks++; }
  };
  me.clicks = () => clicks; return me;
}
export function live(kind, r, way, note) {
  const h = new Hill(fresh(), r), b = bot(kind, r, way), q = { days: 0, seasons: 0, ear: 0, hum: 0, stuck: false, slid: 0, wins: 0, rows: [] }; let got = 0;
  while (!h.s.over) {
    const s = h.s; if (h.due || h.worn) { if (h.worn) q.ear++; else if (h.stays) { h.more(); q.days++; if (++got > 30) { q.stuck = true; break; } } if (h.worn || !h.stays) { const row = { n: s.turn + 1, side: s.side, people: h.n, houses: s.owned, stuff: Math.round(s.stuff), food: Math.round(s.food), fuel: Math.round(s.fuel), tired: s.tired, lv: `${s.levels.seeds}${s.levels.tools}${s.levels.rope}`, done: !!s.done[s.turn] || !TASKS[s.turn].work, days: s.days }; const t = h.roll(h.worn); row.slid = t.slid.length; q.slid += t.slid.filter((k) => k === 'house').length; q.rows.push(row); q.seasons++; if (q.seasons > 60) { q.stuck = true; break; } } }
    b(h, 0.02); const was = h.s.hummed; h.step(0.02); if (h.s.hummed !== was) q.hum++; q.days += 0.02;
  }
  q.h = h; q.clicks = b.clicks() / q.days; return q;
}
if (process.argv[1]?.endsWith('check.mjs')) {
  const N = Number(process.argv[2] ?? 8); let bad = 0; for (const [name, kind] of Object.entries(KINDS)) for (const [wn, way] of Object.entries(WAYS)) {
    let days = 0, ear = 0, ppl = 0, stuck = 0, lost = 0, clicks = 0, miss = 0, coal = 0, last, hum = 0; for (let i = 0; i < N; i++) { const q = live(kind, rng(i * 977 + 5), way); days += q.days; ear += q.ear; ppl += q.h.n; stuck += q.stuck; lost += q.h.s.lost; clicks += q.clicks; miss += q.rows.filter((x) => !x.done).length; coal += q.h.s.coal; hum += q.rows.filter((x) => x.days >= 7).length; last = q; }
    const f = (x, d = 1) => (x / N).toFixed(d); console.log(`${name} ${wn}: ${f(days, 0)} days, ear ${f(ear)}, hummed ${f(hum)}, people ${f(ppl)}, houses lost ${f(lost)}, new things missed ${f(miss)}, coal ${f(coal)}, orders a day ${f(clicks)}, stuck ${stuck}`); if (stuck) bad++;
    if (wn === 'mixed') for (const x of last.rows) console.log('   ', JSON.stringify(x).replace(/"/g, ''));
  }
  { const h = new Hill(fresh(), rng(1)); let k = 0; while (!h.s.over && k < 40) { if (h.worn || h.due) { if (h.due && h.stays) { h.more(); k++; } else { h.roll(h.worn); k++; } } h.step(0.05); } if (h.s.over) { bad++; console.log('FAULT doing nothing reaches the hand'); } }
  console.log(bad ? `${bad} FAULTS` : 'all right');
}
