"""Lofted directly in reference axes, Y vertical, +Z the bow. UV coordinates in each trim are bottom up."""
import numpy as np
from math import tau,pi,cos,sin,sqrt
V=lambda *a:np.array(a,float)
X,Y,Z=np.eye(3)
def unit(v):return v/np.linalg.norm(v)
def tex(k,u,v):
 if type(k)==tuple:
  k,x,y,w,h=k;u,v=x+u*w,y+v*h
 return k,u,v
def rect(k,u=0,v=0,s=1,t=1):
 return [tex(k,a,b) for a,b in ((u,v),(s,v),(s,t),(u,t))]
def start():
 global verts,tris,lookup
 verts=[];tris=[];lookup={}
def idx(p):
 key=tuple(np.round(p,6))
 if key not in lookup:lookup[key]=len(verts);verts.append(p)
 return lookup[key]
def face(pts,uv,flip=False):
 if flip:pts=pts[::-1];uv=uv[::-1]
 ids=[idx(p) for p in pts]
 for j in range(1,len(ids)-1):
  I=(0,j,j+1)
  if len({ids[i] for i in I})<3:continue
  tris.append(([ids[i] for i in I],[uv[i] for i in I]))
def panel(r,s,k,v=0,t=1,u=0,w=1,swap=False,flip=False,repeat=1):
 n=len(r)
 for i in range(n):
  group=next(g for g in range(repeat) if i<round((g+1)*n/repeat))
  lo,hi=round(group*n/repeat),round((group+1)*n/repeat)
  a=(i-lo)/(hi-lo);b=(i+1-lo)/(hi-lo); a,b=u+(w-u)*a,u+(w-u)*b
  uv=rect(k,a,v,b,t) if not swap else [tex(k,x,y) for x,y in ((v,a),(v,b),(t,b),(t,a))]
  face([r[i],r[(i+1)%n],s[(i+1)%n],s[i]],uv,flip)
def cap(r,k='cap',flip=False,phase=0):
 face(r,[tex(k,.5+.488*cos(tau*i/len(r)+phase),.5+.488*sin(tau*i/len(r)+phase)) for i in range(len(r))],flip)
def ring(c,n,r,A=X,B=-Z,phase=0):
 return np.array([c+r*(cos(tau*i/n+phase)*A+sin(tau*i/n+phase)*B) for i in range(n)])
def tube(path,n,rad,A=Z,phase=0):
 P=np.array(path);R=[]
 for i,(c,r) in enumerate(zip(P,rad)):
  d=unit(P[min(i+1,len(P)-1)]-P[max(i-1,0)])
  B=unit(np.cross(d,A));R.append(ring(c,n,r,np.cross(B,d),B,phase))
 return R
def sections(R,styles,foot=None,tip=None):
 if foot:cap(R[0],foot,True)
 for a,b,k in zip(R,R[1:],styles):
  if isinstance(k,tuple):panel(a,b,*k)
  else:panel(a,b,k)
 if tip:cap(R[-1],tip)
def lathe(n,stations,styles,foot=None,tip=None,phase=0):
 R=[ring(V(0,h,0),n,r,phase=phase) for h,r in stations]
 assert len(styles)==len(R)-1
 sections(R,styles,foot,tip);return R
def cable(path,n,r,k='rope',A=Z,end=True,phase=0):
 R=tube(path,n,[r]*len(path) if np.isscalar(r) else r,A,phase)
 for i,(a,b) in enumerate(zip(R,R[1:])):
  panel(a,b,k,0,1,0,1,True)
 if end:cap(R[-1],k)
 return R
