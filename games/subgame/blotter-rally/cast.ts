// The eight drivers and what they drive. The models are kart-<id>.glb, made by blender/karts.py.

import type { KartId } from './rules';
import type { Words } from './words';

export type RiderId = 'stub' | 'gomu' | 'orizu' | 'pim' | 'bolt' | 'moku' | 'wata' | 'nib';
export interface Cast { id: RiderId; kart: KartId; name: Words; ride: Words; /** Colour on the map and in the list. */ color: string }

export const CAST: Cast[] = [
  { id: 'stub', kart: 'even', name: { en: 'Stub', ja: 'チビエンピツ', zh: '铅笔头' }, ride: { en: 'Sharpener', ja: 'えんぴつけずり', zh: '卷笔刀' }, color: '#f2b33d' },
  { id: 'gomu', kart: 'heavy', name: { en: 'Gomu', ja: 'ゴムくま', zh: '橡皮熊' }, ride: { en: 'Matchbox', ja: 'マッチ箱', zh: '火柴盒' }, color: '#4a7fd0' },
  { id: 'orizu', kart: 'light', name: { en: 'Orizu', ja: 'オリヅ', zh: '纸鹤' }, ride: { en: 'Folded car', ja: '折り紙カー', zh: '折纸车' }, color: '#f29ab0' },
  { id: 'pim', kart: 'nimble', name: { en: 'Pim', ja: 'ピム', zh: '图钉仔' }, ride: { en: 'Thread spool', ja: '糸巻き', zh: '线轴' }, color: '#ff6a52' },
  { id: 'bolt', kart: 'heavy', name: { en: 'Bolt', ja: 'ボルト', zh: '螺丝' }, ride: { en: 'Stapler', ja: 'ホッチキス', zh: '订书机' }, color: '#2f9a90' },
  { id: 'moku', kart: 'even', name: { en: 'Moku', ja: 'モク', zh: '木偶阿木' }, ride: { en: 'Tape dispenser', ja: 'テープ台', zh: '胶带座' }, color: '#7a62b4' },
  { id: 'wata', kart: 'light', name: { en: 'Wata', ja: 'ワタ', zh: '棉花羊' }, ride: { en: 'Bottle cap', ja: 'びんのフタ', zh: '瓶盖' }, color: '#d94b6a' },
  { id: 'nib', kart: 'nimble', name: { en: 'Nib', ja: 'ニブ', zh: '墨水企鹅' }, ride: { en: 'Ink bottle', ja: 'インクびん', zh: '墨水瓶' }, color: '#3f55b0' },
];
