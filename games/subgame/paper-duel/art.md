# 《纸上对决》图片

图片由 Codex 画，清单和提示词在 `../art-tool/manifests/paper-duel.json`：

    node games/subgame/art-tool/draw.mjs --game paper-duel --all --wait

已经画好的会跳过。画风见 `style.md`。文件都在 `assets/`，做成显示尺寸的 3 倍大。

- 牌面和敌人（`crane` 到 `parade`，100×100）：透明背景，主体居中。动物是折纸，敌人是纸最怕的东西，所以画成圆软的卡通样子。最小会缩到 48 像素显示，细节要少。
- `bg-desk`、`bg-shelf`：桌面和敌人身后的夜窗，铺满，不透明。
- `title-sheet`、`slot`、`card-*`、`coin`、`tag-*`、`ruler`、`fold`、`note`、`bubble`：牌和桌上的纸。
- `btn-*`、`panel`、`banner`：按钮和面板，四角不变，中间拉宽。
- `aim-*`、`shield`、`anger`、`dart`：打斗时的标记和纸镖。
- `cover`：网站上的封面，在游戏文件夹里，不进游戏。

每条提示词先写要画的东西，不写气氛，最后写明只画这一样。
`ruler` 的原图带着纸底，`assets/ruler.png` 是从原图里只裁出木尺的部分。用 `--refit` 重做图片后要从 git 里恢复它。

## 声音

声音由 Codex 按 `../art-tool/sound/briefs/paper-duel.json` 里写的需求设计，全部由 `sound/make.py` 算出来，没有素材。改需求或要求改进：`../art-tool/sound/README.md`。播放用 `sounds.ts` 的 `hear()`，常响的音效有几个变化，自动换着放。

## Two people

The match against a friend uses the same pictures and sounds. `duel.ts` holds its rules; after a change of its numbers run
`node games/subgame/paper-duel/check-duel.mjs 4000`: no seat may win clearly more often (now 47 to 50 of 100 for whoever begins).
