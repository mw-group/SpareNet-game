# 《纸上对决》图片清单

现在画面全部由程序用形状画出来，没有图片也能玩。图片做好后放进 `assets/`，再在 `look.ts` 的 `IMAGES` 里加一行（例如 `crane: 'crane.png'`），那一样东西就换成图片，其余的不受影响。

所有图片的显示尺寸都是 100×100（写在 `look.ts` 的 `SIZES` 里），文件做成 3 倍大，即 300×300。画布四边按显示尺寸留 2 像素空白，主体居中，全部透明背景。最小会缩到 48 像素显示，所以细节要少。

## 共同的画风（每条提示词前面都加上这一段）

> One single object, centred: an origami model folded from coloured paper, with crisp folds, flat facets in two or three shades of one colour and a faint paper texture. Soft light from the upper left, clear silhouette, no outline, no text, no logo, no border, no shadow on the ground, transparent background. Friendly mobile game style. Original design, not resembling any existing character or brand.

## 第一批：开局就有的牌和爱心（先做）

| 名字 / 文件 | 提示词 |
| --- | --- |
| `crane` / crane.png | A pale blue paper crane seen from the side, facing left, wings raised, red beak tip. |
| `frog` / frog.png | A green paper frog sitting, seen from the front, two round raised eyes. |
| `plane` / plane.png | A white paper plane with light blue shading, flying to the upper right. |
| `hat` / hat.png | A golden paper samurai helmet with two upright horns and a small red dot in the middle. |
| `crease` / crease.png | A square white sheet of paper with fold lines, one corner turned up, one fold line red. |
| `heart` / heart.png | A plump red paper heart with a small pale highlight. |

## 第二批：敌人

敌人不是折纸，是纸最怕的东西；每条提示词把共同画风的第一句换成 "One single cartoon creature, centred, soft rounded shapes."

| 名字 / 文件 | 提示词 |
| --- | --- |
| `drizzle` / drizzle.png | A small grey-blue rain cloud with a bored face and a few rain drops below it. |
| `candle` / candle.png | A short cream candle with a lively flame and a mischievous face, wax dripping. |
| `ink` / ink.png | A round glass ink bottle with a cork, dark ink inside, two white eyes looking out of the ink. |
| `scissors` / scissors.png | An open pair of scissors standing on its red handles, blades up, two sly eyes at the joint. |
| `wind` / wind.png | A swirl of teal wind with puffed cheeks, blowing. |
| `bookworm` / bookworm.png | A chubby green worm with small feelers crawling over an old open red book, a bite missing from a page. |
| `cat` / cat.png | A grey cat crouching, one paw raised to swat, big curious yellow eyes. |
| `kettle` / kettle.png | A round copper kettle, steam from its spout, angry eyebrows. |
| `shredder` / shredder.png | A dark grey office paper shredder with glowing red eyes, a slot full of steel teeth for a mouth, strips of paper hanging below. |

## 第三批：其余的动物

| 名字 / 文件 | 提示词 |
| --- | --- |
| `dog` / dog.png | The head of a brown paper dog with folded hanging ears, front view. |
| `fish` / fish.png | An orange paper goldfish with a white stripe, facing left. |
| `butterfly` / butterfly.png | A blue paper butterfly, wings open, seen from above. |
| `fox` / fox.png | The head of an orange paper fox, pointed ears, white cheeks, front view. |
| `rabbit` / rabbit.png | The head of a pale pink paper rabbit with long upright ears, front view. |
| `snail` / snail.png | A paper snail with a square brown spiral shell, facing left. |
| `wasp` / wasp.png | A yellow and black striped paper wasp, pale wings, a sharp sting pointing down. |
| `hedgehog` / hedgehog.png | A brown paper hedgehog with sharply folded spines, facing left. |
| `swan` / swan.png | A white paper swan with pale blue shading and an orange beak, facing left. |
| `turtle` / turtle.png | A green paper turtle with a faceted shell, facing left. |
| `penguin` / penguin.png | A dark blue and white paper penguin, orange beak, standing. |
| `owl` / owl.png | A brown paper owl with large round yellow eyes, front view. |
| `peacock` / peacock.png | A paper peacock, blue body, green fan tail with golden eyes spread wide, front view. |
| `whale` / whale.png | A deep blue paper whale with a pale belly, tail raised, facing left. |
| `dragon` / dragon.png | A red paper dragon with raised folded wings and a golden horn, facing left. |

## 第四批：其余的手法牌

| 名字 / 文件 | 提示词 |
| --- | --- |
| `tape` / tape.png | A roll of clear yellowish sticky tape, seen at an angle. |
| `glue` / glue.png | A white glue bottle with a blue label and a red cap, one drop of glue beside it. |
| `confetti` / confetti.png | A burst of small square paper confetti in red, yellow, blue and green. |
| `unfold` / unfold.png | A white square sheet lying open, covered with star-shaped fold lines meeting at a red point. |
| `letter` / letter.png | A cream envelope closed with a red wax seal. |
| `press` / press.png | A fingertip pressing down firmly on the fold of a white sheet of paper, two short motion lines. |
| `carbon` / carbon.png | Two identical sheets one behind the other, a dark blue carbon sheet between them. |
| `parade` / parade.png | Three small folded paper shapes in white, green and orange marching in a row behind a red flag. |
| `spare` / spare.png | A small stack of square sheets in white, yellow and blue. |
| `gold` / gold.png | A square sheet of shining gold paper standing on its corner, two small sparkles. |
| `weight` / weight.png | A heavy round bronze paperweight with a small knob, on a sheet of paper. |
| `soggy` / soggy.png | A limp wet grey-blue scrap of paper with water drops. |

## 封面（给网站用，不进游戏）

| 文件 | 尺寸 | 透明 | 提示词 |
| --- | --- | --- | --- |
| cover.png | 1200×675 | 否 | A wooden desk at night under a warm lamp: a pale blue paper crane, a green paper frog and a red paper dragon stand together on the left, facing a dark office paper shredder with glowing red eyes on the right, scraps of paper in the air, empty space at the top for a title. |

卡片颜色：`#d9483b`（折纸红）和 `#5c3d22`（书桌木）。