def boat():
 # sheer, lower chine and inner well share a single returning surface across the gunwale
 stations=[(-2.1,.572,.801,.018),(-1.98,.635,.775,.0),(-1.54,.715,.751,.009),(-.85,.81,.74,.022),(-.10,.851,.746,.049),(.60,.788,.782,.089),(1.26,.58,.88,.147),(1.74,.322,.972,.188),(1.96,.169,1.045,.202),(2.11,.061,1.097,.228)]
 loops=[]
 for i,(z,w,h,b) in enumerate(stations):
  inside=max(w-.125,w*.32)
  low=.244+(z+2.1)*.021 if i not in [0,9] else h-.018
  if i==8:low=.47
  f=[(0,b),(.64*w,b+.13),(.922*w,b+.44*(h-b)),(w-.015,h-.114),(w,h-.028),(w-.017,h),(inside,h-.009),(inside*.64,low+.017)]
  r=[V(0,b,z)]+[V(x,y,z) for x,y in f[1:]]+[V(0,low,z)]+[V(-x,y,z) for x,y in reversed(f[1:])]
  if i in (0,9):
   for j in (6,7,8,9,10):r[j][1]=h-.008;r[j][2]+=(.066 if i==0 else -.066)
  if i>=7:
   for j,p in enumerate(r):
    # raked stem, returning gently inwards at the lip
    p[2]-=(.32 if i==9 else .26 if i==8 else .14)*max(0,(h-p[1])/(h-b)-.11)
  loops.append(r)
 # Crosswise painted panels laid around both cheeks
 for i,(R,S) in enumerate(zip(loops,loops[1:])):
  for j in range(16):
   e=min(j,15-j)
   k,v,t=[('boat',0,.184),('boat',.184,.363),('boat',.363,.834),('boat',.834,.988),('rail',.46,.91),('rail',.91,.31),('inside',.99,.01),('floor',0,.5)][e]
   if j>=8:
    v,t=t,v
    if e==7:v,t=.5,1
   u,l=[(stations[a][0]+2.1)/4.21 for a in [i,i+1]]
   if e==6:
    u,l=[(stations[a][0]+2.1)/4.21 for a in [i,i+1]]
    if i in (0,8):u,l=(0,1)
    elif i<4:u,l=u*2,l*2
    else:u,l=(u-.475)*1.90,(l-.475)*1.90
   if e==7 and i in [0,8]:k='inside';u,l=0,1
   if e in (4,5):u,l=(u*1.95,l*1.95) if i<4 else ((u-.475)*1.90,(l-.475)*1.90)
   face([R[j],R[(j+1)%16],S[(j+1)%16],S[j]],[tex(k,a,b) for a,b in ((u,v),(u,t),(l,t),(l,v))])
 for i in (0,-1):
  R=loops[i];w=stations[i][1]
  for j in range(3):
   p=[R[j],R[j+1],R[-j-1],R[-j]]
   face(p,[tex('boat' if i==0 else 'red',.34+.225*x/w,max(.015,min(.83,(y-stations[i][3])*.99))) for x,y,z in p],i==0)
  for j in (3,4):
   p=[R[j],R[j+1],R[-j-1],R[-j]]
   face(p,[tex('rail',.5+.48*x/w,.15+.8*(y-R[3][1])/.114) for x,y,z in p],i==0)
  # A soft roll of golden timber returning over the vermilion stem
  if i==-1:
   rim=R[5:12]
   up=[V(x*1.48,1.119,z+.017) for x,y,z in rim]
   middle=V(0,1.129,2.082)
   for j in range(7):
    m=(j+1)%7
    face([rim[j],rim[m],up[m],up[j]],rect('rail',.14,.31,.43,.79))
    face([up[j],up[m],middle],[tex('cap',.5+7*x,.5+11*(z-2.086)) for x,y,z in [up[j],up[m],middle]])
   continue
  # small crown on the transom
  for a,b,c in [(5,6,7),(5,7,8),(5,8,11),(8,9,11),(9,10,11)]:
   p=[R[a],R[b],R[c]]
   face(p,[tex('rail',.5+.44*x/w,.93-abs(z-stations[i][0])*9) for x,y,z in p],i==0)
 # Rounded, slightly bowed thwart edges
 def inner(z,h):
  for r,t in zip(loops,loops[1:]):
   if r[6][2]<=z<=t[6][2]:
    for P,Q,B in [(r[6],r[7],t[7]),(r[6],t[7],t[6])]:
     u,v=np.linalg.solve(np.stack([(Q-P)[1:],(B-P)[1:]],1),V(h,z)-P[1:])
     if min(u,v,1-u-v)>=-.001:return (P+(Q-P)*u+(B-P)*v)[0]+.001
 for z in [-1.,.35]:
  ends=[]
  for s in (-1,1):
   ends.append([V(s*inner(z+d,h),h,z+d) for h,d in [( .46,-.118),(.469,-.16),(.52,-.166),(.538,-.126),(.538,.13),(.517,.166),(.468,.158),(.46,.116)]])
  for j in range(8):
   k='rail' if j==3 else 'dark' if j==7 else 'rail'
   a,b=[(.1,.4),(.22,.74),(.74,.94),(.29,.88),(.94,.83),(.83,.25),(.25,.09),(.1,.9)][j]
   face([ends[0][j],ends[0][(j+1)%8],ends[1][(j+1)%8],ends[1][j]],[tex(k,x,y) for x,y in ((0,a),(0,b),(.81,b),(.81,a))])
 # The lowest course of the coil sits on the planking
 R=[ring(V(.026,y,1.03),10,r,X,-Z*.96) for y,r in [(.319,.209),(.397,.229),(.431,.208)]]
 panel(*R[:2],'lash',repeat=2);panel(*R[1:],'coil',.72,1)
 cap(R[2],'coil')
 for s in (-1,1):
  # Oar saddle across the rail
  profile=[(-.124,.741),(-.111,.896),(-.053,.896),(-.046,.84),(.046,.84),(.053,.896),(.111,.896),(.124,.741)]
  rows=[[V(s*.84+dx,h,.1+d) for d,h in profile] for dx in [-.052,.052]]
  panel(*rows,('gold',.14,.145,.38,.77))
  for j,row in enumerate(rows):
   for group in [[0,1,2,3],[0,3,4,7],[4,5,6,7]]:
    p=[row[l] for l in group]
    face(p,[tex('gold',.45+(z-.1)*3.5,.11+(y-.756)*6) for x,y,z in p],j==0)
