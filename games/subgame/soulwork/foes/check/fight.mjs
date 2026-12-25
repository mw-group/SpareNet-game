// Plays the foes without a screen: node foes/check/fight.mjs [runs] [only]
// Four companions, each a share of blows it reads and a delay: masher never defends, first is new to such games, usual, skilled.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, from) });
const { Mock, H } = await import('./mock.ts');
const { Pack, bearing, angle } = await import('../pack.ts');
const { GREY } = await import('../grey.ts');
const runs = +(process.argv[2] ?? 60), only = process.argv[3] ?? '', DT = 1 / 60, DEG = 180 / Math.PI;
const rnd = (seed) => () => (seed = (seed * 48271) % 2147483647) / 2147483647;
// read: share of blows seen in time. late: seconds of error in the moment. greed: chance to strike into a windup. knows: uses the right answer to this foe.
const WHO = { masher: { read: 0, late: 0, greed: 1, knows: 0 }, first: { read: 0.55, late: 0.1, greed: 0.35, knows: 0.3 }, usual: { read: 0.75, late: 0.07, greed: 0.15, knows: 0.7 }, skilled: { read: 0.9, late: 0.04, greed: 0.04, knows: 1 } };
const SETS = {
  tethered: ['tethered'], leadback: ['leadback'], hookarm: ['hookarm'],
  'two tethered': ['tethered', 'tethered'], 'lead+hook': ['leadback', 'hookarm'], 'three mixed': ['tethered', 'leadback', 'hookarm'], 'four': ['tethered', 'tethered', 'leadback', 'hookarm'],
  swallower: ['swallower'],
};

export function play(set, who, seed, watch) {
  const r = rnd(seed), p = WHO[who], boss = set[0] === 'swallower';
  const f = new Mock(GREY, set.map((sort, i) => ({ sort, x: (i - (set.length - 1) / 2) * 2.2, z: (boss ? 7 : 6) + (sort === 'hookarm' ? 2 : 0) })));
  const knowsStone = r() < p.knows + 0.1;
  const pack = new Pack(GREY, rnd(seed + 7));
  const plans = new Map(); let cuts = 0;
  for (let n = 0; n < 60 * 480; n++) {
    const h = f.hero, up = f.foes.filter((b) => b.stance !== 'dead');
    if (!up.length || h.stance === 'dead') return { won: !up.length, s: f.now, hp: h.hp, drinks: f.drinks, news: f.news };
    const orders = pack.step(DT, h, f.foes);
    const dist = (b) => Math.hypot(b.x - h.x, b.z - h.z) - b.r - h.r;
    // The one it fights: whoever lies open, then the nearest.
    const soft = (b) => { const m = f.move(b); return b.stance === 'open' || b.stance === 'hurt' || (m && m.free - b.t > 0.55 && b.t > m.miss); };
    up.sort((a, b) => dist(a) - (soft(a) ? 2.5 : 0) - dist(b) + (soft(b) ? 2.5 : 0));
    const t = up[0], w = { x: 0, z: 0 }, d = dist(t), a = bearing(h, t) / DEG;
    const go = (ang, k = 1) => { w.x = Math.sin(ang) * k; w.z = Math.cos(ang) * k; };
    // What is coming, and what this one makes of it.
    let danger = null;
    for (const b of up) {
      const m = f.move(b); if (!m || !m.damage || b.t > m.miss) continue;
      const key = b.id + ':' + Math.round((f.now - b.t / f.pace(b)) * 30) + m.id;
      if (!plans.has(key)) plans.set(key, { read: r() < p.read, err: (r() * 2 - 1) * p.late, greed: r() < p.greed, know: r() < p.knows });
      const plan = plans.get(key), left = (m.hit - b.t) / f.pace(b) + (m.shape === 'thrust' ? Math.max(0, Math.min(1, dist(b) / m.reach) - 0.1) * (m.miss - m.hit) : 0);
      const range = dist(b) + b.r - (m.step ?? 0) < m.reach + 0.6;
      if (range && (!danger || left < danger.left)) danger = { b, m, left, plan };
    }
    const safe = !danger || danger.left > 0.95;
    if (danger && danger.plan.read && who !== 'masher') {
      const { b, m, left, plan } = danger, to = bearing(h, b) / DEG;
      if (m.parry && plan.know && dist(b) < 9) { if (left < 0.15 + plan.err && left > -0.05) w.parry = true; else if (dist(b) > 1) go(to, 0.3); }
      else if (left < 0.16 + plan.err && left > -0.12) { w.roll = true; const out = m.shape === 'burst'; go(to + (out ? Math.PI : m.inner && dist(b) < 4 ? 0.2 : (r() < 0.5 ? 1 : -1) * 1.75)); }
      else if (left > 0.35 && m.shape === 'burst') go(to + Math.PI);
    } else {
      const m = f.move(t), left = m ? (m.hit - t.t) / f.pace(t) : 9, rest = m ? (m.free - t.t) / f.pace(t) : 0;
      // The back of lead: whoever knows does not stand there.
      const plate = GREY[t.sort].plate && t.stance !== 'down' && !(m && m.open) && Math.abs(angle(bearing(t, h) - t.face)) > 100;
      if (who === 'masher') { if (d > 1.3) go(a); else if (h.stamina > 5) w.cut = true; }
      else {
        const window = soft(t) || (t.stance === 'idle' && r() < 0.03) ;
        // Two cuts and away: whoever knows it leaves the stone alone after that.
        if (t.stance !== 'act') cuts = 0;
        const stop = t.sort === 'tethered' && m?.id === 'stonefall' && t.t > m.miss && knowsStone && (cuts >= 2 || t.t > 2);
        if (h.hp < H.hp * 0.5 && f.drinks > 0 && safe && (d > 3.4 || (rest > 1.5 && t.t > (m?.miss ?? 9)))) w.drink = true;
        else if (h.hp < H.hp * 0.35 && f.drinks > 0 && d < 3.6 && !soft(t)) go(a + Math.PI);
        else if (stop) go(a + Math.PI);
        else if (d > (window ? 1.3 : who === 'first' ? 1.6 : 2.0)) go(a, window ? 1 : 0.8);
        else if (window && !plate && h.stamina > 24) { w.cut = true; if (h.busy === 'free') cuts++; }
        else if (plate) go(a + 1.7);
        else if (left < 9 && left > 0.2 && danger?.plan.greed && h.stamina > 24) w.cut = true;
        else go(a + 1.6, 0.4);
      }
    }
    if (watch) watch(f, pack);
    f.step(DT, w, orders, t);
  }
  return { won: false, s: f.now, hp: f.hero.hp, drinks: f.drinks, news: f.news };
}

