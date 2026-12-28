"""Ines • loop lofts, patch boundaries, branches. Studio coordinates are in mm."""
from math import *
import numpy as np
from collections import defaultdict
V=[]; F=[]; W=[]; C=[]; D=[]
def wt(bone,n=1,other='chest'):
 return {bone:n,other:1-n} if n<1 else {bone:1}
def v(p,w='head'):
 i=len(V); V.append(tuple(float(t) for t in p)); W.append(wt(w) if isinstance(w,str) else w.copy()); return i
def face(f,id,uv):
 assert len(f)==len(set(f))
 F.append(f); C.append(id);D.append(uv)
def ring(n,f,w='head'):
 return [v(f(i*2*pi/n),w) for i in range(n)]
def stitch(a,b,id,t=0,end=None,exclude=(),cut=0,split=(),shift=0):
 # Bridge two cyclic grids along common meridians.
 m,n=len(a),len(b); i=j=0
 while i<m or j<n:
  di=(i+1)*n;dj=(j+1)*m
  h= i/m-cut
  k=floor(h+1e-8)+cut
  f=[a[i%m]]; uv=[(i/m-k,t)]
  if di<=dj:
   i+=1; f.append(a[i%m]);uv.append((i/m-k,t))
  if dj<=di:
   f.append(b[(j+1)%n]);uv.append(((j+1)/n-k,t+1 if end is None else end))
  f.append(b[j%n]);uv.append((j/n-k,t+1 if end is None else end))
  if int(round((uv[0][0]+k)*m))%m not in exclude:
   face(f,id+''.join('+' for s in split if uv[0][0]+1e-6>=s),[(x+shift,y) for x,y in uv])
  if dj<=di:j+=1
def close(a,p,id,w='head',t=0):
 c=v(p,w)
 for i,q in enumerate(a): face([q,a[(i+1)%len(a)],c],id,[(i/len(a),t),((i+1)/len(a),t),((i+.5)/len(a),t+1)])
def hole(rows,l,r,base,top):
 def idx(i,j):
  row=rows[j];return row[i%len(row)]
 return ([idx(i,base) for i in range(l,r)] +[idx(r,j) for j in range(base,top)]+
         [idx(i,top) for i in range(r,l,-1)]+[idx(l,j) for j in range(top,base,-1)])
def rotate(a,i):
 return a[i:]+a[:i]
def stats(label):
 print(label,len(V),sum(len(f)-2 for f in F))
def arc(points,i):
 return np.array([np.interp(i,np.arange(len(points)),k) for k in zip(*points)])
def mirror(p,s):
 return np.array(p)*[s,1,1]
def both(r,l=None):
 if l==None:l=r
 return [*(np.array(q) for q in r),*(mirror(p,-1) for p in l[-2:0:-1])]
def lerp(a,b,t):
 return (1-t)*np.array(a)+t*np.array(b)
H=1564.94140625
# Edge of face, clockwise from part
edgeR=[(55,-241,1407),(85,-241,1367),(117,-236,1339),(154,-223,1318),(193,-209,1305),(228,-191,1301),(250,-173,1290)]
edgeL=[(-55,-241,1407),(8,-249,1357),(60,-250,1321),(118,-237,1298),(174,-216,1290),(222,-191,1298),(250,-173,1314)]
jaw=[(263,-150,1251),(274,-137,1200),(278,-127,1158),(280,-122,1113),(276,-119,1070),(269,-115,1032),(257,-111,1001),(236,-105,975),(206,-99,952),(173,-94,937),(134,-93,927),(91,-93,921),(46,-93,917),(0,-93,916)]
E=both(edgeR+jaw,edgeL+jaw)
# nose, then the full oval of the cheeks
nose=ring(10,lambda a:(19*sin(a),-328,1141+14*cos(a)))
close(nose,(0,-333,1141),'face')
for k,(rx,rz,y,cz) in enumerate([(29,22,-317,1141),(34,29,-304,1143),(55,47,-299,1147)]):
 R=ring(10 if k<2 else 20,lambda a:(rx*sin(a),y+(4 if k==2 else 2)*sin(a)**2,cz+rz*cos(a)))
 stitch(nose,R,'face',k+1);nose=R
