from forms import *
from pillar import transition

def horn(m):
 # Start at the embouchure. The two courses pass each other in depth,
 # and the same strip folds back inside the bell to form the throat.
 route=[(-.36,.019,.17,.025),(-.34,.018,.168,.026),(-.32,.016,.165,.015),(-.274,.011,.16,.015),(-.253,.01,.157,.021),(-.22,.01,.155,.019),(-.092,.011,.151,.019),(-.01,.014,.15,.02)]
 for i in range(1,19):
  a=pi/2-i*(tau-.51)/18
  route.append((.167*cos(a),.013-.079*i/18,-.009+.16*sin(a),.02+.011*i/18))
 route.extend([(-.023,-.066,.153,.032),(.059,-.065,.15,.032),(.147,-.062,.135,.033),(.181,-.06,.125,.041),(.205,-.06,.121,.04),(.246,-.061,.114,.045),(.302,-.062,.103,.066),(.337,-.062,.096,.094),(.349,-.062,.093,.111),(.362,-.062,.09,.111)])
 def rings(n):return pathrings([p[:3] for p in route],[p[3] for p in route],n,(0,-1,0),-pi/2)
 # Blend to a finer radial resolution at the flare
 rs=rings(8);fine=rings(12)
 for j in range(30):
  if j in [0,3,28]:tex=('bronze',.65,.15)
  elif j in [1,4,29]:tex=light
  elif j in [6,7]:tex=('cord',0,1,2,0,1,True)
  else:
   v=.265+.265*(1-cos((j-8)*.32));w=.265+.265*(1-cos((j-7)*.32))
   tex=('gold',v,w)
  m.bridge(rs[j],rs[j+1],tex)
 m.disk(rs[0],('bronze',.42,.86),True,(1,2))
 transition(m,rs[30],fine[31],'gold',.33,.57)
 m.strips(fine[31:],[('bell',.18,.75,4),('gold',.6,.17),('bronze',.7,.19),light])
 a=fine[-1];c=Vector(route[-1][:3]);d=Vector((.979,0,-.206))
 for h,r,sty in [(.006,.089,brim),(-.039,.058,('bronze',.24,.86)),(-.104,.025,('shadow',.74,.15))]:
  b=[tuple(c+h*d+r*(Vector(p)-c).normalized()) for p in fine[-1]]
  m.bridge(a,b,sty);a=b
 m.disk(a,('shadow',.2,.01),axes=(1,2))
 # Red cord wraps over the upper left arc, ending in a tied silk tassel.
 path=[(-.12,-.078,.116),(-.107,-.112,.089),(-.08,-.096,.042),(-.048,-.07,-.021),(.002,-.067,-.111),(.036,-.078,-.188),(.039,-.077,-.209),(.045,-.076,-.232),(.059,-.07,-.286),(.06,-.07,-.301)]
 sweep(m,path,[.012,.012,.011,.011,.012,.025,.018,.024,.046,.039],6,[('cord',0,.38,2,0,1,True),('cord',.38,1,2,0,1,True),('cord',0,1,2,0,1,True),('cord',0,1,2,0,1,True),('cord',0,1),gold,brim,('cord',.1,.9,2,0,.75),('badge',.81,.97)],last=('badge',.88,.74),axis=(1,0,0),offset=-pi/2)
