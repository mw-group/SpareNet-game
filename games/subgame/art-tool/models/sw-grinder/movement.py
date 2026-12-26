"""Hand and gaze controls. Model space in mm, +y out to the open door."""
import numpy as np
from math import pi, cos, sin, radians, sqrt, atan2
from inspect_asset import glb
from refs.rig import curve
def vec(*a):return np.array(a,dtype=float)
def unit(a):return a/max(np.linalg.norm(a),1e-9)
X,Y,Z=np.eye(3);O=X*0;I=np.eye(3)
swap=I[[0,2,1]]
def rx(a):
 s,c=sin(radians(a)),cos(radians(a));return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):return np.roll(rx(a),(1,1),axis=(0,1))
def rz(a):return np.roll(rx(a),(-1,-1),axis=(0,1))
def frame(d,n):
 y=unit(d);x=unit(np.cross(y,n));return np.stack([x,y,np.cross(x,y)],1)
def transform(p,a=I):
 m=np.eye(4);m[:3,:3]=a;m[:3,3]=p;return m
def norm(x):return np.linalg.norm(x)
def lerp(a,b,c):return a+(b-a)*c
g,b=glb('refs/sw-hero.glb')
skin=g['skins'][0];nodes=g['nodes']
names=[nodes[i]['name'] for i in skin['joints']]
parent={nodes[c]['name']:n['name'] for n in nodes for c in n.get('children',[]) if n['name'] in names}
ac=g['accessors'][skin['inverseBindMatrices']]
ibm=np.frombuffer(b,'<f4',count=16*len(names),offset=g['bufferViews'][ac['bufferView']].get('byteOffset',0)).reshape(-1,4,4).transpose(0,2,1).copy()
bind={n:swap@m[:3,3]*1000 for n,m in zip(names,np.linalg.inv(ibm.astype(float)))}
aim={n:swap@m[:3,1] for n,m in zip(names,np.linalg.inv(ibm.astype(float)))}
lengths=dict(stay=180,talk=120,flinch=36,gives=84,stay2=180,talk2=120)
# Two segment solver with explicit elbow poles, soft extension of the clavicle
def solve(a,b,pole,u,v):
 d=norm(b-a);f=unit(b-a)
 t=(d*d+u*u-v*v)/(2*d)
 return a+t*f+sqrt(max(0,u*u-t*t))*unit(pole-f*(pole@f))
