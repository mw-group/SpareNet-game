"""Hand-lofted pattern, in millimetres. All seams are built on shared stitches."""
from rig import *
from collections import defaultdict,Counter
def smooth(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def mix(a,b,t):return a+(b-a)*t
def weight(a):
 if isinstance(a,str):return {a:1.}
 return a
def blend(a,b,t):
 w=defaultdict(float)
 for k,v in weight(a).items():w[k]+=v*(1-t)
 for k,v in weight(b).items():w[k]+=v*t
 w={k:q for k,q in sorted(w.items(),key=lambda it:-it[1])[:4] if q>1e-6}
 return {k:v/sum(w.values()) for k,v in w.items()}
sides=[('R',1),('L',-1)]
def ss(x,p):return copysign(abs(x)**p,x)
class Pattern:
 def __init__(self,name):
  self.name='caster-'+name;self.p=[];self.f=[];self.uv=[];self.tags=[];self.w=[];self.copy={};self.U={};self.oldix={}
 def pt(self,p,w):
  self.p.append(np.array(p,float));self.w.append(weight(w));return len(self.p)-1
 def face(self,key,f,uv):
  def tri(a,b,c):
   self.f.append([f[a],f[b],f[c]]);self.uv.append([uv[a],uv[b],uv[c]]);self.tags.append(key)
  if len(f)==3:tri(0,1,2)
  else:
   a,b,c,d=[self.p[i] for i in f]
   if (a-c)@(a-c)<(b-d)@(b-d):tri(0,1,2);tri(2,3,0)
   else:tri(0,1,3);tri(1,2,3)
 def strip(self,key,r,s,v1,v2,closed=False,a=0,b=1):
  r=list(r);s=list(s)
  if closed:r=r+[r[0]];s=s+[s[0]]
  i=j=0
  while i<len(r)-1 or j<len(s)-1:
   p=(i+1)/(len(r)-1);q=(j+1)/(len(s)-1)
   f=[r[i]];t=[(mix(a,b,i/(len(r)-1)),v1)]
   if p<=q+1e-6:
    i+=1;f.append(r[i]);t.append((mix(a,b,p),v1))
   if q<=p+1e-6:
    f.append(s[j+1]);t.append((mix(a,b,q),v2))
   f.append(s[j]);t.append((mix(a,b,j/(len(s)-1)),v2))
   if q<=p+1e-6:j+=1
   self.face(key,f,t)
 def transfer(self,key,src,ids):
  f=src['f'][list(ids)];uv=src['uv'][f].astype(float)
  o=uv.min((0,1));d=uv.max((0,1))-o;self.copy[key]=(o,d)
  for F,t in zip(f,(uv-o)/d):
   I=[]
   for i in F:
    P=src['p'][i];k=tuple(P.round(4))
    if k not in self.U:self.U[k]=self.pt(P,src['w'][i])
    self.oldix[i]=self.U[k];I.append(self.U[k])
   self.face(key,I,t)
 def finish(self):
  # Orient adjoining triangles consistently and orient each component outwards.
  adj=defaultdict(list)
  for i,f in enumerate(self.f):
   for a,b in zip(f,f[1:]+f[:1]):adj[min(a,b),max(a,b)].append((i,a<b))
  assert max(map(len,adj.values()))<=2
  seen=set();parts=0
  for i in range(len(self.f)):
   if i in seen:continue
   parts+=1;signs={i:1};stack=[i]
   while stack:
    k=stack.pop();f=self.f[k]
    for a,b in zip(f,f[1:]+f[:1]):
     for j,state in adj[min(a,b),max(a,b)]:
      if k==j:continue
      sig=signs[k]*(-1 if state==(a<b) else 1)
      if j in signs:assert signs[j]==sig
      else:signs[j]=sig;stack.append(j)
   seen.update(signs)
   P=np.array(self.p)[np.array(self.f)[list(signs)]]
   cross=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])
   vol=(cross*(P[:,0]-P.mean((0,1)))).sum(1)@np.array(list(signs.values()))
   for j,k in signs.items():
    if k*vol<0:self.f[j].reverse();self.uv[j].reverse()
  self.p=np.array(self.p);self.f=np.array(self.f);self.uv=np.array(self.uv);self.tags=np.array(self.tags);self.parts=parts
  self.E=np.array(list(adj));self.edges=np.linalg.norm(np.diff(self.p[self.E],axis=1)[:,0],axis=1)
  print(self.name,len(self.f),'tris',parts,'shells',len(self.p),'vertices','min edge',round(self.edges.min(),1))
  assert len(np.unique(self.f))==len(self.p)
  for tag in set(self.tags):
   t=self.uv[self.tags==tag];c=np.linalg.det(t[:,1:]-t[:,:1])
   if c.max()*c.min()<=0:print('UV!',tag,c.min(),c.max())
