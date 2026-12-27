"""Controls are world-space marks. Solve the clavicle, arm and leg chains
before baking bone-relative linear transforms at 30 Hz."""
import numpy as np
from sculpture import v,rot,smooth,mix,clamp,X,D,Z,unit,norm,hip,knee,ankle,elbow,shoulder,wrist,knob,tip,C,headR,fingerstart
from math import *
O=v(0,0,0);I=np.eye(3)
chest=v(-303,371,973);nape=v(-175,402,1203);joint=v(-26,419,1255)
base=v(-232,338,433)
roles={
 'root':(None,O,160*Z),'hips':('root',base,v(-251,342,659)),
 'spine':('hips',v(-251,342,659),chest),'chest':('spine',chest,nape),
 'neck':('chest',nape,joint),'head':('neck',joint,C+headR@(120*Z)),
 'ear':('head',v(145,317,1327),v(411,267,1510)),
 'shoulderR':('chest',v(-319,410,1169),shoulder),'armR':('shoulderR',shoulder,elbow),'foreR':('armR',elbow,wrist),
 'handR':('foreR',wrist,fingerstart),'fingersR':('handR',fingerstart,tip),
 'legR':('hips',hip,knee),'shinR':('legR',knee,ankle),'footR':('shinR',ankle,ankle+v(-120,196,-62)),
 'cloth':('shoulderR',v(-644,318,970),v(-861,343,241))}
def arc(a,b):
 a,b=unit(a),unit(b)
 return rot(np.cross(a,b),degrees(acos(np.clip(a@b,-1,1))))
def solve(start,goal,pole,bend0,end0,start0):
 a=norm(bend0-start0);b=norm(end0-bend0)
 aim=unit(goal-start)
 q=unit(pole-aim*(pole@aim))
 d=np.clip(norm(goal-start),abs(a-b)+.5,a+b-.25)
 along=(a*a+d*d-b*b)/(2*d)
 bend=start+along*aim+sqrt(max(0,a*a-along*along))*q
 end=start+d*aim
 r1=arc(bend0-start0,bend-start)
 r2=arc(end0-bend0,end-bend)
 normal=unit(np.cross(bend-start,end-bend));n0=unit(np.cross(bend0-start0,end0-bend0))
 def twist(r,axis,f):
  x=r@n0
  t=degrees(atan2(np.cross(x,normal)@axis,x@normal))
  return rot(axis,t*f)@r
 return bend,end,twist(r1,unit(bend-start),.67),twist(r2,unit(end-bend),.49)
def curve(t,stations):
 # Monotone Hermite interpolation with flat ends.
 a=np.array(stations,float);times=a[:,0];values=a[:,1:]
 if t<=times[0]:return values[0]
 if t>=times[-1]:return values[-1]
 k=np.searchsorted(times,t)-1
 delta=np.diff(values,axis=0)/np.diff(times)[:,None]
 def slope(i):
  if i<=0 or i>=len(delta):return 0
  x,y=delta[i-1],delta[i]
  return np.where(x*y<=0,0,2*x*y/np.where(x*y<=0,1,x+y))
 h=times[k+1]-times[k];r=(t-times[k])/h
 return mix(values[k],values[k+1],smooth(r))+r*(1-r)*h*(slope(k)*(1-r)-slope(k+1)*r)
