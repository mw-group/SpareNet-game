from forms import *
def bell(m):
 # Loft the horseshoe frame from one foot to the other through the curve.
 left=[(-.766,-.1,.162,.146,0),(-.766,.135,.17,.148,0),(-.763,.205,.139,.141,.015),
       (-.762,.255,.142,.144,.018),(-.743,.411,.103,.115,.05),(-.72,1.37,.087,.105,-.02),
       (-.734,1.546,.126,.131,0),(-.738,1.602,.133,.134,.04),(-.735,1.75,.167,.141,.64),
       (-.59,1.851,.116,.14,1.32)]
 path=left+[(0,1.903,.115,.146,pi/2)]+[(-x,z,r,d,pi-t) for x,z,r,d,t in reversed(left)]
 rings=[[(x+a*cos(t),b,z-a*sin(t)) for a,b in corners(r,d,.033)] for x,z,r,d,t in path]
 for k,(a,b) in enumerate(zip(rings,rings[1:])):
  j=min(k,19-k)
  for i in range(8):
   v,w=(.0,1) if k<10 else (1,0)
   if j==0:tex=('blue',.99,.52) if i%2==0 else dark
   elif j in [1,5,7,8]:tex=('beam',.2,.74)
   elif j in [2,6]:tex=gold
   elif j==3 and i in (0,4):tex=('fleur',.95,.01)
   elif j in [4,9] and i%2==0:
    e,f={0:(.045,.68),2:(.46,.93),4:(.165,.9),6:(.41,.93)}[i]
    tex=('beam',v,w,1,e,f,True)
    if j==9 and i in [0,4]:tex=('beam',v,w,1,.72,.045,True)
   else:tex=('beam',v,w,1,.075,.22,True) if i in (1,7) else ('beam',v,w,1,.51,.95,True)
   t,y,z,r,u,h,sw=opts(tex)
   m.quad(section(a,b,i),t,y,z,u,h,sw)
def bell_cup(m):
 # Turned shell including the rolled lower lip, flared mouth and shaded interior.
 p=[(-.04,.085),(-.124,.105),(-.159,.233),(-.233,.305),(-.577,.362),(-.719,.411),(-.879,.549),(-.929,.56),(-.988,.53),(-.97,.475),(-.32,.233)]
 st=[brim,light,('bell',.025,.138,4),('bell',.138,.679,4),('bell',.679,.828,4),('bell',.828,.991,4),light,brim,('bronze',.75,.96),('shadow',.98,.035)]
 m.strips([circle(16,z,r) for z,r in p],st,gold,black,rev=True)
 m.lathe(6,[(-1.12,.055),(-1.089,.105),(-1.02,.125),(-.937,.095),(-.899,.041),(-.32,.032)],[dark,gold,light,brim,('iron',.47,.9)],dark,None)
