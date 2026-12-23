"""Direct low-poly surface construction. A loop is ordered CCW looking down
the growth axis. Shared indices form the seams between the leaf lobes."""
from math import pi,tau,sin,cos,atan2,sqrt,exp
import numpy as np
from layout import *
V=lambda *x:np.array(x,dtype=float)
Z=V(0,0,1)
def ray(a):return V(cos(a),sin(a),0)
def unit(p):return p/np.linalg.norm(p)
def mix(a,b,t):return (1-t)*a+t*b
def angle(d):return atan2(d[1],d[0])
def spin(L,i):return L[i:]+L[:i]
class Model:
 def __init__(s,n):
  s.name=n;s.p=[];s.f=[];s.uv=[];s.tags=[];s.panels=[]
 def pt(s,p):
  s.p.append(np.array(p,dtype=float));return len(s.p)-1
 def loop(s,n,fn):
  return [s.pt(fn(i,tau*i/n)) for i in range(n)]
 def face(s,ids,mat,uv):
  x,y,w,h=rects[mat]
  def tex(u,v):
   return ((x+pad+.5+u*(w-2*pad-1))/1024,1-(y+pad+.5+v*(h-2*pad-1))/1024)
  if len(ids)==4:
   s.panels.append((len(s.f),ids))
   a,b,c,d=[s.p[j] for j in ids]
   if np.linalg.norm(a-c)<np.linalg.norm(b-d):parts=[(0,1,2),(0,2,3)]
   else:parts=[(0,1,3),(1,2,3)]
  else:parts=[(0,1,2)]
  for part in parts:
   s.f.append(tuple(ids[i] for i in part));s.tags.append(mat)
   s.uv.append([tex(*uv[i]) for i in part])
 def bridge(s,L,H,n,v,b,reps=1,skip=None,patch=None):
  # monotone walk round unequal loops with per-wedge texture repeats
  i=j=0;m=len(L);k=len(H)
  while i<m or j<k:
   a= (i+.5)*k; c=(j+.5)*m
   advanceA=a<=c;advanceB=c<=a
   if m==k:advanceA=advanceB=True
   ids=[L[i%m]];uv=[(i/m,v)]
   if advanceA:ids.append(L[(i+1)%m]);uv.append(((i+1)/m,v))
   if advanceB:ids.append(H[(j+1)%k]);uv.append(((j+1)/k,b))
   ids.append(H[j%k]);uv.append((j/k,b))
   if type(v) is list or type(b) is list:
    uv=[(u,z[round(u*len(z))%len(z)] if type(z) is list else z) for u,z in uv]
   if reps>1:
    seg=int(((i+.5)/m if advanceA else (j+.5)/k)*reps)
    uv=[(max(0,min(1,u*reps-seg)),z) for u,z in uv]
   if skip is None or i not in skip:
    if patch is not None and i in patch:patch[i](ids,n,uv)
    else:s.face(ids,n,uv)
   i+=advanceA;j+=advanceB
 def cap(s,L,p,n,v,z,rev=False,reps=1):
  m=len(L)
  for i,a in enumerate(L):
   j=(i+1)%m
   u=(i*reps%m)/m
   uv=[(u,v[i] if type(v)is list else v),(min(1,u+reps/m),v[j] if type(v)is list else v),(min(1,u+.5*reps/m),z)]
   ids=[a,L[j],p]
   s.face(ids[::-1] if rev else ids,n,uv[::-1] if rev else uv)
 def bounds(s):
  return np.min(s.p,0),np.max(s.p,0)
 def align(s,L,idx,ctr):
  d=angle(s.p[idx]-ctr)
  return spin(L,min(range(len(L)),key=lambda i: -cos(angle(s.p[L[i]]-ctr)-d)))
 def band(s,L,H,n,v,b,rep=1):
  # round unequal rims to a multiple of each repeat, without clamping
  if rep==1:return s.bridge(L,H,n,v,b)
  for seg in range(rep):
   a1,a2=[round(len(L)*j/rep) for j in [seg,seg+1]]
   b1,b2=[round(len(H)*j/rep) for j in [seg,seg+1]]
   m=a2-a1;k=b2-b1;i=j=0
   while i<m or j<k:
    left=(i+.5)*k;right=(j+.5)*m
    l=[(L,(a1+i)%len(L),i/m,v)]
    if left<=right:i+=1;l.append((L,(a1+i)%len(L),i/m,v))
    if left>=right:l.append((H,(b1+j+1)%len(H),(j+1)/k,b));j+=1
    jj=j-int(left>=right)
    l.append((H,(b1+jj)%len(H),jj/k,b))
    s.face([A[idx] for A,idx,u,w in l],n,[(u,w[idx] if type(w)is list else w) for A,idx,u,w in l])
