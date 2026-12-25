// Hyakki, the powers that can be chosen at a new level. The platform keeps them (docs/内容迁移说明.md); they are not in the game's files.
import type { Upgrades } from '../kit';

const charms: Upgrades = {
  ofuda: { seal: '符', color: '#d8433b', max: 5, name: { ja: '重ね符', zh: '叠符', en: 'More Talismans' }, desc: { ja: '一度に飛ぶお札が1枚ふえる', zh: '每次多飞出一张符', en: 'Throw one more at a time' } },
  haste: { seal: '速', color: '#3f8fd8', max: 5, name: { ja: '早書き', zh: '疾书', en: 'Swift Brush' }, desc: { ja: 'お札を投げる間隔が短くなる', zh: '出符间隔变短', en: 'Throw talismans faster' } },
  power: { seal: '力', color: '#c96a2b', max: 5, name: { ja: '濃い墨', zh: '浓墨', en: 'Dark Ink' }, desc: { ja: 'すべての攻撃が強くなる', zh: '所有攻击变强', en: 'All attacks hit harder' } },
  pierce: { seal: '貫', color: '#7a55c7', max: 3, name: { ja: '貫き符', zh: '贯穿符', en: 'Piercing' }, desc: { ja: 'お札が妖怪を1体多く貫く', zh: '符咒多贯穿一只妖怪', en: 'Pass through one more yokai' } },
  barrier: { seal: '界', color: '#2f9e94', max: 5, name: { ja: '結界', zh: '结界', en: 'Barrier' }, desc: { ja: 'まわりの妖怪を焼き、遅くする', zh: '灼烧并减慢身边的妖怪', en: 'Burns and slows those near you' } },
  shiki: { seal: '式', color: '#b34a86', max: 5, name: { ja: '式神', zh: '式神', en: 'Paper Spirits' }, desc: { ja: '紙の式神がまわりを守る', zh: '纸式神环绕护身', en: 'Spirits circle and strike' } },
  thunder: { seal: '雷', color: '#b8932a', max: 5, name: { ja: '雷符', zh: '雷符', en: 'Thunder' }, desc: { ja: '妖怪の上に雷が落ちる', zh: '天雷劈向妖怪', en: 'Lightning strikes yokai' } },
  bell: { seal: '鈴', color: '#5a8f3c', max: 3, name: { ja: '魂寄せの鈴', zh: '引魂铃', en: 'Soul Bell' }, desc: { ja: '遠くの魂を引きよせる', zh: '从更远处吸引魂魄', en: 'Draw souls from farther away' } },
  sandal: { seal: '足', color: '#4d6fb5', max: 3, name: { ja: '韋駄天の草履', zh: '疾行草鞋', en: 'Swift Sandals' }, desc: { ja: '足が速くなる', zh: '移动变快', en: 'Move faster' } },
  sake: { seal: '酒', color: '#a8573f', max: 4, name: { ja: 'お神酒', zh: '神酒', en: 'Sacred Sake' }, desc: { ja: '最大体力がふえ、少し回復', zh: '体力上限提高并恢复一些', en: 'More max health, heals a little' } },
  peach: { seal: '桃', color: '#d67a94', max: 99, name: { ja: '魔除けの桃', zh: '辟邪桃', en: 'Charm Peach' }, desc: { ja: '体力を半分回復する', zh: '恢复一半体力', en: 'Restore half your health' } },
};
export default charms;