for k,q in enumerate([.39,.58,.746,.87,.956,1]):
 R=[]
 for i,(x,y,z) in enumerate(E):
  # ease into the swept fringe and give both cheeks a generous pad
  a=pi*i/20
  mid=np.array((300*sin(a),1150+248*cos(a)))
  u,w=lerp(mid,[x,z],q**1.18 if cos(a)>.5 else q**.65)
  xx=q*u;zz=1149+(w-1149)*q
  d=max(0,1-q*q)
  yy=-301+(301+y)*(1-d**(.49+max(0,cos(a))*.13))
  yy-=10*exp(-((abs(xx)-165)/83)**2-((zz-1093)/61)**2)
  yy+=6*exp(-((abs(xx)-125)/85)**2-((zz-1184)/49)**2)
  R.append(v((xx,yy,zz)))
 stitch(nose,R,'face',4+k);nose=R
# Crown, bangs, temple and nape are sculpted together.
cr=[(56,-306,1435),(97,-316,1401),(136,-309,1360),(177,-296,1336),(217,-268,1321),(248,-237,1322),(266,-207,1311)]
cl=[(-56,-306,1435),(12,-331,1400),(79,-336,1351),(139,-318,1323),(197,-288,1310),(253,-256,1327),(283,-225,1369)]
side=[(287,-193,1263),(298,-182,1207),(297,-171,1158),(294,-161,1114),(298,-141,1071),(289,-118,1020),(269,-95,988),(246,-81,957),(214,-66,936),(176,-59,920),(128,-57,911),(89,-58,905),(46,-59,902),(0,-60,901)]
B=both(cr+side,cl+side)
fr=[(61,-261,1498),(110,-267,1489),(162,-265,1461),(211,-247,1416),(247,-221,1377),(274,-199,1350),(298,-169,1319)]
fl=[(-61,-261,1498),(10,-282,1491),(91,-300,1452),(159,-297,1400),(215,-269,1362),(264,-222,1360),(296,-173,1377)]
side2=[(312,-161,1261),(325,-140,1211),(330,-119,1159),(326,-104,1112),(322,-87,1066),(305,-65,1020),(282,-46,984),(252,-29,952),(213,-15,929),(170,-5,911),(125,0,903),(87,0,899),(43,0,896),(0,0,895)]
U=both(fr+side2,fl+side2)
rim=[nose]
for k in range(1,6):
 R=[]
 for i in range(40):
  d=min(i,40-i)
  if k==1: p=lerp(E[i],B[i],.36)+[0,-2,-5 if d<6 else 0]
  elif k==2:p=B[i]
  elif k==3:
   p=lerp(B[i],U[i],.49)+np.array([0,-14,5])*(1 if d<=5 else 0)
  elif k==4:p=U[i]
  else:
   a=i*pi/20
   p=lerp(U[i],[375*sin(a),20,1227+337*cos(a)],.53)
   p[1]=U[i][1]*.61 if d<14 else 55
   if d<=6:p[2]+=13
   if d==0:p[2]-=6
  R.append(v(p))
 ex=[*range(17,23)] if k<6 else []
 if k in (2,3): ex.extend([7,8,31,32])
 if k in (4,5): ex.extend([10,11,12,27,28,29])
 stitch(rim[-1],R,'bang' if k<=4 else 'mantle',k-1,exclude=ex,cut=.5,split=[.5])
 rim.append(R)
stats('face')
# ear and cheek framing locks
for sig in [1,-1]:
 ear=hole(rim,10 if sig==1 else 27,13 if sig==1 else 30,3,5)
 if sig==-1:ear=rotate(ear[::-1],-4)
 # local path from upper inner ear down the front to outer edge, up and around
 for j,(rx,rz,y,cx) in enumerate([(28,44,-125,335),(41,60,-133,349),(40,55,-150,342),(26,37,-157,341),(16,24,-148,340)]):
  R=ring(10,lambda a:mirror((cx-rx*cos(a-.92)+(8*max(0,cos(a-.92)) if j<=1 else 0),y-(3 if j==0 else 10)*cos(a-.92),1077-rz*sin(a-.92)+10*(cos(a-.92))),sig))
  stitch(ear,R,'ear'+str(sig),j);ear=R
 close(ear,(sig*339,-141,1077),'ear'+str(sig),t=5)
 lock=hole(rim,7 if sig==1 else 31,9 if sig==1 else 33,1,3)
 if sig==-1:lock=rotate(lock[::-1],-3)
 for j,(cx,cy,cz,rx,ry,sl) in enumerate([(300,-197,1191,29,32,26),(296,-195,1129,29,31,6),(287,-191,1075,26,27,-3),(290,-192,1035,28,28,-6),(296,-182,1004,23,23,3),(282,-150,974,17,17,6),(262,-123,959,11,11,8)]):
  R=ring(8,lambda a:mirror((cx-rx*cos(a-.78),cy+ry*sin(a-.78),cz-sl*sin(a-.78)+max(0,j-3)*4*cos(a-.78)),sig))
  stitch(lock,R,'curl'+str(sig),j,cut=.875);lock=R
 close(lock,(sig*243,-110,958),'tip'+str(sig),t=7)
