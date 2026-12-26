"""Presentation board for the flat textured model. No lighting, outlines or paint on the character renders."""
from view import *
import struct,zlib
def save(filename,im):
 def chunk(t,b):
  return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
 h,w=im.shape[:2]
 with open(filename,'wb') as fp:
  fp.write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(b'\x00'+row.tobytes() for row in np.asarray(im,np.uint8)),4))+chunk(b'IEND',b''))
# drafting stencil on a 4 by 6 grid
glyphs={'A':'062046 1545','B':'06003041423203 3344453606','C':'4100100105163645','D':'06002041452606','E':'40000646 0333','F':'400006 0333','G':'41301001051636454323','H':'0006 4046 0343','I':'0040 2026 0646','J':'0040 30351605','K':'0006 400304 1346','L':'000646','M':'0600234046','N':'06004640','O':'103041453616050110','P':'06003041423303','Q':'103041453616050110 2446','R':'06003041423303 2346','S':'413010010213334445361605','T':'0040 2026','U':'000516364540','V':'002640','W':'0016233640','X':'0046 4006','Y':'002340 2326','Z':'00400646','0':'103041453616050110 0531','1':'022026 0646','2':'0110304142030646','3':'011030414233 23334445361605','4':'353030043444 3036','5':'400003334445361605','6':'40200105163645443303','7':'004016','8':'103041423313020110 1304051636454433','9':'4303231201103041452606','/':'0640','-':'0343','.':'2526','+':'2125 0343'}
glyphs.update({'A':'062046 1444','B':'06003041423303 3344453606','C':'4130100105163645','2':'01103041420646','4':'3036 300444','9':'364541301001021343','J':'0040 30351605'})
def stroke(im,x,y,X,Y,col,d=1.42):
 l=max(0,int(min(x,X)-d-1));r=min(im.shape[1],int(max(x,X)+d+2));t=max(0,int(min(y,Y)-d-1));b=min(im.shape[0],int(max(y,Y)+d+2))
 if l>=r or t>=b:return
 j,i=np.mgrid[t:b,l:r];dx=X-x;dy=Y-y
 u=np.clip(((i-x)*dx+(j-y)*dy)/max(1e-9,dx*dx+dy*dy),0,1)
 v=np.clip(.5+.5*d-np.hypot(i-x-dx*u,j-y-dy*u),0,1)
 im[t:b,l:r]=lerp(im[t:b,l:r].astype(float),np.asarray(col,dtype=float),v[:,:,None])
def words(im,x,y,msg,size=12,c=(44,42,39),anchor=0,bold=1.43):
 sc=size/6;pad=.99*size
 x-=anchor*(pad*len(msg)-.31*size)
 for letter in msg:
  for poly in glyphs.get(letter,'').split():
   seq=[(x+int(i)*sc,y+int(j)*sc) for i,j in zip(poly[::2],poly[1::2])]
   for a,b in zip(seq,seq[1:]):stroke(im,*a,*b,c,bold)
  x+=pad
def man(im,x,y,height,col):
 contour=[(0,0),(.04,.004),(.054,.037),(.049,.099),(.031,.134),(.038,.16),(.126,.195),(.15,.26),(.168,.388),(.189,.515),(.195,.577),(.171,.599),(.154,.53),(.113,.356),(.098,.286),(.083,.4),(.098,.49),(.087,.707),(.094,.8),(.067,.959),(.087,.998),(.035,1),(.028,.802),(.019,.695),(0,.53)]
 for s in [-1,1]:
  for (a,b),(d,e) in zip(contour,contour[1:]):stroke(im,x+s*a*height,y+(b-1)*height,x+s*d*height,y+(e-1)*height,col,1.9)
