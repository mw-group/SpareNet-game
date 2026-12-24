// The screens a game can be tried on in the workbench: their size in CSS points and how much of each edge a notch,
// rounded corners or a home bar take (the "safe area"), upright and on its side.
//
// Where the numbers come from: the iPhone sizes and edges are the ones the system reports for these models (as
// measured on the iPhone 17 line: 62 points at the top and 34 at the bottom upright; 62 at each side and 20 at top
// and bottom on its side). Android phones and tablets have no one set of numbers: every maker cuts its own hole and
// the system reports it at run time. Those here are marked `rough`: a careful guess for trying things out, not a
// measurement.

export interface Edges { top: number; right: number; bottom: number; left: number }
export interface Device {
  id: string;
  /** Shown as it is: product names are not translated. Empty for the game's own size, which has a translated name. */
  name: string;
  /** Upright size in points. Null: the game's own size, without any edges. */
  size: { w: number; h: number } | null;
  upright: Edges;
  sideways: Edges;
  /** How the screen is drawn: a phone has rounded corners, a camera island and a home bar. */
  look: 'plain' | 'phone' | 'tablet';
  rough?: boolean;
}

const NONE: Edges = { top: 0, right: 0, bottom: 0, left: 0 };

export const DEVICES: Device[] = [
  { id: 'own', name: '', size: null, upright: NONE, sideways: NONE, look: 'plain' },
  { id: 'iphone', name: 'iPhone 17 / 17 Pro (402×874)', size: { w: 402, h: 874 }, upright: { top: 62, right: 0, bottom: 34, left: 0 }, sideways: { top: 20, right: 62, bottom: 20, left: 62 }, look: 'phone' },
  { id: 'iphone-max', name: 'iPhone 17 Pro Max (440×956)', size: { w: 440, h: 956 }, upright: { top: 62, right: 0, bottom: 34, left: 0 }, sideways: { top: 20, right: 62, bottom: 20, left: 62 }, look: 'phone' },
  { id: 'android', name: 'Android 20:9 (360×800)', size: { w: 360, h: 800 }, upright: { top: 36, right: 0, bottom: 24, left: 0 }, sideways: { top: 0, right: 24, bottom: 0, left: 36 }, look: 'phone', rough: true },
  { id: 'android-long', name: 'Android 21:9 (360×840)', size: { w: 360, h: 840 }, upright: { top: 36, right: 0, bottom: 24, left: 0 }, sideways: { top: 0, right: 24, bottom: 0, left: 36 }, look: 'phone', rough: true },
  { id: 'ipad', name: 'iPad 4:3 (768×1024)', size: { w: 768, h: 1024 }, upright: { top: 24, right: 0, bottom: 20, left: 0 }, sideways: { top: 24, right: 0, bottom: 20, left: 0 }, look: 'tablet', rough: true },
  { id: 'desktop', name: '16:9 (1920×1080)', size: { w: 1080, h: 1920 }, upright: NONE, sideways: NONE, look: 'plain' },
  { id: 'deck', name: 'Steam Deck 16:10 (1280×800)', size: { w: 800, h: 1280 }, upright: NONE, sideways: NONE, look: 'plain' },
];

/** The screen a device shows when held the way asked for: its size and edges, in points. */
export function screenOf(device: Device, sideways: boolean): { w: number; h: number; edges: Edges } | null {
  if (!device.size) return null;
  return sideways ? { w: device.size.h, h: device.size.w, edges: device.sideways } : { w: device.size.w, h: device.size.h, edges: device.upright };
}
