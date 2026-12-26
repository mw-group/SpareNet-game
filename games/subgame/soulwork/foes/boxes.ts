// How the foes look while everything is made of plain blocks: pure data, and one function that reads it.
// A part turns round its joint `at` (measured from the joint of the part it hangs `on`, or from the feet) and its block
// lies at `mid` from that joint. x to its right, y up, z ahead; degrees; +x tips the upper end forward, +y turns to the
// right, +z leans to the left. The parts never share a face: every block stands at least 2 cm clear of or well inside its neighbour.
// Into a new pose it goes over from however it stands within 0.12 s. A pose `open2` stands for `open` in phase two.
// The boss loses lump1, lump2, lump3 with its first three pieces of lead.
// A pose is a row of keys in the seconds of its move (body.t); what a key does not name is back at rest there.

export interface Part { id: string; on?: string; at: [number, number, number]; size?: [number, number, number]; mid?: [number, number, number]; look: 'skin' | 'cloth' | 'lead' | 'stone' | 'iron' | 'face' }
/** r turns, m moves the joint, s stretches the block. */
export interface Put { r?: [number, number, number]; m?: [number, number, number]; s?: [number, number, number] }
export interface Key { t: number; p: Record<string, Put> }
export interface Figure { parts: Part[]; /** Straight pieces drawn anew each step between a point of one part and a point of another. */ ropes?: { from: string; a: [number, number, number]; to: string; b: [number, number, number]; thick: number }[]; poses: Record<string, Key[]>; /** Poses that repeat, with their length. */ loops: Record<string, number>; /** Which pose it stands and walks in, by phase. */ stand: string[]; walk: string[] }

const r = (x: number, y = 0, z = 0): Put => ({ r: [x, y, z] });
const m = (x: number, y: number, z: number, q: [number, number, number] = [0, 0, 0]): Put => ({ r: q, m: [x, y, z] });
const k = (t: number, p: Record<string, Put> = {}): Key => ({ t, p });

const tethered: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'skin' },
    { id: 'body', on: 'all', at: [0, 1.0, 0], size: [0.36, 0.62, 0.2], mid: [0, 0.2, 0], look: 'cloth' },
    { id: 'head', on: 'body', at: [0, 0.56, 0], size: [0.2, 0.26, 0.22], mid: [0, 0.16, 0], look: 'skin' },
    { id: 'armL', on: 'body', at: [-0.26, 0.44, 0], size: [0.1, 0.72, 0.1], mid: [0, -0.34, 0], look: 'skin' },
    { id: 'armR', on: 'body', at: [0.26, 0.44, 0], size: [0.1, 0.72, 0.1], mid: [0, -0.34, 0], look: 'skin' },
    { id: 'legL', on: 'body', at: [-0.1, -0.14, 0], size: [0.12, 0.76, 0.12], mid: [0, -0.4, 0], look: 'cloth' },
    { id: 'legR', on: 'body', at: [0.1, -0.14, 0], size: [0.12, 0.76, 0.12], mid: [0, -0.4, 0], look: 'cloth' },
    // The stone lies on the ground while it only drifts; the rope runs to it from the ankles (`ropes`).
    { id: 'stone', on: 'all', at: [0, -0.24, 0], size: [0.46, 0.46, 0.46], look: 'stone' },
  ],
  ropes: [{ from: 'legR', a: [0, -0.74, 0], to: 'stone', b: [0, 0.2, 0], thick: 0.05 }],
  stand: ['drift'], walk: ['drift'], loops: { drift: 3.2 },
  poses: {
    drift: [k(0, { body: r(8), armL: r(-14, 0, -10), armR: r(-14, 0, 10) }), k(1.6, { all: m(0, 0.1, 0), stone: m(0, -0.1, 0), body: r(4, 0, 4), armL: r(-24, 0, -18), armR: r(-24, 0, 18), legL: r(10), legR: r(16) }), k(3.2, { body: r(8), armL: r(-14, 0, -10), armR: r(-14, 0, 10) })],
    // Up, the stone behind its head, a still moment, then stone first to the ground.
    stonefall: [k(0), k(0.5, { all: m(0, 1.5, -0.2), body: r(-24), armL: r(-150, 0, -20), armR: r(-150, 0, 20), legL: r(40), legR: r(40), stone: m(0, 2.1, -0.95) }),
      k(0.8, { all: m(0, 1.6, -0.2), body: r(-30), armL: r(-165, 0, -20), armR: r(-165, 0, 20), legL: r(50), legR: r(50), stone: m(0, 2.3, -1.0) }),
      k(1.0, { all: m(0, -0.1, 0), body: r(70), armL: r(-90), armR: r(-90), legL: r(-20), legR: r(-8), stone: m(0, 0.0, 1.35) }),
      k(1.3, { all: m(0, -0.2, 0), body: r(82), armL: r(-60, 0, -30), armR: r(-60, 0, 30), legL: r(-30), legR: r(-14), stone: m(0, 0.0, 1.35) }),
      k(2.5, { all: m(0, -0.1, 0), body: r(74), armL: r(-70, 0, -24), armR: r(-70, 0, 24), legL: r(-24), legR: r(-20), stone: m(0, 0.0, 1.35) }), k(3.0)],
    // Draws the stone in close behind itself, then once round.
    ropewhirl: [k(0, { body: r(60), stone: m(0, 0, 1.2) }), k(0.36, { all: r(0, -70), body: r(-10, 0, 12), armL: r(-60, 0, -60), armR: r(-60, 0, 60), stone: m(0, 0.75, -1.0) }),
      k(0.5, { all: r(0, -40), body: r(0, 0, -14), armL: r(-20, 0, -90), armR: r(-20, 0, 90), stone: m(0, 0.8, 1.9) }),
      k(0.75, { all: r(0, 320), body: r(0, 0, -14), armL: r(-20, 0, -90), armR: r(-20, 0, 90), stone: m(0, 0.8, 1.9) }), k(1.0, { all: r(0, 360), body: r(30), stone: m(0, 0, 0.8) }), k(1.5, { all: r(0, 360) })],
    hurt: [k(0, { body: r(-34), armL: r(-50, 0, -40), armR: r(-50, 0, 40) }), k(0.6)],
    open: [k(0, { body: r(-50, 0, 20), armL: r(-70, 0, -60), armR: r(-70, 0, 60) }), k(1.9, { body: r(-40, 0, 14), armL: r(-60, 0, -50), armR: r(-60, 0, 50) }), k(2.2)],
    // The rope gives way: it is not laid down, it goes up.
    dead: [k(0, { body: r(-20) }), k(0.5, { all: m(0, 0.6, 0), body: r(-50), stone: m(0, -0.6, 0) }), k(3, { all: m(0, 9, 0), body: r(-80), armL: r(-170), armR: r(-170), stone: m(0, -9, 0) })],
  },
};

const leadback: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'skin' },
    { id: 'body', on: 'all', at: [0, 0.78, 0], size: [0.72, 0.66, 0.44], mid: [0, 0.3, 0], look: 'cloth' },
    { id: 'lead1', on: 'body', at: [0, 0.06, -0.34], size: [0.8, 0.3, 0.14], look: 'lead' },
    { id: 'lead2', on: 'body', at: [0, 0.4, -0.42], size: [0.98, 0.32, 0.16], look: 'lead' },
    { id: 'lead3', on: 'body', at: [0, 0.76, -0.36], size: [0.86, 0.34, 0.16], look: 'lead' },
    { id: 'head', on: 'body', at: [0, 0.58, 0.24], size: [0.24, 0.28, 0.26], mid: [0, 0.06, 0.12], look: 'skin' },
    { id: 'armL', on: 'body', at: [-0.46, 0.5, 0.05], size: [0.2, 0.86, 0.2], mid: [0, -0.4, 0], look: 'skin' },
    { id: 'armR', on: 'body', at: [0.46, 0.5, 0.05], size: [0.2, 0.86, 0.2], mid: [0, -0.4, 0], look: 'skin' },
    { id: 'fistL', on: 'armL', at: [0, -0.9, 0], size: [0.34, 0.3, 0.34], look: 'lead' },
    { id: 'fistR', on: 'armR', at: [0, -0.9, 0], size: [0.34, 0.3, 0.34], look: 'lead' },
    { id: 'legL', on: 'all', at: [-0.2, 0.76, 0], size: [0.24, 0.72, 0.26], mid: [0, -0.39, 0], look: 'cloth' },
    { id: 'legR', on: 'all', at: [0.2, 0.76, 0], size: [0.24, 0.72, 0.26], mid: [0, -0.39, 0], look: 'cloth' },
  ],
  stand: ['bent'], walk: ['trudge'], loops: { bent: 3, trudge: 1.6 },
  poses: {
    bent: [k(0, { body: r(36), head: r(-20), armL: r(-30), armR: r(-30) }), k(1.5, { body: r(41), head: r(-22), armL: r(-36), armR: r(-36) }), k(3, { body: r(36), head: r(-20), armL: r(-30), armR: r(-30) })],
    trudge: [k(0, { body: r(38, 0, 5), head: r(-20), armL: r(-50), armR: r(-14), legL: r(20), legR: r(-20) }), k(0.8, { body: r(38, 0, -5), head: r(-20), armL: r(-14), armR: r(-50), legL: r(-20), legR: r(20) }), k(1.6, { body: r(38, 0, 5), head: r(-20), armL: r(-50), armR: r(-14), legL: r(20), legR: r(-20) })],
    haul: [k(0, { body: r(36), armL: r(-30), armR: r(-30) }), k(0.6, { body: r(-14, 46), head: r(4, -40), armL: r(-150, 0, 20), armR: r(-165, 0, 10), legL: r(-24), legR: r(20) }), k(0.95, { body: r(-20, 56), head: r(4, -50), armL: r(-160, 0, 24), armR: r(-178, 0, 10), legL: r(-26), legR: r(24) }),
      k(1.15, { body: r(48, -22), head: r(-20), armL: r(-78), armR: r(-78), legL: r(26), legR: r(-30) }), k(1.3, { body: r(66, -40), head: r(-20), armL: r(-44), armR: r(-36), legL: r(26), legR: r(-30) }), k(1.8, { body: r(60, -30), armL: r(-44), armR: r(-36), legL: r(20), legR: r(-24) }), k(2.1, { body: r(36), armL: r(-30), armR: r(-30) })],
    // The knees go down first and both fists stand far out to one side: that is the difference to see.
    heave: [k(0, { body: r(36), armL: r(-30), armR: r(-30) }), k(0.6, { all: m(0, -0.16, 0), body: r(6, 66), head: r(4, -56), armL: r(-84, 0, 6), armR: r(-84, 0, -6), legL: r(-50), legR: r(30) }), k(1.35, { all: m(0, -0.22, 0), body: r(2, 88), head: r(4, -72), armL: r(-92, 0, 6), armR: r(-92, 0, -6), legL: r(-56), legR: r(36) }),
      k(1.65, { body: r(40, -30), head: r(-20), armL: r(-90, 0, 20), armR: r(-90, 0, -20), legL: r(26), legR: r(-34) }), k(1.8, { body: r(60, -64), head: r(-20), armL: r(-60, 0, 20), armR: r(-60, 0, -50), legL: r(26), legR: r(-34) }), k(2.3, { body: r(56, -50), armL: r(-50), armR: r(-40), legL: r(20), legR: r(-24) }), k(2.6, { body: r(36), armL: r(-30), armR: r(-30) })],
    topple: [k(0, { body: r(66, -30), armL: r(-44), armR: r(-36), legL: r(26), legR: r(-30) }), k(0.45, { all: m(0, 0.24, 0, [84, 0, 0]), body: r(6), head: r(-50), armL: r(-180, 0, -30), armR: r(-180, 0, 30), legL: r(6), legR: r(-6) }), k(1.4, { all: m(0, 0.24, 0, [84, 0, 0]), body: r(2), head: r(-34), armL: r(-176, 0, -50), armR: r(-176, 0, 50), legL: r(20), legR: r(-10) }),
      k(2.2, { all: m(0, 0.24, 0, [80, 0, 0]), body: r(8), head: r(-50), armL: r(-168, 0, -40), armR: r(-168, 0, 40) }), k(3, { body: r(36), armL: r(-30), armR: r(-30) })],
    backfall: [k(0, { body: r(36) }), k(0.6, { all: r(8), body: r(52), armL: r(-90), armR: r(-90), legL: r(-20), legR: r(-20) }), k(0.8, { all: m(0, 0.2, -0.3, [-78, 0, 0]), body: r(4), armL: r(-120, 0, -50), armR: r(-120, 0, 50), legL: r(-40), legR: r(-40) }), k(1.9, { all: m(0, 0.2, -0.3, [-76, 0, 0]), body: r(8), armL: r(-80, 0, -60), armR: r(-80, 0, 60), legL: r(-60), legR: r(-30) }), k(2.5, { body: r(36), armL: r(-30), armR: r(-30) })],
    shove: [k(0, { body: r(36) }), k(0.36, { body: r(16, -50), armL: r(-70, 0, -10), armR: r(20), legL: r(-16), legR: r(20) }), k(0.6, { body: r(44, 46), armL: r(-20), armR: r(-84), legL: r(24), legR: r(-26) }), k(0.8, { body: r(46, 40), armL: r(-20), armR: r(-70), legL: r(24), legR: r(-26) }), k(1.35, { body: r(36), armL: r(-30), armR: r(-30) })],
    hurt: [k(0, { body: r(4, 14), armL: r(10), armR: r(10) }), k(0.6, { body: r(36), armL: r(-30), armR: r(-30) })],
    open: [k(0, { body: r(-24, 20), armL: r(-60, 0, -60), armR: r(-60, 0, 60) }), k(1.9, { body: r(10), armL: r(-20, 0, -30), armR: r(-20, 0, 30) }), k(2.2, { body: r(36) })],
    dead: [k(0, { body: r(40) }), k(0.9, { all: m(0, 0.2, 0, [86, 0, 0]), body: r(4), armL: r(-180, 0, -20), armR: r(-180, 0, 20) }), k(3, { all: m(0, 0.16, 0, [88, 0, 0]), body: r(2), armL: r(-180, 0, -20), armR: r(-180, 0, 20) })],
  },
};

const hookarm: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'skin' },
    { id: 'body', on: 'all', at: [0, 1.0, 0], size: [0.4, 0.66, 0.24], mid: [0, 0.34, 0], look: 'cloth' },
    { id: 'head', on: 'body', at: [0, 0.7, 0.02], size: [0.2, 0.34, 0.24], mid: [0, 0.18, 0.02], look: 'face' },
    { id: 'armL', on: 'body', at: [-0.28, 0.58, 0], size: [0.12, 0.7, 0.12], mid: [0, -0.33, 0], look: 'cloth' },
    { id: 'armR', on: 'body', at: [0.28, 0.58, 0], size: [0.14, 0.8, 0.14], mid: [0, -0.38, 0], look: 'skin' },
    { id: 'foreR', on: 'armR', at: [0, -0.82, 0], size: [0.11, 0.86, 0.11], mid: [0, -0.42, 0], look: 'skin' },
    // The arm that is drawn out into a chain: one block that is stretched along its length.
    { id: 'chain', on: 'foreR', at: [0, -0.86, 0], size: [0.06, 0.1, 0.06], mid: [0, -0.05, 0], look: 'iron' },
    { id: 'hook', on: 'foreR', at: [0, -1.0, 0], size: [0.08, 0.34, 0.08], mid: [0, -0.1, 0], look: 'iron' },
    { id: 'barb', on: 'hook', at: [0, -0.28, 0], size: [0.1, 0.1, 0.36], mid: [0, 0, 0.16], look: 'iron' },
    { id: 'legL', on: 'all', at: [-0.12, 0.98, 0], size: [0.15, 0.94, 0.16], mid: [0, -0.5, 0], look: 'cloth' },
    { id: 'legR', on: 'all', at: [0.12, 0.98, 0], size: [0.15, 0.94, 0.16], mid: [0, -0.5, 0], look: 'cloth' },
  ],
  stand: ['wait'], walk: ['step'], loops: { wait: 3, step: 1.1 },
  poses: {
    wait: [k(0, { body: r(8), armR: r(-50), foreR: r(-60), armL: r(-20) }), k(1.5, { body: r(10), armR: r(-54), foreR: r(-64), armL: r(-24) }), k(3, { body: r(8), armR: r(-50), foreR: r(-60), armL: r(-20) })],
    step: [k(0, { body: r(10), armR: r(-50), foreR: r(-60), legL: r(24), legR: r(-24) }), k(0.55, { body: r(10), armR: r(-50), foreR: r(-60), legL: r(-24), legR: r(24) }), k(1.1, { body: r(10), armR: r(-50), foreR: r(-60), legL: r(24), legR: r(-24) })],
    // The long arm stands up and out to the side, the other one points at him; then a straight line.
    cast: [k(0, { body: r(8), armR: r(-50), foreR: r(-60) }), k(0.5, { body: r(-6, 14), head: r(0, -10), armR: r(0, 0, 118), foreR: r(0, 0, 16), armL: r(-88), legL: r(-22), legR: r(20) }), k(0.8, { body: r(-10, 18), head: r(0, -14), armR: r(8, 0, 126), foreR: r(0, 0, 22), armL: r(-92), legL: r(-24), legR: r(22) }),
      k(0.95, { body: r(14, -16), head: r(0, 14), armR: r(-98, 14, 0), foreR: r(0), armL: r(10), legL: r(-26), legR: r(24) }), k(1.18, { body: r(14, -16), head: r(0, 14), armR: r(-98, 14, 0), foreR: r(0), chain: { s: [1, 52, 1] }, hook: m(0, -5.1, 0), armL: r(20), legL: r(-30), legR: r(28) }),
      k(1.32, { body: r(10, -10), head: r(0, 8), armR: r(-98, 14, 0), foreR: r(0), chain: { s: [1, 8, 1] }, hook: m(0, -0.7, 0), armL: r(20), legL: r(-30), legR: r(28) }), k(2.0, { body: r(10, 20), armR: r(-60), foreR: r(-40), armL: r(-10) }), k(2.2, { body: r(8), armR: r(-50), foreR: r(-60) })],
    reap: [k(0, { body: r(10, -20), armR: r(-90), foreR: r(-20) }), k(0.42, { body: r(-10, 40), head: r(0, -30), armR: r(-185, 0, 14), foreR: r(-40), armL: r(-70), legL: r(-20), legR: r(20) }), k(0.62, { body: r(36, -10), armR: r(-100), foreR: r(-10), legL: r(-28), legR: r(26) }), k(0.8, { body: r(48, -24), armR: r(-104), foreR: r(-6), legL: r(-28), legR: r(26) }), k(1.3, { body: r(40, -20), armR: r(-96), foreR: r(-10) }), k(1.7, { body: r(8), armR: r(-50), foreR: r(-60) })],
    rake: [k(0, { body: r(8), armR: r(-50), foreR: r(-60) }), k(0.38, { body: r(4, 60), head: r(0, -44), armR: r(-80, 60, 0), foreR: r(-30), legL: r(-16), legR: r(16) }), k(0.55, { body: r(12, 10), armR: r(-88, 20, 0), foreR: r(-4), legL: r(-20), legR: r(18) }), k(0.72, { body: r(14, -60), head: r(0, 40), armR: r(-84, -30, 0), foreR: r(-10) }), k(1.0, { body: r(8), armR: r(-50), foreR: r(-60) })],
    rake2: [k(0, { body: r(14, -60), head: r(0, 40), armR: r(-84, -30, 0), foreR: r(-10) }), k(0.26, { body: r(10, -76), head: r(0, 54), armR: r(-84, -50, 0), foreR: r(-40), legL: r(16), legR: r(-16) }), k(0.42, { body: r(14, -10), armR: r(-90, 0, 0), foreR: r(-4), legL: r(18), legR: r(-20) }), k(0.6, { body: r(14, 66), head: r(0, -44), armR: r(-84, 50, 0), foreR: r(-10) }), k(1.1, { body: r(12, 40), armR: r(-60, 20, 0), foreR: r(-30) }), k(1.5, { body: r(8), armR: r(-50), foreR: r(-60) })],
    hurt: [k(0, { body: r(-26, 20), armR: r(-20), foreR: r(-20), armL: r(-60) }), k(0.6, { body: r(8), armR: r(-50), foreR: r(-60) })],
    // Its own hook has pulled it off its feet: down on one knee, the long arm on the ground.
    open: [k(0, { body: r(50, 20), armR: r(-122), foreR: r(0), legL: r(-40), legR: r(30) }), k(0.3, { all: m(0, -0.34, 0), body: r(58, 10), head: r(20), armR: r(-124), foreR: r(-6), legL: r(-70), legR: r(40) }), k(1.8, { all: m(0, -0.34, 0), body: r(52, 10), head: r(10), armR: r(-118), foreR: r(-6), legL: r(-70), legR: r(40) }), k(2.2, { body: r(8), armR: r(-50), foreR: r(-60) })],
    dead: [k(0, { body: r(20), armR: r(-80), foreR: r(-20) }), k(0.5, { all: m(0, -0.4, 0), body: r(30), armR: r(-90), foreR: r(-20), legL: r(-80), legR: r(-80) }), k(1.1, { all: m(0, 0.12, 0, [0, 0, 84]), body: r(20), head: r(20), armR: r(-60), foreR: r(-40), legL: r(-40), legR: r(-20) }), k(3, { all: m(0, 0.1, 0, [0, 0, 86]), body: r(20), head: r(20), armR: r(-60), foreR: r(-40), legL: r(-40), legR: r(-20) })],
  },
};

// Phase two: the belly is empty and hangs below it like a sack; the limbs trail.
const thin: Record<string, Put> = { belly: { s: [0.62, 0.8, 0.5] }, legL: r(24), legR: r(34), lump1: { s: [0, 0, 0] }, lump2: { s: [0, 0, 0] }, lump3: { s: [0, 0, 0] } };
/** The chest rides on the belly, however flat or tall that is just now. */
const f2 = (t: number, p: Record<string, Put>): Key => { const q = { ...thin, ...p }, y = 1.9 * (q.belly.s?.[1] ?? 1) - 1.77; return k(t, { ...q, chest: { ...q.chest, m: [0, y, 0] } }); };
const swallower: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'skin' },
    { id: 'belly', on: 'all', at: [0, 0.8, 0], size: [2.6, 2.0, 2.2], mid: [0, 0.9, 0.1], look: 'skin' },
    // Lead that shows through the skin; one of them goes with every loss.
    { id: 'lump1', on: 'belly', at: [0.7, 0.9, 1.2], size: [0.5, 0.42, 0.3], look: 'lead' },
    { id: 'lump2', on: 'belly', at: [-0.6, 0.5, 1.2], size: [0.42, 0.5, 0.3], look: 'lead' },
    { id: 'lump3', on: 'belly', at: [-0.1, 1.3, 1.2], size: [0.44, 0.36, 0.3], look: 'lead' },
    // Lies inside the belly until it is spat out.
    { id: 'spit1', on: 'belly', at: [0, 0.9, 0.1], size: [0.3, 0.3, 0.3], look: 'lead' },
    { id: 'spit2', on: 'belly', at: [0, 0.9, 0.1], size: [0.34, 0.26, 0.3], look: 'lead' },
    { id: 'spit3', on: 'belly', at: [0, 0.9, 0.1], size: [0.26, 0.34, 0.26], look: 'lead' },
    { id: 'spit4', on: 'belly', at: [0, 0.9, 0.1], size: [0.3, 0.3, 0.34], look: 'lead' },
    { id: 'chest', on: 'all', at: [0, 2.55, 0], size: [1.5, 0.8, 1.1], mid: [0, 0.32, 0], look: 'cloth' },
    { id: 'head', on: 'chest', at: [0, 0.74, 0.2], size: [0.62, 0.72, 0.62], mid: [0, 0.34, 0.1], look: 'skin' },
    { id: 'face', on: 'head', at: [0, 0.34, 0.43], size: [0.44, 0.44, 0.08], look: 'face' },
    { id: 'armL', on: 'chest', at: [-0.92, 0.5, 0], size: [0.44, 1.5, 0.44], mid: [0, -0.7, 0], look: 'skin' },
    { id: 'foreL', on: 'armL', at: [0, -1.44, 0], size: [0.36, 1.3, 0.36], mid: [0, -0.62, 0], look: 'skin' },
    { id: 'handL', on: 'foreL', at: [0, -1.4, 0], size: [0.6, 0.36, 0.6], look: 'skin' },
    { id: 'armR', on: 'chest', at: [0.92, 0.5, 0], size: [0.44, 1.5, 0.44], mid: [0, -0.7, 0], look: 'skin' },
    { id: 'foreR', on: 'armR', at: [0, -1.44, 0], size: [0.36, 1.3, 0.36], mid: [0, -0.62, 0], look: 'skin' },
    { id: 'handR', on: 'foreR', at: [0, -1.4, 0], size: [0.6, 0.36, 0.6], look: 'skin' },
    { id: 'legL', on: 'all', at: [-0.7, 0.9, 0], size: [0.7, 0.88, 0.8], mid: [0, -0.46, 0], look: 'skin' },
    { id: 'legR', on: 'all', at: [0.7, 0.9, 0], size: [0.7, 0.88, 0.8], mid: [0, -0.46, 0], look: 'skin' },
  ],
  stand: ['sit', 'float'], walk: ['waddle', 'float'], loops: { sit: 3.4, waddle: 1.8, float: 3.6, weigh: 4 },
  poses: {
    sit: [k(0, { armL: r(0, 0, -16), armR: r(0, 0, 16), foreL: r(-20), foreR: r(-20) }), k(1.7, { belly: { s: [1.04, 0.98, 1.05] }, chest: m(0, -0.04, 0), armL: r(0, 0, -20), armR: r(0, 0, 20), foreL: r(-24), foreR: r(-24) }), k(3.4, { armL: r(0, 0, -16), armR: r(0, 0, 16), foreL: r(-20), foreR: r(-20) })],
    // Before the fight: sits turned away from the door over a small empty scale.
    weigh: [k(0, { chest: r(26), head: r(26), armL: r(-60, 0, 12), foreL: r(-50), armR: r(-60, 0, -12), foreR: r(-50) }), k(2, { chest: r(28), head: r(32), armL: r(-58, 0, 12), foreL: r(-54), armR: r(-64, 0, -12), foreR: r(-46) }), k(4, { chest: r(26), head: r(26), armL: r(-60, 0, 12), foreL: r(-50), armR: r(-60, 0, -12), foreR: r(-50) })],
    waddle: [k(0, { all: r(0, 0, 5), armL: r(-20, 0, -18), armR: r(16, 0, 18), legL: r(-14), legR: r(14) }), k(0.9, { all: r(0, 0, -5), armL: r(16, 0, -18), armR: r(-20, 0, 18), legL: r(14), legR: r(-14) }), k(1.8, { all: r(0, 0, 5), armL: r(-20, 0, -18), armR: r(16, 0, 18), legL: r(-14), legR: r(14) })],
    bellyfall: [k(0), k(0.7, { all: r(-12), belly: { s: [0.96, 1.08, 0.98] }, chest: m(0, 0.2, 0, [-10, 0, 0]), armL: r(-170, 0, -20), armR: r(-170, 0, 20) }), k(1.1, { all: m(0, 0.15, -0.2, [-18, 0, 0]), belly: { s: [0.94, 1.1, 0.96] }, chest: m(0, 0.24, 0, [-12, 0, 0]), head: r(-16), armL: r(-176, 0, -26), armR: r(-176, 0, 26) }),
      k(1.35, { all: m(0, 0.95, 0.1, [78, 0, 0]), belly: { s: [1.1, 0.9, 1.05] }, armL: r(-150, 0, -40), armR: r(-150, 0, 40), legL: r(-30), legR: r(-30) }), k(2.6, { all: m(0, 0.95, 0.1, [76, 0, 0]), belly: { s: [1.08, 0.92, 1.05] }, head: r(-20), armL: r(-140, 0, -50), armR: r(-140, 0, 50), legL: r(-34), legR: r(-26) }), k(3.5)],
    armsweep: [k(0), k(0.6, { chest: r(4, 14), head: r(0, -10), armR: r(0, 0, 92), foreR: r(0, 0, 6), armL: r(-40, 0, -10) }), k(0.8, { chest: r(4, 26), head: r(0, -20), armR: r(6, 0, 98), foreR: r(0, 0, 8), armL: r(-40, 0, -10) }), k(0.95, { chest: r(16, 40), armR: r(-62, 0, 80), foreR: r(0) }), k(1.2, { chest: r(18, -62), head: r(0, 40), armR: r(-74, -20, 20), foreR: r(-6) }), k(1.9)],
    armback: [k(0, { chest: r(18, -62), head: r(0, 40), armR: r(-74, -20, 20) }), k(0.5, { chest: r(4, -14), head: r(0, 10), armL: r(0, 0, -92), foreL: r(0, 0, -6), armR: r(-30, 0, 20) }), k(0.66, { chest: r(4, -26), head: r(0, 20), armL: r(6, 0, -98), foreL: r(0, 0, -8), armR: r(-30, 0, 20) }), k(0.8, { chest: r(16, -40), armL: r(-62, 0, -80), foreL: r(0) }), k(1.05, { chest: r(18, 62), head: r(0, -40), armL: r(-74, 20, -20), foreL: r(-6) }), k(2.1)],
    stamp: [k(0), k(0.6, { all: m(0.2, 0.1, 0, [0, 0, -14]), legL: m(0, 0.7, 0.2, [-40, 0, 0]), armL: r(0, 0, -70), armR: r(0, 0, 60) }), k(0.9, { all: m(0.2, 0.14, 0, [0, 0, -17]), legL: m(0, 0.8, 0.2, [-44, 0, 0]), armL: r(0, 0, -76), armR: r(0, 0, 66) }), k(1.0, { all: r(0, 0, 4), belly: { s: [1.08, 0.92, 1.08] }, chest: m(0, -0.16, 0), armL: r(0, 0, -30), armR: r(0, 0, 30) }), k(2.0)],
    spew: [k(0), k(0.7, { belly: { s: [1.22, 1.02, 1.26] }, lump1: m(0.12, 0.1, 0.32), lump2: m(-0.1, 0.1, 0.32), lump3: m(0, 0.1, 0.32), chest: r(-16), head: r(-30), armL: r(40, 0, -44), armR: r(40, 0, 44) }), k(1.15, { belly: { s: [1.36, 1.1, 1.4] }, lump1: m(0.02, 0.4, 0.5), lump2: m(-0.02, 0.44, 0.5), lump3: m(0, 0.36, 0.5), chest: m(0, 0.3, 0, [-26, 0, 0]), head: r(-46), armL: r(54, 0, -56), armR: r(54, 0, 56) }),
      k(1.35, { belly: { s: [0.96, 1, 0.94] }, chest: r(40), head: r(10), armL: r(10, 0, -30), armR: r(10, 0, 30), spit1: m(-0.15, 2.5, 0.9), spit2: m(0.12, 2.5, 0.9), spit3: m(-0.05, 2.5, 0.9), spit4: m(0.16, 2.5, 0.9) }),
      k(1.52, { belly: { s: [0.92, 1, 0.92] }, chest: r(38), head: r(6), armL: r(10, 0, -30), armR: r(10, 0, 30), spit1: m(-0.55, 1.2, 2.6), spit2: m(0.25, 1.5, 3.1), spit3: m(-0.2, 1.8, 3.6), spit4: m(0.75, 1.9, 4.1) }),
      k(1.72, { belly: { s: [0.9, 1, 0.9] }, chest: r(36), head: r(4), armL: r(10, 0, -30), armR: r(10, 0, 30), spit1: { m: [-1.1, -1.54, 4.2], s: [1, 1, 1] }, spit2: { m: [0.5, -1.54, 5.2], s: [1, 1, 1] }, spit3: { m: [-0.4, -1.54, 6.4], s: [1, 1, 1] }, spit4: { m: [1.5, -1.54, 7.2], s: [1, 1, 1] } }),
      k(2.5, { belly: { s: [0.94, 1, 0.94] }, chest: r(20), armL: r(4, 0, -20), armR: r(4, 0, 20), spit1: { m: [-1.1, -1.54, 4.2], s: [1, 1, 1] }, spit2: { m: [0.5, -1.54, 5.2], s: [1, 1, 1] }, spit3: { m: [-0.4, -1.54, 6.4], s: [1, 1, 1] }, spit4: { m: [1.5, -1.54, 7.2], s: [1, 1, 1] } }), k(2.7, { spit1: { m: [-1.1, -1.54, 4.2], s: [0, 0, 0] }, spit2: { m: [0.5, -1.54, 5.2], s: [0, 0, 0] }, spit3: { m: [-0.4, -1.54, 6.4], s: [0, 0, 0] }, spit4: { m: [1.5, -1.54, 7.2], s: [0, 0, 0] } }), k(2.72, { spit1: { s: [0, 0, 0] }, spit2: { s: [0, 0, 0] }, spit3: { s: [0, 0, 0] }, spit4: { s: [0, 0, 0] } }), k(2.9)],
    // Both hands low and open, wide apart: whoever sees open hands steps aside.
    gulp: [k(0), k(0.6, { chest: r(18), armL: r(-40, 0, -74), armR: r(-40, 0, 74), foreL: r(-24), foreR: r(-24), head: r(-20) }), k(0.95, { all: m(0, 0, -0.2), chest: r(22), armL: r(-44, 0, -80), armR: r(-44, 0, 80), foreL: r(-24), foreR: r(-24), head: r(-24) }), k(1.2, { chest: r(34), armL: r(-74, 0, 14), armR: r(-74, 0, -14), foreL: r(-10), foreR: r(-10) }), k(1.9, { chest: r(26), armL: r(-90, 0, 18), armR: r(-90, 0, -18), foreL: r(-24), foreR: r(-24) }), k(2.7)],
    retch: [k(0), k(0.8, { chest: r(-20), head: r(-30), belly: { s: [1.14, 1, 1.16] }, lump1: m(0.06, 0, 0.2), lump2: m(-0.06, 0, 0.2), lump3: m(0, 0, 0.2), armL: r(0, 0, -36), armR: r(0, 0, 36), foreL: r(0, 0, 32), foreR: r(0, 0, -32) }), k(1.6, { all: r(10), chest: r(46), head: r(20), belly: { s: [0.9, 0.96, 0.86] }, armL: r(-40, 0, -10), armR: r(-40, 0, 10) }), k(2.6, { ...thin, all: r(6), chest: m(0, -0.25, 0, [40, 0, 0]), armL: r(-20, 0, -30), armR: r(-20, 0, 30) }), f2(3.4, { all: r(-10), chest: r(-10), armL: r(0, 0, -70), armR: r(0, 0, 70) }), f2(4, { armL: r(20, 0, -24), armR: r(20, 0, 24) })],
    float: [f2(0, { all: r(12), armL: r(24, 0, -24), armR: r(24, 0, 24) }), f2(1.8, { all: m(0, 0.24, 0, [8, 0, 4]), armL: r(34, 0, -34), armR: r(34, 0, 34) }), f2(3.6, { all: r(12), armL: r(24, 0, -24), armR: r(24, 0, 24) })],
    swoop: [f2(0, { all: r(12) }), f2(0.45, { all: m(0, 0.5, -0.4, [-26, 0, 0]), armL: r(50, 0, -60), armR: r(50, 0, 60) }), f2(0.66, { all: m(0, 0.55, -0.5, [-32, 0, 0]), armL: r(60, 0, -66), armR: r(60, 0, 66) }), f2(0.85, { all: m(0, -0.5, 0, [64, 0, 0]), head: r(-40), armL: r(-150, 0, -20), armR: r(-150, 0, 20) }), f2(1.2, { all: m(0, -0.5, 0, [60, 0, 0]), head: r(-36), armL: r(-130, 0, -36), armR: r(-130, 0, 36) }), f2(2.2, { all: r(12) })],
    drop: [f2(0, { all: r(12) }), f2(0.45, { all: m(0, 2.2, 0, [-10, 0, 0]), armL: r(-160, 0, -20), armR: r(-160, 0, 20) }), f2(1.45, { all: m(0, 4.2, 0, [6, 0, 0]), armL: r(-90, 0, -80), armR: r(-90, 0, 80) }), f2(1.6, { all: m(0, 2.6, 0), armL: r(-150, 0, -50), armR: r(-150, 0, 50) }), f2(1.75, { all: m(0, -1.4, 0), belly: { s: [0.9, 0.5, 0.8] }, armL: r(-60, 0, -70), armR: r(-60, 0, 70), legL: r(-60), legR: r(-60) }), f2(3.2, { all: m(0, -1.3, 0, [10, 0, 0]), belly: { s: [0.86, 0.54, 0.76] }, head: r(24), armL: r(-40, 0, -60), armR: r(-40, 0, 60), legL: r(-60), legR: r(-60) }), f2(3.9, { all: r(12) })],
    slap: [f2(0, { all: r(12) }), f2(0.36, { chest: r(0, 50), head: r(0, -36), armR: r(-60, 0, 90), foreR: r(-40) }), f2(0.55, { chest: r(14, 20), armR: r(-84, 0, 40), foreR: r(0) }), f2(0.72, { chest: r(16, -46), armR: r(-80, -10, 0), foreR: r(-10) }), f2(1.05, { all: r(12) })],
    slap2: [f2(0, { chest: r(16, -46), armR: r(-80, -10, 0) }), f2(0.3, { chest: r(0, -56), head: r(0, 40), armL: r(-60, 0, -90), foreL: r(-40) }), f2(0.5, { chest: r(14, -20), armL: r(-84, 0, -40), foreL: r(0) }), f2(0.66, { chest: r(16, 46), armL: r(-80, 10, 0), foreL: r(-10) }), f2(1.0, { all: r(12) })],
    slap3: [f2(0, { chest: r(16, 46) }), f2(0.4, { all: m(0, 0.3, -0.2, [-20, 0, 0]), armL: r(-170, 0, -16), armR: r(-170, 0, 16) }), f2(0.7, { all: m(0, 0.4, -0.3, [-26, 0, 0]), armL: r(-178, 0, -16), armR: r(-178, 0, 16) }), f2(0.85, { all: m(0, -0.2, 0.2, [34, 0, 0]), armL: r(-100), armR: r(-100) }), f2(1.05, { all: m(0, -0.4, 0.2, [44, 0, 0]), armL: r(-104), armR: r(-104) }), f2(1.8, { all: m(0, -0.4, 0.1, [36, 0, 0]), armL: r(-92, 0, -14), armR: r(-92, 0, 14) }), f2(2.3, { all: r(12) })],
    // Draws itself in thin, then the empty skin flies out all round.
    billow: [f2(0, { all: r(12) }), f2(0.5, { all: m(0, 0.2, 0, [0, -60, 0]), belly: { s: [0.4, 1.1, 0.34] }, armL: r(0, 0, 24), armR: r(0, 0, -24), foreL: r(-70), foreR: r(-70) }), f2(0.75, { all: m(0, 0.26, 0, [0, -76, 0]), belly: { s: [0.36, 1.14, 0.3] }, armL: r(0, 0, 28), armR: r(0, 0, -28), foreL: r(-76), foreR: r(-76) }), f2(0.9, { all: r(0, 0), belly: { s: [1.3, 0.6, 1.3] }, armL: r(0, 0, -88), armR: r(0, 0, 88) }), f2(1.15, { all: r(0, 180), belly: { s: [1.36, 0.56, 1.36] }, armL: r(0, 0, -90), armR: r(0, 0, 90) }), f2(1.7, { all: m(0, -0.3, 0, [0, 330, 0]), armL: r(0, 0, -50), armR: r(0, 0, 50) }), f2(2.2, { all: r(12, 360) })],
    open: [k(0, { all: r(-14), chest: r(-12), armL: r(-20, 0, -70), armR: r(-20, 0, 70) }), k(0.5, { all: m(0, -0.3, 0), chest: r(36), head: r(30), armL: r(-20, 0, -14), armR: r(-20, 0, 14) }), k(1.8, { all: m(0, -0.3, 0), chest: r(32), head: r(24), armL: r(-20, 0, -14), armR: r(-20, 0, 14) }), k(2.2)],
    open2: [f2(0, { all: r(-24), armL: r(-20, 0, -80), armR: r(-20, 0, 80) }), f2(0.5, { all: m(0, -1.1, 0, [20, 0, 0]), chest: r(20), head: r(26), armL: r(-50, 0, -40), armR: r(-50, 0, 40), legL: r(-60), legR: r(-60) }), f2(1.8, { all: m(0, -1.1, 0, [16, 0, 0]), chest: r(20), head: r(20), armL: r(-46, 0, -40), armR: r(-46, 0, 40), legL: r(-60), legR: r(-60) }), f2(2.2, { all: r(12) })],
    // What is left weighs nothing: it sinks after all, slowly, because the weight has gone back to its owners.
    dead: [f2(0, { all: r(-20) }), f2(1.2, { all: m(0, 0.8, 0, [-30, 0, 0]), armL: r(-150, 0, -30), armR: r(-150, 0, 30) }), f2(4, { all: m(0, -0.9, 0, [-80, 0, 0]), belly: { s: [0.7, 0.8, 0.14] }, spit1: { s: [0, 0, 0] }, spit2: { s: [0, 0, 0] }, spit3: { s: [0, 0, 0] }, spit4: { s: [0, 0, 0] }, armL: r(-170, 0, -40), armR: r(-170, 0, 40) })],
  },
};

