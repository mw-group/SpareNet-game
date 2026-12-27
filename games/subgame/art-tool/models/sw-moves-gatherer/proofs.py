from motion import *
from PIL import Image,ImageDraw,ImageFont
import io
sys.path.insert(0,'refs')
from pixels import draw,f32
sys.path.pop(0)
atlas=f32(Image.open(io.BytesIO(original.view(6))).convert('L'))
F=np.vstack([m.f,b.f+len(m.p)])
uv=f32(np.vstack([m.uv,b.uv]))
def geometry(D):
 return np.vstack([deform(m,D),deform(b,D)])
def art(P,w,h,angle=0,tilt=0,scale=None,aim=None,dist=0,sil=False,aa=2,ids=False):
 R=rz(angle)@rot(X,-tilt)
 Q=P@R
 if aim is None:
  lo=Q.min(0);hi=Q.max(0);center=(lo+hi)*.5
  if scale is None:scale=min((w-8)/(hi[0]-lo[0]),(h-8)/(hi[2]-lo[2]))
  Q-=center
 else:Q-=aim@R
 x,y,z=Q.T
 if dist:d=1/np.maximum(.01,y+dist);sc=d*dist*scale
 else:d=-y;sc=scale
 pp=np.stack([aa*(w*.5+x*sc),aa*(h*.5-z*sc),d,d if dist else np.ones(len(x))],1)
 dep=np.full((h*aa,w*aa),-100,'f')
 if ids:
  idx=np.full_like(dep,-1,dtype='i')
  draw(pp,F,dep,idx);return idx
 out=np.full_like(dep,-1)
 draw(pp,F,dep,None,out,uv,atlas)
 a=Image.fromarray(((out>=0)*255).astype('uint8'))
 c=Image.fromarray(np.maximum(out,0).astype('uint8') if not sil else np.full_like(out,13,dtype='uint8'))
 c.putalpha(a)
 return c.resize((w,h),Image.Resampling.LANCZOS)
def paste(page,img,x,y):
 page.paste(img.convert('RGB'),(x,y),img.getchannel('A'))
def txt(page,x,y,text,sz=14,fill='#292826',face='Menlo.ttc',anchor='lm'):
 ImageDraw.Draw(page).text((x,y),text,font=ImageFont.truetype(face,sz),anchor=anchor,fill=fill)
def strips(data,tag):
 for a,e,lab in [(0,0,'front'),(-90,0,'side'),(-9,22,'hero')]:
  w,h=190,171
  page=Image.new('RGB',(w*12,(h+22)*9),'#d8d4c9')
  for j,(n,L) in enumerate(duration.items()):
   y=j*(h+22)
   ImageDraw.Draw(page).rectangle((0,y,page.width,y+21),fill='#3e4143')
   txt(page,6,y+11,n,14,'#ffffff')
   for i,t in enumerate(np.round(np.linspace(0,L,12)).astype(int)):
    P=geometry(data[n][t]);x=i*w
    z=3.0 if not e else 2.12
    dist=9.2 if e else 0
    scale=21.7 if e else 25.7
    if n in ('spool','spool2','unwind'):scale*=.71
    if e:scale*=.71
    if a==-90:scale*=.81
    image=art(P,w,h,a,e,scale,v(0,-.52,z),dist)
    paste(page,image,x,y+22)
    txt(page,x+w-8,y+11,'%02d'%t,12,'#d6d6d6',anchor='rm')
    if e:
     # Projection of a 1.8 m player standing 2.5 m downstage.
     pts=np.array([[0,-2.5,0],[0,-2.5,1.8]])-v(0,-.52,z)
     X0,Y0,Z0=(pts@rz(a)@rot(X,-e)).T;sc=scale*dist/(dist+Y0)
     xx=x+w/2+sc*X0;yy=y+22+h/2-sc*Z0
     mark=ImageDraw.Draw(page);u=int(xx[1]);v0=int(yy[1]);d=int(yy[0]-yy[1])
     mark.line([(u,v0),(u,v0+d)],fill='#927564',width=2)
     mark.ellipse((u-3,v0,u+3,v0+6),outline='#927564')
     mark.line((u-6,v0+9,u+6,v0+9),fill='#927564',width=2)
  page.save('tmp/'+tag+lab+'.png')
 poses=[('notice',0),*[(n,t) for n,(_,t) in warnings.items()]]
 page=Image.new('RGB',(8*245,3*243),'#dedcd5')
 for i,(n,t) in enumerate(poses):
  for j,(a,e) in enumerate([(0,0),(0,0),(-72,8)]):
   P=geometry(data[n][t]);x=i*245;y=243*j
   if n in ("spool","spool2"):P=P.copy();P[:,0]+= 1.18 if n=="spool" else -1.18
   im=art(P,245,220,a,e,30,v(0,0,3.16),0,j==0,3)
   paste(page,im,x,y)
   txt(page,x+122,y+229,n if i else 'sits',16,anchor='mm')
 page.save('tmp/'+tag+'black.png')
def detail(data,items,tag,cols=4,size=416):
 page=Image.new('RGB',(cols*size,(size+20)*((len(items)+cols-1)//cols)),'#bab8b3')
 for j,(n,t,a,e) in enumerate(items):
  P=geometry(data[n][t]);x=j%cols*size;y=j//cols*(size+20)
  paste(page,art(P,size,size,a,e,aa=2),x,y)
  txt(page,x+12,y+size+7,'%s    %s    /   %s'%(n,t,a),15)
 page.save('tmp/'+tag+'.png')
if __name__=='__main__':
 data=np.load('tmp/keys.npz')
 strips(data,sys.argv[1] if len(sys.argv)>1 else '')
