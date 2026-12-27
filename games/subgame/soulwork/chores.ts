import type { Body } from './types';

/** What a foe that has seen nobody is shown doing in this frame: which clip, and how many seconds into its round (its clip, or the pause and the small occupation after it). Said by the figure, taken by the ear; whoever is not drawn says nothing. */
export const doing = new WeakMap<Body, { clip: string; t: number }>();
/** The areas whose foes stand as they stood: he plays there already. */
export const FIRST = /^(gate|field|pillar)-/;