// ───────── The second area ─────────

// Doors: the left one opens with -y, the right one with +y. The hands lie inside, drawn together, until they come out.
const inside: Record<string, Put> = { armL: { r: [-90, 0, 0], s: [1, 0.2, 1] }, armR: { r: [-90, 0, 0], s: [1, 0.2, 1] }, palmL: { s: [0, 0, 0] }, palmR: { s: [0, 0, 0] } };
const w = (t: number, p: Record<string, Put> = {}, open: [number, number] = [0, 14]): Key => k(t, { ...inside, doorL: r(0, -open[0]), doorR: r(0, open[1]), ...p });
/** Both hands this far out of the dark, and this far apart. */
const hands = (out: number, wide: number, turn = 0): Record<string, Put> => ({ armL: { r: [-90, -wide, 0], s: [1, out, 1] }, armR: { r: [-90, wide, 0], s: [1, out, 1] }, palmL: { m: [0, -out, 0], r: [turn, 0, 0] }, palmR: { m: [0, -out, 0], r: [turn, 0, 0] } });
const shutin: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'cloth' },
    { id: 'case', on: 'all', at: [0, 0.12, 0], look: 'cloth' },
    { id: 'back', on: 'case', at: [0, 0.98, -0.32], size: [1.12, 1.9, 0.07], look: 'cloth' }, { id: 'sideL', on: 'case', at: [-0.56, 0.98, 0], size: [0.07, 1.9, 0.6], look: 'cloth' }, { id: 'sideR', on: 'case', at: [0.56, 0.98, 0], size: [0.07, 1.9, 0.6], look: 'cloth' },
    { id: 'top', on: 'case', at: [0, 1.96, 0], size: [1.3, 0.1, 0.78], look: 'cloth' }, { id: 'base', on: 'case', at: [0, 0.02, 0], size: [1.24, 0.12, 0.72], look: 'cloth' },
    { id: 'dark', on: 'case', at: [0, 0.98, -0.1], size: [1.0, 1.8, 0.3], look: 'lead' }, { id: 'face', on: 'case', at: [0, 1.42, 0.08], size: [0.24, 0.32, 0.08], look: 'face' },
    { id: 'doorL', on: 'case', at: [-0.55, 0.08, 0.34], size: [0.52, 1.8, 0.05], mid: [0.27, 0.9, 0], look: 'cloth' }, { id: 'doorR', on: 'case', at: [0.55, 0.08, 0.34], size: [0.52, 1.8, 0.05], mid: [-0.27, 0.9, 0], look: 'cloth' },
    { id: 'armL', on: 'case', at: [-0.24, 1.1, 0.05], size: [0.11, 1, 0.11], mid: [0, -0.5, 0], look: 'skin' }, { id: 'armR', on: 'case', at: [0.24, 1.1, 0.05], size: [0.11, 1, 0.11], mid: [0, -0.5, 0], look: 'skin' },
    { id: 'palmL', on: 'armL', at: [0, 0, 0], size: [0.24, 0.3, 0.12], look: 'skin' }, { id: 'palmR', on: 'armR', at: [0, 0, 0], size: [0.24, 0.3, 0.12], look: 'skin' },
    { id: 'legL', on: 'all', at: [-0.36, 0.14, 0], size: [0.18, 0.16, 0.3], mid: [0, -0.07, 0], look: 'skin' }, { id: 'legR', on: 'all', at: [0.36, 0.14, 0], size: [0.18, 0.16, 0.3], mid: [0, -0.07, 0], look: 'skin' },
  ],
  stand: ['stands'], walk: ['shuffle'], loops: { stands: 3, shuffle: 1.2, wait: 5 },
  poses: {
    wait: [w(0), w(2.4, {}, [0, 20]), w(5)],
    stands: [w(0, {}, [0, 18]), w(1.5, { case: r(0, 0, 1.5) }, [0, 26]), w(3, {}, [0, 18])],
    shuffle: [w(0, { case: r(0, 9, 5), legL: m(0, 0, 0.12), legR: m(0, 0.1, -0.1) }), w(0.6, { case: r(0, -9, -5), legL: m(0, 0.1, -0.1), legR: m(0, 0, 0.12) }), w(1.2, { case: r(0, 9, 5), legL: m(0, 0, 0.12), legR: m(0, 0.1, -0.1) })],
    gulp: [w(0), w(0.35, { case: r(-4) }, [70, 74]), w(0.85, { case: r(-8), ...hands(0.55, 24) }, [122, 122]), w(1.02, { case: r(-9), ...hands(0.6, 26) }, [128, 128]), w(1.15, { case: r(7), ...hands(1.9, 12) }, [116, 116]), w(1.32, { case: r(8), ...hands(2.0, 4) }, [110, 110]), w(1.7, { case: r(2), ...hands(0.8, 2) }, [80, 80]), w(2.25, { ...hands(0.4, 2) }, [70, 70]), w(2.6)],
    slam: [w(0), w(0.42, { case: r(0, 26) }, [0, 40]), w(0.55, { case: r(0, 30) }, [0, 46]), w(0.64, { case: r(4, -8) }, [0, 120]), w(0.8, { case: r(5, -34) }, [0, 158]), w(1.2, { case: r(2, -20) }, [0, 140]), w(1.5)],
    tip: [w(0), w(0.6, { all: m(0, 0.1, -0.1, [-16, 0, 0]) }, [0, 0]), w(1.05, { all: m(0, 0.14, -0.16, [-22, 0, 0]) }, [0, 0]), w(1.3, { all: m(0, 0.36, 0.3, [84, 0, 0]) }, [0, 0]), w(1.9, { all: m(0, 0.36, 0.3, [84, 0, 0]), legL: r(-30), legR: r(20) }, [30, 30]), w(2.6, { all: m(0, 0.3, 0.2, [60, 0, 0]), legL: r(20), legR: r(-30) }, [40, 40]), w(3.1)],
    fall: [w(0), w(0.35, { all: r(16) }, [0, 0]), w(0.65, { all: m(0, 0.36, 0.3, [86, 0, 0]) }, [0, 0]), w(1.6, { all: m(0, 0.36, 0.3, [84, 5, 0]), legL: r(-40), legR: r(30) }, [20, 20]), w(2.6, { all: m(0, 0.36, 0.3, [84, -5, 0]), legL: r(30), legR: r(-40) }, [26, 26]), w(3.3, { all: m(0, 0.3, 0.2, [56, 0, 0]), ...hands(0.5, 20) }, [90, 90]), w(4)],
    whirl: [w(0), w(0.5, { case: r(0, 50) }, [20, 20]), w(0.68, { case: r(0, 62) }, [24, 24]), w(0.75, { case: r(0, 30) }, [96, 96]), w(1.0, { case: r(0, -300) }, [110, 110]), w(1.3, { case: r(0, -360) }, [70, 70]), w(1.9, { case: r(0, -360) })],
    hurt: [w(0, { case: r(-14, 10) }, [30, 60]), w(0.6)],
    open: [w(0, { case: r(-20, 0, 6) }, [120, 130]), w(0.4, { case: r(6), ...hands(0.5, 10, 20) }, [140, 140]), w(1.8, { case: r(8), ...hands(0.5, 10, 20) }, [134, 134]), w(2.2)],
    dead: [w(0, { case: r(-8) }, [100, 100]), w(0.8, { all: m(0, 0.36, 0, [-86, 0, 0]) }, [140, 140]), w(3, { all: m(0, 0.36, 0, [-88, 0, 0]) }, [160, 160])],
  },
};

const both = (x: number, wide: number, fore = 0): Record<string, Put> => ({ armL: r(x, 0, -wide), armR: r(x, 0, wide), foreL: r(fore), foreR: r(fore) });
const catcher: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'cloth' },
    { id: 'body', on: 'all', at: [0, 1.0, 0], size: [0.46, 0.8, 0.28], mid: [0, 0.4, 0], look: 'cloth' },
    // The head lies folded back between the shoulders: it has looked up for too long.
    { id: 'head', on: 'body', at: [0, 0.8, -0.1], size: [0.26, 0.42, 0.26], mid: [0, 0.2, 0], look: 'face' },
    { id: 'armL', on: 'body', at: [-0.32, 0.7, 0], size: [0.15, 1.0, 0.15], mid: [0, -0.48, 0], look: 'skin' }, { id: 'armR', on: 'body', at: [0.32, 0.7, 0], size: [0.15, 1.0, 0.15], mid: [0, -0.48, 0], look: 'skin' },
    { id: 'foreL', on: 'armL', at: [0, -0.98, 0], size: [0.13, 1.0, 0.13], mid: [0, -0.48, 0], look: 'skin' }, { id: 'foreR', on: 'armR', at: [0, -0.98, 0], size: [0.13, 1.0, 0.13], mid: [0, -0.48, 0], look: 'skin' },
    { id: 'palmL', on: 'foreL', at: [0, -1.05, 0], size: [0.36, 0.36, 0.1], look: 'skin' }, { id: 'palmR', on: 'foreR', at: [0, -1.05, 0], size: [0.36, 0.36, 0.1], look: 'skin' },
    { id: 'legL', on: 'all', at: [-0.14, 1.0, 0], size: [0.18, 0.96, 0.2], mid: [0, -0.5, 0], look: 'cloth' }, { id: 'legR', on: 'all', at: [0.14, 1.0, 0], size: [0.18, 0.96, 0.2], mid: [0, -0.5, 0], look: 'cloth' },
  ],
  stand: ['listen'], walk: ['walk'], loops: { listen: 3.6, walk: 1.4 },
  poses: {
    listen: [k(0, { body: r(10), head: r(-86), ...both(-26, 16, -30) }), k(1.8, { body: r(8, 8), head: r(-90, 14), ...both(-32, 20, -36) }), k(3.6, { body: r(10), head: r(-86), ...both(-26, 16, -30) })],
    walk: [k(0, { body: r(14, 6), head: r(-88), ...both(-40, 14, -30), legL: r(24), legR: r(-24) }), k(0.7, { body: r(14, -6), head: r(-88), ...both(-40, 14, -30), legL: r(-24), legR: r(24) }), k(1.4, { body: r(14, 6), head: r(-88), ...both(-40, 14, -30), legL: r(24), legR: r(-24) })],
    catch: [k(0, { body: r(10), head: r(-86), ...both(-26, 16, -30) }), k(0.55, { all: m(0, -0.12, -0.15), body: r(-14), head: r(-60), ...both(-30, 96, -8), legL: r(-26), legR: r(18) }), k(0.82, { all: m(0, -0.2, -0.2), body: r(-18), head: r(-56), ...both(-36, 104, -8), legL: r(-32), legR: r(22) }),
      k(1.0, { body: r(40), head: r(-70), ...both(-110, 40, -4), legL: r(-40), legR: r(40) }), k(1.2, { all: m(0, -0.3, 0), body: r(56), head: r(-70), ...both(-124, -8, -20), legL: r(-50), legR: r(46) }), k(2.0, { body: r(20), head: r(-80), ...both(-60, 0, -70) })],
    crush: [k(0, { all: m(0, -0.3, 0), body: r(50), head: r(-50), ...both(-110, -10, -50), legL: r(-50), legR: r(46) }), k(0.5, { body: r(16), head: r(10), ...both(-78, -14, -78) }), k(1.3, { body: r(20, 8), head: r(24), ...both(-78, -18, -84) }), k(1.9, { body: r(10), head: r(-86), ...both(-26, 16, -30) })],
    // It looks for once: at its two empty hands.
    missed: [k(0, { all: m(0, -0.3, 0), body: r(56), head: r(-60), ...both(-124, -8, -20), legL: r(-50), legR: r(46) }), k(0.6, { body: r(8), head: r(24), ...both(-40, 6, -96) }), k(1.7, { body: r(12), head: r(34), ...both(-44, 4, -104) }), k(2.5, { body: r(10), head: r(20), ...both(-40, 6, -96) }), k(3, { body: r(10), head: r(-86), ...both(-26, 16, -30) })],
    sweep: [k(0, { body: r(10), head: r(-86) }), k(0.45, { body: r(6, 70), head: r(-80), armR: r(-70, 40, 20), foreR: r(-6), armL: r(-40, 0, -30), legL: r(-16), legR: r(16) }), k(0.62, { body: r(6, 80), head: r(-80), armR: r(-74, 46, 20), foreR: r(-6), armL: r(-40, 0, -30), legL: r(-20), legR: r(18) }), k(0.74, { body: r(12, 50), head: r(-80), armR: r(-88, 20, 0), foreR: r(0) }), k(0.98, { body: r(14, -80), head: r(-80), armR: r(-88, -20, 0), foreR: r(-4) }), k(1.3, { body: r(12, -70), head: r(-84), armR: r(-70), foreR: r(-20) }), k(1.7, { body: r(10), head: r(-86), ...both(-26, 16, -30) })],
    hurt: [k(0, { body: r(-24, 14), head: r(-70), ...both(-40, 40, -20) }), k(0.6, { body: r(10), head: r(-86), ...both(-26, 16, -30) })],
    open: [k(0, { body: r(-30), head: r(-80), ...both(-20, 80, -10) }), k(0.4, { all: m(0, -0.4, 0), body: r(34), head: r(-40), ...both(-40, 20, -30), legL: r(-80), legR: r(30) }), k(1.8, { all: m(0, -0.4, 0), body: r(30), head: r(-40), ...both(-36, 20, -30), legL: r(-80), legR: r(30) }), k(2.2, { body: r(10), head: r(-86) })],
    dead: [k(0, { body: r(-10), head: r(-80), ...both(-90, 20, -20) }), k(0.9, { all: m(0, 0.14, 0, [-84, 0, 0]), head: r(-10), ...both(-24, 76, -10) }), k(3, { all: m(0, 0.12, 0, [-88, 0, 0]), head: r(0), ...both(-6, 88, -4) })],
  },
};

const gone: Put = { s: [0, 0, 0] };
/** The thing leaves its hand over the shoulder at 0.5 and comes down `far` behind it at 0.9. */
const throws = (far: number): Key[] => {
  const arc = (q: number): Put => m(0, 1.3 + 4.6 * q * (1 - q) + (0.12 - 1.3) * q, -0.4 - (far - 0.4) * q, [q * 400, 0, q * 200]);
  return [k(0, { body: r(56), armL: r(-70), armR: r(-70), thing: gone }), k(0.3, { body: r(66), armL: r(-84), armR: r(-84), thing: { m: [0, 0.2, 0.55], s: [0.6, 0.6, 0.6] } }), k(0.5, { body: r(-6), armL: r(-190, 0, -10), armR: r(-190, 0, 10), thing: arc(0) }), k(0.6, { body: r(-14), armL: r(-200, 0, -16), armR: r(-200, 0, 16), thing: arc(0.25) }), k(0.7, { body: r(-14), armL: r(-190, 0, -16), armR: r(-190, 0, 16), thing: arc(0.5) }), k(0.8, { body: r(4), armL: r(-120), armR: r(-120), thing: arc(0.75) }), k(0.9, { body: r(20), armL: r(-90), armR: r(-90), thing: arc(1) }), k(1.3, { body: r(50), armL: r(-70), armR: r(-70), thing: arc(1) }), k(1.34, { body: r(52), armL: r(-70), armR: r(-70), thing: { ...arc(1), s: [0, 0, 0] } }), k(1.5, { body: r(56), armL: r(-70), armR: r(-70), thing: gone })];
};
const rm = (t: number, p: Record<string, Put> = {}): Key => k(t, { thing: gone, ...p });
const rummager: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'cloth' },
    { id: 'body', on: 'all', at: [0, 0.46, 0], size: [0.34, 0.5, 0.26], mid: [0, 0.22, 0], look: 'cloth' },
    { id: 'head', on: 'body', at: [0, 0.48, 0.06], size: [0.22, 0.22, 0.24], mid: [0, 0.08, 0.04], look: 'skin' },
    { id: 'pack', on: 'body', at: [0, 0.3, -0.16], size: [0.74, 0.7, 0.62], mid: [0, 0.1, -0.3], look: 'stone' },
    { id: 'armL', on: 'body', at: [-0.2, 0.4, 0.04], size: [0.1, 0.56, 0.1], mid: [0, -0.27, 0], look: 'skin' }, { id: 'armR', on: 'body', at: [0.2, 0.4, 0.04], size: [0.1, 0.56, 0.1], mid: [0, -0.27, 0], look: 'skin' },
    { id: 'legL', on: 'all', at: [-0.1, 0.46, 0], size: [0.13, 0.44, 0.15], mid: [0, -0.23, 0], look: 'skin' }, { id: 'legR', on: 'all', at: [0.1, 0.46, 0], size: [0.13, 0.44, 0.15], mid: [0, -0.23, 0], look: 'skin' },
    { id: 'thing', on: 'all', at: [0, 0, 0], size: [0.4, 0.3, 0.34], look: 'iron' },
  ],
  stand: ['rummage', 'laden'], walk: ['run', 'heavy'], loops: { rummage: 1.4, run: 0.6, laden: 2, heavy: 1.4 },
  poses: {
    rummage: [rm(0, { body: r(60), armL: r(-90), armR: r(-50) }), rm(0.7, { body: r(56, 8), armL: r(-50), armR: r(-90) }), rm(1.4, { body: r(60), armL: r(-90), armR: r(-50) })],
    run: [rm(0, { body: r(28, 0, 6), armL: r(20), armR: r(-60), legL: r(-50), legR: r(40) }), rm(0.3, { all: m(0, 0.08, 0), body: r(28, 0, -6), armL: r(-60), armR: r(20), legL: r(40), legR: r(-50) }), rm(0.6, { body: r(28, 0, 6), armL: r(20), armR: r(-60), legL: r(-50), legR: r(40) })],
    laden: [rm(0, { body: r(44), pack: { s: [1.25, 1.25, 1.25] }, armL: r(-30), armR: r(-30) }), rm(1, { body: r(48), pack: { s: [1.25, 1.22, 1.25] }, armL: r(-36), armR: r(-36) }), rm(2, { body: r(44), pack: { s: [1.25, 1.25, 1.25] }, armL: r(-30), armR: r(-30) })],
    heavy: [rm(0, { body: r(46, 0, 8), pack: { s: [1.25, 1.25, 1.25] }, legL: r(-26), legR: r(22) }), rm(0.7, { body: r(46, 0, -8), pack: { s: [1.25, 1.25, 1.25] }, legL: r(22), legR: r(-26) }), rm(1.4, { body: r(46, 0, 8), pack: { s: [1.25, 1.25, 1.25] }, legL: r(-26), legR: r(22) })],
    throw3: throws(3), throw5: throws(5), throw7: throws(7),
    swing: [rm(0, { body: r(30) }), rm(0.42, { all: r(0, -80), body: r(4), pack: m(0, 0.1, -0.1), armL: r(-60, 0, -40), armR: r(-60, 0, 40) }), rm(0.56, { all: r(0, -92), body: r(2), pack: m(0, 0.1, -0.1) }), rm(0.64, { all: r(0, -40), body: r(8), pack: m(0, 0.05, -0.9) }), rm(0.84, { all: r(0, 270), body: r(8), pack: m(0, 0.05, -0.9) }), rm(1.1, { all: r(0, 340), body: r(20) }), rm(1.6, { all: r(0, 360), body: r(30) })],
    swing2: [rm(0, { body: r(44), pack: { s: [1.25, 1.25, 1.25] } }), rm(0.55, { all: r(0, -90), body: r(10), pack: { m: [0, 0.1, -0.1], s: [1.25, 1.25, 1.25] } }), rm(0.78, { all: r(0, -110), body: r(4), pack: { m: [0, 0.1, -0.1], s: [1.25, 1.25, 1.25] } }), rm(0.87, { all: r(0, -60), body: r(8), pack: { m: [0, 0.05, -1.2], s: [1.25, 1.25, 1.25] } }), rm(1.12, { all: r(0, 270), body: r(8), pack: { m: [0, 0.05, -1.2], s: [1.25, 1.25, 1.25] } }), rm(1.5, { all: r(0, 350), body: r(40), pack: { s: [1.25, 1.25, 1.25] } }), rm(2.2, { all: r(0, 360), body: r(44), pack: { s: [1.25, 1.25, 1.25] } })],
    scatter: [rm(0, { body: r(20), pack: { s: [1.3, 0.8, 1.3] } }), rm(0.4, { all: m(0, -0.3, 0), body: r(14), legL: r(-86), legR: r(-86), pack: { m: [0, -0.3, 0.1], s: [1.7, 0.3, 1.9] } }), rm(1.4, { all: m(0, -0.3, 0), body: r(34, 30), legL: r(-86), legR: r(-86), armL: r(-60), armR: r(-30), pack: { m: [0, -0.3, 0.1], s: [1.6, 0.34, 1.8] } }), rm(2.4, { all: m(0, -0.3, 0), body: r(34, -30), legL: r(-86), legR: r(-86), armL: r(-30), armR: r(-60), pack: { m: [0, -0.2, 0], s: [1.2, 0.7, 1.3] } }), rm(3)],
    hurt: [rm(0, { body: r(-20, 20), armL: r(-60, 0, -50), armR: r(-60, 0, 50) }), rm(0.6, { body: r(30) })],
    open: [rm(0, { body: r(-30) }), rm(0.4, { all: m(0, -0.3, 0), body: r(-14), legL: r(-86), legR: r(-86), armL: r(-20, 0, -40), armR: r(-20, 0, 40) }), rm(1.9, { all: m(0, -0.3, 0), body: r(-10), legL: r(-86), legR: r(-86), armL: r(-20, 0, -40), armR: r(-20, 0, 40) }), rm(2.2)],
    dead: [rm(0, { body: r(20) }), rm(0.7, { all: m(0, 0.1, 0.2, [84, 0, 0]), pack: { m: [0, 0.1, -0.1], s: [1.2, 1, 0.7] } }), rm(3, { all: m(0, 0.1, 0.2, [86, 0, 0]), pack: { m: [0, 0.1, -0.1], s: [1.3, 1, 0.5] } })],
  },
};

