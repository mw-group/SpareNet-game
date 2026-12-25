// The gold balloons of the free flight, each near something worth seeing: metres east, up, north. Kept by the platform.
import type { V3 } from '../flight';

const balloons: V3[] = [
  [1050, 85, -250], [-520, 190, 740], [640, 60, -560], [-900, 40, -300], [60, 160, 880], [3700, 45, 1080], [4300, 60, 600], [3300, 35, 1500], [-3220, 430, 3310], [-2330, 300, 3440], [-2040, 330, 2840], [-2600, 180, 2150],
  [1400, 130, 3700], [1000, 470, 4450], [1840, 400, 4170], [5480, 100, 4120], [5900, 60, 4750], [-4980, 850, -700], [-3700, 90, -2300], [-5900, 160, -300], [1500, 60, -3480], [1230, 200, -3300], [1900, 90, 2100], [-1900, 130, -1300],
];
export default balloons;
/** The sky is free from the beginning, so they come all at once. */
export const open = 'all';
export const batch = 24;
