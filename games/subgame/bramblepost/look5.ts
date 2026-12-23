// Bramblepost, what is seen only in the last land: the root before the gate, the desk with its two stools, the Unopened with its
// arms, marks and thorns, the coming home, what the hall sounds like. The rules behind it are in heart.ts.

import type { Part, Thing } from '../../../engine/api/stage3d';
import { comeHome, HEART, heart, loose, type Arm, unread, wax, written } from './heart';
import { DESK, HALL } from './land5';
import type { Play } from './play';
import { show, soft, type Scene } from './scene';
import type { View } from './views';
import { ANSWERS5, HOME5 } from './words5';
import type { World } from './world';

const F = HALL.y, CREAM = '#f7ead0', DEG = 180 / Math.PI;

const ease = (t: number): number => { const k = Math.max(0, Math.min(1, t)); return k * k * (3 - 2 * k); };

export function view(s: Scene, w: World): View {
  const g = s.stage, h = w.hero, o = heart(w);
  // The root in the gate: it sinks a little with each of the three hearts.
  const root = loose(w) > 2 ? null : g.add(s.one('m5-root-c'), { x: 0, y: F - 0.3, z: 59.2, scale: 1.05 }); let sunk = loose(w) * 1.3;
  // The clock over the gate stands still until somebody has come.
  const hands = [1, 0.7].map((size, i) => g.add(s.one('m5-hand'), { x: 0, y: 26 + 9.6, z: 60 - 2.42 - i * 0.04, ry: 180, scale: size })); hands[0].rz = -120; hands[1].rz = 95; let clock = w.did('home5') ? 1 : 0;
  // Two stools at the desk, a lamp, and until the end letters on the second stool, as high as somebody who sits.
  const stool: Part[] = [{ kind: 'cylinder', radius: 0.26, height: 0.06, color: '#8a5a44', at: [0, 0.5, 0] }, ...[0, 1, 2].map((i): Part => ({ kind: 'cylinder', radius: 0.035, height: 0.5, color: '#6d4536', at: [Math.sin(i * 2.1) * 0.17, 0.25, Math.cos(i * 2.1) * 0.17] }))];
  g.model('stool', stool); g.add('stool', { x: DESK.x - 1, y: F, z: DESK.z + 0.9 }); g.add('stool', { x: DESK.x + 1.1, y: F, z: DESK.z - 0.6 });
  g.model('stack', Array.from({ length: 15 }, (_, i): Part => ({ kind: 'box', size: [0.4, 0.05, 0.28], color: i % 3 ? CREAM : '#e9d3ab', at: [Math.sin(i * 2) * 0.03, 0.56 + i * 0.056, Math.cos(i * 3) * 0.03], turn: [0, i * 31, 0] }))); const stack = g.add('stack', { x: DESK.x + 1.1, y: F, z: DESK.z - 0.6, visible: !w.did('home5') });
  g.model('desk-lamp', [{ kind: 'cylinder', radius: 0.13, height: 0.05, color: '#a07a3c', at: [0, 0.025, 0] }, { kind: 'cylinder', radius: 0.025, height: 0.42, color: '#a07a3c', at: [0, 0.23, 0] }, { kind: 'cylinder', radius: 0.21, top: 0.1, height: 0.2, color: '#d8b06a', at: [0, 0.5, 0] }, { kind: 'sphere', radius: 0.08, color: '#fff0b8', bright: true, at: [0, 0.38, 0] }]);
  const lamp = g.add('desk-lamp', { x: DESK.x, y: F + 1, z: DESK.z + 1 });
  g.model('bed', [{ kind: 'box', size: [1.3, 0.22, 2.1], color: '#a9743f', at: [0, 0.12, 0] }, { kind: 'box', size: [1.2, 0.16, 0.9], color: '#c08a4e', at: [0.03, 0.28, -0.4], turn: [4, 6, 0] }, { kind: 'box', size: [0.9, 0.16, 0.42], color: '#e8d9b8', at: [0, 0.3, 0.75], turn: [0, 4, 0] }]); g.add('bed', { x: -13, y: F, z: 113.6, ry: 96 });
  // A letter falls out of the pipe now and then, onto a pillow.
  g.model('drop', [{ kind: 'box', size: [0.34, 0.02, 0.24], color: CREAM, bright: true }]); const drop = g.add('drop', { visible: false }); let dropT = 0;

  // The Unopened: two arms, the letter in its vines, red marks where something is about to strike.
  const flat = (name: string, points: [number, number][]): void => g.model(name, [{ kind: 'plate', points, depth: 0.012, color: '#ff304886', bright: true }], 'clear');
  flat('mark-slam', [[-0.8, 0.8], [0.8, 0.8], [0.8, 7.6], [0, 8.6], [-0.8, 7.6]]); flat('mark-fan', [[0, 0], ...Array.from({ length: 21 }, (_, i): [number, number] => { const a = ((i / 20) * 156 - 78) / DEG; return [Math.sin(a) * 7, Math.cos(a) * 7]; })]);
  const marks = o.arms.map(() => g.add('mark-slam', { visible: false })), rounds = [0, 1, 2].map(() => ({ mark: g.add('warn-stomp', { visible: false }), it: g.add(s.one('m5-thorn'), { visible: false }) }));
  const arms = o.arms.map((a) => g.add('m5-arm', { x: a.x, y: F, z: a.z, ry: 180, visible: false }));
  const big = g.add('m5-heart', { x: HEART.x, y: F, z: HEART.z, ry: 180, visible: false }), letter = g.add(s.one('m5-letter'), { x: HEART.x, y: F + 1.5, z: HEART.z, ry: 180, scale: 1.5, visible: false }), odila = g.add('odila', { x: 0.6, y: F, z: 63.6, ry: 0, visible: false });
  let jerk = 0, stage = -1; const now = ['', '', ''];
  /** Starts a clip when what somebody does has changed; one that runs once stays at its end. */
  const act = (i: number, it: Thing, clip: string, loop: boolean, fade: number): void => { if (now[i] === clip) return; now[i] = clip; it.play(clip, { loop, fade, restart: true }); };

  const clipOf = (a: Arm): [string, boolean] => a.state === 'wind' ? ['wind-' + a.act, false] : a.state === 'idle' || a.state === 'lie' ? [a.state, true] : [a.state, false];
  const near = (): boolean => Math.hypot(h.x, h.z - 88) < 90;

  return {
    spark: 'm5-page', far: /^m5-(oldest|wall|arch|root-c|pillar)/,
    lit: (pane) => ({ 'm5-front': [...pane(6, 2.5, 2.06, 1.5, 2.2), ...pane(-6, 2.5, 2.06, 1.5, 2.2)] }),
    clip: (who, clip) => ('kind' in who && (who.kind === 'gull' || who.kind === 'owl') && clip === 'walk' ? 'fly' : null),
    plant(kind, r, long, bloom, roll) {
      if (!['grass', 'dry', 'wood', 'path'].includes(kind)) return null;
      if (bloom * 0.22 > r) return ['m5-loose', 0.5 + roll * 0.35];
      if (kind !== 'path' && long * 0.68 > r) return ['m5-grass', 1.1 + roll * 0.7];
      return kind !== 'path' && r > 0.965 ? ['m5-grass', 1 + roll * 0.5] : null;
    },
    update(dt) {
      const t = s.now, here = near();
      if (root) { const n = loose(w); sunk = Math.min(n > 2 ? 9 : n * 1.3, sunk + dt * 1.6); show(root, sunk < 8.6 && Math.hypot(h.x, h.z - 60) < 300 && s.seen(0, 60, 5)); root.y = F - 0.3 - sunk; }
      if (clock) { hands[0].rz -= dt * 6; hands[1].rz -= dt * 0.5; } for (const it of hands) show(it, Math.hypot(h.x, h.z - 60) < 160 && h.z < 62 && s.seen(0, 58, 3));
      show(lamp, here); dropT += dt; if (dropT > 3.4) dropT = 0; show(drop, here && dropT < 0.75); if (drop.visible) { drop.x = 11.6 - dropT * 0.9; drop.z = 82.2; drop.y = F + 1.3 - 2.2 * dropT * dropT * 0.8; drop.rx = dropT * 260; }
      // Arms and marks.
      o.arms.forEach((a, i) => {
        const it = arms[i]; show(it, a.state !== 'gone'); if (a.state === 'gone') now[i] = ''; else { it.ry = a.yaw; act(i, it, ...clipOf(a), a.state === 'slam' || a.state === 'sweep' ? 0.03 : 0.12); }
        const m = marks[i], on = a.state === 'wind'; show(m, on); if (on) { m.model(a.act === 'slam' ? 'mark-slam' : 'mark-fan'); m.x = a.x; m.z = a.z; m.y = F + 0.05 + i * 0.01; m.rx = 90; m.ry = a.yaw; m.scale(0.4 + 0.6 * Math.min(1, a.t / 0.85)); }
      });
      rounds.forEach((q, i) => { const p = o.thorns[i], wait = !!p && p.t > 0 && !p.struck, up = !!p && p.struck; if (wait && !q.mark.visible) { p.x = Math.max(-13, Math.min(13, h.x)); p.z = Math.max(86, Math.min(111, h.z)); } show(q.mark, wait); show(q.it, up); if (wait) { q.mark.x = p.x; q.mark.z = p.z; q.mark.y = F + 0.07; q.mark.rx = 90; q.mark.scale((1.7 / 3.7) * (0.4 + 0.6 * Math.min(1, p.t / 0.9))); } if (up) { q.it.x = p.x; q.it.z = p.z; q.it.y = F; q.it.scale(1, Math.max(0.02, Math.min(1, (p.t - 1.2) * 9) * Math.min(1, (2 - p.t) * 4)), 1); } });
      // The heart hangs, sinks, opens, lets go.
      const there = o.state !== 'gone' && w.did('jorun-2'); show(big, there && here); jerk = soft(jerk, 0, 9, dt);
      if (there) {
        const k = wax(w); if (k !== stage) { stage = k; for (let i = 0; i < 4; i++) big.show('wax-' + i, i === k); }
        big.rx = jerk * 6; act(2, big, o.state === 'hang' ? 'idle' : o.state === 'wind' ? 'wind-rain' : o.state, o.state === 'hang' || o.state === 'open', 0.12);
        // At the end the big letter grows small, and there hangs the one that was in it.
        big.scale(o.state === 'end' ? 1 - 0.75 * ease((o.t - 1.6) / 1.4) : 1);
      }
      const held = w.did('unopened') && !w.did('home5') && !o.seated; show(letter, here && held && s.seen(letter.x, letter.z, 2)); if (held) letter.y = F + 1.5 + Math.sin(t * 1.1) * 0.05;
    },
    tell(n, p) {
      const at = { x: n.x ?? h.x, z: n.z ?? h.z }, y = n.y ?? F, say = (k: string, v: number | string = ''): string => p.s.say(k, v);
      switch (n.name) {
        case 'gate': p.sound('fall', undefined, 1, 0.6); for (let i = -1; i < 2; i++) s.burst('dust', i * 2, F, 59, 2.4, 1.2); break;
        case 'wake': p.sound('groan', undefined, 1, 0.55); p.sound('horn', undefined, 0.5, 0.5); p.hud.tell(say('unopened'), 4); break;
        case 'grow': p.sound('groan', undefined, 0.8, 0.7); for (const a of o.arms) if (a.state === 'grow') s.burst('dust', a.x, F + 0.2, a.z, 2.2, 0.8); break;
        case 'armWarn': p.sound('groan', at, 0.8, 0.85); break;
        case 'armSlam': { p.sound('slam', undefined, 0.9, 0.8); const q = (n.n ?? 0) / DEG; for (let i = 1; i < 4; i++) s.burst('dust', at.x + Math.sin(q) * i * 2.4, F + 0.15, at.z + Math.cos(q) * i * 2.4, 1.3, 0.5); break; }
        case 'armSweep': p.sound('great', undefined, 0.9, 0.7); break;
        case 'armHit': p.sound('hit'); s.burst('spark', at.x, y, at.z, 1.1, 0.32); s.burst('leaves', at.x, y, at.z, 0.9, 0.5); break;
        case 'armGone': p.sound('fall', undefined, 1, 0.8); s.burst('leaves', at.x, y, at.z, 2.6, 0.9); s.burst('paper', at.x, y + 1, at.z, 1.6, 1); break;
        case 'rainWarn': p.sound('wind', undefined, 1, 0.7); break;
        case 'rain': p.sound('dodge', undefined, 0.8, 1.4); break;
        case 'thornWarn': p.sound('wind', undefined, 0.9, 1.2); break;
        case 'thorn': p.sound('crack', at, 0.7, 0.9); s.burst('dust', at.x, F + 0.1, at.z, 1.4, 0.4); break;
        case 'bow': p.sound('fall', undefined, 0.9, 0.6); p.sound('full', undefined, 0.8, 0.8); break;
        case 'waxHit': jerk = 1; p.sound('smash', undefined, 0.8, 1.15); s.burst('spark', at.x, y, at.z, 1.5, 0.35); break;
        case 'wax': p.sound('crack'); p.sound('find', undefined, 0.7); s.burst('paper', at.x, y, at.z, 2, 1); s.ring('wave', at.x, F + 0.2, at.z, 0, 5, 0.6); p.hud.tell(say(n.n! > 2 ? 'unopenedDone' : 'unopenedSeal'), 3.5); p.save(); break;
        case 'letGo': p.sound('healed'); for (let i = 0; i < 3; i++) s.burst('petal', HEART.x + (i - 1) * 3, F + 1, HEART.z, 1.4, 2); p.save(); break;
        case 'home': coming(p); break;
        case 'answers': reading(p); break;
        case 'theEnd': p.finish(); break;
      }
    },
  };

  /** Odila stands in the door; then the three of them at the desk. At "You are late" the first rose opens. */
  function coming(p: Play): void {
    h.put(-0.6, 69.5, F); h.yaw = 180; show(odila, true); odila.play('idle');
    const eye = p.eye; eye.talk = { x: 0.6, y: F, z: 64.6, yaw: 196 };
    p.act(HOME5.map(([who, en, ja, zh]) => [who, [en, ja, zh]]), (i) => {
      if (i === 1) { show(odila, false); comeHome(w); show(stack, false); h.put(DESK.x + 2.6, DESK.z + 1.4, F); h.yaw = 280; eye.talk = { x: DESK.x + 3.4, y: F, z: DESK.z - 2.2, yaw: 292 }; eye.behind(); eye.yaw = 292; }
      if (i === 3 || i === 4) hear(p, i === 3 ? 'letter' : 'page');
      if (i === 9) { w.mark('home5'); clock = 1; s.bloom(); p.sound('healed'); s.burst('petal', DESK.x, F + 1.6, DESK.z, 0.7, 2); p.hud.tell(p.s.say('bloom5'), 5); }
    }, () => { h.yaw = 280; p.save(); });
  }
  function hear(p: Play, name: string): void { p.sound(name); }
  function reading(p: Play): void {
    const left = unread(w), list = left.length ? left : written(w); if (!list.length) return;
    p.act(list.map((k) => ['', ANSWERS5[k], p.s.say('answer5', p.s.say(k))]), (i) => { w.mark('answer-' + list[i]); }, () => { p.hud.tell(p.s.say('answers5', written(w).filter((k) => w.did('answer-' + k)).length), 4); p.save(); });
  }
}
