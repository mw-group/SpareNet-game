"""Printed proof. Orthographic turntable, perspective value tests, IK studies & actual clips.
Only the seven range tests and the barrel diameter check use unpublished control poses.
"""
from readback import *
from PIL import ImageFont,ImageDraw,ImageFilter
from pixels import image
W=1600;H=2620
paper=(220,216,207);coal=(34,33,31);grey=(161,158,151)
page=Image.new('RGB',(W,H),paper)
pen=ImageDraw.Draw(page)
def font(sz,kind='sans'):
 return ImageFont.truetype({'sans':'Avenir.ttc','title':'Baskerville.ttc','bold':'Avenir Next.ttc','num':'Menlo.ttc'}[kind],sz)
def txt(x,y,s,size=16,fill=coal,kind='sans',anc='lm'):
 pen.text((x,y),s,fill=fill,font=font(size,kind),anchor=anc)
def rect(x,y,w,h,fill):pen.rectangle((x,y,x+w-1,y+h-1),fill)
def bar(y,left,right):
 rect(0,y,W,42,coal)
 txt(29,y+21,left,17,paper,'bold')
 txt(W-29,y+21,right,15,paper,'num','rm')
def cap(x,y,title):txt(x,y,title,14,coal,'num','mm')
def shadow(x,y,r,fl=.155):
 w=int(r*2.8);h=int(r*.48)+1
 V,U=np.mgrid[-h:h,-w:w]
 a=np.exp(-((U/r)**2+(V/(r*.145))**2)*.92)
 layer=Image.fromarray((a*fl*255).astype('uint8'))
 page.paste((17,16,15),(int(x)-w,int(y)-h,int(x)+w,int(y)+h),layer)
def render(scene,box,angle=0,el=0,px=None,mid=None,dist=None,sil=False,shade=True,align=.5,pad=8,aa=3):
 x,y,w,h=box
 P,F,uv=scene
 mat=rot(Z,angle)@rot(X,-el)
 if mid is None:
  Q=P@mat
  lo=Q.min(0);hi=Q.max(0)
  if px is None:px=min((w-2*pad)/(hi[0]-lo[0]),(h-2*pad)/(hi[2]-lo[2]))
  mid=mat@((lo+hi)/2)
 if shade and not sil:
  delta=-mid@mat
  cy=delta[2] if not dist else delta[2]*dist/(dist+delta[1])
  shadow(x+w*.5+px*delta[0],y+h*.5-px*cy,px*1.12)
 A=image(P,F,uv,atlas,(aa*w,aa*h),angle,el,aa*px,mid,dist)
 mask=Image.fromarray(((A>=0)*255).astype('uint8')).resize((w,h),Image.Resampling.LANCZOS)
 if sil:im=(7,7,7)
 else:
  # coverage-weighted downsample keeps light and ink fringes on the mesh
  c=Image.fromarray(np.maximum(A,0)).resize((w,h),Image.Resampling.LANCZOS)
  d=np.array(c)*255/np.maximum(1,np.asarray(mask))
  im=Image.fromarray(d.clip(0,255).astype('uint8')).convert('RGB')
 page.paste(im,(x,y,x+w,y+h),mask)
