// Proof for rules.ts: three kinds of divers go down 300 times each, with the real rooms, calls and prices. node check-dives.mjs [people]
import * as R from './rules.ts';
const MEN = Number(process.argv[2] ?? 300);
/** time: seconds lost in a room for looking around. see: how often a false hand is known by its time; sly: by its hand; asks: does not trust an order at once. */
const PEOPLE = { good: { time: 1.6, see: 0.96, sly: 0.8, bags: 0.95 }, usual: { time: 3.2, see: 0.82, sly: 0.6, bags: 0.85 }, fresh: { time: 5.6, see: 0.62, sly: 0.42, bags: 0.7 } };
let bad = 0; const fail = (t) => { bad++; if (bad < 20) console.log('!!', t); };
// 1. Every deal can be walked, rules of the rooms hold, a false answer is always early enough to be heard.
let gap = 99; for (let n = 0; n < 12; n++) for (let seed = 1; seed <= 150; seed++) {
  let kind = 'hall', before = null; const path = [kind]; for (let i = 0; i < R.rooms(n) - 1; i++) { const d = R.doors(n, seed, i, kind, before), open = d.filter((q) => !q.dead); if (!open.length) fail(`no way ${n} ${seed} ${i}`); for (const q of d) { if (q.to === kind) fail(`same twice ${n} ${seed} ${i} ${kind}`); if (R.KINDS[q.to].layer > R.layerOf(n, i + 1)) fail('too early ' + q.to); if (before && R.KINDS[kind].tight && R.KINDS[before].tight && R.KINDS[q.to].tight) fail('three tight'); } before = kind; kind = open[(seed + i) % open.length].to; path.push(kind); }
  if (n >= 8 && n < 12 && !path.includes('chapel')) fail(`no chapel ${n} ${seed}`); R.calls(n, seed).forEach((c, i) => { if (!c || c.real) return; const m = R.metres(n, i), late = R.answerTime(m) - R.falseTime(c.d); if (!c.sly) { gap = Math.min(gap, late); if (late < 1.4) fail(`too close ${n} ${i} ${m} ${c.d}`); } else if (Math.abs(c.hand.len - R.KEEPERS[R.keeperAt(n, i)].len) < 0.25) fail('sly hand is right'); });
}
console.log('shortest time between a false and a true answer', gap.toFixed(2), 's');
// 2. People.
function dive(n, kit, who, rand, seed, fails) {
  const b = [], total = R.rooms(n), call = R.calls(n, seed), back = R.backCalls(n, seed); let oil = R.oilMax(kit, b, fails), nail = R.nails(kit), bags = 0, had = 0, kind = 'hall', before = null, turns = 0, used = 0; const burn = (s) => { oil -= s; used += s; };
  for (let i = 0; i < total; i++) {
    if (R.shelf(n, i)) { const c = R.offer(seed, i, b), take = who === PEOPLE.fresh ? c[0] : ['wick', 'sole', 'quick', 'light', 'mutecord', 'wayback', 'ear', 'mate', 'dare', 'chalk', 'knot', 'double'].find((x) => c.includes(x)); b.push(take); if (take === 'wick') oil += 0.15 * R.oilMax(kit, []); }
    const p = R.posts(seed, i, kind), salt = R.salts(seed, i, kind, p); had += salt.length; const v = R.pace(n, kit, b, bags, turns); burn(1180 / v + who.time * (0.6 + rand() * 0.8)); for (const _s of salt) if (rand() < who.bags) { bags++; burn(1.5); }
    turns = kind === 'pillars' ? 2 : p.length > 2 ? 1 : 0; const c = i < call.length && kind !== 'chapel' ? call[i] : null, m = R.metres(n, i), speed = b.includes('quick') ? 45 : 30;
    if (c) {
      const ask = R.answerTime(m, speed) * 0.7; const knows = rand() < (c.real ? 0.5 + who.see / 2 : c.sly ? Math.min(0.97, who.sly + 0.09 * kit.bell + (b.includes('mate') ? 0.12 : 0)) : who.see) * (oil < 0.3 * R.oilMax(kit, b) ? 0.92 : 1);
      if (!c.real && nail > 0 && rand() < 0.35 + 0.1 * kit.nail) { nail--; burn(1.2); }
      else if (c.what === 'mute') { if (nail) { nail--; burn(1.2); } else burn(R.COST.drag + 3); }
      else { burn(ask); if (knows) burn(c.real ? (c.what === 'come' ? 7 : c.what === 'wait' ? R.HOLD : 0) : 2.4); else burn(c.real ? (c.what === 'come' ? R.COST.gust : c.what === 'wait' ? R.COST.stone : R.COST.rude) : c.what === 'come' ? R.COST.astray * (1 - 0.2 * kit.nail) : c.what === 'wait' ? R.COST.idle + 6 : R.COST.drag + 3); }
    }
    const d = R.doors(n, seed, i, kind, before); if (d.some((q) => q.dead) && rand() < (R.loose(n, i) ? 0.75 : 0.4) * (1.1 - who.see * 0.5)) burn(R.COST.dead + 3); const open = d.filter((q) => !q.dead); before = kind; if (open.length) kind = open[Math.floor(rand() * open.length)].to; if (oil <= 0) return { won: false, part: i / total, bags, had, used };
  }
  const w = R.winding(kit, b); for (let i = total - 1; i >= 0; i--) { burn(1150 / w); if (back.has(i)) burn(R.answerTime(R.metres(n, i)) + (rand() < who.see ? 2 : 10)); if (oil <= 0) return { won: false, part: 0.97, bags, had, used }; } return { won: true, part: 1, bags, had, used, left: oil / R.oilMax(kit, b) };
}
const order = ['oil', 'nail', 'oil', 'rope', 'boots', 'oil', 'bell', 'nail', 'sack', 'oil', 'bell', 'boots', 'rope', 'oil', 'nail', 'rope', 'boots', 'sack', 'rope'];
function shop(kit, coins, n) { let c = coins; for (let go = true; go;) { go = false; const want = {}; for (const t of order) { want[t] = (want[t] ?? 0) + 1; if (kit[t] >= want[t]) continue; const T = R.TOOLS[t]; if (n + 1 < T.from) continue; if (kit[t] < T.cost.length && c >= T.cost[kit[t]]) { c -= T.cost[kit[t]]; kit[t]++; go = true; } break; } } return c; }
for (const [name, who] of Object.entries(PEOPLE)) {
  const tries = Array(12).fill(0), first = Array(12).fill(0), secs = Array(12).fill(0), left = Array(12).fill(0); let times = 0, dives = 0, most = 0, money = 0, stuck = 0;
  for (let k = 0; k < MEN; k++) { const rand = R.rng(k * 97 + name.length), kit = R.bare(); let coins = 0, time = 0; for (let n = 0; n < 12; n++) { for (let t = 1; ; t++) { const q = dive(n, kit, who, rand, 1 + Math.floor(rand() * 1e6), t - 1); time += q.used + 28; secs[n] += q.used; tries[n]++; dives++; const p = R.pay(n, q.part, q.bags / Math.max(1, q.had * R.USUAL), kit, q.won, []); coins += p; money += p; coins = shop(kit, coins, n); if (q.won) { if (t === 1) first[n]++; left[n] += q.left; most = Math.max(most, t); break; } if (t > 25) { stuck++; break; } } } times += time; }
  console.log(name.padEnd(6), 'dives', (dives / MEN).toFixed(1), 'minutes', (times / MEN / 60).toFixed(0), 'most', most, 'money', Math.round(money / MEN), 'stuck', stuck); console.log('  tries ', tries.map((t) => (t / MEN).toFixed(1)).join(' ')); console.log('  first%', first.map((t) => Math.round((100 * t) / MEN)).join(' ')); console.log('  secs  ', secs.map((t, i) => Math.round(t / tries[i])).join(' '), '  oil left%', left.map((t) => Math.round((100 * t) / MEN)).join(' ')); if (stuck) fail(name + ' stuck');
}
console.log('all things cost', Object.values(R.TOOLS).flatMap((t) => t.cost).reduce((a, b) => a + b, 0)); console.log(bad ? `BAD ${bad}` : 'all good');
