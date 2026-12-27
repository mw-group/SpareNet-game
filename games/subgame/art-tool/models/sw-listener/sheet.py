"""Contact sheet. The two strips and all turnarounds read the published mesh.
The four range checks apply additional control targets to the same exported skin."""
from verify import Reader
from draw import capture
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
model=Reader()
print("Checking the published mesh",flush=True)
model.verify()
matte=np.array([1-w.get('root',0) for w in model.W])
P=model.P
black=(25,24,22);mid=(134,131,125);paper=(238,234,224);stone=(197,192,183)
white=(244,240,230);warm=(201,170,142)
w=1600
page=Image.new('RGB',(w,2768),paper)
pen=ImageDraw.Draw(page)
def block(y,h,fill,x=0,width=1600):
 pen.rectangle((x,y,x+width-1,y+h-1),fill=fill)
@lru_cache(None)
def font(kind,size):
 try:return ImageFont.truetype(kind,size)
 except:return ImageFont.load_default(size=size)
def label(x,y,text,size=13,color=black,align='c',track=2,kind='Helvetica'):
 f=font(kind,size)
 length=sum(f.getlength(c) for c in text)+track*(len(text)-1)
 x-=length*dict(c=.5,l=0,r=1)[align]
 for c in text:
  pen.text((round(x),round(y)),c,fill=color,font=f,anchor='lm')
  x+=f.getlength(c)+track
def band(y,a,b,fill=black):
 print(a,flush=True)
 block(y,45,fill)
 label(27,y+23,a,15,white,'l',2,'Arial Bold')
 label(1573,y+23,b,13,paper,'r',2)
cache={}
def render(x,y,w,h,s,a=0,e=0,c=(0,475,1050),pose=None,sil=False,dist=None,ss=2,key=None,clip=False):
 key=key or (w,h,s,a,e,c,sil,dist,clip)
 if key not in cache:
  p=P if pose is None else pose
  keep=np.ones(len(model.F),bool)
  im=Image.fromarray(capture(p,model.F[keep],model.UV[keep],model.ink,w*ss,h*ss,s*ss,a,e,c,sil,dist,matte if clip else None))
  if ss>1:im=im.resize((w,h),Image.Resampling.LANCZOS)
  cache[key]=im
 im=cache[key];page.paste(im,(int(x),int(y)),im)
