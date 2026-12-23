from geom import *
import yard,canal
def crane():
 m=Mesh('crane',460)
 yard.stonefoot(0,0,2.008,2,-.15,.35)
 # Taper and slight lean in the spar
 levels=[(.35,.414),(.68,.37),(.882,.376),(1.85,.34),(3.97,.302),(4.402,.35),(4.80,.351)]
 rs=[ring(.016*sin(z),-.024*sin(.72*z),z,d,d,.26) for z,d in levels]
 for j,(a,b) in enumerate(zip(rs,rs[1:])):
  if j in [1,4]:connect(a,b,lambda i,f:('band',rect(.001,1,.238 if not i%2 else .041,0)))
  else:connect(a,b,colstyle('tar' if j==0 else 'oak',levels[j][0]/5,levels[j+1][0]/5))
 # Bowed diagonal strut and windlass
 beam([(0,-.08,1.652),(.012,-.44,2.096),(.016,-1.71,3.463),(0,-2.91,4.794)],[.338,.304,.237,.272],'grain',n=6,start=pi/6,bands={0:band('iron',repeat=3)})
 wheel(.239,0,1.4,.351,.166,n=10)
 beam([(0,.183,4.882),(0,-.308,4.834),(0,-1.852,4.798),(0,-2.741,4.858),(0,-3.133,4.891)],[(.309,.274),(.322,.288),(.222,.22),(.24,.257),(.217,.215)],'oak',n=6,start=pi/6,ends=('end','end'),bands={0:band('iron',repeat=3),3:band('green',repeat=3)})
 wheel(0,-3.059,4.845,.171,.263,n=8)
 # Rope has a painted helical lay
 for u,v in [(4.72,3.741),(3.741,2.721)]:
  beam([(0,-3.095,u),(0,-3.095,v)],[.096,.096],'rope',n=5)
 # hook
 beam([(0,-3.095,2.729),(.074,-3.099,2.592),(.066,-3.10,2.50),(-.038,-3.102,2.471),(-.116,-3.10,2.532),(-.109,-3.094,2.606)],[.103,.099,.094,.083,.072,.048],'iron',n=5,axis=(0,1,0),ends=(None,'edge'))
 # Tied load, in the same suspended orientation as the game
 def mount(x,y,z):
  return A([x*.917-y*.392-.074*z,-3.1+x*.392+y*.92,1.952+z+x*.073])
 for s in (-1,1):
  beam([(-.027,-3.10,2.508),mount(.477*s,0,.367)],[.069,.071],'rope',n=5,axis=(0,1,0))
 slabs=[]
 for x,d,h,z in [(-.765,.172,.518,-.025),(-.67,.22,.742,0),(-.518,.2,.743,0),(-.437,.207,.747,0),(.437,.22,.736,0),(.518,.212,.738,0),(.717,.197,.674,.025),(.756,.147,.538,.004)]:
  slabs.append(A([mount(x,y,z+w) for y,w in [(-d*.50,-h*.435),(-d*.49,h*.405),(-d*.14,h*.50),(d*.5,h*.463),(d*.5,-h*.5)]])[::-1])
 for j,(l,r) in enumerate(zip(slabs,slabs[1:])):
  def style(i,f):
   if j in (2,4):return 'rope',rect(.015,.95,.824,.05)
   u,v=[(0,.1),(.01,.173),None,(.21,.806),None,(.82,.98),(.88,1)][j]
   return strip('top' if i in [1,2] else ('shade' if i==4 else 'slate'),u,v,*((0,1) if i in [2,3] else (1,0)))
  connect(l,r,style)
 cap(slabs[0],'slate',True,(1,2));cap(slabs[-1],'slate',False,(1,2))
 return m