def oar():
 # pentagonal centre, the same stave runs to a broad spatulate blade
 R=[]
 for z,w,h in [(-.50,.048,.051),(-.334,.048,.051),(1.095,.034,.039),(1.285,.032,.104),(1.706,.031,.105),(1.76,.025,.067)]:
  R.append(ring(V(-.004,0,z),5,1,w*X,h*Y,pi))
 cap(R[0],'cap',True)
 panel(R[0],R[1],'wrap',.43,.96)
 panel(R[1],R[2],'rail',.01,.99,.075,.931,True)
 panel(R[2],R[3],'wash',.66,.9,.24,.58,True)
 for i in range(5):
  j=(i+1)%5
  p=[R[3][i],R[3][j],R[4][j],R[4][i]]
  face(p,[tex('wave',.244+2.32*y,.14 if z<1.5 else .982) for x,y,z in p])
 panel(R[4],R[5],'trim')
 cap(R[5],'red')
def stake():
 R=[ring(V(x,y,z),5,r,phase=.28) for x,y,z,r in [(0,-.5,0,.10),(.038,1.59,-.01,.091),(-.006,2.67,.012,.09),(-.028,2.83,.015,.09),(-.019,3.018,.012,.076)]]
 for i,p in enumerate(R[-1]):p[1]-=[.024,.11,.05,0,.013][i]
 sections(R,['weed',('tide',.32,1),'lash','grey'],None,'cap')
 # Weathered tail
 cable([(.068,2.773,.027),(.238,2.842,.025),(.5,2.764,.047),(.619,2.598,.038)],4,[.052,.042,.039,.045],'rope',Y,True,.785)
def floatball(c,r,k,n=6,A=X,B=Y):
 # split projection at the widest girth, retain a luminous glass centre on each side
 d=np.cross(A,B);mid=ring(c,n,r,A,B)
 for sg in (-1,1):
  skirt=ring(c+d*r*.725*sg,n,r*.684,A,B)
  for i in range(n):
   j=(i+1)%n
   for pts in [[mid[i],mid[j],skirt[j],skirt[i]],[skirt[i],skirt[j],c+d*r*sg]]:
    face(pts,[tex(k,.5+.485*(p-c)@A/r,.5+.485*(p-c)@B/r) for p in pts],sg<0)
def net():
 for s in [-1,1]:
  path=[(1.83*s,-.5,0),(1.783*s,1.101,.007),(1.805*s,1.94,-.023),(1.81*s,2.149,-.016),(1.828*s,2.31,-.014)]
  R=tube(path,5,[.108,.085,.078,.093,.074],X,.37)
  sections(R,[('tide',.0,.64),('tide',.64,1),'lash','grey'],None,'cap')
 path=[(-2.1,2.215,.09),(-1.80,2.18,.105),(-.48,2.11,.087),(.57,2.122,.079),(1.8,2.197,.095),(2.10,2.219,.105)]
 R=tube(path,5,[.068,.081,.063,.068,.088,.062],Y,.15)
 sections(R,[('beam',a,b,0,1,True) for a,b in zip([0,.075,.383,.633,.92],[.075,.383,.633,.92,1])],'cap','cap')
 rows=[]
 for i,(h,z) in enumerate(zip([.45,.624,.963,1.076,.871,.54,.475,.73,1.02],[.104,.128,.057,-.06,-.115,-.078,.03,.115,.117])):
  x=-1.7+.425*i;H=2.115-.083*sin(i*pi/8)
  rows.append([V(x,y,u) for y,u in [(h,z-.035),((h+H)*.49,z*.72-.052),(H,.049),(H,.112),((h+H)*.49,z*.72+.052),(h,z+.035)]])
 for i,(a,b) in enumerate(zip(rows,rows[1:])):
  for j in range(6):
   k,v,t=[('net',0,.47),('net',.47,1),('rope',0,1),('net',1,.47),('net',.47,0),('rope',0,1)][j]
   u,l=(i/8,(i+1)/8) if k=='net' else (0,.49)
   face([a[j],a[(j+1)%6],b[(j+1)%6],b[j]],[tex(k,p,q) for p,q in [(u,v),(u,t),(l,t),(l,v)]])
 cap(rows[0],'rope',True);cap(rows[-1],'rope')
 for i,k in [(0,'cork'),(3,'glass'),(5,'cork'),(8,'glass')]:
  p=rows[i][0]+V(0,-.105,.035)
  floatball(p,.13,k,5)
