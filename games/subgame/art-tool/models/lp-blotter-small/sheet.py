"""Lay out pairs of unlit Blender renders on the Blotter reference board palette."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from views import names
W,H=1600,1824
S=2
ivory='#fff7df';ink='#1b3141';green='#069b90';gold='#ffb91c'
def rgb(c):return np.array(list(bytes.fromhex(c.lstrip('#'))),dtype=float)
def shade(y0,y1,a,b):
 h=int((y1-y0)*S)
 g=np.linspace(0,1,h)
 return Image.fromarray(np.uint8(rgb(a)*(1-g[:,None])+rgb(b)*g[:,None])[:,None,:]).resize((W*S,h))
board=Image.new('RGBA',(W*S,H*S))
board.paste(shade(0,936,'f5f1e8','eae4d7'),(0,0))
board.paste(shade(936,H,'233c4a','12212f'),(0,936*S))
draw=ImageDraw.Draw(board)
def line(x,y,a,b,c,w=1):draw.line((x*S,y*S,a*S,b*S),fill=c,width=w*S)
def ellipse(x,y,r,c):draw.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=c)
def text(x,y,s,h,c,gap=0,bold=0):
 f=ImageFont.load_default(size=h*S)
 ww=sum(f.getlength(ch)+gap*S for ch in s)-gap*S
 p=x*S-ww*.5
 for ch in s:
  draw.text((round(p),round(S*y)),ch,c,font=f,anchor='lm',stroke_width=bold,stroke_fill=c)
  p+=f.getlength(ch)+gap*S
def logotype():
 for i in range(3):
  x=40+8*i;y=55+9*i
  line(x,y,84,y,green,5)
  ellipse(x,y,2.45,green)
 ellipse(96,64,33,ink)
 ellipse(96,64,27,gold)
 draw.polygon([(x*S,y*S) for x,y in [(99,45),(109,45),(99,61),(111,61),(85,86),(93,68),(82,68)]],fill=ink)
 # Block letters on a racing slant
 def polygon(points,color=ink):draw.polygon([((145+off+x+(44-y)*.22)*S,(42+y)*S) for x,y in points],fill=color)
 def loop(x,y,w,h,r,c=ink):polygon([(x+r,y),(x+w-r,y),(x+w,y+r),(x+w,y+h-r),(x+w-r,y+h),(x+r,y+h),(x,y+h-r),(x,y+r)],c)
 off=0
 for ch in 'BLOTTER':
  if ch=='B':
   loop(0,0,35,24,5);loop(0,20,35,24,5)
   polygon([(0,0),(11,0),(11,44),(0,44)])
   loop(11,9,13,8,1,'#f4f0e6');loop(11,27,13,8,1,'#f4f0e6')
  if ch=='L':polygon([(0,0),(12,0),(12,34),(31,34),(31,44),(0,44)])
  if ch=='O':loop(0,0,36,44,8);loop(11,10,14,24,4,'#f4f0e6')
  if ch=='T':polygon([(0,0),(35,0),(35,10),(23,10),(23,44),(12,44),(12,10),(0,10)])
  if ch=='E':polygon([(0,0),(33,0),(33,10),(11,10),(11,17),(29,17),(29,26),(11,26),(11,34),(33,34),(33,44),(0,44)])
  if ch=='R':
   loop(0,0,35,26,5);polygon([(0,0),(12,0),(12,44),(0,44)])
   polygon([(12,18),(25,18),(37,44),(24,44)])
   loop(11,9,13,8,1,'#f4f0e6')
  off+={'L':34,'O':40,'E':37}.get(ch,39)
logotype()
line(452,64,756,64,'#b6b09c',1)
text(875,63,'DESK SET',20,ink,3)
text(1270,63,'13 OBJECTS     /     1024 x 1024 RGB     /     UNLIT',16,'#374c53',1.48)
for x,a,c in [(0,200,gold),(200,224,'#e36334'),(224,1600,green)]:line(x,936,a,936,c,6)
def shadow(x,y,wx,wy,dark):
 w,h=int(wx*S*1.52),max(int(wy*S*2.61),3)
 yy,xx=np.ogrid[-h:h,-w:w]
 a=np.exp(-(xx/(wx*S))**2*2.22-(yy/(wy*S))**2*1.25)*.216+np.exp(-(xx/(wx*S))**2*4.15-(yy/(wy*S*.445))**2)*.21
 z=np.empty((2*h,2*w,4),dtype='uint8')
 z[:,:,:3]=rgb('020915' if dark else '594436')
 z[:,:,3]=np.uint8(a*(255 if dark else 180))
 board.alpha_composite(Image.fromarray(z),(round(x*S)-w,round(y*S)-h))
pairs=Image.open('tmp/pair.png').convert('RGBA')
def asset(n,k):
 i=2*names.index(n)+k
 a=pairs.crop((640*(i%6),640*(i//6),640*(i%6+1),640*(i//6+1)))
 return a.crop(a.getbbox())
def pair(n,x,center,width,height,ty,dark):
 large=not dark
 maxw=(width-24)/2
 for j in (0,1):
  a=asset(n,j)
  scale=min(maxw/a.width,height/a.height)
  w,h=round(a.width*scale*S),round(a.height*scale*S)
  dx={'lamp':148,'clock':166,'plant':167,'mug':186,'pin':95,'marble':114,'marble2':114}.get(n,128)
  px=x+dx*(2*j-1)
  py=center-h/(2*S)
  if n in ['coins','cookie','button']:py+=(height-h/S)*.19
  if n=='clip':py+=(height-h/S)*.11
  offset={'mug':[-.118,.073],'lamp':[.114,.007],'pin':[.288,-.39],'plant':[-.015,.05]}.get(n,[0,0])[j]
  r={'pin':.438,'clock':.64,'plant':.422,'lamp':.54,'marble':.578,'marble2':.578}.get(n,.644)
  shadow(px+offset*w/S,py+h/S-1,r*w/S,12 if large else 9,dark)
  if n=='clock':
   for axis in [-1,1]:
    shadow(px+axis*.291*w/S,py+h/S-(1 if axis==1 else [10,21][j]),33,7,False)
  board.alpha_composite(a.resize((w,h),Image.Resampling.LANCZOS),(round(px*S-w*.5),round(py*S)))
 text(x,ty,n.upper(),18,ivory if dark else '#334a55',2.81)
for j,row in enumerate([['clock','lamp'],['mug','plant']]):
 for i,n in enumerate(row):
  pair(n,419+764*i,284+j*407,732,315,478+j*407,False)
for j,row in enumerate([['button','clip','coins'],['cookie','die','die2'],['pin','marble','marble2']]):
 for i,n in enumerate(row):
  pair(n,286+i*514,1081+281*j,477,194,1210+j*281,True)
board.convert('RGB').resize((W,H),Image.Resampling.LANCZOS).save('out/sheet.png')
