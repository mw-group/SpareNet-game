// Bramblepost, the solids of the last land: worked out beside the models, blender/region5.md. things.ts takes them in.

type Shape = [kind: 'box' | 'round' | 'roof' | 'ridge', u: number, v: number, a: number, b: number, y0: number, y1: number, ridge?: number];

export const HEART: Record<string, Shape[]> = {
  // The gate is 4 m wide and 7.4 m high. Ledges: the wings at 6.9 m, the cornice at 7.95 m and at 11.6 m, a flat top of 4 x 4.6 m at 13.3 m.
  'm5-front': [...[1, -1].flatMap((s): Shape[] => [['box', 6 * s, 0, 2.74, 2.05, -1, 6.4], ['box', 6.1 * s, 0, 3.1, 2.4, 6.3, 6.88], ['box', 2.75 * s, 0, 0.79, 2.34, -1, 7.4]]), ['box', 0, 0, 3.8, 2.6, 7.35, 7.95], ['box', 0, 0, 3.24, 2.14, 7.9, 11.3], ['box', 0, 0, 3.7, 2.6, 11.2, 11.6],
    ['box', 0, 0, 3.05, 2.2, 11.6, 12.1], ['box', 0, 0, 2.5, 2.2, 12.1, 12.6], ['box', 0, 0, 2, 2.3, 12.6, 13.32], ['box', 0, -0.05, 1.98, 2.25, -0.7, 0.48], ['box', 0, 2.6, 2.2, 0.4, -0.3, 0.48], ['box', 0, 3.1, 2.6, 0.4, -0.3, 0.18]],
  'm5-wall-long': [['box', 0, 0, 3.05, 0.6, -1, 3.41]], 'm5-wall-low': [['box', 0, 0, 2.55, 0.6, -1, 1.51]], 'm5-wall-end': [['box', 0, 0, 1.65, 0.6, -1, 4.61]],
  // A ledge at 3.4 m, 0.3 m deep on both sides of the upper wall.
  'm5-wall-high': [['box', 0, 0, 3.05, 0.7, -1, 3.41], ['box', 0, 0, 3.04, 0.44, 3.4, 6.8], ['box', 0, 0, 3.05, 0.65, 6.8, 7.1]],
  'm5-pillar': [['round', 0, 0, 0.75, 0, -1, 0.3], ['round', 0, 0, 0.5, 0, 0.3, 3.8], ['round', 0, 0, 0.75, 0, 3.8, 4.4]],
  // 3 m wide, 4.2 m high.
  'm5-arch': [['box', 2.25, 0, 0.79, 0.76, -1, 4.2], ['box', -2.25, 0, 0.79, 0.76, -1, 4.2], ['box', 0, 0, 3.05, 0.76, 4.2, 4.8], ['box', 0, 0, 3.2, 0.9, 4.8, 5.1]],
  'm5-floor': [['box', 0, 0, 3, 3, -0.45, 0]],
  // Boards at 3.4 m; its back (z 0) goes against a wall, the rail is towards +z.
  'm5-gallery': [['box', 0, 1.1, 3, 1.1, 3.2, 3.4], ['box', 0, 2.12, 3, 0.1, 3.4, 4.39]],
  // Goes up towards -z: foot at z 2, top step 3.4 m at z -1.8.
  'm5-stairs': [...Array.from({ length: 10 }, (_, i): Shape => ['box', 0, 1.8 - 0.4 * i, 1.5, 0.21, -0.9, 0.34 + 0.34 * i]), ['box', 1.62, 0, 0.12, 2.1, -0.6, 0.5], ['box', -1.62, 0, 0.12, 2.1, -0.6, 0.5]],
  'm5-shelf': [['box', 0, 0, 2.1, 0.52, 0, 4.29]], 'm5-shelf-low': [['box', 0, 0, 1.6, 0.52, 0, 1.89]],
  'm5-desk': [['box', 0, 0, 1.5, 0.65, 0, 0.99], ['box', -0.1, 1, 0.3, 0.27, 0, 0.52]],
  'm5-chute': [['round', 0, 0, 0.48, 0, 2, 5.4], ['round', 0, 0, 0.85, 0, 5.6, 6.25], ['round', -0.18, 0.8, 0.5, 0, 0.85, 2.1]],
  'm5-trolley': [['box', 0, 0, 0.5, 0.78, 0, 0.97]],
  // To walk over.
  'm5-heap-a': [['round', 0, 0, 1.05, 0, -0.2, 0.1], ['round', 0, 0, 0.75, 0, -0.2, 0.3], ['round', 0, 0, 0.45, 0, -0.2, 0.45]],
  'm5-heap-b': [['round', 0, 0, 2.1, 0, -0.2, 0.3], ['round', 0, 0, 1.6, 0, -0.2, 0.65], ['round', 0, 0, 1.15, 0, -0.2, 0.95], ['round', 0, 0, 0.6, 0, -0.2, 1.2]],
  'm5-tree': [['round', 0, 0, 0.26, 0, -0.4, 3.4]],
  // Slick, all three: only the thick vines count. root-a leaves a way 7 m wide and 5 m high, root-c is one closed wall.
  'm5-root-a': [['round', 4.8, 0.15, 0.93, 0, -1.51, 2.91], ['round', 4.42, 0.25, 0.9, 0, 1.91, 5.69], ['round', 3.13, 0.03, 0.87, 0, 4.72, 6.28], ['round', 2.2, -0.1, 0.87, 0, 5.32, 6.88], ['round', 1.27, -0.23, 0.87, 0, 5.92, 7.48], ['round', 0.4, -0.26, 0.83, 0, 6.37, 7.46],
    ['round', -0.4, -0.19, 0.83, 0, 6.19, 7.28], ['round', -1.2, -0.11, 0.83, 0, 6.02, 7.11], ['round', -2, -0.04, 0.83, 0, 4.96, 6.93], ['round', -3.4, 0.2, 0.8, 0, 3.16, 5.84], ['round', -4.7, 0.3, 0.76, 0, 0.18, 4.02], ['round', -5.1, 0.1, 0.73, 0, -1.4, 1]],
  'm5-root-b': [['round', -0.25, 1.84, 0.59, 0, -1.33, -0.36], ['round', -0.74, 1.53, 0.59, 0, -1.01, -0.04], ['round', -1.24, 1.22, 0.59, 0, -0.69, 0.56], ['round', -1.53, 0.26, 0.54, 0, -0.03, 0.88], ['round', -1.56, -0.27, 0.54, 0, 0.29, 1.48], ['round', -1, -0.98, 0.48, 0, 0.95, 1.8], ['round', -0.62, -1.28, 0.48, 0, 1.27, 2.4]],
  'm5-root-c': [['box', 0, 0, 3.5, 0.6, -1, 4.2]],
  // Only its foot counts, nobody gets higher.
  'm5-oldest': [['round', 0, 0, 7, 0, -2, 14]],
};
