"""Pin the three reference boards next to a render for review."""
from PIL import Image
import sys
p=Image.open(sys.argv[1]).convert("RGB")
p.thumbnail((1600,1520))
if p.height<600:
    wide=Image.new('RGB',(p.width,900),'#dfd9ca')
    wide.paste(p,(0,0))
    wide.paste(p.crop((120,0,810,p.height)).resize((1518,round(p.height*2.2))),(41,300))
    p=wide
ref=[Image.open('refs/'+x+'.jpg') for x in ['pillar','ink-a','sheet']]
board=Image.new('RGB',(p.width+384,p.height),'#dfd9ca')
board.paste(p,(0,0))
for i,r in enumerate(ref[:2]):board.paste(r.resize((384,216)),(p.width,i*216))
r=ref[2]
s=min((p.height-432)/2200,384/580)
r=r.resize((round(580*s),round(2200*s)))
board.paste(r,(p.width+192-r.width//2,432))
board.save('tmp/review.png')
