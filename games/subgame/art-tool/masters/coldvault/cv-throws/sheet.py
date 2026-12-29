"""Assemble the sixteen turntable angles, eight base passes and 128 animation samples."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
from timing import samples
from functools import lru_cache
names=['blast','smoke','stun','fire']
counts=[4936,4672,4980,6374]
cream='#e6e3d9';paper='#e0ded3';steel='#272e30';black='#1a2123';dark='#161d1e'
muted='#a4afae';gold='#ecad5c';rust='#aa6027'
band=['#a88b44','#c0b9a6','#c05833','#87512c']
w=1600;head=168;row=456;extra=380;base=head+row*4+extra;stride=8*267+114
canvas=Image.new('RGB',(w,base+4*stride+88),black)
d=ImageDraw.Draw(canvas)
@lru_cache(None)
def font(size,mono):
 return ImageFont.truetype('Menlo.ttc' if mono else 'DIN Alternate Bold.ttf',size)
def txt(x,y,s,size,c=cream,anchor='lm',m=False):
 d.text((x,y),s,font=font(size,m),fill=c,anchor=anchor)
def rect(x,y,x2,y2,c):d.rectangle((x,y,x2,y2),fill=c)
def paste(im,x,y):
 canvas.paste(im,(x,y),im.getchannel('A') if im.mode=='RGBA' else None)
def shade(x,y,width):
 a=Image.new('RGBA',(300,70))
 dr=ImageDraw.Draw(a);dr.ellipse((150-width,29,150+width,41),fill=(51,42,30,68))
 paste(a.filter(ImageFilter.GaussianBlur(8)),x-150,y-35)
rect(38,37,44,132,gold)
txt(68,68,'CANYON STATION',66)
txt(70,121,'FIELD EQUIPMENT    /    THROWABLES',20,gold,m=True)
txt(1560,62,'04  WORLD     /     04  FIRST PERSON',21,cream,'rm',True)
txt(1560,111,'SHARED ATLAS     4096²     •     BASE COLOR    NORMAL    ORM',16,muted,'rm',True)
lit=Image.open('tmp/lit.png').convert('RGBA');flat=Image.open('tmp/flat.png').convert('RGBA')
def cell(sheet,k,i):
 return sheet.crop((round(sheet.width*i/6),round(sheet.height*k/4),round(sheet.width*(i+1)/6),round(sheet.height*(k+1)/4)))
for k,n in enumerate(names):
 y=head+k*row
 rect(0,y,1599,y+row-1,cream if k%2==0 else paper)
 for side in range(2):
  x=side*800
  nm=('vm' if side else 'w')+'-nade-'+n
  tris=counts[k]+(102 if k==3 and side else 0)
  rect(x+30,y+23,x+37,y+49,band[k])
  txt(x+52,y+35,nm,33,black)
  txt(x+765,y+36,('VIEW' if side else 'WORLD')+'   /   '+format(tris,',')+' TRI',16,'#515b58','rm',True)
  rect(x+30,y+68,x+769,y+68,'#bdbdb1')
  rect(x+539,y+80,x+771,y+row-21,'#cecec4' if k%2==0 else '#cacbc1')
  for j in range(3):
   i=3*side+j
   model=cell(lit if j!=2 else flat,k,i)
   model=model.crop(model.getbbox())
   model.thumbnail((234 if j!=2 else 204,299 if j!=2 else 280),Image.Resampling.LANCZOS)
   cx=x+[155,413,655][j];cy=y+239
   if not side:shade(cx,cy+model.height//2,min(85,round(model.width*.37)))
   paste(model,cx-model.width//2,cy-model.height//2)
   txt(cx,y+412,['FRONT   /   PBR','REVERSE   /   PBR','BASE COLOR'][j],14,'#48524e','mm',True)
 rect(799,y+20,800,y+row-20,'#c2c4b9')
 rect(0,y+row-1,1599,y+row-1,'#aeb2aa')
y=head+row*4
rect(0,y,w,y+extra,steel)
txt(36,y+39,'SURFACE DETAIL',28)
txt(1560,y+40,'SOFT LIGHT    /    FULL MATERIALS',16,gold,'rm',True)
for k,label in enumerate(['CAST ENAMEL','ROLLED STEEL','VENT BEVELS','AMBER GLASS']):
 im=cell(lit,k,[3,0,0,3][k])
 im=im.crop(im.getbbox())
 width=[.97,.97,.89,1][k]*im.width
 cx=im.width//2;cy=int([.24,.47,.43,.355][k]*im.height)
 ratio=235/376
 tile=im.crop((cx-width/2,cy-width*ratio/2,cx+width/2,cy+width*ratio/2)).resize((376,235),Image.Resampling.LANCZOS)
 x=33+386*k;rect(x,y+76,x+375,y+311,'#393f40');paste(tile,x,y+76)
 txt(x,y+340,'0'+str(k+1)+'   '+label,16,muted,m=True)
# Static background for comparison across clips
back=ImageOps.fit(Image.open('station.png').convert('RGB'),(512,288)).filter(ImageFilter.GaussianBlur(2.7))
back=Image.blend(back,Image.new('RGB',back.size,'#8b9393'),.2)
durations=['2.50','0.60','0.60','0.60','1.00','0.50','0.50','0.30']
for k,n in enumerate(names):
 y=base+stride*k
 rect(0,y,w,y+stride-1,dark)
 rect(0,y,w,y+95,black)
 rect(32,y+28,38,y+66,gold)
 txt(57,y+46,'vm-nade-'+n,38)
 txt(1562,y+46,'POLICE    /    FIRST PERSON    /    60 FPS    /    74° HORIZONTAL',17,muted,'rm',True)
 for j,(act,samp) in enumerate(samples.items()):
  t=y+96+267*j
  txt(33,t+21,act.upper(),23,cream)
  txt(155,t+22,durations[j]+' s',16,muted,m=True)
  tag='LOOP' if act in ('idle','run','hold') else 'RELEASE   0.150 s' if act in ('roll','throw') else ('IGNITION' if k==3 else 'RING OUT') if act=='pull' else 'ENTRY' if act=='draw' else 'EXIT'
  txt(1561,t+23,tag,16,gold,'rm',True)
  for c,frame in enumerate(samp):
   im=Image.open('tmp/fp_%d_%s_%02d.png'%(k,act,frame)).convert('RGBA')
   if (act=='draw' and frame==0) or (act=='away' and frame==18):assert im.getbbox() is None
   fp=back.copy();fp.paste(im,(0,0),im.getchannel('A'))
   fp=fp.resize((376,212),Image.Resampling.LANCZOS)
   x=33+386*c;z=t+45
   paste(fp,x,z)
   release=act in ('roll','throw') and frame==9
   rect(x,z,x+76,z+22,gold if release else black)
   txt(x+38,z+11,('%03d ms'%round(frame*1000/60)) if frame<60 else ('%.2f s'%(frame/60)),13,black if release else cream,'mm',True)
   if release:rect(x,z+209,x+375,z+211,gold)
txt(34,canvas.height-44,'CANYON STATION    /    THROWABLES',18,cream,m=True)
txt(1561,canvas.height-44,'32 CLIPS    •    128 POSES',16,gold,'rm',True)
canvas.save('out/sheet.png',compress_level=6)
print('sheet',canvas.size)
