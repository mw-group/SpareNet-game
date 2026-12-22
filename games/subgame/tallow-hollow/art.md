# 《蜡烛镇的最后一夜》图片

图片由 Codex 画，清单和提示词在 `../art-tool/manifests/tallow-hollow.json`：

    node games/subgame/art-tool/draw.mjs --game tallow-hollow --all --wait

- `t-*` 地面和天花板、`w-*` 墙：256×256，四边能接上，平铺。
- `door-*`、`window-*`、`poster-candle`：场景里的整张画，做成立牌。
- `flame`：每一朵火苗。
- `ada`、`icon-*`、`btn-*`、`panel`、`paper`、`bar`、`bg-title`：平面画面。
- `cover`：网站上的封面。

`glow.png`（火苗周围的光）和 `vignette.png`（受伤时的红边）由 `node make-glow.mjs` 算出来。声音由 `node make-sounds.mjs` 算出来。僵尸、枪、家具是 `models.ts` 里用简单形体搭的 3D 模型，没有图片。