def flowers(x,y,z,w,d,h,n=6,seed=4):
 # bell-heather, broken silhouette with high and low sprays
 rs=[]
 for i,(t,s) in enumerate([(0,.79),(.58,1)]):
  r=ellipse(x+.08*t*w,y,z+t*h,w*s,d*s,n,seed)
  for j in range(n):r[j,2]+=(.14*sin(j*5+seed)+.041*cos(j*1.3))*h*t
  rs.append(r)
 connect(*rs,band('bloom',repeat=n//2,lo=.26,hi=1))
 peak=[x+.08*w,y+.06*d,z+h]
 for j in range(n):
  p,q=rs[1][j],rs[1][(j+1)%n]
  face([p,q,peak],'bloom',rect(.04,.45,.41,.04)[:2]+[(.28,0)])
def carving(p,k):
 o=p.mean(0)
 b=ring(0,0,0,1,1,.43)[:,:2]+.5
 def loop(sc,push):
  q=[]
  for x,z in (b-.5)*sc+.5:
   q.append((1-z)*(p[0]*(1-x)+p[1]*x)+z*(p[3]*(1-x)+p[2]*x)+[0,-push,0])
  return A(q)
 l=loop(.965,.026);r=loop(.832,-.022)
 for i in range(4):
  j=(i+1)%4
  face([p[i],p[j],l[i*2+1],l[i*2]],'shade',rect(.08,.60,.74,.12))
  face([p[j],l[j*2],l[i*2+1]],'shade',[(0,1),(.4,.7),(.02,.1)])
  for h in [2*i,2*i+1]:
   w=(h+1)%8
   face([l[h],l[w],r[w],r[h]],'top' if i in (2,3) else 'slate',rect(.07,.48,.7,.31))
 face(r,k,b*[1,-1]+[0,1])
def gate():
 m=Mesh('gatepost',700)
 for s in [-1,1]:
  rows=[(-1.042,1.074,1.338,0),(.32,1.079,1.361,.01),(.53,1.066,1.354,.039),(.648,.908,1.18,.031),(.73,.902,1.151,.031),(1.82,.935,1.212,-.014),(1.902,.873,1.145,-.02),(1.958,.962,1.23,-.01),(2.29,.905,1.228,-.007),(2.901,.885,1.211,.011),(3.556,.89,1.204,.017),(3.664,.987,1.253,.021),(3.929,1.029,1.298,.025),(4.006,.965,1.267,.021),(4.306,.892,1.17,.012)]
  rs=[]
  for j,(z,w,d,dx) in enumerate(rows):
   r=ring(s*(1.457+dx),-.028*s,z,w,d,.26)
   if j>0:
    r[:,2]+=[.035*sin(i*1.62+j*.31+s)+.031*s*cos(i-j*.5) for i in range(8)]
    r[0,2]-=.066*sin(.65*j)
   rs.append(r)
  for j,(l,r) in enumerate(zip(rs,rs[1:])):
   def style(i,f):
    k=['wall','slate','top','shade','wall','top','shade','slate','slate','slate','shade','moss','top','shade'][j]
    if j==8 and i==0 and s==1:return carving(f,'horn')
    if i%2:
     if k=="wall":return k,rect(.85,.99,.99,0)
     return k,rect(.27,.83,.47,.25)
    if k=='wall':return (k,rect(0,.99,.98,0)) if (i+j+s)%3 else (k,rect(.99,.99,0,.01))
    if j in (7,8,9):
     a,b=[.93,.73,.45,.035][j-7:j-5];return k,rect(.06,a,.92,b)
    return k,rect(.04,.91,.93,.47 if k!='moss' else .03)
   connect(l,r,style)
 # Exceptionally broad capstone with a raised centre for the relief
 rs=[]
 for x,z,h,d in [(-2.314,4.66,.476,1.16),(-2.23,4.668,.691,1.417),(-1.915,4.679,.751,1.55),(-.457,4.635,.785,1.495),(.455,4.636,.836,1.6),(1.496,4.675,.73,1.48),(2.179,4.74,.626,1.39),(2.300,4.745,.455,1.105)]:
  r=ring(0,0,x,d,h,.20)[:,[2,0,1]]+[0,-.019,z]
  rs.append(r)
 for j,(l,r) in enumerate(zip(rs,rs[1:])):
  def style(i,f):
   if i==6 and j==3:return carving(f[[1,2,3,0]],'pick')
   if i==0:return strip('shade',.01,.93)
   if i==4:return strip('top',.025+.95*(l[0,0]+2.35)/4.7,.025+.95*(r[0,0]+2.35)/4.7)
   if i in (3,5):return strip('top',.04,.98,.06,.27)
   if j in (0,6):return strip('slate',.61,.69)
   if i in (2,6):
    return strip('slate',.08+.84*(l[0,0]+2.35)/4.7,.08+.84*(r[0,0]+2.35)/4.7,*((.92,.16) if i==2 else (.08,.85)))
   return strip('shade',.01,.8)
  connect(l,r,style)
 cap(rs[0],'slate',True,(1,2));cap(rs[-1],'slate',False,(1,2))
 flowers(-1.77,.15,4.925,.774,.523,.273,6)
 flowers(-1.348,.163,4.93,.546,.423,.17,5,2)
 flowers(1.834,-.098,4.932,.611,.621,.221,5,0)
 return m
