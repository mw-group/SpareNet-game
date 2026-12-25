// Check content: six trick shots; two beyond those won are open, in any order.
export default Array.from({ length: 6 }, (_, i) => ({ shot: 'SHOT-KEPT-ON-THE-PLATFORM-' + i }));
export const batch = 1;
export const ahead = 2;