def roll():
 R=[]
 for i,(x,r) in enumerate([(-.619,.182),(-.532,.226),(-.38,.227),(-.362,.246),(-.284,.248),(-.269,.214),(.309,.222),(.321,.253),(.399,.251),(.607,.219)]):
  R.append(ring(V(x,.222+.009*cos(x*5),.006+.008*sin(6*x)),7,r*1.038,Y,Z*1.047,.078*sin(x*7)))
 for i,(a,b) in enumerate(zip(R,R[1:])):
  if i in [2,3,4,6,7]:panel(a,b,'rope' if i in (3,7) else 'dark',repeat=2)
  else:panel(a,b,'bundle',(a[0,0]+.62)/1.27,(b[0,0]+.62)/1.27,0,1,True)
 cap(R[0],'coil',True);cap(R[-1],'coil')
 floatball(V(.68,.133,.237),.129,'glass',6)
def trap():
 # bent hoops, arched panels and tapered entrance share their contour
 rows=[]
 for i,(z,s) in enumerate([(-.659,1),(-.591,1.01),(-.25,.963),(-.17,1.015),(.17,1.01),(.25,.965),(.581,1.015),(.658,1)]):
  r=[]
  for x,h in [(0,.647),(-.245,.59),(-.394,.438),(-.45,.21),(-.437,.022),(.437,.022),(.45,.21),(.394,.438),(.245,.59)]:
   r.append(V(s*x,.31+(h-.31)*s,z))
  rows.append(r)
 for i,(a,b) in enumerate(zip(rows,rows[1:])):
  for j in range(9):
   l=(j+1)%9
   v,t=[(1,.716),(.716,.46),(.46,.204),(.204,0),(1,0),(0,.204),(.204,.46),(.46,.716),(.716,1)][j]
   k,u,w='slats',(a[0][2]+.66)/1.32,(b[0][2]+.66)/1.32
   if j==4:k='dark'
   elif i in (0,6):k='rail';u,w=0,1
   face([a[j],a[l],b[l],b[j]],[tex(k,x,y) for x,y in [(u,v),(u,t),(w,t),(w,v)]])
 for i in (0,-1):
  r=rows[i]; c=V(0,.31,r[0][2]+(.154 if not i else -.154))
  for j in range(9):
   p=[r[j],r[(j+1)%9],c]
   face(p,[tex('funnel',.5+x*1.084,.5+(y-.321)*1.42) for x,y,z in p],i==0)
 path=[(.209,.605,.19),(.338,.547,.515),(.488,.274,.787),(.703,.052,.852),(.9,.044,.896)]
 cable(path,4,.041,'rope',Z)
def buoy():
 R=lathe(8,[(-.7,.214),(-.423,.574),(-.035,.656),(.002,.69),(.095,.68),(.131,.638),(.444,.565),(.689,.347),(.798,.24)],
 [('weed',0,.54,0,1,False,False,2),('tide',.14,.82,0,1,False,False,2),'rust',('rust',.754,.971,0,1,False,False,2),'gold',('buoy',.23,.53,0,1,False,False,2),('buoy',.53,.9,0,1,False,False,2),'gold'],None,'rust',.393)
 # iron arch and bronze bell
 path=[(-.193,.794,0),(-.197,1.16,0),(-.107,1.453,0),(.107,1.453,0),(.197,1.16,0),(.193,.794,0)]
 cable(path,4,.047,'rust',Z,False,pi*.25)
 bell=lathe(5,[(.89,.14),(.971,.149),(1.22,.089),(1.431,.051)],['gold',('gold',.18,.86,0,1,False,False,2),'rust'])
 for i in range(5):face([bell[0][(i+1)%5],bell[0][i],Y*.832],[tex('gold',.36,.18),tex('gold',.65,.08),tex('gold',.34,.76)])
 R=[]
 for i in range(6):
  a=i*pi/3;U=cos(a)*X+sin(a)*Y
  R.append(ring(1.606*Y+.151*U,4,.039,Z,U,.23))
 for a,b in zip(R,R[1:]+R[:1]):panel(a,b,'gold')