def hood(m):
 h=old[0];uv=h['uv'][h['f']]
 # Preserve the actual portrait, including the original fringe and its projecting locks.
 m.transfer('face',h,[i for i in range(712) if uv[i,:,0].min()>129 and uv[i,:,0].max()<271 and uv[i,:,1].max()<191])
 m.transfer('fringe',h,[*range(712,722),*range(758,768),*range(768,775),*range(804,810),*range(1172,1181),*range(1205,1214)])
 # Extract the boundary of the trimmed portrait.
 c=Counter(tuple(sorted((a,b))) for f in m.f for a,b in zip(f,f[1:]+f[:1]))
 def path(start,first):
  r=[start,first]
  while True:
   ns=[a+b-r[-1] for (a,b),n in c.items() if n==1 and r[-1] in (a,b) and r[-2] not in (a,b)]
   assert len(ns)==1,(r,ns)
   if ns[0]==r[0]:return r
   r.append(ns[0])
 portrait=path(m.oldix[58],m.oldix[59])
 # Arch section. A soft rolled lip, then long smooth gores over the parietal curve.
 steps=[
 (101,154,1549,1720,55),(119,167,1543,1737,64),(124,144,1549,1751,58),
 (122,124,1558,1769,54),(120,92,1567,1784,44),(122,53,1573,1793,16),
 (123,16,1575,1800,6),(125,-23,1576,1799,0),(123,-61,1574,1791,0),
 (118,-94,1567,1776,0),(105,-122,1559,1754,0),(81,-144,1551,1723,0),
 (49,-158,1549,1679,0)]
 arches=[];rimR=[];rimL=[]
 def bind(z,fac=1):
  w=blend('chest','neck',.48+.26*smooth((z-1540)/75))
  return blend(w,'head',fac*(.07+.88*smooth((z-1540)/159)))
 for i,(width,y,base,top,flare) in enumerate(steps):
  a=[]
  for j in range(-12,13):
   # positive x to viewer's left
   t=abs(j)/12;s=-1 if j>0 else 1
   xx=mix(sin(t*pi*.5)**.946,[0,.155,.308,.45,.58,.69,.78,.86,.933,.973,1,1.015,.987][abs(j)],1-smooth(i/5))
   h=mix(cos(t*pi*.5)**.68,[1,.993,.975,.946,.892,.823,.734,.626,.502,.38,.25,.128,0][abs(j)],1-smooth(i/6))
   yy=y-flare*(1-h)**1.25 - max(0,18-5*i)*sin(t*pi)**2
   xx*=width+3.3*sin(7*t+s+i*.4)+3*sin(12*t-i*.25+s)
   xx+=smooth((t-.74)/.26)*[0,0,1,2,3,6,9,9,6,4,3,2,1][i]
   zz=mix(base,top,h)+t*(3*sin(i*.7+5*t+s)+s*3)
   if i<3:
    xx-=max(0,t-.72)*62
    yy+=(1-h)**2*(3 if i==0 else 11)
    zz+=(1-h)**3*14
   p=vec(s*xx-3*sin(i*.4),yy+2.2*sin(t*7+i*.5+s)*t,zz)
   p[2]+=smooth((t-.6)/.4)*([0,0,5,11,15,16,13,14,16,20,23,22,20][i])
   if i<4:
    p[0]+=s*max(0,9-3*i)*smooth(t/.37)*(1-smooth((t-.58)/.31))
    p[2]+=smooth((t-.72)/.28)*[2,4,10,9][i]
   if i>2:
    p[0]*=1-(.037+.184*smooth((t-.66)/.34))*smooth((i-2)/3)
    p[1]*=1-(.14+.12*smooth((t-.66)/.34))*smooth((i-6)/4)
   if i<8:
    # Pull the lower returns in at the temple to fit within both necklines.
    a0=smooth((t-.67)/.33)*smooth((1615-p[2])/60)
    p[0]*=1-a0*(.137 if i<4 else .077)
    if i>=1:p[1]*=1-.035*a0
   a.append(m.pt(p,bind(zz)))
  if i:m.strip('hood',arches[-1],a,[0,.052,.105,.179,.276,.38,.48,.584,.69,.78,.857,.93][i-1],[.052,.105,.179,.276,.38,.48,.584,.69,.78,.857,.93,1][i-1])
  rimR.append(a[0]);rimL.append(a[-1]);arches.append(a)
 ctr=m.pt(vec(0,-112,1579),bind(1551))
 apex=m.pt(vec(-2,-145,1610),bind(1610))
 loop=arches[-1]+[ctr]
 def disk(ix):
  x,y,z=m.p[ix];return (.5+x/115,(z-1535)/149)
 for a,b in zip(loop,loop[1:]+loop[:1]):m.face('nape',[a,b,apex],list(map(disk,[a,b,apex])))
 rims=[]
 for i in range(2):
  arc=arches[i];low=[]
  for j in range(-3,4):
   t=j/4
   z=1551+10*t*t-i*4
   low.append(m.pt(vec(m.p[arc[0]][0]*t, [118,136][i]-(21-2*i)*t*t,z),bind(z)))
  rims.append(low[3:]+arc+low[:3])
 m.strip('lip',rims[0][-4:]+rims[0][:5],rims[1][-4:]+rims[1][:5],0,1)
 # Join the temple, jaw and hairline to a recessed ink lining.
 # Close behind each forelock, without throwing the lining across it.
 def cover(ids,st):
  ids=[m.oldix[i] for i in ids]
  for j in range(len(ids)-2):
   tri=[ids[j],ids[j+1],ids[-1]]
   m.face('lining',tri,[(st+(.012 if st<.5 else -.012)*j,.0),(st+(.012 if st<.5 else -.012)*(j+1),.0),(st,.10)])
  for i in ids[1:-1]:portrait.remove(i)
 cover([266,295,330,363,403,456],.05)
 cover([next(i for i in m.oldix if m.oldix[i]==88),*[next(i for i in m.oldix if m.oldix[i]==j) for j in (99,110,121)],475],.9)
 top=portrait.index(m.oldix[480])
 b=portrait.index(m.oldix[63]);d=len(portrait)-5
 i=portrait.index(m.oldix[456]);j=portrait.index(m.oldix[475])
 for lo,hi,u,v in [(0,b,0,4),(b,i,4,9),(i,top,9,16),(top,j,16,23),(j,d,23,28),(d,len(portrait),28,32)]:
  m.strip('lining',(portrait+portrait[:1])[lo:hi+1],(rims[0]+rims[0][:1])[u:v+1],.38,1,False,u/32,v/32)
 # Give the right lock its own little well behind the temple.
 patch=[m.oldix[456],m.oldix[485],m.oldix[484],arches[0][7],arches[0][6]]
 coords={}
 for z in reversed(range(len(m.f))):
  if m.tags[z]=='lining' and set(m.f[z])<=set(patch):
   coords.update(zip(m.f.pop(z),m.uv.pop(z)));m.tags.pop(z)
 center=m.pt(vec(99,92,1683),'head')
 uv=np.mean(list(coords.values()),0)
 for a,b in zip(patch,patch[1:]+patch[:1]):m.face('lining',[a,b,center],[coords[a],coords[b],uv])
 # flare over the neck opening, settling on the shoulder seam
 edge=rims[1][:4]+rimR[1:]+[ctr]+rimL[:0:-1]+rims[1][-3:]
 prev=edge
 for r in (0,1,2,3):
  a=[]
  for j,ii in enumerate(edge):
   if r==3 and j%2:continue
   x,y,z=m.p[ii];t=2*pi*j/len(edge);u=sin(t);l=cos(t)
   z1=1575-8*l**2-23*l**3
   if r==0:p=vec(x-4*u,y-4*l,min(z-11,z1-3))
   elif r==1:p=vec(82*u,(90 if l>0 else 83)*l,1565-6*l*l-17*l**3)
   
   elif r==2:p=vec(57*u,59*l,1548-10*l)
   else:p=vec(45*u,50*l,1477)
   if r==0 and l>.7:p[:2]+=vec(u,l)*2;p[2]+=4*smooth((1-l)/.19)
   a.append(m.pt(p,blend('chest','neck',[.40,.40,.39,.13][r])))
  vs=[0,.31,.5,.72,1.]
  m.strip('collar',prev,a,vs[r],vs[r+1],True)
  prev=a

