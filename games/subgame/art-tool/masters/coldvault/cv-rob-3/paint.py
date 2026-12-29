import numpy as np, pickle,os,sys
from PIL import Image
from sculpt import unit
from surface import differential
from numpy import sin,cos,pi,exp,abs,maximum,minimum,sqrt
G=pickle.load(open('tmp/bake.bin','rb'))
I={name:np.asarray(Image.open(name+'.png').convert('RGB'),np.float32) for name in ['face','profile','skin','vest','cloth']}
rng=np.random.default_rng(78)
def c(x):return np.clip(x,0,1)
def e(x):
 x=c(x);return x*x*(3-2*x)
def ga(x,r):return exp(-((x/r)**2))
def alt(a,b,k):return a+(np.asarray(b,dtype=np.float32)-a)*k[...,None]
def add(x):return np.asarray(x)[...,None]
def bil(A,X,Y):
 h,w=A.shape[:2]
 x=np.clip(X,0,w-1.001);y=np.clip(Y,0,h-1.001)
 i=x.astype(np.int32);j=y.astype(np.int32)
 dx=(x-i).astype('f');dy=(y-j).astype('f')
 if len(A.shape)==3:dx,dy=add(dx),add(dy)
 a=A[j,i]*(1-dx)+A[j,i+1]*dx
 b=A[j+1,i]*(1-dx)+A[j+1,i+1]*dx
 return a+(b-a)*dy
