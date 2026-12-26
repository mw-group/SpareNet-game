// A made-up land behind the first area, only for checks: how areas come and go. b is the first area once more, far off to the east; c and d
// are bare plates with a door between them that waits for what lies behind it. Nothing of this is in the game.
export const EAST = 1000, X = 2040;

/** The first area once more, so far to the east, with ids of its own. */
function again(area, dx, end) {
  const a = JSON.parse(JSON.stringify(area)), id = (o) => { o.id += end; }, at = (o) => { if (o.at) o.at[0] += dx; }, flat = (o) => { o.a[0] += dx; o.b[0] += dx; };
  a.kit = area.kit ?? area.id; a.id = 'b'; delete a.start; a.sights = [];
  for (const f of a.floors) for (const c of f.p) c[0] += dx;
  for (const w of a.walls) { flat(w); if (w.door) w.door += end; }
  for (const k of ['rests', 'foes', 'items', 'people', 'doors', 'signs']) for (const o of a[k] ?? []) { id(o); at(o); }
  for (const o of [...a.props, ...a.lamps]) at(o);
  for (const f of a.foes) { if (f.room) f.room += end; if (f.carry) f.carry[0] += dx; for (const p of f.patrol ?? []) p[0] += dx; }
  for (const d of a.doors) if (d.side) d.side[0] += dx;
  for (const l of a.links) { id(l); l.low[0] += dx; l.high[0] += dx; }
  for (const r of a.rooms) { id(r); for (const c of r.p) c[0] += dx; for (const m of r.mist) flat(m); }
  return a;
}
const bare = (id, x0, x1, next, more) => ({ id, next, floors: [{ p: [[x0, -20, 0], [x1, -20, 0], [x1, 20, 0], [x0, 20, 0]], look: 'stone' }], walls: [], rests: [], foes: [], items: [], people: [], doors: [], links: [], rooms: [], props: [], lamps: [], sights: [], ...more });

/** The first area and three made-up ones, one behind the other. */
export function strip(first) {
  const wall = (z0, z1, door) => ({ a: [X, z0], b: [X, z1], y0: 0, y1: 4, t: 0.4, look: door ? 'door' : 'wall', ...(door ? { door } : {}) });
  return [{ ...first, next: [...first.next, 'b'] }, { ...again(first, EAST, '-b'), next: [first.id, 'c'] },
    bare('c', X - 40, X, ['b', 'd'], {
      walls: [wall(-20, -1.5), wall(1.5, 20), wall(-1.5, 1.5, 'door-cd')], doors: [{ id: 'door-cd', at: [X, 0, 0], yaw: 90, wide: 3, to: 'd' }], seams: [{ to: 'd', a: [X + 0.2, -2], b: [X + 0.2, 2], y0: 0, y1: 4 }],
      foes: [{ id: 'c-1', kind: 'hookarm', at: [X - 30, 0, 12] }, { id: 'c-2', kind: 'leadback', at: [X - 30, 0, -12] }], items: [{ id: 'c-item', item: 'crumb', at: [X - 20, 0, 5] }], rests: [{ id: 'c-rest', at: [X - 10, 0, -8] }],
    }),
    bare('d', X, X + 40, ['c'], { foes: [{ id: 'd-1', kind: 'tethered', at: [X + 30, 0, 12] }] })];
}