if (process.argv[1].endsWith('fight.mjs')) {
  const seen = {};
  for (const [name, set] of Object.entries(SETS)) {
    if (only && !name.includes(only)) continue;
    let line = name.padEnd(13);
    for (const who of Object.keys(WHO)) {
      const l = Array.from({ length: runs }, (_, i) => play(set, who, 1000 + i * 37));
      const won = l.filter((x) => x.won), avg = (q, k) => q.length ? q.reduce((n, x) => n + k(x), 0) / q.length : 0;
      line += `| ${who} ${String(Math.round(won.length / runs * 100)).padStart(3)}% ${avg(l, (x) => x.s).toFixed(0).padStart(3)}s hp${avg(won, (x) => x.hp).toFixed(0).padStart(3)} d${avg(won, (x) => x.drinks).toFixed(1)} `;
      // Two blows of different foes must never bite together.
      for (const x of l) { let last = null; for (const e of x.news) if (e.what === 'hurt' || e.what === 'dodged' || e.what === 'guarded' || e.what === 'parried') { if (last && last.foe !== e.foe && e.at - last.at < 0.35) seen.close = (seen.close ?? 0) + 1; seen.all = (seen.all ?? 0) + 1; last = e; }
        if (who === 'skilled') for (const e of x.news) if (e.move) { const k = e.move; seen[k] ??= {}; seen[k][e.what] = (seen[k][e.what] ?? 0) + 1; } }
    }
    console.log(line);
  }
  console.log(`blows of two foes within 0.35 s: ${seen.close ?? 0} of ${seen.all}`);
  delete seen.close; delete seen.all;
  for (const [k, v] of Object.entries(seen)) console.log('  skilled', k.padEnd(10), JSON.stringify(v));
}
