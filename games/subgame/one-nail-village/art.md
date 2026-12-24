# 《一颗钉子上的村》的画

- 现在的画全部由程序在打开时画出来：`brush.ts` 是黏土笔（有厚度、有指印、左上来光），`art.ts` 里每样东西一个名字、一个函数。
- 换成图片：把同名的 png 放进 `assets/img/`，运行 `node pictures.mjs`，再编译。有图片的用图片，没有的照旧用程序画。`plate-…` 按九宫格裁开拉伸，四角各 48 像素。
- 房子最上面正中要有一个圈（挂在钩子上），底下一块木板；人（`p-…`）另外叠在门口。横梁的五个钩子间隔 104，图片里要对准。
- 磨风车的叶子 `sails` 单独一张，会转。
- 素材清单：`art-tool/manifests/one-nail-village.json`，声音说明：`art-tool/sound/briefs/one-nail-village.json`。
- 颜色：砖红 #dd5a45，金 #f2b544，青 #2f8f8b，梅紫 #6a4a72，奶白 #fff4e0，木 #b97a4c，石 #a99aa6，字 #3b2b3a。
