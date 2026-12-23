// Eight cats that look more or less like something else. Whoever plays is one of them.

import type { Words } from './words';

export type CatId = 'loaf' | 'pear' | 'teapot' | 'cactus' | 'cloud' | 'sock' | 'potato' | 'pumpkin';
export const CATS: { id: CatId; name: Words; color: string }[] = [
  { id: 'loaf', name: { en: 'Toast', ja: 'トースト', zh: '吐司' }, color: '#d99a4e' },
  { id: 'pear', name: { en: 'Pear', ja: 'ようなし', zh: '梨子' }, color: '#8fb83e' },
  { id: 'teapot', name: { en: 'Teapot', ja: 'ポット', zh: '茶壶' }, color: '#4f86c6' },
  { id: 'cactus', name: { en: 'Cactus', ja: 'サボテン', zh: '仙人掌' }, color: '#3f9a6c' },
  { id: 'cloud', name: { en: 'Cloud', ja: 'くも', zh: '云朵' }, color: '#7fa3c4' },
  { id: 'sock', name: { en: 'Sock', ja: 'くつした', zh: '袜子' }, color: '#d9534f' },
  { id: 'potato', name: { en: 'Potato', ja: 'おいも', zh: '土豆' }, color: '#b58450' },
  { id: 'pumpkin', name: { en: 'Pumpkin', ja: 'かぼちゃ', zh: '南瓜' }, color: '#ec8a30' },
];
