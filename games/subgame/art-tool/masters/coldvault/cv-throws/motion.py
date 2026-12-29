from asset import *
def clamp(u):return min(1.,max(0.,u))
def ease(u):
 u=clamp(u);return u*u*(3-2*u)
def smooth(a,b,t):return ease((t-a)/(b-a))
def trs(p,R):return M.Translation(p)@R.to_4x4()
def rot(a,b,c):return Euler((a,b,c)).to_matrix()
def limb(s,right,hand):
 a=20 if right else 2
 p=rest[a].translation;w=hand.translation
 vec=w-p;L=vec.length;d=vec.normalized()
 pole=V((.88 if right else -.65,-.29,-1))
 u=(pole-d*pole.dot(d)).normalized()
 A=(rest[a+1].translation-p).length;B=(rest[a+2].translation-rest[a+1].translation).length
 x=(A*A-B*B+L*L)/(2*L)
 e=p+d*x+u*sqrt(max(.000001,A*A-x*x))
 for i,j,l in [(a,p,e),(a+1,e,w)]:
  q=rest[i].to_3x3()
  s[i]=trs(j,q.col[1].rotation_difference(l-j).to_matrix()@q)
 s[a+2]=hand
def fingers(s,R,right,openamt,k):
 hand=22 if right else 4
 for f in range(5):
  for a in range(3):
   i=hand+1+3*f+a
   if right:
    wrap=[(-.58,.84,.01),(-1,.19+.096*(f-1),.02),(-.91,-.36,.01)]
    if k in (1,3):wrap=[(-.79,.68,.01),(-1,-.01+.13*(f-1),.015),(-.76,-.56,.01)]
    if k==2:wrap=[(-.87,.53,.025),(-1,-.16+.12*(f-1),.025),(-.61,-.81,.02)]
    if f==0:wrap=[(-.84,.52,-.02),(-.98,-.11,.01),(-.81,-.47,-.07)]
    if f==4:wrap=[(-.78,-.54,-.22),(-.98,.12,-.16),(-.97,.3,-.12)]
    opened=V((-.41-.14*a,1,.19-f*.16)) if f!=4 else V((-.95,.17,.36))
    d=V(wrap[a]).normalized().lerp(opened.normalized(),openamt)
   else:
    d=rest[i].to_3x3().col[1].copy()
    if f==0:
     d=V([(.99,.17,.18),(.93,.12,.33),(.52,.02,.93)][a]).normalized().lerp(V((.79,.51,.11)),openamt)
    elif f==4:d=V([(.63,.48,.56),(.47,.45,.78),(.65,.31,.66)][a]).normalized().lerp(d,openamt)
    else:d=d.lerp(V((.67,.61,-.14)),openamt*.75)
   parent=i-1 if a else hand
   m=rest[i].to_3x3()
   axis=m.col[1]
   if a==2:
    if right:axis=m@V((-7,10,-2) if f==0 else (14,11,3) if f==4 else (-15,6,1))
    else:axis=m@V((-7.5,11,3.4) if f!=4 else (2,10,2))
   q=axis.normalized().rotation_difference(d.normalized()).to_matrix()@m
   s[i]=trs(s[parent]@(rest[parent].inverted()@rest[i].translation),R@q)
