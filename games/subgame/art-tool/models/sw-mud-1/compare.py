"""Place the owner's references beside the imported model renders for review."""
from PIL import Image
import sys
for target in sys.argv[1:]:
    a=Image.open('tmp/'+target+'.png')
    a.thumbnail((1140,1990))
    ims=[Image.open(s) for s in ['refs/mud.jpg','refs/mud-2.jpg','art/concept.png','refs/ink-a.jpg','refs/style-ink.jpg','refs/earth.jpg']]
    ims[4]=ims[4].crop((0,0,1275,1060))
    ims[5]=ims[5].crop((0,0,512,210))
    for im in ims: im.thumbnail((306,213))
    b=Image.new('RGB',(a.width+306,max(a.height,sum(im.height for im in ims))),(226,220,208))
    b.paste(a,(0,0))
    y=0
    for im in ims:b.paste(im,(a.width,y));y+=im.height
    b.save('tmp/'+target+'check.jpg',quality=94)