def tidepost():
 # continuous carved stele with sculpted changes of section
 H=[(-.60,.34),(-.16,.343),(.097,.355),(.188,.31),(.204,.244),(.315,.213),(.43,.183),(1.35,.166),(1.495,.19),(1.533,.255),(1.637,.268),(1.676,.194),(1.872,.176),(2.614,.174),(2.662,.22),(2.978,.217),(3.049,.238),(3.112,.159),(3.234,.201),(3.317,.29),(3.518,.203),(3.606,.093),(3.64,.065)]
 styles=[('weed',.02,.49,0,1,False,False,2),('stone',0,.59,0,1,False,False,2),('stone',.59,.89,0,1,False,False,2),'stone','brine','weed',('tide',.01,.49),('tide',.49,.76),'rust',('gold',.09,1,0,1,False,False,2),'milk',('wave',.011,.99,0,1,False,False,2),('gauge',0,1,0,1,False,False,2),'red',('wave',0,1,0,1,False,False,2),'rail','red','gold','gold',('scales',.02,.64,0,1,False,False,2),('scales',.64,.98,0,1,False,False,2),'gold']
 lathe(9,H,styles,None,'gold',.04)
def jetty():
 # The deck meets the pilings on their inner three facets. Outer two facets pass the slab.
 edges={s:[] for s in [-1,1]}
 def cross(z,w,x=0,skew=0):
  for s in [-1,1]:
   Xp=s*w+x;zp=z+skew*s
   edges[s].append((V(Xp*.987,2.046,zp*.996 if abs(z)==4 else zp),V(Xp,2.195,zp),False))
 cross(-4,1.1);cross(-3.57,1.131,-.007,.032)
 for j,z in enumerate([-3,0,3]):
  for s in [-1,1]:
   H=[2.789,2.511,2.802][j]
   R=[]
   for ii,(h,r,off) in enumerate([(-2,.167,-.037),(1.56,.162,.013),(2.045,.157,0),(2.195,.157,0),(H-.146,.17,0),(H,.148,.016)]):
    ringpts=[]
    for i in range(5):
     a=i*tau/5;hh=h
     if ii==5:hh+=[-.028,.007,-.031,.018,-.04][(j+i+(s==1))%5]
     ringpts.append(V(s*(1+off+cos(a)*r),hh,z-s*sin(a)*r*1.14+off*(2-j)))
    R.append(ringpts)
   panel(*R[:2],'weed',.04,.93,int(s==1),int(s<0),False,False,1)
   panel(*R[1:3],'tide',.61,1)
   for i in (0,4):
    l=(i+1)%5
    face([R[2][i],R[2][l],R[3][l],R[3][i]],rect('wrap',.2*i,.32,.2*(i+1),.47))
   panel(*R[3:5],'lash',0,1 if j!=1 else .36)
   panel(*R[4:],'wrap',.49,.692)
   cap(R[5])
   for i in ([1,2,3,4] if s==1 else [4,3,2,1]):
    edges[s].append((R[2][i],R[3][i],True))
  if j<2:
   cross(z+.49,1.109,-.024,.031);cross(z+1.52,1.087,.019,-.049);cross(z+2.51,1.125,-.019,-.026)
 cross(3.56,1.122,.017,.039);cross(4,1.1)
 L,B=edges[-1],edges[1]
 for i in range(len(L)-1):
  z=(L[i][1][2]+B[i][1][2]+L[i+1][1][2]+B[i+1][1][2])*.25
  center=round(z/3)*3
  knot=abs(z-center)<.49
  if knot: d=center;span=1.23
  elif abs(z)>3.59:d=np.sign(z)*4;span=1.
  else:d=center+np.sign(z-center);span=1.19
  # continuous level walking plane
  a,b,c,e=L[i][1],L[i+1][1],B[i+1][1],B[i][1]
  p=[a,b,c,e];flip=1 if z<0 else -1
  k='pier2' if knot else 'pier'
  face(p,[tex(k,.5+x/2.34*flip,.5+(u-d)/span*flip) for x,y,u in p])
  face([L[i][0],B[i][0],B[i+1][0],L[i+1][0]],rect('dark'))
  if L[i][2] and L[i+1][2]:continue
  for s in [-1,1]:
   l,m=edges[s][i:i+2]
   face([l[0],l[1],m[1],m[0]],[tex('grey',u,v) for u,v in [(.01,.1),(.01,.89),(.95,.89),(.95,.1)]],s<0)
 for i in [0,-1]:
  a,b=L[i],B[i]
  face([a[0],b[0],b[1],a[1]],rect('grey'),i==0)