def traveller(x,base,h,colour):
 # adult, 7.6 heads high. only an outline
 path=[(0,0),(3.1,.8),(4.6,3),(4.4,8),(3,11),(3,13.2),(10.4,16),(12.6,20),(13.7,30),(15,35),(15.8,42),(17.4,47),(16,51),(14.4,51),(13.7,46),(12.6,44),(12.8,41),(10.5,35),(9.4,28),(8.5,37.5),(9.5,46),(8.5,60),(7.4,69),(8,76),(6.1,91),(6.8,95),(9,97.6),(8.7,99.6),(2.5,99.8),(2.2,95.5),(2.9,91),(1.8,78),(2.1,69),(1.4,66),(0,51.4)]
 path=path+[(-x,y) for x,y in path[-2::-1]]
 L=5;w=int(h*.44)+4
 a=Image.new('L',(L*w,L*(h+4)))
 ImageDraw.Draw(a).line([(L*(w*.5+u*h*.01),L*(2+v*h*.01)) for u,v in path],fill=255,width=6,joint='curve')
 page.paste(colour,(x-w//2,base-h-2,x-w//2+w,base+2),a.resize((w,h+4),Image.Resampling.LANCZOS))
rect(0,0,W,87,coal)
txt(29,43,'THE ROPE-GATHERER',45,(241,237,228),'title')
txt(1571,33,'THE HIGH PAN     /     LOWEST HALL',19,paper,'bold','rm')
txt(1571,61,'3.7 M   ·   6,039 TRIANGLES   ·   UNLIT',14,paper,'num','rm')
# First row at a shared scale, with the high line continuing up to the header
main=frame()
for x,w,a,lab in [(2,435,0,'FRONT'),(437,303,90,'LEFT PROFILE'),(740,440,180,'BACK'),(1180,420,-38,'THREE QUARTERS')]:
 Q=main[0]@rot(Z,a);u=.5*(Q[:,0].min()+Q[:,0].max())
 render(main,(x,87,w,357),a,2,79,rot(Z,a)@v(u,0,2.084))
 cap(x+w//2,463,lab)
# detail plates
rect(0,486,W,262,(141,137,131))
for i,(a,point,scale) in enumerate([(0,eye,303),(171,v(0,.96,2.695),211),(13,v(-2.055,-1.16,.52),230)]):
 x=[0,538,1110][i];w=[536,570,490][i]
 render(frame('sits',8),(x,486,w,262),a,6,scale,point,shade=False)
 if i:rect(x-2,486,2,262,coal)
bar(748,'THE HALL     /     VALUE STUDY','RANGE FROM DRUM RIM    /    EYE LEVEL & TRAVELLER   1.8 M')
# Same focal length for 3 m and 10 m. Both distances measured to near edge of the drum.
for i,(bg,fg) in enumerate([((0,0,0),(193,191,187)),((128,128,128),(226,224,217)),((247,245,239),(72,71,68))]):
 x=round(1600*i/3);w=round(1600*(i+1)/3)-x
 rect(x,790,w,418,bg)
 for j,(dist,yy,hh) in enumerate([(3,812,261),(10,1090,96)]):
  distance=dist
  dist+=1.10
  px=120/dist
  for k,a in enumerate([0,180]):
   xx=x+k*266
   P=main[0]@rot(Z,a)
   U=P[:,0]*dist/(P[:,1]+dist)
   V=(P[:,2]-1.8)*dist/(P[:,1]+dist)
   # Offset the film back, keeping camera on axis
   S=4
   qw,qh=234,hh
   cx=qw/2-px*(U.min()+U.max())/2
   cy=hh/2+px*(V.min()+V.max())/2
   pos=np.stack([S*(cx+px*U),S*(cy-px*V),1/(dist+P[:,1]),1/(dist+P[:,1])],axis=1)
   from pixels import draw,f32
   D=np.full((hh*S,qw*S),-100,'f');out=np.full_like(D,-1)
   draw(pos,main[1],D,None,out,f32(main[2]),f32(atlas))
   im=Image.fromarray(np.where(out<0,0,np.clip(out,0,255)).astype('uint8'))
   alpha=Image.fromarray(((out>=0)*255).astype('uint8'))
   im.putalpha(alpha);im=im.resize((qw,hh),Image.Resampling.LANCZOS)
   page.paste(im.convert('L'),(xx,yy),im.getchannel('A'))
   bottom=int(yy+cy+1.8*px)
   traveller(xx+int(cx+px*U.max()+17),bottom,round(1.8*px),(163,163,163) if i==0 else (57,57,57) if i==1 else (114,114,114))
   if not j:txt(xx+126,805,'FRONT' if k==0 else 'BACK',13,fg,'num','mm')
  txt(x+w//2,yy+hh,('%d M'%distance),14,fg,'num','mm')
rect(0,1208,W,172,(230,226,217))
for j,a in enumerate((0,45,90,135,180,-42)):
 render(frame('sits',0,False),(11+j*263,1208,265,172),a,0,sil=True,pad=15)
bar(1380,'ARTICULATION     /     RANGE OF MOTION','IK   ·   BUNDLE HIDDEN')
# Range plates are the GLB skin evaluated with the optional stress controls.
for i,(name,label,a,el) in enumerate([
 ('draw','WIND BACK',-29,10),('cast','CAST   /   4.5 M',-68,5),('haul','HAND OVER HAND',29,6),('reach','REACH',-8,4),
 ('strike','FLOOR STRIKE',59,8),('tie','TIE   /   180°',204,9),('slump','PALMS UP',-22,13),('diameter','SPOOLS   /   0.80   ·   1.15',-10,10)]):
 x=(i%4)*400;y=1422+(i//4)*313
 if name=='diameter':
  r=bind();p=bind()
  p.arm('R',WR,PR,DR,TR,roll=12,thick=.8)
  p.arm('L',WL,PL,DL,TL,roll=-12,thick=1.15)
  scene=(deform(m,transforms(p,r)),m.f,m.uv)
 else:scene=frame(name,0,False)
 render(scene,(x,y,400,270),a,el,pad=16)
 cap(x+200,y+285,label)
 if i==3:rect(0,y+311,W,1,(159,156,147))
bar(2048,'MOTION     /     30 FPS','10 SAMPLES PER LOOP    ·    LINEAR KEYS')
for i,(n,length0) in enumerate(duration.items()):
 y=2090+i*176
 rect(0,y,W,176,[(192,189,181),(206,203,195),(186,183,176)][i])
 txt(24,y+18,n,19,coal,'bold')
 txt(1573,y+18,['4.0 S    /    120 FRAMES','2.6 S    /     78 FRAMES','2.0 S    /     60 FRAMES    /    +90° GAME TURN'][i],14,coal,'num','rm')
 for k,t in enumerate(np.round(np.arange(10)*length0/10).astype(int)):
  scene=frame(n,t,True,i==2)
  a=[-8,30,0][i]
  mid=rot(Z,a)@v([-.18,-.45,0][i],0,2.265)
  render(scene,(k*160,y+33,160,136),a,4,[26,28,24.5][i],mid)
 rect(0,y+175,W,1,(127,124,118))
rect(0,H-2,W,2,coal)
page.save('out/sheet.png')
page.resize((1000,round(H*1000/W)),Image.Resampling.LANCZOS).save('tmp/review.png')
