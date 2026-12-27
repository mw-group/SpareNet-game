"""Typeset and render a single, self-contained motion chart from the shipped GLB."""
from subframe import *
from PIL import ImageFilter
W=1600
ink='#192329';dark='#26333a';ivory='#edeae1';fawn='#d8d5cb';ochre='#ae4626';gold='#f7b479'
row=205;start=852;H=start+9*row+56
page=Image.new('RGB',(W,H),ivory)
pen=ImageDraw.Draw(page)
file=File(output)
def picture(n,t):
 return geometry(sample_gltf(file,n,[t])[0])
def box(x,y,w,h,color):
 pen.rectangle([x,y,x+w-1,y+h-1],fill=color)
def printat(x,y,text,sz=16,c=ink,kind='mono',anch='lm'):
 name,idx={'mono':('Menlo.ttc',0),'title':('Baskerville.ttc',4),'head':('Avenir Next.ttc',0),'light':('Avenir Next.ttc',5),'ital':('Baskerville.ttc',2)}[kind]
 font=ImageFont.truetype(name,sz,index=idx)
 pen.text((x,y),text,font=font,anchor=anch,fill=c)
def shade(x,y,r):
 w=int(r*2+4);h=int(.48*r+4)
 dy,dx=np.mgrid[-h:h,-w:w]
 alpha=Image.fromarray((np.exp(-((dx/r)**2+(dy/(r*.142))**2))*61).astype('uint8'))
 page.paste((22,18,15),(int(x)-w,int(y)-h,int(x)+w,int(y)+h),alpha)
def drawscene(P,box0,a=0,e=0,scale=None,z=2.94,off=None,sil=False,shadow=True,aa=4):
 x,y,w,h=box0
 basis=rz(a)@rot(X,-e);Q=P@basis
 if off is None:off=(Q[:,0].min()+Q[:,0].max())*.5
 if scale is None:scale=min((w-10)/np.ptp(Q[:,0]),(h-10)/(2*max(z,Q[:,2].max()-z)))
 if shadow and not sil:shade(x+w*.5-scale*off,y+h*.5+scale*z,scale*1.13)
 im=art(P,w,h,a,e,scale,basis@v(off,0,z),sil=sil,aa=aa)
 paste(page,im,x,y)
# Running head
box(0,0,W,103,ink)
printat(36,51,'The Rope-Gatherer',64,ivory,'title')
printat(1563,38,'BOSS MOTIONS     /     01 – 09',23,ivory,'head','rm')
printat(1562,73,'3.70 M     •     30 FPS     •     UNLIT',16,gold,'mono','rm')
# Hero frame, knot and small rotations
box(0,103,638,410,'#cbc6b8')
drawscene(picture('lash',32),(0,103,638,385),-11,2,77,2.31)
printat(26,488,'07    /    lash',16,ink,'mono')
printat(611,488,'F 032',16,ink,'mono','rm')
box(639,103,379,410,'#afa999')
P=picture('notice',36)
mid=place(sample_gltf(file,'notice',[36])[0],'eye')
paste(page,art(P,379,410,0,1,332,mid+Z*.022,aa=3),639,103)
box(1019,103,581,410,'#e4e0d6')
main=picture('notice',0)
for i,(angle,title) in enumerate([(0,'FRONT'),(90,'SIDE'),(180,'BACK'),(-38,'THREE QUARTERS')]):
 x=1020+290*(i%2);y=103+205*(i//2)
 drawscene(main,(x,y,290,176),angle,2,28,3.02)
 printat(x+145,y+189,title,14,ink,'mono','mm')
# Shape comparison at a common scale
box(0,513,W,46,dark)
printat(30,536,'HELD WARNINGS',18,ivory,'head')
printat(1570,536,'FRONT    /    COMMON SCALE',15,gold,'mono','rm')
box(0,559,W,230,'#dfdbd0')
marks=[('notice',0),('noose',36),('press',26),('spool',33),('spool2',33),('lash',34),('unwind',35),('tether',16)]
for i,(n,t) in enumerate(marks):
 x=200*i
 drawscene(picture(n,t),(x,559,200,182),0,0,26.3,3.06,sil=True)
 printat(x+100,758,n if i else 'sits',17,ink,'mono','mm')
box(0,789,W,63,ink)
printat(30,820,'ACTION STRIPS',19,ivory,'head')
printat(1570,820,'12 EVEN SAMPLES PER ACTION     /     TIME IN SECONDS',15,gold,'mono','rm')
views=[(-14,4),(-53,5),(-10,4),(50,4),(6,13),(-6,14),(-58,3),(2,18),(-43,6)]
events=['','RELEASE  1.30      HAUL  1.90 – 3.30','FROM  noose  2.60','HIT  0.95 – 1.02','HIT  1.15 – 1.42','HIT  1.15 – 1.42','HIT  1.20 – 1.26','HIT  1.25 – 1.45','RELEASE  1.05']
for j,(n,L) in enumerate(duration.items()):
 y=start+row*j
 bg=['#f1ede4','#e2dfd6'][j%2]
 box(0,y,W,row,bg)
 printat(28,y+26,'%02d'%(j+1),18,ochre,'mono')
 printat(80,y+24,n,25,ink,'head')
 printat(258,y+26,'%03d F     %0.2f S'%(L,L/30),15,ink)
 printat(1570,y+26,events[j],16,ochre,'mono','rm')
 box(28,y+47,W-56,1,'#b2afa6')
 a,e=views[j];r=rz(a)@rot(X,-e)
 samples=sample_gltf(file,n,np.linspace(0,L,12))
 P=[geometry(s) for s in samples]
 Q=np.array([p@r for p in P]);lo=Q[:,:,0].min();hi=Q[:,:,0].max()
 top=Q[:,:,2].max();bottom=Q[:,:,2].min()
 centers=np.array([.5*(q[:,0].min()+q[:,0].max()) for q in Q])
 # Fix camera and floor within the clip, allowing only enough pan
 # to keep the outstretched arm inside its column.
 s=min(124/np.max(np.ptp(Q[:,:,0],axis=1)),140/(top-bottom))
 if n=='notice':s=min(126/np.max(np.ptp(Q[:,:,0],axis=1)),30.5)
 if n in ['tether','spool','spool2','unwind','lash']:s=min(124/np.max(np.ptp(Q[:,:,0],axis=1)),25)
 z=min((top+bottom)/2,69/s+bottom)
 for i,p in enumerate(P):
  x=15+i*131
  offset=np.clip((hi+lo)*.5,Q[i,:,0].max()-63/s,Q[i,:,0].min()+63/s)
  drawscene(p,(x,y+51,130,150),a,e,s,z,offset,aa=5)
  box(x+65,y+45,1,6,'#8a867a')
 if n in contacts:
  a1,b1=contacts[n]
  x1=80+int(a1*1441/L);x2=80+int(b1*1441/L)
  box(x1-2,y+45,max(5,4+x2-x1),5,ochre)
 box(0,y+row-1,W,1,'#b6b2a8')
box(0,H-56,W,56,dark)
printat(30,H-28,'SW   /   GATHERER',16,gold,'mono')
printat(1570,H-28,'6,039 TRIANGLES      •      28 BONES      •      1,024 × 1,024',15,ivory,'mono','rm')
page.save('out/sheet.png')
page.resize((1000,round(H*1000/W)),Image.Resampling.LANCZOS).save('tmp/plate.png')
