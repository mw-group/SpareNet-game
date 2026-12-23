from forms import *
def wheel(m,s,y):
 # Wrought rim and radial discs. Four between-spoke sockets per wheel.
 def pt(a,r,d):return (s*(.912+d),y+s*r*cos(a),.5+r*sin(a))
 def st(a,r):return (.5+.948*r*cos(a),.5-.948*r*sin(a))
 n=16
 rs=[[pt(i*tau/n,r,d) for i in range(n)] for r,d in [(.518,-.064),(.518,.041),(.493,.070)]]
 m.strips(rs,[('iron',.79,.35,4),('iron',.48,.11,4)])
 m.disk(rs[0],'wheel',True,coords=[(x,1-v) for x,v in [st(i*tau/n,.514) for i in range(n)]])
 # Raised hub
 hub=[pt(i*pi/4,.137,.086) for i in range(8)]
 m.disk(hub,'wheel',coords=[(.5+.131*cos(i*pi/4),.5+.131*sin(i*pi/4)) for i in range(8)])
 for i in range(8):
  a=i*pi/4
  ps=[hub[i],rs[-1][2*i],rs[-1][2*i+1],rs[-1][(2*i+2)%16],hub[(i+1)%8]]
  uv=[st(a,.137),st(a,.493),st(a+pi/8,.493),st(a+pi/4,.493),st(a+pi/4,.137)]
  if i%2:
   m.face(ps,'wheel',uv)
  else:
   gap=[(a+pi/8,.216),(a+.21,.369),(a+pi/4-.21,.369)]
   ps.extend(pt(t,r,.073) for t,r in gap);uv.extend(st(t,r) for t,r in gap)
   for f in [(0,1,6,5),(1,2,6),(2,7,6),(2,3,7),(3,4,5,7),(4,0,5)]:
    m.face([ps[j] for j in f],'wheel',[uv[j] for j in f])
   floor=[pt(t,r,-.038) for t,r in gap]
   m.bridge(ps[5:],floor,('beam',.52,.98,3))
   m.disk(floor,black,coords=[(.5,0),(1,1),(0,1)])
def package(m,x,y,z,w,h,d,az,kind):
 def tr(a,b,c):return (x+a*cos(az)-b*sin(az),y+a*sin(az)+b*cos(az),z+c)
 rs=[boxring(v,w*.5*r,d*.5*r,.044,tr) for v,r in [(0,.94),(.052,1),(h-.04,.99),(h,.90)]]
 for j,(a,b) in enumerate(zip(rs,rs[1:])):
  for i in range(8):
   if i%2:m.quad(section(a,b,i),'honey',.71,.36)
   elif kind==1:m.quad(section(a,b,i),'crate' if i else 'mark',[1,.89,.10][j],[.89,.10,0][j])
   else:
    if i in [0,4]:
     # folded paper sides and twine
     m.quad(section(a,b,i),'parcel',[0,.045,.183][j],[.045,.183,.204][j],.125,.837)
    else:m.quad(section(a,b,i),'parcel',[0,.05,.19][j],[.05,.19,.24][j],.08,.9)
 m.disk(rs[-1],'parcel' if kind==0 else 'crate')
def cart(m):
 # The wooden body is a single scooped U, with curved sheer at the ends
 profile=[(-.703,.78),(.703,.78),(.752,.82),(.765,.914),(.81,1.235),(.816,1.293),(.785,1.31),(.722,1.295),(.694,1.239),(.663,.917),(-.663,.917),(-.694,1.239),(-.722,1.295),(-.785,1.31),(-.816,1.293),(-.81,1.235),(-.765,.914),(-.752,.82)]
 ys=[1.45,1.355,.05,-1.355,-1.45]
 rs=[]
 for y in ys:
  rs.append([(x*(1-.026*(y/1.45)**2),y,z-.065*(1-(y/1.45)**2)*max(0,(z-.92)/.39)) for x,z in profile])
 for k,(a,b) in enumerate(zip(rs,rs[1:])):
  for i in range(len(a)):
   pts=section(a,b,i)
   if i in [3,8,10,15]:
    if k in (0,3):m.quad(pts,'band',0,1,0,1)
    else:m.quad(pts,'blue' if i in [3,15] else 'oak',0 if k==1 else 1,1 if k==1 else 0,*((.75,0) if i in (3,10) else (0,.75)),True)
   elif i in [0,9]:m.quad(pts,'oak' if i==9 else 'beam',0,1,0,1)
   else:
    if k in (0,3):m.quad(pts,'bronze',.75,.39)
    elif i in [5,6,11,12]:m.quad(pts,'honey',0,1,.06,.4,True)
    else:m.quad(pts,'beam',0,1,.08,.69,True)
 for r,d in [(rs[0],True),(rs[-1],False)]:m.disk(r,'beam',d,(0,2))
 for y in (-.8,.8):
  # contoured bolster and through axle
  ax=[(-.852,.101,.5),(-.652,.106,.51),(-.51,.137,.679),(.51,.137,.679),(.652,.106,.51),(.852,.101,.5)]
  sweep(m,[(x,y,z) for x,r,z in ax],[r for x,r,z in ax],6,[black,('iron',.9,.3),lambda i:timber() if i!=4 else None,('iron',.9,.3),black])
  for side in [-1,1]:wheel(m,side,y)
 package(m,.193,-.704,.917,.628,.502,.524,.092,0)
 package(m,.249,.8,.917,.591,.452,.487,-.077,1)
 # slouching canvas mail sack tied at the throat
 p=[(.917,.277,.229,-.272,.102),(.992,.325,.302,-.281,.109),(1.206,.357,.338,-.281,.09),(1.342,.34,.3,-.263,.078),(1.412,.112,.106,-.182,.059),(1.451,.11,.099,-.18,.061),(1.508,.179,.143,-.186,.07)]
 rings=[]
 for k,q in enumerate(p):
  ring=circle(12,*q)
  rings.append([(x+.012*sin(i*3.5),y+.013*cos(3*i),z+(.023*cos(i*2.24) if k==6 else 0)) for i,(x,y,z) in enumerate(ring)])
 m.strips(rings,[('badge',1,.91),('badge',.91,.644),('badge',.644,.238),('badge',.238,0),'rope',('badge',.16,.05)],last=('badge',.911,.75,1,.06,.89))
