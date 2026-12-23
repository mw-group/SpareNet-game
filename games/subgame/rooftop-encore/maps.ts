// Written by sound/maps.mjs from the composer's own maps: run it again instead of changing this file.
import type { SongMap } from './songs';

export const MAPS: Record<string, SongMap> = {
  skyline: {
    bpm: 120, bars: 40, seconds: 80, last: 39,
    sections: [
      { bar: 0, bars: 4, name: 'Roof access', energy: 2, feel: 'cool' },
      { bar: 4, bars: 8, name: 'Night walk', energy: 3, feel: 'cool' },
      { bar: 12, bars: 4, name: 'Switches', energy: 4, feel: 'tight' },
      { bar: 16, bars: 8, name: 'Over the edge', energy: 5, feel: 'wide' },
      { bar: 24, bars: 4, name: 'Suspended', energy: 1, feel: 'small' },
      { bar: 28, bars: 4, name: 'Windows rising', energy: 3, feel: 'cool' },
      { bar: 32, bars: 7, name: 'All the roofs', energy: 5, feel: 'wide' },
      { bar: 39, bars: 1, name: 'Afterimage', energy: 1, feel: 'cool' },
    ],
  },
};