def pose(clip,frame):
 out={'root':(I,O)}
 def place(n,r=I,shift=O,pivot=None):
  a=roles[n][1] if pivot is None else pivot
  out[n]=(r,shift+a-r@a)
 def at(n,p):
  r,b=out[n];return r@p+b
 def setjoint(n,p,r):
  out[n]=(r,p-r@roles[n][1])
 breathe=lambda lag:curve(frame-lag,[(1,0),(21,.42),(42,1),(53,.975),(77,.48),(103,0)])[0] if clip=='listens' else 0
 lift=lambda lag:curve(frame-lag,[(4,0),(22,.28),(41,.88),(51,1),(61,.995),(78,.77),(105,0)])[0] if clip=='listens' else 1
 press=lambda lag:curve(frame-lag,[(1,0),(10,.275),(18,.605),(27,.89),(33,1),(39,.964),(47,.74),(59,.265),(63,.084),(65,0)])[0] if clip=='uneasy' else 0
 rest=clip in ('still','listens','uneasy')
 down=clip=='slump'
 place('hips',rot(X,-6 if down else 0),v(4,9,-32) if down else D*breathe(0)*3)
 place('spine',rot(X,-8 if down else .47*breathe(2)),v(-12,4,-48) if down else v(0,5,3)*breathe(2))
 place('chest',rot(D,-13 if down else .76*breathe(4)),v(-38,24,-141) if down else v(0,8,6)*breathe(4)+v(5,-5,-5)*press(0))
 place('neck',rot(D,-18 if down else .9*press(2)),v(-19,66,-160) if down else v(0,4,3)*breathe(6)+v(6,-6,-15)*press(2))
 place('head',rot(X,-6)@rot(D,3) if down else (headR.T if clip=='turn' else rot(D,.85*press(4))),v(-6,84,-159) if down else (v(-32,174,74) if clip=='turn' else v(3,-5,-8)*press(4)),C)
 if clip=='turn':place('ear',rot(Z,2)@rot(D,-3),v(68,125,52))
 elif down:place('ear',rot(D,16)@rot(Z,-6),v(63,203,-193))
 else:place('ear',I,v(0,-9,-4)*press(6))
 a=at('hips',hip)
 k,f,rl,rs=solve(a,ankle,knee-hip,knee,ankle,hip)
 setjoint('legR',a,rl);setjoint('shinR',k,rs);setjoint('footR',f,I)
 place('cloth',rot(D,-2 if down else -.53*breathe(9)),v(-3,89,-104) if down else v(0,4,5)*breathe(9))
 # the elbow pole starts just outside the bent knee
 pole=elbow-shoulder
 hrot=I;frot=I;target=wrist;offset=O
 if clip=='listens':
  hrot=rot(D,17*(1-lift(6)))@rot(Z,6*(1-lift(6)))
  frot=rot(D,-24*(1-lift(9)))
  target=wrist+v(-58,28,-103)*(1-lift(4))
  offset=v(0,6,7)*breathe(6)+v(0,4,4)*lift(0)
 elif clip=='uneasy':
  offset=v(-24,95,35)*press(2)
  # travel clear of the face, then rest against the higher iron
  marks=[(0,*wrist),(.235,-178,961,1212),(.487,-200,975,1540),(.745,-174,688,1663),(1,-139,340,1680)]
  target=curve(press(4),marks)
  pole=mix(pole,v(-580,588,-295),press(3))
  hrot=rot(Z,-17*press(6))@rot(D,5*press(6))
  frot=rot(D,-28*press(6))@rot(X,-27*press(6))
 elif clip=='draw' or clip=='strike':
  t=clamp(frame/24) if clip=='draw' else 1
  target=mix(wrist,v(-542,1587,1173),smooth(t))
  offset=v(-7,72,19)*smooth(t)
  pole=mix(pole,v(-382,118,-295),smooth(t))
  hrot=rot(Z,98*smooth(t))@rot(D,11*smooth(t))
  frot=rot(D,28*t)
  if clip=='strike':
   offset=v(20,118,46);target=v(-28,333,1659)
   pole=v(-634,607,-266);hrot=rot(Z,-13);frot=rot(D,54)@rot(X,-40)
 elif clip=='turn':
  target=wrist+v(-80,43,-87);frot=rot(D,17)
 elif down:
  offset=v(-118,126,-184)
  target=v(-945,819,118)
  pole=v(-391,259,-85)
  hrot=arc(knob-wrist,v(-.38,.92,-.07));frot=rot(X,0)
 start=shoulder+offset
 place('shoulderR',arc(shoulder-roles['shoulderR'][1],start-at('chest',roles['shoulderR'][1])),offset,shoulder)
 e,b,r1,r2=solve(start,target,pole,elbow,wrist,shoulder)
 setjoint('armR',start,r1);setjoint('foreR',e,r2)
 if down:hrot=arc(r2@(knob-wrist),v(.97,-.24,-.109))@r2
 setjoint('handR',b,hrot)
 setjoint('fingersR',at('handR',fingerstart),hrot@frot)
 return out
def skin(p,w,transforms):
 weights=np.array([[a.get(n,0) for n in roles] for a in w])
 palette=np.stack([np.column_stack(transforms[k]) for k in roles])
 return np.einsum('ik,kjl,il->ij',weights,palette,np.column_stack((p,np.ones(len(p)))))
def keyposes():
 return [('still',0),('listens',0),('uneasy',16),('uneasy',23),('uneasy',36),('draw',24),('strike',0),('turn',0),('slump',0)]
if __name__=='__main__':
 from atlas import P,F,W,tags,UV,names
 from review import issues
 from draw import capture
 from PIL import Image
 bg=Image.new('RGB',(1530,1614),(132,130,126))
 for i,(n,t) in enumerate(keyposes()):
  tr=pose(n,t);p=skin(P,W,tr);print(n,t,p.min(0),p.max(0),flush=True)
  issues(p,F,tags,names)
  for label in ['handR','fingersR']:
   mask=np.array([w.get(label,0)>.49 for w in W]);print(label,p[mask].min(0).round(),p[mask].max(0).round())
  im=Image.fromarray(capture(p,F,UV,np.asarray(Image.open('tmp/paper.jpg')),510,538,.236,-46 if n in ('draw','turn') else -7,5))
  bg.paste(im,(i%3*510,i//3*538),im)
 bg.save('tmp/poses.jpg',quality=95)
