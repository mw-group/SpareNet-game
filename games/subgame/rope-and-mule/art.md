# 《一根绳一头骡》的画

- 高山的分层套色画：几块平涂颜色，不勾边，每样东西暗的一面压一层深色，亮的一面有一点颗粒；越远越淡越蓝。大红只给绳子。
- 四片山各一套颜色在 `LAND`：天、远山、中山、近山、地面、地面暗部。山脊由 `ridges` 随机画，种子固定。
- 绳子不是一张图，是 `rail`（绷直）和 `rail-dull`（松）一节一节拼出来的，松的时候往下坠。缠在石兽身上的是 `coil`。
- 深沟按宽度当场画，名字是 `gorge-宽度`。
- 石兽、大家伙每样两张：平常和要动手（名字加 `-up`）。
- 换成图片：把同名的 png 放进 `assets/img/`，运行 `node pictures.mjs`，再编译。`plate-…` 按九宫格裁开拉伸，四角各 48 像素。
- 素材清单：`art-tool/manifests/rope-and-mule.json`，声音说明：`art-tool/sound/briefs/rope-and-mule.json`。封面是 `art.ts` 里名叫 `cover` 的一张。