# Swept comb lines travel to a low knot. Angular phase is eased along the silhouette.
hair=rim[-1]
for j,(n,rx,rz,y,z,skew) in enumerate([(40,366,328,-69,1228,.09),(40,374,333,36,1229,.032),(40,362,321,125,1228,-.005),(40,321,284,202,1211,-.036),(40,260,226,261,1184,-.02),(40,188,161,298,1146,.02),(20,123,104,319,1105,.04),(20,76,66,329,1071,.03)]):
 R=[]
 for i in range(n):
  a=i*2*pi/n
  b=a+skew*(1+cos(a))*.55
  f=1+(.011+j*.002)*cos(10*a+.75*sin(3*a)+j*.22)
  px=rx*f*sin(b)
  pz=z+rz*f*cos(b)
  if j==1 and i==0:pz=H
  py=y+max(0,-cos(a))*([151,90,36,0,-18,-27,-25,-16][j])
  pz+=max(0,-cos(a))**4*[18,25,29,23,21,12,9,6][j]
  R.append(v((px,py,min(pz,H)),wt('head',1-max(0,-cos(a))**5*.37)))
 stitch(hair,R,'mantle' if j<3 else 'mane',j+5,cut=.5,split=[.5] if j<3 else [])
 hair=R
stats('hair')
# head tie and ponytail
tail=hair
for j,(n,x,y,z,rx,r,ang) in enumerate([
 (12,0,343,1055,62,56,.45),(12,0,353,1049,66,62,.57),(12,0,386,1027,62,58,.83),
 (12,0,393,1019,55,50,.88),(12,-2,410,990,75,65,1),(12,-4,435,943,81,71,.91),
 (12,0,472,906,73,61,.62),(12,25,504,888,55,45,.24),(10,48,526,886,35,32,-.25),(8,72,543,900,15,16,-.75)]):
 def puff(a):
  q=1+.07*cos(a*5+j*.22) if j>3 else 1
  return (x+rx*q*sin(a),y+r*q*cos(a)*sin(ang),z+r*q*cos(a)*cos(ang))
 R=ring(n,puff)
 stitch(tail,R,'tie' if j<4 else 'pony',j,exclude=[2,3,8,9] if j in (2,3) else [],cut=.5)
 tail=R
 if j==1:T=[tail]
 if j in (2,3):T.append(tail)
close(tail,(91,554,920),'tailtip',t=10)
for s in [1,-1]:
 a=hole(T,2 if s>0 else 8,4 if s>0 else 10,0,2)
 if s<0:a=rotate(a[::-1],-3)
 for j,(x,y,z,h,d) in enumerate([(78,372,1044,34,22),(111,365,1044,47,26),(139,357,1040,55,27),(151,353,1037,47,21)]):
  R=ring(8,lambda t:(s*(x+9*cos(t+.78)),y-d*sin(t+.78),z+h*cos(t+.78)))
  stitch(a,R,'bow'+str(s),j,cut=.5);a=R
 close(a,(s*153,354,1036),'bowEnd'+str(s),t=4)
stats('bow')
def reverseHole(a,width,s):
 return a if s>0 else rotate(a[::-1],-width-1)
# Neck to folded scarf to smock. Roll the hem back into the hips.
neck=rotate(hole(rim,17,23,0,5)[::-1],-4)
for i in range(8,15):
 x,y,z=V[neck[i]];V[neck[i]]=(x,y+5,z+2)