// Six of them round the table; the second, fourth and sixth are the ones that are lost (lump4 to lump6; lump1 to lump3 are the legs).
const KIN: [id: string, at: number][] = [['kin1', 0], ['lump4', 60], ['kin2', 120], ['lump5', 180], ['kin3', 240], ['lump6', 300]];
const HOUSE = ['floor', 'wallL', 'wallR', 'wallB', 'postL', 'postR', 'lintel', 'roofL', 'roofR', 'dark', 'doorL', 'doorR', 'handL', 'handR', 'lump1', 'lump2', 'lump3', 'legBL', 'legBR', 'legMR'];
/** The house: nobody is seen but their hands. `lean` turns the whole of it. */
const h1 = (t: number, p: Record<string, Put> = {}, door = 0): Key => k(t, { table: gone, ...Object.fromEntries(KIN.map(([id]) => [id, gone])), handL: gone, handR: gone, doorL: r(0, -door), doorR: r(0, door), ...p });
/** The family: `out` metres further from the table, leaning so far, turned round it so far. */
const h2 = (t: number, out = 0, lean = 0, turn = 0, p: Record<string, Put> = {}, up: number[] = []): Key => k(t, { ...Object.fromEntries(HOUSE.map((id) => [id, gone])), ...Object.fromEntries(KIN.map(([id, at], i) => { const a = (at + turn) * Math.PI / 180; return [id, { r: [lean, at + turn, 0], m: [Math.sin(a) * out, up[i] ?? 0, Math.cos(a) * out] } as Put]; })), ...p });
const household: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'cloth' },
    { id: 'house', on: 'all', at: [0, 1.4, 0], look: 'cloth' },
    { id: 'floor', on: 'house', at: [0, 0, 0], size: [5.2, 0.24, 4.4], look: 'cloth' }, { id: 'wallB', on: 'house', at: [0, 1.3, -2.1], size: [5, 2.4, 0.2], look: 'cloth' }, { id: 'wallL', on: 'house', at: [-2.5, 1.3, 0], size: [0.2, 2.4, 4.1], look: 'cloth' }, { id: 'wallR', on: 'house', at: [2.5, 1.3, 0], size: [0.2, 2.4, 4.1], look: 'cloth' },
    { id: 'postL', on: 'house', at: [-1.65, 1.3, 2.1], size: [1.6, 2.4, 0.2], look: 'cloth' }, { id: 'postR', on: 'house', at: [1.65, 1.3, 2.1], size: [1.6, 2.4, 0.2], look: 'cloth' }, { id: 'lintel', on: 'house', at: [0, 2.34, 2.1], size: [1.7, 0.34, 0.2], look: 'cloth' },
    { id: 'roofL', on: 'house', at: [-1.4, 3.1, 0], size: [3.2, 0.16, 4.9], look: 'stone' }, { id: 'roofR', on: 'house', at: [1.4, 3.1, 0], size: [3.2, 0.16, 4.9], look: 'stone' }, { id: 'dark', on: 'house', at: [0, 1.2, 1.2], size: [1.6, 2.2, 0.2], look: 'lead' },
    { id: 'doorL', on: 'house', at: [-0.84, 0.14, 2.22], size: [0.8, 2.0, 0.08], mid: [0.41, 1, 0], look: 'iron' }, { id: 'doorR', on: 'house', at: [0.84, 0.14, 2.22], size: [0.8, 2.0, 0.08], mid: [-0.41, 1, 0], look: 'iron' },
    { id: 'handL', on: 'house', at: [-0.4, 1.1, 1.4], size: [0.24, 0.24, 1], mid: [0, 0, 0.5], look: 'skin' }, { id: 'handR', on: 'house', at: [0.4, 0.8, 1.4], size: [0.24, 0.24, 1], mid: [0, 0, 0.5], look: 'skin' },
    { id: 'lump1', on: 'house', at: [-2.1, -0.1, 1.8], size: [0.5, 1.3, 0.5], mid: [0, -0.62, 0], look: 'skin' }, { id: 'lump2', on: 'house', at: [2.1, -0.1, 1.8], size: [0.5, 1.3, 0.5], mid: [0, -0.62, 0], look: 'skin' }, { id: 'lump3', on: 'house', at: [-2.2, -0.1, 0], size: [0.5, 1.3, 0.5], mid: [0, -0.62, 0], look: 'skin' },
    { id: 'legMR', on: 'house', at: [2.2, -0.1, 0], size: [0.5, 1.3, 0.5], mid: [0, -0.62, 0], look: 'skin' }, { id: 'legBL', on: 'house', at: [-2.1, -0.1, -1.8], size: [0.5, 1.3, 0.5], mid: [0, -0.62, 0], look: 'skin' }, { id: 'legBR', on: 'house', at: [2.1, -0.1, -1.8], size: [0.5, 1.3, 0.5], mid: [0, -0.62, 0], look: 'skin' },
    { id: 'table', on: 'all', at: [0, 0.8, 0], size: [1.5, 0.12, 1.5], look: 'cloth' },
    ...KIN.map(([id]): Part => ({ id, on: 'all', at: [0, 0, 0], size: [0.5, 1.7, 0.34], mid: [0, 0.86, 1.45], look: 'skin' })),
    ...KIN.filter(([id]) => id.startsWith('kin')).flatMap(([id]): Part[] => [{ id: id + 'h', on: id, at: [0, 1.75, 1.5], size: [0.28, 0.32, 0.28], mid: [0, 0.14, 0], look: 'face' }, { id: id + 'a', on: id, at: [0, 1.3, 1.5], size: [0.16, 0.16, 1], mid: [0, 0, 0.5], look: 'skin' }]),
  ],
  stand: ['stands', 'round'], walk: ['walks', 'dance'], loops: { stands: 3, walks: 1.6, round: 4, dance: 1.2, count: 6 },
  poses: {},
};
const roofs: Record<string, Put> = { roofL: r(0, 0, 24), roofR: r(0, 0, -24) };
const kinless: Record<string, Put> = Object.fromEntries(KIN.filter(([id]) => id.startsWith('kin')).flatMap(([id]) => [[id + 'h', gone], [id + 'a', gone]]));
const h = (t: number, p: Record<string, Put> = {}, door = 0): Key => h1(t, { ...roofs, ...kinless, ...p }, door);
/** Their arms: this long, and raised so far. */
const reach = (long: number, up = 0): Record<string, Put> => Object.fromEntries(KIN.filter(([id]) => id.startsWith('kin')).map(([id]) => [id + 'a', { r: [-up, 0, 0], s: [1, 1, long] } as Put]));
const out1 = (long: number): Record<string, Put> => ({ handL: { r: [6, 6, 0], s: [1, 1, long] }, handR: { r: [6, -6, 0], s: [1, 1, long] } });
/** One foot after the other: who lifts it now. */
const foot = (n: number): number[] => KIN.map((_, i) => (i === n ? 0.32 : 0));
household.poses = {
  count: [h(0), h(3, { house: m(0, -0.05, 0) }, 6), h(6)],
  stands: [h(0), h(1.5, { house: m(0, -0.08, 0, [1, 0, 1]) }), h(3)],
  walks: [h(0, { house: r(0, 0, 4), lump1: r(-20), legBR: r(-20), legMR: r(16), lump2: r(20), legBL: r(20), lump3: r(-14) }), h(0.8, { house: r(0, 0, -4), lump1: r(20), legBR: r(20), legMR: r(-16), lump2: r(-20), legBL: r(-20), lump3: r(14) }), h(1.6, { house: r(0, 0, 4), lump1: r(-20), legBR: r(-20), legMR: r(16), lump2: r(20), legBL: r(20), lump3: r(-14) })],
  lurch: [h(0), h(0.7, { house: m(0, 0.1, -0.7, [-15, 0, 8]) }), h(1.05, { house: m(0, 0.15, -0.9, [-19, 0, 12]) }), h(1.28, { house: m(0, 0, 0.3, [14, 0, -4]), lump1: r(-40), lump2: r(-40) }), h(1.6, { house: m(0, -0.5, 0.6, [24, 0, -6]), lump1: r(-60), lump2: r(-60), legBL: r(40), legBR: r(40) }), h(2.4, { house: m(0, -0.5, 0.4, [18, 0, -4]), lump1: r(-50), lump2: r(-50) }), h(3.1)],
  kick: [h(0), h(0.6, { house: m(0, 0.25, 0, [0, 0, -9]), lump1: r(0, 0, 0), legMR: r(0, 0, 20), lump3: m(0, 0.7, 0, [0, 0, -40]), lump2: r(0, 0, 14) }), h(0.8, { house: m(0, 0.3, 0, [0, 0, -11]), lump3: m(0, 0.8, 0, [0, 0, -46]), lump1: m(0, 0.7, 0, [0, 0, -40]) }), h(0.92, { house: m(0, -0.2, 0, [0, 0, 4]), lump1: r(0, 0, -30), lump2: r(0, 0, 30), lump3: r(0, 0, -30), legMR: r(0, 0, 30) }), h(1.8)],
  kick2: [h(0), h(0.5, { house: m(0, 0.3, 0, [0, 0, 11]), legMR: m(0, 0.8, 0, [0, 0, 46]), lump2: m(0, 0.7, 0, [0, 0, 40]) }), h(0.7, { house: m(0, 0.34, 0, [0, 0, 13]), legMR: m(0, 0.85, 0, [0, 0, 50]), lump2: m(0, 0.75, 0, [0, 0, 44]) }), h(0.82, { house: m(0, -0.2, 0, [0, 0, -4]), lump1: r(0, 0, -30), lump2: r(0, 0, 30), lump3: r(0, 0, -30), legMR: r(0, 0, 30) }), h(2.2)],
  grab: [h(0), h(0.6, { house: m(0, 0, -0.2, [-6, 0, 0]), ...out1(0.9) }, 96), h(1.05, { house: m(0, 0, -0.3, [-9, 0, 0]), ...out1(1.2) }, 112), h(1.3, { house: m(0, -0.5, 0.3, [13, 0, 0]), ...out1(3.1) }, 116), h(1.46, { house: m(0, -0.5, 0.3, [14, 0, 0]), ...out1(3.3) }, 116), h(2.1, { house: m(0, -0.2, 0, [5, 0, 0]), ...out1(1.0) }, 90), h(2.8)],
  sit: [h(0), h(0.8, { house: m(0, 0.6, 0), lump1: { s: [1, 1.4, 1] }, lump2: { s: [1, 1.4, 1] }, lump3: { s: [1, 1.4, 1] }, legMR: { s: [1, 1.4, 1] }, legBL: { s: [1, 1.4, 1] }, legBR: { s: [1, 1.4, 1] } }), h(1.36, { house: m(0, 0.8, 0), lump1: { s: [1, 1.55, 1] }, lump2: { s: [1, 1.55, 1] }, lump3: { s: [1, 1.55, 1] }, legMR: { s: [1, 1.55, 1] }, legBL: { s: [1, 1.55, 1] }, legBR: { s: [1, 1.55, 1] } }),
    h(1.5, { house: m(0, -1.2, 0), lump1: r(0, 0, -80), lump2: r(0, 0, 80), lump3: r(0, 0, -80), legMR: r(0, 0, 80), legBL: r(0, 0, -80), legBR: r(0, 0, 80) }), h(2.9, { house: m(0, -1.2, 0), lump1: r(0, 0, -80), lump2: r(0, 0, 80), lump3: r(0, 0, -80), legMR: r(0, 0, 80), legBL: r(0, 0, -80), legBR: r(0, 0, 80) }, 14), h(3.7)],
  catch: [h(0, { house: m(0, 0.2, 0, [-8, 0, 0]) }), h(0.5, { house: m(0, -0.3, 0) }), h(1.4, { house: m(0, -0.1, 0, [0, 0, 4]) }), h(2)],
  // The front goes down, the sill lies on the ground, the door stands open towards him.
  open: [h(0, { house: r(-8, 0, 5) }), h(0.45, { house: m(0, -0.72, 0.2, [16, 0, 0]), lump1: r(-70), lump2: r(-70) }, 104), h(2.7, { house: m(0, -0.72, 0.2, [16, 0, 0]), lump1: r(-70), lump2: r(-70) }, 110), h(3.2)],
  collapse: [h(0), h(0.9, { house: m(0, -0.9, 0, [6, 0, 12]), lump1: r(0, 0, -80), lump3: r(0, 0, -80), legBL: r(0, 0, -80) }), h(1.7, { house: m(0, -1.25, 0), roofL: m(-1.6, -1.6, 0, [0, 0, 80]), roofR: m(1.6, -1.6, 0, [0, 0, -80]), wallL: m(-0.9, -1.2, 0, [0, 0, 84]), wallR: m(0.9, -1.2, 0, [0, 0, -84]), wallB: m(0, -1.2, -0.9, [-84, 0, 0]), postL: m(0, -1.2, 0.9, [84, 0, 0]), postR: m(0, -1.2, 0.9, [84, 0, 0]), lintel: gone }, 100), h2(2.1, -0.6, 0, 0, reach(0.3)), h2(3.2, 0, 0, 60, reach(0.4)), h2(3.8, 0, 0, 60, reach(0.4))],
  round: [h2(0, 0, 0, 0, reach(0.4)), h2(2, 0.05, 2, 30, reach(0.45)), h2(4, 0, 0, 60, reach(0.4))],
  dance: [h2(0, 0, 4, 0, reach(0.5), foot(0)), h2(0.6, 0.05, 6, 30, reach(0.5), foot(3)), h2(1.2, 0, 4, 60, reach(0.5), foot(5))],
  // Drawn close to the table, turned back; then all of them fly out, arms and all, once round.
  ring: [h2(0, 0, 0, 0, reach(0.4)), h2(0.6, -0.35, -8, 50, reach(0.2, 20)), h2(0.88, -0.4, -10, 62, reach(0.2, 20)), h2(0.97, 0.5, 14, 40, reach(1.9)), h2(1.6, 0.6, 16, -320, reach(2.0)), h2(1.9, 0.2, 6, -360, reach(0.9)), h2(2.2, 0, 0, -360, reach(0.4))],
  ringback: [h2(0, 0.3, 8, 0, reach(1.0)), h2(0.5, -0.3, -8, -50, reach(0.2, 20)), h2(0.72, -0.35, -10, -60, reach(0.2, 20)), h2(0.82, 0.5, 14, -40, reach(1.9)), h2(1.35, 0.6, 16, 320, reach(2.0)), h2(1.7, 0.2, 6, 360, reach(0.9)), h2(2.3, 0, 0, 360, reach(0.4))],
  close: [h2(0, 0, 0, 0, reach(0.4)), h2(0.5, 0.3, -14, 0, reach(0.8, 70)), h2(1.0, 0.35, -18, 0, reach(0.9, 80)), h2(1.15, 0.7, 34, 0, reach(1.0, -10)), h2(1.9, 0.6, 30, 0, reach(0.9, -10)), h2(2.7, 0, 0, 0, reach(0.4))],
  fling: [h2(0, 0, 0, 0, reach(0.4)), h2(0.45, 0, -4, 70, reach(0.6, 10)), h2(0.62, 0, -4, 84, { ...reach(0.6, 10), kin1a: { s: [1, 1, 2.2] } }), h2(0.82, 0.2, 6, 76, { ...reach(0.5), kin1a: { s: [1.4, 1.4, 4] } }), h2(1.02, 0.2, 6, -80, { ...reach(0.5), kin1a: { s: [1.4, 1.4, 4] } }), h2(1.5, 0, 0, -50, { ...reach(0.5), kin1a: { s: [1, 1, 1.4] } }), h2(1.9, 0, 0, -60, reach(0.4))],
  count2: [h2(0, 0, 0, 0, reach(0.3)), ...KIN.flatMap((_, i) => [h2(0.35 * (i + 1) - 0.17, 0, 0, 0, reach(0.3), foot(i)), h2(0.35 * (i + 1), 0, 0, 0, reach(0.3))]), h2(2.4, -0.2, -6, 0, reach(0.2)), h2(2.86, -0.3, -10, 0, reach(0.2, 10)), h2(3.0, 0.5, 14, 0, reach(2.3)), h2(3.2, 0.5, 14, 0, reach(2.4)), h2(4.0, 0.1, 4, 0, reach(0.8)), h2(4.6, 0, 0, 0, reach(0.4))],
  relink: [h2(0, 0.3, -16, 0, reach(0.8, 40)), h2(0.8, 0.1, -6, 14, reach(0.9, 10)), h2(1.5, -0.1, 4, 6, reach(0.5)), h2(2, 0, 0, 0, reach(0.4))],
  open2: [h2(0, 0.3, -20, 0, reach(0.8, 50)), h2(0.5, 0.5, 40, 0, reach(0.4, -30)), h2(2.8, 0.5, 38, 0, reach(0.4, -30)), h2(3.2, 0, 0, 0, reach(0.4))],
  // They sit down on the ground, one after the other, still hand in hand. The table stays.
  dead: [h2(0, 0.2, -10, 0, reach(0.6)), h2(1.4, 0.1, 6, 0, reach(0.3), KIN.map((_, i) => (i < 3 ? -0.7 : 0))), h2(2.6, 0, 8, 0, reach(0.2), KIN.map(() => -0.8)), h2(4, 0, 10, 0, reach(0.1), KIN.map(() => -1.7))],
};

// ───────── The third area ─────────

/** A line on the ground, drawn from the feet outwards; `far` as long as the blow reaches. It hangs on no other part: it does not lean with the body. */
const mark = (id: string, side: number, yaw: number, far: number): Part => ({ id, at: [side, 0.04, 0], size: [0.34, 0.04, far], mid: [0, 0, far / 2], look: 'lead' });
const no: Put = { s: [0, 0, 0] };
/** So much of the line is there: thin while it is drawn, broad when the blow comes down on it. */
const drawn = (yaw: number, long: number, broad = 0.75, down = 0): Put => ({ r: [0, yaw, 0], m: [0, down, 0], s: [broad, 1, long] });

const lx = (t: number, p: Record<string, Put> = {}): Key => k(t, { all: r(10, 0, -12), armR: r(-20, 0, -16), armL: r(-30, 0, 10), ...p });
const leaner: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'cloth' },
    { id: 'body', on: 'all', at: [0, 0.84, 0], size: [0.56, 0.78, 0.36], mid: [0, 0.36, 0], look: 'cloth' },
    // One shoulder is worn flat, the other one is a lump.
    { id: 'hump', on: 'body', at: [-0.32, 0.66, 0], size: [0.34, 0.36, 0.42], look: 'skin' }, { id: 'flat', on: 'body', at: [0.3, 0.66, 0.05], size: [0.14, 0.3, 0.44], look: 'stone' },
    { id: 'head', on: 'body', at: [-0.08, 0.8, 0.1], size: [0.24, 0.26, 0.26], mid: [0, 0.08, 0.04], look: 'skin' },
    { id: 'armL', on: 'body', at: [-0.42, 0.62, 0], size: [0.17, 0.8, 0.17], mid: [0, -0.38, 0], look: 'skin' }, { id: 'armR', on: 'body', at: [0.4, 0.56, 0], size: [0.14, 0.7, 0.14], mid: [0, -0.34, 0], look: 'skin' },
    { id: 'legL', on: 'all', at: [-0.16, 0.84, 0], size: [0.2, 0.82, 0.22], mid: [0, -0.42, 0], look: 'cloth' }, { id: 'legR', on: 'all', at: [0.16, 0.84, 0], size: [0.2, 0.82, 0.22], mid: [0, -0.42, 0], look: 'cloth' },
  ],
  stand: ['leans'], walk: ['trudge'], loops: { leans: 3, trudge: 1.2 },
  poses: {
    leans: [lx(0), lx(1.5, { all: r(13, 0, -13), head: r(8) }), lx(3)],
    trudge: [lx(0, { all: r(16, 0, -12), legL: r(26), legR: r(-26) }), lx(0.6, { all: r(18, 0, -14), legL: r(-26), legR: r(26) }), lx(1.2, { all: r(16, 0, -12), legL: r(26), legR: r(-26) })],
    lean: [lx(0), lx(0.6, { all: m(0, -0.12, -0.3, [6, 40, -14]), body: r(26), head: r(30), legL: r(46), legR: r(-34), armL: r(30), armR: r(-40, 0, -20) }), lx(1.0, { all: m(0, -0.16, -0.36, [6, 46, -14]), body: r(30), head: r(34), legL: r(52), legR: r(-38), armL: r(36), armR: r(-40, 0, -20) }),
      ...[1.15, 1.5, 1.9, 2.3, 2.65].map((t, i) => lx(t, { all: m(0, -0.14, 0.1, [34, 34, -8]), body: r(20), head: r(30), legL: r(i % 2 ? 50 : -36), legR: r(i % 2 ? -36 : 50), armL: r(30), armR: r(-50, 0, -30) })), lx(3.0, { all: m(0, 0, 0, [-16, 10, 0]), body: r(-10), legL: r(-24), legR: r(-14), armL: r(-60, 0, -50), armR: r(-60, 0, 50) }), lx(3.7, { all: r(20, 0, -8), body: r(24), armL: r(-40), armR: r(-40) }), lx(4.3)],
    slump: [lx(0, { all: r(20, 30, -8) }), lx(0.35, { all: m(0, -0.1, 0.1, [-8, 0, 0]), body: r(-8), head: r(-20), armL: r(-30, 0, -40), armR: r(-30, 0, 40) }), lx(0.8, { all: m(0, -0.5, 0, [0, 0, 0]), body: r(24), head: r(40), legL: r(-82), legR: r(-70), armL: r(-10, 0, -20), armR: r(-10, 0, 20) }), lx(2.2, { all: m(0, -0.5, 0, [0, 0, 0]), body: r(28), head: r(44), legL: r(-82), legR: r(-70), armL: r(-10, 0, -20), armR: r(-10, 0, 20) }), lx(2.8)],
    press: [lx(0), lx(0.45, { all: m(0, -0.08, -0.2, [-6, 60, -12]), body: r(10), legL: r(26), legR: r(-20), armR: r(10, 0, 30) }), lx(0.7, { all: m(0, -0.06, 0.2, [24, 50, -6]), body: r(22), legL: r(-26), legR: r(34), armR: r(-30, 0, 30) }), lx(0.95, { all: m(0, -0.06, 0.2, [26, 46, -6]), body: r(24), legL: r(-26), legR: r(34), armR: r(-30, 0, 30) }), lx(1.7)],
    turn: [lx(0), lx(0.42, { all: r(6, -30, -10), body: r(6, -30), head: r(0, -70), armL: r(-40, 0, 60) }), lx(0.62, { all: r(6, 20, -6), body: r(8, 0), head: r(0, 20), armL: r(-70, 0, -80), armR: r(-60, 0, 80) }), lx(0.82, { all: r(6, 320, -6), body: r(8, 0), armL: r(-70, 0, -80), armR: r(-60, 0, 80) }), lx(1.8, { all: r(10, 360, -12) })],
    hurt: [lx(0, { all: r(-14, 0, 6), head: r(-20) }), lx(0.6)],
    open: [lx(0, { all: r(-20, 0, 10), armL: r(-50, 0, -50), armR: r(-50, 0, 50) }), lx(0.5, { all: m(0, -0.4, 0), body: r(34), head: r(30), legL: r(-70), legR: r(50) }), lx(1.8, { all: m(0, -0.4, 0), body: r(30), head: r(30), legL: r(-70), legR: r(50) }), lx(2.2)],
    dead: [lx(0), lx(0.8, { all: m(0, 0.2, 0.3, [84, 0, 0]), armL: r(-150), armR: r(-150) }), lx(3, { all: m(0, 0.18, 0.4, [87, 0, 0]), armL: r(-165), armR: r(-165) })],
  },
};

const rx = (t: number, p: Record<string, Put> = {}): Key => k(t, { line1: no, line2: no, ...p });
const rg = (t: number, p: Record<string, Put> = {}): Key => rx(t, { rope: no, ...p });
/** Hanging it is 1.5 m up; the lines lie on the ground below it. */
const LOW = -1.5;
const chips = (cross: boolean): Key[] => [rx(0), rx(0.5, { body: r(40), armR: r(-70), armL: r(-130, 0, -20), line1: drawn(0, 0.01, 0.75, LOW) }), rx(0.8, { body: r(46), armR: r(-60), armL: r(-150, 0, -20), line1: drawn(0, 1, 0.75, LOW), line2: drawn(-28, 0.01, 0.75, LOW) }),
  rx(1.1, { body: r(20), armR: r(-90), armL: r(-190, 0, -20), line1: drawn(0, 1, 0.75, LOW), line2: cross ? drawn(-28, 1, 0.75, LOW) : no }), rx(1.36, { body: r(10), armR: r(-90), armL: r(-200, 0, -20), line1: drawn(0, 1, 1.1, LOW), line2: cross ? drawn(-28, 1, 0.75, LOW) : no }),
  rx(1.42, { body: r(56), armR: r(-60), armL: r(-80), line1: drawn(0, 1, 1.7, LOW), line2: cross ? drawn(-28, 1, 1.1, LOW) : no }), ...(cross ? [rx(1.6, { body: r(20), armR: r(-90), armL: r(-190), line2: drawn(-28, 1, 1.1, LOW) }), rx(1.82, { body: r(56), armR: r(-60), armL: r(-80), line2: drawn(-28, 1, 1.7, LOW) }), rx(2.1, { body: r(54), armR: r(-60), armL: r(-70) }), rx(3.2, { body: r(48), armR: r(-60), armL: r(-60) }), rx(3.7)] : [rx(1.7, { body: r(54), armR: r(-60), armL: r(-70) }), rx(2.3, { body: r(48), armR: r(-60), armL: r(-60) }), rx(2.7)])];
const recarver: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'cloth' },
    { id: 'body', on: 'all', at: [0, 0.8, 0], size: [0.4, 0.66, 0.26], mid: [0, 0.3, 0], look: 'cloth' },
    { id: 'head', on: 'body', at: [0, 0.68, 0.04], size: [0.22, 0.26, 0.24], mid: [0, 0.1, 0.02], look: 'skin' },
    { id: 'armR', on: 'body', at: [0.27, 0.54, 0], size: [0.1, 0.66, 0.1], mid: [0, -0.32, 0], look: 'skin' }, { id: 'armL', on: 'body', at: [-0.27, 0.54, 0], size: [0.1, 0.62, 0.1], mid: [0, -0.3, 0], look: 'skin' },
    { id: 'chisel', on: 'armR', at: [0, -0.64, 0], size: [0.07, 1.5, 0.07], mid: [0, -0.5, 0], look: 'lead' }, { id: 'hammer', on: 'armL', at: [0, -0.62, 0], size: [0.18, 0.18, 0.36], look: 'stone' },
    { id: 'legL', on: 'all', at: [-0.12, 0.8, 0], size: [0.15, 0.78, 0.16], mid: [0, -0.4, 0], look: 'cloth' }, { id: 'legR', on: 'all', at: [0.12, 0.8, 0], size: [0.15, 0.78, 0.16], mid: [0, -0.4, 0], look: 'cloth' },
    { id: 'rope', on: 'all', at: [0, 1.2, -0.2], size: [0.05, 7, 0.05], mid: [0, 3.5, 0], look: 'cloth' },
    mark('line1', 0, 0, 6), mark('line2', 1.9, -28, 6.4),
  ],
  stand: ['hangs', 'stoops'], walk: ['hangs', 'limps'], loops: { hangs: 3.4, stoops: 2.4, limps: 1.1 },
  poses: {
    hangs: [rx(0, { all: r(0, 0, 3), body: r(14), armR: r(-60), armL: r(-110), legL: r(-30), legR: r(-16) }), rx(1.7, { all: r(0, 0, -3), body: r(18), armR: r(-64), armL: r(-90), legL: r(-26), legR: r(-20) }), rx(3.4, { all: r(0, 0, 3), body: r(14), armR: r(-60), armL: r(-110), legL: r(-30), legR: r(-16) })],
    stoops: [rg(0, { body: r(34), armR: r(-92), armL: r(-20) }), rg(1.2, { body: r(38), armR: r(-96), armL: r(-24) }), rg(2.4, { body: r(34), armR: r(-92), armL: r(-20) })],
    limps: [rg(0, { all: r(0, 0, 8), body: r(30), armR: r(-92), legL: r(-26), legR: r(20) }), rg(0.55, { all: r(0, 0, -4), body: r(36), armR: r(-92), legL: r(20), legR: r(-26) }), rg(1.1, { all: r(0, 0, 8), body: r(30), armR: r(-92), legL: r(-26), legR: r(20) })],
    chisel: chips(false), cross: chips(true),
    drop: [rg(0, { all: m(0, 1.2, 0, [-20, 0, 20]), armL: r(-160), armR: r(-160) }), rg(0.4, { all: m(0, 0.1, 0, [80, 0, 0]), armL: r(-130), armR: r(-120) }), rg(2.0, { all: m(0, 0.1, 0, [82, 0, 0]), armL: r(-110), armR: r(-120) }), rg(2.6, { all: m(0, -0.3, 0), body: r(60), legL: r(-70), legR: r(40), armR: r(-70) }), rg(3)],
    peck: [rg(0, { body: r(34), armR: r(-92) }), rg(0.3, { body: r(46), line1: drawn(0, 0.01) }), rg(0.45, { body: r(50), armR: r(-112), armL: r(-150), line1: drawn(0, 0.48) }), rg(0.88, { body: r(16), armR: r(-90), armL: r(-200), line1: drawn(0, 0.48, 1.1) }), rg(0.97, { body: r(60), armR: r(-116), armL: r(-80), line1: drawn(0, 0.48, 1.7) }), rg(1.2, { body: r(58), armR: r(-116), armL: r(-70) }), rg(2.1, { body: r(34), armR: r(-92) })],
    hurt: [rx(0, { all: r(0, 0, 20), body: r(-20), rope: no }), rx(0.6, { rope: no })],
    open: [rg(0, { body: r(-30) }), rg(0.4, { all: m(0, -0.36, 0), body: r(30), legL: r(-80), legR: r(40) }), rg(2, { all: m(0, -0.36, 0), body: r(30), legL: r(-80), legR: r(40) }), rg(2.2)],
    dead: [rg(0, { body: r(-20) }), rg(0.8, { all: m(0, 0.14, 0, [-84, 0, 0]), armL: r(-20, 0, -60), armR: r(-20, 0, 60) }), rg(3, { all: m(0, 0.12, 0, [-88, 0, 0]), armL: r(-6, 0, -80), armR: r(-6, 0, 80) })],
  },
};

const sat = (t: number, p: Record<string, Put> = {}): Key => k(t, { legL: r(-88), legR: r(-88), armL: r(-40, 0, 10), armR: r(-40, 0, -10), ...p });
const callman: Figure = {
  parts: [
    { id: 'all', at: [0, -0.34, 0], look: 'cloth' },
    { id: 'body', on: 'all', at: [0, 0.5, 0], size: [0.34, 0.7, 0.24], mid: [0, 0.34, 0], look: 'cloth' },
    { id: 'neck', on: 'body', at: [0, 0.68, 0], size: [0.12, 0.5, 0.12], mid: [0, 0.24, 0], look: 'skin' },
    { id: 'head', on: 'neck', at: [0, 0.48, 0], size: [0.22, 0.22, 0.24], mid: [0, 0.06, 0.02], look: 'skin' },
    // The mouth has grown into a horn.
    { id: 'horn', on: 'head', at: [0, 0.06, 0.12], size: [0.16, 0.16, 0.24], mid: [0, 0, 0.1], look: 'lead' }, { id: 'bell', on: 'horn', at: [0, 0, 0.22], size: [0.34, 0.34, 0.14], mid: [0, 0, 0.05], look: 'lead' },
    { id: 'armL', on: 'body', at: [-0.24, 0.58, 0], size: [0.1, 0.6, 0.1], mid: [0, -0.29, 0], look: 'skin' }, { id: 'armR', on: 'body', at: [0.24, 0.58, 0], size: [0.1, 0.6, 0.1], mid: [0, -0.29, 0], look: 'skin' },
    { id: 'legL', on: 'all', at: [-0.12, 0.5, 0.05], size: [0.14, 0.72, 0.15], mid: [0, -0.36, 0], look: 'cloth' }, { id: 'legR', on: 'all', at: [0.12, 0.5, 0.05], size: [0.14, 0.72, 0.15], mid: [0, -0.36, 0], look: 'cloth' },
  ],
  stand: ['sits'], walk: ['sits'], loops: { sits: 4 },
  poses: {
    sits: [sat(0, { body: r(10), neck: r(6) }), sat(2, { body: r(14), neck: r(0, 14) }), sat(4, { body: r(10), neck: r(6) })],
    // The chest fills and the shoulders come up, for a long time; then the horn goes to the sky.
    call: [sat(0, { body: r(10) }), sat(0.8, { body: { r: [-8, 0, 0], s: [1.25, 1.08, 1.4] }, neck: r(20), armL: r(-20, 0, -30), armR: r(-20, 0, 30) }), sat(1.5, { body: { r: [-14, 0, 0], s: [1.5, 1.14, 1.8] }, neck: r(26), armL: r(-10, 0, -50), armR: r(-10, 0, 50) }), sat(1.65, { body: { r: [-6, 0, 0], s: [1.3, 1.1, 1.5] }, neck: r(-46), bell: { s: [1.7, 1.7, 1.2] }, armL: r(-60, 0, -60), armR: r(-60, 0, 60) }), sat(2.5, { body: { r: [-4, 0, 0], s: [0.9, 1, 0.8] }, neck: r(-50), bell: { s: [1.6, 1.6, 1.2] }, armL: r(-60, 0, -60), armR: r(-60, 0, 60) }), sat(2.9, { body: r(40), neck: r(40) }), sat(4.2, { body: r(44), neck: r(40) }), sat(4.6, { body: r(10) })],
    hurt: [sat(0, { body: r(-20, 20), neck: r(-20) }), sat(0.6)],
    open: [sat(0, { body: r(-30) }), sat(0.4, { body: r(46), neck: r(40) }), sat(2, { body: r(46), neck: r(40) }), sat(2.2)],
    dead: [sat(0), sat(0.8, { all: m(0, 0.36, 0, [0, 0, 80]) }), sat(3, { all: m(0, 0.34, 0, [0, 0, 86]), body: r(20), neck: r(20) })],
  },
};

/** It leans to its left as the needle does; in the second half it is straight. */
const TILT = 9;
/** Held like a staff, upright, its end on the ground; otherwise it runs on from the hand. */
const STAFF: Put = { r: [24, 0, 0], m: [0, 2.92, 1.3] };
const st = (t: number, p: Record<string, Put> = {}, tilt = TILT): Key => { const { all, ...rest } = p, a = all?.r ?? [0, 0, 0]; return k(t, { line1: no, line2: no, line3: no, stays: no, rod: STAFF, armR: r(-24, 0, 0), armL: r(-6, 0, -4), ...rest, all: { ...all, r: [a[0], a[1], a[2] + tilt] } }); };
/** One after the other the lines are drawn, then the ruler comes down along each. */
const ruler = (lines: [id: string, yaw: number, hit: number][], free: number): Key[] => {
  const at = (t: number): Record<string, Put> => Object.fromEntries(lines.map(([id, yaw, hit], i) => [id, t < 0.45 + i * 0.12 ? drawn(yaw, 0.01) : t <= hit - 0.12 ? drawn(yaw, 1) : t <= hit ? drawn(yaw, 1, 1.1) : t <= hit + 0.12 ? drawn(yaw, 1, 1.8) : drawn(yaw, 0.01)]));
  const list = [st(0), st(0.44, { ...at(0.44), body: r(16), armR: r(-60), rod: r(-6) }), st(0.7, { ...at(0.95), body: r(12), armR: r(-70), rod: r(-16) }), st(0.95, { ...at(0.95), body: r(-6), armR: r(-130), rod: r(-40) })];
  lines.forEach(([, yaw, hit], i) => { const up = Math.max(1.0, hit - 0.16); list.push(st(up, { ...at(up), all: r(0, yaw * 0.6), body: r(-10), armR: r(-160), rod: r(-30) }), st(hit, { ...at(hit + 0.01), all: r(0, yaw * 0.9), body: r(34), armR: r(-84), rod: r(-17) }), st(hit + 0.12, { ...at(hit + 0.12), all: r(0, yaw * 0.9), body: r(36), armR: r(-82), rod: r(-19) })); if (i === lines.length - 1) list.push(st(hit + 0.3, { all: r(0, yaw * 0.6), body: r(38), armR: r(-80), rod: r(-22) }), st(free - 0.4, { body: r(30), armR: r(-70) }), st(free)); });
  return list.sort((a, b) => a.t - b.t);
};
const across = (way: number): Key[] => { const q = way > 0 ? TILT : 0; return [st(0, {}, q), st(0.6, { all: r(0, 60 * way), body: r(4, 40 * way), armR: r(-50, 0, 10), rod: r(-30) }, q), st(0.96, { all: r(0, 66 * way), body: r(4, 46 * way), armR: r(-50, 0, 10), rod: r(-30) }, q), st(1.3, { all: r(0, -20 * way), body: r(14, -14 * way), armR: r(-50, 0, 0), rod: r(-34) }, q), st(1.7, { all: r(0, -20 * way), body: r(20, -14 * way), armR: r(-46, 0, 0), rod: r(-44) }, q), st(2.3, {}, q)]; };
const leansOn = (way: number): Key[] => { const q = way < 0 ? TILT : 0; return [st(0, {}, q), st(0.6, { all: r(0, 0, 14 * way), body: r(-6, 0, 10 * way), armL: r(-60, 0, -30) }, q), st(0.88, { all: r(0, 0, 16 * way), body: r(-6, 0, 12 * way), armL: r(-60, 0, -30) }, q), st(1.0, { all: r(6, 0, -30 * way), body: r(20, 0, -26 * way), armR: r(-40, 0, 30), armL: r(-40, 0, -30) }, q), st(1.6, { all: r(6, 0, -30 * way), body: r(20, 0, -26 * way), armR: r(-40, 0, 30), armL: r(-40, 0, -30) }, q), st(2.6, {}, q)]; };
const gaze = (long: number): Key[] => [st(0), st(0.25, { head: r(-30, 50), armR: r(-10) }), st(long - 0.3, { head: r(-34, 54), body: r(-4, 14), armR: r(-10) }), st(long)];
const straightener: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'cloth' },
    { id: 'body', on: 'all', at: [0, 1.9, 0], size: [0.62, 1.7, 0.4], mid: [0, 0.8, 0], look: 'cloth' },
    // Its back is a ruler for the sky.
    { id: 'spine', on: 'body', at: [0, 0, -0.26], size: [0.24, 2.9, 0.1], mid: [0, 0.9, 0], look: 'stone' },
    { id: 'head', on: 'body', at: [0, 1.68, 0.02], size: [0.34, 0.5, 0.36], mid: [0, 0.28, 0.02], look: 'face' },
    { id: 'armL', on: 'body', at: [-0.42, 1.5, 0], size: [0.17, 1.7, 0.17], mid: [0, -0.82, 0], look: 'skin' }, { id: 'armR', on: 'body', at: [0.42, 1.5, 0], size: [0.17, 1.7, 0.17], mid: [0, -0.82, 0], look: 'skin' },
    // The ruler: held like a staff, its end on the ground.
    { id: 'rod', on: 'armR', at: [0, -1.66, 0], size: [0.24, 6.4, 0.08], mid: [0, -1.9, 0], look: 'lead' },
    { id: 'stays', at: [0.42, 3.2, 0.68], size: [0.24, 6.4, 0.08], look: 'lead' },
    { id: 'legL', on: 'all', at: [-0.2, 1.9, 0], size: [0.24, 1.88, 0.26], mid: [0, -0.95, 0], look: 'cloth' }, { id: 'legR', on: 'all', at: [0.2, 1.9, 0], size: [0.24, 1.88, 0.26], mid: [0, -0.95, 0], look: 'cloth' },
    mark('line1', 0, 0, 9.5), mark('line2', 2.4, -30, 9.5), mark('line3', -2.4, 30, 9.5),
  ],
  stand: ['stands', 'stands2'], walk: ['strides', 'strides2'], loops: { stands: 4, stands2: 4, strides: 1.8, strides2: 1.8 },
  poses: {
    stands: [st(0, {}), st(2, { head: r(4, 10) }), st(4, {})],
    stands2: [st(0, {}, 0), st(2, { head: r(4, -10) }, 0), st(4, {}, 0)],
    strides: [st(0, { legL: r(-18), legR: r(18) }), st(0.9, { legL: r(18), legR: r(-18) }), st(1.8, { legL: r(-18), legR: r(18) })],
    strides2: [st(0, { legL: r(-18), legR: r(18) }, 0), st(0.9, { legL: r(18), legR: r(-18) }, 0), st(1.8, { legL: r(-18), legR: r(18) }, 0)],
    rule: ruler([['line1', 0, 1.5]], 2.8), rule2: ruler([['line1', 0, 1.6], ['line2', -30, 2.05]], 3.6), rule3: ruler([['line1', 0, 1.7], ['line3', 30, 2.15], ['line2', -30, 2.6]], 4.3),
    level: across(1), level2: across(-1), brace: leansOn(-1), brace2: leansOn(1),
    plumb: [st(0), st(0.45, { body: r(-10, 30), armR: r(-40), rod: r(-50) }), st(0.74, { body: r(-12, 34), armR: r(-30), rod: r(-60) }), st(0.86, { all: r(0, -10), body: r(26, -10), armR: r(-84), rod: r(-16) }), st(1.1, { all: r(0, -10), body: r(26, -10), armR: r(-84), rod: r(-16) }), st(1.9)],
    // The needle's own straightness hangs before its eyes.
    stand: [st(0), st(0.6, { body: r(10), head: r(20), armR: r(-50), rod: r(-20) }), st(1.6, { body: r(6), head: r(14), armR: r(-50), rod: r(-20) }, 6), st(2.7, { body: r(-4), head: r(-10), armR: r(-20) }, 0), st(3.4, {}, 0)],
    look1: gaze(4.1), look2: gaze(2.6), look3: gaze(1.3),
    hurt: [st(0, { body: r(-14) }), st(0.5)],
    open: [st(0, { body: r(-24), armL: r(-60, 0, -40), armR: r(-60, 0, 40) }), st(0.6, { all: m(0, -1.0, 0), body: r(44), head: r(30), legL: r(-70), legR: r(56), armR: r(-70), rod: r(-58) }), st(2.6, { all: m(0, -1.0, 0), body: r(42), head: r(30), legL: r(-70), legR: r(56), armR: r(-70), rod: r(-58) }), st(3)],
    // It falls; the ruler stays standing where it stood.
    dead: [st(0, {}, 0), st(1.3, { body: r(20), head: r(30) }, 0), st(1.34, { body: r(21), head: r(30), rod: no, stays: {} }, 0), st(2.4, { rod: no, stays: {}, all: m(0, 0.3, 0.6, [84, 0, 0]), armL: r(-170), armR: r(-170) }, 0), st(4, { rod: no, stays: {}, all: m(0, 0.24, 0.6, [87, 0, 0]), armL: r(-176), armR: r(-176) }, 0)],
  },
};

