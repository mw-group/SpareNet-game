import sys,math,io,ast
from functools import lru_cache
from PIL import Image,ImageFont,ImageDraw,ImageFilter
from pathlib import Path
import numpy as np
from inspect_glb import *
from atlas import pack,save,resize
from math import sin,cos,pi
@lru_cache(None)
def model(k):
 v,f,q,j,d=read('out/m2-'+k+'.glb')
 vi=j['bufferViews'][j['images'][0]['bufferView']];offset=vi['byteOffset'];buf=d[offset:offset+vi['byteLength']]
 tex=np.asarray(Image.open(io.BytesIO(buf)),np.float32)
 return v.astype(float),f,q['TEXCOORD_0']*1024-.5,tex
def draw(k,ang,el,w,h,scale=None,limits=None,ss=2,cull=True,parts=None,ground=False):
 a=ang*pi/180;e=el*pi/180
 u=np.array([cos(a),sin(a),0]);d=np.array([sin(a)*cos(e),-cos(a)*cos(e),sin(e)]);v=np.cross(d,u)
 verts,f,uv,tex=model(k)
 if parts:
  for key,t in parts:
   b,g,q,_=model(key);f=np.vstack([f,g+len(verts)]);verts=np.vstack([verts,b+t]);uv=np.vstack([uv,q])
 px=verts@np.array([u,-v,d]).T
 W=w*ss;H=h*ss
 if limits:
  x1,x2,y1,y2=limits
  px[:,0]=(px[:,0]-x1)*W/(x2-x1);px[:,1]=(px[:,1]+y2)*H/(y2-y1)
 else:
  fit=verts.copy()
  if ground:fit[:,2]=np.maximum(0,fit[:,2])
  proj=fit@np.array([u,-v,d]).T
  low=proj.min(0);high=proj.max(0)
  if scale==None:scale=min(w/(high[0]-low[0]),h/(high[1]-low[1]))*.95
  px[:,:2]=(px[:,:2]-(low+high)[:2]/2)*scale*ss+[W/2,H/2]
 depth=np.full((H,W),-1000,np.float32);rgba=np.zeros((H,W,4),np.uint8)
 px[:,:2]-=.5
 for T,P,heights in zip(uv[f],px[f],verts[f,2]):
  if ground and heights.max()<.000001:continue
  (x,y,z),b,c=P;dx,dy,dz=b-P[0];ex,ey,ez=c-P[0];det=dx*ey-ex*dy
  if abs(det)<1e-6 or (cull and det>0):continue
  l,t=np.maximum(0,np.ceil(P[:,:2].min(0)).astype(int));r,m=np.minimum([W,H],np.floor(P[:,:2].max(0)).astype(int)+1)
  if l>=r or t>=m:continue
  X=np.arange(l,r)[None,:]-x;Y=np.arange(t,m)[:,None]-y
  A=(X*ey-Y*ex)/det;B=(Y*dx-X*dy)/det;Z=z+dz*A+ez*B;sub=depth[t:m,l:r]
  mask=(A>=-1e-6)&(B>=-1e-6)&(A+B<=1.000001)&(Z>sub)
  if ground and heights.min()<0:mask&=(heights[0]+A*(heights[1]-heights[0])+B*(heights[2]-heights[0])>=0)
  if not mask.any():continue
  sub[mask]=Z[mask]
  S=T[0]+(T[1]-T[0])*A[mask,None]+(T[2]-T[0])*B[mask,None]
  S=np.clip(S,0,1022.99);i,j=S.astype(int).T;du,dv=(S-np.floor(S)).T[:,:,None]
  rgba[t:m,l:r,:3][mask]=((1-du)*tex[j,i]+du*tex[j,i+1])*(1-dv)+((1-du)*tex[j+1,i]+du*tex[j+1,i+1])*dv
  rgba[t:m,l:r,3][mask]=255
 return resize(Image.fromarray(rgba),w,h)
