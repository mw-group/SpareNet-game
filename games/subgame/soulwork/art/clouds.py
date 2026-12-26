"""The painted clouds as ink with transparency, made to repeat sideways:
  python3 soulwork/art/clouds.py <folder with high.png and banks.png> <folder for the results>      (from games/subgame)

What is as light as the paper is clear. `strength` makes up for the haze that lies on the ring they are drawn on. The two ends of a picture
run into each other over a tenth of its width, and the upper and the lower edge fade out, so that nowhere a line is seen.
clouds.png is what the game takes: high above, banks below, in one picture, so that both rings are one draw; clouds-small.png is the same at half the size."""
import os
import sys
import numpy as np
from PIL import Image

INK = (40, 38, 35)
# size, strength, share of the height over which the upper and the lower edge fade out
LAYERS = {'high': ((2048, 256), 6.5, 0.12, 0.12), 'banks': ((2048, 256), 4.8, 0.1, 0.12)}

if __name__ == '__main__':
    src, dst = sys.argv[1:3]
    done = {}
    for name, (size, strength, up, down) in LAYERS.items():
        if not os.path.exists(f'{src}/{name}.png'):
            continue
        im = np.asarray(Image.open(f'{src}/{name}.png').convert('RGB')).astype(np.float32)
        paper = np.percentile(im.reshape(-1, 3), 85, axis=0)
        a = ((1 - (im / paper).mean(2)) / (1 - np.mean(INK) / paper.mean())).clip(0, 1)
        a = (a - 0.012).clip(0, 1)
        h, w = a.shape
        n = w // 10
        t = np.linspace(0, 1, n)[None, :]
        t = t * t * (3 - 2 * t)
        # The last tenth is laid over the first and cut off behind.
        a[:, :n] = a[:, :n] * t + a[:, w - n:] * (1 - t)
        a = a[:, :w - n]
        y = (np.arange(h) + 0.5) / h
        fade = np.ones(h)
        if up:
            fade *= np.clip(y / up, 0, 1)
        if down:
            fade *= np.clip((1 - y) / down, 0, 1)
        a *= (fade * fade * (3 - 2 * fade))[:, None]
        # Resized with its neighbours at both ends, so that the ends still fit.
        k = a.shape[1] // 8
        a = a * strength
        a = np.where(a < 0.6, a, 0.6 + 0.3 * (1 - np.exp(-(a - 0.6) / 0.3)))  # The strongest places run softly against nine tenths.
        wide = Image.fromarray((np.concatenate([a[:, -k:], a, a[:, :k]], 1) * 255).clip(0, 255).astype(np.uint8))
        extra = round(size[0] * k / a.shape[1])
        wide = wide.resize((size[0] + 2 * extra, size[1]), Image.LANCZOS).crop((extra, 0, extra + size[0], size[1]))
        out = Image.new('RGBA', size, INK + (0,))
        out.putalpha(wide)
        done[name] = out
        print(name, size, 'ink mean', round(float(np.asarray(wide).mean()) / 255, 3), 'most', int(np.asarray(wide).max()))
    both = Image.new('RGBA', (2048, 512), INK + (0,))
    both.paste(done['high'], (0, 0))
    both.paste(done['banks'], (0, 256))
    both.save(f'{dst}/clouds.png')
    # Halved with its own ends on both sides, so that they still fit.
    a = np.asarray(both.getchannel('A'))
    wide = Image.fromarray(np.concatenate([a[:, -64:], a, a[:, :64]], 1)).resize((1088, 256), Image.LANCZOS).crop((32, 0, 1056, 256))
    small = Image.new('RGBA', (1024, 256), INK + (0,))
    small.putalpha(wide)
    small.save(f'{dst}/clouds-small.png')