body=[]
for j,(rx,ry,z,sw,fold) in enumerate([
 (86,51,887,0,0),(89,68,875,0,0),
 (121,119,878,9,0),(145,136,870,21,0),(148,148,850,24,0),(157,148,848,41,0),
 (173,157,829,47,0),(170,157,813,55,0),
 (202,160,803,0,0),(216,169,783,0,0),(216,174,746,0,0),(194,176,692,0,0),
 (191,171,654,0,.5),(211,175,626,0,3),(230,193,563,0,11),(263,224,482,0,19),
 (277,238,440,0,22),(273,235,426,0,22),(249,210,429,0,15),
 (221,176,416,0,0),(217,161,381,0,0),(214,146,349,0,0)]):
 def tunic(a):
  f=max(cos(a),0)**4*(1-.75*abs(sin(a)))+.15*max(-cos(a),0)
  g=cos(8*a+.25*sin(4*a))*(1-.93*max(0,cos(a))**6)
  pad=0 if j<8 else ((10 if j<12 else 17) if j<=17 else 0)*max(0,cos(a))**5
  r=fold*(g-1.15*abs(sin(a))**8)
  dz=-sw*f+min(1,fold/20)*(-g*7-5*cos(a))
  if j in (7,8,9,10,11):dz+=([0,15,18,12,0][j-7])*sin(a)**6+([0,0,-12,-8,0][j-7])*cos(a)**4
  if j==8:dz-=47*f
  if j==9:dz-=42*f
  if j==10:dz-=37*f
  if j==11:dz-=12*f
  if j>=19:dz-=[2,12,32][j-19]*cos(a)**6
  return ((rx+r)*sin(a),-(ry+r)*cos(a)-pad,z+dz)
 w=wt('head',.68-j*.38) if j<2 else (wt('hips',[.03,.15,.43,.83,.98,1,1,1][min(7,j-12)]) if j>=12 else 'chest')
 R=ring(22 if j<2 else 24,tunic,w)
 for i,k in enumerate(R):
  x,y,h=V[k]
  if j in (8,9,10,11) and abs(x)>156:
   aweight=[.21,.22,.21,.18][j-8]*min(1,max(0,(abs(x)-147)/41))
   W[k]=wt('arm'+('R' if x>0 else 'L'),aweight)
  if j>=16:
   side='R' if x>0 else 'L'
   aweight=[.115,.17,.18,.29,.455,.57][j-16]*(1 if y<0 else min(1,abs(x)/88))
   W[k]={key:value*(1-aweight) for key,value in W[k].items()}
   if abs(x)<95 and y<0:
    W[k]['legR']=aweight*(.5+.5*x/95)
    W[k]['legL']=aweight*(.5-.5*x/95)
   else:W[k]['leg'+side]=aweight
 ex=[4,5,6,7,16,17,18,19] if j in [9,10,11] else []
 stitch(body[-1] if body else neck,R,'neck' if j<2 else 'scarf' if j<8 else 'smock' if j<18 else 'seat',j,cut=.5,exclude=ex)
 body.append(R)
stats('tunic')
# actual crotch gusset
mid=v((0,2,299),'hips')
for s in [1,-1]:
 side='R' if s>0 else 'L';bone='leg'+side
 leg=[body[-1][(i*s)%24] for i in range(13)]+[mid]
 leg=rotate(leg,2)
 for j,(cx,cy,h,w,d) in enumerate([
  (114,0,290,103,119),(118,0,256,99,104),(123,0,224,91,92),
  (124,0,214,98,98),(124,0,203,101,99),(125,0,166,100,98),(125,0,157,93,92),
  (125,0,154,80,79),(126,0,138,82,82),(127,-13,122,90,101),
  (128,-31,101,98,131),(129,-36,73,102,145),(129,-36,49,103,146),
  (129,-36,44,108,150),(129,-36,31,109,151),(129,-36,9,108,149),(129,-36,0,99,142)]):
  def boot(a):
   a-=.205*max(0,1-j*.5)
   q=.78 if j>=11 else (.88 if j>8 else 1)
   C=cos(a);S=sin(a)
   return (s*(cx+w*copysign(abs(S)**q,S)*(1+(.06 if j>=9 else 0)*C)),cy-d*copysign(abs(C)**q,C)+([10,7,2][j] if j<3 else 0),
    h+(max(C,0)**2*[-9,-4,2,2,3,2,2,0,-3,-9,-7,-3,0,0,0,0,0][j])+(5*sin(a+.7) if j in (1,2) else 0))
  R=ring(14,boot,wt(bone,[.74,.91,1][min(j,2)],'hips'))
  stitch(leg,R,('jeans' if j<8 else 'boot')+side,j,cut=10/14);leg=R
 close(leg,(s*129,-36,0),'sole'+side,bone,t=17)