def bed(y):return 539+12*((y-632)/350)**2
def motion(name,t):
 loop=lengths[name] if name not in ('gives','flinch') else 0
 def key(k,lag=0):return curve(t-lag,k,loop)
 def k1(k,lag=0):return key(k,lag)[0]
 # Controls relative to a long held breath
 rise=yaw=sway=look=tilt=roll=shrug=press=0
 far=lift=rock=test=0
 rturn=0; uncurl=0;fingerL=0;cover=0
 lx,ly,lz,la,lp,lr=84,661,574.17,23,-4,0
 if name=='stay':
  seq=[(0,0),(3,0),(21,134),(25,131),(41,-7),(46,-3),(68,149),(71,148),(90,4),(94,5),(115,139),(119,136),(136,0),(180,0)]
  far=k1(seq)*.83
  sway=k1(seq,-2)*.074
  rise=-k1(seq,1)*.036
  look=k1(seq,3)*.018
  lift=k1([(0,0),(138,0),(148,527),(151,518),(162,516),(165,498),(176,0),(180,0)])
  test=lift/523
  rock=k1([(0,0),(141,0),(150,58),(155,54),(163,66),(175,0),(180,0)])
  tilt,roll=key([(0,0,0),(139,0,0),(151,13,4),(155,12,3),(163,-12,-4),(176,0,0),(180,0,0)])
  look+=k1([(0,0),(140,0),(150,-14),(154,-12),(165,-10),(178,0),(180,0)])
  rise+=test*14
 elif name=='stay2':
  seq=[(0,0),(22,183),(45,0),(67,183),(90,0),(112,183),(135,0),(157,183),(180,0)]
  far=k1(seq);sway=k1(seq,-2)*.092;rise=-16-k1(seq,1)*.04;look=3+far*.01
  lx,ly,lz,la,lp,lr=120,371+far,604+bed(476+far)-bed(476),37,-8,0
  fingerL=1
 elif name=='talk' or name=='talk2':
  second=name=='talk2'
  seq=[(0,0),(18,0),(34,-.07),(47,.22),(62,1.03),(66,.97),(72,1),(85,.25),(99,-.035),(109,0),(120,0)]
  rise=key(seq,-3)[0]*11
  sway=key(seq,-2)[0]*-10
  look=k1(seq)*(-37 if second else -15)
  tilt=k1([(0,0),(16,4),(36,-3),(51,-4),(66,6),(74,5),(95,-1),(114,0),(120,0)],1)
  roll=k1([(0,0),(24,-3),(50,-1),(64,2),(81,1),(112,0),(120,0)],3)
  rise+=k1([(0,0),(14,4),(26,1),(46,2),(67,-2),(93,1),(110,-1),(120,0)])
  look+=k1([(0,0),(11,-2),(16,1),(24,0),(30,2),(41,0),(78,0),(90,2),(99,0),(120,0)])
  press=k1([(0,0),(32,0),(55,1),(68,.89),(93,.05),(120,0)])
  if second:
   rise-=15;lx,ly,lz,la,lp,lr=220,411,631+rise*.32,32,-6,-160
   rturn=179;uncurl=92
  else:lz-=press*.12
 elif name=='flinch':
  sway,rise,yaw=key([(0,0,0,0),(3,-19,-7,-4),(8,29,-35,8),(12,24,-29,7),(19,24,-28,7),(31,-2,1,-1),(36,0,0,0)])
  look,tilt,roll=key([(0,0,0,0),(4,-6,5,-5),(10,15,15,7),(14,12,12,4),(21,11,10,4),(33,0,0,0),(36,0,0,0)])
  cover=k1([(0,0),(2,0),(10,1),(14,.98),(21,.98),(34,0),(36,0)])
  lx,ly,lz,la,lp,lr=key([(0,lx,ly,lz,la,lp,lr),(2,lx,ly,lz,la,lp,lr),(6,82,579,662,50,-11,3),(11,-4,554,621,55,-2,0),(14,-1,550,615,55,-4,0),(21,1,551,616,55,-4,0),(27,64,580,662,44,-10,0),(35,lx,ly,lz,la,lp,lr)])
 elif name=='gives':
  sway,rise,yaw=key([(0,0,0,0),(8,-6,4,-2),(19,-9,1,1),(34,36,14,-7),(40,32,11,-6),(60,32,11,-6),(74,-5,1,0),(84,0,0,0)])
  look,tilt=key([(0,0,0),(12,3,-5),(23,1,-2),(40,4,3),(62,4,3),(78,-1,0),(84,0,0)])
  lx,ly,lz,la,lp,lr=key([(0,lx,ly,lz,la,lp,lr),(3,lx,ly,lz,la,lp,lr),(9,178,528,725,21,-5,-78),(16,181,380,663,38,-5,-181),(19,181,383,669,36,-3,-180),(25,182,493,805,17,1,-178),(36,126,860,894,7,0,-180),(60,126,860,894,7,0,-180),(65,139,723,876,10,0,-180),(74,216,471,744,32,-4,-99),(81,101,650,598,26,-5,-3),(84,lx,ly,lz,la,lp,lr)])
  fingerL=k1([(0,0),(4,0),(12,-6),(30,-2),(63,-2),(84,0)])
 # Limb blocks are rigid transforms measured from the original hero bind
 P={};A={};M={}
 def joint(n,p,r=I):
  P[n]=p;A[n]=r;M[n]=transform(p-r@bind[n],r)
 def tail(n):
  pn=parent[n];joint(n,P[pn]+A[pn]@(bind[n]-bind[pn]),A[pn])
 joint('root',O);joint('hips',vec(0,0,443))
 for s,k in [(-1,'R'),(1,'L')]:
  h=vec(s*104,13,438);ank=vec(s*361,431-43*s,80)
  c=solve(h,ank,vec(s*.2,.76,1),464,449)
  for n,p,d in [('leg',h,c-h),('shin',c,ank-c)]:
   joint(n+k,p,frame(d,vec(-s*.53,1,0))@frame(aim[n+k],Y).T)
  joint('foot'+k,ank,rz(-s*21));tail('toe'+k)
 tail('belt')
 # cloth drifts after the ribs
 joint('skirtF',bind['skirtF']+Y*sway*.02,rx(.004*rise))
 joint('skirtB',bind['skirtB'],rx(-.003*rise))
 c=vec(0,sway,rise)
 torso=rz(yaw)@rx(-16-rise*-.10)
 joint('spine',vec(0,32,594)+c*.22,rx(-9+rise*.06))
 joint('chest',vec(-12,103,785)+c*.7,torso);tail('back')
 joint('cape1',vec(-12,-55,895)+c*.8,rx(-7+.08*rise)@rz(yaw))
 tail('cape2')
 joint('neck',vec(-19,210,970)+c+vec(0,.76,.23)*max(0,-look),rz(tilt*.45)@rx(-23-look*.7))
 joint('head',vec(-24,323,1037)+c+vec(tilt*-.55,look*.18,-look*1.26),rz(tilt+4.5)@rx(-17-look)@ry(-3+roll))
 # Stone contact and grind angle. The hand frame is shared with the steel.
 steel=vec(-183+test*32,461+far+test*167,bed(476+far)+21.0+.0078*far+lift)
 if name=='stay':steel[0]-=k1([(0,0),(138,0),(141,98),(145,17),(149,0),(165,0),(169,32),(173,95),(176,0),(180,0)])
 rA=rx(rock)@rz(7-6*test)@ry(3.0-3*test)
 rw=steel-rA@vec(0,76,-40)
 if name=='talk2':
  rA=rz(-33)@rx(-6)@ry(rturn)
  rw=vec(-212,407,646+rise*.27)
 lw=vec(lx,ly,lz)
 lA=rz(la)@rx(lp)@ry(lr)
 for s,k,w,H in [(-1,'R',rw,rA),(1,'L',lw,lA)]:
  shoulder=vec(s*244-14,187+14*s,946-10*s)+c
  shoulder+=vec(-yaw*2,yaw*s*3,0)
  if k=='L':
   shoulder+=vec(-cover*34,cover*32,-press*11)
   if name=='gives':shoulder[1]+=k1([(0,0),(26,0),(34,53),(61,53),(69,0),(84,0)])
  shoulder+=unit(w-shoulder)*max(0,norm(w-shoulder)-653)
  pole=vec(s*1.2,-.59,-.20-.48*test if k=='R' else .12)
  if k=='L':
   pole+=vec(0,-.56,.73)*cover
   if name=='stay2':pole+=vec(.8,-.11,.42)
  if name=='talk2':pole+=vec(0,-.11,.2)
  E=solve(shoulder,w,pole,338,322)
  joint('shoulder'+k,vec(26*s,167,953)+c,frame(shoulder-vec(0,160,930)-c,Y)@frame(aim['shoulder'+k],Y).T)
  ref=frame(aim['arm'+k],-Y)
  up=frame(E-shoulder,-Y)
  # Stable roll using the elbow's lateral side, even when the blade comes up
  def link(d):return frame(d,np.cross(X*s,d))@frame(aim['fore'+k],np.cross(X*s,aim['fore'+k])).T
  twist=0
  if name=='talk2':twist=38 if s<0 else -40
  if name=='gives' and s>0:twist=k1([(0,0),(10,-18),(16,-39),(20,-40),(33,-3),(64,-3),(74,-26),(84,0)])
  joint('arm'+k,shoulder,up@ry(twist)@ref.T)
  joint('fore'+k,E,frame(w-E,Z)@ry((lr if s>0 else rturn)*.56+test*30*(s<0))@frame(aim['fore'+k],Y).T)
  resthand=frame(aim['hand'+k],Y)
  joint('hand'+k,w,H@resthand.T)
  joint('fingers'+k,w+H@(Y*92),H@rx(uncurl if s<0 else fingerL)@resthand.T)
  tail('grip'+k)
 return M,P,A
base,pos,rot=motion('talk',0)
if __name__=='__main__':
 for n in lengths:
  for f in dict(stay=[0,21,151],stay2=[0,22],talk=[0],gives=[16,36],flinch=[12],talk2=[0])[n]:
   m,p,a=motion(n,f)
   print(n,f,*[b+str(p[b].round().astype(int)) for b in ['armL','foreL','handL','armR','foreR','handR']])
