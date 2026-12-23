// Bramblepost, the solids of the drowned coast: worked out beside the models, blender/region3.md. things.ts takes them in.

type Shape = [kind: 'box' | 'round' | 'roof', u: number, v: number, a: number, b: number, y0: number, y1: number, ridge?: number];
const posts = (xs: number[], zs: number[], r: number, y0: number, y1: number): Shape[] => xs.flatMap((x) => zs.map((z): Shape => ['round', x, z, r, 0, y0, y1]));

export const COAST: Record<string, Shape[]> = {
  // Deck at 3 m, 2 m free before the door; the ladder is a hold at the front.
  'm3-house-a': [['box', 0, 0, 3.6, 3.4, 2.8, 3], ['box', 0, 0, 2.74, 2.04, 3, 5.5], ['roof', 0, 0, 3.05, 2.4, 5.4, 5.45, 7.6], ['box', -3, 3.45, 0.4, 0.1, -1, 3], ...posts([-3.3, 0, 3.3], [3, -3], 0.17, -2, 2.9)],
  'm3-house-b': [['box', 0, 0, 4.5, 3.5, 2.8, 3], ['box', 0, 0, 3.64, 2.14, 3, 5.4], ['roof', 0, 0, 3.95, 2.5, 5.3, 5.35, 7.5], ['box', -3.9, 3.55, 0.4, 0.1, -1, 3], ...posts([-4.2, 0, 4.2], [3.1, -3.1], 0.17, -2, 2.9)],
  // The tower leans. Real walls draw in and out a little; here every storey is one straight wall as wide as its ledge, so that
  // hands find hold all the way: a ledge at 5.45 m, the open bell room at 11.65 m, a flat top of 4.4 x 4.4 m.
  'm3-seamark': [['box', -0.37, 0, 3.8, 3.8, -3, 5.45], ['box', -1.05, 0, 2.9, 2.9, 5.4, 11.65],
    ['box', 0.22, 1.6, 0.32, 0.3, 11.6, 14.8], ['box', 0.22, -1.6, 0.32, 0.3, 11.6, 14.8], ['box', -2.98, 1.6, 0.32, 0.3, 11.6, 14.8], ['box', -2.98, -1.6, 0.32, 0.3, 11.6, 14.8], ['box', -1.57, 0, 2.2, 2.2, 14.75, 15.15]],
  'm3-jetty': [['box', 0, 0, 1.1, 4, 2.04, 2.2], ...posts([1, -1], [-3, 0, 3], 0.15, -2, 2.6)],
  'm3-rowboat': [['box', 0, 0, 0.75, 1.9, -0.2, 0.7]], 'm3-wreck': [['box', -2.4, -0.4, 0.7, 3.8, -0.5, 2.2], ['box', 0.2, 0, 0.3, 4.6, -0.5, 0.1]], 'm3-net': [['box', 0, 0, 1.9, 0.12, -0.5, 2.25]],
  'm3-wall-long': [['box', 0, 0, 3.04, 0.54, -1, 3.2]], 'm3-wall-low': [['box', 0, 0, 2.54, 0.54, -1, 1.3]], 'm3-wall-end': [['box', 0, 0, 1.64, 0.54, -1, 4.4]],
  // The way through is 2.6 m wide and 3.8 m high.
  'm3-gate': [['box', 2.3, 0, 1.02, 0.7, -1, 3.8], ['box', -2.3, 0, 1.02, 0.7, -1, 3.8], ['box', 0, 0, 3.4, 0.7, 3.8, 4.9], ['box', 0, 0, 1.7, 0.65, 4.85, 5.85]],
  // 5 x 5 m inside; the door is at the front, 2.7 m wide and 2.8 m high, its shutter is a solid of its own (coast.ts).
  'm3-room': [['box', 0, 0, 3, 3, -1.2, 0.06], ['box', 0, -2.75, 3, 0.25, 0, 3.4], ['box', 2.75, 0, 0.25, 3, 0, 3.4], ['box', -2.75, 0, 0.25, 3, 0, 3.4], ['box', 2.18, 2.75, 0.82, 0.25, 0, 3.4], ['box', -2.18, 2.75, 0.82, 0.25, 0, 3.4], ['box', 0, 0, 3.2, 3.2, 2.85, 3.75]],
  'm3-wheel': [['box', 0, 0, 0.3, 0.25, -0.2, 1.5]], 'm3-stake': [['round', 0, 0, 0.12, 0, -0.5, 3]],
  'm3-tidepost': [['box', 0, 0, 0.35, 0.35, -0.6, 0.2], ['round', 0, 0, 0.18, 0, 0.2, 3.3]], 'm3-buoy': [['round', 0, 0, 0.6, 0, -0.6, 0.3]], 'm3-trap': [['box', 0, 0, 0.45, 0.65, -0.2, 0.62]],
  // The upper layers of the real stacks reach out over the lower ones; here every layer is as wide as the widest, so that hands find hold.
  'm3-stack-a': [['round', 0, 0, 1.6, 0, -1.2, 2], ['round', 0.04, 0.12, 1.4, 0, 2, 3.2]],
  'm3-stack-b': [['round', 0, 0, 2.8, 0, -1.2, 2.6], ['round', 0.1, 0.1, 2.35, 0, 2.6, 6.4]],
  'm3-stack-c': [['round', 0, 0, 1.03, 0, -1.2, 1.3]],
  'm3-snail': [['round', 0, 0, 0.7, 0, -0.2, 1]], 'm3-drift': [['box', 0, 0, 1.6, 0.22, -0.2, 0.38]], 'm3-pine': [['round', -0.1, 0, 0.3, 0, -0.4, 4]],
};