// ───────── The cold foundry ─────────

const hs = (t: number, p: Record<string, Put> = {}): Key => k(t, { body: r(12), head: r(16), armR: r(-52), armL: r(-46, 0, -14), ...p });
const lifted: Record<string, Put> = { body: r(-14, 14), head: r(16, -14), armR: r(-188, 0, 6), armL: r(-176, 0, -22), legL: r(-24), legR: r(22) };
const struck: Record<string, Put> = { body: r(42, -4), head: r(-10), armR: r(-88), armL: r(-84, 0, -16), legL: r(-34), legR: r(30) };
/** Up, a moment quite still, down; the hammer stays where it fell. */
const blow = (hit: number, free: number, from: Record<string, Put> = {}): Key[] => [hs(0, from), hs(hit * 0.55, lifted), hs(hit - 0.13, { ...lifted, body: r(-18, 16) }), hs(hit, struck), hs(hit + 0.3, struck), hs(Math.max(hit + 0.4, free - 0.5), struck), hs(free)];
const striker: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'cloth' },
    { id: 'body', on: 'all', at: [0, 0.86, 0], size: [0.56, 0.68, 0.34], mid: [0, 0.32, 0], look: 'cloth' },
    // An apron as stiff as a board.
    { id: 'apron', on: 'body', at: [0, -0.08, 0.2], size: [0.46, 0.96, 0.06], look: 'stone' },
    { id: 'head', on: 'body', at: [0, 0.68, 0.04], size: [0.24, 0.26, 0.26], mid: [0, 0.1, 0.02], look: 'skin' },
    { id: 'armR', on: 'body', at: [0.35, 0.56, 0], size: [0.17, 0.64, 0.17], mid: [0, -0.3, 0], look: 'skin' }, { id: 'armL', on: 'body', at: [-0.35, 0.56, 0], size: [0.15, 0.64, 0.15], mid: [0, -0.3, 0], look: 'skin' },
    { id: 'haft', on: 'armR', at: [0, -0.6, 0], size: [0.07, 1.4, 0.07], mid: [0, -0.5, 0], look: 'iron' }, { id: 'maul', on: 'haft', at: [0, -1.24, 0], size: [0.34, 0.3, 0.6], look: 'lead' },
    { id: 'legL', on: 'all', at: [-0.17, 0.86, 0], size: [0.2, 0.84, 0.22], mid: [0, -0.43, 0], look: 'cloth' }, { id: 'legR', on: 'all', at: [0.17, 0.86, 0], size: [0.2, 0.84, 0.22], mid: [0, -0.43, 0], look: 'cloth' },
  ],
  stand: ['stands', 'stands'], walk: ['trudge', 'trudge'], loops: { stands: 2.6, trudge: 1.2, work: 2.6 },
  poses: {
    stands: [hs(0), hs(1.3, { body: r(15), head: r(18), armR: r(-55) }), hs(2.6)],
    trudge: [hs(0, { armR: r(-40), haft: r(-116), legL: r(24), legR: r(-24) }), hs(0.6, { armR: r(-34), haft: r(-116), legL: r(-24), legR: r(24) }), hs(1.2, { armR: r(-40), haft: r(-116), legL: r(24), legR: r(-24) })],
    // While nobody comes: every 2.6 seconds, with room for the other one's blow.
    work: [hs(0), hs(0.7, lifted), hs(1.0, struck), hs(1.4, struck), hs(2.6)],
    first: blow(0.8, 2.6), second: blow(1.45, 3.1), again: blow(0.9, 2.55, struck), alone: blow(0.8, 1.3),
    // Both hands, arms wide, once round over the head, straight down before the feet.
    ring: [hs(0), hs(0.6, { body: r(-20), head: r(-10), armR: r(-170, 0, 34), armL: r(-170, 0, -34), haft: r(-20) }), hs(1.14, { all: m(0, 0.06, 0), body: r(-24), head: r(-14), armR: r(-176, 0, 38), armL: r(-176, 0, -38), haft: r(-24) }), hs(1.3, { all: m(0, -0.24, 0), body: r(50), head: r(-20), armR: r(-109), armL: r(-104), legL: r(-62), legR: r(46) }), hs(2.5, { all: m(0, -0.24, 0), body: r(48), head: r(-16), armR: r(-107), armL: r(-104), legL: r(-62), legR: r(46) }), hs(3.1)],
    // It has lost the count: the empty hands go on for a little.
    amiss: [hs(0, { body: r(-20, 20), armR: r(-60, 0, 40), armL: r(-60, 0, -40) }), hs(0.5, { all: m(0, -0.3, 0), body: r(26), head: r(24), armR: r(-80, 0, 8), armL: r(-20, 0, -14), legL: r(-72), legR: r(48) }), hs(1.7, { all: m(0, -0.3, 0), body: r(28), head: r(28), armR: r(-84, 0, 8), armL: r(-26, 0, -14), legL: r(-72), legR: r(48) }), hs(2.1)],
    hurt: [hs(0, { body: r(-18, 14), armR: r(-30, 0, 24) }), hs(0.6)],
    open: [hs(0, { body: r(-28), armR: r(-50, 0, 50), armL: r(-50, 0, -50) }), hs(0.5, { all: m(0, -0.38, 0), body: r(36), head: r(26), armR: r(-97), legL: r(-80), legR: r(52) }), hs(1.8, { all: m(0, -0.38, 0), body: r(34), head: r(26), armR: r(-95), legL: r(-80), legR: r(52) }), hs(2.2)],
    dead: [hs(0), hs(0.6, { all: m(0, -0.4, 0), body: r(30), legL: r(-86), legR: r(-20) }), hs(1.2, { all: m(0, 0.2, 0.2, [82, 0, 0]), body: r(4), armR: r(-150), armL: r(-120, 0, -30) }), hs(3, { all: m(0, 0.18, 0.2, [86, 0, 0]), body: r(2), armR: r(-156), armL: r(-126, 0, -30) })],
  },
};

/** The lead in the ladle lies level however the ladle is held; empty there is none. */
const la = (t: number, p: Record<string, Put> = {}, full = true): Key => k(t, { body: r(20), head: r(26), ladle: r(-74), splash: no, ...(full ? {} : { lead: no }), ...p });
const ladler: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'cloth' },
    { id: 'body', on: 'all', at: [0, 0.84, 0], size: [0.5, 0.72, 0.32], mid: [0, 0.34, 0], look: 'cloth' },
    { id: 'head', on: 'body', at: [0, 0.72, 0.06], size: [0.22, 0.28, 0.24], mid: [0, 0.1, 0.02], look: 'skin' },
    // Both arms have grown together into one long handle.
    { id: 'ladle', on: 'body', at: [0, 0.5, 0.12], size: [0.2, 0.6, 0.18], mid: [0, -0.28, 0], look: 'skin' }, { id: 'stem', on: 'ladle', at: [0, -0.56, 0], size: [0.09, 1.1, 0.09], mid: [0, -0.5, 0], look: 'iron' },
    { id: 'bowl', on: 'stem', at: [0, -1.08, 0], size: [0.46, 0.46, 0.26], mid: [0, -0.18, 0], look: 'iron' }, { id: 'lead', on: 'bowl', at: [0, -0.18, 0.1], size: [0.38, 0.38, 0.12], look: 'face' },
    { id: 'legL', on: 'all', at: [-0.14, 0.84, 0], size: [0.18, 0.82, 0.2], mid: [0, -0.42, 0], look: 'cloth' }, { id: 'legR', on: 'all', at: [0.14, 0.84, 0], size: [0.18, 0.82, 0.2], mid: [0, -0.42, 0], look: 'cloth' },
    { id: 'splash', at: [0, 0.04, 0], size: [1.2, 0.04, 6], mid: [0, 0, 3], look: 'face' },
  ],
  stand: ['holds', 'hollow'], walk: ['shuffle', 'hurries'], loops: { holds: 3, hollow: 2, shuffle: 1.6, hurries: 1 },
  poses: {
    holds: [la(0), la(1.5, { body: r(23), ladle: r(-77) }), la(3)],
    // Empty it is carried over the shoulder, upside down.
    hollow: [la(0, { body: r(24), ladle: r(-168, 0, 10) }, false), la(1, { body: r(28), ladle: r(-172, 0, 10) }, false), la(2, { body: r(24), ladle: r(-168, 0, 10) }, false)],
    shuffle: [la(0, { legL: r(16), legR: r(-16) }), la(0.8, { legL: r(-16), legR: r(16) }), la(1.6, { legL: r(16), legR: r(-16) })],
    hurries: [la(0, { body: r(30), ladle: r(-166, 0, 12), legL: r(28), legR: r(-28) }, false), la(0.5, { body: r(30), ladle: r(-166, 0, 4), legL: r(-28), legR: r(28) }, false), la(1, { body: r(30), ladle: r(-166, 0, 12), legL: r(28), legR: r(-28) }, false)],
    // Far back beside the hip, then one long low draw forward; the strip lies there from the feet outwards.
    pour: [la(0), la(0.6, { all: r(0, 34), body: r(4, 36), head: r(20, -50), ladle: r(56, 0, 10), legL: r(-20), legR: r(18) }), la(1.02, { all: r(0, 42), body: r(2, 42), head: r(20, -60), ladle: r(66, 0, 12), legL: r(-24), legR: r(20) }), la(1.1, { body: r(26), ladle: r(-76), legL: r(-30), legR: r(26), splash: { s: [1, 1, 0.3] } }), la(1.22, { body: r(30, -10), ladle: r(-98), legL: r(-32), legR: r(28), splash: {} }, false), la(2.2, { body: r(32, -10), ladle: r(-80), legL: r(-26), legR: r(22), splash: {} }, false), la(2.7, { body: r(28), ladle: r(-86), splash: {} }, false)],
    scoop: [la(0), la(0.45, { body: r(-14), head: r(20), ladle: r(-176), lead: no, legL: r(-16), legR: r(18) }), la(0.7, { body: r(-18), head: r(24), ladle: r(-186), lead: no, legL: r(-18), legR: r(20) }), la(0.8, { body: r(38), ladle: r(-86), lead: no, legL: r(-32), legR: r(28) }), la(1.4, { body: r(38), ladle: r(-84), lead: no, legL: r(-32), legR: r(28) }), la(1.9)],
    // Kneels at the edge and waits until it is quite level.
    fill: [la(0, { body: r(30), ladle: r(-90) }, false), la(0.5, { all: m(0, -0.36, 0), body: r(52), head: r(30), ladle: r(-106), legL: r(-80), legR: r(40) }, false), la(1.2, { all: m(0, -0.36, 0), body: r(54), head: r(34), ladle: r(-108), legL: r(-80), legR: r(40) }), la(1.7)],
    hurt: [la(0, { body: r(-16, 14), ladle: r(-50) }), la(0.6)],
    open: [la(0, { body: r(-26), ladle: r(-60, 0, 30) }, false), la(0.5, { all: m(0, -0.36, 0), body: r(44), head: r(30), ladle: r(-108), legL: r(-80), legR: r(46) }, false), la(1.9, { all: m(0, -0.36, 0), body: r(42), head: r(30), ladle: r(-106), legL: r(-80), legR: r(46) }, false), la(2.2, {}, false)],
    dead: [la(0, {}, false), la(0.9, { all: m(0, 0.18, 0.2, [84, 0, 0]), body: r(4), ladle: r(-168) }, false), la(3, { all: m(0, 0.16, 0.2, [87, 0, 0]), body: r(2), ladle: r(-172) }, false)],
  },
};

/** The same bones three times: low on four props, tall on two, long with its ribs spread. */
const lo = (t: number, p: Record<string, Put> = {}): Key => k(t, { core: m(0, -0.5, 0, [74, 0, 0]), armL: r(-74, 0, -14), armR: r(-74, 0, 14), foreL: { r: [20, 0, 0], s: [1, 0.5, 1] }, foreR: { r: [20, 0, 0], s: [1, 0.5, 1] }, legL: { r: [-30, 0, -10], s: [1, 0.62, 1] }, legR: { r: [-30, 0, 10], s: [1, 0.62, 1] }, spout: r(-60), ...p });
const ta = (t: number, p: Record<string, Put> = {}): Key => k(t, { core: m(0, 0.72, 0, [8, 0, 0]), armL: r(-10, 0, -6), armR: r(-10, 0, 6), foreL: r(-14), foreR: r(-14), legL: { r: [0, 0, -4], m: [0, 0.72, 0], s: [1, 1.76, 1] }, legR: { r: [0, 0, 4], m: [0, 0.72, 0], s: [1, 1.76, 1] }, ...p });
const lg = (t: number, p: Record<string, Put> = {}): Key => k(t, { core: r(14), armL: { r: [-20, 0, -62], s: [1, 1.2, 1] }, armR: { r: [-20, 0, 62], s: [1, 1.2, 1] }, foreL: { r: [-10, 0, 40], s: [1, 1.6, 1] }, foreR: { r: [-10, 0, -40], s: [1, 1.6, 1] }, ...p });
/** Fallen apart: the pieces lie round about, what it was lies bright between them. */
const heap = (t: number, out: number): Key => k(t, { core: m(0, -0.86, 0, [80, 0, 0]), barT: m(0.3 * out, 0.1, 0, [0, 0, 40 * out]), barB: m(-0.4 * out, -0.2, 0, [0, 0, -30 * out]), barL: m(-0.5 * out, 0, 0, [0, 0, 60 * out]), barR: m(0.6 * out, 0.1, 0, [0, 0, -50 * out]), armL: m(-0.5 * out, 0, 0, [-80, 0, -80]), armR: m(0.5 * out, 0, 0, [-80, 0, 80]), foreL: r(0, 0, 50), foreR: r(0, 0, -50), legL: m(-0.2 * out, -0.9, 0.2, [-88, 40 * out, 0]), legR: m(0.2 * out, -0.9, 0.2, [-88, -40 * out, 0]), spout: m(0, 0, 0.5 * out), seed: { s: [1 + 0.5 * out, 1 + 0.5 * out, 1 + 0.9 * out] } });
const miscast: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'lead' },
    { id: 'core', on: 'all', at: [0, 1.0, 0], look: 'lead' },
    // The shoulders are a window frame, the hands the ribs of an umbrella, the back is the spout of a kettle.
    { id: 'barT', on: 'core', at: [0, 0.56, 0], size: [0.86, 0.13, 0.15], look: 'lead' }, { id: 'barB', on: 'core', at: [0, 0, 0], size: [0.74, 0.13, 0.15], look: 'lead' }, { id: 'barL', on: 'core', at: [-0.36, 0.28, 0], size: [0.13, 0.52, 0.13], look: 'lead' }, { id: 'barR', on: 'core', at: [0.36, 0.28, 0], size: [0.13, 0.52, 0.13], look: 'lead' },
    { id: 'seed', on: 'core', at: [0, 0.28, 0], size: [0.2, 0.2, 0.12], look: 'face' }, { id: 'spout', on: 'core', at: [0.1, 0.5, -0.1], size: [0.13, 0.13, 0.5], mid: [0, 0.06, -0.24], look: 'stone' },
    { id: 'armL', on: 'core', at: [-0.46, 0.54, 0], size: [0.08, 0.7, 0.08], mid: [0, -0.34, 0], look: 'iron' }, { id: 'armR', on: 'core', at: [0.46, 0.54, 0], size: [0.08, 0.7, 0.08], mid: [0, -0.34, 0], look: 'iron' },
    { id: 'foreL', on: 'armL', at: [0, -0.68, 0], size: [0.06, 0.8, 0.06], mid: [0, -0.4, 0], look: 'iron' }, { id: 'foreR', on: 'armR', at: [0, -0.68, 0], size: [0.06, 0.8, 0.06], mid: [0, -0.4, 0], look: 'iron' },
    { id: 'legL', on: 'all', at: [-0.24, 0.98, 0], size: [0.13, 0.96, 0.13], mid: [0, -0.48, 0], look: 'lead' }, { id: 'legR', on: 'all', at: [0.24, 0.98, 0], size: [0.13, 0.96, 0.13], mid: [0, -0.48, 0], look: 'lead' },
  ],
  stand: ['crouches', 'towers', 'spreads'], walk: ['creeps', 'stalks', 'sways'], loops: { crouches: 2, towers: 3, spreads: 2.6, creeps: 0.8, stalks: 1.6, sways: 1.2 },
  poses: {
    crouches: [lo(0), lo(1, { core: m(0, -0.46, 0, [70, 0, 4]) }), lo(2)], towers: [ta(0), ta(1.5, { core: m(0, 0.68, 0, [12, 8, 0]) }), ta(3)], spreads: [lg(0), lg(1.3, { core: r(18, 10) }), lg(2.6)],
    creeps: [lo(0, { armL: r(-100, 0, -14), armR: r(-50, 0, 14) }), lo(0.4, { armL: r(-50, 0, -14), armR: r(-100, 0, 14) }), lo(0.8, { armL: r(-100, 0, -14), armR: r(-50, 0, 14) })],
    stalks: [ta(0, { legL: { r: [16, 0, -4], m: [0, 0.72, 0], s: [1, 1.76, 1] }, legR: { r: [-16, 0, 4], m: [0, 0.72, 0], s: [1, 1.76, 1] } }), ta(0.8, { legL: { r: [-16, 0, -4], m: [0, 0.72, 0], s: [1, 1.76, 1] }, legR: { r: [16, 0, 4], m: [0, 0.72, 0], s: [1, 1.76, 1] } }), ta(1.6, { legL: { r: [16, 0, -4], m: [0, 0.72, 0], s: [1, 1.76, 1] }, legR: { r: [-16, 0, 4], m: [0, 0.72, 0], s: [1, 1.76, 1] } })],
    sways: [lg(0, { core: r(14, 14), legL: r(22), legR: r(-22) }), lg(0.6, { core: r(14, -14), legL: r(-22), legR: r(22) }), lg(1.2, { core: r(14, 14), legL: r(22), legR: r(-22) })],
    // Flat on the ground and drawn back, quite still; then all of it at once.
    pounce: [lo(0), lo(0.45, { all: m(0, -0.12, -0.3), core: m(0, -0.56, -0.2, [82, 0, 0]), armL: r(-20, 0, -30), armR: r(-20, 0, 30) }), lo(0.7, { all: m(0, -0.14, -0.4), core: m(0, -0.58, -0.24, [84, 0, 0]), armL: r(-10, 0, -34), armR: r(-10, 0, 34) }), lo(0.85, { all: m(0, 0.36, 0.1), core: m(0, -0.3, 0.2, [64, 0, 0]), armL: r(-150, 0, -10), armR: r(-150, 0, 10) }), lo(1.1, { all: m(0, -0.1, 0.2), core: m(0, -0.5, 0.2, [84, 0, 0]), armL: r(-150, 0, -10), armR: r(-150, 0, 10) }), lo(1.8, { all: m(0, -0.14, 0.1), core: m(0, -0.56, 0.1, [88, 0, 0]), armL: r(-130, 0, -40), armR: r(-130, 0, 40) }), lo(2.2)],
    snap: [lo(0), lo(0.38, { core: m(0, -0.4, -0.2, [50, 0, 0]), armL: r(-110, 0, -60), armR: r(-110, 0, 60) }), lo(0.5, { core: m(0, -0.44, 0.3, [70, 0, 0]), armL: r(-150, 0, 16), armR: r(-150, 0, -16) }), lo(0.8, { core: m(0, -0.44, 0.3, [70, 0, 0]), armL: r(-150, 0, 16), armR: r(-150, 0, -16) }), lo(1.2)],
    // Stretches up once more, tips a little back, then its whole length comes down.
    topple: [ta(0), ta(0.6, { core: m(0, 0.78, -0.1, [-8, 0, 0]), armL: r(-170, 0, -10), armR: r(-170, 0, 10) }), ta(1.12, { all: r(-7), core: m(0, 0.8, -0.1, [-14, 0, 0]), armL: r(-178, 0, -8), armR: r(-178, 0, 8) }), ta(1.25, { all: r(66), core: m(0, 0.7, 0, [20, 0, 0]), armL: r(-170, 0, -8), armR: r(-170, 0, 8) }), ta(1.4, { all: m(0, 0.1, 0, [82, 0, 0]), core: m(0, 0.7, 0, [6, 0, 0]), armL: r(-176, 0, -8), armR: r(-176, 0, 8) }), ta(2.4, { all: m(0, 0.1, 0, [82, 0, 0]), core: m(0, 0.7, 0, [6, 0, 0]), armL: r(-176, 0, -30), armR: r(-176, 0, 30) }), ta(3)],
    stamp: [ta(0), ta(0.5, { core: m(0, 0.8, 0, [0, 0, 8]), legL: { r: [-70, 0, -4], m: [0, 0.72, 0], s: [1, 1.2, 1] } }), ta(0.8, { core: m(0, 0.84, 0, [0, 0, 10]), legL: { r: [-80, 0, -4], m: [0, 0.72, 0], s: [1, 1.2, 1] } }), ta(0.9, { core: m(0, 0.5, 0, [20, 0, 0]), armL: r(-20, 0, -70), armR: r(-20, 0, 70) }), ta(1.4, { core: m(0, 0.5, 0, [20, 0, 0]), armL: r(-20, 0, -60), armR: r(-20, 0, 60) }), ta(1.9)],
    // Both ribs wound up on one side, one long turn.
    sweep: [lg(0), lg(0.55, { core: r(8, 70), armR: { r: [-60, 40, 60], s: [1, 1.3, 1] }, foreR: { r: [0, 0, 0], s: [1, 2, 1] } }), lg(0.84, { core: r(6, 84), armR: { r: [-60, 44, 64], s: [1, 1.3, 1] }, foreR: { r: [0, 0, 0], s: [1, 2, 1] } }), lg(0.96, { core: r(14, 60), armR: { r: [-84, 20, 0], s: [1, 1.5, 1] }, foreR: { m: [0, -0.34, 0], s: [1, 3.2, 1] } }), lg(1.25, { core: r(14, -110), armR: { r: [-84, 10, 0], s: [1, 1.5, 1] }, foreR: { m: [0, -0.34, 0], s: [1, 3.2, 1] } }), lg(1.7, { core: r(16, -100), armR: { r: [-50, 0, 20], s: [1, 1.3, 1] }, foreR: { r: [0, 0, 0], s: [1, 2, 1] } }), lg(2.3)],
    lash: [lg(0), lg(0.5, { core: r(-4, -20), armL: { r: [-150, 0, -10], s: [1, 1.2, 1] }, foreL: { r: [-60, 0, 0], s: [1, 1.4, 1] } }), lg(0.7, { core: r(-8, -24), armL: { r: [-160, 0, -10], s: [1, 1.2, 1] }, foreL: { r: [-70, 0, 0], s: [1, 1.4, 1] } }), lg(0.76, { core: r(20, 14), armL: { r: [-104, 14, 0], s: [1, 1.7, 1] }, foreL: { m: [0, -0.48, 0], s: [1, 3.3, 1] } }), lg(0.95, { core: r(20, 14), armL: { r: [-104, 14, 0], s: [1, 1.7, 1] }, foreL: { m: [0, -0.48, 0], s: [1, 3.3, 1] } }), lg(1.7)],
    hurt: [lg(0, { core: r(-20, 20) }), lg(0.6)],
    open: [k(0, { core: r(-20) }), heap(0.35, 1), heap(1.8, 1), heap(2.3, 0.3)],
    // The pieces lie there; what was bright goes out last.
    dead: [k(0, { core: r(-20) }), heap(0.4, 1), heap(1.6, 1.3), { ...heap(3.4, 1.3), p: { ...heap(3.4, 1.3).p, seed: no } }],
  },
};

const tr = (t: number, p: Record<string, Put> = {}): Key => k(t, { body: r(28), head: r(-10), armR: r(-70, -8, 0), armL: r(-70, 8, 0), cutR: r(0, 0, 16), cutL: r(0, 0, -16), legL: r(-24), legR: r(20), ...p });
/** Both hands open wide at one side of what they mean to cut, then closed on it. */
const cut = (hit: number, free: number): Key[] => [tr(0), tr(hit * 0.62, { body: r(6), head: r(6), armR: r(-96, 40, 0), armL: r(-96, -40, 0), cutR: r(0, 0, 52), cutL: r(0, 0, -52) }), tr(hit - 0.1, { body: r(4), head: r(6), armR: r(-96, 46, 0), armL: r(-96, -46, 0), cutR: r(0, 0, 58), cutL: r(0, 0, -58) }), tr(hit, { body: r(40), armR: r(-112, -10, 0), armL: r(-112, 10, 0), cutR: r(0), cutL: r(0), legL: r(-44), legR: r(36) }), tr(hit + 0.4, { body: r(40), armR: r(-110, -10, 0), armL: r(-110, 10, 0), cutR: r(0), cutL: r(0), legL: r(-44), legR: r(36) }), tr(free)];
const trimmer: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'cloth' },
    { id: 'body', on: 'all', at: [0, 0.6, 0], size: [0.28, 0.5, 0.22], mid: [0, 0.23, 0], look: 'cloth' },
    // Nothing on it stands out: no nose, no ears.
    { id: 'head', on: 'body', at: [0, 0.48, 0.02], size: [0.2, 0.22, 0.2], mid: [0, 0.1, 0], look: 'skin' },
    { id: 'armL', on: 'body', at: [-0.17, 0.42, 0.04], size: [0.08, 0.36, 0.08], mid: [0, -0.16, 0], look: 'skin' }, { id: 'armR', on: 'body', at: [0.17, 0.42, 0.04], size: [0.08, 0.36, 0.08], mid: [0, -0.16, 0], look: 'skin' },
    // Each hand is a pair of blades.
    { id: 'cutL', on: 'armL', at: [0, -0.34, 0], size: [0.05, 0.62, 0.12], mid: [0, -0.3, 0], look: 'iron' }, { id: 'edgeL', on: 'armL', at: [0, -0.34, 0.03], size: [0.04, 0.6, 0.1], mid: [0, -0.3, 0], look: 'iron' },
    { id: 'cutR', on: 'armR', at: [0, -0.34, 0], size: [0.05, 0.62, 0.12], mid: [0, -0.3, 0], look: 'iron' }, { id: 'edgeR', on: 'armR', at: [0, -0.34, 0.03], size: [0.04, 0.6, 0.1], mid: [0, -0.3, 0], look: 'iron' },
    { id: 'legL', on: 'all', at: [-0.09, 0.6, 0], size: [0.11, 0.58, 0.13], mid: [0, -0.3, 0], look: 'cloth' }, { id: 'legR', on: 'all', at: [0.09, 0.6, 0], size: [0.11, 0.58, 0.13], mid: [0, -0.3, 0], look: 'cloth' },
  ],
  stand: ['snips'], walk: ['scurries'], loops: { snips: 1.6, scurries: 0.5 },
  poses: {
    snips: [tr(0), tr(0.4, { cutR: r(0, 0, 30), cutL: r(0, 0, -4) }), tr(0.8), tr(1.2, { cutR: r(0, 0, 4), cutL: r(0, 0, -30) }), tr(1.6)],
    scurries: [tr(0, { legL: r(-44), legR: r(36) }), tr(0.25, { all: m(0, 0.05, 0), legL: r(36), legR: r(-44) }), tr(0.5, { legL: r(-44), legR: r(36) })],
    clip: cut(0.62, 1.5), clip2: cut(0.45, 1.7), snip: cut(0.66, 1.8),
    // Down on its knees, every crumb, one after the other.
    tidy: [tr(0), ...[0.4, 0.8, 1.2, 1.6, 2.0].map((t, i) => tr(t, { all: m(0, -0.3, 0), body: r(60, i % 2 ? 16 : -16), head: r(20), armR: r(i % 2 ? -106 : -126), armL: r(i % 2 ? -126 : -106), cutR: r(0, 0, i % 2 ? 20 : 0), cutL: r(0, 0, i % 2 ? 0 : -20), legL: r(-86), legR: r(-70) })), tr(2.6)],
    hurt: [tr(0, { body: r(-20, 20), armR: r(-40, 0, 50), armL: r(-40, 0, -50) }), tr(0.6)],
    open: [tr(0, { body: r(-30), armR: r(-40, 0, 60), armL: r(-40, 0, -60) }), tr(0.4, { all: m(0, -0.3, 0), body: r(-10), head: r(20), armR: r(-44, 0, 40), armL: r(-44, 0, -40), legL: r(-86), legR: r(-80) }), tr(1.9, { all: m(0, -0.3, 0), body: r(-6), head: r(24), armR: r(-44, 0, 40), armL: r(-44, 0, -40), legL: r(-86), legR: r(-80) }), tr(2.2)],
    dead: [tr(0), tr(0.7, { all: m(0, 0.12, 0, [0, 0, 80]), body: r(50), legL: r(-90), legR: r(-90) }), tr(3, { all: m(0, 0.12, 0, [0, 0, 84]), body: r(60), legL: r(-100), legR: r(-100) })],
  },
};

// ───────── The street of the morning weighing ─────────