def tile(x):return 1-abs(x%2-1)
def fabric(index,x,y,scale=200):
 return bil(I['cloth'],15+599*tile(x/scale)+625*(index%2),15+599*tile(y/scale)+625*(index//2))
def rnd(u):return np.sin(u*945.13)*.5+.5
def stitch(d,s,r=1):
 # stitched rolled cloth edge with recessed needle holes and thread lift
 k=abs(d);w=ga(k,r*1.1)
 a=ga(k-3*r,1.35*r)
 thread=ga(k-3*r,.64*r)*e(1.2+cos(2*pi*s/5.7))
 return -48*w+14*a-8*ga(k,4*r)+39*thread, -1.1*w+.6*a+.28*thread
def color(g,U,V,X,Y,Z,i,j,nm):
 tag=g['name'];S=g['w']*U;T=g['h']*V
 ax=abs(X)
 grain=rng.standard_normal(Z.shape,dtype=np.float32)
 fine=grain*2
 rough=.74;metal=0.;H=0.;shade=0.;strength=.006
 dirt=(.46*sin(.039*Z+.026*X)+.35*cos(.081*X+.053*Y+sin(.09*Z))+.24*sin(.125*Z-.058*Y+cos(.065*X))+.2*cos(.31*S+sin(.18*T)))
 if tag=='portrait':
  # align study to the brow and philtrum. Blend at the temples into profile hair
  u=632+5.47*X
  v=470+(1643-Z)*5.45
  u+=1.3*sin((Z-1590)*.103)
  v=maximum(256,v)
  # avoid the gray edge of the scan by dissolving into a second swatch of beard
  v=minimum(v,1230)
  u=np.clip(u,188,1063)
  P=bil(I['face'],u,v)
  sx=801+Y*4.78
  sy=516+(1643-Z)*5.
  B=bil(I['profile'],np.clip(sx,320,790),np.clip(sy,342,1030))
  side=e((ax-55)/21)*e((Y+97)/38)
  P=alt(P,B,side)
  beard=bil(I['face'],289+682*tile(.5+X/113+Y/222),951+146*tile((Z-1501)/32+Y/61))
  hair=bil(I['profile'],975+82*tile((X+Y)/24),643+188*tile((Z+Y*.5)/47))
  P=alt(P,beard,e((Y+65)/44)*e((1605-Z)/37))
  P=alt(P,hair,e((Y+44)/39))
  patch=bil(I['face'],np.where(X<0,179,705)+373*tile((Y+X*.22)/87+Z*.00129),904+209*tile((Z-.12*X)/45.5))
  P=alt(P,patch,e((v+2.79*ax-1130)/72))
  P=alt(P,hair,e((Z-1643)/35)*e((ax-47)/23))
  P=alt(P,patch,e((1548-Z)/24)*e((Y+125)/33))
  P=alt(P,patch,e((1513-Z)/15))
  shade=-7*e((Z-1665)/16)
  eyes=ga(ax-31,14)*ga(Z-1643,5)
  rough=.595-.37*eyes+.268*e((1597-Z)/32)+e((Y+54)/39)*.2
  P=P*[.90,.91,.91]+add(2.8*grain)
  strength=.00145;fine=0
  H+=.058*sin(1.22*X+.18*Z+sin(.53*Y))*e((1599-Z)/30)
 elif tag=='ear':
  P=bil(I['profile'],829+4.51*Y,655-4.49*(Z-1618))*[.88,.89,.91]
  strength=.003;rough=.58
 elif tag=='wool':
  P=fabric(2,U*57*14,T,167)*[.83,.79,.75]
  r=cos(U*59*2*pi+.1*sin(V*26));H=.22*r
  shade=14*r+6*sin(77*U+cos(5*V))-28*ga(j-6.6,.44)-27*ga(j,.7)
  strength=.0034;rough=.9
 elif tag in ('skin','digit','thumb','palm'):
  P=bil(I['skin'],19+1212*tile(S/357+X*.00074),19+1212*tile(T/416+Y*.00081))
  shade=3*dirt-12*ga(Z-1185,26)-7*ga(Z-943,6)
  P=P*[.898,.987,1.044]+[0,2,3]
  P=alt(P,np.array([177,115,87]),.19+.28*e((978-Z)/68))
  if tag=='skin':
   # warmer skin at tendons and joints
   shade+=12*cos(U*2*pi+.21)*ga(Z-1279,51)+9*sin(U*4*pi)*ga(Z-1086,77)
   shade-=13*ga(Z-1297+19*sin(U*6.28),12)*ga(U-.25,.27)
   shade-=11*ga(Z-1189-9*sin(U*6.28),8)
  if tag=='palm':
   shade+=9*sin(31*U+V)*e((Z-849)/31)
   shade-=9*ga(Z-942-7*cos(U*4*pi),2)
  if tag=='digit':
   shade+=8*sin(U*pi*2-1.1)
   shade-=23*(ga(V-.4,.016)+ga(V-.767,.019))
  if tag!='skin':P=alt(P,P*[1.04,.93,.88],c((950-Z)/100))
  if tag in ('digit','thumb'):
   nail=1-e(((((U-(.67 if tag=='digit' else .46))/.118)**4+((V-.845)/.099)**4)**.25-.83)*6)
   P=alt(P,np.array([193,141,117])+add(14*(V-.84)+grain*3),nail*.88)
   H=.48*nail;shade-=24*ga(nail-.49,.22)
   shade-=25*(ga(V-.51,.009)+ga(V-.77,.01))*(.45+.5*sin(U*2*pi))
  if tag=='skin':
   d=S-30*sin(T*.021)-15*sin(T*.034)-402
   H+=.8*ga(d,2)*ga(Z-1064,83);shade-=7*ga(d,2)*ga(Z-1064,92)
  strength=.0032;rough=.6
 elif tag=='vest':
  # quilt lines follow the compressed baffles. Vary panel grain across torso
  y=(Z-999+5*sin(7*U*2*pi+.005*Z)+1.3*dirt)/65
  x=U*14+.011*dirt+.025*sin(.03*Z)
  P=bil(I['vest'],6+1240*tile(x/4),6+1240*tile(y/4))
  P=P*[.78,.808,.85]+[5,4,3]
  d=minimum(abs((y+.5)%1-.5)*65,abs((x+.5)%1-.5)*79)
  shade,H=stitch(d,S+T,.82)
  shade+=dirt*7-15*ga(d,6)-36*ga(j-4.4,.45)
  H+=-1.5*ga(d,4)
  gap=abs(i-24)
  under=fabric(3,X,Z,161)*.52
  under=alt(under,fabric(1,S,T,163)*.53,e((1042-Z)/10))
  m=1-e((gap-.78)*6)
  P=alt(P,under*.78,m)
  shade=shade*(1-m)+m*dirt*6
  H=H*(1-m)
  shade-=29*ga(gap-.84,.14)
  shade+=16*ga(gap-1.3,.05)*e(1+sin(T*1.05))
  H+=.5*ga(gap-1.29,.08)
  rough=.8
 elif tag in ('flap','binding','trim'):
  P=bil(I['vest'],80+202*tile(S/90),327+277*tile(T/98))*[.73,.75,.8]
  d=minimum(T,g['h']-T) if tag!='flap' else T-17
  shade,H=stitch(d-4,S,.73)
  if tag=='trim':
   teeth=e(cos(T*1.74)*2+.65)*ga(U-.55,.11)
   shade+=103*teeth;H+=teeth*.8;rough-=.29*teeth;metal=.68*teeth
 elif tag=='scarf':
  P=fabric(3,S+.4*T,T,252)*.91
  shade,H=stitch(T-12,S,.8);rough=.84
  shade+=5*dirt+12*ga(T-24,1.5)
 elif tag in ('seat','pants','gusset','lid'):
  P=fabric(0,S+31*sin(.004*Z),T+12*sin(.018*X),279)*[.94,.96,.98]
  P=P*.81+[12,10,9]
  shade=5*dirt+8*ga(Z-545,66)+9*ga(Z-230,55)
  if tag in ('seat','pants'):
   # continue the grain and distressed dye through the yoke seam
   A=fabric(0,X+.24*Y,Z+9*sin(X*.027),278)
   A=alt(A,fabric(0,Y-.16*X,Z+5*sin(.04*Y),278),e((ax-128)/61))
   P=alt(P,A*[.74,.76,.78]+[11,10,9],e((Z-691)/109))
   shade=shade*(1-e((Z-710)/95))
  if tag=='pants':
   # double flat-felled seams on each side of the leg
   d=abs(((U-.375+.25-e((Z-608)/221)*.125)%.5)-.25)*535
   d=minimum(d,abs(Z-596-.12*Y+.12*(ax-115)))
   d=minimum(d,abs(Z-455+.17*Y+.09*(ax-126)))
   d=minimum(d,abs(Z-218))
   shade+=10*ga(d-6,1.65)-12*ga(d,7)
   a,b=stitch(d,T+S,.99)
   shade+=a;H+=b
   # twill strain lines through knee, cuff and seat
   line=sin(.097*Z+.036*X+.022*Y+1.5*cos(.063*Z))
   shade+=line*6*(1-e((Z-795)/55));H+=line*.78*(1-e((Z-795)/55))
   shade+=ga(Z-532,93)*ga(Y+99,38)*11
   bend=Z-510-24*np.sin(2*pi*U+np.sign(X))
   shade+=ga(bend,22)*ga(Y+90,44)*7-13*ga(bend+15,5)
   H+=ga(bend,22)*2-ga(bend+15,6)*.83
  if tag=='seat':
   pocket=maximum(abs(ax-101)-70,abs(Z-950)-64+abs(ax-101)*.31)
   d=np.where(Y>0,pocket,minimum(abs(X-15),abs(X+12)))
   a,b=stitch(d,S+T);shade+=a;H+=b
   edge=ax-171+.5*(Z-906)
   visible=e((-Y-24)/31)*e((Z-873)/22)
   a,b=stitch(edge,S+T);shade+=visible*(a-27*ga(edge-2,6))
   H+=visible*(b+1.6*ga(edge+6,5))
  if tag in ('lid','gusset'):
   d=T-18
   if tag=='gusset':d=minimum(abs(d),abs(Y+10)-36)
   a,b=stitch(d,S+T);shade+=a;H+=b
   shade-=23*ga(d+5,3.6);shade+=11*ga(d-6,1.6)
  rough=.84
 elif tag in ('rope','tie','lace'):
  # eight picks of contrasting tracer yarn
  a=U*12+T*.116;b=U*12-T*.116
  phi=(a+.19*sin(b*pi))*(2*pi)
  cord=cos(phi)+.5*sin(b*2*pi)
  strand=cos(2*pi*(U*4+T/29.8))
  speck=e((sin(2*pi*(U*3+T/68))-.62)*5)*e((sin(T*.73)-.26)*5)
  P=fabric(0,S,T,114)*.52+add(dirt*6+cord*16+strand*13)
  P=P+[119,80,34]-add(73*speck)
  if tag=='tie':P=P*[.67,.55,.52]
  if tag=='lace':P=P*[.64,.61,.64]
  H=cord*.28+strand*.7
  rough=.81;strength=.002
 elif tag in ('stud','brass','lock'):
  P=fabric(1,S,T,104)*.79+[88,81,62]
  if tag=='lock':P=P*.48+add(17*sin(T*1.8))
  if tag=='stud':P=P*.67
  metal=.73;rough=.36+.09*sin(S*.21)
  shade=dirt*8;H=.09*sin(T*1.8) if tag=='lock' else 0
 else:
  P=fabric(1,S,T,201)*[.89,.91,.98];rub=e((34-Z)*.72)
  if tag=='tread':rub=Z*0+1
  P=alt(P,P*.42+2,rub)
  shade=6*dirt+19*ga(Z-44,18)+21*ga(Y+175,22)
  d=minimum(abs(Z-39),abs(Z-189))
  d=minimum(d,abs(Z-102+.55*(Y+110)))
  d=minimum(d,abs(Y+148-.6*(Z-67)))
  d=minimum(d,abs(Z-82-.46*(Y-17)))
  lace=e((-Y-28)/22)*e((Z-68)/33)
  d=minimum(d,abs(ax-167)-31+(1-lace)*160)
  a,b=stitch(d,T+S,.8);shade+=a;H+=b
  shade-=lace*e((29-abs(ax-167))*.43)*42
  shade+=9*ga(abs(ax-167)-38,3)*lace
  # hardware around the lace holes
  lx=abs(ax+.106*Y-160)
  R=sqrt((lx-25)**2+(sin((Z-79)*pi/17)*5.6)**2)
  ring=ga(R-4,1.4)*lace
  shade+=ring*58-ga(R,3.2)*lace*52;H+=.81*ring
  metal=.72*ring
  shade-=rub*e((17-Z)/4)*19*ga(sin(Y*.18),.28)
  shade+=12*ga(Z-27,1.3)
  rough=.61+.21*rub
 # bake into the packed charts, with independent fine thread and patina
 P+=add(fine+shade)
 lum=P.mean(-1)
 H=H+strength*(lum-100)+grain*(.017 if g['mat']==1 else .043)
 rough=rough+(100-lum)*.00088+.018*grain
 return P,H,rough,metal
def chart(g):
 x,y,w,h=g['rect'];HH,WW=g['p'].shape[:2]
 V=np.linspace(0,1,h,dtype='f')[:,None];U=np.linspace(0,1,w,dtype='f')[None,:]
 i=np.interp(U,g['u'],np.arange(WW)).astype('f')
 j=np.interp(V,g['v'],np.arange(HH)).astype('f')
 p=np.asarray(g['high'],np.float32);N=np.asarray(g['normal'],np.float32)
 ln=g['ln'].astype('f');ao=g['ao'].astype('f');curve=g['curve'].astype('f')
 _,tangent,bitan=differential(g['p'],g['wrap'],g['flip'])
 # camera-independent high-to-low projection using shared patch coordinates
 dot=lambda a,b:(a*b).sum(-1)
 for a in range(0,h,146):
  b=min(a+146,h);aa=max(a-1,0);bb=min(h,b+1);J=j[aa:bb]
  Q=bil(p,i*4,J*4)
  A=bil(ao,i*2,J*2)
  K=bil(curve,i*4,J*4)
  col,height,rough,metal=color(g,U,V[aa:bb],*Q.transpose(2,0,1),i,J,0)
  edge=np.clip(K,-.75,.46)
  col*=add((.47+.53*A**.92)*(1+edge*.31))
  col+=add(7*maximum(0,edge))
  rough=np.clip(rough-.116*edge,.12,.99)
  orm=np.stack([.18+.82*A,rough,A*0+metal],-1)*255
  Nhi=unit(bil(N,i*4,J*4))
  Nlo=unit(bil(ln,i,J))
  T=bil(tangent.astype('f'),i,J)
  T=unit(T-Nlo*add(dot(T,Nlo)))
  B=np.cross(Nlo,T)*(-1 if g['flip'] else 1)
  dy,dx=np.gradient(height)
  x1=dot(T,Nhi)-dx*min(w/g['w'],5)*.74
  y1=dot(B,Nhi)-dy*min(h/g['h'],5)*.74
  nz=maximum(dot(Nlo,Nhi),.56)
  norm=(unit(np.stack((x1,y1,nz),axis=-1))+1)*127.5
  for out,img in zip(textures,[col,norm,orm]):
   out[y+a:y+b,x:x+w]=np.clip(img[a-aa:b-aa],0,255).astype(np.uint8)
 for out in textures:
  out[y-11:y+h+11,x-11:x+w+11]=np.pad(out[y:y+h,x:x+w],((11,11),(11,11),(0,0)),mode='edge')
for mat,name in enumerate(['body','head']):
 if len(sys.argv)>1 and name not in sys.argv[1:]:continue
 textures=[np.zeros((4096,4096,3),np.uint8) for k in range(3)]
 for out,col in zip(textures,[[80,53,37],[128,128,255],[255,165,0]]):out[:]=col
 for g in G:
  if g['mat']==mat:chart(g)
 for out,kind in zip(textures,['color','normal','orm']):
  im=Image.fromarray(out[::-1]);im.save('tmp/'+name+'_'+kind+'.jpg',quality=95,subsampling=0)
 print(name,flush=True)
