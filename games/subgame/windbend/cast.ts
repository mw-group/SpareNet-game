// The eight riders and their bikes. The models are rider-<id>.glb, made by blender/bikes.py.

import type { BikeId } from './rules';
import type { Words } from './words';

export type RiderId = 'nagi' | 'pepa' | 'haru' | 'olle' | 'goro' | 'marta' | 'kit' | 'suzu';
export interface Cast { id: RiderId; bike: BikeId; name: Words; /** Colour on the map and in the list. */ color: string }

export const CAST: Cast[] = [
  { id: 'nagi', bike: 'swift', name: { en: 'Nagi', ja: 'ナギ', zh: '小凪' }, color: '#1fa7a0' },
  { id: 'haru', bike: 'heron', name: { en: 'Haru', ja: 'ハル', zh: '阿晴' }, color: '#2f6fd0' },
  { id: 'goro', bike: 'boar', name: { en: 'Goro', ja: 'ゴロー', zh: '五郎' }, color: '#c9362f' },
  { id: 'kit', bike: 'marten', name: { en: 'Kit', ja: 'キット', zh: '基特' }, color: '#f58a1f' },
  { id: 'pepa', bike: 'swift', name: { en: 'Pepa', ja: 'ペパ', zh: '佩帕' }, color: '#ff7358' },
  { id: 'olle', bike: 'heron', name: { en: 'Olle', ja: 'オッレ', zh: '奥莱' }, color: '#3d9a55' },
  { id: 'marta', bike: 'boar', name: { en: 'Marta', ja: 'マルタ', zh: '玛尔塔' }, color: '#7550b8' },
  { id: 'suzu', bike: 'marten', name: { en: 'Suzu', ja: 'スズ', zh: '小铃' }, color: '#f27aa8' },
];
