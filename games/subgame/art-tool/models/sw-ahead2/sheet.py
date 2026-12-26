"""Compose flat Blender renders, preserving the same scale and pose for all value trials."""
from PIL import Image,ImageDraw,ImageFont
import json,io
from asset import read,raw,src,buf,outpath
def decode(g,b):
 return Image.open(io.BytesIO(raw(g,b,g['images'][0]['bufferView']))).convert('RGB')
before,after=decode(src,buf),decode(*read(outpath))
assert before.size==after.size==(1024,1024)
for face in [(28,12,464,191),(162,10,334,254)]:
 assert before.crop(face).tobytes()==after.crop(face).tobytes()
print('Facial painting matches the original JPEG pixel for pixel.')
from pathlib import Path
ink=(35,34,32);slate=(60,57,54);paper=(215,210,200);chalk=(242,239,231)
fog=(181,177,170)
out=Image.new('RGB',(1600,3900),paper)
def block(y,h,color):
 out.paste(color,(0,y,1600,y+h))
def letter(x,y,message,height=13,tracking=2,color=ink,align=0):
 f=ImageFont.load_default(height*4)
 glyphs=[f.getlength(c)+tracking*4 for c in message]
 layer=Image.new('RGBA',(round(sum(glyphs)+16),height*7))
 draw=ImageDraw.Draw(layer)
 px=3
 for step,c in zip(glyphs,message):
  draw.text((px,0),c,font=f,fill=color);px+=step
 layer=layer.crop(layer.getbbox())
 layer=layer.resize((round(layer.width/4),round(layer.height/4)),Image.Resampling.LANCZOS)
 out.paste(layer,(round(x-align*layer.width),round(y-layer.height/2)),layer)
def put(name,x,y,w,h,ground=None,detail=False):
 im=Image.open('tmp/'+name+'.png').convert('RGBA')
 if not detail:
  l,t,r,b=im.getbbox()
  assert min(l,t,im.width-r,im.height-b)>0,(name,im.getbbox(),im.size)
 if ground:out.paste(ground,(x,y,x+w,y+h))
 im=im.resize((w,h),Image.Resampling.LANCZOS)
 out.paste(im,(x,y),im)
def rule(y,left,right):
 block(y,38,ink)
 letter(23,y+19,left,14,2,chalk)
 letter(1577,y+19,right,13,2,paper,1)
 return y+38
block(0,67,ink)
letter(27,33,'ONE STEP AHEAD',28,4,chalk)
letter(1575,33,'SW-AHEAD  II      /      3,498  TRIANGLES      /      1,024  PX',14,2,paper,1)
y=80
for i,label in enumerate(['FRONT','PROFILE','BACK','THREE QUARTERS']):
 put('turn'+str(i),i*400,y,400,704)
 letter(200+400*i,y+716,label,14,2,slate,.5)
y+=747
block(y,389,fog)
for i in range(4):put('sit'+str(i),i*400,y+16,400,356)
y+=389
y=rule(y,'AT EYE LEVEL     /     2.5 M','UNLIT     /     BLACK      GREY      PAPER')
for i,bg in enumerate([(0,0,0),(128,126,122),(239,236,228)]):
 put('game',(0,533,1067)[i],y,(533,534,533)[i],462,bg)
y+=462
y=rule(y,'PORTRAIT','')
letter(506,y-19,'COUNT     /     FRAME 47',14,2,chalk)
letter(1129,y-19,'CASE     /     50 x 34 x 18 CM',14,2,chalk)
put('face',0,y,485,445,(134,130,125),True)
put('study',485,y,622,445,fog,True)
put('chest',1107,y,493,445,paper)
y+=445
for i,(name,times,az,el) in enumerate(json.loads(Path('tmp/frames.json').read_text())):
 dur=[6,4,2,1.2,3][i]
 y=rule(y,name.upper(),f'{dur:.1f} S     /     30 FPS')
 h=294 if name=='stand' else 192
 block(y,h+44,(fog,paper)[i%2])
 for j,t in enumerate(times):
  put(name+str(t),200*j,y+11,200,h)
  letter(100+j*200,y+h+20,'%03d'%t,12,1,slate,.5)
 y+=h+44
out=out.crop((0,0,1600,y))
out.save('out/sheet.png')
print('Contact sheet',out.size)