def wreck():
 # Each frame grows out of two adjacent faces in the keel. Shared verts follow the bend to the snapped ends.
 spine=[];factor=[.811,.906,1.,1.,.906,.811,.717]
 for i,z in enumerate([-4.2,-2.8,-1.4,0,1.4,2.8,4.2]):
  f=factor[i]
  spine.extend([(-.36+.14*max(0,z)/4.2,-.49+.095*i/3+.60*(max(0,z)/4.2)**2.0,z+d,.297) for d in [-.176,.176]])
 spine=[(-.30,-.49,-4.609,.305)]+spine+[(.01,.62,4.76,.245),(.34,1.24,5.18,.19),(.61,1.91,5.41,.162)]
 R=tube([p[:3] for p in spine],6,[p[3] for p in spine],X,0)
 # offset first point towards the underside of the ribs
 for i,r in enumerate(R):
  R[i]=np.roll(r,1,axis=0)
  if i<=8:
   for p in R[i]:p[1]=max(p[1],-.76)
 for j,(a,b) in enumerate(zip(R,R[1:])):
  for i in range(6):
   if j in range(1,14,2) and i in (0,1):continue
   k=(i+1)%6
   t='brine' if j<15 else 'beam'
   face([a[i],a[k],b[k],b[i]],[tex(t,u,v) for u,v in ((.01,i/6),(.01,(i+1)/6),(.89,(i+1)/6),(.89,i/6))])
 cap(R[-1])
 for i,f in enumerate(factor):
  z=1.4*(i-3);a,b=R[1+2*i:3+2*i]
  base=[a[0],a[1],a[2],b[2],b[1],b[0]]
  h=max(0,z)/4.2
  path=[(.77*f,-.199+.44*h*h,z), (1.75*f,.214+.20*h*h,z+.028),(2.407*f,.842,z-.016),(2.81*f,1.706*f,z),(2.838*f,2.24*f,z+.038),(2.752*f,2.741*f,z-.021),(2.679*f,3.23*f,z+.05*sin(i*5))]
  rs=tube(path,6,[.212,.19,.168,.154,.139,.132,.119],Z,-5*pi/6-pi/2)
  for j,p in enumerate(rs[-1]):p[1]-=[0,.21,.08,.32,.12,.017][(i+j*5)%6]*.86
  for j,(q,r) in enumerate(zip([base]+rs,rs)):
   # transition at high water, splintered exposed grain above
   hi=r[:,1].mean()
   u,t=[(0,.79),(.06,.78),(.26,.84),(.51,.98),(0,.24),(.24,.475),(.475,.69)][j]
   k='brine' if j<3 else 'tide' if j==3 else 'beam'
   if i%2:k=(k,.99,.99,-.98,-.98) if k!='tide' else k
   if j==3:panel(q,r,k,.12,min(.97,.61+(hi-1.52)*.82))
   elif j>=4 and hi<1.9:panel(q,r,'tide',.4,.95)
   elif j==5 and i in [1,4]:panel(q,r,'wrap',.1,.98)
   else:panel(q,r,k,u,t,0,1,True)
  # splinter crown, triangulate into flutes
  c=np.mean(rs[-1],axis=0)-Y*.062
  for j,p in enumerate(rs[-1]):
   face([p,rs[-1][(j+1)%6],c],[tex('cap',.5+cos(tau*t/6)*.48,.5+sin(tau*t/6)*.48) for t in (j,j+1)]+[tex('cap',.5,.5)])
 # stranded planking, flowing into progressively shorter broken strakes
 outer={};inner={};zs=[-4.46,-4.18,-3.47,-2.8,-2.11,-1.56,-.77,-.202,.58,1.188]
 for j,z in enumerate(zs):
  for i in range(4):
   u=z
   if j==0:u+= [0,.137,-.05,.14][i]
   if j==5 and i==3:u+=.153
   if j==7 and i==2:u+=.154
   if j==9:u+=[.09,-.16,0,0][i]
   f=np.interp(z,[-4.46,-2.8,-1.4,0,1.42],[.793,.906,1,1,.905])
   x=[1.856,2.512,2.871,2.938][i]*f
   y=[.067,.71,1.458,2.207][i]*f+.031*sin(1.43*j+.4*i)
   outer[i,j]=V(x+.269,y,u)
   inner[i,j]=V(x+.066,y+.074,u)
 edges={}
 def plank(a,b,c,d,k,coords):
  ids=[a,b,c,d]
  for p,q in zip(ids,ids[1:]+ids[:1]):
   if (q,p) in edges:del edges[q,p]
   else:edges[p,q]=1
  face([outer[a] for a in ids],[tex(k,u,v) for u,v in coords])
  face([inner[a] for a in ids],[tex('kelp' if k=='kelp' else 'wash',1-u,v) for u,v in coords],True)
 for i,length in enumerate([9,7,5]):
  for j in range(length):
   a,b,c,d=(i,j),(i+1,j),(i+1,j+1),(i,j+1)
   k='kelp' if i<2 else 'wash'
   t,l=[(0,.49),(.49,1),(0,1)][i]
   u,v=[(zs[q]+4.46)/(5.65 if i<2 else 2.901) for q in [j,j+1]]
   plank(a,b,c,d,k,[(u,t),(u,l),(v,l),(v,t)])
 for a,b in edges:
  face([outer[b],outer[a],inner[a],inner[b]],rect('grey' if a[0]>1 else 'brine'))
 # mast with double rope bindings and a broken heel
 paths=[(.017,-.015,.59),(-.82,.396,.633),(-2.26,1.13,.74),(-2.532,1.235,.78),(-3.25,1.597,.844),(-4.045,1.966,.909),(-4.341,2.129,.951),(-5.206,2.512,1)]
 M=tube(paths,6,[.21,.21,.19,.199,.169,.189,.176,.12],Z,-.37)
 for i,p in enumerate(M[-1]):p[0]+=[.17,0,.262,.089,.04,.216,.0][i];p[1]-=[.05,0,.191,.04,.03,.127,.0][i]
 sections(M,['weed',('tide',.08,.578),'lash',('tide',.43,.85),('beam',.068,.29,0,1,True),'lash',('beam',.815,.934,0,1,True)],None,'cap')
 # Planked remnants of the post office crest, hanging crooked below the fallen yard
 grid={}
 for k in (-1,1):
  for j in range(4):
   u=j/3
   for i in range(4):
    v=i/3
    x=-4.606+1.502*u+v*.583
    y=1.551+.583*u-1.282*v
    if j==0:x-=[.02,.192,.048,.22][i]
    if i==3:y+=[.041,.198,.017,.156][j]
    if i==0:y+=.022*u
    grid[i,j,k]=V(x,y,1.131-.156*u-.056*v+k*.044+.022*sin(u*5+v))
 for i in range(3):
  for j in range(3):
   for k in [-1,1]:
    ids=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
    face([grid[a,b,k] for a,b in ids],[tex('horn',b/3,1-a/3) for a,b in ids],k<0)
   for a,b in zip(ids,ids[1:]+ids[:1]):
    if (a[0]==b[0] and a[0] in [0,3]) or (a[1]==b[1] and a[1] in [0,3]):
     face([grid[(*b,1)],grid[(*a,1)],grid[(*a,-1)],grid[(*b,-1)]],rect('rail'))
