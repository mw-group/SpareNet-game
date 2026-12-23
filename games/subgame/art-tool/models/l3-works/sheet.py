from PIL import Image, ImageDraw, ImageFont
import json, math
cells,slots,h=json.load(open('tmp/board.json'))
W=1600
paper=(255,247,231)
ink='#233f50';line='#dccbae';red='#b5492b';teal='#376864';ochre='#c58037'
im=Image.new('RGB',(W*2,h*2),paper)
d=ImageDraw.Draw(im)
def lab(x,y,s,size,color=ink,anchor='lm',space=0,sw=0):
 font=ImageFont.load_default(size=size*2)
 if not space:d.text((x*2,y*2),s,font=font,fill=color,anchor=anchor,stroke_width=sw)
 else:
  for letter in s:
   d.text((x*2,y*2),letter,font=font,fill=color,anchor=anchor,stroke_width=sw)
   x+=font.getlength(letter)/2+space
def rule(x,y,w,height=0,c=line,wt=2):
 d.line((x*2,y*2,(x+w)*2,(y+height)*2),fill=c,width=wt)
def curl(x,y):
 for i in range(3):
  pts=[(2*(x+u),2*(y+i*10+3*math.cos(u*math.pi/16))) for u in range(64)]
  d.line(pts,fill=ochre if i==0 else teal,width=6)
curl(65,59)
lab(158,67,'The Drowned Coast',54,ink,sw=1)
lab(748,74,'VALLEY POST     /     LAND  III',18,red,space=1.2)
lab(1538,74,'UNLIT     /     512 PX PREVIEW',18,teal,'rm')
for i,(name,x,y,w,hh,n) in enumerate(cells):
 if x==60:rule(60,y,1480,wt=3)
 else:rule(x,y+20,0,hh-42)
 lab(x+17,y+36,str(i+1).zfill(2),20,red,sw=1)
 lab(x+68,y+36,'m3-'+name,26,sw=1)
 lab(x+w-22,y+36,str(n)+' tris',18,teal,'rm')
rule(60,h-56,1480,wt=3)
lab(62,h-28,'COASTAL OBJECTS',14,teal,space=2.2)
lab(1536,h-28,'10 MODELS     /     2 DISTANCE MESHES     /     1 SHARED ATLAS',14,teal,'rm')
layer=Image.open('tmp/views.png').convert('RGBA')
assert layer.size==im.size
im.paste(layer,(0,0),layer)
im.resize((W,h),Image.Resampling.LANCZOS).save('out/sheet.png')