const wg = (t: number, p: Record<string, Put> = {}): Key => k(t, { body: r(34), head: r(-16), armL: r(-60, 0, -10), armR: r(-52, 0, 8), beam: r(-34), legL: r(-10), legR: r(8), ...p });
const FRONT: Record<string, Put> = { body: r(20), beam: r(16), head: r(0), armR: r(-40, 0, 8) }, FELL: Record<string, Put> = { all: m(0, -0.12, 0), body: r(52), beam: r(-24), head: r(-26), armR: r(-70, 0, 8), legL: r(-30), legR: r(26) };
const weigher: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'cloth' },
    { id: 'body', on: 'all', at: [0, 1.16, 0], size: [0.44, 1.1, 0.28], mid: [0, 0.52, 0], look: 'cloth' },
    // Pans one above the other, as a backbone.
    { id: 'pan1', on: 'body', at: [0, 0.2, -0.22], size: [0.5, 0.06, 0.24], look: 'iron' }, { id: 'pan2', on: 'body', at: [0, 0.46, -0.24], size: [0.6, 0.06, 0.28], look: 'iron' }, { id: 'pan3', on: 'body', at: [0, 0.72, -0.24], size: [0.54, 0.06, 0.26], look: 'iron' },
    { id: 'head', on: 'body', at: [0, 1.08, 0.06], size: [0.24, 0.3, 0.26], mid: [0, 0.12, 0.04], look: 'face' },
    // The beam over its shoulders: a pan before it, the weight behind.
    { id: 'beam', on: 'body', at: [0.0, 1.0, -0.16], size: [0.08, 0.08, 3.5], look: 'stone' },
    { id: 'dish', on: 'beam', at: [0, -0.16, 1.7], size: [0.6, 0.08, 0.6], look: 'iron' }, { id: 'poise', on: 'beam', at: [0, -0.16, -1.66], size: [0.34, 0.4, 0.34], look: 'lead' },
    { id: 'armL', on: 'body', at: [-0.3, 0.96, 0], size: [0.12, 1.0, 0.12], mid: [0, -0.48, 0], look: 'skin' }, { id: 'armR', on: 'body', at: [0.3, 0.96, 0], size: [0.12, 1.0, 0.12], mid: [0, -0.48, 0], look: 'skin' },
    { id: 'hook', on: 'armR', at: [0, -1.02, 0.06], size: [0.07, 0.3, 0.16], look: 'iron' },
    { id: 'legL', on: 'all', at: [-0.13, 1.16, 0], size: [0.16, 1.14, 0.18], mid: [0, -0.58, 0], look: 'cloth' }, { id: 'legR', on: 'all', at: [0.13, 1.16, 0], size: [0.16, 1.14, 0.18], mid: [0, -0.58, 0], look: 'cloth' },
  ],
  stand: ['waits'], walk: ['rounds'], loops: { waits: 4, rounds: 1.5 },
  poses: {
    waits: [wg(0), wg(2, { beam: r(-32, 0, 3) }), wg(4)], rounds: [wg(0, { legL: r(24), legR: r(-24) }), wg(0.75, { legL: r(-24), legR: r(24), beam: r(-32) }), wg(1.5, { legL: r(24), legR: r(-24) })],
    // Bends until the pan lies before his feet, and looks at the needle.
    weigh: [wg(0), wg(0.7, { body: r(56), beam: r(-28), head: r(-30), legL: r(-16) }), wg(1.6, { body: r(58), beam: r(-30), head: r(-34, 14), legL: r(-16) }), wg(2.2)],
    nod: [wg(0), wg(0.35, { head: r(14) }), wg(0.7, { head: r(-12) }), wg(1.4)],
    bend: [wg(0), wg(0.7, { all: m(0, -0.2, 0), body: r(74), beam: r(-52), head: r(6), armL: r(-84), armR: r(-84), legL: r(-40), legR: r(24) }), wg(2.8, { all: m(0, -0.2, 0), body: r(76), beam: r(-54), head: r(10), armL: r(-86), armR: r(-86), legL: r(-40), legR: r(24) }), wg(3.4)],
    dip: [wg(0), wg(0.5, { ...FRONT, body: r(8), beam: r(16) }), wg(0.76, { ...FRONT, body: r(6), beam: r(20) }), wg(0.9, FELL), wg(1.6, FELL), wg(2.1)],
    tail: [wg(0), wg(0.5, { body: r(50), beam: r(-30), head: r(-20) }), wg(0.76, { body: r(40), beam: r(-60), head: r(-10) }), wg(0.9, { all: m(0, -0.1, -0.1), body: r(4), beam: r(-66), head: r(0), legL: r(-20), legR: r(20) }), wg(1.6, { all: m(0, -0.1, -0.1), body: r(4), beam: r(-66), head: r(0), legL: r(-20), legR: r(20) }), wg(2.1)],
    round: [wg(0), wg(0.4, { all: r(0, 40), body: r(24), beam: r(-24) }), wg(0.76, { all: r(0, 56), body: r(20), beam: r(-20) }), wg(1.05, { all: r(0, -170), body: r(24), beam: r(-20), legL: r(-24), legR: r(24) }), wg(1.5, { all: r(0, -330), body: r(28), beam: r(-26) }), wg(2.3, { all: r(0, -360) })],
    kick: [wg(0), wg(0.45, { body: r(-16), head: r(14), legR: r(34), beam: r(34) }), wg(0.54, { body: r(-14), head: r(12), legR: r(20), beam: r(30) }), wg(0.6, { body: r(-6), legR: r(-78), beam: r(6) }), wg(0.85, { body: r(-4), legR: r(-70), beam: r(4) }), wg(1.4)],
    hurt: [wg(0, { body: r(16, 14), beam: r(-16, 0, 8) }), wg(0.6)],
    open: [wg(0, { body: r(6) }), wg(0.5, { all: m(0, -0.5, 0), body: r(60), beam: r(-60, 0, 14), legL: r(-86), legR: r(50), armL: r(-60), armR: r(-60) }), wg(1.9, { all: m(0, -0.5, 0), body: r(58), beam: r(-58, 0, 14), legL: r(-86), legR: r(50), armL: r(-60), armR: r(-60) }), wg(2.2)],
    dead: [wg(0), wg(0.8, { all: m(0, -0.6, 0), body: r(50), beam: r(-50), legL: r(-90), legR: r(20) }), wg(1.6, { all: m(0, -0.98, 0.1), body: r(84), beam: r(-84, 24, 0), head: r(10), armL: r(-170), armR: r(-170), legL: r(84), legR: r(80) }), wg(3, { all: m(0, -1.0, 0.1), body: r(86), beam: r(-86, 24, 0), head: r(10), armL: r(-172), armR: r(-172), legL: r(86), legR: r(82) })],
  },
};

/** Between the boards nothing is seen of it but the tips of its fingers. */
const uf = (t: number, p: Record<string, Put> = {}): Key => k(t, { all: m(0, -1.3, 0), ...p });
const HANDS: Record<string, Put> = { all: m(0, -0.94, 0), armL: r(-176, 0, -16), armR: r(-178, 0, 10), board: m(0, 0.24, -0.3, [-46, 0, 0]), left: m(-0.06, 0.22, -0.1, [-12, 0, 16]), right: m(0.06, 0.2, -0.1, [-10, 0, -17]) };
const underfloor: Figure = {
  parts: [
    { id: 'board', at: [0, 0.02, 0], size: [0.34, 0.06, 1.3], look: 'cloth' }, { id: 'left', at: [-0.44, -0.06, 0.1], size: [0.44, 0.06, 1.2], look: 'cloth' }, { id: 'right', at: [0.46, -0.06, -0.06], size: [0.46, 0.06, 1.2], look: 'cloth' }, { id: 'all', at: [0, 0, 0], look: 'skin' },
    { id: 'body', on: 'all', at: [0, 0.1, 0], size: [0.5, 0.84, 0.1], mid: [0, 0.4, 0], look: 'cloth' }, { id: 'head', on: 'body', at: [0, 0.86, 0], size: [0.24, 0.24, 0.12], mid: [0, 0.1, 0], look: 'face' },
    { id: 'armL', on: 'body', at: [-0.24, 0.7, 0], size: [0.09, 1.0, 0.09], mid: [0, -0.48, 0], look: 'skin' }, { id: 'armR', on: 'body', at: [0.24, 0.7, 0], size: [0.09, 1.0, 0.09], mid: [0, -0.48, 0], look: 'skin' },
    { id: 'palmL', on: 'armL', at: [0, -1.04, 0], size: [0.18, 0.2, 0.06], look: 'skin' }, { id: 'palmR', on: 'armR', at: [0, -1.04, 0], size: [0.18, 0.2, 0.06], look: 'skin' },
  ],
  stand: ['listens'], walk: ['drags'], loops: { listens: 4, drags: 1.2 },
  poses: {
    listens: [uf(0), uf(2, { board: m(0, 0.015, 0) }), uf(4)], drags: [uf(0), uf(0.6, { board: m(0, 0.03, 0, [2, 0, 0]) }), uf(1.2)],
    // Whoever stands on it hides the middle one from the eye, so the boards on both sides of him come up as well.
    clutch: [uf(0), uf(0.3, { board: m(0, 0.06, 0, [-6, 0, 0]), left: m(0, 0.17, 0, [-7, 0, 6]), right: m(0, 0.14, 0, [-5, 0, -6]) }), uf(0.6, { board: m(0, 0.12, -0.1, [-16, 0, 0]), left: m(0, 0.32, -0.1, [-18, 0, 14]), right: m(0, 0.28, -0.1, [-15, 0, -15]), all: m(0, -1.24, 0), armL: r(-178, 0, -8), armR: r(-178, 0, 8) }), uf(0.75, HANDS), uf(1.1, { ...HANDS, armL: r(-150, 0, -30), armR: r(-120, 0, 30) }), uf(2.3, { ...HANDS, armL: r(-140, 0, -34), armR: r(-116, 0, 34) }), uf(2.7)],
    hurt: [uf(0, { ...HANDS, armL: r(-176, 0, -40), armR: r(-176, 0, 40) }), uf(0.6)],
    // Long and flat it is pulled out over the boards.
    open: [uf(0, HANDS), k(0.5, { board: m(0, 0.24, -0.5, [-60, 0, 0]), all: m(0, 0.02, -0.3, [87, 0, 0]), armL: r(-170, 0, -20), armR: r(-170, 0, 20) }), k(1.8, { board: m(0, 0.24, -0.5, [-60, 0, 0]), all: m(0, 0.02, -0.3, [87, 0, 0]), armL: r(-166, 0, -24), armR: r(-166, 0, 24) }), uf(2.2)],
    dead: [uf(0, HANDS), uf(1.2, { ...HANDS, armL: r(-130, 0, -30), armR: r(-110, 0, 30), board: m(0, 0.1, -0.2, [-20, 0, 0]) }), uf(3, { all: m(0, -1.02, 0), armL: r(-108, 0, -30), armR: r(-100, 0, 30), board: m(0, 0.08, -0.2, [-10, 0, 0]) })],
  },
};

/** Flat as a shirt. The feet hang a hand's breadth above the ground; it moves as slowly as the sheets beside it. */
const hg = (t: number, p: Record<string, Put> = {}): Key => k(t, { armL: r(0, 0, -14), armR: r(0, 0, 14), ...p });
const hungout: Figure = {
  parts: [
    { id: 'all', at: [0, 2.3, 0], look: 'cloth' }, { id: 'pegL', on: 'all', at: [-0.24, 0.04, 0], size: [0.05, 0.18, 0.08], look: 'stone' }, { id: 'pegR', on: 'all', at: [0.24, 0.04, 0], size: [0.05, 0.18, 0.08], look: 'stone' },
    { id: 'body', on: 'all', at: [0, 0, 0], size: [0.62, 0.86, 0.05], mid: [0, -0.46, 0], look: 'cloth' }, { id: 'head', on: 'body', at: [0, -0.06, 0.06], size: [0.24, 0.28, 0.04], mid: [0, -0.1, 0.02], look: 'face' },
    { id: 'armL', on: 'body', at: [-0.36, -0.08, 0], size: [0.15, 0.9, 0.04], mid: [0, -0.44, 0], look: 'cloth' }, { id: 'armR', on: 'body', at: [0.36, -0.08, 0], size: [0.15, 0.9, 0.04], mid: [0, -0.44, 0], look: 'cloth' },
    { id: 'low', on: 'body', at: [0, -0.92, 0], size: [0.56, 0.98, 0.045], mid: [0, -0.48, 0], look: 'cloth' },
  ],
  stand: ['hangs'], walk: ['hangs'], loops: { hangs: 5 },
  poses: {
    hangs: [hg(0, { low: r(-3) }), hg(2.5, { body: r(3), low: r(5), armL: r(4, 0, -14), armR: r(-4, 0, 14) }), hg(5, { low: r(-3) })],
    drop: [hg(0), hg(0.55, { body: r(-34), low: r(-40), armL: r(-60, 0, -50), armR: r(-60, 0, 50) }), hg(0.8, { all: m(0, 0.16, 0), body: r(-54), low: r(-30), armL: r(-80, 0, -70), armR: r(-80, 0, 70) }), hg(0.9, { all: m(0, -0.3, 0.2), body: r(-20), low: r(20), armL: r(-80, 0, -20), armR: r(-80, 0, 20) }), hg(1.1, { all: m(0, -0.5, 0.2), body: r(-10), low: r(16), armL: r(-90, 0, 10), armR: r(-90, 0, -10) }), hg(2.2, { all: m(0, -0.4, 0.1), body: r(-6), low: r(8), armL: r(-40, 0, 0), armR: r(-40, 0, 0) }), hg(2.7)],
    slap: [hg(0), hg(0.5, { all: r(0, 40), armR: r(60, 0, 50) }), hg(0.65, { all: r(0, -20), body: r(-8), armR: r(-80, 0, 20) }), hg(0.8, { all: r(0, -46), body: r(-8), armR: r(-90, 0, -10) }), hg(1.5)],
    hurt: [hg(0, { body: r(24), low: r(14) }), hg(0.6)],
    open: [hg(0, { body: r(30) }), hg(0.6, { body: r(10, 0, 20), low: r(6), pegL: no }), hg(1.8, { body: r(6, 0, 24), low: r(4), pegL: no }), hg(2.2)],
    // The line is cut. It comes down slowly and lies as somebody's washing lies.
    dead: [hg(0), hg(1.2, { all: m(0, -0.8, 0.1, [-16, 0, 6]), low: r(-20), armL: r(-20, 0, -50), armR: r(-20, 0, 50) }), hg(2.4, { all: m(0, -1.7, 0.4, [-50, 10, 0]), low: r(-30), armL: r(-20, 0, -60), armR: r(-20, 0, 60) }), hg(3.4, { all: m(0, -2.24, 0.8, [-88, 14, 0]), low: r(-1), armL: r(0, 0, -70), armR: r(0, 0, 60) }), hg(4, { all: m(0, -2.25, 0.8, [-89, 14, 0]), armL: r(0, 0, -70), armR: r(0, 0, 60) })],
  },
};

// ───────── The low pan ─────────

/** Down on its face with the stone on its back: only the stone is above the ground, a finger higher than its neighbours. */
const under = (t: number, up = 0, tilt = 0): Key => k(t, { all: m(0, -1.13 + up, -0.44, [0, 0, tilt]), body: r(89), head: r(20), armL: r(-150), armR: r(-150), legL: r(86), legR: r(86) });
const pv = (t: number, p: Record<string, Put> = {}): Key => k(t, { body: r(30), head: r(-6), armL: r(-150, 0, 16), armR: r(-150, 0, -16), legL: r(-14), legR: r(12), ...p });
const paving: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'cloth' },
    { id: 'body', on: 'all', at: [0, 0.86, 0], size: [0.54, 0.76, 0.3], mid: [0, 0.36, 0], look: 'cloth' },
    { id: 'slab', on: 'body', at: [0, 0.44, -0.24], size: [1.24, 1.24, 0.15], look: 'stone' },
    { id: 'head', on: 'body', at: [0, 0.76, 0.06], size: [0.24, 0.26, 0.24], mid: [0, 0.08, 0.04], look: 'skin' },
    { id: 'armL', on: 'body', at: [-0.34, 0.6, 0], size: [0.15, 0.74, 0.15], mid: [0, -0.35, 0], look: 'skin' }, { id: 'armR', on: 'body', at: [0.34, 0.6, 0], size: [0.15, 0.74, 0.15], mid: [0, -0.35, 0], look: 'skin' },
    { id: 'legL', on: 'all', at: [-0.16, 0.86, 0], size: [0.2, 0.84, 0.22], mid: [0, -0.43, 0], look: 'cloth' }, { id: 'legR', on: 'all', at: [0.16, 0.86, 0], size: [0.2, 0.84, 0.22], mid: [0, -0.43, 0], look: 'cloth' },
  ],
  stand: ['lies', 'stoops'], walk: ['lies', 'trudge'], loops: { lies: 2, stoops: 3, trudge: 1.6 },
  poses: {
    lies: [under(0), under(2)],
    stoops: [pv(0), pv(1.5, { body: r(34), head: r(-10) }), pv(3)],
    trudge: [pv(0, { legL: r(22), legR: r(-22) }), pv(0.8, { legL: r(-22), legR: r(22) }), pv(1.6, { legL: r(22), legR: r(-22) })],
    // It lifts a hand's breadth and settles, twice.
    tremble: [under(0), under(0.2, 0.09, 3), under(0.36, 0.02), under(0.58, 0.13, -4), under(0.75, 0.05), under(1.2, 0.05)],
    heave: [under(0, 0.1), pv(0.14, { all: m(0, -0.2, 0), body: r(50), legL: r(-50), legR: r(40) }), pv(0.3, { body: r(6), head: r(10) }), pv(1.2, { body: r(12), head: r(6) }), pv(1.7)],
    // Too heavy: the stone comes up a little on one side, the hands look out, and that is all.
    pinned: [under(0, 0.05), k(0.3, { ...under(0, 0.16, 5).p, armL: r(-176, 0, -60), armR: r(-176, 0, 60) }), k(1.4, { ...under(0, 0.12, 3).p, armL: r(-176, 0, -70), armR: r(-176, 0, 70) }), k(2.8, { ...under(0, 0.14, 4).p, armL: r(-176, 0, -60), armR: r(-176, 0, 60) }), under(3.1)],
    // It takes hold of the stone over its head and brings all of it down.
    slab: [pv(0), pv(0.6, { body: r(-6), head: r(10), armL: r(-184, 0, 20), armR: r(-184, 0, -20), slab: m(0, 0.9, 0.1) }), pv(1.0, { body: r(-14), head: r(14), armL: r(-190, 0, 20), armR: r(-190, 0, -20), slab: m(0, 1.0, 0) }), pv(1.2, { all: m(0, -0.34, 0.1), body: r(84), armL: r(-168, 0, 14), armR: r(-168, 0, -14), slab: m(0, 1.0, 0.34, [16, 0, 0]), legL: r(-66), legR: r(50) }), pv(2.4, { all: m(0, -0.34, 0.1), body: r(84), armL: r(-168, 0, 14), armR: r(-168, 0, -14), slab: m(0, 1.0, 0.34, [16, 0, 0]), legL: r(-66), legR: r(50) }), pv(3)],
    edge: [pv(0), pv(0.5, { all: r(0, -40), body: r(26, -30), slab: r(0, 0, 0) }), pv(0.75, { all: r(0, 70), body: r(34, 30) }), pv(0.9, { all: r(0, 100), body: r(34, 30) }), pv(1.6)],
    shell: [pv(0), pv(0.3, { all: m(0, -0.5, -0.2), body: r(70), legL: r(-70), legR: r(60) }), under(0.6), under(0.9)],
    hurt: [pv(0, { body: r(6, 14) }), pv(0.6)],
    open: [pv(0, { body: r(-10) }), pv(0.5, { all: m(0, -0.36, 0), body: r(20), head: r(20), armL: r(-40, 0, -20), armR: r(-40, 0, 20), legL: r(-80), legR: r(46) }), pv(1.9, { all: m(0, -0.36, 0), body: r(20), head: r(20), armL: r(-40, 0, -20), armR: r(-40, 0, 20), legL: r(-80), legR: r(46) }), pv(2.2)],
    dead: [pv(0), under(0.7, 0.2), under(1.2), under(3)],
  },
};

type Limbs = { body?: Put; head?: Put; armL?: Put; armR?: Put; legL?: Put; legR?: Put; root?: Put };
const one = (id: 'a' | 'b', q: Limbs): Record<string, Put> => Object.fromEntries(Object.entries(q).map(([n, v]) => [n === 'root' ? id : id + '-' + n, v as Put]));
/** Who carries, and who hangs on the back with the eyes shut. */
const below: Limbs = { body: r(34), head: r(-20), armL: r(-10, 0, -16), armR: r(-10, 0, 16), legL: r(-12), legR: r(12) }, onto: Limbs = { root: m(0, 0.66, -0.36), body: r(22), head: r(40), armL: r(-74, 0, 14), armR: r(-74, 0, -14), legL: r(-66, 0, -18), legR: r(-66, 0, 18) };
/** `turned`: the other one carries by now. */
const tt = (t: number, turned: boolean, low: Limbs = {}, high: Limbs = {}, all: Put = {}): Key => k(t, { all, ...one(turned ? 'b' : 'a', { ...below, ...low }), ...one(turned ? 'a' : 'b', { ...onto, ...high }) });
const person = (id: 'a' | 'b', look: Part['look']): Part[] => [
  { id, on: 'all', at: [0, 0, 0], look }, { id: id + '-body', on: id, at: [0, 0.8, 0], size: [0.4, 0.62, 0.24], mid: [0, 0.3, 0], look }, { id: id + '-head', on: id + '-body', at: [0, 0.62, 0.03], size: [0.2, 0.24, 0.22], mid: [0, 0.1, 0.02], look: 'skin' },
  { id: id + '-armL', on: id + '-body', at: [-0.25, 0.54, 0], size: [0.11, 0.62, 0.11], mid: [0, -0.3, 0], look: 'skin' }, { id: id + '-armR', on: id + '-body', at: [0.25, 0.54, 0], size: [0.11, 0.62, 0.11], mid: [0, -0.3, 0], look: 'skin' },
  { id: id + '-legL', on: id, at: [-0.12, 0.8, 0], size: [0.15, 0.78, 0.17], mid: [0, -0.4, 0], look }, { id: id + '-legR', on: id, at: [0.12, 0.8, 0], size: [0.15, 0.78, 0.17], mid: [0, -0.4, 0], look }];
const bothOf = (turned: boolean): Record<string, Key[]> => ({
  carries: [tt(0, turned), tt(1.5, turned, { body: r(38) }, { head: r(44) }), tt(3, turned)],
  walks: [tt(0, turned, { legL: r(24), legR: r(-24) }), tt(0.7, turned, { legL: r(-24), legR: r(24) }), tt(1.4, turned, { legL: r(24), legR: r(-24) })],
  // Hitches the other one up first, then the shoulder.
  bump: [tt(0, turned), tt(0.3, turned, { body: r(20) }, { root: m(0, 0.9, -0.34) }), tt(0.55, turned, { body: r(10, 40), legL: r(30), legR: r(-26) }, { root: m(0, 0.68, -0.4) }), tt(0.8, turned, { body: r(48, -30), legL: r(-40), legR: r(34) }, { root: m(0, 0.6, -0.3), legL: r(-20), legR: r(-20) }), tt(1.2, turned, { body: r(48, -30), legL: r(-40), legR: r(34) }, { root: m(0, 0.6, -0.3) }), tt(2, turned)],
  // The legs of the one on the back float up; then both go round.
  swing: [tt(0, turned), tt(0.55, turned, { body: r(28) }, { root: m(0, 0.7, -0.4), legL: r(30, 0, -10), legR: r(30, 0, 10) }, r(0, -30)), tt(0.86, turned, { body: r(26) }, { root: m(0, 0.72, -0.44), legL: r(56, 0, -8), legR: r(56, 0, 8) }, r(0, -44)), tt(1.15, turned, { body: r(30) }, { root: m(0, 0.7, -0.6), body: r(60), legL: r(30), legR: r(30) }, r(0, 320)), tt(1.8, turned, {}, {}, r(0, 356)), tt(2.6, turned, {}, {}, r(0, 360))],
  sag: [tt(0, turned), tt(0.6, turned, { body: r(56) }, { root: m(0, 0.6, -0.2) }), tt(0.9, turned, { body: r(-10), legL: r(-60), legR: r(-60) }, { root: m(0, 0.1, -0.5), body: r(-30) }, m(0, 0.1, -0.3, [-66, 0, 0])), tt(2, turned, { body: r(-6), legL: r(-60), legR: r(-60) }, { root: m(0, 0.1, -0.5), body: r(-30) }, m(0, 0.1, -0.3, [-64, 0, 0])), tt(2.8, turned)],
  hurt: [tt(0, turned, { body: r(8, 14) }), tt(0.6, turned)],
  open: [tt(0, turned, { body: r(10) }), tt(0.5, turned, { body: r(50), legL: r(-80), legR: r(60) }, { root: m(0, 0.4, -0.3) }, m(0, -0.34, 0)), tt(1.9, turned, { body: r(48), legL: r(-80), legR: r(60) }, { root: m(0, 0.4, -0.3) }, m(0, -0.34, 0)), tt(2.2, turned)],
});
const first2 = bothOf(false), then2 = bothOf(true);
const turntaker: Figure = {
  parts: [{ id: 'all', at: [0, 0, 0], look: 'cloth' }, ...person('a', 'cloth'), ...person('b', 'stone')],
  stand: ['carries', 'carries2'], walk: ['walks', 'walks2'], loops: { carries: 3, carries2: 3, walks: 1.4, walks2: 1.8 },
  poses: {
    ...first2, carries2: then2.carries, walks2: then2.walks.map((q) => ({ ...q, t: q.t * 1.8 / 1.4 })), open2: then2.open,
    bump2: then2.bump, swing2: then2.swing, sag: then2.sag,
    // Down on the knees; the one on the back stands on the ground for the first time, goes round, and takes the other one up.
    kneel: [tt(0, false, { body: r(50), legL: r(-80), legR: r(60) }, { root: m(0, 0.3, -0.4) }, m(0, -0.34, 0)),
      k(1.0, { ...one('a', { ...below, root: m(0, -0.36, 0.3), body: r(56), legL: r(-84), legR: r(70) }), ...one('b', { root: m(-0.1, 0, -0.5), body: r(10), head: r(30), armL: r(-20), armR: r(-20) }) }),
      k(1.9, { ...one('a', { ...below, root: m(0, -0.36, -0.2), body: r(60), legL: r(-84), legR: r(70) }), ...one('b', { root: m(0, -0.3, 0.4), body: r(40), head: r(10), armL: r(10), armR: r(10), legL: r(-76), legR: r(50) }) }),
      tt(2.9, true, { body: r(46), legL: r(-60), legR: r(40) }, { root: m(0, 0.5, -0.36) }, m(0, -0.2, 0)), tt(3.6, true)],
    dead: [tt(0, true), tt(0.9, true, { body: r(20), legL: r(-80), legR: r(-20) }, { root: m(0, 0.2, -0.4) }, m(0, -0.3, 0)), k(1.8, { ...one('b', { root: m(-0.4, 0.14, 0, [0, 0, 86]), body: r(20) }), ...one('a', { root: m(0.5, 0.14, 0, [0, 0, 84]), body: r(26) }) }), k(3, { ...one('b', { root: m(-0.4, 0.12, 0, [0, 0, 88]), body: r(24) }), ...one('a', { root: m(0.5, 0.12, 0, [0, 0, 87]), body: r(30) }) })],
  },
};

/** Below the surface nothing is seen of it but a low wave. */
const sk = (t: number, p: Record<string, Put> = {}): Key => k(t, { all: m(0, -1.4, 0), ...p });
const sunk: Figure = {
  parts: [
    { id: 'wave', at: [0, 0.03, 0], size: [0.8, 0.07, 0.5], look: 'face' }, { id: 'wake', at: [0, 0.02, -0.5], size: [0.5, 0.05, 0.5], look: 'face' },
    { id: 'all', at: [0, 0, 0], look: 'skin' },
    { id: 'body', on: 'all', at: [0, 0.1, 0], size: [0.4, 0.8, 0.24], mid: [0, 0.4, 0], look: 'cloth' }, { id: 'head', on: 'body', at: [0, 0.82, 0], size: [0.22, 0.26, 0.24], mid: [0, 0.12, 0], look: 'skin' },
    { id: 'armL', on: 'body', at: [-0.27, 0.72, 0], size: [0.12, 0.9, 0.12], mid: [0, -0.44, 0], look: 'skin' }, { id: 'armR', on: 'body', at: [0.27, 0.72, 0], size: [0.12, 0.9, 0.12], mid: [0, -0.44, 0], look: 'skin' },
    { id: 'palmL', on: 'armL', at: [0, -0.92, 0], size: [0.2, 0.2, 0.1], look: 'skin' }, { id: 'palmR', on: 'armR', at: [0, -0.92, 0], size: [0.2, 0.2, 0.1], look: 'skin' },
  ],
  stand: ['still'], walk: ['ripples'], loops: { still: 3, ripples: 0.9 },
  poses: {
    still: [sk(0, { wave: { s: [0.6, 0.5, 0.6] }, wake: no }), sk(1.5, { wave: { s: [0.8, 0.5, 0.8] }, wake: no }), sk(3, { wave: { s: [0.6, 0.5, 0.6] }, wake: no })],
    ripples: [sk(0), sk(0.45, { wave: { s: [1.2, 1.3, 1] }, wake: { s: [1.4, 1, 1.2] } }), sk(0.9)],
    // The wave stops at his feet and is wider than he is (he stands between it and the eye); the finger tips stand in it before they close.
    reach: [sk(0), sk(0.3, { wave: { s: [2.2, 1.6, 2.4] }, wake: no, all: m(0, -1.4, 0), armL: r(-180, 0, -34), armR: r(-180, 0, 34) }), sk(0.55, { wave: { s: [2.3, 1.8, 2.6] }, wake: no, all: m(0, -1.2, 0), armL: r(-180, 0, -40), armR: r(-180, 0, 40) }), sk(0.64, { wake: no, all: m(0, -1.0, 0), armL: r(-176, 0, 12), armR: r(-176, 0, -12) }), sk(2.05, { wake: no, all: m(0, -1.02, 0), armL: r(-150, 0, -20), armR: r(-150, 0, 20) }), sk(2.4)],
    pull: [sk(0, { wake: no, all: m(0, -1.0, 0), armL: r(-176, 0, 12), armR: r(-176, 0, -12) }), sk(0.3, { wake: no, all: m(0, -0.86, 0), armL: r(-172, 0, 12), armR: r(-172, 0, -12) }), sk(0.5, { wake: no, all: m(0, -1.4, 0), armL: r(-176, 0, 10), armR: r(-176, 0, -10), wave: { s: [1.6, 1.4, 1.6] } }), sk(1.3, { wake: no, all: m(0, -1.2, 0), armL: r(-170, 0, -10), armR: r(-170, 0, 10) }), sk(1.8)],
    // He is too heavy: all of it comes out and lies there.
    hauled: [sk(0, { wake: no, all: m(0, -1.0, 0), armL: r(-176, 0, 12), armR: r(-176, 0, -12) }), k(0.35, { wake: no, all: m(0, 0.1, -0.5, [50, 0, 0]), armL: r(-170), armR: r(-170) }), k(0.7, { wake: no, wave: no, all: m(0, 0.06, -0.5, [86, 0, 0]), head: r(-30), armL: r(-170, 0, -20), armR: r(-170, 0, 20) }), k(2.8, { wake: no, wave: no, all: m(0, 0.06, -0.5, [86, 0, 0]), head: r(-10), armL: r(-160, 0, -40), armR: r(-160, 0, 40) }), sk(3.4)],
    hurt: [sk(0, { wake: no, all: m(0, -1.1, 0), armL: r(-176, 0, -40), armR: r(-176, 0, 40) }), sk(0.6)],
    open: [k(0, { wake: no, all: m(0, -0.4, -0.3, [40, 0, 0]), armL: r(-150), armR: r(-150) }), k(0.4, { wake: no, wave: no, all: m(0, 0.06, -0.5, [86, 0, 0]), head: r(-20), armL: r(-150, 0, -40), armR: r(-150, 0, 40) }), k(1.8, { wake: no, wave: no, all: m(0, 0.06, -0.5, [86, 0, 0]), armL: r(-150, 0, -40), armR: r(-150, 0, 40) }), sk(2.2)],
    // Both hands stay above the lead, open, and go under last.
    dead: [k(0, { wake: no, all: m(0, -0.9, 0), armL: r(-170, 0, -20), armR: r(-170, 0, 20) }), k(1.4, { wake: no, all: m(0, -1.2, 0), armL: r(-176, 0, -16), armR: r(-176, 0, 16) }), k(3, { wake: no, wave: no, all: m(0, -2, 0), armL: r(-180), armR: r(-180) })],
  },
};

