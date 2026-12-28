from core import *
from joinery import stripe
def bell(m):
 # The bell interior, pivot and clapper are a single returning profile.
 n=24
 off=.085
 clapper=[(.044,1.62),(.075,1.655,'iron',.7,1),(.097,1.717,'iron',.38,.74),(.095,1.761,'brass',0,.3),(.068,1.813,'iron',.1,.37),(.039,1.83,'iron',.2,.47),(.033,2.564,'iron',.23,.79),(.113,2.644,'under',.93,.45),(.268,2.625,'under',.41,.24),(.37,2.547,'under',.24,.54),(.417,2.305,'under',.54,.83),(.475,2.051,'under',.83,.48),(.547,1.86,'under',.92,.61),(.568,1.793,'brass',.63,.89),(.622,1.761,'brass',.95,.7),(.645,1.775,'brass',.3,.15)]
 low,lip=m.turn(n,0,0,clapper,2,off)
 m.cap(low,'iron',rect=(.21,.2,.29,.5))
 # Cast wax bonded to the outer edge, leaving an open mouth
 bell_wax(m)
 m.part='hard'
 shell=[(.681,1.875),(.611,1.935,'brass',.42,.766),(.586,1.961,'brass',.32,.42),(.603,1.988,'brass',.155,.3),(.568,2.018,'brass',.02,.155),(.546,2.051,'bell',.823,.98),(.492,2.297,'bell',.45,.823),(.466,2.538,'bell',.024,.45),(.49,2.558,'brass',.892,.99),(.491,2.59,'brass',.792,.892),(.47,2.613,'brass',.739,.792),(.45,2.666,'iron',0,1,6),(.429,2.698,'brass',.03,.2),(.356,2.768,'brass',.492,.697),(.27,2.804,'brass',.282,.492),(.202,2.817,'brass',.194,.282),(.191,2.849,'brass',.016,.194)]
 _,crown=m.turn(n,0,0,shell,2,off)
 plugs=[]
 for sign in (-1,1):
  # Wrought iron suspension links follow the shoulder out to the beam
  def ring(cx,w,d,h):return [(cx*sign+a*w,b*d,h) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  hole=ring(.093,.061,.076,2.849)
  plugs.append(hole)
  v=hole
  for cx,w,d,h,t,b in [(.102,.063,.077,2.882,.58,.92),(.167,.065,.072,2.933,.33,.58),(.235,.057,.077,3.016,.14,.33),(.244,.061,.099,3.109,.06,.16)]:
   u=ring(cx,w,d,h)
   m.band(u,v,'iron',t,b,2,.118,.15);v=u
 m.cap(crown,'iron',plugs)
 def timber(x,dy,dz,cut,z=3.256,y=0,jag=0):
  return [(x+jag*cos(j*2.336),y+a,z+b) for j,(a,b) in enumerate([(-dy,-dz+cut),(-dy,dz-cut),(-dy+cut,dz),(dy-cut,dz),(dy,dz-cut),(dy,-dz+cut),(dy-cut,-dz),(-dy+cut,-dz)])]
 rows=[(0,.137,.117,.032),(.158,.14,.116,.032),(.168,.163,.147,.064),(.183,.171,.147,.072),(.305,.171,.147,.072),(.323,.163,.147,.064),(.34,.142,.119,.031),(.478,.144,.124,.039,3.256,.004),(.836,.139,.114,.039,3.245,.006),(1.04,.149,.112,.032,3.248,.013),(1.35,.151,.126,.041,3.26,.008),(1.54,.138,.122,.04,3.263,.009,.021),(1.575,.107,.093,.021,3.261,.012,.025)]
 for s in (-1,1):
  for i,(xx,*data) in enumerate(rows):
   u=timber(xx*s,*data)
   if i:
    for j in range(8):
     k=(j+1)%8
     if i==4 and j==6:continue
     if 2<=i<=6:
      tex='iron'
      frames=[(.98,.90),(.9,.82),(.82,.13),(.13,.059),(.059,.006)]
      a,b=frames[i-2]
      start=.0 if j in (0,4) else .112
      stripe(m,[last[j],last[k]],[u[j],u[k]],tex,a,b,start,start+(.136 if j%2==0 else .033))
     else:
      t,v=[(.9,.124),(.124,.012),(.14,.84),(.02,.13),(.13,.86),(.86,.98),(.13,.92),(.99,.9)][j]
      tex='oak' if j!=6 else 'walnut'
      if i==12:t,v=.08,.25
      a,b=(rows[i-1][0]/1.575,xx/1.575)
      if s==-1:a,b=1-a,1-b
      stripe(m,[last[j],u[j]],[last[k],u[k]],tex,t,v,a,b)
   last=u
  m.cap(u,'walnut',axes=(1,2),rect=(.02,.03,.256,.98))
def bell_wax(m):
 # Sweep the lip down into hexagonal drops. Every major fold has a highlight
 # over its tip and a concave gap between it and its neighbour.
 m.part='soft'
 n=24
 foot=loop(n,.645,1.775,offset=.085)
 high=loop(n,.681,1.875,offset=.085)
 lower=[];rim=[];base=[]
 for j in range(n):
  a=tau*(j+(.21 if j%2==0 else -.21))/n+.085
  b=tau*(j+(.13 if j%2==0 else -.13))/n+.085
  R=.677+.008*cos(j*3)
  lower.append((R*sin(a),-R*cos(a),1.776+.008*sin(j*4)))
  rim.append((.697*sin(b),-.697*cos(b),1.834+.018*cos(1.84*j)))
  base.append((.656*sin(a),-.656*cos(a),1.765))
 lengths=[.259,.18,.339,.216,.245,.315,.163,.258,.353,.215,.308,.3694]
 for i,L in enumerate(lengths):
  j=i*2;k=j+1;l=(j+2)%n
  # Nose of a fold, followed by the lifted edge between runs
  for row,other,u,v in [(high,rim,0,.115),(rim,lower,.115,.235)]:
   m.face([row[j],row[k],other[k],other[j]],'drop',[(u,.1),(u,.9),(v,.9),(v,.1)])
  gap=(j+1.5)*tau/24+.085
  def p(r,z):return (r*sin(gap),-r*cos(gap),z)
  mid=p(.687,1.846+.007*sin(i*4))
  lo=p(.661,1.798+.01*cos(i))
  m.face([high[k],high[l],mid],'drop',[(.018,.8),(.018,.18),(.14,.5)])
  for r,s,u,v in [(k,l,.91,.15)]:
   m.face([high[r],rim[r],mid],'drop',[(.018,u),(.15,u),(.14,.51)])
   m.face([high[s],rim[s],mid],'drop',[(.018,v),(.15,v),(.14,.51)])
   m.face([rim[r],mid,lo,lower[r]],'drop',[(.15,u),(.14,.51),(.34,.36),(.235,u)])
   m.face([rim[s],mid,lo,lower[s]],'drop',[(.15,v),(.14,.51),(.34,.36),(.235,v)])
   for q in (r,s):
    m.face([lo,lower[q],base[q],foot[q]],'drop',[(.34,.36),(.235,.91),(.45,.96),(.85,.82)])
   m.face([lo,foot[r],foot[s]],'drop',[(.34,.36),(.85,.82),(.89,.96)])
  prev=[foot[j],foot[k],base[k],lower[k],lower[j],base[j]]
  a=(j+.5)*tau/n+.085
  w=(.035+.0045*cos(i*2))*min(1,.61+L)
  for mult,t,v in [(1.05,.164,.34),(.69,.59,.54),(1.12,.783,.73),(1.09,.891,.85),(.54,1,.989)]:
   row=[]
   for h in range(6):
    o=(h+.5)*tau/6
    r=.665-mult*w*cos(o)+.017*sin(i*2.83)*t
    d=w*mult*sin(o)+.022*sin(i*2.03)*t
    row.append((r*sin(a)+d*cos(a),-r*cos(a)+d*sin(a),lerp(1.77,1.846-L,t)))
   # index zero is the leading inside corner
   row=row[-1:]+row[:-1]
   m.band(row,prev,'drop',v,.235 if prev[0]==foot[j] else last,2,0,1,True)
   last=v;prev=row
  m.cap(row,'drop',rect=(.89,.11,.994,.91))
 m.part='hard'