def man(x,base,height,col):
 half=[(0,0),(37,0),(64,18),(74,55),(67,136),(44,189),(47,220),(148,253),(182,268),(214,368),(226,523),(261,694),(278,795),(262,846),(245,863),(231,848),(218,784),(202,716),(172,618),(154,541),(141,466),(119,605),(138,740),(142,874),(126,1064),(117,1221),(135,1358),(121,1532),(126,1708),(167,1770),(167,1800),(72,1800),(58,1758),(51,1617),(34,1462),(39,1308),(21,1120),(0,973)]
 pts=half+[(-a,b) for a,b in reversed(half)]
 k=height/1800;S=4
 im=Image.new('RGBA',(int(height*.36*S+8),int(height*S+8)))
 dr=ImageDraw.Draw(im)
 dr.line([(im.width/2+a*k*S,3+b*k*S) for a,b in pts],fill=col+(255,),width=max(3,round(S*height/155)),joint='curve')
 im=im.resize((im.width//S,im.height//S),Image.Resampling.LANCZOS)
 page.paste(im,(int(x-im.width/2),int(base-height-1)),im)
block(0,96,black)
label(27,51,'THE LISTENER',48,white,'l',4,'Baskerville')
label(1573,37,'THE CHAIN     /     WALL FIGURE',15,warm,'r',3,'Arial Bold')
label(1573,66,'2,598 TRIANGLES      /      1,024² JPEG      /      UNLIT',13,white,'r',2)
block(96,506,stone)
for x,width,angle,name in [(6,413,0,'FRONT'),(419,276,-90,'PROFILE'),(695,412,180,'BACK'),(1107,489,44,'THREE QUARTERS')]:
 render(x,103,width,458,.208,angle,0,(-31,502,1050))
 label(x+width*.5,579,name)
# the hand, face, and listening fold
block(602,459,black)
render(0,602,981,459,.641,-8,3,(31,447,1342))
render(985,602,615,459,.63,40,8,(-209,482,1128))
band(1061,'DISTANCE     /     FRONT AND BACK','3 M    +    10 M       /       HUMAN OUTLINE    1.8 M')
for j,(bg,fg,outline) in enumerate([((4,4,4),paper,(157,157,155)),((129,128,125),white,(205,204,199)),((251,249,241),black,(112,111,108))]):
 x=round(j*w/3);span=round((j+1)*w/3)-x
 block(1106,419,bg,x,span)
 for k,angle in enumerate([0,180]):
  q=x+266*k
  for d,top,ht in [(3000,1111,255),(10000,1397,92)]:
   f=304/d
   m=196 if d==3000 else 116
   l=3 if d==3000 else 57
   # perspective, distance measured to the plane through the relief
   render(q+l,top,m,ht,f,angle,0,(-30,355,1050),dist=d,ss=3)
   man(q+l+m+(33 if d==3000 else 15),top+ht/2+1050*f,1800*f,outline)
  label(q+131,1380,'FRONT   /   3 M' if not k else 'BACK   /   3 M',11,fg,track=1)
  label(q+131,1502,'FRONT   /   10 M' if not k else 'BACK   /   10 M',11,fg,track=1)
band(1525,'SILHOUETTES','FULL SLAB     /     PROFILE     /     BACK     /     OBLIQUE     /     RELIEF ONLY')
block(1570,265,paper)
for i,a in enumerate([0,-90,180,-49,0]):
 render(320*i,1574,320,252,.113 if i<4 else .130,a if i<4 else 35,0,(-30,470,1050) if i<4 else (-79,430,890),sil=True,clip=i==4)
band(1835,'RANGE OF MOTION','POSE TESTS     /     SAME SKIN')
block(1880,392,stone)
for i,(a,n,k,lbl) in enumerate([(-59,'draw',24,'DRAW BACK    /    0.8 S'),(-24,'strike',0,'STRIKE'),(-36,'turn',0,'BREAK CONTACT'),(13,'slump',0,'PALM UP')]):
 render(i*400,1887,400,340,.148,a,7,(0,709 if i==0 else 439,1051),model.hard(n,k),key=n)
 label(i*400+200,2248,lbl,12)
for j,(name,length,sec,angle) in enumerate([('listens',120,'4.0',0),('uneasy',72,'2.4',-22)]):
 y=2272+248*j
 band(y,name.upper(),sec+' S     /     30 FPS     /     LOOP')
 block(y+45,203,(205,201,192) if j==0 else (164,160,153))
 for i in range(10):
  f=round(i*length/10)
  render(i*160,y+52,160,167,.076,angle,1,(-25,436,1050),model.frame(name,f),ss=3,key=(name,f))
  label(80+i*160,y+231,'%03d'%f,11,track=1,kind='Courier')
# Show the value structure against each ground without the slab's dark field.
base=page
page=Image.new('RGB',(1600,3108),paper);page.paste(base.crop((0,0,1600,1525)))
page.paste(base.crop((0,1525,1600,2768)),(0,1865))
pen=ImageDraw.Draw(page)
band(1525,'VALUE CHECK     /     RELIEF','FRONT    +    THREE QUARTERS     /     SLAB MASKED')
for j,bg in enumerate([(4,4,4),(129,128,125),(251,249,241)]):
 x=round(j*1600/3)
 block(1570,295,bg,x,round((j+1)*1600/3)-x)
 for k,angle in enumerate([0,42]):
  render(x+266*k,1573,266,288,.148,angle,0,(-70,451,890),clip=True)
page.save('out/sheet.png')
page.resize((1100,2137),Image.Resampling.LANCZOS).save('tmp/proof.jpg',quality=93)
print('sheet',page.size)