/** 替众人背的: tall, and never upright; on his back squares of lead, the lower the less square, and nearest to his skin an umbrella, a window, a kettle. */
/** An arm that stands on the ground so far ahead of his feet, the elbow up: for a body bent by `bent`, moved by y and z. */
const prop = (side: 'L' | 'R', bent: number, y: number, z: number, ahead: number, out = 10): Record<string, Put> => {
  const q = bent * Math.PI / 180, down = 1.9 + y + 1.46 * Math.cos(q) - 0.08 * Math.sin(q), on = ahead - z - 1.46 * Math.sin(q) - 0.08 * Math.cos(q), A = 1.2, B = 1.48;
  const far = Math.min(A + B - 0.01, Math.max(B - A + 0.05, Math.hypot(down, on))), to = Math.atan2(on, down), lift = Math.acos((A * A + far * far - B * B) / (2 * A * far)), upper = to + lift, bend = Math.PI - Math.acos((A * A + B * B - far * far) / (2 * A * B));
  const deg = 180 / Math.PI; return { ['arm' + side]: r(-upper * deg - bent, 0, side === 'L' ? -out : out), ['fore' + side]: r(bend * deg) };
};
const props = (bent: number, y: number, z: number, ahead: number): Record<string, Put> => ({ ...prop('L', bent, y, z, ahead), ...prop('R', bent, y, z, ahead) });
const ab = (t: number, p: Record<string, Put> = {}): Key => k(t, { body: r(48), head: r(-18), armL: r(-26, 0, -10), armR: r(-26, 0, 10), foreL: r(-30), foreR: r(-30), legL: r(-26), legR: r(-14), shinL: r(34), shinR: r(26), ...p });
/** One hand on the ground; both. */
const ab2 = (t: number, p: Record<string, Put> = {}): Key => ab(t, { all: m(0, -0.33, 0), body: r(60), head: r(-26), ...prop('R', 60, -0.33, 0, 2.1), armL: r(-50, 0, -14), foreL: r(-62), legL: r(-52), shinL: r(62), legR: r(-36), shinR: r(58), ...p });
const ab3 = (t: number, p: Record<string, Put> = {}): Key => ab(t, { all: m(0, -1.05, -0.3), body: r(78), head: r(-40), ...props(78, -1.05, -0.3, 2.0), legL: r(-94), legR: r(-94), shinL: r(100), shinR: r(100), ...p });
const FISTS: Record<string, Put> = { all: m(0, -0.8, -0.2), body: r(74), head: r(-20), ...props(74, -0.8, -0.2, 2.2), legL: r(-74), shinL: r(86), legR: r(-68), shinR: r(98) };
const UP: Record<string, Put> = { all: m(0, -0.5, -0.4), body: r(30), head: r(-6), armL: r(-150, 0, -14), armR: r(-150, 0, 14), foreL: r(-20), foreR: r(-20), legL: r(-60), shinL: r(80), legR: r(-50), shinR: r(76) };
const HAND: Record<string, Put> = { body: r(56), head: r(-34), armR: r(-92, 0, 4), foreR: r(-4), palm: r(-80), armL: r(-10, 0, -10) };
const pressing = (aside: number, free: number, tail: Key[]): Key[] => [ab(0), ab(0.5, { body: r(34, 20), armR: r(-150, 0, 14), foreR: r(-24) }), ab(0.92, { body: r(28, 22), armR: r(-172, 0, 14), foreR: r(-20) }), ab(1.1, { all: m(0, -0.5, 0, [0, aside, 0]), body: r(72, -10), ...prop('R', 72, -0.5, 0, 2.7, 0), armL: r(-40, 0, -14), foreL: r(-80), legL: r(-58), shinL: r(70), legR: r(-38), shinR: r(78) }), ...tail, ab(free)];
const allbearer: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'cloth' },
    { id: 'body', on: 'all', at: [0, 1.9, 0], size: [1.0, 1.7, 0.62], mid: [0, 0.8, 0], look: 'cloth' },
    { id: 'head', on: 'body', at: [0, 1.62, 0.14], size: [0.4, 0.5, 0.42], mid: [0, 0.2, 0.08], look: 'face' },
    { id: 'armL', on: 'body', at: [-0.66, 1.46, 0.08], size: [0.3, 1.26, 0.3], mid: [0, -0.58, 0], look: 'skin' }, { id: 'armR', on: 'body', at: [0.66, 1.46, 0.08], size: [0.3, 1.26, 0.3], mid: [0, -0.58, 0], look: 'skin' },
    { id: 'foreL', on: 'armL', at: [0, -1.2, 0], size: [0.26, 1.2, 0.26], mid: [0, -0.56, 0], look: 'skin' }, { id: 'foreR', on: 'armR', at: [0, -1.2, 0], size: [0.26, 1.2, 0.26], mid: [0, -0.56, 0], look: 'skin' },
    { id: 'palm', on: 'foreR', at: [0, -1.14, 0], size: [0.42, 0.5, 0.14], mid: [0, -0.2, 0], look: 'skin' }, { id: 'fist', on: 'foreL', at: [0, -1.2, 0], size: [0.36, 0.4, 0.36], mid: [0, -0.1, 0], look: 'skin' },
    { id: 'legL', on: 'all', at: [-0.32, 1.9, 0], size: [0.38, 1.0, 0.42], mid: [0, -0.46, 0], look: 'cloth' }, { id: 'legR', on: 'all', at: [0.32, 1.9, 0], size: [0.38, 1.0, 0.42], mid: [0, -0.46, 0], look: 'cloth' },
    { id: 'shinL', on: 'legL', at: [0, -0.94, 0], size: [0.32, 0.96, 0.34], mid: [0, -0.46, 0], look: 'cloth' }, { id: 'shinR', on: 'legR', at: [0, -0.94, 0], size: [0.32, 0.96, 0.34], mid: [0, -0.46, 0], look: 'cloth' },
    // What people have given him. It hangs together and moves as one.
    { id: 'hill', on: 'body', at: [0, 0.7, -0.36], look: 'lead' },
    { id: 'umbrella', on: 'hill', at: [-0.5, 0.1, -0.12], size: [0.16, 1.5, 0.16], look: 'iron' }, { id: 'window', on: 'hill', at: [0.24, 0.16, -0.12], size: [0.86, 1.0, 0.12], look: 'stone' }, { id: 'kettle', on: 'hill', at: [0.0, -0.66, -0.16], size: [0.4, 0.34, 0.34], look: 'iron' },
    { id: 'low1', on: 'hill', at: [0.02, 0.08, -0.46], size: [1.5, 1.62, 0.5], look: 'lead' }, { id: 'low2', on: 'hill', at: [-0.22, 0.34, -0.92], size: [1.16, 1.3, 0.44], look: 'lead' },
    { id: 'sq1', on: 'hill', at: [0.36, 0.06, -1.34], size: [0.74, 0.74, 0.42], look: 'lead' }, { id: 'sq2', on: 'hill', at: [-0.44, 0.24, -1.33], size: [0.68, 0.68, 0.4], look: 'lead' }, { id: 'sq3', on: 'hill', at: [0.02, 0.88, -1.3], size: [0.6, 0.6, 0.38], look: 'lead' }, { id: 'sq4', on: 'hill', at: [0.04, 0.2, -1.74], size: [0.62, 0.62, 0.38], look: 'lead' },
    // The hollow it all lay in.
    { id: 'hollow', on: 'body', at: [0, 0.8, -0.32], size: [0.6, 0.9, 0.06], look: 'lead' },
  ],
  stand: ['stoops', 'leans', 'crawls'], walk: ['treads', 'treads2', 'treads3'], loops: { stoops: 4, leans: 4, crawls: 4, treads: 2.2, treads2: 2.6, treads3: 2.8 },
  poses: {
    stoops: [ab(0), ab(2, { body: r(52), head: r(-14) }), ab(4)], leans: [ab2(0), ab2(2, { body: r(63) }), ab2(4)], crawls: [ab3(0), ab3(2, { body: r(82), head: r(-44) }), ab3(4)],
    treads: [ab(0, { legL: r(-46), shinL: r(30), legR: r(12), shinR: r(20) }), ab(1.1, { legL: r(12), shinL: r(20), legR: r(-46), shinR: r(30), hill: r(0, 0, 3) }), ab(2.2, { legL: r(-46), shinL: r(30), legR: r(12), shinR: r(20) })],
    treads2: [ab2(0, prop('R', 60, -0.33, 0, 2.5)), ab2(1.3, { ...prop('R', 60, -0.33, 0, 1.6), legL: r(-24), legR: r(-60), shinR: r(66), hill: r(0, 0, 3) }), ab2(2.6, prop('R', 60, -0.33, 0, 2.5))],
    treads3: [ab3(0, { ...prop('L', 78, -1.05, -0.3, 2.4), ...prop('R', 78, -1.05, -0.3, 1.6) }), ab3(1.4, { ...prop('L', 78, -1.05, -0.3, 1.6), ...prop('R', 78, -1.05, -0.3, 2.4), hill: r(0, 0, 3) }), ab3(2.8, { ...prop('L', 78, -1.05, -0.3, 2.4), ...prop('R', 78, -1.05, -0.3, 1.6) })],
    shoulder: [ab(0), ab(0.6, { all: m(0, -0.3, -0.3), body: r(56, 34, 24), head: r(-20, -30), foreL: r(-66), legL: r(-56), shinL: r(70), shinR: r(58) }), ab(0.98, { all: m(0, -0.4, -0.4), body: r(58, 40, 28), head: r(-20, -34), foreL: r(-80), legL: r(-60), shinL: r(76), legR: r(-26), shinR: r(70) }), ab(1.12, { body: r(66, 44, 14), head: r(-10, -30), legL: r(-60), shinL: r(20), legR: r(30), shinR: r(20) }), ab(1.5, { body: r(70, 46, 14), head: r(-10, -30), legL: r(-50), shinL: r(20), legR: r(34), shinR: r(20) }), ab(2.4, { all: m(0, -0.3, 0), body: r(64, 20, 6), foreL: r(-60), foreR: r(-50), legL: r(-52), shinL: r(60), shinR: r(58) }), ab(2.9)],
    stub: [ab(0, { body: r(70, 40, 10) }), ab(0.35, { all: m(0, -0.8, 0.2), body: r(80), head: r(-10), ...props(80, -0.8, 0.2, 2.6), legL: r(-74), shinL: r(90), legR: r(-56), shinR: r(100), hill: r(8, 0, 6) }), ab(2.2, { all: m(0, -0.8, 0.2), body: r(78), head: r(-20), ...props(78, -0.8, 0.2, 2.6), legL: r(-74), shinL: r(90), legR: r(-56), shinR: r(100) }), ab(2.8)],
    // Away first: then all of it comes round low over the ground.
    sway: [ab(0), ab(0.7, { all: r(0, 50), body: r(54, 20, 16), hill: r(0, 0, -8) }), ab(1.18, { all: r(0, 66), body: r(56, 24, 20), hill: r(0, 0, -10) }), ab(1.32, { all: m(0, -0.35, 0, [0, 200, 0]), body: r(20, 0, 0), head: r(10), hill: m(0, 0, -1.6, [-50, 0, 0]), legL: r(-40), shinL: r(56), legR: r(-20), shinR: r(50) }), ab(1.45, { all: m(0, -0.35, 0, [0, 262, 0]), body: r(18), head: r(10), hill: m(0, 0, -1.6, [-52, 0, 0]), legL: r(-40), shinL: r(56), legR: r(-20), shinR: r(50) }), ab(2.1, { all: r(0, 330), body: r(44) }), ab(2.8, { all: r(0, 360) })],
    shed: [ab(0), ab(0.45, { body: r(52, 0, 18), hill: r(0, 0, 14) }), ab(0.7, { body: r(50, 0, -12), hill: r(0, 0, -10) }), ab(1.7)],
    knee: [ab(0), ab(0.6, { all: m(0, 0.12, 0), body: r(40), legL: r(-70), shinL: r(80) }), ab(1.15, { all: m(0, 0.16, 0), body: r(34), head: r(0), legL: r(-86), shinL: r(96) }), ab(1.3, { all: m(0, -0.92, 0), body: r(66), legL: r(-90), shinL: r(92), legR: r(0), shinR: r(86), ...props(66, -0.92, 0, 2) }), ab(3.2, { all: m(0, -0.92, 0), body: r(70), head: r(4), legL: r(-90), shinL: r(92), legR: r(0), shinR: r(86), ...props(70, -0.92, 0, 2) }), ab(3.9)],
    press: pressing(0, 2.5, [ab(2.0, { all: m(0, -0.5, 0), body: r(72, -10), ...prop('R', 72, -0.5, 0, 2.7, 0), armL: r(-40, 0, -14), foreL: r(-80), legL: r(-58), shinL: r(70), legR: r(-38), shinR: r(78) })]),
    // The same blow, and at the last moment past him. Then the face turns to what lies there.
    spare: pressing(38, 4.2, [ab(1.7, { all: m(0, -0.5, 0, [0, 38, 0]), body: r(72, -10), head: r(-20), ...prop('R', 72, -0.5, 0, 2.7, 0), armL: r(-40, 0, -14), foreL: r(-80), legL: r(-58), shinL: r(70), legR: r(-38), shinR: r(78) }), ab(2.3, { all: m(0, -0.6, 0, [0, 24, 0]), body: r(70, -10), head: r(-30, -46), ...prop('R', 70, -0.6, 0, 2.7, 0), armL: r(-40, 0, -14), foreL: r(-90), legL: r(-62), shinL: r(76), legR: r(-40), shinR: r(84) }), ab(3.5, { all: m(0, -0.6, 0, [0, 24, 0]), body: r(70, -10), head: r(-34, -46, 10), ...prop('R', 70, -0.6, 0, 2.7, 0), armL: r(-40, 0, -14), foreL: r(-90), legL: r(-62), shinL: r(76), legR: r(-40), shinR: r(84) })]),
    sit: [ab(0), ab(0.6, { body: r(66), head: r(-30) }), ab(0.95, { all: m(0, -1.1, -0.7), body: r(6), head: r(20), legL: r(-96), shinL: r(50), legR: r(-96), shinR: r(50) }), ab(1.9, { all: m(0, -1.1, -0.7), body: r(12), head: r(20), legL: r(-96), shinL: r(50), legR: r(-96), shinR: r(50) }), ab(2.5)],
    offer: [ab(0), ab(0.7, { ...HAND, armR: r(-60, 0, 8), foreR: r(-30) }), ab(1.6, HAND), ab(1.85, HAND), ab(2.3, { body: r(50), armR: r(-150, 0, 20), foreR: r(-60) }), ab(3.1)],
    empty: [ab(0), ab(0.7, { ...HAND, armR: r(-60, 0, 8), foreR: r(-30) }), ab(1.6, HAND), ab(1.8, HAND)],
    // Over the shoulder with it, and it sinks him a hand's breadth.
    hoist: [ab(0, HAND), ab(0.7, { body: r(44), head: r(-10), armR: r(-170, 0, 16), foreR: r(-50) }), ab(1.3, { all: m(0, -0.34, 0), body: r(58), head: r(4), armR: r(-196, 0, 20), foreR: r(-70), legL: r(-52), shinL: r(62), legR: r(-36), shinR: r(58), hill: r(5) }), ab(2.4, { all: m(0, -0.3, 0), body: r(56), head: r(0), armR: r(-120, 0, 16), foreR: r(-60), legL: r(-50), shinL: r(60), legR: r(-34), shinR: r(56), hill: r(2) }), ab(3)],
    // The hand stays where it is; the face goes down to it.
    gaze: [ab(0, HAND), ab(0.6, { ...HAND, head: r(12, 10), armR: r(-80, 0, 4), foreR: r(-34) }), ab(2.0, { ...HAND, head: r(18, 14), armR: r(-78, 0, 4), foreR: r(-40) }), ab(2.5)],
    stoop: [ab(0), ab(0.5, { all: m(0, -0.7, 0), body: r(80), head: r(-10), ...prop('R', 80, -0.7, 0, 2.3), armL: r(-30, 0, -14), foreL: r(-100), legL: r(-68), shinL: r(84), legR: r(-56), shinR: r(96) }), ab(1.6, { all: m(0, -0.7, 0), body: r(82), head: r(0), ...prop('R', 82, -0.7, 0, 2.3), armL: r(-30, 0, -14), foreL: r(-100), legL: r(-68), shinL: r(84), legR: r(-56), shinR: r(96) }), ab(2.3, { body: r(50), armR: r(-200, 0, 20), foreR: r(-60) }), ab(3)],
    sink: [ab(0), ab(0.8, UP), ab(1.5, { ...UP, body: r(24) }), ab(1.7, FISTS), ab(2.2, { ...FISTS, body: r(78), ...props(78, -0.8, -0.2, 2.2) }), ab2(2.7)],
    quake: [ab3(0), ab3(0.7, UP), ab3(1.05, { ...UP, body: r(26) }), ab3(1.2, FISTS), ab3(1.6, { ...FISTS, body: r(60), armL: r(-110, 0, -10), armR: r(-110, 0, 10), foreL: r(-20), foreR: r(-20) }), ab3(2.0, FISTS), ab3(3.3, FISTS), ab3(3.9)],
    crawl: [ab3(0), ab3(0.9, { head: r(-70), body: r(70), all: m(0, -1.0, -0.8), ...props(70, -1, -0.8, 1.7) }), ab3(1.32, { head: r(-74), body: r(68), all: m(0, -1.0, -0.9), ...props(68, -1, -0.9, 1.7) }), ab3(1.6, { body: r(84), ...props(84, -1.05, -0.3, 2.9), legL: r(20), legR: r(10), shinL: r(56), shinR: r(66) }), ab3(1.9, { all: m(0, -1.4, 0.2), body: r(88), head: r(-20), ...props(88, -1.4, 0.2, 3.4), legL: r(74), legR: r(70), shinL: r(12), shinR: r(14) }), ab3(3.1, { all: m(0, -1.4, 0.2), body: r(86), head: r(-20), ...props(86, -1.4, 0.2, 3.4), legL: r(74), legR: r(70), shinL: r(12), shinR: r(14) }), ab3(3.9)],
    hurt: [ab(0, { body: r(40), hill: r(0, 0, 5) }), ab(0.5)],
    open: [ab(0, { body: r(36) }), ab(0.6, { all: m(0, -0.92, 0), body: r(74), head: r(10), legL: r(-90), shinL: r(92), legR: r(0), shinR: r(86), ...props(74, -0.92, 0, 2) }), ab(2.6, { all: m(0, -0.92, 0), body: r(72), head: r(10), legL: r(-90), shinL: r(92), legR: r(0), shinR: r(86), ...props(72, -0.92, 0, 2) }), ab(3)],
    // It slides off behind him. He stands up straight, for the first time, looks up, two seconds; and then he sits down.
    dead: [ab3(0), ab(0.9, { all: m(0, -0.7, 0), body: r(50), armL: r(-30, 0, -14), foreL: r(-100), legL: r(-68), shinL: r(84), legR: r(-56), shinR: r(96), hill: m(0, -0.2, -0.4, [-20, 0, 0]) }), ab(1.8, { body: r(14), head: r(0), armL: r(0, 0, -6), armR: r(0, 0, 6), foreL: r(0), foreR: r(0), legL: r(-6), shinL: r(8), legR: r(-4), shinR: r(6), hill: m(0, -1.3, -1.3, [-24, 0, 0]) }),
      ab(2.4, { body: r(-3), head: r(-26), armL: r(0, 0, -6), armR: r(0, 0, 6), foreL: r(0), foreR: r(0), legL: r(0), shinL: r(0), legR: r(0), shinR: r(0), hill: m(0, -1.75, -1.7, [6, 0, 0]) }), ab(4.6, { body: r(-4), head: r(-34), armL: r(0, 0, -6), armR: r(0, 0, 6), foreL: r(0), foreR: r(0), legL: r(0), shinL: r(0), legR: r(0), shinR: r(0), hill: m(0, -1.75, -1.7, [6, 0, 0]) }),
      ab(5.8, { all: m(0, -1.62, 0.5), body: r(12), head: r(20), armL: r(-34, 0, -8), armR: r(-34, 0, 8), foreL: r(-66), foreR: r(-66), legL: r(-90), shinL: r(14), legR: r(-88), shinR: r(10), hill: m(0, -0.2, -2.2, [-10, 0, 0]) }), ab(7, { all: m(0, -1.62, 0.5), body: r(14), head: r(26), armL: r(-36, 0, -8), armR: r(-36, 0, 8), foreL: r(-68), foreR: r(-68), legL: r(-90), shinL: r(14), legR: r(-88), shinR: r(10), hill: m(0, -0.2, -2.2, [-10, 0, 0]) })],
  },
};

// It holds on with all fours, back downwards; what it is measured from hangs 1.1 metres under the ceiling.
const HOLD: Record<string, Put> = { armL: r(0, 0, 14), armR: r(0, 0, -14), legL: r(0, 0, 98), legR: r(0, 0, -98), shinL: r(0, 0, -98), shinR: r(0, 0, 98) };
// Head first, hanging by its long legs.
const HUNG: Record<string, Put> = { all: m(0, 0.5, 0), body: r(90), head: r(-12), hair: r(-80), armL: r(94, 0, 6), armR: r(94, 0, -6), legL: r(-90, 0, 0), legR: r(-90, 0, 0), shinL: r(0), shinR: r(0) };
const HUG: Record<string, Put> = { all: m(0, 0.4, 0), body: r(-72), head: r(-10), hair: r(-20), armL: r(150, 0, -20), armR: r(150, 0, 20), legL: r(140, 0, 14), legR: r(140, 0, -14), shinL: r(-70), shinR: r(-70) };
const BACK: Record<string, Put> = { ...HOLD, all: m(0, -0.4, 0) };
const inverted: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'skin' },
    { id: 'body', on: 'all', at: [0, 0.55, 0], size: [0.34, 0.2, 0.72], look: 'cloth' },
    { id: 'hem', on: 'body', at: [0, 0.06, -0.3], size: [0.42, 0.34, 0.05], mid: [0, 0.16, 0], look: 'cloth' },
    // From below only the back of the head is to be seen; the face is a cloth.
    { id: 'head', on: 'body', at: [0, -0.02, 0.36], size: [0.22, 0.24, 0.24], mid: [0, 0, 0.14], look: 'skin' }, { id: 'veil', on: 'head', at: [0, 0.13, 0.14], size: [0.18, 0.04, 0.2], look: 'face' },
    { id: 'hair', on: 'head', at: [0, 0.06, 0.24], size: [0.2, 0.44, 0.07], mid: [0, 0.22, 0], look: 'cloth' },
    { id: 'armL', on: 'body', at: [-0.21, 0, 0.3], size: [0.08, 0.62, 0.08], mid: [0, 0.29, 0], look: 'skin' }, { id: 'armR', on: 'body', at: [0.21, 0, 0.3], size: [0.08, 0.62, 0.08], mid: [0, 0.29, 0], look: 'skin' },
    { id: 'handL', on: 'armL', at: [0, 0.6, 0], size: [0.16, 0.06, 0.24], look: 'skin' }, { id: 'handR', on: 'armR', at: [0, 0.6, 0], size: [0.16, 0.06, 0.24], look: 'skin' },
    { id: 'legL', on: 'body', at: [-0.13, 0, -0.32], size: [0.1, 0.8, 0.1], mid: [0, 0.38, 0], look: 'skin' }, { id: 'legR', on: 'body', at: [0.13, 0, -0.32], size: [0.1, 0.8, 0.1], mid: [0, 0.38, 0], look: 'skin' },
    { id: 'shinL', on: 'legL', at: [0, 0.76, 0], size: [0.085, 0.72, 0.085], mid: [0, 0.34, 0], look: 'skin' }, { id: 'shinR', on: 'legR', at: [0, 0.76, 0], size: [0.085, 0.72, 0.085], mid: [0, 0.34, 0], look: 'skin' },
  ],
  stand: ['holds'], walk: ['crawls'], loops: { holds: 3.6, crawls: 1.2 },
  poses: {
    holds: [k(0, HOLD), k(1.8, { ...HOLD, body: r(3), head: r(8, 14) }), k(3.6, HOLD)],
    crawls: [k(0, { ...HOLD, armL: r(34, 0, 12), armR: r(-26, 0, -12), legL: r(20, 0, 98), legR: r(-20, 0, -98), body: r(0, 6) }), k(0.6, { ...HOLD, armL: r(-26, 0, 12), armR: r(34, 0, -12), legL: r(-20, 0, 98), legR: r(20, 0, -98), body: r(0, -6) }), k(1.2, { ...HOLD, armL: r(34, 0, 12), armR: r(-26, 0, -12), legL: r(20, 0, 98), legR: r(-20, 0, -98), body: r(0, 6) })],
    // It stands still; one hand lets go, then the other; and it is there.
    drop: [k(0, HOLD), k(0.2, { ...HOLD, head: r(16) }), k(0.42, { ...HOLD, body: r(14), armL: r(96, 0, 10) }), k(0.62, { ...HOLD, body: r(26), armL: r(100, 0, 10), armR: r(100, 0, -10) }), k(0.95, { ...HUNG, armL: r(70, 0, 34), armR: r(70, 0, -34) }), k(1.08, { ...HUNG, armL: r(86, 0, -10), armR: r(86, 0, 10) }), k(1.7, HUNG), k(2.3, { ...HUNG, body: r(90, 0, 5) }), k(2.9, HOLD)],
    leap: [k(0, HOLD), k(0.34, { ...HOLD, body: r(12), legL: r(-34, 0, 98), legR: r(-34, 0, -98), armL: r(-20, 0, 14), armR: r(-20, 0, -14) }), k(0.62, { ...HOLD, body: r(16), legL: r(-44, 0, 96), legR: r(-44, 0, -96), armL: r(-26, 0, 14), armR: r(-26, 0, -14) }), k(0.9, { body: r(20), armL: r(84, 0, 40), armR: r(84, 0, -40), legL: r(-80, 0, 12), legR: r(-80, 0, -12) }), k(1.12, { body: r(4), armL: r(80, 0, -10), armR: r(80, 0, 10), legL: r(-74, 0, 14), legR: r(-74, 0, -14) }), k(1.7, HUG)],
    // Nothing above it any more. It holds on to what stands there and does not look.
    cling: [k(0, HUG), k(0.9, { ...HUG, body: r(-72, 0, 6), head: r(-34) }), k(1.8, HUG), k(2.7, { ...HUG, body: r(-72, 0, -6), head: r(-34) }), k(3.6, HUG)],
    climb: [k(0, BACK), k(0.3, { ...BACK, all: m(0, -0.3, 0), armL: r(-10, 0, 40), armR: r(-10, 0, -40) }), k(0.95, { ...HOLD, all: m(0, 0.1, 0), armL: r(6, 0, 4), armR: r(6, 0, -4), legL: r(0, 0, 60), legR: r(0, 0, -60), shinL: r(0, 0, -60), shinR: r(0, 0, 60) }), k(1.7, HOLD)],
    hurt: [k(0, { ...HOLD, body: r(-10, 24, 16), armL: r(60, 0, 40) }), k(0.6, HOLD)],
    // Off its hold it lies there on its back, and all four still feel for something above.
    open: [k(0, { ...BACK, body: r(0, 20, 20) }), k(0.5, { ...BACK, armL: r(-30, 0, 30), armR: r(20, 0, -30) }), k(1.2, { ...BACK, armL: r(24, 0, 20), armR: r(-30, 0, -34) }), k(2, { ...BACK, armL: r(-20, 0, 30), armR: r(20, 0, -20) }), k(2.2, BACK)],
    dead: [k(0, BACK), k(0.7, { ...BACK, armL: r(-10, 0, 6), armR: r(-10, 0, -6) }), k(1.8, { all: m(0, -0.44, 0), armL: r(10, 0, 96), armR: r(10, 0, -96), legL: r(-84, 0, 20), legR: r(-84, 0, -20) }), k(3, { all: m(0, -0.44, 0), armL: r(10, 0, 98), armR: r(10, 0, -98), legL: r(-88, 0, 22), legR: r(-88, 0, -22) })],
  },
};

const sweeper: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'cloth' },
    { id: 'body', on: 'all', at: [0, 1.02, 0], size: [0.44, 1.1, 0.26], mid: [0, 0.54, 0], look: 'cloth' },
    { id: 'apron', on: 'body', at: [0, 0.8, 0.17], size: [0.56, 1.5, 0.05], mid: [0, -0.74, 0], look: 'skin' }, { id: 'strap', on: 'body', at: [0, 0.1, -0.16], size: [0.5, 0.1, 0.05], look: 'skin' },
    // No head: a collar, and in it a bell.
    { id: 'collar', on: 'body', at: [0, 1.12, 0], size: [0.34, 0.14, 0.32], look: 'skin' }, { id: 'bell', on: 'body', at: [0, 1.24, 0], size: [0.15, 0.17, 0.15], mid: [0, -0.02, 0], look: 'iron' },
    { id: 'legL', on: 'all', at: [-0.12, 1.0, 0], size: [0.15, 0.98, 0.17], mid: [0, -0.5, 0], look: 'cloth' }, { id: 'legR', on: 'all', at: [0.12, 1.0, 0], size: [0.15, 0.98, 0.17], mid: [0, -0.5, 0], look: 'cloth' },
    // As wide as a door, and grown together with both arms.
    { id: 'board', on: 'all', at: [0, 0.1, 0.82], size: [1.5, 1.02, 0.09], mid: [0, 0.45, 0], look: 'lead' }, { id: 'rim', on: 'board', at: [0, -0.04, 0.02], size: [1.56, 0.1, 0.17], look: 'iron' },
  ],
  ropes: [{ from: 'body', a: [-0.27, 0.92, 0], to: 'board', b: [-0.44, 0.6, -0.04], thick: 0.13 }, { from: 'body', a: [0.27, 0.92, 0], to: 'board', b: [0.44, 0.6, -0.04], thick: 0.13 }],
  stand: ['waits'], walk: ['goes'], loops: { waits: 4, goes: 1.4 },
  poses: {
    waits: [k(0), k(2, { body: r(2), bell: r(0, 0, 6) }), k(4)],
    goes: [k(0, { legL: r(-20), legR: r(20), body: r(4), board: m(0, 0.1, 0) }), k(0.7, { legL: r(20), legR: r(-20), body: r(4), board: m(0, 0.14, 0) }), k(1.4, { legL: r(-20), legR: r(20), body: r(4), board: m(0, 0.1, 0) })],
    // The board stands aside, and it bows, slowly and all the way.
    bow: [k(0), k(0.35, { board: m(0.5, 0.1, -0.2, [0, 50, 0]) }), k(0.9, { body: r(58), board: m(0.62, 0.1, -0.3, [0, 62, 0]), bell: r(0, 0, 20) }), k(1.25, { body: r(60), board: m(0.62, 0.1, -0.3, [0, 62, 0]), bell: r(0, 0, -16) }), k(1.7)],
    sweep: [k(0), k(0.4, { body: r(-14), board: m(0, 0.5, -0.12, [-16, 0, 0]), legR: r(16) }), k(0.62, { body: r(10), board: m(0, -0.02, 0), legR: r(24) }), k(0.95, { all: m(0, -0.1, -0.2), body: r(34), board: m(0, 0.08, 0, [-12, 0, 0]), legL: r(-34), legR: r(34) }), k(1.05, { all: m(0, -0.12, 0), body: r(44), board: m(0, 0.1, 0.1, [-10, 0, 0]), legL: r(-40), legR: r(40) }), k(1.35, { all: m(0, -0.12, 0), body: r(44), board: m(0, 0.1, 0.1, [-10, 0, 0]), legL: r(40), legR: r(-40) }), k(1.65, { all: m(0, -0.12, 0), body: r(44), board: m(0, 0.1, 0.1, [-10, 0, 0]), legL: r(-40), legR: r(40) }), k(1.95, { all: m(0, -0.1, 0), body: r(40), board: m(0, 0.08, 0.1, [-10, 0, 0]), legL: r(-34), legR: r(30) }),
      // Back with it, dragged behind along its side: the front is bare.
      k(2.3, { body: r(6), board: m(0.86, 0.05, -0.7, [0, 78, 0]), legL: r(-6), legR: r(8) }), k(3.1, { body: r(2), board: m(0.86, 0.05, -0.74, [0, 78, 0]) }), k(3.5)],
    nudge: [k(0), k(0.42, { body: r(-8, -30), board: m(-0.3, 0.6, -0.5, [0, -40, 0]) }), k(0.68, { body: r(-8, -34), board: m(-0.3, 0.62, -0.52, [0, -44, 0]) }), k(0.8, { body: r(14, 20), board: m(0.2, 0.4, 0.32, [0, 14, 0]) }), k(1.1, { body: r(8, 14), board: m(0.6, 0.1, -0.3, [0, 60, 0]) }), k(1.5)],
    hurt: [k(0, { body: r(-16), bell: r(0, 0, 40) }), k(0.6)],
    open: [k(0, { body: r(-20), board: m(0.8, 0, -0.3, [60, 40, 0]) }), k(0.5, { all: m(0, -0.5, 0), body: r(40), legL: r(-70), legR: r(50), board: m(0.7, 0, 0, [70, 20, 0]) }), k(2, { all: m(0, -0.5, 0), body: r(44), legL: r(-70), legR: r(50), board: m(0.7, 0, 0, [70, 20, 0]) }), k(2.2)],
    // Once more it bows, and goes on bowing.
    dead: [k(0, { body: r(-8) }), k(1.0, { body: r(62), board: m(0, 0, 0.3, [30, 0, 0]) }), k(2.2, { all: m(0, -0.62, 0), body: r(104), legL: r(-80), legR: r(44), board: m(0, 0.0, 0.5, [84, 0, 0]) }), k(3, { all: m(0, -0.66, 0), body: r(108), legL: r(-84), legR: r(44), board: m(0, 0.0, 0.5, [86, 0, 0]) })],
  },
};