def kite(m):
 # A sewn, double-sided envelope, bellied between the spars. Each station
 # has a leading hem, billow, wing panel and trailing gusset.
 stations=[(0,-.555,.613,.013),(.142,-.524,.545,-.022),(.281,-.486,.446,-.061),(.327,-.471,.402,-.073),(.55,-.404,.349,-.122),(.851,-.296,.297,-.189),(1.115,-.189,.29,-.247),(1.191,-.157,.248,-.27),(1.318,-.106,.031,-.309)]
 def rib(s,k,h):
  x,f,b,z=stations[k]
  x*=s
  if k<=3:
   depths=[f,f+.044,-.241,-.158,.038,.215,.268,b-.056,b]
  else:
   depths=[f+(b-f)*v for v in [0,.068,.155,.347,.562,.753,.868,.925,1]]
  pts=[]
  for j,y in enumerate(depths):
   v=(y-f)/(b-f)
   wave=sin(pi*v)*(.047*sin(pi*abs(x)/1.32)+.006)
   zz=z+wave*.48-.025*sin(pi*abs(x)/.55)**2*sin(pi*v)
   zz+=.0145*h
   xx=x
   pts.append((xx,y,zz))
  return pts
 for side in [-1,1]:
  for h in [-1,1]:
   for k in range(len(stations)-1):
    a=rib(side,k,h);b=rib(side,k+1,h)
    for j in range(8):
     pts=[a[j],b[j],b[j+1],a[j+1]]
     if j==0 and h==1:
      # Half-round leading spar is sewn into the seam.
      def ridge(row):
       p,q=map(Vector,row[:2]);return tuple((p+q)*.5+Vector((0,0,.023)))
      l,r=ridge(a),ridge(b)
      for n,four in enumerate(([a[0],b[0],r,l],[l,r,b[1],a[1]])):
       m.quad(four,'beam' if k!=7 else 'bronze',[.82,.09][n],[.09,.6][n],(k%4)/4,(k%4+1)/4,rev=side<0)
      continue
     if k<=1 and 2<=j<=5:
      mat='badge';u=.5+side*k/4;t=.5+side*(k+1)/4
      v,w=[0,.142,.506,.856,1][j-2:j]
      v,w=1-v,1-w
     elif k<=2:
      mat='sun'
      u=abs(a[j][0])/.327;t=abs(b[j][0])/.327
      v,w=1-j/8,1-(j+1)/8
      if j in (0,7):mat='badge';v=.07;w=.025
     elif k<7 and j in range(1,7):
      mat='wing'
      u,t=[0,.23,.519,.846,1][k-3:k-1]
      v,w=[0,.146,.354,.532,.712,.876,1][j-1:j+1]
     else:
      mat='sun';u=(k-3)/5;t=(k-2)/5;v=j/8;w=(j+1)/8
     m.quad(pts,mat,v,w,u,t,rev=side*h<0)
  for k in [8]:
   a=rib(side,k,1)
   m.face([a[0],a[1],ridge(a)],'bronze',[(0,1),(1,1),(.5,0)],side<0)
  # Hem joins both skins
  for k in range(8):
   for j in (0,8):
    face=[rib(side,k,-1)[j],rib(side,k+1,-1)[j],rib(side,k+1,1)[j],rib(side,k,1)[j]]
    m.quad(face,'badge',.91,.749,k/8,(k+1)/8,rev=side*(1 if j==0 else -1)<0)
  for j in range(8):m.quad(section(rib(side,8,-1),rib(side,8,1),j),'badge',.86,.96,j/8,(j+1)/8,rev=side<0)
 # Two bowed wooden spars, keel and hanging hand bar
 for s in [-1,1]:

  sweep(m,[(s*.34,-.10,-.086),(s*.324,-.09,-.139),(s*.249,-.061,-.374),(s*.24,-.06,-.409)], [.023,.02,.019,.025],6,[gold,timber(),('cord',0,1,2,0,1,True)],axis=(1,0,0))
 # The central batten slips under the embroidered pocket.
 def shoulder(style):
  return lambda i:style if i!=1 else None
 sweep(m,[(0,-.596,.039),(0,-.518,.041),(0,-.293,.042),(0,-.238,.027)],.022,6,[gold,shoulder(timber()),shoulder(gold)],gold,axis=(1,0,0))
 sweep(m,[(0,.265,.033),(0,.312,.043),(0,.551,.041),(0,.618,.042)],.022,6,[shoulder(gold),shoulder(timber()),gold],last=gold,axis=(1,0,0))
 sweep(m,[(x,-.06,-.42) for x in [-.30,-.259,-.204,.204,.259,.30]],[.021,.023,.02,.02,.023,.021],8,[gold,wood,('cord',0,1,2,0,1,True),wood,gold],gold,gold,offset=-pi/2)
