import numpy as np
def pack(dims,size=1024):
 def place(scale):
  rooms=[(0,0,size-1,size-1)];ans={}
  for tag,(w,h) in sorted(dims.items(),key=lambda p:-max(p[1])):
   w,h=[max(int(round(v*scale)),7)+10 for v in [w,h]]
   fits=[]
   for x,y,r,b in rooms:
    for W,H,turn in [(w,h,0),(h,w,1)]:
     if x+W<=r and y+H<=b:
      fits.append((min(r-x-W,b-y-H),max(r-x-W,b-y-H),x,y,x+W,y+H,turn))
   if not fits:return
   _,__,x,y,r,b,turn=min(fits)
   ans[tag]=(x+5,y+5,r-x-10,b-y-10,turn)
   rr=[]
   for X,Y,R,B in rooms:
    if X>=r or R<=x or Y>=b or B<=y:rr.append((X,Y,R,B));continue
    if X<x:rr.append((X,Y,x,B))
    if Y<y:rr.append((X,Y,R,y))
    if R>r:rr.append((r,Y,R,B))
    if B>b:rr.append((X,b,R,B))
   rooms=[a for a in rr if not any(u<=a[0] and v<=a[1] and z>=a[2] and t>=a[3] and a!=(u,v,z,t) for u,v,z,t in rr)]
  return ans
 for i in range(110,20,-1):
  layout=place(i/100)
  if layout:
   print('atlas',i,sum(w*h for _,_,w,h,_ in layout.values())/size**2)
   return layout
def map_uv(models):
 layout=pack({k:v for m in models for k,v in m.dims.items()})
 for m in models:
  def fix(tag,u):
   x,y,w,h,t=layout[tag]
   return (u[:,::-1] if t else u)*[w,h]+[x,y]
  m.UV=np.array([fix(tag,u) for tag,u in zip(m.tags,m.tex)])
 return layout
def raster(m):
 # Interpolate model positions, normals, cavity and tailoring coordinates on UV charts
 pos=np.asarray(m.V);n=np.asarray(m.N)
 pts=np.column_stack((pos,n,m.occ))
 groups={}
 for f,tag,uv,local in zip(m.F,m.tags,m.UV,m.tex):
  a,b,c=uv
  lo=np.floor(uv.min(0)).astype(int);hi=np.ceil(uv.max(0)).astype(int)
  y,x=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]].reshape(2,-1)
  w=np.linalg.inv(np.array([a-c,b-c]).T)@np.stack((x+.5-c[0],y+.5-c[1]))
  w=np.vstack((w,1-w.sum(axis=0))).T
  ok=(w.min(1)>=-1e-7)
  if ok.any():groups.setdefault(tag,[]).append(np.column_stack((y[ok],x[ok],w[ok]@np.column_stack((pts[list(f)],local)))))
 for tag,t in groups.items():yield tag,np.vstack(t)