/** The noose in the air: there only while it goes round. */
const AWAY: Record<string, Put> = { loop1: no, loop2: no, loop3: no, loop4: no }, THERE: Record<string, Put> = { loop1: {}, loop2: {}, loop3: {}, loop4: {} };
const cr = (t: number, p: Record<string, Put> = {}): Key => k(t, { ...AWAY, ...p });
const knotter: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'cloth' },
    { id: 'body', on: 'all', at: [0, 0.36, 0], size: [0.46, 0.52, 0.34], mid: [0, 0.24, 0.02], look: 'cloth' }, { id: 'head', on: 'body', at: [0, 0.5, 0.14], size: [0.24, 0.25, 0.24], mid: [0, 0.08, 0.08], look: 'skin' },
    // All the knots it has ever made.
    { id: 'knots', on: 'body', at: [0, 0.34, -0.36], size: [0.74, 0.66, 0.5], look: 'cloth' }, { id: 'knots2', on: 'knots', at: [0.12, 0.42, -0.02], size: [0.42, 0.36, 0.36], look: 'lead' }, { id: 'knots3', on: 'knots', at: [-0.3, -0.2, -0.1], size: [0.36, 0.34, 0.42], look: 'lead' },
    { id: 'armL', on: 'body', at: [-0.28, 0.42, 0.06], size: [0.1, 0.5, 0.1], mid: [0, -0.24, 0], look: 'skin' }, { id: 'armR', on: 'body', at: [0.28, 0.42, 0.06], size: [0.1, 0.5, 0.1], mid: [0, -0.24, 0], look: 'skin' },
    // Fingers that are ends of rope.
    ...['L', 'R'].flatMap((s) => [-0.07, 0, 0.07].map((x, i): Part => ({ id: `f${s}${i}`, on: `arm${s}`, at: [x, -0.48, 0], size: [0.035, 0.62, 0.035], mid: [0, -0.29, 0], look: 'cloth' }))),
    { id: 'thighL', on: 'all', at: [-0.2, 0.36, 0.04], size: [0.18, 0.2, 0.46], mid: [0, 0, 0.18], look: 'cloth' }, { id: 'thighR', on: 'all', at: [0.2, 0.36, 0.04], size: [0.18, 0.2, 0.46], mid: [0, 0, 0.18], look: 'cloth' },
    { id: 'footL', on: 'thighL', at: [0, -0.06, 0.34], size: [0.13, 0.3, 0.13], mid: [0, -0.15, 0], look: 'skin' }, { id: 'footR', on: 'thighR', at: [0, -0.06, 0.34], size: [0.13, 0.3, 0.13], mid: [0, -0.15, 0], look: 'skin' },
    { id: 'loop', on: 'all', at: [0.1, 1.5, 0.1], look: 'cloth' }, { id: 'loop1', on: 'loop', at: [0.42, 0, 0], size: [0.05, 0.05, 0.86], look: 'cloth' }, { id: 'loop2', on: 'loop', at: [-0.42, 0, 0], size: [0.05, 0.05, 0.86], look: 'cloth' }, { id: 'loop3', on: 'loop', at: [0, 0, 0.42], size: [0.8, 0.045, 0.05], look: 'cloth' }, { id: 'loop4', on: 'loop', at: [0, 0, -0.42], size: [0.8, 0.045, 0.05], look: 'cloth' },
  ],
  stand: ['squats'], walk: ['waddles'], loops: { squats: 2.8, waddles: 0.9 },
  poses: {
    squats: [cr(0, { armL: r(-50, 0, 14), armR: r(-50, 0, -14), fL0: r(-20), fR0: r(-20) }), cr(1.4, { body: r(4), armL: r(-58, 0, 18), armR: r(-44, 0, -10), fL1: r(-30), fR1: r(-24), head: r(6, 10) }), cr(2.8, { armL: r(-50, 0, 14), armR: r(-50, 0, -14), fL0: r(-20), fR0: r(-20) })],
    waddles: [cr(0, { all: r(0, 0, 6), armL: r(-40), armR: r(-60), thighL: r(-24), thighR: r(6) }), cr(0.45, { all: r(0, 0, -6), armL: r(-60), armR: r(-40), thighL: r(6), thighR: r(-24) }), cr(0.9, { all: r(0, 0, 6), armL: r(-40), armR: r(-60), thighL: r(-24), thighR: r(6) })],
    // Twice slowly round above its head, once more quickly, and it is gone.
    noose: [cr(0, { armR: r(-60) }), k(0.2, { armR: r(-170, 0, -8), armL: r(-40), loop: {} }), k(0.5, { body: r(-6), armR: r(-176, 0, -8), armL: r(-60), loop: m(0, 0.1, -0.1, [6, 360, 0]) }), k(0.76, { body: r(-10), armR: r(-178, 0, -8), armL: r(-70), loop: m(0, 0.14, -0.2, [10, 720, 0]) }), k(0.96, { body: r(-14), armR: r(-190, 0, -8), armL: r(-80), loop: m(0, 0.12, -0.3, [14, 1080, 0]) }), cr(1.06, { body: r(24), armR: r(-96), armL: r(-30) }), cr(1.7, { body: r(16), armR: r(-80), armL: r(-60), fR1: r(-20) }), cr(2.2)],
    slap: [cr(0), cr(0.4, { body: r(-10, 50), armR: r(-100, 0, 50) }), cr(0.6, { body: r(-10, 56), armR: r(-100, 0, 56) }), cr(0.74, { body: r(14, -36), armR: r(-90, 0, -20) }), cr(1.1, { body: r(10, -30), armR: r(-70, 0, -10) }), cr(1.7)],
    hurt: [cr(0, { body: r(-20), armL: r(-90, 0, 30), armR: r(-90, 0, -30) }), cr(0.6)],
    open: [cr(0, { body: r(-24) }), cr(0.5, { all: r(-24), armL: r(-20, 0, -60), armR: r(-20, 0, 60), thighL: r(-30), thighR: r(-20) }), cr(2, { all: r(-24), armL: r(-20, 0, -50), armR: r(-20, 0, 50), thighL: r(-30), thighR: r(-20) }), cr(2.2)],
    // It winds its arms round its own knees and is tied.
    dead: [cr(0, { body: r(-14) }), cr(1, { body: r(40), head: r(30), armL: r(-60, 0, -30), armR: r(-60, 0, 30) }), cr(3, { all: m(0, -0.06, 0, [0, 0, 78]), body: r(46), head: r(34), armL: r(-64, 0, -30), armR: r(-64, 0, 30) })],
  },
};

// He has grown together with his winch. Everything above it is `top`.
const gt = (t: number, p: Record<string, Put> = {}): Key => k(t, { ...AWAY, whip: no, armL: r(-24, 0, 12), armR: r(-24, 0, -12), foreL: r(-50), foreR: r(-50), top: r(8), ...p });
const FREE: Record<string, Put> = { armL: r(-170, 0, 10), armR: r(-170, 0, -10), foreL: r(-20), foreR: r(-20) };
const flung = (t: number, turn: number, s: 'L' | 'R', p: Record<string, Put> = {}): Key => gt(t, { top: r(20, turn), [`arm${s}`]: r(-82), [`fore${s}`]: r(6), [`arm${s === 'L' ? 'R' : 'L'}`]: r(-20, 0, s === 'L' ? -40 : 40), ...p });
const round = (s: 'L' | 'R', q: 1 | -1): Key[] => [gt(0), flung(0.5, 80 * q, s, { [`fore${s}`]: r(-70) }), flung(1.15, 115 * q, s), flung(1.42, -115 * q, s), flung(2.2, -100 * q, s, { [`arm${s}`]: r(-60) }), gt(3.0)];
const tying = (t: number, n: number): Key => gt(t, { top: r(46, 180, n % 2 ? 7 : -7), armL: r(n % 2 ? -64 : -40, 0, 8), armR: r(n % 2 ? -40 : -64, 0, -8), foreL: r(n % 2 ? -10 : -50), foreR: r(n % 2 ? -50 : -10), head: r(16) });
const gatherer: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'cloth' },
    // The wooden drum, full of rope, and its two cheeks.
    { id: 'drum', on: 'all', at: [0, 0.62, 0], size: [1.9, 0.78, 1.9], look: 'cloth' }, { id: 'drum2', on: 'drum', at: [0, 0, 0], size: [1.86, 0.7, 1.86], look: 'cloth' }, { id: 'cheek1', on: 'all', at: [0, 0.12, 0], size: [2.5, 0.2, 2.5], look: 'lead' }, { id: 'cheek2', on: 'all', at: [0, 1.12, 0], size: [2.3, 0.18, 2.3], look: 'lead' },
    { id: 'top', on: 'all', at: [0, 1.2, 0], look: 'cloth' },
    { id: 'body', on: 'top', at: [0, 0, 0], size: [1.3, 1.36, 0.94], mid: [0, 0.66, 0], look: 'cloth' }, { id: 'coil1', on: 'body', at: [0, 0.42, 0], size: [1.46, 0.2, 1.1], look: 'skin' }, { id: 'coil2', on: 'body', at: [0, 0.86, 0], size: [1.52, 0.22, 1.16], look: 'skin' },
    // No neck: the head sinks into the turns of rope, and where an eye would be there is a knot.
    { id: 'head', on: 'body', at: [0, 1.36, 0.1], size: [0.66, 0.46, 0.62], mid: [0, 0.12, 0], look: 'cloth' }, { id: 'coil3', on: 'body', at: [0, 1.4, 0.02], size: [0.98, 0.24, 0.86], look: 'skin' }, { id: 'eye', on: 'head', at: [0.12, 0.2, 0.32], size: [0.17, 0.17, 0.12], look: 'lead' },
    { id: 'armL', on: 'body', at: [-0.92, 1.1, 0.1], size: [0.5, 1.5, 0.5], mid: [0, -0.66, 0], look: 'skin' }, { id: 'armR', on: 'body', at: [0.92, 1.1, 0.1], size: [0.5, 1.5, 0.5], mid: [0, -0.66, 0], look: 'skin' },
    { id: 'foreL', on: 'armL', at: [0, -1.4, 0], size: [0.72, 1.4, 0.72], mid: [0, -0.62, 0], look: 'cloth' }, { id: 'foreR', on: 'armR', at: [0, -1.4, 0], size: [0.72, 1.4, 0.72], mid: [0, -0.62, 0], look: 'cloth' },
    { id: 'handL', on: 'foreL', at: [0, -1.4, 0], size: [0.34, 0.6, 0.26], mid: [0, -0.2, 0], look: 'skin' }, { id: 'handR', on: 'foreR', at: [0, -1.4, 0], size: [0.34, 0.6, 0.26], mid: [0, -0.2, 0], look: 'skin' },
    // All the ropes of the town in one bundle through the skylight.
    { id: 'sheaf', on: 'top', at: [0, 1.6, -0.5], look: 'skin' },
    { id: 'loop', on: 'all', at: [0, 4.4, 0], look: 'cloth' }, { id: 'loop1', on: 'loop', at: [0.6, 0, 0], size: [0.09, 0.09, 1.26], look: 'skin' }, { id: 'loop2', on: 'loop', at: [-0.6, 0, 0], size: [0.09, 0.09, 1.26], look: 'skin' }, { id: 'loop3', on: 'loop', at: [0, 0, 0.6], size: [1.14, 0.08, 0.09], look: 'skin' }, { id: 'loop4', on: 'loop', at: [0, 0, -0.6], size: [1.14, 0.08, 0.09], look: 'skin' },
    { id: 'whip', on: 'all', at: [0, 0.12, 1.4], size: [0.16, 0.14, 1], mid: [0, 0, 0.5], look: 'skin' },
  ],
  ropes: [{ from: 'all', a: [0, 11, 0], to: 'sheaf', b: [0, 0, 0], thick: 0.4 }],
  stand: ['sits', 'grips'], walk: ['sits', 'grips'], loops: { sits: 4.2, grips: 3 },
  poses: {
    sits: [gt(0), gt(2.1, { top: r(11, 0, 2), armL: r(-28, 0, 14), foreL: r(-54), head: r(6) }), gt(4.2)],
    // One arm holds all of them down against his chest.
    grips: [gt(0, { armL: r(-60, 0, 30), foreL: r(-110), sheaf: m(0, -0.3, 1.2) }), gt(1.5, { top: r(12, 0, -3), armL: r(-64, 0, 30), foreL: r(-114), sheaf: m(0, -0.3, 1.2) }), gt(3, { armL: r(-60, 0, 30), foreL: r(-110), sheaf: m(0, -0.3, 1.2) })],
    noose: [gt(0), gt(0.35, { ...THERE, top: r(-4, 40), armR: r(-150, 0, -14), foreR: r(-20), loop: {} }), gt(0.7, { ...THERE, top: r(-8, 50), armR: r(-172, 0, -14), foreR: r(-10), loop: m(0, 0.4, 0, [4, 360, 0]) }), gt(1.0, { ...THERE, top: r(-12, 56), armR: r(-178, 0, -14), foreR: r(-10), loop: m(0, 0.5, -0.3, [8, 740, 0]) }), gt(1.2, { ...THERE, top: r(-14, 60), armR: r(-190, 0, -14), foreR: r(-10), loop: m(0, 0.4, -0.6, [14, 1080, 0]) }), gt(1.32, { top: r(26, -16), armR: r(-90), foreR: r(-4) }), gt(1.9, { top: r(22, -10), armR: r(-86), foreR: r(-6) }),
      // The arm itself is the drum: it turns, and he comes.
      gt(2.3, { top: r(-6, 10), armR: r(-80), foreR: r(-6, 220) }), gt(2.8, { top: r(-10, 14), armR: r(-78), foreR: r(-8, 520) }), gt(3.3, { top: r(-8, 14), armR: r(-70), foreR: r(-14, 760) }), gt(4, { foreR: r(-50, 720) })],
    press: [gt(0), gt(0.5, { top: r(-10, -14), armL: r(-150, 0, 6), foreL: r(-30) }), gt(0.92, { top: r(-16, -18), armL: r(-176, 0, 4), foreL: r(-14) }), gt(0.99, { top: r(30, 10), armL: r(-76, 0, -14), foreL: r(-2) }), gt(1.8, { top: r(32, 10), armL: r(-78, 0, -14), foreL: r(-2) }), gt(2.9)],
    spool: round('R', 1), spool2: round('L', -1),
    lash: [gt(0), gt(0.5, { top: r(-10, 24), armR: r(-170, 0, -10), foreR: r(-10) }), gt(1.15, { top: r(-20, 20), armR: r(-200, 0, -10), foreR: r(-24) }), gt(1.21, { top: r(24, -10), armR: r(-92), foreR: r(-4), whip: { s: [1, 1, 12] } }), gt(1.6, { top: r(30, -10), armR: r(-84), foreR: r(-4), whip: { s: [1, 1, 12] } }), gt(1.9, { top: r(24), armR: r(-70), foreR: r(-20), whip: { s: [1, 1, 0.1] } }), gt(2.5)],
    unwind: [gt(0), gt(0.6, { top: r(14, -50), armL: r(-60, 0, 40), armR: r(-60, 0, -40), foreL: r(-90), foreR: r(-90) }), gt(1.2, { top: r(18, -80), armL: r(-60, 0, 44), armR: r(-60, 0, -44), foreL: r(-100), foreR: r(-100) }), gt(1.45, { top: r(4, 250), armL: r(0, 0, -84), armR: r(0, 0, 84), foreL: r(0), foreR: r(0) }), gt(1.7, { top: r(4, 340), armL: r(0, 0, -80), armR: r(0, 0, 80), foreL: r(0), foreR: r(0) }), gt(3, { top: r(8, 360) })],
    // The rope comes back at him.
    snapped: [gt(0, { top: r(-10) }), gt(0.3, { top: r(-34, 16), armR: r(-150, 0, 40), foreR: r(-60), armL: r(-60, 0, -50) }), gt(1.0, { top: r(-26, 12, 8), armR: r(-90, 0, 50), foreR: r(-70), armL: r(-40, 0, -50) }), gt(2.2, { top: r(-10, 0, 4), armR: r(-50, 0, 20) }), gt(2.9)],
    // Away from everything, up, after it: both hands, open.
    grasp: [gt(0), gt(0.35, { ...FREE, top: r(-20), head: r(-40) }), gt(1.0, { ...FREE, top: m(0, 0.24, 0, [-24, 0, 0]), foreL: r(0), foreR: r(0), head: r(-50) }), gt(2.4, { ...FREE, top: m(0, 0.2, 0, [-24, 0, 4]), foreL: r(-4), foreR: r(-4), head: r(-50) }), gt(3.0, { top: r(30), armL: r(-20, 0, -8), armR: r(-20, 0, 8), foreL: r(-10), foreR: r(-10), head: r(20) }), gt(3.4)],
    glance: [gt(0), gt(0.4, { top: r(2), head: r(-44) }), gt(0.8, { top: r(2), head: r(-44) }), gt(1.1)],
    gather: [gt(0), gt(0.5, { ...FREE, top: r(-14), head: r(-40) }), gt(1.0, { ...FREE, top: r(10, 20), armL: r(-60, 0, 30), foreL: r(-100), sheaf: m(0, -0.1, 0.6), head: r(-20) }), gt(1.5, { ...FREE, top: r(16, -20), armR: r(-60, 0, -30), foreR: r(-100), armL: r(-60, 0, 30), foreL: r(-110), sheaf: m(0, -0.3, 1.0) }), gt(2.2, { top: r(24), armL: r(-60, 0, 34), foreL: r(-116), armR: r(-60, 0, -34), foreR: r(-116), sheaf: m(0, -0.3, 1.2) }), gt(3.0, { armL: r(-60, 0, 30), foreL: r(-110), sheaf: m(0, -0.3, 1.2) })],
    // Low this time and short, from the hip; the other arm does not let go.
    tether: [gt(0, { armL: r(-60, 0, 30), foreL: r(-110), sheaf: m(0, -0.3, 1.2) }), gt(0.4, { ...THERE, top: r(12, 60), armR: r(10, 0, 40), foreR: r(-10), armL: r(-60, 0, 30), foreL: r(-110), sheaf: m(0, -0.3, 1.2), loop: m(1.9, -2.6, -0.6, [0, 200, 70]) }), gt(0.92, { ...THERE, top: r(14, 70), armR: r(26, 0, 40), foreR: r(-10), armL: r(-60, 0, 30), foreL: r(-110), sheaf: m(0, -0.3, 1.2), loop: m(1.7, -2.6, -1.4, [0, 560, 70]) }), gt(1.04, { top: r(20, -20), armR: r(-80), foreR: r(-4), armL: r(-60, 0, 30), foreL: r(-110), sheaf: m(0, -0.3, 1.2) }), gt(2.0, { armL: r(-60, 0, 30), foreL: r(-110), sheaf: m(0, -0.3, 1.2) })],
    // His back to everybody, one end after the other to the rings in the ground.
    ties: [gt(0), tying(0.9, 0), ...[1, 2, 3, 4, 5, 6].map((n) => tying(0.9 + n * 0.86, n)), gt(6.6, { top: r(24, 180), armL: r(-6), armR: r(-6), foreL: r(-6), foreR: r(-6), head: r(30) }), gt(60, { top: r(26, 180), armL: r(-4), armR: r(-4), foreL: r(-6), foreR: r(-6), head: r(32) })],
    hurt: [gt(0, { top: r(-6, 0, 5) }), gt(0.5)],
    open: [gt(0, { top: r(-16) }), gt(0.6, { top: r(40), armL: r(-60, 0, -10), armR: r(-60, 0, 10), foreL: r(-16), foreR: r(-16), head: r(20) }), gt(2.6, { top: r(42), armL: r(-62, 0, -10), armR: r(-62, 0, 10), foreL: r(-16), foreR: r(-16), head: r(22) }), gt(3)],
    dead: [gt(0, { top: r(24, 180), armL: r(-6), armR: r(-6), foreL: r(-6), foreR: r(-6), head: r(30) }), gt(2.5, { top: r(44, 180), armL: r(-40), armR: r(-40), foreL: r(-4), foreR: r(-4), head: r(38) }), gt(6, { top: r(46, 180), armL: r(-42), armR: r(-42), foreL: r(-4), foreR: r(-4), head: r(40) })],
  },
};

const RUSTS = [0, 1, 2, 3, 4, 5, 6, 7], QUIET: Record<string, Put> = { shake: no, ...Object.fromEntries(RUSTS.map((i) => ['rust' + i, no])) }, LEAPS: Record<string, Put> = Object.fromEntries(RUSTS.map((i) => ['rust' + i, { m: [i % 2 ? 0.06 : -0.06, 0.1 + (i % 3) * 0.05, 0], s: [1, 2.4, 1] }]));
// ───────── The hauling chain ─────────

/** Half of it has gone into the iron. One big ear lies on that, one hand is free. */
const li = (t: number, p: Record<string, Put> = {}): Key => k(t, { body: r(10, 0, 14), head: r(6, 34, 30), armR: r(-34, 0, 16), foreR: r(-40), ...p });
const listener: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'iron' },
    // The sheet he has grown into: it stands beside and behind him.
    { id: 'wall', on: 'all', at: [-0.46, 0.95, -0.12], size: [0.34, 1.9, 0.9], look: 'iron' }, { id: 'wall2', on: 'all', at: [-0.24, 0.42, -0.34], size: [0.6, 0.84, 0.46], look: 'iron' }, { id: 'seam', on: 'all', at: [-0.27, 1.3, 0.02], size: [0.14, 0.9, 0.5], look: 'cloth' },
    { id: 'body', on: 'all', at: [0.02, 0.62, 0], size: [0.42, 0.66, 0.3], mid: [0, 0.3, 0], look: 'cloth' },
    { id: 'head', on: 'body', at: [-0.02, 0.64, 0.04], size: [0.23, 0.28, 0.25], mid: [0, 0.12, 0.02], look: 'skin' },
    { id: 'ear', on: 'head', at: [-0.15, 0.12, 0.04], size: [0.1, 0.52, 0.5], look: 'face' }, { id: 'lobe', on: 'ear', at: [-0.06, 0, 0], size: [0.08, 0.34, 0.32], look: 'skin' },
    { id: 'armR', on: 'body', at: [0.27, 0.5, 0], size: [0.13, 0.46, 0.13], mid: [0, -0.21, 0], look: 'skin' }, { id: 'foreR', on: 'armR', at: [0, -0.42, 0], size: [0.12, 0.44, 0.12], mid: [0, -0.2, 0], look: 'skin' }, { id: 'fistR', on: 'foreR', at: [0, -0.46, 0], size: [0.22, 0.2, 0.22], look: 'iron' },
    { id: 'legR', on: 'all', at: [0.16, 0.6, 0.02], size: [0.2, 0.3, 0.5], mid: [0, -0.02, 0.2], look: 'cloth' }, { id: 'shinR', on: 'legR', at: [0, -0.04, 0.42], size: [0.15, 0.52, 0.16], mid: [0, -0.26, 0], look: 'cloth' },
    // Rust that leaps up in a line before it: the way the blow will go. Then the blow, along the same line.
    ...[2.2, 4, 5.8, 7.6, 9.4, 11.2, 13, 14.8].map((z, i): Part => ({ id: 'rust' + i, at: [0, 0.05, z], size: [0.14, 0.1, 0.9], look: 'face' })),
    { id: 'shake', at: [0, 0.16, 0], size: [1.0, 0.32, 0.7], look: 'iron' },
  ],
  stand: ['listens'], walk: ['listens'], loops: { listens: 5 },
  poses: {
    listens: [li(0, QUIET), li(2.2, { ...QUIET, body: r(12, 0, 18), head: r(4, 34, 34) }), li(3, { ...QUIET, body: r(12, 0, 18), head: r(4, 34, 34), foreR: r(-52) }), li(5, QUIET)],
    // Up, a halt with the hand at its highest; the rust leaps; and down.
    knock: [li(0, QUIET), li(0.45, { ...QUIET, body: r(-4, 0, 8), head: r(0, 20, 20), armR: r(-160, 0, 14), foreR: r(-30) }), li(0.6, { ...QUIET, body: r(-6, 0, 6), head: r(0, 16, 16), armR: r(-172, 0, 14), foreR: r(-26) }), li(0.7, { ...LEAPS, shake: no, body: r(-6, 0, 6), head: r(0, 16, 16), armR: r(-174, 0, 14), foreR: r(-24) }),
      li(1.3, { ...LEAPS, shake: no, body: r(-9, 0, 6), head: r(0, 14, 14), armR: r(-182, 0, 14), foreR: r(-24) }), li(1.4, { ...LEAPS, shake: m(0, 0, 0.8), body: r(38, 0, 6), head: r(-10, 20, 10), armR: r(-52, 0, 4), foreR: r(-6) }), li(2.3, { shake: m(0, 0, 26), body: r(38, 0, 6), head: r(-10, 20, 10), armR: r(-52, 0, 4), foreR: r(-6) }), li(2.34, { ...QUIET, body: r(36, 0, 6), head: r(-6, 24, 14), armR: r(-52, 0, 4), foreR: r(-10) }), li(3.1, QUIET)],
    hurt: [li(0, { ...QUIET, body: r(-14, 0, -14), head: r(-20, -10, -10), armR: r(-70, 0, 50) }), li(0.6, QUIET)],
    open: [li(0, { ...QUIET, body: r(-10, 0, -16) }), li(0.5, { ...QUIET, body: r(30, 20, -22), head: r(30, 0, -20), armR: r(-20, 0, 30), foreR: r(-10) }), li(1.9, { ...QUIET, body: r(30, 20, -22), head: r(30, 0, -20), armR: r(-20, 0, 26), foreR: r(-10) }), li(2.2, QUIET)],
    // The hand goes over the ear. Now it is quiet.
    dead: [li(0, QUIET), li(1, { ...QUIET, body: r(20, 0, 16), head: r(20, 30, 36), armR: r(-120, 0, -40), foreR: r(-100) }), li(2.4, { ...QUIET, body: r(46, 0, 14), head: r(40, 20, 30), armR: r(-110, 0, -40), foreR: r(-110) }), li(4, { ...QUIET, body: r(52, 0, 14), head: r(44, 20, 30), armR: r(-110, 0, -40), foreR: r(-110) })],
  },
};

/** One of those who hold on: he hangs head down from the one above, his arms go down to the next. The lowest has a face. */
const holder = (n: number, on: string, y: number): Part[] => [
  { id: 'q' + n, on, at: [0, y, 0], size: [0.38, 0.6, 0.24], mid: [0, -0.86, 0], look: n % 2 ? 'cloth' : 'skin' },
  { id: `up${n}L`, on: 'q' + n, at: [-0.1, 0, 0], size: [0.13, 0.62, 0.14], mid: [0, -0.3, 0], look: 'cloth' }, { id: `up${n}R`, on: 'q' + n, at: [0.1, 0, 0], size: [0.13, 0.62, 0.14], mid: [0, -0.3, 0], look: 'cloth' },
  { id: `hd${n}`, on: 'q' + n, at: [0, -1.14, 0.03], size: [0.21, 0.25, 0.23], mid: [0, -0.13, 0], look: n ? 'skin' : 'face' },
  { id: `h${n}L`, on: 'q' + n, at: [-0.23, -1.1, 0], size: [0.1, 0.86, 0.1], mid: [0, -0.42, 0], look: 'skin' }, { id: `h${n}R`, on: 'q' + n, at: [0.23, -1.1, 0], size: [0.1, 0.86, 0.1], mid: [0, -0.42, 0], look: 'skin' },
];
/** Every one leans a little more than the one above him, and the lowest looks where it reaches. */
const lk = (t: number, a: number, b: number, p: Record<string, Put> = {}): Key => k(t, { q3: r(a, 0, b), q2: r(a, 0, b), q1: r(a, 0, b), q0: r(a, 0, b), h0L: r(-16, 0, -8), h0R: r(-16, 0, 8), ...p });
const GONE: Record<string, Put> = Object.fromEntries(['0', '1', '2'].flatMap((n) => ['q' + n, `up${n}L`, `up${n}R`, 'hd' + n, `h${n}L`, `h${n}R`]).map((id) => [id, no]));
const linked: Figure = {
  parts: [
    // The beam is the land's; his feet are hooked over it, 8.9 metres up.
    { id: 'all', at: [0, 8.86, 0], look: 'cloth' }, { id: 'footL', on: 'all', at: [-0.1, 0.06, 0.08], size: [0.13, 0.12, 0.34], look: 'skin' }, { id: 'footR', on: 'all', at: [0.1, 0.06, 0.08], size: [0.13, 0.12, 0.34], look: 'skin' },
    ...holder(3, 'all', 0), ...holder(2, 'q3', -1.92), ...holder(1, 'q2', -1.92), ...holder(0, 'q1', -1.92),
  ],
  stand: ['sways'], walk: ['sways'], loops: { sways: 6 },
  poses: {
    sways: [lk(0, 0.5, -0.8), lk(1.5, -0.4, 0), lk(3, 0.5, 0.8), lk(4.5, -0.4, 0), lk(6, 0.5, -0.8)],
    // Both hands open, sink, and wait.
    reach: [lk(0, 0, 0), lk(0.5, 1.2, 0, { hd0: r(-20), h0L: r(-40, 0, -34), h0R: r(-40, 0, 34) }), lk(1.1, 2.0, 0, { q0: r(5), hd0: r(-34), h0L: r(-30, 0, -26), h0R: r(-30, 0, 26) }), lk(1.3, -2.2, 0, { q0: r(-10), hd0: r(-20), h0L: r(-34, 0, 6), h0R: r(-34, 0, -6) }), lk(2.2, -1.2, 0, { q0: r(-6), h0L: r(-24, 0, 6), h0R: r(-24, 0, -6) }), lk(2.9, 0, 0)],
    clap: [lk(0, 0, 0), lk(0.6, 1.2, 0, { hd0: r(-16), h0L: r(-50, 0, -88), h0R: r(-50, 0, 88) }), lk(0.85, 1.6, 0, { hd0: r(-16), h0L: r(-50, 0, -100), h0R: r(-50, 0, 100) }), lk(1.0, -2.2, 0, { q0: r(-10), h0L: r(-46, 0, 12), h0R: r(-46, 0, -12) }), lk(1.4, -1.6, 0, { h0L: r(-40, 0, 12), h0R: r(-40, 0, -12) }), lk(2.1, 0, 0)],
    torn: [lk(0, 0, 0), lk(0.3, 0, 1.6, { h2L: r(0, 0, -30) }), lk(0.5, 1, -1.8, { h2L: r(0, 0, -80), h2R: r(-20, 0, 20) }), lk(0.7, 0, 0, { q1: m(0, -3.2, 0, [30, 0, 0]), h2L: r(0, 0, -60), h2R: r(-60, 0, 30) }), lk(0.74, 0, 0, GONE), lk(1.4, 0, 0, GONE)],
    pulled: [lk(0, -2, 0, { h0L: r(-24, 0, 6), h0R: r(-24, 0, -6) }), lk(0.4, 0, 0, { h0L: r(-10, 0, 4), h0R: r(-10, 0, -4), all: m(0, -0.3, 0) }), lk(0.6, 0, 1, { all: m(0, -0.14, 0) }), lk(0.9, 0, 0, { q2: m(0, -3.4, 0, [16, 0, 0]) }), lk(0.94, 0, 0, GONE), lk(1.6, 0, 0, GONE)],
    hurt: [lk(0, 2.4, 1.6, { hd0: r(30), h0L: r(-60, 0, -40), h0R: r(-60, 0, 40) }), lk(0.6, 0, 0)],
    open: [lk(0, 2, 0), lk(0.6, 0, 1.4, { hd0: r(24), h0L: r(4, 0, -6), h0R: r(4, 0, 6) }), lk(2, 0, -1.4, { hd0: r(24), h0L: r(4, 0, -6), h0R: r(4, 0, 6) }), lk(2.2, 0, 0)],
    // Only the topmost is left, his hands empty; after a while he draws them up.
    dead: [lk(0, 0, 0, { ...GONE, h3L: r(-20, 0, -20), h3R: r(-20, 0, 20) }), lk(2.4, 0.6, 0, { ...GONE, h3L: r(-6, 0, -6), h3R: r(-6, 0, 6) }), lk(4.4, 0, 0, { ...GONE, h3L: r(-150, 0, 20), h3R: r(-150, 0, -20) })],
  },
};
const loC = (t: number, p: Record<string, Put> = {}): Key => k(t, { body: r(80), head: r(-44), armL: r(-150, 0, -16), armR: r(-150, 0, 16), legL: r(86, 0, -10), legR: r(86, 0, 10), ...p });
const linkedOne: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'cloth' }, { id: 'body', on: 'all', at: [0, 0.2, -0.3], size: [0.38, 0.6, 0.24], mid: [0, 0.3, 0], look: 'cloth' }, { id: 'head', on: 'body', at: [0, 0.62, 0], size: [0.21, 0.25, 0.23], mid: [0, 0.12, 0], look: 'skin' },
    { id: 'armL', on: 'body', at: [-0.24, 0.54, 0], size: [0.1, 0.86, 0.1], mid: [0, -0.42, 0], look: 'skin' }, { id: 'armR', on: 'body', at: [0.24, 0.54, 0], size: [0.1, 0.86, 0.1], mid: [0, -0.42, 0], look: 'skin' },
    { id: 'legL', on: 'all', at: [-0.12, 0.18, -0.34], size: [0.14, 0.8, 0.15], mid: [0, -0.4, 0], look: 'cloth' }, { id: 'legR', on: 'all', at: [0.12, 0.18, -0.34], size: [0.14, 0.8, 0.15], mid: [0, -0.4, 0], look: 'cloth' },
  ],
  stand: ['lies'], walk: ['crawls'], loops: { lies: 3, crawls: 1.4 },
  poses: {
    lies: [loC(0), loC(1.5, { head: r(-34), armR: r(-160, 0, 20) }), loC(3)],
    crawls: [loC(0, { body: r(74, 0, 6), armL: r(-168, 0, -10), armR: r(-96, 0, 20) }), loC(0.7, { body: r(74, 0, -6), armL: r(-96, 0, -20), armR: r(-168, 0, 10) }), loC(1.4, { body: r(74, 0, 6), armL: r(-168, 0, -10), armR: r(-96, 0, 20) })],
    clutch: [loC(0), loC(0.4, { body: r(46), head: r(-30), armR: r(-170, 0, 20), armL: r(-60, 0, -10) }), loC(0.8, { body: r(38), head: r(-26), armR: r(-190, 0, 24), armL: r(-54, 0, -10) }), loC(0.95, { body: r(78), head: r(-40), armR: r(-160, 0, -8), armL: r(-110, 0, -10) }), loC(1.4, { body: r(80), armR: r(-160, 0, -8) }), loC(1.9)],
    hurt: [loC(0, { body: r(50, 0, 24), armL: r(-60, 0, -50), armR: r(-80, 0, 50) }), loC(0.6)],
    open: [loC(0, { body: r(60, 0, 40) }), loC(0.5, { all: m(0, 0.06, 0, [0, 0, 80]), armL: r(-60, 0, -40), armR: r(-60, 0, 40) }), loC(2, { all: m(0, 0.06, 0, [0, 0, 80]), armL: r(-60, 0, -40), armR: r(-60, 0, 40) }), loC(2.2)],
    // The hand stays out, open.
    dead: [loC(0, { body: r(60) }), loC(0.8, { body: r(88), head: r(-4), armR: r(-176, 0, 6), armL: r(-20, 0, -14) }), loC(3, { body: r(89), head: r(-2), armR: r(-178, 0, 4), armL: r(-16, 0, -12) })],
  },
};