def jetty_far():
 # Use diagonal folds under the side rails to support both tips of each pile.
 sides={};bottom={}
 for s in [-1,1]:
  a=V(s*.995,2.186,-4)
  b=V(s*.995,2.186,4)
  P=[a];Q=[a]
  for z in [-3,0,3]:
   p=V(.949*s,2.178,z-.215)
   q=V(.949*s,2.178,z+.195)
   c=V(1.171*s,2.646 if z else 2.398,z)
   if z==-3 and s<0:p=a
   if z==3 and s>0:q=b
   f=V(1.047*s,-2,z)
   P.extend([p,c,q]);Q.extend([p,q])
   for x,y in [(p,q),(q,c),(c,p)]:
    face([x,y,f],[tex('farPole',u,v) for u,v in [(0,1),(1,1),(.49,0)]],s>0)
  P.append(b);Q.append(b)
  sides[s]=P;bottom[s]=Q
 L,R=sides[-1],sides[1]
 for i in range(len(L)-1):
  p=[L[i],L[i+1],R[i+1],R[i]]
  face(p,[tex('farDeck',.5+.42*x,t) for (x,y,z),t in zip(p,[0,1,1,0])])
 loop=bottom[-1]+bottom[1][::-1]
 for a,b in zip(loop,loop[1:]+loop[:1]):
  face([b,a,V(0,1.868,0)],[tex('farRib',0,.99),tex('farRib',1,.99),tex('farRib',.5,.76)])
