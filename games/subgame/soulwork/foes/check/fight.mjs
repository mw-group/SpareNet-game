// Plays the foes without a screen: node foes/check/fight.mjs [runs] [only] [weapon]
// Four companions, each a share of blows it reads and a delay: masher never defends, first is new to such games, usual, skilled.
import { registerHooks } from 'node:module';
registerHooks({ resolve: (name, from, next) => next(/^\.\.?\/(.*\/)?[\w-]+$/.test(name) ? name + '.ts' : name, from) });
const { Ring, NO } = await import('./ring.mts');
const { rope, lain } = await import('../../fight/index.ts');
const { Pack, bearing, angle } = await import('../pack.ts');
const GREY = (await import('../../content/foes.ts')).default;
const runs = +(process.argv[2] ?? 60), only = process.argv[3] ?? '', arm = process.argv[4] ?? 'sword', DT = 1 / 60, DEG = 180 / Math.PI;
const rnd = (seed) => () => (seed = (seed * 48271) % 2147483647) / 2147483647;
// read: share of blows seen in time. late: seconds of error in the moment. greed: chance to strike into a windup. knows: uses the right answer to this foe.
const WHO = { masher: { read: 0, late: 0, greed: 1, knows: 0 }, first: { sees: 0.45, read: 0.55, late: 0.1, greed: 0.35, knows: 0.3 }, usual: { sees: 0.65, read: 0.75, late: 0.07, greed: 0.15, knows: 0.7 }, skilled: { sees: 0.85, read: 0.9, late: 0.04, greed: 0.04, knows: 1 } };
const SETS = {
  tethered: ['tethered'], leadback: ['leadback'], hookarm: ['hookarm'],
  'two tethered': ['tethered', 'tethered'], 'lead+hook': ['leadback', 'hookarm'], 'three mixed': ['tethered', 'leadback', 'hookarm'], 'four': ['tethered', 'tethered', 'leadback', 'hookarm'],
  swallower: ['swallower'],
  shutin: ['shutin'], catcher: ['catcher'], rummager: ['rummager'], 'rummagers': ['rummager', 'rummager', 'rummager'], 'catch+rum': ['catcher', 'rummager', 'rummager'], 'shut+catch': ['shutin', 'catcher'],
  household: ['household'],
  leaner: ['leaner'], recarver: ['recarver'], 'lean+carve': ['leaner', 'recarver'], pillar: ['leaner', 'recarver', 'caller'], straightener: ['straightener'],
  ladler: ['ladler'], miscast: ['miscast'], trimmer: ['trimmer'], 'trimmers3': ['trimmer', 'trimmer', 'trimmer'], foundry: ['ladler', 'miscast', 'trimmer'], lastroom: ['striker', 'striker', 'striker', 'striker', 'ladler'],
  weigher: ['weigher'], weighers: ['weigher', 'weigher'], hungout: ['hungout'], underfloor: ['underfloor'], street: ['weigher', 'hungout', 'underfloor'], allbearer: ['allbearer'], paving: ['paving'], turntaker: ['turntaker'], sunk: ['sunk'], 'pave+turn': ['paving', 'turntaker'], sunk3: ['sunk', 'sunk', 'sunk'],
  inverted: ['inverted'], sweeper: ['sweeper'], knotter: ['knotter'], 'knot+sweep': ['knotter', 'sweeper'], highpan: ['knotter', 'sweeper', 'inverted'], gatherer: ['gatherer'],
  linked: ['linked'], planted: ['planted'], copyist: ['copyist'], unsettled: ['unsettled'], shadow: ['shadow'],
  'linked-one': ['linked-one', 'linked-one', 'linked-one'], scraper: ['scraper'], scrapers: ['scraper', 'scraper'], 'listen+scrape': ['listener', 'scraper'],
  strikers: ['striker', 'striker'], 'strikers2': ['striker', 'striker', 'striker', 'striker'],
};