/** Two broad irons for hands, and on its back all the rust it has ever scraped off. */
const sc = (t: number, p: Record<string, Put> = {}): Key => k(t, { body: r(26), head: r(-16), armL: r(-44, 0, -12), armR: r(-44, 0, 12), legL: r(-12), legR: r(12), ...p });
const scraper: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'cloth' }, { id: 'body', on: 'all', at: [0, 0.6, 0], size: [0.6, 0.62, 0.4], mid: [0, 0.29, 0], look: 'cloth' },
    { id: 'head', on: 'body', at: [0, 0.6, 0.12], size: [0.26, 0.28, 0.28], mid: [0, 0.08, 0.06], look: 'iron' }, { id: 'ear', on: 'head', at: [0.15, 0.08, 0.05], size: [0.06, 0.13, 0.1], look: 'skin' },
    { id: 'lump1', on: 'body', at: [0, 0.34, -0.42], size: [0.66, 0.74, 0.46], look: 'face' }, { id: 'lump01', on: 'lump1', at: [0.06, 0.42, 0], size: [0.34, 0.16, 0.28], look: 'cloth' },
    { id: 'armL', on: 'body', at: [-0.38, 0.5, 0.05], size: [0.17, 0.52, 0.17], mid: [0, -0.25, 0], look: 'skin' }, { id: 'armR', on: 'body', at: [0.38, 0.5, 0.05], size: [0.17, 0.52, 0.17], mid: [0, -0.25, 0], look: 'skin' },
    { id: 'ironL', on: 'armL', at: [0, -0.5, 0], size: [0.07, 0.62, 0.44], mid: [0, -0.28, 0], look: 'iron' }, { id: 'ironR', on: 'armR', at: [0, -0.5, 0], size: [0.07, 0.62, 0.44], mid: [0, -0.28, 0], look: 'iron' },
    { id: 'legL', on: 'all', at: [-0.18, 0.6, 0], size: [0.22, 0.58, 0.24], mid: [0, -0.31, 0], look: 'cloth' }, { id: 'legR', on: 'all', at: [0.18, 0.6, 0], size: [0.22, 0.58, 0.24], mid: [0, -0.31, 0], look: 'cloth' },
  ],
  stand: ['scrapes'], walk: ['trots'], loops: { scrapes: 1.6, trots: 0.7 },
  poses: {
    scrapes: [sc(0), sc(0.8, { body: r(30), ironL: r(0, 24), ironR: r(0, -24), armL: r(-52, 0, 6), armR: r(-52, 0, -6) }), sc(1.6)],
    trots: [sc(0, { body: r(30, 0, 6), legL: r(-34), legR: r(30) }), sc(0.35, { body: r(30, 0, -6), legL: r(30), legR: r(-34) }), sc(0.7, { body: r(30, 0, 6), legL: r(-34), legR: r(30) })],
    scrape: [sc(0), sc(0.36, { body: r(10, 44), head: r(-8, -34), armR: r(-84, 0, 82), armL: r(-50, 0, -10) }), sc(0.55, { body: r(10, 52), head: r(-8, -40), armR: r(-84, 0, 92), armL: r(-50, 0, -10) }), sc(0.68, { body: r(34, -34), armR: r(-80, 0, -28), legL: r(-24), legR: r(26) }), sc(1.0, { body: r(34, -30), armR: r(-70, 0, -24), legL: r(-24), legR: r(26) }), sc(1.35)],
    scrape2: [sc(0, { body: r(30, -40), armL: r(-84, 0, -70) }), sc(0.3, { body: r(10, -52), head: r(-8, 40), armL: r(-86, 0, -92), armR: r(-40, 0, 6) }), sc(0.5, { body: r(10, -56), head: r(-8, 44), armL: r(-86, 0, -96), armR: r(-40, 0, 6) }), sc(0.63, { body: r(38, 36), armL: r(-78, 0, 30), legL: r(26), legR: r(-26) }), sc(1.15, { body: r(44, 34), armL: r(-60, 0, 26), legL: r(26), legR: r(-26) }), sc(1.65)],
    // Both blades over its head and side by side; then down and on along the ground.
    plane: [sc(0), sc(0.5, { body: r(-14), head: r(6), armL: r(-168, 0, 10), armR: r(-168, 0, -10), ironL: r(0, 80), ironR: r(0, -80) }), sc(0.9, { body: r(-22), head: r(10), armL: r(-184, 0, 10), armR: r(-184, 0, -10), ironL: r(0, 80), ironR: r(0, -80) }), sc(1.08, { all: m(0, -0.1, 0), body: r(58), head: r(-40), armL: r(-70, 0, 12), armR: r(-70, 0, -12), ironL: r(-30, 80), ironR: r(-30, -80), legL: r(-40), legR: r(36) }),
      sc(1.6, { all: m(0, -0.12, 0), body: r(60), head: r(-40), armL: r(-66, 0, 12), armR: r(-66, 0, -12), ironL: r(-30, 80), ironR: r(-30, -80), legL: r(-40), legR: r(36) }), sc(2.2)],
    puff: [sc(0), sc(0.3, { body: r(10, 50), armR: r(40, 0, 30), head: r(-10, -40) }), sc(0.42, { body: r(6, 56), armR: r(56, 0, 24), head: r(-10, -44) }), sc(0.56, { body: r(10, -24), armR: r(-110, 0, 30) }), sc(0.85, { body: r(4, -20), armR: r(-90, 0, 50) }), sc(1.1)],
    burst: [sc(0, { body: r(-10) }), sc(0.3, { body: r(-20, 0, 10), head: r(-14, 60), armL: r(20, 0, -30), armR: r(20, 0, 30) }), sc(1.0, { body: r(24, 80), head: r(10, 60), armL: r(20, 0, -20), armR: r(20, 0, 20) }), sc(1.7, { body: r(24, 80), head: r(10, 60), armL: r(20, 0, -20), armR: r(20, 0, 20) }), sc(2.2)],
    hurt: [sc(0, { body: r(-16), armL: r(-60, 0, -50), armR: r(-60, 0, 50) }), sc(0.6)],
    open: [sc(0, { body: r(-20) }), sc(0.5, { all: m(0, -0.3, 0), body: r(20), head: r(26), armL: r(-8, 0, -20), armR: r(-8, 0, 20), legL: r(-60), legR: r(40) }), sc(1.9, { all: m(0, -0.3, 0), body: r(20), head: r(26), armL: r(-8, 0, -20), armR: r(-8, 0, 20), legL: r(-60), legR: r(40) }), sc(2.2)],
    // It scrapes once more, over the ground beside it, and stops.
    dead: [sc(0, { body: r(-10) }), sc(0.8, { all: m(0, -0.36, 0), body: r(40), head: r(20), armR: r(-70, 0, 20), legL: r(-70), legR: r(50) }), sc(1.6, { all: m(0, -0.36, 0), body: r(46), head: r(20), armR: r(-40, 0, 20), legL: r(-70), legR: r(50) }), sc(3, { all: m(0, -0.44, 0, [0, 0, 0]), body: r(74), head: r(24), armL: r(-50, 0, -30), armR: r(-50, 0, 30), legL: r(-60), legR: r(70) })],
  },
};

// ───────── The mud, and the top of the pillar ─────────

/** On its side in somebody else's hollow, its back to him. */
const ul = (t: number, p: Record<string, Put> = {}): Key => k(t, { all: m(0, 0.2, 0, [0, 90, 84]), body: r(24), head: r(24), armL: r(-50), armR: r(-70), foreL: r(-90), foreR: r(-90), legL: r(-80), legR: r(-64), shinL: r(100), shinR: r(90), ...p });
const us = (t: number, p: Record<string, Put> = {}): Key => k(t, { all: m(0, 0.2, 0), body: r(14), head: r(10), armL: r(-40, 0, -14), armR: r(-40, 0, 14), foreL: r(-30), foreR: r(-30), legL: r(-86, 0, -14), legR: r(-86, 0, 14), shinL: r(40), shinR: r(40), ...p });
const unsettled: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'cloth' }, { id: 'body', on: 'all', at: [0, 0, 0], size: [0.36, 0.56, 0.18], mid: [0, 0.28, 0], look: 'skin' }, { id: 'mud', on: 'body', at: [0.05, 0.34, -0.1], size: [0.3, 0.34, 0.08], look: 'cloth' },
    { id: 'head', on: 'body', at: [0, 0.58, 0.02], size: [0.2, 0.25, 0.22], mid: [0, 0.12, 0.02], look: 'skin' },
    { id: 'armL', on: 'body', at: [-0.23, 0.5, 0], size: [0.1, 0.36, 0.1], mid: [0, -0.17, 0], look: 'skin' }, { id: 'armR', on: 'body', at: [0.23, 0.5, 0], size: [0.1, 0.36, 0.1], mid: [0, -0.17, 0], look: 'skin' },
    { id: 'foreL', on: 'armL', at: [0, -0.34, 0], size: [0.09, 0.34, 0.09], mid: [0, -0.16, 0], look: 'skin' }, { id: 'foreR', on: 'armR', at: [0, -0.34, 0], size: [0.09, 0.34, 0.09], mid: [0, -0.16, 0], look: 'skin' },
    // Hands that have dug until they were broad and flat.
    { id: 'handL', on: 'foreL', at: [0, -0.42, 0], size: [0.27, 0.24, 0.05], look: 'cloth' }, { id: 'handR', on: 'foreR', at: [0, -0.42, 0], size: [0.27, 0.24, 0.05], look: 'cloth' },
    { id: 'legL', on: 'all', at: [-0.11, 0, 0], size: [0.14, 0.42, 0.14], mid: [0, -0.21, 0], look: 'cloth' }, { id: 'legR', on: 'all', at: [0.11, 0, 0], size: [0.14, 0.42, 0.14], mid: [0, -0.21, 0], look: 'cloth' },
    { id: 'shinL', on: 'legL', at: [0, -0.42, 0], size: [0.12, 0.42, 0.12], mid: [0, -0.2, 0], look: 'skin' }, { id: 'shinR', on: 'legR', at: [0, -0.42, 0], size: [0.12, 0.42, 0.12], mid: [0, -0.2, 0], look: 'skin' },
  ],
  stand: ['lies'], walk: ['shuffles'], loops: { lies: 5, shuffles: 1.4 },
  poses: {
    lies: [ul(0), ul(2.5, { body: r(28), armR: r(-64) }), ul(5)],
    shuffles: [us(0, { body: r(24, 0, 8), armL: r(-70, 0, -10) }), us(0.7, { body: r(24, 0, -8), armR: r(-70, 0, 10) }), us(1.4, { body: r(24, 0, 8), armL: r(-70, 0, -10) })],
    // It sits up, opens its arms, and shuts them.
    hugs: [ul(0), us(0.4, { armL: r(-30, 0, -40), armR: r(-30, 0, 40) }), us(0.8, { body: r(-8), head: r(-20), armL: r(-84, 0, -62), armR: r(-84, 0, 62), foreL: r(-10), foreR: r(-10) }), us(1.0, { body: r(-10), head: r(-22), armL: r(-88, 0, -70), armR: r(-88, 0, 70), foreL: r(-6), foreR: r(-6) }), us(1.15, { body: r(32), head: r(30), armL: r(-86, 0, 26), armR: r(-86, 0, -26), foreL: r(-40, 0, 40), foreR: r(-40, 0, -40) }), us(1.9, { body: r(34), head: r(34), armL: r(-80, 0, 26), armR: r(-80, 0, -26), foreL: r(-44, 0, 40), foreR: r(-44, 0, -40) }), us(2.3)],
    // It lays the weight on its breast and lies down under it.
    settles: [us(0), us(0.7, { body: r(40), armL: r(-70, 0, 10), armR: r(-70, 0, -10) }), us(1.6, { body: r(10), head: r(20), armL: r(-60, 0, 20), armR: r(-60, 0, -20), foreL: r(-80), foreR: r(-80) }), us(3.2, { all: m(0, 0.06, 0), body: r(-86), head: r(6), armL: r(-34, 0, 20), armR: r(-34, 0, -20), foreL: r(-70), foreR: r(-70), legL: r(-90, 0, -6), legR: r(-90, 0, 6), shinL: r(4), shinR: r(4) })],
    hurt: [us(0, { body: r(-24), armL: r(-60, 0, -40), armR: r(-60, 0, 40) }), us(0.6)],
    open: [us(0, { body: r(-30) }), us(0.5, { body: r(-60), armL: r(-20, 0, -60), armR: r(-20, 0, 60) }), us(1.9, { body: r(-60), armL: r(-20, 0, -50), armR: r(-20, 0, 50) }), us(2.2)],
    dead: [us(0, { body: r(-20) }), us(0.9, { body: r(-84), armL: r(-20, 0, -60), armR: r(-20, 0, 60) }), ul(2.4), ul(4, { all: m(0, 0.08, 0, [0, 90, 84]) })],
  },
};

/** In the ground to the waist, like the stump of an old tree; arms so long that they lie on the grass. */
const pl = (t: number, p: Record<string, Put> = {}): Key => k(t, { body: r(16), head: r(20), armL: r(-22, 0, -34), armR: r(-22, 0, 34), foreL: r(-46), foreR: r(-46), ...p });
const mowed = (q: 1 | -1): Key[] => { const a = q > 0 ? 'R' : 'L', b = q > 0 ? 'L' : 'R', arm = (x: number, out: number): Put => r(x, 0, out * q); return [pl(0), pl(0.5, { body: r(10, 40 * q), ['arm' + a]: arm(-30, 80), ['fore' + a]: r(-20) }), pl(0.9, { body: r(24, 84 * q), head: r(6, -60 * q), ['arm' + a]: arm(-62, 24), ['fore' + a]: r(-8) }), pl(1.35, { body: r(26, 96 * q), head: r(6, -70 * q), ['arm' + a]: arm(-62, 22), ['fore' + a]: r(-6), ['arm' + b]: r(-50, 0, 20 * q) }), pl(1.9, { body: r(28, -74 * q), head: r(6, 40 * q), ['arm' + a]: arm(-62, 14), ['fore' + a]: r(-6) }), pl(2.5, { body: r(28, -66 * q), ['arm' + a]: arm(-56, 10), ['fore' + a]: r(-14) }), pl(3.1)]; };
const planted: Figure = {
  parts: [
    { id: 'earth', at: [0, 0.05, 0], size: [1.2, 0.12, 1.1], look: 'cloth' }, { id: 'all', at: [0, 0, 0], look: 'stone' },
    { id: 'body', on: 'all', at: [0, 0.02, 0], size: [0.72, 0.84, 0.48], mid: [0, 0.4, 0], look: 'cloth' },
    // The stones he has tied to himself, and grass in his hair.
    { id: 'stone1', on: 'body', at: [-0.2, 0.3, -0.28], size: [0.4, 0.38, 0.26], look: 'stone' }, { id: 'stone2', on: 'body', at: [0.24, 0.52, -0.27], size: [0.36, 0.32, 0.24], look: 'stone' }, { id: 'stone3', on: 'body', at: [0.05, 0.16, 0.27], size: [0.44, 0.28, 0.18], look: 'stone' },
    { id: 'head', on: 'body', at: [0, 0.84, 0.06], size: [0.28, 0.28, 0.28], mid: [0, 0.1, 0.05], look: 'skin' }, { id: 'hair', on: 'head', at: [0, 0.18, -0.08], size: [0.42, 0.24, 0.42], look: 'stone' }, { id: 'hair2', on: 'hair', at: [0.06, -0.24, -0.16], size: [0.3, 0.5, 0.12], look: 'stone' },
    { id: 'armL', on: 'body', at: [-0.42, 0.7, 0.02], size: [0.18, 0.86, 0.18], mid: [0, -0.42, 0], look: 'skin' }, { id: 'armR', on: 'body', at: [0.42, 0.7, 0.02], size: [0.18, 0.86, 0.18], mid: [0, -0.42, 0], look: 'skin' },
    { id: 'foreL', on: 'armL', at: [0, -0.84, 0], size: [0.16, 1.16, 0.16], mid: [0, -0.56, 0], look: 'skin' }, { id: 'foreR', on: 'armR', at: [0, -0.84, 0], size: [0.16, 1.16, 0.16], mid: [0, -0.56, 0], look: 'skin' },
    { id: 'handL', on: 'foreL', at: [0, -1.24, 0], size: [0.3, 0.32, 0.14], look: 'cloth' }, { id: 'handR', on: 'foreR', at: [0, -1.24, 0], size: [0.3, 0.32, 0.14], look: 'cloth' },
  ],
  stand: ['stands'], walk: ['stands'], loops: { stands: 6 },
  poses: {
    stands: [pl(0), pl(3, { body: r(19, 4), head: r(26) }), pl(6)], mows: mowed(1), mows2: mowed(-1),
    beats: [pl(0), pl(0.6, { body: r(-6), head: r(-4), armL: r(-150, 0, -6), armR: r(-150, 0, 6), foreL: r(-50), foreR: r(-50) }), pl(1.0, { body: r(-12), head: r(-6), armL: r(-166, 0, -4), armR: r(-166, 0, 4), foreL: r(-40), foreR: r(-40) }), pl(1.12, { body: r(40), head: r(-10), armL: r(-62, 0, 4), armR: r(-62, 0, -4), foreL: r(-20), foreR: r(-20) }), pl(1.6, { body: r(40), armL: r(-60, 0, 4), armR: r(-60, 0, -4), foreL: r(-20), foreR: r(-20) }), pl(2.1)],
    // It draws the weight to its breast, goes one piece deeper, and is still.
    settles: [pl(0), pl(0.8, { body: r(44), armL: r(-60, 0, 10), armR: r(-60, 0, -10), foreL: r(-20), foreR: r(-20) }), pl(1.9, { body: r(10), head: r(40), armL: r(-40, 0, 14), armR: r(-40, 0, -14), foreL: r(-120), foreR: r(-120) }), pl(3.6, { all: m(0, -0.42, 0), body: r(8), head: r(46), armL: r(-40, 0, 14), armR: r(-40, 0, -14), foreL: r(-120), foreR: r(-120) })],
    hurt: [pl(0, { body: r(-14), armL: r(-40, 0, -60), armR: r(-40, 0, 60) }), pl(0.6)],
    open: [pl(0, { body: r(-10) }), pl(0.6, { body: r(50, 0, 14), head: r(30), armL: r(-60, 0, -20), armR: r(-60, 0, 20), foreL: r(0), foreR: r(0) }), pl(1.9, { body: r(50, 0, 14), head: r(30), armL: r(-60, 0, -20), armR: r(-60, 0, 20), foreL: r(0), foreR: r(0) }), pl(2.2)],
    dead: [pl(0, { body: r(-10) }), pl(1.4, { body: r(62), head: r(20), armL: r(-70, 0, -24), armR: r(-70, 0, 24), foreL: r(6), foreR: r(6) }), pl(3.6, { all: m(0, -0.5, 0), body: r(66), head: r(24), armL: r(-70, 0, -24), armR: r(-70, 0, 24), foreL: r(8), foreR: r(8) })],
  },
};

/** Bent over what it writes; both hands are pens, the head a pile of paper of which one leaf turns now and then. */
const cw = (t: number, p: Record<string, Put> = {}): Key => k(t, { body: r(38), head: r(6), armL: r(-54, 0, -8), armR: r(-54, 0, 8), foreL: r(-30), foreR: r(-30), legL: r(-10), legR: r(12), ...p });
const copyist: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'cloth' }, { id: 'body', on: 'all', at: [0, 0.88, 0], size: [0.4, 0.68, 0.24], mid: [0, 0.32, 0], look: 'cloth' }, { id: 'coat', on: 'all', at: [0, 0.86, -0.02], size: [0.44, 0.54, 0.3], mid: [0, -0.24, 0], look: 'cloth' },
    { id: 'head', on: 'body', at: [0, 0.7, 0.04], size: [0.34, 0.3, 0.44], mid: [0, 0.14, 0.05], look: 'face' }, { id: 'leaf', on: 'head', at: [0, 0.31, -0.16], size: [0.33, 0.015, 0.42], mid: [0, 0.01, 0.21], look: 'face' },
    { id: 'armL', on: 'body', at: [-0.27, 0.58, 0.02], size: [0.11, 0.44, 0.11], mid: [0, -0.21, 0], look: 'cloth' }, { id: 'armR', on: 'body', at: [0.27, 0.58, 0.02], size: [0.11, 0.44, 0.11], mid: [0, -0.21, 0], look: 'cloth' },
    { id: 'foreL', on: 'armL', at: [0, -0.42, 0], size: [0.09, 0.36, 0.09], mid: [0, -0.17, 0], look: 'skin' }, { id: 'foreR', on: 'armR', at: [0, -0.42, 0], size: [0.09, 0.36, 0.09], mid: [0, -0.17, 0], look: 'skin' },
    { id: 'penL', on: 'foreL', at: [0, -0.36, 0], size: [0.07, 0.72, 0.07], mid: [0, -0.34, 0], look: 'iron' }, { id: 'penR', on: 'foreR', at: [0, -0.36, 0], size: [0.07, 0.72, 0.07], mid: [0, -0.34, 0], look: 'iron' },
    { id: 'legL', on: 'all', at: [-0.12, 0.88, 0], size: [0.14, 0.86, 0.15], mid: [0, -0.44, 0], look: 'cloth' }, { id: 'legR', on: 'all', at: [0.12, 0.88, 0], size: [0.14, 0.86, 0.15], mid: [0, -0.44, 0], look: 'cloth' },
  ],
  stand: ['writes'], walk: ['hurries'], loops: { writes: 2.4, hurries: 0.9 },
  poses: {
    writes: [cw(0), cw(0.6, { armR: r(-54, 0, -8), leaf: r(-20) }), cw(1.2, { leaf: r(-170), armL: r(-54, 0, 6) }), cw(1.25, { leaf: r(0), armL: r(-54, 0, 6) }), cw(1.8, { armR: r(-60, 0, 14) }), cw(2.4)],
    hurries: [cw(0, { body: r(44, 0, 4), legL: r(-32), legR: r(28) }), cw(0.45, { body: r(44, 0, -4), legL: r(28), legR: r(-32) }), cw(0.9, { body: r(44, 0, 4), legL: r(-32), legR: r(28) })],
    // The pen goes up and back; one long line, away from it.
    line: [cw(0), cw(0.45, { body: r(-4, 24), head: r(10, -20), armR: r(-150, 0, 10), foreR: r(-40) }), cw(0.8, { body: r(-12, 30), head: r(12, -26), armR: r(-178, 0, 8), foreR: r(-24), legL: r(-24), legR: r(20) }), cw(1.0, { all: m(0, -0.1, 0), body: r(58, -12), head: r(-24), armR: r(-76), foreR: r(-4), legL: r(-40), legR: r(34) }), cw(1.4, { all: m(0, -0.1, 0), body: r(58, -12), head: r(-24), armR: r(-70), foreR: r(-6), legL: r(-40), legR: r(34) }), cw(1.7)],
    stroke: [cw(0), cw(0.44, { body: r(14, 52), head: r(-4, -44), armR: r(-84, 0, 70), foreR: r(-12) }), cw(0.62, { body: r(12, 60), head: r(-4, -50), armR: r(-84, 0, 80), foreR: r(-8) }), cw(0.8, { body: r(32, -40), armR: r(-80, 0, -20), foreR: r(-8), legL: r(-26), legR: r(26) }), cw(1.1, { body: r(34, -34), armR: r(-70, 0, -14) }), cw(1.5)],
    stroke2: [cw(0, { body: r(32, -40) }), cw(0.34, { body: r(14, -54), head: r(-4, 46), armL: r(-84, 0, -74), foreL: r(-10) }), cw(0.52, { body: r(12, -60), head: r(-4, 50), armL: r(-84, 0, -82), foreL: r(-8) }), cw(0.7, { body: r(32, 40), armL: r(-80, 0, 20), foreL: r(-8), legL: r(26), legR: r(-26) }), cw(1.1, { body: r(34, 34), armL: r(-70, 0, 14) }), cw(1.5)],
    // Down on one knee, its face over the page, and blows, three times.
    dries: [cw(0), cw(0.5, { all: m(0, -0.4, 0), body: r(74), head: r(24), armL: r(-60, 0, -34), armR: r(-60, 0, 34), legL: r(-80), legR: r(50) }), cw(1.0, { all: m(0, -0.44, 0), body: r(80), head: r(28), armL: r(-60, 0, -34), armR: r(-60, 0, 34), legL: r(-80), legR: r(50), leaf: r(-40) }), cw(1.5, { all: m(0, -0.38, 0), body: r(70), head: r(18), armL: r(-60, 0, -34), armR: r(-60, 0, 34), legL: r(-80), legR: r(50) }), cw(2.0, { all: m(0, -0.44, 0), body: r(80), head: r(28), armL: r(-60, 0, -34), armR: r(-60, 0, 34), legL: r(-80), legR: r(50), leaf: r(-40) }), cw(2.4, { all: m(0, -0.38, 0), body: r(70), head: r(18), armL: r(-60, 0, -34), armR: r(-60, 0, 34), legL: r(-80), legR: r(50) }), cw(2.9)],
    hurt: [cw(0, { body: r(-14), leaf: r(-120), armL: r(-60, 0, -40), armR: r(-60, 0, 40) }), cw(0.6)],
    open: [cw(0, { body: r(-20), leaf: r(-90) }), cw(0.5, { all: m(0, -0.42, 0), body: r(30), head: r(34), armL: r(-10, 0, -20), armR: r(-10, 0, 20), legL: r(-80), legR: r(60) }), cw(1.9, { all: m(0, -0.42, 0), body: r(30), head: r(34), armL: r(-10, 0, -20), armR: r(-10, 0, 20), legL: r(-80), legR: r(60) }), cw(2.2)],
    // It writes to the end of the line.
    dead: [cw(0, { body: r(-10) }), cw(0.9, { all: m(0, -0.5, 0), body: r(64), head: r(20), armR: r(-70, 0, 10), legL: r(-90), legR: r(66) }), cw(1.8, { all: m(0, -0.5, 0), body: r(70), head: r(24), armR: r(-60, 0, -24), legL: r(-90), legR: r(66) }), cw(3.2, { all: m(0, -0.62, 0), body: r(86), head: r(4), leaf: r(-150), armL: r(-80, 0, -50), armR: r(-90, 0, -10), legL: r(-90), legR: r(80) })],
  },
};

/** Stands in until his own figure, washed in with ink, takes its place (art-tool/shade.mjs). As tall as he is; no face, no weapon. */
const sh = (t: number, p: Record<string, Put> = {}): Key => k(t, { body: r(6), armL: r(-16, 0, -8), armR: r(-16, 0, 8), foreL: r(-16), foreR: r(-16), legL: r(-8), legR: r(10), ...p });
const LIFTED: Record<string, Put> = { body: r(-4), head: r(-12), armL: r(-112, 0, -6), armR: r(-112, 0, 6), foreL: r(-40), foreR: r(-40), legL: r(0), legR: r(0) }, SITS: Record<string, Put> = { all: m(0, -0.74, 0), body: r(4), legL: r(-88, 0, -6), legR: r(-88, 0, 6) };
const cutR = (up: number, on: number, back: number): Key[] => [sh(0), sh(up * 0.6, { body: r(2, 46), head: r(0, -38), armR: r(-84, 0, 64) }), sh(up - 0.03, { body: r(2, 54), head: r(0, -44), armR: r(-84, 0, 78), legL: r(-20), legR: r(20) }), sh(on, { body: r(18, -44), head: r(0, 30), armR: r(-82, 0, -26), foreR: r(-6), legL: r(-26), legR: r(26) }), sh((on + back) / 2, { body: r(16, -34), armR: r(-70, 0, -20), legL: r(-22), legR: r(22) }), sh(back)];
const cutL = (up: number, on: number, back: number): Key[] => [sh(0, { body: r(16, -34) }), sh(up - 0.03, { body: r(4, -54), head: r(0, 44), armR: r(-96, 0, -58), foreR: r(-30) }), sh(on, { body: r(16, 44), head: r(0, -30), armR: r(-84, 0, 60), legL: r(24), legR: r(-26) }), sh((on + back) / 2, { body: r(12, 34), armR: r(-70, 0, 46) }), sh(back)];
const stab = (up: number, on: number, back: number): Key[] => [sh(0), sh(up * 0.6, { body: r(0, 40), head: r(0, -34), armR: r(-20, 0, 20), foreR: r(-110), legL: r(-24), legR: r(24) }), sh(up - 0.03, { body: r(-4, 48), head: r(0, -40), armR: r(-6, 0, 22), foreR: r(-122), legL: r(-24), legR: r(24) }), sh(on, { body: r(28, -24), head: r(-14, 16), armR: r(-94), foreR: r(-2), legL: r(-40), legR: r(36) }), sh((on + back) / 2, { body: r(22, -20), armR: r(-84), legL: r(-34), legR: r(30) }), sh(back)];
const shadow: Figure = {
  parts: [
    { id: 'all', at: [0, 0, 0], look: 'cloth' }, { id: 'body', on: 'all', at: [0, 0.94, 0], size: [0.42, 0.6, 0.24], mid: [0, 0.28, 0], look: 'cloth' }, { id: 'coat', on: 'all', at: [0, 0.92, -0.02], size: [0.46, 0.46, 0.3], mid: [0, -0.2, 0], look: 'cloth' }, { id: 'head', on: 'body', at: [0, 0.6, 0], size: [0.2, 0.26, 0.22], mid: [0, 0.13, 0.01], look: 'cloth' },
    { id: 'armL', on: 'body', at: [-0.27, 0.52, 0], size: [0.12, 0.34, 0.12], mid: [0, -0.16, 0], look: 'cloth' }, { id: 'armR', on: 'body', at: [0.27, 0.52, 0], size: [0.12, 0.34, 0.12], mid: [0, -0.16, 0], look: 'cloth' },
    { id: 'foreL', on: 'armL', at: [0, -0.32, 0], size: [0.1, 0.42, 0.1], mid: [0, -0.2, 0], look: 'cloth' }, { id: 'foreR', on: 'armR', at: [0, -0.32, 0], size: [0.1, 0.42, 0.1], mid: [0, -0.2, 0], look: 'cloth' },
    { id: 'legL', on: 'all', at: [-0.11, 0.94, 0], size: [0.16, 0.92, 0.17], mid: [0, -0.47, 0], look: 'cloth' }, { id: 'legR', on: 'all', at: [0.11, 0.94, 0], size: [0.16, 0.92, 0.17], mid: [0, -0.47, 0], look: 'cloth' },
  ],
  stand: ['stands'], walk: ['goes'], loops: { stands: 4, goes: 1.1 },
  poses: {
    stands: [sh(0), sh(2, { body: r(8), armL: r(-19, 0, -9), armR: r(-19, 0, 9) }), sh(4)], goes: [sh(0, { legL: r(-28), legR: r(26), armL: r(6), armR: r(-30) }), sh(0.55, { legL: r(26), legR: r(-28), armL: r(-30), armR: r(6) }), sh(1.1, { legL: r(-28), legR: r(26), armL: r(6), armR: r(-30) })],
    light1: cutR(0.28, 0.38, 0.86), light2: cutL(0.24, 0.34, 0.84), light3: stab(0.4, 0.5, 1.08), heavy: stab(0.6, 0.72, 1.3), 'run-hit': cutR(0.3, 0.42, 0.98), 'roll-hit': stab(0.2, 0.3, 0.78),
    ward: [sh(0), sh(0.25, { body: r(4, 14), armL: r(-86, 0, 14), foreL: r(-40), armR: r(-70, 0, -14), foreR: r(-60) }), sh(0.95, { body: r(4, 14), armL: r(-86, 0, 14), foreL: r(-40), armR: r(-70, 0, -14), foreR: r(-60) }), sh(1.3)],
    // The palms turned to each other, as one who wants to be lifted.
    asks: [sh(0), sh(0.4, { legL: r(0), legR: r(0), body: r(4) }), sh(1.2, LIFTED), sh(2.7, { ...LIFTED, armL: r(-106, 0, -6), armR: r(-106, 0, 6) }), sh(4.2, LIFTED), sh(4.6)],
    'goes-down': [sh(0), sh(1.4, { all: m(0, -0.3, 0), body: r(20), legL: r(-46), legR: r(-46) }), sh(2.4, SITS), sh(3.0, { ...SITS, ...LIFTED, legL: r(-88, 0, -6), legR: r(-88, 0, 6) }), sh(3.6, { ...SITS, ...LIFTED, legL: r(-88, 0, -6), legR: r(-88, 0, 6) })],
    waits: [sh(0, { ...SITS, ...LIFTED, legL: r(-88, 0, -6), legR: r(-88, 0, 6) })],
    hurt: [sh(0, { body: r(-20), head: r(-10), armL: r(-40, 0, -30), armR: r(-40, 0, 30) }), sh(0.6)],
    open: [sh(0, { body: r(-20) }), sh(0.5, { all: m(0, -0.4, 0), body: r(20), head: r(20), armL: r(-4, 0, -10), armR: r(-4, 0, 10), legL: r(-80), legR: r(56) }), sh(1.9, { all: m(0, -0.4, 0), body: r(20), head: r(20), armL: r(-4, 0, -10), armR: r(-4, 0, 10), legL: r(-80), legR: r(56) }), sh(2.2)],
    dead: [sh(0, { ...SITS, ...LIFTED, legL: r(-88, 0, -6), legR: r(-88, 0, 6) }), sh(0.6, { all: { m: [0, 0, 0], s: [0, 0, 0] }, body: no, coat: no, head: no, armL: no, armR: no, foreL: no, foreR: no, legL: no, legR: no })],
  },
};

export const BOXES: Record<string, Figure> = { tethered, leadback, hookarm, swallower, shutin, catcher, rummager, household, leaner, recarver, caller: callman, straightener, striker, ladler, miscast, trimmer, weigher, underfloor, hungout, paving, turntaker, sunk, allbearer, inverted, sweeper, knotter, gatherer, listener, linked, 'linked-one': linkedOne, scraper, unsettled, planted, copyist, 'copyist-still': copyist, shadow };

const NONE: Required<Put> = { r: [0, 0, 0], m: [0, 0, 0], s: [1, 1, 1] };
/** How every part is put at this moment of a pose. Between two keys it eases in and out; loops go round. */
export function putAt(f: Figure, pose: string, t: number): Record<string, Required<Put>> {
  const keys = f.poses[pose] ?? f.poses[f.stand[0]], long = f.loops[pose];
  const at = long ? t % long : t;
  let i = 0;
  while (i < keys.length - 2 && at >= keys[i + 1].t) i++;
  const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)];
  const q = b.t > a.t ? Math.min(1, Math.max(0, (at - a.t) / (b.t - a.t))) : 1, e = q * q * (3 - 2 * q);
  const mix = (x: readonly number[], y: readonly number[]): [number, number, number] => [0, 1, 2].map((n) => x[n] + (y[n] - x[n]) * e) as [number, number, number];
  return Object.fromEntries(f.parts.map((p) => {
    const x = { ...NONE, ...a.p[p.id] }, y = { ...NONE, ...b.p[p.id] };
    return [p.id, { r: mix(x.r, y.r), m: mix(x.m, y.m), s: mix(x.s, y.s) }];
  }));
}
