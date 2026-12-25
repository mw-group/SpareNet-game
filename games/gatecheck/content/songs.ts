// Check content: three songs in two levels each; a song opens once any level of the one before it is won.
export default Array.from({ length: 6 }, (_, i) => ({ song: Math.floor(i / 2), level: i % 2, notes: 'CHART-KEPT-ON-THE-PLATFORM-' + i }));
export const batch = 2;
export const open = 'groups';