def paint(models):
 import bpy
 from movement import rot,pos
 def load(path):
  import os
  im=bpy.data.images.load(os.path.abspath(path));ar=np.empty(im.size[0]*im.size[1]*4,'f')
  im.pixels.foreach_get(ar)
  A=ar.reshape(im.size[1],im.size[0],4)[::-1,:,:3].mean(-1)
  return A*255
 portrait=load('study.png');felt=load('pigments.png');design=load('concept.png')
 def sample(img,x,y):return img[np.clip(y,0,img.shape[0]-1).astype(int),np.clip(x,0,img.shape[1]-1).astype(int)]
 def sat(t):return np.clip(t,0,1)
 def mix(a,b,t):return a+(b-a)*sat(t)
 def band(t,w):return sat(1.5-abs(t)*1.55/w)
 def G(t):return np.exp(-t*t)
 tau=2*np.pi;sin=np.sin;cos=np.cos
 mat=np.zeros((1024,1024));mask=mat>0
 for m in models:
  for tag,T in raster(m):
   j,i,x,y,z,a,b,c,o,u,v=T.T
   i=i.astype(int);j=j.astype(int)
   a,b,c=np.array([a,b,c])/np.maximum(.01,np.sqrt(a*a+b*b+c*c))
   l=-.48*a+.46*b+.74*c
   light=.78+.25*l+.1*sat(l*4)
   shade=1-.74*o
   dry=sample(felt,14+(u*1670+z*.59)%570,660+((v*737+x*.35)%530))
   br=sat((dry-48)/87)
   grain=np.clip((dry-90)*.26,-20,25)
   rough=.6*sin(17*u+v*16)+.5*sin(86*u-v*27)+.4*sin(143*v+u*127)+grain*.023
   r=0;col=60+grain
   if tag=='face' or tag=='crown':
    X,Y,Z=(rot['head'].T@(np.stack([x,y,z])-pos['head'][:,None]))/.367
    deep=1158-Y;V=538-Z
    L=sample(portrait,422+X,V)
    D=sample(portrait,deep,V+7)
    # use front painting at the mouth and eyelids; profile over ear and temple
    t=sat((deep-976)/143)
    col=mix(L,D,t)
    col=(col-92)*1.19+107
    col=mix(col,82+grain,sat((deep-1440)/82))
    col=col*(.92+.08*light)
    r=np.maximum(sat((53-V+rough*4)/35),sat((abs(X)-226+rough*4)/27)*sat((565-V)/100))
    if tag=='crown':col=192+grain;r=.4
    else:
     col=mix(col,73+grain+32*br,sat((deep-1356)/96)*sat((V-370)/73))
     r+=band(abs(X)-221+.8*rough,19)*sat((V-90)/120)*sat((512-V)/100)
     r+=band(V-74-rough*8,24)*sat((deep-1290)/110)
   elif tag in ('neck','throat'):
    col=(107+grain+17*cos(u*44))*light*shade
   elif tag.startswith(('bun','lock','rag','endlock','endrag','endbun')):
    col=sample(portrait,981+v*366,85+u*245)*light+26
    if 'rag' in tag:col=col*.77
    if 'bun' in tag:col=mix(48+grain,col,sat((v-.44)*27))
    r=band(u-.46+rough*.014,.083) if 'lock' in tag else sat((l-.65)*4)
   elif tag=='skirt':
    f=abs(u-.5)*2
    ink=sample(felt,12+(u*1820)%601,596-570*v)
    col=(ink*.63+6)*light*shade
    # leather is integrated into the surface, worn through to pale nap at the crest
    h=.154+.076*cos(16*f+1.1)+.076*f+rough*.009
    border=.378+.03*sin(v*8)+.006*rough
    leather=sample(felt,15+sat((u-.31)/.38)*595,1233-582*v)
    wear=G((f-.254)/.116)*G((v-.566)/.197)
    apron=(leather*(.91+wear*.40)+wear*17+grain+5)*(.94+.23*l)*shade
    apron*=1-.38*band(v-h,.022)
    # two broad ghost strokes of iron on the high points, dark edge turned down at the hem
    apron+=24*G((f-.25)/.095)*G((v-.48)/.19)*br
    apron-=39*band(f-border+.017,.01)
    apron+=band(v-h-.021,.008)*60
    col=mix(col,apron,sat((v-h)*180)*sat((border-f)*240))
    col+=18*br*band(v-.04,.065)
    rim1=.45+.021*sin(v*8+1.2)+rough*.004
    r=band(f-rim1,.015)*.92+band(f-.577+.006*rough,.015)*.79+band(v-.63+.011*rough,.035)*band(f-.291,.136)
    r+=band(f-.37+.009*rough,.008)*band(v-.48,.31)*.68
    col+=band(f-.371,.007)*sat((v-.3)*8)*sat(sin(v*178)+.1)*59
   elif tag=='trunk':
    col=(sample(felt,22+u*552,20+v*522)*.77+7)*light*shade
    col=mix(col,sample(felt,19+sat((u-.355)/.29)*586,1150-478*v)*.8,sat((.151-abs(u-.5))*187))
   elif tag=='wrap':
    q=(u+.25)%.5*2
    pinch=sat((.37-abs(q-.5))*4)
    ripple=.035*sin(q*12+v*1.5)+.015*sin(q*31-6*v)+.08*(q-.5)
    drape=sat(v+ripple*pinch+.12*(q-.5))
    cloth=sample(felt,636+sat(q+.03*sin(5*v+q*14))*601,17+(1-drape)*589)
    col=(cloth*.79+8)*light*shade
    col*=.84+.28*sat(drape*1.7)
    # overlapped wool ends under the chin and looped behind
    trail=drape-.09-.87*abs(q-.574)
    col=mix(col,14+br*33,band(trail,.07)*sat((q-.29)*9))
    if tag=='wrap':
     col+=band(trail-.067,.026)*br*42
    # crossing folds laid asymmetrically across the shoulder blades
    d=(v-.2-abs(q-.465)*.79+.045*sin(q*7))
    col*=1-.48*band(d,.1)
    col+=band(d-.10+.012*rough,.045)*(20+44*br)
    col*=1-.47*band(v-.04,.047)
    r=(band(v-.81-.013*rough,.058)+band(v-.735-.013*rough,.017)) * sat((abs(q-.5)-.17)*6+.35)
    r+=band(v-.12+rough*.018,.023)*.37
    r*=.68
    r+=band(v-.744+rough*.02,.048)*sat((-b+.62)*1.8)*sat((.44-abs(q-.5))*5)
    r+=band(v-.69-.02*rough,.034)*sat((.25-abs(q-.5))*8)*sat((-b+.28)*3)
    # shadowed cut end of a broad crossing wrap
    h=v-1.05*(q-.38)+.038*sin(q*9)
    diag=band(h,.12)*sat((.8-abs(q-.5)*2)*6)
    col=col*(1-.43*diag)+band(h-.08,.03)*diag*br*58
   elif tag.startswith('sleeve'):
    col=(sample(felt,644+((u*938)%593),12+v*600)*.96+4)*light*shade
    col*=1-.54*band(v-.72,.063)-.56*band(v-.99,.08)
    col+=band(v-.87+.008*rough,.046)*(29+15*br)
    edge=np.interp(v,[0,.24,.46,.75,1],[.17,.15,.31,.282,.28] if tag.endswith('R') else [.17,.135,.21,.33,.31])
    r=band(u-edge+.012*rough,.045)*1.12+band(v-.85+.012*rough,.022)*sat((l+.37)*2)*.58
    r+=band(u-.415+.016*rough,.037)*band(v-.42,.54)
    col*=.83
   elif tag.startswith(('fore','hand','digit','thumb','enddigit','endthumb')):
    derm=sample(felt,713+((u+.11)%1)*408,675+v*516)
    col=(derm*.66+65+grain*.5)*(.875+.18*l+.052*c)*(.48+.52*shade)
    col+=13*band(v-.42,.32)*sin(31*u+v*7)
    if 'digit' in tag or 'thumb' in tag:
     col*=.94-.29*band(v-.32,.068)-.2*band(v-.65,.04)
     col=mix(col,203+grain,band(u-.128,.081)*band(v-.81,.137))
     col-=24*band((u*4)%1,.24)
    if 'hand' in tag:
     col+=22*sin(u*51+v*.64)*v
    if 'fore' in tag:col*=.62+.38*sat(v*6)
    r=sat((l-.84+rough*.039)*5)*.47
    if 'fore' in tag:
     edge=.906 if tag.endswith('R') else .09
     r+=band(u-edge+.02*rough,.06)*band(v-.41,.64)
     r+=band(u-(.26 if tag.endswith('R') else .34)-.011*rough,.054)*band(v-.29,.39)*.9
     col+=6*c
   elif tag.startswith(('knot','tie')):
    col=(sample(felt,16+u*376,44+v*526)+49)*light
    r=band(u-.27,.045)*.71
   elif tag.startswith('basket'):
    stick=abs((u*17)%1-.5)*2
    course=(v*34+.19*sin(18*u)+.09*sin(59*u))%1
    col=(44+29*sin(np.pi*course)+grain+16*sin(55*u+np.floor(v*34)*np.pi))*light
    col=mix(col,30+grain+57*stick,sat((stick-.74)*17))
    col+=11*sin(81*v+19*u)*sin(97*u-v*8)
    col*=.69+.27*sat(v*2)
    col*=.58+.42*sat(course*5)
    col=mix(col,38+grain+39*sat(2*sin(138*u-59*v)),band(v-.931,.038)+band(v-.23,.032))
    split=u-.123-v*.044+.005*rough
    col*=1-.87*band(split,.014)
    col+=band(split-.014,.005)*74
    col=mix(col,30+br*37+36*sat(sin(130*u+45*v)),band(v-.566+.027*sin(11*u),.026))
    r=band(v-.956,.012)+band(u-.225,.012)*.55
    if tag=='basketTop':col=24+grain;r=0
   elif tag.startswith(('steel','knife')):
    h='knife' in tag
    q=(u*2)%1
    col=(88+grain*1.7+53*band(q-.307,.065)+28*sat(sin(v*14+u*5)))*(.92+.21*l)
    r=band(q-.042,.057)+band(q-.385,.015)
    col-=41*sat((50-dry)/18)
    if h:
     col=mix(33+grain+31*band(v-.069,.021)+41*band(v-.34,.017),col,sat((v-.435)*199))
     r*=sat((v-.423)*127)
    else:
     pat=int(tag[-1]);col*=.52+.44*sat((v-.06)*5)
     col+=(pat%4-1.5)*13
     col-=42*band(v-(.27+.06*pat)-q*.23,.04)*br
     col+=band(q-.21+.07*v,.025)*br*62
   elif tag=='tin':col=(66+grain+band(v-.75,.166)*141)*light
   elif tag.startswith('dust'):col=17+grain*.8
   else:
    wood=sample(design,1816+((u*488)%140),568+v*121)
    col=(wood*.62+grain*.7+13)*light
    col*=.75+.25*sat(((u*17+v*.04)%1)*11)
    if tag=='bed':
     t=sat((u-.22)/.29)
     col=mix(col,181+22*br+grain+57*G((t-.45)*2.8)*G((v-.5)*3.7),sat((u-.158)*250)*sat((.562-u)*250))
     col+=37*band(u-.12,.022)
     r=band(u-.23,.016)+band(u-.507,.014)+band(v-.985,.013)
    if tag.startswith('nose'):
     col=mix(col,143+grain*1.68,sat((v-.665)*200))
     r=band(v-.98,.044)+band(v-.61,.027)
    if tag.startswith(('foot','seat')):r=band(u-.339,.014)*.5
   # lifted paper along ragged, interrupted ridges
   rip=sat(.29+1.24*br+.29*rough+.23*sin(55*v+24*u))
   col=mix(col,np.maximum(col,250+grain*.28),sat(r)*rip)
   mat[j,i]=np.clip(col,6,255);mask[j,i]=True
 print('UV coverage',mask.mean())
 for k in range(6):
  prev=mask.copy()
  for axis in [0,1]:
   for d in [-1,1]:
    use=~mask&np.roll(prev,d,axis)
    mat[use]=np.roll(mat,d,axis)[use];mask[use]=True
 mat[~mask]=48
 return mat
