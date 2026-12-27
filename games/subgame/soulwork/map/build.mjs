// Tools for writing an area down: floors, slopes, walls with openings, cliffs. Runs only when content/areas.ts is made,
// never in the game. The measures are those of art/KIT.md: steps of 2 m on the ground, 2 m of height on 4 m of stairs.

const r3 = (v) => Math.round(v * 1000) / 1000;

export function area(id, next = []) {
  const a = { id, next, floors: [], walls: [], rests: [], foes: [], items: [], people: [], doors: [], links: [], rooms: [], signs: [], props: [], lamps: [], sights: [] };
  const lintels = [], name = (n) => (n.startsWith(id + '-') ? n : `${id}-${n}`);
  const t = {
    data: a,
    /** Any convex flat piece; corners [x, z, y]. */
    floor(p, look = 'stone', more = {}) { a.floors.push({ p: p.map((q) => q.map(r3)), look, ...more }); },
    /** A level rectangle. */
    pad(x0, z0, x1, z1, y, look = 'stone', more = {}) { t.floor([[x0, z0, y], [x1, z0, y], [x1, z1, y], [x0, z1, y]], look, more); },
    /** A slope over the rectangle that rises from y0 to y1 towards 'n', 's', 'e' or 'w'. */
    slope(x0, z0, x1, z1, y0, y1, to, look = 'steps', more = {}) {
      const h = (x, z) => (to === 'n' ? (z === z1 ? y1 : y0) : to === 's' ? (z === z0 ? y1 : y0) : to === 'e' ? (x === x1 ? y1 : y0) : x === x0 ? y1 : y0);
      t.floor([[x0, z0, h(x0, z0)], [x1, z0, h(x1, z0)], [x1, z1, h(x1, z1)], [x0, z1, h(x0, z1)]], look, more);
    },
    /**
     * A wall from a to b that stands on y and is `high`. `gaps`: [from, to, height] along it, measured from a;
     * above the height the wall goes on.
     */
    wall(x0, z0, x1, z1, y, high = 4, { t: thick = 0.5, look = 'wall', gaps = [] } = {}) {
      const long = Math.hypot(x1 - x0, z1 - z0), at = (d) => [r3(x0 + (x1 - x0) * d / long), r3(z0 + (z1 - z0) * d / long)];
      const put = (from, to, y0, y1) => { if (to - from > 0.01 && y1 - y0 > 0.01) a.walls.push({ a: at(from), b: at(to), y0: r3(y0), y1: r3(y1), t: thick, look }); };
      let d = 0;
      for (const [from, to, h] of [...gaps].sort((p, q) => p[0] - q[0])) { put(d, from, y, y + high); put(from, to, y + (h ?? high), y + high); if (thick >= 0.5 && h < high) lintels.push([a.walls.at(-1), y + h]); d = to; }
      put(d, long, y, y + high);
    },
    /**
     * Shuts the undersides of all walls that begin above an opening: painted walls are hollow, and from below one would look into them.
     * Neighbours lie a little higher or lower, so that they never share a plane.
     * Called at the very end of an area, because floors are only ever added behind the others.
     * `round`: parts that fill the top of an opening themselves; over those nothing is laid.
     */
    soffits(round = []) {
      for (const [i, [w, y]] of lintels.entries()) {
        const l = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]), u = (w.b[0] - w.a[0]) / l, v = (w.b[1] - w.a[1]) / l, h = w.t / 2 - 0.02, at = (p, k, s) => [p[0] + u * k * 0.05 - v * h * s, p[1] + v * k * 0.05 + u * h * s, y + 0.1 + (i % 4) * 0.006];
        if (a.props.some((p) => round.includes(p.model) && Math.hypot(p.at[0] - (w.a[0] + w.b[0]) / 2, p.at[2] - (w.a[1] + w.b[1]) / 2) < 0.3 && p.at[1] < y && p.at[1] > y - 9)) continue;
        t.floor([at(w.a, -1, 1), at(w.a, -1, -1), at(w.b, 1, -1), at(w.b, 1, 1)], 'roof', { thick: 0.14 });
      }
    },
    /** Walls round a rectangle. `gaps`: { n: [[from, to, height]], ... } in the world's x or z; a side given as false is left out. */
    walls(x0, z0, x1, z1, y, high, { gaps = {}, ...more } = {}) {
      const side = (key, ax, az, bx, bz, off) => { if (gaps[key] !== false) t.wall(ax, az, bx, bz, y, high, { ...more, gaps: (gaps[key] ?? []).map(([p, q, h]) => [p - off, q - off, h]) }); };
      side('s', x0, z0, x1, z0, x0); side('n', x0, z1, x1, z1, x0); side('w', x0, z0, x0, z1, z0); side('e', x1, z0, x1, z1, z0);
    },
    /** A low wall that stops the feet and not the eye. */
    low(x0, z0, x1, z1, y, more = {}) { t.wall(x0, z0, x1, z1, y, 1.1, { t: 0.4, look: 'low', ...more }); },
    /** A railing along an edge whose height goes from y0 at a to y1 at b: in pieces, each as high as its upper end asks. */
    rail(x0, z0, x1, z1, y0, y1, look = 'rail') {
      // The painted rail leans from a up to b (dress.ts).
      if (look === 'rail' && y0 > y1) return t.rail(x1, z1, x0, z0, y1, y0, look);
      const n = Math.max(1, Math.round(Math.abs(y1 - y0) / 1)), at = (i) => [r3(x0 + (x1 - x0) * i / n), r3(z0 + (z1 - z0) * i / n)], h = (i) => y0 + (y1 - y0) * i / n;
      for (let i = 0; i < n; i++) a.walls.push({ a: at(i), b: at(i + 1), y0: r3(Math.min(h(i), h(i + 1)) - 0.2), y1: r3(Math.max(h(i), h(i + 1)) + 1), t: look === 'rail' ? 0.2 : 0.4, look });
    },
    /** The face of rock under an edge: from far down to just inside the slab above. */
    cliff(x0, z0, x1, z1, y0, y1, thick = 1.2) { a.walls.push({ a: [x0, z0], b: [x1, z1], y0, y1: r3(y1 - 0.2), t: thick, look: 'cliff' }); },
    /** A solid heap one cannot walk up: crates, a scale, a pillar. */
    block(x0, z0, x1, z1, y, high, look = 'crate') {
      const wide = x1 - x0, deep = z1 - z0;
      a.walls.push(wide > deep ? { a: [x0, r3((z0 + z1) / 2)], b: [x1, r3((z0 + z1) / 2)], y0: y, y1: r3(y + high), t: r3(deep), look } : { a: [r3((x0 + x1) / 2), z0], b: [r3((x0 + x1) / 2), z1], y0: y, y1: r3(y + high), t: r3(wide), look });
    },
    /** The body of somebody or something that stands turned: `wide` across, from `back` to `front` along the way it faces. Not drawn.
     *  Who may leave for good has `door: 'left-<who>'`: the body goes with them. */
    body(x, y, z, yaw, wide, back, front, high, more = {}) {
      const c = Math.cos(yaw * Math.PI / 180), n = Math.sin(yaw * Math.PI / 180), m = (back + front) / 2, at = (u) => [r3(x + c * u + n * m), r3(z - n * u + c * m)];
      a.walls.push({ a: at(-wide / 2), b: at(wide / 2), y0: y, y1: r3(y + high), t: r3(front - back), look: 'unseen', ...more });
    },
    /** Where a new journey wakes up. */
    start(x, y, z, yaw) { a.start = [x, y, z, yaw]; },
    /** `guide`: where the Lamplighter stands and which way she faces, 1.3 to 1.8 m from the post with nothing between, clear of the hero, who sits 1.4 m from it towards `yaw`. */
    rest(n, x, y, z, yaw = 0, guide = undefined) { a.rests.push({ id: name(n), at: [x, y, z], yaw, ...(guide && { guide }) }); a.lamps.push({ at: [x, r3(y + 1.7), z], radius: 10 }); },
    foe(n, kind, x, y, z, yaw = 0, more = {}) { a.foes.push({ id: name(n), kind, at: [x, y, z], yaw, ...more }); },
    item(n, what, x, y, z, more = {}) { a.items.push({ id: name(n), item: what, at: [x, y, z], ...more }); },
    person(n, who, x, y, z, yaw = 0, more = {}) { a.people.push({ id: name(n), who, at: [x, y, z], yaw, ...more }); },
    /** A door leaf in an opening from a to b. `side`: the point it can be opened from. */
    door(n, x0, z0, x1, z1, y, high, side, more = {}) {
      const wide = Math.hypot(x1 - x0, z1 - z0), id = name(n);
      a.walls.push({ a: [x0, z0], b: [x1, z1], y0: y, y1: r3(y + high), t: 0.24, look: 'door', door: id });
      a.doors.push({ id, at: [r3((x0 + x1) / 2), y, r3((z0 + z1) / 2)], yaw: Math.abs(x1 - x0) > Math.abs(z1 - z0) ? 0 : 90, wide: r3(wide), ...(side ? { side } : {}), ...more });
    },
    ladder(n, low, high, yaw, more = {}) { a.links.push({ id: name(n), kind: 'ladder', low, high, yaw, ...more }); },
    lift(n, low, high, yaw, more = {}) { a.links.push({ id: name(n), kind: 'lift', low, high, yaw, ...more }); },
    room(n, boss, p, y0, y1, mist, more = {}) { a.rooms.push({ id: name(n), boss, p, y0, y1, mist, ...more }); },
    /** Something to read or to look at: its key in content/places.ts. */
    sign(key, x, y, z, yaw = 0) { a.signs.push({ id: key, at: [x, y, z], yaw }); },
    prop(model, x, y, z, yaw = 0, scale = 1, lean = 0) { a.props.push({ model, at: [x, y, z], yaw, scale, ...(lean && { lean }) }); },
    sight(from, to, what) { a.sights.push({ from, to, what }); },
  };
  return t;
}
