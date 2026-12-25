# 《赊刀娘子》的画

- 旧账簿纸上的墨线。`brush.ts` 是毛笔，`art.ts` 里 `part` 画一块带墨边和淡影的形状，`ink` 画一笔。场上只有八种布条是艳色，颜色在 `CLOTH`，记号在 `sign`。
- 阿铃是全场唯一的深色人物。妖怪各两张：平常和要动手（`-up`）。朝右画，往左走时翻过来。
- 布条的长短是利息，由 `play.ts` 拉伸；最后两秒换成灰的 `cloth-late`。
- 换成图片：把同名的 png 放进 `assets/img/`，运行 `node pictures.mjs`，再编译。`plate-…` 按九宫格裁开拉伸，四角各 48 像素。
- 素材清单：`art-tool/manifests/knives-on-credit.json`，声音说明：`art-tool/sound/briefs/knives-on-credit.json`。封面是 `art.ts` 里名叫 `cover` 的一张。