def line(s,d,w,y):
 return vec(s*(168+.766044*d+.642788*w),y-8.2*min(d/315,(582-d)/267),1455-.642788*d+.766044*w)
def glove(m):
 h=old[2]
 for k,s in sides:
  off=0 if s==1 else 442
  m.transfer('fist'+k,h,range(off+240,off+432))
  m.transfer('palm'+k,h,range(off+432,off+442))
  for i,(d,w,v) in enumerate([(234,37,0),(270,41,.117),(288,55,.21),(319,51,.276),(347,50,.337),(344,65,.39),(374,63,.475),(457,50,.69),(509,41,.84),(535,44,.913),(562,0,1)]):
   row=[]
   for j in range(12):
    t=(j-3)*pi/6;l=cos(t);u=sin(t)
    if i==10:
     ix=(131 if s>0 else 402)+[19,22,24,0,2,4,6,8,10,12,14,16][j]
     row.append(m.oldix[ix]);continue
    dd=d-max(l,0)**2*[45,26,12,6,6,6,6,2,1,1][i]+(3+4*(i in (2,3,9)))*sin(2*t+.25*i)
    width=w+sin(3*t+i*.88+s)*[0,3,4,3,2,1,1,2,3,3][i]+1.3*sin(5*t+.6*i)
    if k=='L' and i==5:width-=2.15
    # The leather folds over the rotating wrist. The gripping hand below
    # retains the hero's exact rest surface and original skinning.
    inner=smooth((.3-u)/1.14) if k=='L' else 0
    if i==8:dd+=20*(1-inner);width*=1.05-.10*inner
    if i==9:dd+=54-18*inner;width-=5*inner
    p=line(s,dd,u*width,l*(width+2))
    ww=blend('arm'+k,'fore'+k,smooth((d-255)/112))
    if i==9:ww=blend(ww,'hand'+k,.065)
    row.append(m.pt(p,ww))
   if i:m.strip('glove'+k,prev,row,vt,v,True)
   prev=row;vt=v

