// Lets three kinds of players walk through the twelve stretches: node games/subgame/whose-face/check.mjs [runs]
// They see what a person sees, think every so often, sometimes choose badly, and buy skills between the stretches.
// It also proves that standing still never wins, and counts which faces are worn.
import { CLANS, COST, GATE, H, STAGES, Sim, clansOf, hated, hater, ownedAt } from './sim.ts';
const rng = (s) => () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
export const KINDS = { good: { think: 0.25, wrong: 0.05, flee: 0.92 }, usual: { think: 0.5, wrong: 0.16, flee: 0.7 }, clumsy: { think: 0.8, wrong: 0.3, flee: 0.45 } };
export function bot(kind, r) {
  let wait = 0, plan = { x: 0, y: 0 }, turn = r() < 0.5 ? 1 : -1, press = -1, dodge = {}, pause = 0;
  return (s, dt) => {
    const me = s.me, out = { x: 0, y: 0, one: false, two: false, act: false };
    if (s.open) { const dx = Math.abs(me.y - H) < 3 || Math.abs(me.x) < GATE * 0.6 ? -me.x : -me.x * 1.2; out.x = Math.max(-1, Math.min(1, dx)); out.y = Math.abs(me.x) < GATE * 0.8 || me.y < H - 2.5 ? 1 : 0; for (const k of s.rocks) if (!k.broken && Math.hypot(k.x - me.x, k.y - me.y) < k.r + 0.8) out.x += me.x > k.x ? 1 : -1; return out; }
    const foes = s.mobs.filter((m) => !m.mine && m.state !== 'leave'), hot = foes.filter((m) => s.hostile(m));
    if ((wait -= dt) <= 0) {
      wait = kind.think * (0.7 + r() * 0.6);
      // Which face is worth most now: friends near, those whom the friends hate near, haters bad.
      const worth = (f) => {
        if (!f) { const near = foes.filter((m) => Math.hypot(m.x - me.x, m.y - me.y) < 5).length; return (foes.length <= 2 ? 3 : 0) - near * 0.5 - s.deep * -0.02; }
        const c = clansOf(f), kin = s.mobs.filter((m) => c.includes(m.clan) && !m.boss && !m.villager && m.state !== 'leave'), n = Math.min(s.limit, kin.length), prey = foes.filter((m) => c.some((k) => hated(k, s.rev) === m.clan) || c.some((k) => hater(k, s.rev) === m.clan) || m.boss).length;
        const boss = foes.find((m) => m.boss === 'bull'); if (boss && c.includes('ox')) return -5;
        const near = kin.filter((m) => Math.hypot(m.x - me.x, m.y - me.y) < 7).length;
        return n * 1.6 + (n ? Math.min(prey, 6) * 0.7 : -1) + near * 0.3 - s.deep * (s.face === f ? 0.045 : 0.012);
      };
      const list = [null, ...s.faces.map((f, i) => (f && !s.lost[i] ? f : undefined))].filter((f) => f !== undefined), best = list.map((f) => [worth(f) + (f === s.face ? 1.2 : 0), f]).sort((a, b) => b[0] - a[0]);
      let want = best[0][1]; if (r() < kind.wrong && best.length > 1) want = best[1][1];
      if (s.deep > 84 && r() > kind.wrong) want = null;
      if (want !== s.face && s.stuck <= 0) press = want === null ? s.faces.indexOf(s.face) : s.faces.indexOf(want);
      // Where to go: towards what the friends can bite, or away from who is after us; with the own face straight to the weakest.
      const mine = s.mine.length, near = [...foes].sort((a, b) => Math.hypot(a.x - me.x, a.y - me.y) - Math.hypot(b.x - me.x, b.y - me.y));
      const prey = near.filter((m) => !s.kin(m) && (!s.face || s.hostile(m) || clansOf(s.face).some((c) => hated(c, s.rev) === m.clan) || m.boss))[0];
      const g = prey ?? near[0]; plan = { x: 0, y: 0 };
      if (g) { const dx = g.x - me.x, dy = g.y - me.y, d = Math.hypot(dx, dy) || 1, stay = s.face || s.finale ? 3 : 1.5; if (d > stay) plan = { x: dx / d, y: dy / d }; else plan = { x: (-dy / d) * turn * 0.9 - (dx / d) * (s.face ? 0.5 : 0), y: (dx / d) * turn * 0.9 - (dy / d) * (s.face ? 0.5 : 0) }; }
      if (r() < 0.1) turn = -turn;
      void mine;
    }
    if (press >= 0) { if (press === 0) out.one = true; else out.two = true; press = -1; }
    out.x = plan.x; out.y = plan.y;
    // Step aside from a lifted arm, if one notices it.
    for (const m of hot) if (m.state === 'wind' && m.foe === 0) { if (dodge[m.id] === undefined || dodge[m.id].t < s.time - 1.2) dodge[m.id] = { t: s.time, ok: r() < kind.flee, s: r() < 0.5 ? 1 : -1 }; const o = dodge[m.id]; if (o.ok && s.time - o.t > kind.think * 0.35 && Math.hypot(m.x - me.x, m.y - me.y) < m.k.reach + 1.5) { const dx = me.x - m.x, dy = me.y - m.y, d = Math.hypot(dx, dy) || 1; if (m.clan === 'crow' && !m.boss) { out.x = dx / d; out.y = dy / d; } else { out.x = (-dy / d) * o.s + (dx / d) * 0.3; out.y = (dx / d) * o.s + (dy / d) * 0.3; } } }
    if (s.stage.boss === 'bull' && s.field === 2 && hot.some((m) => m.boss)) { const b = hot.find((m) => m.boss); if (b.state !== 'wind' && b.state !== 'dash' && b.state !== 'stun') { const p = s.rocks.filter((k) => k.pillar && !k.broken).sort((a, c) => Math.hypot(a.x - me.x, a.y - me.y) - Math.hypot(c.x - me.x, c.y - me.y))[0]; if (p) { const a = Math.atan2(p.y - b.y, p.x - b.x), x = p.x + Math.cos(a) * 1.3, y = p.y + Math.sin(a) * 1.3, d = Math.hypot(x - me.x, y - me.y); if (d > 0.4) { out.x = (x - me.x) / d; out.y = (y - me.y) / d; } } } }
    for (const k of s.rocks) { const d = Math.hypot(k.x - me.x, k.y - me.y); if (!k.broken && d < k.r + 0.7) { out.x += ((me.x - k.x) / d) * 0.8 - ((me.y - k.y) / d) * 0.6; out.y += ((me.y - k.y) / d) * 0.8 + ((me.x - k.x) / d) * 0.6; } }
    if (Math.abs(me.x) > 5.8) out.x -= Math.sign(me.x) * 0.9; if (me.y < 2.2) out.y += 0.9; if (me.y > H - 2) out.y -= 0.9;
    const near = foes.some((m) => Math.hypot(m.x - me.x, m.y - me.y) < (s.face ? 6 : 1.75 + m.k.r)); out.act = near && r() < dt * (3 / kind.think);
    return out;
  };
}
/** Two faces that suit the signpost, as a person would choose: the more friends and quarrels the better. */
export function pick(n, r, kind, rev = false) {
  const st = STAGES[n], own = ownedAt(n).filter((f) => f !== st.gives || true), few = (c) => (st.mobs[c] ?? 0) + 2 * (st.elders?.[c] ?? 0);
  const v = own.map((f) => [clansOf(f).reduce((a, c) => a + Math.min(4, few(c)) + Math.min(8, few(hated(c, rev))) * 0.5, 0) * (clansOf(f).length > 1 ? 0.62 : 1) + r() * (1 + kind.wrong * 8), f]).sort((a, b) => b[0] - a[0]);
  return [v[0]?.[1] ?? null, v[1]?.[1] ?? null];
}
export function run(n, faces, skills, play, r, o = {}) { const s = new Sim(n, faces, skills, r, o), used = {}; let t = 0; while (!s.over && t < (o.max ?? 420)) { s.step(1 / 30, play(s, 1 / 30)); t += 1 / 30; const f = s.face ?? 'own'; used[f] = (used[f] ?? 0) + 1 / 30; o.watch?.(s); } return { won: s.over === 'won', t, cones: s.cones, walked: s.walked, hp: s.me.hp / s.me.max, field: s.field, used, s }; }

