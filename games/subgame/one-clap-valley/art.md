# 《一声谷》的画

- 现在的画全部由程序在打开时画出来：`brush.ts` 是笔（铅笔线、水彩、纸纹），`art.ts` 里每样东西一个名字、一个函数。
- 换成图片：把同名的 png 放进 `assets/img/`，运行 `node pictures.mjs`，再编译。有图片的用图片，没有的照旧用程序画。按钮和纸片的底是 `plate-…`，按九宫格裁开拉伸，四角各 48 像素。
- 素材清单：`art-tool/manifests/one-clap-valley.json`，声音说明：`art-tool/sound/briefs/one-clap-valley.json`。封面现在也是用这些画拼的，清单里有 `cover` 一项，可以换成生成的图。
- 颜色：纸 #f4ebd8，铅笔 #544840，草 #93ab6a，声音 #8bb5c6，陶 #b7573a，铜 #d6a03a，石 #a39f94。
