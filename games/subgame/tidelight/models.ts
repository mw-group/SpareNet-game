// The 3D models of the game. Whatever has a shape of its own was made in Blender (blender/kid.py, blender/props.py)
// and lies in assets/*.glb; water, light, shadows and other see-through things are built here from simple parts.
// One unit is about one metre. x right, y up, z forward: the runner is mostly seen from behind.
import type { Part, Stage3D } from '../../../engine/api/stage3d';

export const LANE = 2.2;
export const TILE = 8;
/** Half the length of the hole in a broken stretch of the causeway. */
export const HOLE = 2.3;

type V = [number, number, number];
const box = (size: V, at: V, color: string, more: Partial<Extract<Part, { kind: 'box' }>> = {}): Part => ({ kind: 'box', size, at, color, ...more });
const rod = (radius: number, height: number, at: V, color: string, more: Partial<Extract<Part, { kind: 'cylinder' }>> = {}): Part => ({ kind: 'cylinder', radius, height, at, color, ...more });
const ball = (radius: number, at: V, color: string, more: Partial<Extract<Part, { kind: 'sphere' }>> = {}): Part => ({ kind: 'sphere', radius, at, color, ...more });

/** The files from Blender, by the names the stage uses. */
export const MODELS: Record<string, string> = Object.fromEntries([
  'kid', 'road0', 'road1', 'road2', 'roadHole', 'post', 'log', 'logWide', 'net', 'netWide', 'rock', 'boat0', 'boat1', 'crab',
  'light', 'shell', 'kite', 'kiteBig', 'lighthouse', 'stack', 'isle', 'hut', 'sail', 'buoy', 'coral', 'tide',
].map((name) => [name, name + '.glb']));

/** A round spot under things, softer towards its rim; the only shadow in the game. */
const shadow = (radius: number): Part[] => [1, 0.86, 0.7].map((k, i): Part => ({ kind: 'cylinder', radius: radius * k, height: 0.01, sides: 20, at: [0, i * 0.006, 0], color: '#2a1f3a26', bright: true }));

/** Makes the models that are not files. */
export function makeModels(s: Stage3D): void {
  // Files of two materials that differ only in their gloss become one piece each; the two posts of a row stand together.
  for (const name of ['road0', 'road1', 'road2', 'log', 'logWide', 'sail']) s.model(name, [{ kind: 'glb', name, bright: true }]);
  s.model('bubble', [{ kind: 'sphere', radius: 0.55, detail: 9, color: '#8fe6ff77' }, { kind: 'sphere', radius: 0.12, at: [-0.2, 0.25, -0.42], color: '#ffffffdd', bright: true }], 'clear');
  s.model('halo', [{ kind: 'cylinder', radius: 0.85, height: 0.02, sides: 16, color: '#ffd98a0c', turn: [90, 0, 0], bright: true }], 'glow');
  s.model('lamp', [ball(1.25, [0, 0, 0], '#fff6c8', { bright: true, detail: 8 })], 'shine');
  s.model('beam', [
    { kind: 'cylinder', radius: 0.5, top: 3.4, height: 34, sides: 10, at: [0, 0, 17], turn: [90, 0, 0], color: '#ffe09014', bright: true },
    { kind: 'cylinder', radius: 0.5, top: 3.4, height: 34, sides: 10, at: [0, 0, -17], turn: [-90, 0, 0], color: '#ffe09014', bright: true },
  ], 'glow');

  // The sea.
  // Haze is worked out at the corners of a part, so the water is a patchwork: one big sheet would be all haze.
  // Light over the shallows beside the road, deeper further out.
  const SEA = ['#37aebc', '#2c9cb4', '#2388a8', '#1c7498', '#186688'];
  const sea: Part[] = [], edges = [-200, -90, -45, -24, -12, 0, 12, 24, 45, 90, 200];
  for (let i = 0; i + 1 < edges.length; i++) for (let z = -10; z < 130; z += 10) sea.push(box([edges[i + 1] - edges[i], 0.2, 10], [(edges[i] + edges[i + 1]) / 2, 0, z + 5], SEA[Math.min(4, Math.abs(i - 4.5) - 0.5)]));
  s.model('sea', sea);
  // Three in a model, some way apart: every model placed is one more thing to draw.
  const spots: [number, number][] = [[0, 0], [5.5, 3.4], [-4.6, 6.1]];
  s.model('glint', spots.flatMap(([x, z]) => [box([1.7, 0.02, 0.16], [x, 0, z], '#c9f6f1aa', { bright: true }), box([1, 0.02, 0.12], [x + 0.7, 0, z + 0.5], '#c9f6f177', { bright: true })]), 'clear');
  s.model('gleam', spots.flatMap(([x, z]) => [box([2.4, 0.02, 0.14], [x, 0, z], '#ffe3a8b0', { bright: true }), box([1.3, 0.02, 0.1], [x - 0.8, 0, z + 0.6], '#ffe3a880', { bright: true })]), 'clear');
  s.model('foam', [box([0.55, 0.06, TILE * 4], [0, 0, 0], '#ffffffb0', { bright: true })], 'clear');
  s.model('shadow', shadow(0.55), 'clear');
  s.model('shadowBig', shadow(1.1), 'clear');

  // The light in the frame on the child's back is on its own, so that it can grow.
  s.model('packLight', [ball(0.2, [0, 0, 0], '#fff2a8', { detail: 7, bright: true })], 'shine');
  s.model('packGlow', [0.55, 0.46, 0.37, 0.28].map((r) => ball(r, [0, 0, 0], '#ffc05007', { detail: 9, bright: true })), 'glow');
  s.model('strings', [rod(0.02, 3.4, [0, 1.7, 0], '#fbf4e6', { sides: 4 })]);
}
