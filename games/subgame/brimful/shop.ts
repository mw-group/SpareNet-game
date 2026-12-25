// What the umbrella shop mends, in five kinds, each with its steps.
import type { Kit } from './world';
export const SHOP: { id: keyof Kit; cost: number[] }[] = [{ id: 'ribs', cost: [40, 95, 190, 340, 620] }, { id: 'cloth', cost: [55, 120, 280, 540] }, { id: 'shoes', cost: [70] }, { id: 'flask', cost: [150, 470] }, { id: 'hearts', cost: [230, 400, 700] }];