def well(m):
 n=16
 p=[(-1,1.08),(-.042,1.084),(.681,1.04),(.73,1.091),(.848,1.115),(.945,1.057),(.947,.835),(.891,.783),(.713,.793),(.30,.783)]
 rings=[]
 for j,(z,r) in enumerate(p):
  ring=[]
  for i in range(n):
   t=tau*i/n;u=.014*sin(5*t+.5)+.011*sin(3*t+.13)
   r1=r+u
   ring.append((-cos(t)*r1,-sin(t)*r1,z+u*(.69 if j in [2,3,4,7,8] else .21)))
  rings.append(ring)
 for j,(a,b) in enumerate(zip(rings,rings[1:])):
  for i in range(n):
   # warm sunward coping facets and a continuous darker return
   sector=(i+2)%16
   l=(sector%4)/4;r=l+.25
   if sector//4%2:l,r=1-l,1-r
   # Move the ends of the rock strip into the stone, not the mortar
   l=.051+.89*l;r=.051+.89*r
   if j in [0,1,8]:
    name='stone'
    v,w=[(1,.01),(.999,0),(.18,1)][[0,1,8].index(j)]
   else:
    name='rock';l,r=(.02,.98) if i%3 else (.97,.04)
    v,w=[(1,.91),(.91,.58),(.58,.28),(.28,.045),(.33,.6),(.6,1)][j-2]
   m.quad(section(a,b,i),name,v,w,l,r)
 for i in range(n):
  m.face([(0,0,.3),rings[-1][i],rings[-1][(i+1)%n]],'shadow',[(.76,.02),((i%4)/4,.96),((i%4+1)/4,.96)])
 # tapered oak uprights, separate from the windlass
 for side in [-1,1]:
  rs=[boxring(z,r,d,.036,lambda a,b,c:(side*x+a,b,c)) for z,x,r,d in [(.946,.939,.11,.122),(1.13,.944,.117,.122),(1.19,.944,.095,.103),(2.18,.924,.095,.102),(2.55,.936,.13,.117)]]
  for k,(a,b) in enumerate(zip(rs,rs[1:])):
   for i in range(8):
    if k==1:t=gold
    elif k==0 and i%2==0:t='fleur'
    else:t=('beam',1,0,1,.04 if i%2 else .11,.23 if i%2 else .86,True)
    ma,v,w,_,u,h,sw=opts(t)
    m.quad(section(a,b,i),ma,v,w,u,h,sw)
 # roof, each section describes both slopes, return and shaded eaves
 outline=[(-1.005,2.29),(-1.012,2.374),(-.193,3.081),(-.116,3.183),(0,3.241),(.116,3.183),(.193,3.081),(1.012,2.374),(1.005,2.29),(.906,2.264),(0,2.974),(-.906,2.264)]
 # This clockwise contour looks down +X.
 rs=[]
 for x,z in [(-1.34,.025),(-1.275,.038),(-1.186,0),(0,-.034),(1.186,0),(1.275,.038),(1.34,.025)]:
  rs.append([(x,y*(.966 if abs(x)>1.32 else 1),h+z) for y,h in outline])
 for j,(a,b) in enumerate(zip(rs,rs[1:])):
  for i in range(len(a)):
   pts=section(a,b,i)
   if i in (1,6) and j in [2,3]:
    m.quad(pts,'roof',0 if j==2 else 1,1 if j==2 else 0,*((1,0) if i==1 else (0,1)),True,True)
   elif i in (1,6,9,10):
    m.quad(pts,'beam',.11 if j in [0,5] else .29,.64 if j in [1,4] else .83,0,1,False,True)
   elif i in [2,3,4,5]:
    m.quad(pts,'oak',1 if j<3 else .01,.01 if j<3 else 1,.01,.225,True,True)
   else:m.quad(pts,'beam',1,0,.38,.79,True,True)
 m.disk(rs[0],'beam',False,(1,2));m.disk(rs[-1],'beam',True,(1,2))
 # end cheeks to support the roof
 for x in [-.94,.94]:
  def tr(q,y,z):return (q+x,y,z)
  a,b=[[(x+t,y,z) for y,z in [(-.54,2.528),(.54,2.528),(0,2.928)]] for t in [-.075,.075]]
  m.strips([a,b],[('beam',1,0,3)],'blue','blue',(1,2))
 # windlass
 shaft=[(-1.112,.062),(-1.067,.094),(-.845,.087),(-.16,.073),(-.145,.113),(.145,.113),(.16,.073),(.845,.087),(1.067,.094),(1.112,.062)]
 sweep(m,[(x,0,2) for x,r in shaft],[r for x,r in shaft],6,[gold,('iron',.8,.2),timber(),dark,('rope',0,1,3,0,1,False),dark,timber(),('iron',.8,.2),gold],gold,gold)
 # wooden stave pail, bail and rope
 sweep(m,[(0,-.105,1.95),(0,-.105,1.598)],.026,6,('rope',0,1,2,0,1,True),axis=(1,0,0))
 sweep(m,[(-.184,-.105,1.364),(-.153,-.105,1.51),(0,-.105,1.604),(.153,-.105,1.51),(.184,-.105,1.364)],.022,4,('iron',.7,.27,1))
 p=[(1.04,.148),(1.097,.156),(1.322,.187),(1.391,.197),(1.397,.166),(1.101,.126)]
 m.lathe(10,p,[('iron',.8,.1),('oak',.96,.04,2,.04,.75,True),('iron',.83,.045),gold,('beam',.59,.94)],'beam',black,transform=lambda x,y,z:(x,y-.105,z))