def sheet(models,tex,path='out/sheet.png'):
 width=1600;paper=(209,204,195);dark=(33,32,30);warm=(234,229,217)
 im=np.empty((3390,width,3),np.uint8);im[:]=paper
 im[:92]=dark
 words(im,31,28,'THE STRAIGHTENER',31,warm,0,2.25)
 words(im,1568,39,'THE PILLAR     /     4.40 M     +     6.40 M',14,warm,1,1.48)
 def show(x,y,w,h,f,a,span,cen,tilt=0,rule=True,ss=2,dist=None):
  pic=draw(models,f,tex,w,h,a,tilt,span,cen,rule,ss,None,dist)
  win=im[y:y+h,x:x+w]
  win[:]=np.clip(pic[:,:,:3]+win*(1-pic[:,:,3:]),0,255)
 def label(x,y,s,c=dark):words(im,x,y,s,12,c,.5)
 f=frame('idle',8);g=frame('idle2',17)
 # Full-length orthographic elevations
 for i,(p,a,off,name) in enumerate([(f,0,.11,'FRONT   /   09'),(g,90,-.12,'PROFILE'),(f,180,.095,'BACK'),(f,38,.08,'THREE QUARTER')]):
  x=i*400+200
  show(x-200,100,400,1090,p,a,6.65,V(off,-.1,3.20),ss=3)
  label(x,1204,name)
 im[1240:1290]=dark
 words(im,29,1259,'VALUE AND SCALE',13,warm)
 words(im,1570,1259,'09  /  00     +     TRAVELLER  1.80 M',13,warm,1)
 for i,(bg,edge) in enumerate([((8,8,8),(164,162,155)),((126,124,121),(203,201,196)),((237,234,226),(114,112,108))]):
  xx=[0,533,1067,1600]
  x=xx[i];im[1290:1820,x:xx[i+1]]=bg
  for j,p in enumerate([f,g]):
   show(x+12+265*j,1290,246,530,p,0,6.95,V(.125 if not j else -.165,0,3.2),ss=3)
  man(im,x+261,1799,530*1.8/6.95,edge)
 im[1820:2390]=(157,153,145)
 show(0,1820,531,570,g,-15,.782,g.p['head']+Z*.155,-3,ss=2)
 show(534,1820,508,570,g,74,.794,g.p['head']+Z*.145,-4,ss=2)
 im[1820:2390,1042:]=(115,112,106)
 show(1042,1820,558,570,f,-11,1.25,f.p['chest']+Z*.18,-3,ss=2)
 im[2390:2440]=dark
 words(im,29,2408,'RANGE OF MOTION',13,warm)
 words(im,1570,2408,'SKIN TESTS     /     30 FPS',13,warm,1)
 im[2440:2960]=(193,188,181)
 tests=[('lift',12,5.72,'LIFT'),('level',-16,5.22,'STRIKE'),('left',29,4.72,'TURN L  100'),('right',-29,4.72,'TURN R  100'),('bend',2,5.25,'LEAN  30'),('kneel',59,4.12,'KNEEL  45')]
 for i,(n,a,h,l) in enumerate(tests):
  p=testpose(n);pt=models[0].pose(p)
  ctr=.5*(pt.max(0)+pt.min(0))
  if i<2:
   h=8.14
  if i==0:ctr[2]=2.58
  if i in (2,3):ctr=ctr+V(.61 if i==2 else -.61,0,0)
  if n=='kneel':h=4.73
  x=i*266
  show(x,2450,266,312,p,a,h,ctr,ss=2)
  label(x+133,2770,l)
 im[2805:2960]=(175,171,165)
 p=testpose('prone')
 show(316,2805,970,155,p,90,1.05,V(0,0,.405),2,False,2)
 label(205,2874,'PRONE')
 words(im,1560,2874,'07  /  07',12,dark,1)
 im[2960:3010]=dark
 words(im,29,2978,'WALK    /    1.70 M/S',13,warm)
 words(im,1570,2978,'54 FRAMES     /     1.80 S',13,warm,1)
 im[3010:]=(218,213,203)
 for i in range(10):
  t=5.4*i;p=frame('walk',t)
  show(i*160,3010,160,336,p,64,7.08,[.12,-.255,3.23],ss=3)
  label(i*160+80,3354,'%02d'%round(t))
 save(path,im)
if __name__=='__main__':
 from PIL import Image
 models=build();tex=np.asarray(Image.open('tmp/ink.jpg'),np.float32)
 sheet(models,tex,'tmp/study.png')
