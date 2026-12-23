# 《蜡烛镇的最后一夜》图片

图片由 Codex 画，清单和提示词在 `../art-tool/manifests/tallow-hollow.json`：

    node games/subgame/art-tool/draw.mjs --game tallow-hollow --all --wait

- `t-*` 地面和天花板、`w-*` 墙：256×256，四边能接上，平铺。
- `window-*`、`poster-candle`：场景里的整张画，做成立牌。
- `flame`：每一朵火苗。
- `ada`、`icon-heart`、`icon-key`、`btn-*`、`panel`、`paper`、`bar`、`bg-title`：平面画面。
- `cover`：网站上的封面。

`glow.png`（火苗周围的光）和 `vignette.png`（受伤时的红边）由 `node make-glow.mjs` 算出来。声音由 `node make-sounds.mjs` 算出来：曲子和音效都是 Codex 写的程序（`sound/base.py`、`sound/make.py`，不用录音素材），五首曲子用同一段旋律；什么时候响、多大声写在 `sounds.ts`。僵尸、枪、门、家具和地上的东西是 Blender 做的 3D 模型（`assets/*.glb`），由 `blender/` 里的脚本生成：`dead.py` 僵尸和动作，`friend.py` 两个人玩时的同伴，`guns.py` 枪和手，`icons.py` 右上角三把枪的小图标，`props.py` 其余。
