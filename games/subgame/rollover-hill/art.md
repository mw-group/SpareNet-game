# 《会翻身的山》的画

- 两色孔版印刷：荧光粉红和青绿印在暖白纸上，暗处全是网点（`dots`），两色叠出深蓝；每样东西外面留一圈纸白（`cut`）。明黄只给火、灯和选中的东西。
- 山是一个大圆环，看得见的是朝上的四分之一。四面各一张 `side-0` 到 `side-3`，绕着圆心转；圆心和半径在 `WHEEL`。换图时上边那条弧线要对得上。
- 东西脚朝圆心，跟着地面一起歪。人只有五种衣服，每种三张：站、走、干活。
- 底板 `plate-*` 按大小现画，有了图片文件就切九块拉伸。
- 换成图片：把同名的 png 放进 `assets/img/`，运行 `node pictures.mjs`，再编译。`plate-…` 按九宫格裁开拉伸，四角各 48 像素。
- 素材清单：`art-tool/manifests/rollover-hill.json`，声音说明：`art-tool/sound/briefs/rollover-hill.json`。封面是 `art.ts` 里名叫 `cover` 的一张。