def legs(m):
 for i,(z,w,f,b) in enumerate([(1056,132,71,77),(914,135,62,74)]):
  a=[]
  for j in range(20):
   t=j*pi/10;x=w*ss(sin(t),.89);k='R' if x>0 else 'L'
   a.append(m.pt(vec(x,(f if cos(t)>0 else b)*ss(cos(t),.85),z-i*20*abs(cos(t))**3),blend('hips','leg'+k,i*.48*smooth(abs(x)/63))))
  if i:m.strip('seat',root,a,0,1,True)
  root=a
 bridge=m.pt(vec(0,3,841),'hips')
 for k,s in sides:
  prev=[root[j*s%20] for j in range(11)]+[bridge]
  specs=[(823,89,1,71,85,88),(742,91,1,69,84,83),(636,90,6,63,78,73),(556,88,13,65,69,65),(510,86,13,61,62,59),(479,86,11,54,57,57),(433,87,3,58,53,63),(354,87,-3,54,50,62),(302,87,-6,50,48,55),(265,87,-7,44,42,52),(244,87,-6,54,52,53),(219,87,-7,48,45,46),(169,87,-9,44,45,47),(145,88,-5,51,52,51),(121,88,-4,43,47,45),
  (109,88,-3,48,56,52),(91,89,7,49,90,69),(71,90,50,53,137,115),(52,91,62,56,141,129),(39,91,62,59,144,132),(14,91,62,59,144,133),(0,91,62,56,136,126)]
  for i,(z,x,y,w,f,b) in enumerate(specs):
   
   a=[]
   for j in range(12):
    t=(j-2)*pi/6;u=sin(t);l=cos(t)
    if i<15:
     F=(sin(t*3+i*.77+s)+.48*cos(t*5-i*.85)) * [3,4,4,5,5,5,4,3,4,4,2,3,4,4,2][i]
     reduce=1-.204*smooth((z-250)/141)*smooth((918-z)/141)
     xx=max(7,x+(w+F)*u*reduce);yy=y+((f if l>0 else b)+F)*l*reduce
     zz=z+6*sin(2*t+i*1.9+s)+4*sin(3*t-i*.93)
     if i==0:zz-=35*max(0,-u)**2
    else:
     toe=smooth((i-15)/2)
     xx=x+w*ss(u,1-.34*toe)*(1+.086*toe*l)+toe*9*max(0,l)**2
     yy=y+(f if l>0 else b)*ss(l,1-.29*toe)
     zz=z-max(0,l)*[4,9,5,2,1,0,0][i-15]+toe*max(0,l)**4*6
     if i>=20:zz+=max(0,1-abs((yy-27)/62))*(9 if i==21 else 5)+max(0,-l)**3*3
     if i==21 and (abs(l-.5)<.01 or abs(l+.866)<.01):zz=0.
    if i<=1:ww=blend('hips','leg'+k,.67 if i==0 else .84)
    elif i<13:ww=blend('leg'+k,'shin'+k,smooth((599-zz)/159))
    else:ww=blend(blend('shin'+k,'foot'+k,smooth((173-z)/94)),'toe'+k,smooth((yy-97)/108))
    if 2<=i<=8:
     tension=smooth((z-283)/239)
     ww=blend(ww,'hips',tension*(.074+.05*l))
     ww=blend(ww,'leg'+('L' if s>0 else 'R'),tension*(.052-.02*u))
    a.append(m.pt(vec(s*xx,yy,zz),ww))
   v=(903-z)/782 if i<15 else [.085,.22,.48,.59,.69,.87,1][i-15]
   m.strip(('pants' if i<15 else 'shoe')+k,prev,a,0 if i in (0,15) else pv,v,True)
   prev=a;pv=v
  c=m.pt(vec(s*90,62,3),{'foot'+k:1})
  for i in range(12):
   f=[a[i],a[(i+1)%12],c]
   m.face('sole'+k,f,[(.5+(m.p[q][0]*s-91)/124,(m.p[q][1]+74)/290) for q in f])
def model():
 from mantle import coat
 models=[Pattern(tag) for tag in ('head','body','arms','legs')]
 for m,fun in zip(models,[hood,coat,glove,legs]):
  if fun:
   fun(m)
   if m.name=='caster-body':
    # Give the neck facing clearance on an overhead reach.
    for i in range(1296,1303):m.p[i][0]-=3.8*exp(-((i-1299)/2.1)**2)
   if m.name=='caster-legs':m.p[13]+=vec(-5,1,-5)
   if m.name=='caster-arms':
    # Flatten the return on the shield cuff where it meets the ribs.
    for i in range(370,425):
     dx,dy,dz=m.p[i]-m.p[404]
     m.p[i]+=vec(-1,3.8,-.5)*exp(-((dx/43)**2+(dy/31)**2+(dz/33)**2))
   m.finish()
 # The final four-influence weight painting is indexed by the loft stitches.
 skin=json.loads(Path('skin.json').read_text())
 for m in models:
  m.w=skin[m.name]
  assert len(m.p)==len(m.w) and all(0<len(w)<=4 and abs(sum(w.values())-1)<1e-6 for w in m.w)
 return models
if __name__=='__main__':model()