stats('boots')
# Sleeves and hands
for s in [1,-1]:
 side='R' if s>0 else 'L';bone='arm'+side
 arm=reverseHole(hole(body,4 if s>0 else 16,8 if s>0 else 20,8,11),4,s)
 # reverse the boundary (the torso was built downwards)
 arm=rotate(arm[::-1],4)
 # index 0 at centre of underside, 3 at rear, 6 at upper outside.
 Q=np.array([s*220.,0,800]);L=np.array([s*.572,-.066,-.818]);Y=np.array([0.,1.,0.]);B=np.array([-s*.82,0.,-.572])
 A=[]
 for j,(t,w,d) in enumerate([(53,82,88),(103,73,80),(149,77,82),(209,77,82),(247,82,85),(253,90,90),(264,96,93),(303,93,92),(315,87,84),(317,62,60),(337,56,57),(373,57,71),(405,49,74)]):
  def sleeve(a):
   r=(4*sin(a*3+.4) if j in (3,4) else 0)
   return Q+L*(t+(4*cos(a+1) if j in (4,5,6,7,8) else 0))+B*((w+r)*cos(a)+(9 if j>=11 else 0))+Y*((d+r)*sin(a))
  R=ring(12,sleeve,wt(bone,[.365,.51,.74,.94][min(j,3)] if j<4 else 1))
  if j==0:
   for k in R:
    x,y,z=V[k];V[k]=(x+s*(42*max(0,(272-s*x)/110)-12*max(0,(s*x-270)/50)),y,z-7*max(0,(s*x-270)/50))
  stitch(arm,R,('sleeve' if j<10 else 'palm')+side,j,exclude=[8,9] if j in (11,12) else [],cut=0)
  arm=R;A.append(arm)
 # relax shoulder grid
 for rep in range(3):
  adj=defaultdict(list)
  for f in F:
   for i,k in enumerate(f):adj[k].extend([V[f[i-1]],V[f[(i+1)%len(f)]]])
  for k in hole(body,4 if s>0 else 16,8 if s>0 else 20,8,11)+A[0]+A[1]:
   V[k]=lerp(V[k],np.mean(adj[k],axis=0),.42)
 # thumb
 th=hole(A,8,10,10,12)
 for j,(t,b,y,r) in enumerate([(373,17,-91,29),(392,41,-104,26),(408,64,-101,21),(416,78,-94,14)]):
  R=ring(8,lambda a:Q+L*(t-r*cos(a-.78)*.9-r*sin(a-.78)*j*.13)+Y*(y+r*sin(a-.78)*[.18,.66,.92,1][j]-r*cos(a-.78)*[.14,.22,.03,0][j])+B*(b+r*sin(a-.78)*[.95,.75,.25,-.16][j]+r*cos(a-.78)*j*.15),bone)
  stitch(th,R,'thumb'+side,j,cut=.75);th=R
 close(th,Q+L*420+Y*(-86)+B*87,'thumbtip'+side,bone,t=4)
 # the two long sides of the palm meet at each finger web
 web=[];front=[];back=[]
 for i in range(5):
  y=(i-2)*34
  p=Q+L*(413-3*abs(i-2))+Y*y+B*11
  k,l=arm[(i-2)%12],arm[8-i]
  V[k]=p+B*(37-4*abs(i-2));V[l]=p-B*(37-4*abs(i-2))
  front.append(k);back.append(l)
  web.append(arm[9 if i==0 else 3] if i in (0,4) else v(p+L*5,bone))
  V[web[i]]=p+Y*((i-2)*4)
 for i,length in enumerate([55,63,58,45]):
  f=[front[i],front[i+1],web[i+1],back[i+1],back[i],web[i]]
  for j,(q,r,w,b) in enumerate([(.36,17,28,11),(.78,16,23,16),(.972,14,18,21),(1.08,9,11,25)]):
   y=(i-1.5)*(37+q*2)
   R=ring(6,lambda a:Q+L*(412+length*q+4*cos(a-pi/6))+Y*(y+r*sin(a+pi/6-pi/3))+B*(b+w*cos(a-pi/6)),bone)
   stitch(f,R,'digit'+side+str(i),j,cut=5/6);f=R
  close(f,Q+L*(416+1.08*length)+Y*y+B*26,'tip'+side+str(i),bone,t=4)