def pose(k,name,t):
 s=list(rest)
 ready=V((.097,.354,-.081 if k<3 else -.050))
 base=V((-.075,-.255,.29))
 below=V((.163,.163,-.57))
 start=V((.74,-.48,-.32))
 arc=V((.052,.351,-.063 if k<3 else -.050))
 cock=V((.103,.305,-.055 if k<3 else -.037))
 aim=V((-.24,-.45,.18))
 left0=V((-.19,.234,-.286))
 left1=V((-.17,.312,-.17))
 left=left0.copy();r=base.copy();p=ready.copy()
 leftrot=V((0,0,-.48));l_open=.75;spread=0.;engage=0.;pin=0.;lit=0.;pullvec=V()
 post=name in ('hold','throw','roll')
 if name=='idle':
  a=t*tau/2.5;p+=V((.003*sin(a),.002*sin(a),.003*(1-cos(a))));r.y+=.016*sin(a)
 if name=='run':
  a=t*tau/.6
  p+=V((-.034*(1-cos(a)),.038*sin(a),-.015*(1-cos(2*a))+.012*sin(a)))
  r+=V((.21*sin(a),-.24*(1-cos(a)),.19*sin(a)))
  left+=V((.017*(1-cos(a)),.055*(1-cos(a)),.063*(1-cos(a))))
 if name in ('draw','away'):
  u=t/.6 if name=='draw' else 1-t/.3
  lift=smooth(0,.65,u);settle=sin(pi*smooth(.39,1,u))
  p=below.lerp(ready,lift)+V((-.019*settle,.03*settle,.022*settle))
  r=start.lerp(base,lift)+V((-.22*settle,.115*settle,.16*settle))
  left=V((-.17,.15,-.59)).lerp(left0,smooth(.19,1,u))
 if name=='pull':
  inarm=smooth(0,.225,t);out=smooth(.315,.6,t)
  p=ready.lerp(arc,inarm).lerp(cock,out)
  r=base.lerp(V((-.095,-.15,.14)),inarm).lerp(aim,out)
  engage=smooth(0,.197,t)*(1-smooth(.357,.57,t))
  pin=smooth(.25,.42,t)
  lit=smooth(.215,.285,t)
  pullvec=V((-.091*pin**2,-.126*pin,-.014*pin))
  left=left0.lerp(left1,out)
  l_open=.75-.74*engage
 if post:
  p=cock.copy();r=aim.copy();left=left1.copy();pin=lit=1
 if name=='hold':
  a=t*tau;p+=V((.0017*sin(a),.0021*sin(a),.0019*(1-cos(a))))
  r.x+=.023*sin(a)
 def swing(t):
  a=smooth(0,.078,t);b=smooth(.068,.207,t);c=smooth(.21,.5,t)
  roll=name=='roll'
  load=V((.137,.264,-.149)) if roll else V((.168,.233,.015))
  reach=V((.047,.475,-.051 if roll else .032))
  q=cock.lerp(load,a).lerp(reach,b).lerp(below,c)
  ang=aim.lerp(V((-.6,-1,.05)) if roll else V((.48,-.28,.6)),a).lerp(V((-.65,-.53,-.14)) if roll else V((-.97,-.28,.37)),b).lerp(start,c)
  return q,ang
 if name in ('throw','roll'):
  p,r=swing(t);left=left1.lerp(V((-.168,.153,-.57)),smooth(.03,.43,t))
  spread=smooth(.12,.195,t)*(1-smooth(.31,.5,t))
 handR=rot(*r)
 bias=V(([.073,.067,.063,.070][k],-.052,-.003))
 wrist=p+handR@bias
 limb(s,True,trs(wrist,handR@rest[22].to_3x3()))
 fingers(s,handR,True,spread,k)
 if name in ('throw','roll') and t>.15:
  p,r=swing(.15);dt=t-.15
  p+=V((-.6*dt,5.9*dt,(1.35 if name=='throw' else -.92)*dt-4.9*dt*dt))
  r.x-=dt*10;r.z+=dt*4
 R=rot(*r)@rot(0,0,-.55 if k<3 else -.22)
 s[38]=trs(p,R@rest[38].to_3x3())
 for i in range(39,49):s[i]=s[38]@rest[38].inverted()@rest[i]
 target=V((.002,-.03,(H[k]-grip[k]-6)*.001)) if k<3 else V((.006,-.005,.111))
 if name=='pull':
  if k<3:
   s[45].translation+=R@pullvec
   if t>.38:s[45].translation=s[45].translation.lerp(V((-.36,.075,-.63)),smooth(.38,.6,t))
  left=left.lerp(p+R@(target+pullvec)+V((-.113,-.084,-.054)),engage)
  if pin>0:left.x-=.009*pin*engage
  leftrot.z+=.38*engage
 if k<3 and post:
  s[45].translation=V((-.36,.075,-.63))
 if k==3:
  tip=p+R@V((.010,.002,.123))
  s[46]=M.Translation(tip)@M.Scale(max(.0001,lit),4)@M.Translation(-tip)@s[46]
 if name in ('throw','roll') and t>.15:
  dt=t-.15
  s[44].translation+=V((.96,-2.12,.16))*dt
  s[44]=s[44]@rot(-dt*4,-dt*11,0).to_4x4()
 RL=rot(*leftrot)
 limb(s,False,trs(left,RL@rest[4].to_3x3()))
 fingers(s,RL,False,l_open,k)
 return s
