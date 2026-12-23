import sys
from PIL import Image,ImageFont,ImageDraw,ImageFilter
from layout import *
review=int(sys.argv[1])
W,H,rows=layout(sys.argv[2:],review)
if review==2:
 import viewing
 W,H,rows=viewing.panels()
raw=Image.open('tmp/raw.png').convert('RGBA')
paper=Image.new('RGB',(W,H),'#fcf3e3');line=ImageDraw.Draw(paper)
def label(x,y,t,size,col='#624334',anchor='mm'):
 line.text((x,y),t,font=ImageFont.load_default(size),anchor=anchor,fill=col)
if not review:
 label(25,26,'VALLEY    /    Stone, timber & briar',23,anchor='lm')
 label(W-25,26,'UNLIT     /     512 px',17,anchor='rm')
for name,x,y,w,h,views in rows:
 line.line((x,y,x+w-1,y),fill='#ddc9ab',width=1)
 if x:line.line((x,y+15,x,y+h-15),fill='#e8d7bc')
 label(x+w/2,y+h-20,name,18 if not review else 15)
import json
contact=Image.new('L',(W,H))
draw=ImageDraw.Draw(contact)
for a,b in json.load(open('tmp/contacts.json')):
 draw.line([tuple(a),tuple(b)],fill=154,width=4)
for width in [8,3]:
 paper.paste((120,74,45),(0,0,W,H),contact.filter(ImageFilter.GaussianBlur(width)))
paper.paste(raw,(0,0),raw)
paper.save('tmp/distance.png' if review==2 else ('tmp/review.png' if review else 'out/sheet.png'))