def wreck_far():
 # The lowest row of the wreck is normally in the sand. A triangular keel supports the upper silhouette.
 spine=[]
 for z,y in [(-4.52,-.446),(.385,-.38),(1.89,-.237),(3.41,.012),(4.542,.337)]:
  spine.append([V(-.347,y+.276,z),V(-.592,y-.296,z),V(-.06,y-.25,z)])
 cap(spine[0],'farWet',True)
 def strip(P,Q,k='farWet',miss=()):
  for i in range(len(P)):
   if i in miss:continue
   j=(i+1)%len(P)
   face([P[i],P[j],Q[j],Q[i]],rect(k))
 def peak(P,c,k='farRib'):
  for i in range(len(P)):
   face([P[i],P[(i+1)%len(P)],c],[tex(k,0,.2),tex(k,1,.2),tex(k,.49,1)])
 for i in range(4):strip(spine[i],spine[i+1],miss=[2]+([0] if i==1 else []))
 peak(spine[-1],V(.63,1.989,5.5))
 # the heavy side with three surviving strakes
 P=spine[0];Q=spine[1]
 base=[P[2],P[0],Q[0],Q[2]]
 A=[V(1.794,.09,-4.45),V(1.665,.388,-4.32),V(1.947,.61,.53),V(2.26,.216,.644)]
 B=[V(2.611,1.778,-4.442),V(2.288,1.702,-4.34),V(2.739,1.367,.005),V(3.105,1.386,.14)]
 strip(base,A);strip(A,B)
 # tapered ragged crown
 C=[V(3.172,2.094,-1.79),V(2.52,2.039,-2.39)]
 # Pinch in the base of each protruding frame.
 E=[V(2.769,1.835,-3.79),V(2.48,1.956,-3.16)]
 F=[V(3.176,1.89,-.615),V(2.675,1.832,-1.16)]
 for pts in [[B[3],B[0],E[0]],[B[3],E[0],C[0]],[B[3],C[0],F[0]],[B[1],B[2],F[1]],[B[1],F[1],C[1]],[B[1],C[1],E[1]]]:
  face(pts,rect('farWet')[:3])
 for a,b,c,d,e,f,i in [(B[0],B[1],C[1],C[0],E[0],E[1],0),(C[0],C[1],B[2],B[3],F[0],F[1],1)]:
  if i==0:
   peak([a,b,e],V(2.181,2.633,-4.207))
   face([e,b,f],rect('farWet')[:3])
   face([e,f,d],rect('farWet')[:3])
   peak([f,c,d],V(2.48,2.928,-2.796))
  else:
   peak([a,b,f],V(2.67,3.206,-1.44))
   face([a,f,e],rect('farWet')[:3])
   face([e,f,c],rect('farWet')[:3])
   peak([e,c,d],V(2.66,3.193,-.002))
 # Remaining exposed frames
 for i,(z,f) in enumerate([(1.4,.906),(2.8,.81),(4.2,.72)]):
  P,Q=spine[i+1:i+3]
  a,b,c,d=P[2],P[0],Q[0],Q[2]
  r=[V(f*2.939,1.296,z-.21),V(f*2.36,1.24,z-.05),V(f*2.806,1.298,z+.246)]
  for p in [[a,b,r[1],r[0]],[b,c,r[1]],[c,d,r[2],r[1]],[d,a,r[0],r[2]]]:face(p,rect('farWet')[:len(p)])
  peak(r,V(f*2.65,f*3.214,z))
 # broken mast with the plaque picked out in its own trim
 P,Q=spine[1:3];base=[P[0],P[1],Q[1],Q[0]]
 # Bend the left side around the narrow foot of the yard
 B=[V(-2.905,1.627,.724),V(-2.604,1.089,.708),V(-2.69,1.146,.986)]
 for pts in [[P[0],P[1],B[1],B[0]],[P[1],Q[1],B[2],B[1]],[Q[1],Q[0],B[2]],[Q[0],P[0],B[0],B[2]]]:face(pts,rect('farPole')[:len(pts)])
 D=[V(-4.388,2.296,.91),V(-4.22,1.704,.91),V(-4.181,1.967,1.115)]
 strip(B,D,'farRib',miss=[1])
 peak(D,V(-5.225,2.571,1.021))
 # hang the horn shield from the lower face
 tip=V(-4.028,.398,.93)
 for p,uv in [([B[1],B[2],tip],[(1,.72),(1,.9),(0,0)]),([B[2],D[2],tip],[(1,0),(0,1),(0,0)]),([D[2],D[1],tip],[(.1,.92),(.4,.78),(0,0)]),([D[1],B[1],tip],[(0,1),(1,0),(0,0)])]:
  face(p,[tex('farHorn',*t) for t in uv])
 # unify nearly collinear edges below the sand
 contract({idx(spine[2][1]):spine[4][1],idx(spine[3][1]):spine[4][1],idx(spine[0][0]):spine[0][2],idx(spine[0][1]):spine[1][1],idx(spine[3][0]):spine[4][0],idx(A[1]):A[0],idx(spine[2][0]):spine[1][0]})
def contract(points):
 # Collapse bracing edges in the buried keel to give more vertices to the silhouette.
 old=verts[:];faces=tris[:];start()
 for ids,uv in faces:face([points.get(i,old[i]) for i in ids],uv)
