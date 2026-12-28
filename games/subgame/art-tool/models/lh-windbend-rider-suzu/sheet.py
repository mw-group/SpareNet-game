# Compose the ten Workbench renders. Font from Pillow.
from PIL import Image,ImageDraw,ImageFont
S=3
bg=Image.new('RGB',(1600*S,1216*S),'#f6f6fb')
d=ImageDraw.Draw(bg)
pink='#da347d';navy='#261a46';indigo='#554578';gray='#cec9e2'
def line(x,y,xx,yy,color=gray,w=1):
 d.line(tuple(S*i for i in (x,y,xx,yy)),fill=color,width=round(w*S))
def label(x,y,t,s=16,col=indigo,space=2,slant=False):
 font=ImageFont.load_default(size=round(s*S))
 w=sum(font.getlength(c)+space*S for c in t)-S*space
 tmp=Image.new('RGBA',(round(w+s*S),round(2*s*S)))
 p=ImageDraw.Draw(tmp)
 pen=s*S*.46
 for c in t:
  p.text((pen,S*s*1.4),c,font=font,fill=col,anchor='ls',stroke_width=0)
  pen+=font.getlength(c)+S*space
 if slant:
  tmp=tmp.transform(tmp.size,Image.Transform.AFFINE,(1,.236,-.236*s*S,0,1,0),Image.Resampling.BICUBIC)
 tmp=tmp.crop(tmp.getbbox())
 bg.paste(tmp,(round(x*S-tmp.width/2),round(y*S-tmp.height/2)),tmp)
for i in range(545*S):
 t=(i/(545*S))**1.6
 col=tuple(round(v+(w-v)*t) for v,w in zip((255,254,255),(237,234,246)))
 d.line((0,i,1600*S,i),fill=col)
for j,c in enumerate([pink,'#754491',navy]):
 x=38+18*j
 d.polygon([(x*S,59*S),((x+10)*S,27*S),((x+23)*S,27*S),((x+13)*S,59*S)],c)
label(166,43,'SUZU',45,navy,2.5,True)
label(369,43,'WINDBEND',45,pink,2.7,True)
label(1478,46,'RIDER   /   02',19,indigo,3)
line(40,78,1560,78,w=1.5)
line(40,545,1560,545,w=1.7)
line(40,877,1560,877)
for x in (535,1065):line(x,578,x,1179)
def place(i,x,y,w,h):
 im=Image.open('tmp/sheet%d.png'%i).convert('RGBA')
 im=im.crop(im.getbbox())
 ratio=min(S*w/im.width,S*h/im.height)
 im=im.resize((round(ratio*im.width),round(ratio*im.height)),Image.Resampling.LANCZOS)
 bg.paste(im,(round(S*x-im.width/2),round(S*y-im.height/2)),im)
for i,(t,x,w) in enumerate([('FRONT',151,259),('PROFILE',548,526),('REAR',949,259),('THREE QUARTERS',1330,465)]):
 place(i,x,292,w,379)
 label(x,511,t,16,indigo,2.55)
for i,t in enumerate(['WAIT','LEAN','AIR','STUNT','FALL','CHEER']):
 x=[275,800,1325][i%3];y=692+(i//3)*332
 place(4+i,x,y,466,254)
 label(x,y+158,t,16,pink,2.75)
bg.resize((1600,1216),Image.Resampling.LANCZOS).save('out/sheet.png')
