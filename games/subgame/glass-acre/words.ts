// Every word of the game, written for each language on its own. The animals' words are in words-beasts.ts.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 'en' | 'ja' | 'zh';
export type T = Record<Lang, string>;
export const langOf = (ctx: Ctx): Lang => (ctx.platform.lang.startsWith('ja') ? 'ja' : ctx.platform.lang.startsWith('zh') ? 'zh' : 'en');
export const t = (en: string, ja: string, zh: string): T => ({ en, ja, zh });

export const UI = {
  title: t('Glass Acre', 'ガラスのひとうね', '一亩玻璃'), subtitle: t('A small world behind glass', 'ガラスのむこうの、小さな世界', '玻璃后面的小小世界'),
  play: t('Open a box', '箱をひらく', '打开箱子'), book: t('Book of guests', '住人の本', '住客图鉴'),
  shelf: t('Your boxes', '箱の棚', '你的箱子'), fresh: t('New box', '新しい箱', '新箱子'), box: t('Box #', '箱 #', '箱子 #'), living: t('# living here', '住人 #', '# 位住客'),
  how: t('What lies in it?', 'なにを入れておく？', '里面先放什么？'), throwIt: t('Empty this box?', 'この箱を空にしますか？', '清空这个箱子？'), yes: t('Empty it', '空にする', '清空'), no: t('Keep it', 'やめる', '留着'),
  back: t('Back', 'もどる', '返回'), pause: t('A pause', 'ひと休み', '歇一会儿'), go: t('Go on', 'つづける', '继续'), toShelf: t('To the shelf', '棚にもどる', '回到架子'),
  came: t('# has moved in', '#がやってきました', '#搬进来了'), left: t('# has moved out', '#は出ていきました', '#搬走了'), first: t('New in the book', '本に初登場', '图鉴新住客'),
  likes: t('Likes', '好きなもの', '喜欢'), unseen: t('Not met yet', 'まだ会っていない', '还没见过'), met: t('Met: # of @', '出会った住人　#／@', '见过 #／@'), full: t('The box is full of these', 'これ以上は置けません', '箱子里放不下更多了'), spot: t('It needs a free place', '空いている場所に置いてください', '要找一块空地方'),
  photo: t('Save the picture', '写真をのこす', '保存图片'), tools: t('Back to the tools', '道具にもどる', '回到工具'), saved: t('Saved', '保存しました', '已保存'),
} satisfies Record<string, T>;
export const STARTS_T: Record<string, T> = {
  bed: t('Bare earth', '土だけ', '一片土'), meadow: t('Meadow', '野原', '草地'), shore: t('Shore', '浜辺', '沙岸'), hills: t('Hills', '丘', '山坡'), empty: t('Nothing at all', 'からっぽ', '空箱子'),
};
export const TOOLS_T: Record<string, T> = {
  earth: t('Earth', '土', '泥土'), sand: t('Sand', '砂', '沙子'), stone: t('Pebbles', '小石', '石子'), water: t('Water', '水', '水'), rain: t('Rain', '雨', '下雨'), snow: t('Snow', '雪', '下雪'), seed: t('Seeds', '花の種', '花种'), tree: t('Saplings', '苗木', '树苗'), spade: t('Spade', 'シャベル', '铲子'),
  bridge: t('Bridge: draw from bank to bank', '橋：岸から岸へ引く', '小桥：从一岸拉到另一岸'),
  cottage: t('Cottage', 'わらぶきの家', '茅草屋'), stonehut: t('Stone hut', '石の家', '石头屋'), bluehouse: t('Blue house', '青い家', '蓝房子'), mill: t('Windmill', '風車', '风车'), lantern: t('Lantern', '街灯', '路灯'), birdhouse: t('Bird house', '巣箱', '鸟屋'), well: t('Well', '井戸', '水井'), bench: t('Bench', 'ベンチ', '长椅'),
};
export const HOURS: T[] = [t('Morning', '朝', '早晨'), t('Noon', '昼', '中午'), t('Evening', '夕方', '傍晚'), t('Night', '夜', '夜里')];
export const GUIDE: T[] = [
  t('Pour water into the hollow.', 'くぼみに水をそそごう。', '往低洼的地方倒水。'),
  t('Now strew seeds on the earth beside the water.', '水のそばの土に、花の種をまこう。', '在水边的泥土上撒花种。'),
  t('Give them a moment. Somebody will like it here.', '少し待つと、だれかがここを気に入ります。', '等一会儿，会有谁喜欢上这里。'),
];
export const HELP: T[] = [
  t('Choose a tool below, then press and draw inside the box.', '下の道具を選び、箱の中を押したまま動かします。', '先选下面的工具，再在箱子里按住拖动。'),
  t('Seeds become what the ground suits: earth, sand, stones, shade, the edge of the water or its bottom.', '種は、土、砂、石、日かげ、水ぎわ、水の底と、落ちた場所にあった草花になります。', '种子落在泥土、沙地、石头、树荫、水边或水底，会长成不同的植物。'),
  t('Animals move in by themselves when they like the place. The book tells what each of them wants.', '動物は、気に入ると自分からやってきます。好みは「住人の本」に書いてあります。', '动物喜欢这里就会自己搬来。它们喜欢什么，图鉴里都写着。'),
  t('Nothing can go wrong. The arrow takes back what you did.', '失敗はありません。矢印でひとつ前にもどせます。', '不会做错什么。点箭头可以退回上一步。'),
];
export const KEYS: Record<string, T> = {
  keys: t('Mouse: press and draw. Keys: arrows move, Space uses the tool, Q and E change it, Z takes back, B opens the book.', 'マウス：押したまま動かす。キー：矢印で移動、スペースで使う、QとEで道具、Zでもどす、Bで本。', '鼠标：按住拖动。键盘：方向键移动，空格使用，Q、E 换工具，Z 退回，B 看图鉴。'),
  pad: t('Stick moves, A uses the tool, X and RB change it, Y takes back.', 'スティックで移動、Aで使う、XとRBで道具、Yでもどす。', '摇杆移动，A 使用，X 和 RB 换工具，Y 退回。'),
  touch: t('One finger does it all. Touch an animal to see its name.', '指一本で遊べます。動物にさわると名前が出ます。', '一根手指就够了。碰碰动物，能看到它的名字。'),
};
/** The animals: name, what they like, one line about them. Filled with what the platform keeps (content/words.ts). */
export const BEASTS_T: Record<string, [T, T, T]> = {};
