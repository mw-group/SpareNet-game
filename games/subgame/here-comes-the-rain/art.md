# 《雨来了》 / 雨がくる / Here Comes the Rain: pictures

The game is complete without pictures: `look.ts` draws everything from circles and rectangles.
To use a picture, put it at `assets/img/<name>.png` and add `<name>` to `READY` in `look.ts`.
Files hold 3 times the display size; the cover is at the top of the game folder.

Style for all: flat, rounded, hand-painted mobile game icon, seen from straight above unless said otherwise,
soft light from the upper left, thick simple shapes, clean edges, no outline, no text, no shadow on the ground.
End of every prompt: "Only this one object, no people, no animals, no scenery, no other objects."

| name | shown at | what |
| --- | --- | --- |
| umbrella | 58×58 | open umbrella from above, red and cream segments, small round tip in the centre (it spins) |
| sponge | 54×54 | yellow kitchen sponge with rounded corners and a few darker holes |
| stove | 54×54 | small square iron stove from above, round opening with orange embers behind a grate |
| fan | 58×58 | round table fan from the front, teal blades, pale rim (it spins) |
| mist | 26×26 | tiny pale round water drop with two dot eyes |
| drop | 32×36 | blue water drop, pointed top, two dot eyes |
| big | 46×50 | large deep blue water drop, grumpy face |
| hail | 34×34 | pale blue ice crystal with blunt corners, two dot eyes |
| mud | 40×36 | brown lumpy mud drop, two dot eyes |
| storm | 70×72 | huge dark violet drop with a small yellow lightning mark, angry yellow eyes |
| wheel | 64×64 | wooden water wheel, eight spokes, brass hub (it spins) |
| house | 76×84 | small cream house from the front, red pointed roof, two lit windows |
| cloud | 92×66 | puffy grey-blue rain cloud with two dot eyes |
| chimney | 50×50 | square brick chimney from above, dark opening |
| skylight | 50×50 | square roof window from above, four warm lit panes |
| plant | 50×50 | terracotta pot from above with a small flowering bush |
| cat | 50×50 | dark grey cat curled up asleep, from above (this one is an animal: leave that part of the ending out) |

Cover, 1280×720 (`cover.png`): a rooftop at dusk in the rain, a big red and cream umbrella, a yellow sponge, a small glowing
stove and a teal fan standing beside a blue-grey gutter; round blue water drops with faces slide along the gutter towards a
small lit house; a wooden water wheel in the middle; calm evening sky at the top for a title. No people, no text, no logo.

## 打磨：整个游戏的样子

- 雨中的屋顶。颜色：瓦红、铜管橙、釉蓝、灯光金。
- 字：标题和大数字用 Potta One（中文标题 Ma Shan Zheng），按钮和说明用霞鹜文楷。文字改了以后运行 `node tools/fonts.mjs games/subgame/here-comes-the-rain`。
- 按钮是上釉的瓦片（红、蓝），成绩板是铜水管围的框，屋顶选择是带铜饰的蓝瓦，下方工具栏是一条檐板，金币和小镇干燥度有图标。四种屋顶的底图是画的，格子线很淡。
- 特效：水滴按自己的颜色溅开，炉子冒热圈和白汽，风扇吹出风线，水车转动时跳出金币，放工具有一圈轻尘，小镇被淋湿时一片水花，得星时有光。房子被淋湿时不再左右抖，只轻轻缩一下。
- 不震动画面，不快速闪烁，每个特效都短。
- 样子写在 `skin.ts`，特效在 `effects.ts`，按钮和面板在 `panel.ts`。

图片（提示词在 `../art-tool/manifests/here-comes-the-rain.json`）：`btn-main`、`btn-side`、`tile`、`panel`、`plaque`、`strip`、`bar`、`star`、`ic-coin`、`ic-house`、`w-gust`、`w-steam`、`roof-red`、`roof-slate`、`roof-moss`、`roof-night`。`w-splash`、`w-foam`、`w-glint`、`w-drop` 与《潮光》相同，是白色特效图，颜色由游戏上。

## 会动的角色和会帮忙的屋顶

- 水滴用脚走（`look.ts` 的 `Walker`）：普通、大滴和暴风雨有两只白鞋（`foot`），步子按真正走过的距离算，所以被海绵拖慢时也慢慢走；水雾飘，冰雹跳，泥水一伸一缩地爬；被吹回或拍回时滚回去。
- 雨伞没水时收起（`umbrella-shut`），水来了打开，接水时向水滴探出去；海绵呼吸并把水珠吸过来；炉火有明暗；风扇吹风时往后仰。
- 屋顶上的猫、烟囱、天窗、花盆点一下会帮忙，规则在 `rules.ts` 的 `HELPERS`，动作在 `helpers.ts`。能不能用从样子就看得出：猫醒着（`cat-sit`、`cat-tail`，跳起来是 `cat-jump`）、烟囱冒烟、天窗亮着（打开是 `skylight-open`）、花盆长满（藤蔓 `vine`）。
- 过关时云飘走，太阳（`sun`）从房子后面升起。
- 位置和种类写在 `levels.ts` 的 `blocked`：`"列,行 种类"`。

## 声音

标题和选关是 `attic`，关卡里是 `roof`。点猫是 `meow`；这一场雨里有暴风雨大水滴时，阵雨声之后响 `thunder`。

声音由 Codex 按 `../art-tool/sound/briefs/here-comes-the-rain.json` 里写的需求设计，全部由 `sound/make.py` 算出来，没有素材。改需求或要求改进：`../art-tool/sound/README.md`。播放用 `sounds.ts` 的 `hear()`，常响的音效有几个变化，自动换着放。
