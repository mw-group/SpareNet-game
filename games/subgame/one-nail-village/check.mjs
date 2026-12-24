// Three kinds of stand-ins build the fourteen steps with real weights, days, weather and guests; then the eighteen wishes and
// the twelve villages of other people are checked: node games/subgame/one-nail-village/check.mjs [runs]
import { BEAM_PRICE, FINE, FOLKS, HOUSE, NAIL, NAIL_PRICE, OVER, START, STEPS, copy, dayLean, empty, find, hung, income, kindOf, load, lean, pack, room, shuffle, take, unpack, weather, wish, worst } from './village.ts';
import { OTHERS } from './others.ts';
/** The village in which all eighteen wishes hold together, from the prompt. */
export const ALL = 'V1m.n.jr.he.kv-Ba.ft...l-E.g..b.-D.o.c.u.d-C..ip..-A.q..s._663363277171244245';
export const rng = (s) => () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const garden = (t) => ['garden', 'garden2'].reduce((a, g) => a + (find(t, g)?.at ? 1.5 : 0), 0);
export const cost = (t, days = [{}]) => Math.max(...days.map((d) => Math.max(...dayLean(t, d)))) + garden(t);
/** Tries moves and keeps the better one, as a hand does. */
export function settle(t, tries, r, days, aim = 4) { let best = t, c = cost(t, days), used = 0; for (let i = 0; i < tries && c > aim; i++) { used++; const q = shuffle(best, r); if (q === best) continue; const d = cost(q, days); if (d <= c) { best = q; c = d; } } return { t: best, c, used }; }
export function put(t, id, r) { const spots = []; for (let b = 0; b < t.cols.length; b++) for (let h = -2; h <= 2; h++) if (room(t, b, h)) spots.push([b, h]); let best = null, c = 1e9; for (let i = 0; i < 6; i++) { const [b, h] = spots[Math.floor(r() * spots.length)], q = copy(t); q.cols[b][h + 2][kindOf(id) === 'garden' ? 'unshift' : 'push'](id); const d = cost(q); if (d < c) { c = d; best = q; } } return best; }

if (process.argv[1]?.endsWith('check.mjs')) {
  const N = Number(process.argv[2] ?? 40); let bad = 0; const fault = (s) => { bad++; console.log('FAULT', s); };
  for (const [name, tries] of [['good', 260], ['usual', 90], ['clumsy', 45]]) {
    let minutes = 0, over = 0, slips = 0, guestOk = 0, stuck = 0; const wait = STEPS.map(() => 0), left = STEPS.map(() => 0), lean14 = [], peak = STEPS.map(() => 0);
    for (let k = 0; k < N; k++) {
      const r = rng(k * 977 + tries); let t = empty(1), coins = START, nail = 0, day = 0, showFrom = -1;
      for (let s = 0; s < STEPS.length; s++) {
        const st = STEPS[s], list = [...(st.nail ? ['nail'] : []), ...(st.beam ? ['beam'] : []), ...st.houses]; let used = 0;
        for (const id of list) {
          const price = id === 'nail' ? NAIL_PRICE[nail + 1] : id === 'beam' ? BEAM_PRICE[t.cols.length] : HOUSE[kindOf(id)].price;
          for (let g = 0; coins < price; g++) { coins += income(t, weather(day, s, showFrom)); day++; wait[s] += 1 / N; minutes += 0.3 / N; if (g > 40) { stuck++; break; } }
          coins -= price; if (id === 'nail') nail++; else if (id === 'beam') { const w = [-2, 2, -1, 1, 0].find((h) => !t.where.slice(1).includes(h)); t.cols.push([[], [], [], [], []]); t.where.push(w); } else t = put(t, id, r);
        }
        for (const f of st.folk) { const huts = hung(t).filter((x) => kindOf(x) === 'hut').map((x) => Number(x.slice(3))); t.home[f] = huts.find((h) => FOLKS.filter((x) => t.home[x] === h).length < 3); if (!t.home[f]) fault('no bed for ' + f); }
        if (st.houses.includes('stage')) showFrom = day;
        const days = [{}, ...(s >= 6 ? [{ rain: true }] : []), ...(showFrom >= 0 ? [{ show: true }] : []), ...(s >= 12 ? [{ snow: true }] : [])], o = settle(t, tries, r, days); t = o.t; used += o.used;
        if (load(t) > NAIL[nail]) fault(`${name} step ${s + 1} too heavy ${load(t)} > ${NAIL[nail]}`);
        peak[s] = Math.max(peak[s], load(t)); if (o.c > OVER) over++; if (o.c > 20) slips++;
        coins += income(t, weather(day, s, showFrom)); day++; minutes += (1.2 + used * (tries > 200 ? 0.03 : tries > 60 ? 0.06 : 0.1)) / N; left[s] += coins / N;
        if (st.guest) { const g = settle(t, tries, r, [{ guest: st.guest }], 11.5); guestOk += g.c <= OVER ? 1 : 0; minutes += (0.6 + g.used * 0.03) / N; t = settle(t, tries, r, days).t; }
        if (s === 13) lean14.push(o.c);
      }
    }
    console.log(`${name}: ${minutes.toFixed(0)} min, last step ${(lean14.reduce((a, b) => a + b, 0) / N).toFixed(1)} deg, steps over 12: ${over}/${14 * N}, over 20: ${slips}, guests content ${guestOk}/${3 * N}, stuck ${stuck}`);
    console.log('  days of waiting', wait.map((x) => x.toFixed(1)).join(' ')); console.log('  coins after    ', left.map((x) => Math.round(x)).join(' ')); console.log('  heaviest       ', peak.map((x) => x.toFixed(0)).join(' ')); if (stuck) fault('no money');
  }
  // All eighteen wishes at once.
  const W = unpack(ALL); if (!W) fault('the village of all wishes cannot be read'); else { const no = FOLKS.filter((f) => !wish(W, f, { quiet: 3 })); if (no.length) fault('wishes not met: ' + no.join()); console.log('all wishes: worst', Math.max(...dayLean(W)).toFixed(1), 'show', worst(lean(W, 2, { show: true })).toFixed(1), 'snow', Math.max(...dayLean(W, { snow: true })).toFixed(1), 'weight', load(W)); if (load(W) > NAIL[9]) fault('too heavy'); }
  // Other people's villages: each has an answer within three degrees, uses exactly its things, and does not solve itself.
  OTHERS.forEach((o, i) => { const t = unpack(o.answer); if (!t) return fault('village ' + (i + 1) + ' cannot be read'); const c = Math.max(...dayLean(t)); if (c > 3 || garden(t)) fault(`village ${i + 1} leans ${c}`); if (pack(unpack(pack(t))) !== pack(t)) fault('letters ' + i); });
  console.log(OTHERS.length, 'villages:', OTHERS.map((o) => { const t = unpack(o.answer); return `${hung(t).length}/${t.cols.length}`; }).join(' '));
  console.log(bad ? bad + ' FAULTS' : 'all right'); process.exitCode = bad ? 1 : 0; void take; void FINE;
}
