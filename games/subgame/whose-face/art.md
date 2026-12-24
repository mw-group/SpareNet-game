# 《今天戴谁的脸》的画

- 现在的画全部由程序在打开时画出来：`brush.ts` 是笔，`art.ts` 里每样东西一个名字、一个函数。粗黑线、平涂、一层暗面，没有渐变和纹理。
- 换成图片：把同名的 png 放进 `assets/img/`，运行 `node pictures.mjs`，再编译。有图片的用图片，没有的照旧用程序画。`plate-…` 按九宫格裁开拉伸，四角各 48 像素。
- 孩子和没有脸的人只画身子，脸（`face-…`）另外叠上去。
- 素材清单：`art-tool/manifests/whose-face.json`，声音说明：`art-tool/sound/briefs/whose-face.json`。
- 颜色：线 #2b2230，牛 #d8452f，鸦 #3b3a63，猴 #efae2b，獭 #2f9c93，纸 #fff3dc，木 #a8683c。