export function play(set, who, seed, watch) {
  const r = rnd(seed), p = WHO[who], boss = !!GREY[set[0]].boss;
  const f = new Ring(GREY, set.map((sort, i) => ({ sort, x: (i - (set.length - 1) / 2) * 2.2, z: (boss ? 7 : 6) + (sort === 'hookarm' ? 2 : 0) })), rnd(seed + 11), arm);
  const knowsStone = r() < p.knows + 0.1;
  const pack = new Pack(GREY, rnd(seed + 7));
  const long = f.hero.fight.moves.light1.hit + 0.25, plans = new Map(); let cuts = 0, held = false;
  for (let n = 0; n < 60 * 480; n++) {
    const h = f.hero, up = f.foes.filter((b) => b.stance !== 'dead' && !lain(b));
    if (!up.length || h.stance === 'dead') return { won: !up.length, s: f.now, hp: h.hp, drinks: h.drinks, news: f.news };
    const orders = pack.step(DT, h, f.foes, f.field);
    const dist = (b) => Math.hypot(b.x - h.x, b.z - h.z) - b.r - h.r;
    // The one it fights: whoever lies open, then the nearest.
    // A wardrobe is struck into while its doors stand open and there is time to be gone again.
    const shut = (b) => GREY[b.sort].plate?.front && b.stance !== 'open', opened = (b) => { const m = f.move(b); return !!m?.bare && b.t > m.bare[0] - 0.2 && b.t < m.bare[1] - 0.35 && (b.t > m.miss || m.hit - b.t > 0.55); };
    const soft = (b) => { const m = f.move(b); if (shut(b)) return opened(b); if (GREY[b.sort].digs) return !(m?.shape === 'burst' && !m.at && b.t < m.miss); return b.stance === 'open' || b.stance === 'hurt' || (m && m.free - b.t > long && b.t > m.miss); };
    up.sort((a, b) => dist(a) - (soft(a) ? 2.5 : 0) - dist(b) + (soft(b) ? 2.5 : 0));
    const t = up[0], w = { ...NO, target: up[0] }, d = dist(t), a = bearing(h, t) / DEG;
    const go = (ang, k = 1) => { w.x = Math.sin(ang) * k; w.z = Math.cos(ang) * k; };
    // An edge that goes round reaches him some time after it is let loose; a thing thrown comes down away from the thrower.
    const round = (b, m) => { if (m.shape !== 'sweep' || GREY[b.sort].id === 'swallower') return 0; const [a, c] = m.path, q = angle(bearing(b, h) - b.face); for (let i = 0; i <= 20; i++) { const k = i / 20, e = a + (c - a) * k * k * (3 - 2 * k); if ((c > a ? e + 8 >= q : e - 8 <= q)) return k * (m.miss - m.hit); } return 0; };
    const spot = (b, m) => { const s = Math.sin(b.face / DEG), c = Math.cos(b.face / DEG); return { x: b.x + s * m.at[1] + c * m.at[0], z: b.z + c * m.at[1] - s * m.at[0] }; };
    // A line on the ground does not turn: he sees whether he stands on it, and when the next one comes down.
    const lined = (b, e) => { const o = spot(b, { at: e.at ?? [0, 0] }), q = angle(bearing(o, h) - b.face - e.path[0]) / DEG, far = Math.hypot(h.x - o.x, h.z - o.z); return Math.cos(q) > -0.1 && far < e.reach + 0.5 && Math.abs(Math.sin(q)) * far < h.r + 0.45; };
    // What is coming, and what this one makes of it.
    let danger = null;
    for (const b of up) {
      let m = f.move(b); if (!m || (!m.damage && !m.lob && !m.force)) continue;
      // A rope flies: it is there a moment after the hand has let go, and is over once it has gone by.
      if (m.lob) m = { ...m, reach: m.ropes.long, hit: m.hit + dist(b) / m.lob.speed, miss: m.hit + dist(b) / m.lob.speed + 0.15 };
      if (m.path && m.path[0] === m.path[1]) { const next = [m, ...(m.more ?? [])].find((e) => b.t < e.miss && lined(b, e)); if (!next) continue; m = { ...m, ...next, line: true, id: m.id + next.hit }; }
      // A second ring runs out after the first one.
      if (m.shape === 'burst' && m.more && b.t > m.miss) { const next = m.more.find((e) => b.t < e.miss); if (next) m = { ...m, ...next, id: m.id + next.hit }; }
      if (b.t > m.miss) continue;
      const key = b.id + ':' + Math.round((f.now - b.t / b.pace) * 30) + m.id;
      if (!plans.has(key)) plans.set(key, { read: r() < p.read, err: (r() * 2 - 1) * p.late, greed: r() < p.greed, know: r() < p.knows });
      const plan = plans.get(key), left = (m.hit - b.t) / b.pace + (m.shape === 'thrust' ? Math.max(0, ((dist(b) + b.r) / m.reach - 0.45) / 0.9) * (m.miss - m.hit) : round(b, m));
      // Who rushes comes along a lane, and reaches him a little later.
      const lane = m.at && (m.step ?? 0) > 3, q = angle(bearing(b, h) - b.face) / DEG, wide = dist(b) + b.r + h.r;
      if (lane && b.t < m.miss) { if (Math.cos(q) > 0 && Math.abs(Math.sin(q)) * wide < m.reach + 0.7 && Math.cos(q) * wide < m.step + m.at[1] + m.reach + 0.4) { const till = m.hit - b.t + Math.max(0, (Math.cos(q) * wide - m.at[1] - m.reach) / m.step * (m.to - m.from) - (m.hit - m.from)); if (!danger || till / b.pace < danger.left) danger = { b, m, left: till / b.pace, plan }; } continue; }
      const range = m.line ? true : m.at ? Math.hypot(spot(b, m).x - h.x, spot(b, m).z - h.z) < m.reach + 0.9 : dist(b) + b.r - (m.step ?? 0) < m.reach + 0.6;
      // Whoever knows the one who bears for all lets him have it.
      const lets = m.takes && m.grab && plan.know && h.load > 0; if (lets) continue;
      if (range && (!danger || left < danger.left)) danger = { b, m, left, plan };
    }
    const safe = !danger || danger.left > 0.95;
    // Tied, he strikes at the rope as soon as it is taut: whoever knows it at once, the others after a while.
    const tie = rope(h); if (tie && (tie.taut || tie.since < 0.3) && r() < 0.03 + 0.1 * p.knows && !(danger && danger.left < 0.5)) { w.heavy = true; f.step(w, orders); continue; }
    const over = f.field.lumps?.find((l) => !l.down && l.left < p.sees && Math.hypot(l.x - h.x, l.z - h.z) < l.r + h.r + 0.5);
    if (over && who !== 'masher' && !(danger && danger.left < 0.4)) go(bearing(over, h) / DEG);
    else if (danger && danger.plan.read && who !== 'masher') {
      const { b, m, left, plan } = danger, to = bearing(h, m.at ? spot(b, m) : b) / DEG;
      // Off the line, to the side on which he stands already.
      if (m.line) { const o = spot(b, { at: m.at }), q = angle(bearing(o, h) - b.face - m.path[0]), out = (b.face + m.path[0] + (q > 0 ? 90 : -90)) / DEG; if (left > 0.3) go(out); else if (left < 0.16 + plan.err && left > -0.12) { w.roll = true; go(out); } }
      else
      if (m.parry && !m.at && plan.know && dist(b) < 9) { if (left < 0.13 + plan.err && left > -0.05) { w.guard = true; w.guardPress = !held; } else if (dist(b) > 1) go(to, 0.3); }
      else if (left < 0.16 + plan.err && left > -0.12) { w.roll = true; const out = m.shape === 'burst' && !(m.at && m.step > 3); go(to + (out ? Math.PI : m.inner && dist(b) < 4 ? 0.2 : (r() < 0.5 ? 1 : -1) * 1.75)); }
      else if (m.at && m.step > 3) { if (b.t > m.lock - 0.1) go((b.face + (angle(bearing(b, h) - b.face) > 0 ? 90 : -90)) / DEG); }
      else if (left > 0.35 && m.shape === 'burst') go(to + Math.PI);
      // The hand comes slowly: a few steps to the side.
      else if (m.grab && m.turn < 100) go(to + 1.7);
    } else {
      const m = f.move(t), left = m ? (m.hit - t.t) / t.pace : 9, rest = m ? (m.free - t.t) / t.pace : 0;
      // The back of lead: whoever knows does not stand there.
      const plate = GREY[t.sort].plate?.back && t.stance !== 'open' && !(m && m.open) && Math.abs(angle(bearing(t, h) - t.face)) > 100;
      if (who === 'masher') { if (d > 1.3) go(a); else if (h.stamina > 5) w.light = true; }
      else {
        const one = h.fight.moves.light1, end = Math.max(one.tip ?? 0, one.point?.from ?? 0) - t.r - h.r, window = soft(t) || (t.stance === 'idle' && r() < 0.03 && !(shut(t) && who !== 'first'));
        // Two cuts and away: whoever knows it leaves the stone alone after that.
        if (t.stance !== 'act') cuts = 0;
        const stop = t.sort === 'tethered' && m?.id === 'stonefall' && t.t > m.miss && knowsStone && (cuts >= 2 || t.t > 2);
        if (h.hp < h.hpMax * 0.5 && h.drinks > 0 && safe && (d > 3.4 || (rest > 1.5 && t.t > (m?.miss ?? 9)))) w.drink = true;
        else if (h.hp < h.hpMax * 0.35 && h.drinks > 0 && d < 3.6 && !soft(t)) go(a + Math.PI);
        else if (stop) go(a + Math.PI);
        // Under the lead: he lets it come. On the stone that trembles: whoever is heavy stays on it.
        else if (t.hidden) { if (d > 4) go(a); }
        else if (m?.id === 'tremble' && h.load >= 2 && who !== 'first') { if (d > 0.3) go(a); }
        // A long weapon only does harm with its end: whoever knows that keeps so far away.
        else if (end > 0.5 && d < end && who !== 'first' && !(window && d > (one.tip ?? 0) - t.r - h.r)) go(a + Math.PI, 0.9);
        else if (d > Math.max(end + (window ? 0.35 : 0.7), window ? 1.3 : who === 'first' ? 1.6 : 2.0)) go(a, window ? 1 : 0.8);
        // From behind the raised shield, whenever the foe is within the end's reach and nothing that breaks a guard is coming.
        else if (process.env.POKE !== '0' && !window && !plate && who !== 'first' && h.fight.moves.poke && d < h.fight.moves.poke.reach - 0.35 && h.stamina > 55) { w.guard = true; if (held) w.light = true; }
        else if (window && !plate && h.stamina > 24) { w.light = true; if (h.busy === 'free') cuts++; }
        else if (plate) go(a + 1.7);
        else if (left < 9 && left > 0.2 && danger?.plan.greed && h.stamina > 24 && !shut(t)) w.light = true;
        else go(a + 1.6, 0.4);
      }
    }
    held = w.guard;
    if (watch) watch(f, pack, w);
    f.step(w, orders);
  }
  return { won: false, s: f.now, hp: f.hero.hp, drinks: f.hero.drinks, news: f.news };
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
      // Two blows of different foes must never bite together. `by` is who strikes: the foe that did it.
      for (const x of l) {
        let last = null;
        for (const e of x.news) {
          const foe = e.by && e.by.sort !== 'hero' && e.who.sort === 'hero' ? e.by : null;
          if (e.t === 'windup' && e.who.sort !== 'hero' && who === 'skilled') { seen[e.move] ??= {}; seen[e.move].begin = (seen[e.move].begin ?? 0) + 1; e.who.last = e.move; }
          if (e.t === 'windup' && e.who.sort !== 'hero') e.who.last = e.move;
          if (foe && ['hit', 'dodged', 'guarded', 'parried', 'caught'].includes(e.t)) {
            if (last && last.by !== foe && e.at2 - last.at2 < 0.35) seen.close = (seen.close ?? 0) + 1;
            seen.all = (seen.all ?? 0) + 1; last = e;
            if (who === 'skilled') { const k = foe.last; seen[k] ??= {}; seen[k][e.t] = (seen[k][e.t] ?? 0) + 1; }
          }
          if (who === 'skilled' && ['riposte', 'backstab', 'opened-up', 'bounced', 'guard-broken', 'tired'].includes(e.t)) seen['= ' + e.t] = { [name]: 0, ...seen['= ' + e.t] , ...{ [name]: (seen['= ' + e.t]?.[name] ?? 0) + 1 } };
        }
      }
    }
    console.log(line);
  }
  console.log(`blows of two foes within 0.35 s: ${seen.close ?? 0} of ${seen.all}`);
  delete seen.close; delete seen.all;
  for (const [k, v] of Object.entries(seen)) console.log('  skilled', k.padEnd(10), JSON.stringify(v));
}