# Round the silhouette and ease the junctions.
adj=defaultdict(set)
for f in F:
 for i,k in enumerate(f):adj[k].update([f[i-1],f[(i+1)%len(f)]])
for run in range(2):
 relax={}
 for c,f,uv in zip(C,F,D):
  for k,(s,t) in zip(f,uv):
   if c.startswith(('mantle','mane','bang')):relax[k]=.35 if t>1 else .045
   if c.startswith('curl'):relax[k]=.26
   if c.startswith('ear') and t<1:relax[k]=.55
   if c.startswith('palm') or c.startswith('thumb'):relax[k]=.25
   if c.startswith('digit') and t>1:relax[k]=.08
   if c=='seat' and t>=21 or c.startswith('jeans') and t<=1:relax[k]=.35
 for k,r in relax.items():
  V[k]=lerp(V[k],np.mean([V[i] for i in adj[k]],axis=0),r)
for k,(x,y,z) in enumerate(V):
 if 850<z<1270 and abs(x)>200:
  V[k]=(x*(.98-.10*exp(-((z-1035)/154)**2-((y-27)/135)**2)),y,z)
 if abs(x)>280 and z<650 and z>335:
  # Rest hands, gently turned to expose the fingers.
  mix=max(0,min(1,(abs(x)-300)/105,(645-z)/145))
  aa=mix*.53
  V[k]=(copysign(abs(x)+sin(aa)*(y+29),x),y*cos(aa)-sin(aa)*(abs(x)-451)*mix,z+.48*sin(aa)*(y+29))
# Bring the wrist down in a shallow arc
idarm={k for f,c in zip(F,C) if c.startswith(('sleeve','palm','digit','tipR','tipL','thumb')) for k in f}
for k in idarm:
 x,y,z=V[k]
 t=max(0,min(1,((abs(x)-220)*.572+(800-z)*.82-125)/255))
 # voluminous upper sleeve, rounded outside elbow, flatter line to cuff
 b=(abs(x)-220)*.82+(z-800)*.572
 c=max(0,b-4)/75*exp(-((t-.57)/.39)**2)
 V[k]=(copysign(abs(x)-24*t*t-19*c,x),y*(1-.16*min(1,t*2))+33*t+15*c+28*exp(-((t-.58)/.34)**2),z-22*t-42*c)
# Feather the lower gathered hair at the neck
for k,(x,y,z) in enumerate(V):
 if 'head' in W[k] and z>895:
  w=.61*exp(-((z-1080)/220)**2-((y+33)/177)**2-((abs(x)-332)/153)**2)
  W[k]=wt('head',min(W[k]['head'],1-w))
# Lift the ear root clear of the gathered side hair
for k,(x,y,z) in enumerate(V):
 if z>890 and abs(x)>202:
  lift=23*exp(-((z-1024)/119)**2-((abs(x)-309)/70)**2-((y+32)/142)**2)
  V[k]=(x,y,z+lift)
highest=max(q[2] for q in V)
V=[(x,y,z+max(0,(z-1330)/(highest-1330))*(H-highest)) for x,y,z in V]
used=sorted(set(q for f in F for q in f));ren={q:i for i,q in enumerate(used)}
V=[V[q] for q in used];W=[W[q] for q in used];F=[[ren[i] for i in f] for f in F]
stats('total')
# Spread close support loops without adding facets.
edges=np.unique(np.sort([(a,b) for f in F for a,b in zip(f,f[1:]+f[:1])],axis=1),axis=0)
V=np.array(V)
for step in range(12):
 p,q=edges.T
 dif=V[p]-V[q];length=np.linalg.norm(dif,axis=1)
 ix=length<8.15
 delta=dif[ix]*(.5*(8.17/length[ix]-1))[:,None]
 np.add.at(V,p[ix],delta);np.add.at(V,q[ix],-delta)
print('shortest support',length.min())
