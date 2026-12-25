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

export const BOXES: Record<string, Figure> = { tethered, leadback, hookarm, swallower };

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