if (process.argv[1]?.endsWith('check.mjs')) {
  const N = Number(process.argv[2] ?? 60), only = process.argv[3]; let bad = 0; const r2 = (x, k = 1) => x.toFixed(k);
  for (const [name, kind] of Object.entries(KINDS)) {
    if (only && only !== name) continue;
    const tries = STAGES.map(() => 0), time = STAGES.map(() => 0), walk = STAGES.map(() => 0), cones = STAGES.map(() => 0), hp = STAGES.map(() => 0), used = {}; let stuck = 0, all = 0, left = 0;
    for (let i = 0; i < N; i++) {
      const r = rng(i * 7919 + 13), sk = { carve: 0, lacquer: 0, legs: 0 }; let purse = 0, crowd = 0, total = 0;
      for (let n = 0; n < 12; n++) {
        for (let k = 0; ; k++) {
          const o = run(n, pick(n, r, kind), sk, bot(kind, r), r, { crowd: Math.round(6 + (crowd / 96) * 8) }); tries[n]++; total += o.t + 25; for (const f in o.used) used[f] = (used[f] ?? 0) + o.used[f];
          purse += Math.round(o.cones * (o.won ? 1 : 0.7)); crowd = Math.min(96, crowd + o.walked);
          for (;;) { const can = ['carve', 'lacquer', 'legs'].filter((s) => COST[s][sk[s]] !== undefined && COST[s][sk[s]] <= purse); if (!can.length) break; can.sort((a, b) => sk[a] - sk[b] || r() - 0.5); purse -= COST[can[0]][sk[can[0]]]; sk[can[0]]++; }
          if (o.won) { time[n] += o.t; walk[n] += o.walked; cones[n] += o.cones; hp[n] += o.hp; break; }
          if (k > 24) { stuck++; break; }
        }
      }
      all += total; left += purse;
    }
    console.log(`${name}: ${r2(all / N / 60)} min, gave up ${stuck}, purse left ${Math.round(left / N)}`);
    console.log('  tries ', tries.map((x) => r2(x / N)).join(' ')); console.log('  sec   ', time.map((x) => Math.round(x / N)).join(' ')); console.log('  walked', walk.map((x) => r2(x / N)).join(' ')); console.log('  cones ', cones.map((x) => Math.round(x / N)).join(' ')); console.log('  hp    ', hp.map((x) => r2(x / N, 2)).join(' '));
    const sum = Object.values(used).reduce((a, b) => a + b, 0); console.log('  worn  ', Object.entries(used).map(([f, t]) => `${f} ${Math.round((t / sum) * 100)}%`).join(', '));
    if (stuck) bad++;
  }
  // Doing nothing: never a win, with no face or with any.
  for (let n = 0; n < 12; n++) for (const f of [null, ...ownedAt(n)]) for (let i = 0; i < 3; i++) { let first = true; const o = run(n, [f, null], { carve: 7, lacquer: 5, legs: 7 }, () => { const h = { x: 0, y: 0, one: first && !!f, two: false, act: false }; first = false; return h; }, rng(i + n * 31), { max: 240, crowd: 8 }); if (o.won) { bad++; console.log('FAULT standing still wins', n + 1, f); } }
  // Holding the button and the face, never walking away from the place where one starts.
  void CLANS; console.log(bad ? `${bad} FAULTS` : 'all right'); process.exitCode = bad ? 1 : 0;
}
