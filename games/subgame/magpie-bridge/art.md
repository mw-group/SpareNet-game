# 《鹊桥》图片

图片由 Codex 画，清单和提示词在 `../art-tool/manifests/magpie-bridge.json`：

    node games/subgame/art-tool/draw.mjs --game magpie-bridge --all --wait

已经画好的会跳过。画风见 `style.md`。文件都在 `assets/`，显示尺寸写在 `look.ts` 的 `SIZES` 里，文件做成显示尺寸的 2 到 3 倍大。

- `star0` 到 `star3`、`moonstone`、`cloud`：星石、月亮石和乌云。四种星石靠颜色、轮廓和中间的记号三样区分，最小会缩到 22 像素，细节要少。
- `halo`：星石后面的光圈，由 `node make-halo.mjs` 算出来，不用 Codex 画。
- `weaver`、`herder`、`magpie`、`magpie2`：织女、牛郎和喜鹊的两个翅膀动作。
- `bg-sky`、`bg-title`、`river`、`bank`、`island`：天空、银河、河岸和两个人站的云岛。
- `bar`、`pad`、`icon-*`、`moon`、`newmoon`、`star`、`nostar`、`medal`：上方横条、操作键和记号。
- `panel`、`banner`、`chip`、`btn-*`：面板和按钮，四角不变，中间拉宽。
- `cover`：网站上的封面，在游戏文件夹里，不进游戏。

`bank` 太细长，Codex 画不出要的比例。`assets/bank.png` 是从一张画得更宽的图里裁出靠水的一边。用 `--refit` 或 `--all` 之后要从 git 里恢复它。

## 声音

声音由 Codex 按 `../art-tool/sound/briefs/magpie-bridge.json` 里写的需求设计，全部由 `sound/make.py` 算出来，没有素材。改需求或要求改进：`../art-tool/sound/README.md`。播放用 `sounds.ts` 的 `hear()`，常响的音效有几个变化，自动换着放。
