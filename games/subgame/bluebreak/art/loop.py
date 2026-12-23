"""Makes the grounds endless: the lowest strip of each picture is blended into its top, then width is cut to keep 1:2.
Run once after new ground pictures were drawn:  python3 art/loop.py ground1 ground2 ...   (a finished one is marked and left alone)"""
import pathlib, sys
from PIL import Image
from PIL.PngImagePlugin import PngInfo

HERE = pathlib.Path(__file__).parent.parent / 'assets'
SOFT = 220  # rows that are blended

for name in sys.argv[1:]:
    path = HERE / (name + '.png')
    pic = Image.open(path)
    if pic.info.get('endless'):
        print(name, 'was done before')
        continue
    pic = pic.convert('RGB')
    w, h = pic.size
    out = pic.crop((0, 0, w, h - SOFT))
    # At the very top the picture continues what stands above its last row; further down it is itself again.
    mask = Image.linear_gradient('L').resize((w, SOFT))
    out.paste(Image.composite(pic.crop((0, 0, w, SOFT)), pic.crop((0, h - SOFT, w, h)), mask), (0, 0))
    wide = (h - SOFT) // 2
    out = out.crop(((w - wide) // 2, 0, (w - wide) // 2 + wide, wide * 2)).resize((720, 1440), Image.LANCZOS)
    mark = PngInfo()
    mark.add_text('endless', 'yes')
    out.save(path, pnginfo=mark)
    print(name, out.size)
