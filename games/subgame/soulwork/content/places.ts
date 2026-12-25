// Names of areas, rest points and foes; boards; and what the eye finds when it stops at something. [English, Japanese, Chinese].
// The first word of an id says what it is: area, rest, foe have a name; board (put up by the gate, polite and unreasonable) and look (only what is seen) have a text.
type Words = [en: string, ja: string, zh: string];

const places: Record<string, { name?: Words; text?: Words }> = {
  title: { name: ['Lighter Than the Dead', '死者より軽く', '比死者更轻'] },
  city: { name: ['Counterpoise', '吊り都', '悬衡城'] },
  lamp: { name: ['Scale Lamp', '秤灯', '秤灯'] },

  'area-gate': { name: ['The Weighing Gate', '量り関', '验重口'] },
  'area-street': { name: ['Morning Scale Street', '朝秤通り', '早秤街'] },
  'area-pillar': { name: ['The Pillar', '秤柱', '秤柱'] },
  'area-field': { name: ['The Dropfields', '落とし野', '坠物原'] },
  'area-foundry': { name: ['The Cold Foundry', '冷たい鋳場', '冷铸坊'] },
  'area-low': { name: ['The Low Pan', '下の皿', '低盘'] },
  'area-chain': { name: ['The Chain', '吊り鎖', '吊链'] },
  'area-high': { name: ['The High Pan', '上の皿', '高盘'] },
  'area-beam': { name: ['The Beam', '大竿', '大梁'] },
  'area-mud': { name: ['The Mud Bed', '泥の床', '泥床'] },

  'rest-pit': { name: ['The Pit', '捨て穴', '弃物坑'] },
  'rest-hall': { name: ['The Weighing Hall', '量りの間', '称重厅'] },

  'foe-tethered': { name: ['The Tethered', '石結い', '拴脚的'] },
  'foe-bearer': { name: ['The Bearer', '鉛負い', '背铅的'] },
  'foe-hookhand': { name: ['The Hookhand', '鉤腕', '钩秤的'] },
  'foe-swallower': { name: ['The Swallower of Weights', '分銅呑み', '吞砝码的'] },

  // ───────── Boards ─────────
  'board-pit': { text: ['Make certain it weighs nothing before you throw it in.', '投げ入れる前に、零であることを確かめること', '倒掉以前，请确认已经是零。'] },
  'board-ramp': { text: ['Weighing Gate ahead. Decide beforehand what you can do without.', 'この先、量り関。手放すものを決めておくこと', '前方验重口。请先想好，不要什么。'] },
  'board-hall': { text: ['Stand still. Do not look back.', '動かないこと。ふり返らないこと', '站稳。不要回头。'] },
  'board-scale': { text: [
    'Out of use. No one is heavy enough.\nScratched below: "It still goes down."',
    '使用中止。重さの足りる者なし\n下に引っかき傷で。「まだ下りる」',
    '停用。没有人够重。\n下面有人刻了一行：“它还会下去。”',
  ] },
  'board-bearers': { text: ['Bearers wanted. Today, and tomorrow as well.', '鉛負い募集。本日も、明日も', '招人代背。今天招，明天也招。'] },
  'board-bridge': { text: ['Holds the light only. Set down what you carry.', '軽い者だけ渡れる。荷は置いてゆくこと', '此桥只托得住轻的人。身上的，先放下。'] },
  'board-lift': { text: ['Goes down for the heavy. The light need not wait.', '重い者のみ下りる。軽い者は待つに及ばず', '够重才往下走。轻的不必等。'] },
  'board-cliff': { text: ['Strong wind. Tie down your family.', '強風。ご家族は、しっかりつなぐこと', '风大。请拴好家人。'] },
  'board-leaving': { text: [
    'No weighing for those who leave.\nThe paint is as good as new.',
    '出る者は、量らない\n塗りは、新品のままだ。',
    '出城的人不必过秤。\n牌子上的漆还是新的。',
  ] },

  // ───────── Looked at ─────────
  'look-bowl': { text: ['A bowl. Washed, and turned upside down to dry.', '椀がひとつ。洗って、伏せてある。', '一只碗。洗过，倒扣着。'] },
  'look-cloth': { text: [
    'A note, on a folded cloth. "I took what was inside. Forgive me. I left the fish. I never cared for fish."',
    '畳んだ布の上に、書き置き。「中身はいただきました。すみません。魚は置いていきます。昔から苦手なので」',
    '叠好的布上压着一张纸：“里面的我拿了，对不住。鱼留下了，我从来不爱吃鱼。”',
  ] },
  'look-blanket': { text: ['A mended blanket. The patches are thick oxhide.', '繕った毛布。つぎは、厚い牛革だ。', '一条补过的毯子。补丁是厚牛皮的。'] },
  'look-steps': { text: [
    'Footholds cut into the wall of the pit. Low down they are close together. Higher up they are further apart.',
    '穴の壁に刻んだ足がかり。下のほうは間が狭く、上へ行くほど広くなる。',
    '坑壁上凿出来的脚窝。底下的挨得很近，越往上，隔得越开。',
  ] },
  'look-pan': { text: [
    'The smallest pan in the hall. A cloth is folded in the bottom of it.\nThere is dust on everything here. There is none on the cloth.',
    '広間でいちばん小さい皿。底に、畳んだ布が敷いてある。\nどこもかしこも埃だらけだ。布の上にだけ、ない。',
    '厅里最小的一只秤盘，盘底垫着一块叠好的布。\n这里到处是灰。布上没有。',
  ] },
  'look-stool': { text: [
    "The doorkeeper's stool.\nTwo hollows are worn into the stone where his feet were.",
    '門番の腰掛け。\n足もとの石が、二つ、すり減ってくぼんでいる。',
    '看门人的凳子。\n脚下的石头，磨出了两个窝。',
  ] },
  'look-crates': { text: ['Every label is in a different hand. Every crate is the same size.', '札の字は、どれも違う。箱の大きさは、どれも同じだ。', '签条上的字各不相同。箱子全都一样大。'] },
  'look-receipts': { text: ['Receipts, ankle deep.', '預かり証が、くるぶしまで積もっている。', '收条，积到脚踝那么深。'] },
  'look-view': { text: ['Up there, the underside of a city. Down there, its lights.', '上に、都の底。下に、都の灯。', '抬头，是一座城的底。低头，是一座城的灯。'] },
};
export default places;