def start_tree(s,birch):
 n=6 if birch else 8
 a0=-pi/2+(.2 if birch else -.08)
 rows=[(-.539,0,0,.19,0),(.03,.0,0,.19,.07),(.85,-.015,.01,.158,.09),(1.62,.057,-.01,.154,.07),(2.22,.072,.01,.16,.0)] if birch else [(-.809,0,0,.415,-.14),(.04,0,0,.469,0),(.56,-.048,.008,.35,.18),(1.57,.048,-.01,.35,.20)]
 mat='white' if birch else 'wood'
 vs=[1,.89,.64,.46,.29] if birch else [1,.88,.68,.48]
 for j,(z,x,y,r,tw) in enumerate(rows):
  R=s.loop(n,lambda i,a: V(x,y,z+.055*sin(a*3+j) if j else z)+ray(a+a0+tw)*r*(1+(.2 if j==1 else .066)*cos(a*n/2+j*.17)))
  if j:s.band(last,R,mat,vs[j-1],vs[j],2)
  last=R
 arms={}
 for h,j in enumerate([0,1 if birch else 2]):
  L=spin(R,h*n//2)[:n//2+1]
  path=[(.288,.015,2.54,.12),(.54,.10,2.99,.082)] if birch else [(.446,-.065,2.135,.245),(.967,-.022,2.556,.196)]
  for k,(x,y,z,r) in enumerate(path):
   ax=a0+pi/2+h*pi
   C=ray(ax)*x+ray(ax+pi/2)*y+Z*(z-.16*h)+V(.035,0,0)
   H=s.loop(len(L),lambda i,a:C+r*(ray(a+ax-pi/2)-.48*sin(a)*Z))
   s.band(L,H,mat,vs[-1] if k==0 else .19,.19 if k==0 else .019)
   L=H
  arms[j]=L
 return arms
def treetop(s,arms,kind):
 from canopy import socket
 socket(s,arms,kind)
def pine(s):
 for j,(x,z,r,rot) in enumerate([(0,-.4,.354,0),(-.02,.18,.351,.058),(-.083,2.04,.244,.16)]):
  H=s.loop(5,lambda i,a:V(x,0,z)+ray(a+rot)*r*(1+.094*cos(3*a)))
  if j:s.band(L,H,'bark',1 if j==1 else .771,.771 if j==1 else .011,2)
  L=H
 # A rising spiral of skirts. The shoulder of each branch continues
 # into the inside of the next one above it, like a deep zigzag pleat.
 start=len(s.p)
 for j,(x,y,z,r,n,k,rot) in enumerate([(-.106,.015,1.81,1.737,16,8,.09),(-.155,-.035,3.015,1.586,14,7,.45),(.015,-.065,4.205,1.31,12,6,.07),(.247,.039,5.424,1.018,10,5,.34)]):
  def ring(m,h,w,tw,mode):
   def fun(i,a):
    a+=tw
    f=cos(i*pi) if mode==0 else 0
    wave=sin(3*a+1.74*j+.6)+.62*sin(a-.61*j)+.51*cos(a*2+j)
    rr=r*w*(1+.043*wave+.117*f+.047*sin(a*5+1.91*j))
    droop=[.15,.111,.063][mode]*wave+.217*f
    if j==3:droop*=0.81
    return V(x+(.044+j*.068)*h,y+.054*sin(2*h+j),z+h-droop)+ray(a+.044*f+.047*sin(a*2-j))*rr
   return s.loop(m,fun)
  tips=ring(n,0,.908,rot,0)
  shoulder=ring(k,.628,.756,rot+.094,1)
  points=[.815+.055*cos(i*pi)+.054*sin(i*2+j*3) for i in range(n)]
  light=[.507+.075*sin(i*3.+j*1.6) for i in range(k)]
  if j:L=s.align(L,tips[0],np.mean([s.p[l] for l in L],axis=0))
  s.band(L,tips,'fir',.037,[.247+.075*cos(i*pi) for i in range(n)],3 if j<2 else 2)
  s.band(tips,shoulder,'fir',points,light,3 if j<2 else 2)
  if j<3:
   L=ring(5,1.153,0.52,rot+.148,2)
   s.band(shoulder,L,'fir',light,.127,2)
  else:
   L=s.loop(4,lambda i,a:V(.632,.075,6.78+.113*cos(2*a+.2))+ray(a+rot)*.353)
   s.band(shoulder,L,'fir',light,.743,2)
   s.cap(L,s.pt(V(1.003,.002,7.40)),'fir',.743,.995)
 pts=np.array(s.p[start:])
 pts[:,:2]=-1.75+(pts[:,:2]-pts[:,:2].min(0))*3.5/np.ptp(pts[:,:2],0)
 s.p[start:]=list(pts)
def build(n):
 s=Model(n)
 if n in ['birch','oak']:treetop(s,start_tree(s,n=='birch'),n)
 elif n=='pine':pine(s)
 else:globals()[n.replace('-','_')](s)
 if n in ('oak-far','pine-far','old-far','birch-far'):
  from distance import match
  match(s,n[:-4])
 # Discard the unused grid points in the post-office cutout.
 used=sorted(set(v for face in s.f for v in face))
 remap={j:i for i,j in enumerate(used)}
 s.p=[s.p[j] for j in used]
 s.f=[tuple(remap[j] for j in f) for f in s.f]
 from texels import adjust
 adjust(s)
 return s
def soften(s,ids,t):
 v=np.array(s.p)
 adj=[set() for x in s.p]
 for f in s.f:
  for x in f:adj[x].update(f)
 for i in ids:s.p[i]=mix(v[i],v[list(adj[i])].mean(0),t)
def postoffice(s,wall):
 # Fourteen edges of a window in the actual trunk. A lip of freshly
 # exposed heartwood rolls back into a deep shady recess.
 loop=wall[0]+[w[-1] for w in wall[1:]]+wall[-1][-2::-1]+[w[0] for w in wall[-2:0:-1]]
 shape=[(-.54,.41),(-.27,.38),(0,.37),(.27,.38),(.54,.41),(.53,.9),(.53,1.61),(.432,1.91),(.25,2.057),(-.023,2.114),(-.27,2.05),(-.46,1.88),(-.547,1.61),(-.56,.9)]
 def contour(scale,y,arc):
  return [s.pt(V(x*scale,y+arc*(x*x-.06)+.114*(z-1.),1.22+(z-1.22)*scale)) for x,z in shape]
 L=contour(1.098,-1.382,.35)
 M=contour(1.,-1.32,.31)
 B=[s.pt(V(x*.957,-.676,1.22+(z-1.22)*.976)) for x,z in shape]
 s.band(loop,L,'rim',1,.52,4);s.band(L,M,'rim',.52,.05,4)
 s.band(M,B,'shade',.99,.019,14)
 c=s.pt(V(0,-.676,1.28))
 for i,q in enumerate(B):
  ids=[q,B[(i+1)%len(B)],c]
  s.face(ids,'nook',[(.49+.845*s.p[k][0],.99-.515*(s.p[k][2]-.371)) for k in ids])
 # chamfered remnants of the service ledge and upper sorting shelf
 for j,(w,y,z,dep,th) in enumerate([(.496,-1.486,.936,.807,.142),(.461,-1.062,1.54,.384,.134)]):
  outline=[(-w+.086,y),(w-.085,y+.012),(w,y+.098),(w,y+dep),(-w,y+dep),(-w,y+.07)]
  last=None
  for h,f,v in [(z-th,.946,.97),(z-.064,1,.47),(z,.958,.01)]:
   R=[s.pt(V(x*f,(r-y-dep*.5)*f+y+dep*.5,h)) for x,r in outline]
   if last:s.band(last,R,'rim',old,v,2)
   else:s.cap(R,s.pt(V(0,y+dep/2,h)),'shade',.21,.015,True)
   last=R;old=v
  for i,k in enumerate(R):
   ids=[R[i-1],k] if i>0 else None
   if 1<=i<=len(R)-2:
    ids=[R[0],R[i],R[i+1]]
    s.face(ids,'board',[(.5+s.p[l][0]/(w*2),(s.p[l][1]-y)/dep) for l in ids])
 # Brass winged-letter badge fixed to an oval sign above the opening
 C=V(-.001,-1.299,2.578)
 prev=None
 for a,y in [(.907,.138),(1,.065),(.968,0.)]:
  R=s.loop(12,lambda i,t: C+V(.603*cos(t)*a,y+.063*cos(t)**2,.216*sin(t)*a))
  if prev:s.bridge(prev,R,'shade',.13,.63)
  else:s.cap(R,s.pt(C+V(0,.18,0)),'shade',.3,.04,True)
  prev=R
 middle=s.pt(C+V(0,-.04,0))
 for i in range(12):
  f=[R[i-1],R[i],middle]
  s.face(f,'sign',[(.5+s.p[v][0]*.84,.495-(s.p[v][2]-C[2])*2.29) for v in f])
def old(s):
 n=24
 # Undulating buttresses continue as six spiralling ribs above the roots.
 rows=[(-2.008,1.18,.047,0,0),(-.238,1.976,.51,0,-.047),(.28,1.57,.39,0,-.025),(.93,1.308,.21,.0,.018),(1.648,1.188,.126,0,.042),(2.301,1.125,.092,.026,.099),(3.31,1.019,.114,.048,.275),(4.297,.942,.146,-.067,.497),(4.996,1.085,.105,-.012,.749)]
 walls=[]
 for j,(z,r,dr,x,tw) in enumerate(rows):
  R=[]
  for i in range(n):
   a=i*tau/n-pi/2
   b=a+tw
   delta=(cos(6*a+.47)+.18*sin(4*a+1)+.21*sin(2*a-.9))*dr
   q=V(x,sin(j*.86)*.051,z)+ray(b)*(r+delta)
   if j>=6:q[2]+=.096*sin(3*a+j)
   if j in range(2,6) and (i<=2 or i>=n-2):
    l=(i+2)%n-2;t=j-2
    q=V(l*[.358,.353,.342,.316][t],[ -1.478,-1.266,-1.186,-1.115 ][t]+[.152,.135,.12,.104][t]*(l/2)**2,([.214,.217,.214],[.913,.92,.93],[1.658]*3,[2.302,2.23,2.026])[t][abs(l)])
   R.append(s.pt(q))
  if j>=2 and j<=5:walls.append(spin(R,-2)[:5])
  if j:
   vv=[1,.508,.29,.073,.802,.58,.241,.0,.728]
   skip={n-2,n-1,0,1} if 3<=j<=5 else None
   if j==1:s.bridge(last,R,'heart',1,0,24)
   elif j==2:s.bridge(last,R,'heart',.862,.36,8)
   elif j==3:s.bridge(last,R,'heart',.36,0,8,skip=skip)
   else:s.bridge(last,R,'heart',1 if j in (4,8) else vv[j-1],vv[j],8,skip=skip)
  last=R
 postoffice(s,walls)
 # Fork by sharing radial edges across the crown of the bole.
 R=spin(R,1)
 center=s.pt(V(.04,.012,5.45))
 mid=[s.pt(ray(-pi/2+.749+(1+4*j)*pi/12)*.586+Z*(5.186+.09*cos(j*3.2))) for j in range(6)]
 arms={}
 for j in range(6):
  L=spin(R,j*4)[:5]+[mid[(j+1)%6],center,mid[j]]
  az=-.15+j*pi/3
  for l,(r,z,w,off,up) in enumerate([(1.5,5.531,.465,.159,.778),(2.468,5.894,.364,.068,.615),(3.234,6.672,.283,-.021,.942)]):
   a=az+off+.044*sin(j*5+l)
   C=ray(a)*r+Z*(z+.083*cos(j*2.6+l*.78))
   N=ray(a)*up-Z*sqrt(1-up**2)
   F=ray(a+pi/2)
   R2=s.loop(8,lambda i,t:C+(N*cos(t-1.571)+F*sin(t-1.571))*w*(1+.093*sin(3*t+l)))
   s.band(L,R2,'wood',[.825,.588,.294][l],[.588,.294,.028][l],2)
   L=R2
  arms[j]=L
 treetop(s,arms,'old')
 soften(s,range(168,216),.21)
 soften(s,range(337,486),.23)
# Paired ground sockets in Blender coordinates. Arches run along the
# centerlines, so that neither the winding nor the thorns can move a foot.
anchors=[
 ((7.35049934,-1.49001998),(-7.35049934,1.49001995),17.0),
 ((4.47124357,-8.30933514),(1.52875643,4.30933523),12.0),
 ((-.00234388113,6.5653882),(-7.99765606,-4.5653882),14.0),
 ((9.0593689,-.74621475),(2.9406312,4.74621487),8.0),
 ((-10.29777832,-2.26429555),(-3.70222178,-1.73570445),7.0)]
burial=[(.12087727,.14215159),(.03453302,.17741299),(.05235219,.15381575),(.18354058,.09828615),(.04678774,.14352250)]
def seat(s,start,n,k,j):
 for side,r in enumerate([start,start+(n-1)*k]):
  block=np.array(s.p[r:r+k])
  block-=np.mean(block,axis=0)
  block[:,2]*=burial[j][side]/max(1.e-5,-np.min(block[:,2]))
  block+=V(*anchors[j][side],-2)
  s.p[r:r+k]=list(block)
def trails(giant,j,N):
 from thicket import curve
 return curve(giant,j,N)
def pathframes(P):
 tangent=np.gradient(P,axis=0)
 a=unit(P[-1]-P[0])
 n=unit(np.cross(a,Z))
 res=[]
 for j,p in enumerate(P):
  t=unit(tangent[j])
  u=unit(np.cross(n,t))
  v=np.cross(t,u)
  res.append((u,v,t))
 return res
def tube(s,path,radii,k,spin,pattern,mat,wrap,tile):
 frames=pathframes(path)
 for j,(C,(u,v,t),width) in enumerate(zip(path,frames,radii)):
  def p(i,a):
   ang=a+spin*j
   return C+width*(cos(ang)*u+sin(ang)*v)*(1+.118*cos(2*a-.2*j))
  H=s.loop(k,p)
  if j:
   s.bridge(L,H,mat,1-((j-1)%tile)/tile,1-((j-1)%tile+1)/tile,wrap,patch=pattern.get(j-1))
  L=H
def briar(s):
 from thicket import plants
 plants(s,True)
def snag(s):
 from thicket import plants
 plants(s,False)
def groom(big,counts):
 paths=[trails(big,j,n) for j,n in enumerate(counts)]
 # Resolve the weave at each crossing, keeping both ends pinned.
 def interp(n):
  delta=np.linspace(0,n-1,(n-1)*8+1)[:,None]-np.arange(n)[None,:]
  return np.maximum(1-abs(delta),0)
 W=[interp(n) for n in counts]
 original=[p.copy() for p in paths]
 for _ in range(48):
  done=True
  for j,P in enumerate(paths):
   for k,Q in enumerate(paths[:j]):
    sep=W[j]@P
    diff=sep[:,None,:]-(W[k]@Q)[None,:,:]
    dist=np.sum(diff**2,2)
    a,b=np.unravel_index(np.argmin(dist),dist.shape)
    # Do not accumulate a repulsion at the two anchored feet already
    # closer than the target clearance. Distribute it over moving samples.
    gap=(1.535 if big else .385)-sqrt(dist[a,b])
    if (a==0 or a==len(diff)-1) and (b==0 or b==diff.shape[1]-1):continue
    if gap<.0001:continue
    done=False
    push=unit(diff[a,b])*gap*.59
    for F,i,sign in [(P,a,1),(Q,b,-1)]:
     d=(np.arange(len(F))-i/8)
     response=np.exp(-(d/(1.47 if big else 1.04))**2)
     response[0]=response[-1]=0
     F+=sign*response[:,None]*push
  if big and _<32:
   for q in paths:
    q[1:-1]=.86*q[1:-1]+.07*(q[2:]+q[:-2])
   for q,src in zip(paths,original):q[1:-1]+=.156*(src[1:-1]-q[1:-1])
  if done and _>31:break
 return paths
def bush(s):
 def rim(i,a,z,r,off,scallop,dip):
  k=.84*cos(5*a+.7)+.45*cos(a*3-2)+.24*cos(2*a-1.3)
  t=a+off;w=r*(1+scallop*k)
  return V(.025+1.091*w*cos(t)-.081*z,.022+.707*w*sin(t),z-dip*k+.043*sin(t+3.1))
 prev=s.loop(10,lambda i,a:V(.025+.716*cos(a),.014+.515*sin(a),-.149))
 val=.993
 # The bloom tile was painted over a crop of the same leaf painting.
 # Project its surrounding edges back onto that crop, to the texel.
 box=(47,105,153,192)
 left,top,right,base=box
 U=[.5*(1-(right-left)/285), (left+1.55)/285,(right-2.55)/285]
 v1=(base-3.1)/257
 v2=(top+1.7)/257
 for j,(m,z,r,ofs,k,delta,b) in enumerate([(15,.206,.862,-.09,.114,.085,v1),(15,.552,.929,-.032,.077,.078,v2),(9,.827,.696,.126,.079,.049,.22),(6,.973,.337,.175,.057,.024,.093)]):
  H=s.loop(m,lambda i,a:rim(i,a,z,r,ofs,k,delta))
  if j==1:
   for i in range(m):
    L=[prev[i],prev[(i+1)%m],H[(i+1)%m],H[i]]
    if i%3==1:
     C=np.mean([s.p[k] for k in L],axis=0)
     d=unit(C-V(.0,0,.214));c=s.pt(C+.042*d)
     coords=[(.015,.975),(.985,.975),(.985,.025),(.015,.025)]
     for l in range(4):
      s.face([L[l-1],L[l],c],'bloom',[coords[l-1],coords[l],(.5,.49)])
    else:
     u,v=(0,U[1]) if i%3==0 else (U[2],1.)
     s.face(L,'birch',[(u,v1),(v,v1),(v,v2),(u,v2)])
  elif j==0 or j==2:
   start=len(s.f)
   s.band(prev,H,'birch',val,b,5)
   x,y,w,h=rects['birch']
   for i in range(start,len(s.f)):
    for k,idx in enumerate(s.f[i]):
     ring=H if not j else prev
     if idx in ring:
      col=ring.index(idx)%3
      if col:s.uv[i][k]=((x+pad+.5+(w-11)*U[col])/1024,s.uv[i][k][1])
  else:s.band(prev,H,'birch',val,b,2)
  prev=H;val=b
 s.cap(prev,s.pt(V(-.155,.031,1.047)),'birch',val,.003)
 P=np.array(s.p)
 P[:,:2]=[-.977,-.683]+(P[:,:2]-P[:,:2].min(0))*[2.031,1.403]/np.ptp(P[:,:2],0)
 s.p=list(P)
def simple_tree(s,n):
 # Closed distance profiles are built from the same trunk shoulder,
 # undercut, outer contour and apex heights.
 if n=='birch':
  rows=[(3,-.539,.247,.237,0,0),(3,2.642,.244,.215,.044,.2),(5,3.32,1.483,1.195,-.066,.13),(6,4.446,1.37,1.145,.034,.25),(4,5.393,1.053,.81,.121,.525)]
  tex='lbirch';vt=[.941,.17,.785,.43,.215];top=(.147,.053,6.04)
 else:
  rows=[(3,-.4,.382,.424,0,0),(3,1.666,.317,.283,-.041,.02),(6,1.76,1.904,1.788,-.041,.085),(4,3.401,1.675,1.57,-.056,.86),(3,5.625,1.164,1.026,.314,.45)]
  tex='lfir';vt=[.96,.21,.891,.625,.315];top=(.991,.01,7.4)
 for j,(m,z,rx,ry,x,t) in enumerate(rows):
  a0=-pi/2+t
  L=s.loop(m,lambda i,a: V(x+rx*cos(a+a0),ry*sin(a+a0),z+(0 if j<2 else .152*sin(3*a+j*2)+.135*sin(a+1))))
  if not j:
   for i in range(1,m-1):s.face([L[0],L[i+1],L[i]],'lwood',[(.04,.92),(.5,.82),(.61,1)])
  elif j==1:
   s.band(prev,L,'lwhite' if n=='birch' else 'lbark',.94,.09,3)
  else:s.band(prev,L,tex,.957 if j==2 else vt[j-1],vt[j],2 if m>3 else 1)
  prev=L
 s.cap(L,s.pt(V(*top)),tex,vt[-1],.01)

def oak_far(s):fork_distance(s)
def pine_far(s):simple_tree(s,'pine')
def birch_far(s):simple_tree(s,'birch')
def old_far(s):
 # All six limbs receive their own open window in the distance model.
 a0=-.15-pi/6
 for j,(r,z) in enumerate([(2.62,-2.008),(1.65,.25),(1.244,3.13),(1.212,4.968)]):
  L=s.loop(6,lambda i,a:ray(a+(a0 if j==3 else -pi/3))*r*(1+.06*cos(3*a))+Z*z)
  if not j:
   for i in range(1,5):s.face([L[0],L[i+1],L[i]],'lwood',[(.06,.92),(.56,.82),(.62,.99)])
  elif j==2:
   for i in range(6):
    Q=[prev[i],prev[(i+1)%6],L[(i+1)%6],L[i]]
    if i==5:
     s.face(Q,'lpost',[(.01,.997),(.99,.997),(.99,.003),(.01,.003)])
    else:s.face(Q,'lwood',[(.025,.862),(.984,.862),(.984,.326),(.025,.326)])
  else:s.band(prev,L,'lwood',[.925,.736,.317][j-1],[.736,.317,.077][j-1],3)
  prev=L
 center=s.pt(V(.02,0,5.348))
 hub=s.pt(V(.1,.01,7.785))
 def skirt(i,a):
  a+=a0
  b=cos(6*(a+.13))
  return ray(a)*V(4.333,4.092,0)*(1+.138*b)+Z*(7.529-.462*b+.244*sin(3*a+1.92))
 skirt=s.loop(18,skirt)
 for j in range(6):
  A=spin(prev,j)[:2]+[center]
  t=j*pi/3-.15
  C=ray(t)*3.048+Z*(6.642+.144*sin(t*3+1.92))
  M=s.loop(3,lambda i,a:C+.428*ray(a+t-pi/3)-Z*(.225*cos(a-pi/3)))
  B=spin(skirt,j*3)[:4]+[hub]
  s.band(A,M,'lwood',.741,.26)
  s.band(M,B,'lgold',.978,.778)
 L=skirt
 for m,z,r,ofs,v,b in [(18,8.69,5.222,.137,.778,.595),(13,9.972,4.45,.05,.595,.411),(8,11.699,2.601,.29,.411,.161)]:
  def point(i,a):
   a+=ofs+a0
   q=cos(6*(a+.13))
   return ray(a)*V(r,r*.96,0)*(1+(.079 if m!=8 else .037)*q)+V(-.257*(z-8.91),.025,z+.274*sin(3*a+1.92)+.221*cos(2*a+.745))
  H=s.loop(m,point)
  s.band(L,H,'lgold',v,b,3);L=H
 s.cap(L,s.pt(V(-.726,.115,12.521)),'lgold',.161,.01,reps=2)
def snag_far(s):
 bottom=s.pt(V(-.061,.018,.505))
 top=s.pt(V(-.137,.008,1.953))
 rim=[];inside=[]
 for j in range(4):
  a=j*pi/2-.286
  C=V(.112,-.021,-.333)+ray(a)*V(1.104,1.285,1)
  L=s.loop(3,lambda i,t:C+V(.314,.391,0)*ray(a+t-tau/3))
  s.face(L[::-1],'lvine',[(.2,.2),(.55,.25),(.26,.44)])
  t=a+.78
  M=V(.074,-.031,1.253+.229*sin(3*a+.98))+ray(t)*V(.737,.868,0)
  R=s.loop(3,lambda i,b:M+ray(t+b-tau/3)*.419+Z*(.181*sin(t+b+.481)))
  rim+=R
  inside.extend((R[0],R[2]))
  s.band(L,R,'lvine',.982,.012)
 s.cap(inside,bottom,'lvine',.716,.989,True,reps=2)
 for i,v in enumerate(rim):
  if i%3==1:s.face([rim[i-1],v,top],'lrose',[(.003,.884),(.992,.953),(.479,.01)])
  else:s.face([rim[i-1],v,top],'lvine',[(.024,.784),(.96,.738),(.46,.016)])
def briar_far(s):
 from checks import intersections
 paths=groom(True,[24,17,18,15,12])
 cand=[];N=[11,9,9,8,7]
 for j,(P,n) in enumerate(zip(paths,N)):
  t=np.linspace(0,len(P)-1,n)
  samples=np.array([np.interp(t,np.arange(len(P)),r) for r in P.T]).T
  if j==0:
   samples[1]+=V(-.20,-.92,0)
   samples[2]+=V(.65,-.72,0)
   samples[7]+=V(.0,-.45,0)
  if j==3:
   samples[1]+=V(.36,.65,0)
   samples[2]+=V(-.56,1.46,0)
  if j==2:
   samples[-3:-1]+=V(.27,-.83,0)
   samples[4]+=V(-.38,.47,0)
  if j==4:samples[3:5]+=V(-.06,.55,0)
  start=len(s.p);idx=len(s.panels)
  rad=[(.848 if j<3 else .768)-(.136 if j<3 else .136)*sin(pi*i/(n-1)) for i in range(n)]
  if j in [1,3]:rad[-1]=.646
  if j==0:
   samples[5,2]+=.514
   rad[3:8]=[1.213,1.327,1.374,1.18,1.064]
  tube(s,samples,rad,3,.168,{},'lvine',1,2)
  seat(s,start,n,3,j)
  for f,L in s.panels[idx:]:
   pts=np.array([s.p[l] for l in L]);a,b,c,d=pts
   N=unit(np.cross(c-a,d-b));C=pts.mean(0)
   if j==0 and N[1]<.115 and C[2]>6.2:
    # Carry pink across the switch using the highest loop's front panels.
    x,y,w,h=rects['lrose']
    flower={L[i]:((x+pad+.5+(w-11)*u)/1024,1-(y+pad+.5+(h-11)*v)/1024) for i,(u,v) in enumerate([(0,1),(1,1),(1,0),(0,0)])}
    for idx in [f,f+1]:s.uv[idx]=[flower[t] for t in s.f[idx]]
   if min(s.p[l][2] for l in L)>-.12:cand.append((j,f,L,C,N))
  for loop in [[start+2,start+1,start],[start+3*n+i-3 for i in range(3)]]:
   s.face(loop,'lvine',[(.21,.11),(.83,.51),(.06,.58)])
 # Bridge four nearby stems at the crossings. No interior caps.
 ranks=[]
 for j,f,L,a,m in cand:
  for k,g,R,b,n in cand:
   if k>=j:continue
   D=unit(b-a)
   if D@m<.177 or D@n>-.177:continue
   ranks.append((np.linalg.norm(b-a)+1.3*(D@n-D@m),j,k,f,g,L,R))
 components=list(range(5))
 cut=[]
 for score,j,k,f,g,L,R in sorted(ranks):
  if components[j]==components[k] or f in cut or g in cut:continue
  def length(Q):
   return sum(np.linalg.norm(s.p[p]-s.p[q]) for p,q in zip(L,Q))
  for Q in sorted([spin(R[::-1],i) for i in range(4)],key=length):
   nf=len(s.f)
   s.band(L,Q,'lvine',.819,.238)
   if not [(a,b) for a,b in intersections(s,nf) if a not in [f,f+1,g,g+1]+cut]:
    cut.extend([f,f+1,g,g+1])
    components=[components[j] if x==components[k] else x for x in components];break
   del s.f[nf:];del s.tags[nf:];del s.uv[nf:]
  if len(set(components))==1:break
 for i in sorted(cut,reverse=True):
  for data in [s.f,s.uv,s.tags]:del data[i]

def fork_distance(s):
 axis=-pi/2-.087
 root=s.loop(3,lambda i,a:ray(axis+a)*.52+Z*(-.809))
 R=s.loop(4,lambda i,a:ray(axis+a)*.368+V(.038,0,1.577))
 s.face(root[::-1],'lwood',[(0,0),(1,0),(1,1)])
 s.band(root,R,'lwood',.961,.39)
 rim=s.loop(6,lambda i,a:ray(a+axis)*V(2.63,2.36,0)+Z*(3.36+.21*sin(a+.127)+.125*sin(3*a+1.535)))
 for j in range(2):
  A=spin(R,j*2)[:3]
  C=V(.971*(-1)**j,-.112*(-1)**j,2.688-j*.158)
  L=s.loop(3,lambda i,a:C+.249*ray(a+axis-pi/6+j*pi)-Z*(.102*sin(a-pi/6)))
  B=spin(rim,3*j)[:4]
  s.band(A,L,'lwood',.471,.168)
  s.band(L,B,'loak',.948,.786)
 H=s.loop(5,lambda i,a:ray(a+axis+.443)*V(2.113,1.923,0)+V(.018,-.03,4.757+.273*sin(a-.351)+.108*cos(3*a)))
 s.band(rim,H,'loak',.786,.401,2)
 s.cap(H,s.pt(V(-.422,.106,5.8)),'loak',.401,.033,reps=2)