def review(k):
 bg=Image.new('RGB',(1520,1050),'#f3e9d9')
 for i,(a,e) in enumerate([(28,17),(-146,14),(0,0),(180,0),(90,1),(-90,1)]):
  im=draw(k,a,e,760,350);bg.paste(im,(760*(i%2),350*(i//2)),im)
 bg.save('tmp/'+k+'.png')
def bake():
 from trims import areas
 from atlas import openimg
 s=Image.open('tmp/atlas.png')
 def render(k,name,ang,x,y,z,bg=(65,49,39),el=0):
  x1,x2=x;t,u=y
  im=draw(name,ang,el,z[0],z[1],limits=(x1,x2,t,u),ss=3)
  B=Image.new('RGB',im.size,bg);B.paste(im,(0,0),im);pack(s,k,B)
 for k,w in [('a',3.63),('b',5.03)]:
  for p,ang in [('f',0),('r',180)]:render(p+k,'house-'+k,ang,(-w,w),(-.06,2.46),(360,120))
 render('end','house-a',-90,(-2.61,2.61),(0,4.71),(260,236),(100,83,72))
 render('tiles','house-b',0,(-5.25,5.25),(2.58,5.16),(408,180),(75,61,70))
 render('tree','house-a',0,(2.84,3.678),(4.82,5.85),(84,105))
 for k,a,w in [('stone1',0,4.046),('stone2',90,3.78),('stone3',180,4.046)]:
  render(k,'winder',a,(-w,w),(.0,5.20),(310,190))
 render('tower','winder',180,(-3.02,3.041),(5.27,11.53),(244,250))
 render('tower2','winder',180,(-2.04,2.073),(11.69,17.38),(180,240))
 render('kettle','pump',0,(-1.093,1.093),(.89,2.88),(137,125),(35,54,41))
 im=draw('wheel',0,0,300,300,limits=(-2.79,2.79,-2.79,2.79))
 base=resize(s.crop((650,344,1018,400)),300,300)
 u,v=np.mgrid[-1:1:300j,-1:1:300j];r=np.sqrt(u*u+v*v)
 hub=np.asarray(resize(s.crop((125,941,203,1019)),300,300))
 tex=np.asarray(base).copy()
 tex[r>.698]=[61,54,58]
 mask=(r>.82)|(r<.216)
 tex[mask]=np.asarray(im)[:,:,:3][mask]
 ext=(np.asarray(im)[:,:,3]<192)&(r>.82)
 tex[ext]=[70,60,61]
 pack(s,'wheel',Image.fromarray(tex))
 for k,t in [('farcu','copper'),('farbeam','oak'),('farrock','stone')]:
  x,y,w,h=areas[t];pack(s,k,s.crop((x+6,y+6,x+w-6,y+h-6)))
 cu=resize(s.crop((741,6,1017,242)),120,180)
 cu.paste(resize(s.crop((621,844,695,926)),120,46))
 pack(s,'farcu',cu)
 im=Image.new('RGB',(128,224))
 im.paste(resize(s.crop((421,6,729,329)),128,176))
 im.paste(resize(s.crop((709,848,793,920)),128,48),(0,176));pack(s,'farrock',im)
 s.save('tmp/packed.png');save(s)
 # embed exactly the same recompressed bytes in each level
 for file in Path('out').glob('*.glb'):
  v,f,q,j,d=read(file)
  tail=j['bufferViews'][j['images'][0]['bufferView']];jpg=Path('tmp/set.jpg').read_bytes()
  raw=d[:tail['byteOffset']]+jpg;tail['byteLength']=len(jpg)
  j['buffers'][0]['byteLength']=len(raw)
  hd=json.dumps(j,separators=(',',':')).encode()
  hd+=b' '*(-len(hd)%4);raw+=b'\0'*(-len(raw)%4)
  file.write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(hd)+len(raw),len(hd),0x4e4f534a)+hd+struct.pack('<II',len(raw),0x004e4942)+raw)
def sheet():
 from verify import verify
 lines=verify()
 rows=[
 ('house-a',490,[(28,14),(-151,13)]),
 ('house-b',442,[(23,14),(-149,14)]),
 ('winder',692,[(21,11),(-142,14)]),
 ('wheel',389,[(15,9),(-146,19)]),
 ('pump',466,[(42,19),(-128,20)]),
 ('beam',399,[(69,17),(-112,14)])]
 top=164
 H=top+sum(h for k,h,a in rows)+43
 bg=Image.new('RGB',(1600,H),'#faf3e5');g=ImageDraw.Draw(bg)
 ink='#253d46';brown='#865433';teal='#436763';line='#c6bba4'
 def typeat(x,y,text,face,sz,col,align='lm'):
  g.text((x,y),text,fill=col,font=ImageFont.truetype(face,sz),anchor=align)
 def title(x,y,text):typeat(x,y,text,'Georgia.ttf',27,ink)
 def label(x,y,text,sz=17,col=brown,align='lm'):typeat(x,y,text,'Avenir Next.ttc',sz,col,align)
 badge=Image.open('moor.jpg').crop((637,636,1237,1236))
 mask=Image.new('L',badge.size);ImageDraw.Draw(mask).ellipse((0,0,599,599),255)
 bg.paste(resize(badge,84,84),(55,39),resize(mask,84,84))
 typeat(163,76,'Slatemoor','Georgia.ttf',75,ink)
 label(1546,62,'II    /    THE QUARRY VILLAGE',23,teal,'rm')
 typeat(1546,104,'Unlit models    ·    One shared 1024 × 1024 texture','Georgia Italic.ttf',23,brown,'rm')
 def view(k,an,x,y,w,h,ss):
  isfloor=k.split('-')[0] not in ('wheel','beam')
  im=draw(k,*an,w,h,ss=ss,ground=isfloor)
  if isfloor:
   # a soft contact trace on the presentation ground
   alpha=np.array(im.getchannel('A'));base=np.zeros_like(alpha)
   ys,xs=np.nonzero(alpha>127)
   if len(xs):
    depth=np.full(w,-1);np.maximum.at(depth,xs,ys)
    yy,xx=np.mgrid[:h,:w]
    base=np.exp(-((yy-depth[None,:])/max(1,h*.029))**2)*100*(depth[None,:]>.46*h)
    blur=Image.fromarray(base.astype('uint8')).filter(ImageFilter.GaussianBlur(max(2,h*.014)))
    bg.paste('#9b7054',(x+3,y+2,x+w+3,y+h+2),blur)
  bg.paste(im,(x,y),im)
 y=top
 counts={n:t for n,t,c in lines}
 for i,(k,h,angles) in enumerate(rows):
  g.line((53,y,1547,y),fill=line,width=2);g.line((53,y,92,y),fill=brown,width=3)
  label(55,y+36,f'{i+1:02}',20);title(104,y+34,'m2-'+k)
  label(1165,y+36,f'{counts[k]:,} triangles',18,teal,'rm')
  vw=554;xc=[48,623]
  for j,an in enumerate(angles):view(k,an,xc[j],y+54,vw,h-71,3)
  g.line((1196,y+24,1196,y+h-24),fill='#dacdb4',width=1)
  if k!='beam':
   L=k+'-far'
   title(1224,y+34,'m2-'+L)
   label(1226,y+70,f'{counts[L]} triangles',17,teal)
   hh=(h-105)//2
   for j,an in enumerate(angles):view(L,an,1228,y+89+hh*j,308,hh-3,4)
  else:
   title(1224,y+34,'Shared paint')
   im=resize(Image.open('tmp/set.jpg'),298,298)
   bg.paste(im,(1232,y+69))
  y+=h
 g.line((53,y,1547,y),fill=line,width=2)
 bg.save('out/sheet.png')
 resize(bg,840,int(bg.height*840/1600)).save('tmp/layout.png')
 notes=['# Slatemoor','', 'Each GLB embeds the same 1024 × 1024 JPEG, with 5 px of painted padding on each side of each trim. All use mesh `hard` and material `set`. The sheet shows the models at ground level.', '', '| Model | Triangles | Shells |','|---|---:|---:|']
 for name,tr,num in lines:notes.append(f'| m2-{name} | {tr:,} | {num} |')
 notes+=['','Shells count connected surfaces after welding coincident positions across UV and normal splits. Each distant model has one closed shell. Near foundations are open underneath.', '', 'The longhouse reference omitted the stable door and bench. I put the stable entrance left of the house door and the bench between the front windows.', '', 'The far wheel loses the curve of its spokes and the pump loses its separate outlet. The slate pattern repeats most visibly on the longhouse. I checked the switch in still renders. It still needs a moving-camera check in the game.']
 Path('out/notes.md').write_text('\n'.join(notes)+'\n')
if __name__=='__main__':
 for k in sys.argv[1:]:
  if k=='bake':bake()
  elif k=='sheet':sheet()
  else:review(k)
