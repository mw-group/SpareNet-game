# Palette functions work in display space. Each mark or gradient is painted into the shared atlas once.
S=np.sin;C=np.cos;exp=np.exp;absn=np.abs
def clamp(t):return np.clip(t,0,1)
def smooth(a,b,t):
 t=clamp((t-a)/(b-a));return t*t*(3-2*t)
def g(x,w=1):return exp(-(x/w)**2)
def disc(x,y,r=1,w=.12):return smooth(r+w,r-w,np.hypot(x,y))
def color(s):
 if isinstance(s,str):return A(list(bytes.fromhex(s)),dtype=float)
 return A(s)
def mix(a,b,t):return color(a)+(color(b)-color(a))*clamp(t)[...,None]
def add(a,d,rgb=(1,1,1)):return a+np.asarray(d)[...,None]*color(rgb)
def palette(t,*stops):
 a=color(stops[0][1])
 for (l,_),(r,b) in zip(stops,stops[1:]):a=mix(a,b,smooth(l,r,t))
 return a
def noise(x,y,seed=0):
 # smoothly interpolated pigment flecks
 ix=np.floor(x);iy=np.floor(y);dx=smooth(0,1,x-ix);dy=smooth(0,1,y-iy)
 def h(i,j):return np.mod(S(i*19.112+j*47.438+seed*74.15)*9313.541,1.)*2-1
 return (1-dx)*((1-dy)*h(ix,iy)+dy*h(ix,iy+1))+dx*((1-dy)*h(ix+1,iy)+dy*h(ix+1,iy+1))
def tooth(u,v):return noise(u*51,v*22)*3+noise(u*90,v*65)*2+noise(u*17,v*9)*3
def spots(a,u,v,coords,col):
 for x,y,w,h in coords:a=mix(a,col,disc((u-x)/w,(v-y)/h,1,.22))
 return a
def radial(u,v):return 2*u-1,2*v-1
def scallop(u,v,back,tint):
 x,y=radial(u,v)
 r=np.hypot(x,y);t=np.arctan2(x,1.38-y)
 d=np.hypot(x,1.38-y)
 ridge=t*31.5
 t1=noise(24*t,d*2)
 a=palette(d+.035*t1, (0,'e39161'),(.57,'ffd595'),(.97,'ffa879'),(1.45,'ffdbab'),(1.85,'fff5da'),(2.4,'ffdfa6'))
 if back:a=palette(d,(0,'bd785b'),(.7,'ffd498'),(1.65,'fff5d8'),(2.05,'ffdcb9'),(2.34,'ffc28c'))
 p=C(ridge)
 a=add(a,12*p-45*g(p+1,.275)+20*g(p-.45,.46)*(S(ridge)>.05)+5*S(ridge*2)+4*t1,(.58,1,1.25))
 a=add(a,4*S(84*d+t1)+3*S(135*d)+tooth(t,d*.65)-19*r*r+8*y+9-7*x)
 a=add(a,22*g(r-.87,.049)-50*smooth(.92,1,r))
 if back:a=mix(a,'7e3843',smooth(.847,.97,r)*.96)
 else:a=add(a,-32*g(d-1.006-.04*p,.183)+17*g(d-1.18-.04*p,.041),(.04,1,1.13))
 a=add(a,8*tint,(0,.8,1.6))
 for i in range(-3,4):
  h=1.63+.28*C(i*7+2*tint)
  a=mix(a,'fffcea',.84*disc((ridge-tau*i-.47)/.59,(d-h)/.17))
  a=mix(a,'e08b5b',.9*disc((ridge-tau*i+1)/.74,(d-h+.24)/.042))
 return a
def jewel(u,v,i):
 t=u*tau
 ripple=noise(u*9,v*6,i)
 c=[('147879','36cfaf','92ebcc'),('28549f','42b7dd','83d9f2'),('419f96','8ee6ce','c4f5de')][i]
 a=palette(v,(0,c[0]),(.22,c[1]),(.32,c[0]),(.59,c[1]),(.78,c[2]),(1,c[1]))
 a=add(a,11*C(t*2+v*5)+12*S(t*4+.5)+ripple*4+tooth(u,v)*.6)
 a=mix(a,'ebfff0',(.57+.4*S(5*t))*g(v-.72-.045*S(t*4),.035)+.38*g(v-.18,.035))
 a=mix(a,'ffffff',.8*g(v-.79,.05)*(g(u-.6,.05)+g(u-.36,.022)+g(u-.1,.05)))
 a=mix(a,c[2],smooth(.84,.99,v)*.8)
 for x,y,s in [(.3,.55,.013),(.44,.45,.009),(.73,.61,.013),(.89,.48,.01),(.755,.55,.006)]:
  d=np.hypot((u-x)/s,(v-y)/(s*3))
  a=add(a,38*g(d-1,.35)-21*g(d,.55))
 a=mix(a,c[2],smooth(.75,.915,v)*.84)
 a=mix(a,'ffffea',.87*g(v-.744-.041*S(t*5),.018)*g(u-.2,.085))
 a=spots(a,u,v,[(.483,.727,.024,.031),(.521,.704,.011,.022),(.799,.751,.036,.023),(.861,.728,.012,.018)],'fffff6')
 return add(a,-14*g(v-.675,.056)+5*noise(u*29,v*41))
def message(u,v):
 t=tau*u
 a=palette(v,(0,'3ea780'),(.065,'21826a'),(.1,'a8edd2'),(.136,'257b69'),(.22,'43bf96'),(.52,'6fd6a5'),(.63,'b5f8ce'),(.69,'20775d'),(.76,'61d796'),(.8,'185b59'),(.84,'a0fac5'),(.868,'13795e'))
 a=add(a,18*C(t)-12*C(t*3)+13*S(t*6+.6)+7*S(t*2+11*v)+tooth(u,v))
 # painted curled parchment glimpsed through sea green glass
 x=(u-.5)*2.7+.035*S(v*5); y=(v-.377)*2.5+.085*x
 d=np.maximum(abs(x)/.52,abs(y)/(.46-.34*x*x))
 a=mix(a,'176357',g(d,1.14)*.9)
 paper=palette(x,(-.57,'965e41'),(-.45,'deb46f'),(-.12,'ffe0a2'),(.14,'fff5c8'),(.45,'e8b77a'),(.5,'966244'))
 paper=add(paper,6*S(117*x)*g(x-.412,.067)+5*noise(u*80,v*15)+13*S(y*93)*g(abs(y)-.398,.037))
 paper=mix(paper,'c18753',g(x+.29,.018)*.8)
 paper=mix(paper,'ac562f',smooth(.06,.035,abs(y-.018*S(x*8))))
 paper=add(paper,40*g(y-.017*S(x*8)-.016,.015))
 for ss in (-1,1):
  z=((y-.045)/.16)**2+((x-.062-ss*.133)/.118)**2
  paper=mix(paper,'b04724',g(z-.675,.339))
 a=mix(a,paper*.955,smooth(1.04,.94,d))
 a=mix(a,'fffae3',.88*g(u-.635,.016)*smooth(.15,.22,v)*smooth(.55,.5,v)+.65*g(u-.303,.009)*g(v-.42,.125))
 a=mix(a,'f3ffde',g(v-.608,.022)*(.52+.47*S(t*4))+.56*g(v-.102,.022))
 a=spots(a,u,v,[(.598,.557,.038,.014),(.611,.579,.012,.009),(.34,.55,.015,.014),(.128,.5,.02,.03),(.74,.37,.01,.013)],'fffceb')
 # neck binding and cork
 band=v-.73+.005*S(t*3)
 b=palette(band,(-.04,'7c4231'),(-.022,'d78743'),(.009,'ffd771'),(.035,'92402c'))
 b=add(b,12*C(t*18-161*band)-20*g(band,.004))
 a=mix(a,b,smooth(.042,.036,abs(band)))
 # twined red wax seal stamped with a little compass rose
 R=np.hypot((x-.047),y*1.26)
 wax=palette(R,(0,'ff7040'),(.087,'bd4027'),(.106,'fa7135'),(.122,'832c25'))
 wax=mix(wax,'ffdf88',smooth(.072,.025,(abs(x-.047)**.6+abs(y*1.6)**.6)**(1/.6)))
 a=mix(a,wax,smooth(.134,.109,R))
 a=mix(a,'288061',smooth(.08,.017,v))
 b=palette(v,(.867,'743b24'),(.884,'b26737'),(.94,'e79f54'),(.954,'ffd38a'),(.97,'bb753c'),(1,'efa764'))
 z=noise(32*u,99*v)
 b=add(b,15*S(t)+7*S(t*9)+12*z+tooth(u,4*v)-43*smooth(.52,.72,z))
 return mix(a,mix(b,"f5bc77",smooth(.95,1,v)),smooth(.86,.868,v))
def carapace(u,v):
 t=tau*(u-.5)
 x=abs(t)
 a=palette(v,(0,'8e382d'),(.25,'f99459'),(.425,'ffb371'),(.49,'9e2c21'),(.54,'f04b25'),(.615,'ff7142'),(.72,'e23e21'),(.97,'ff8153'))
 edge=v-.591-.024*C(9*t)
 a=add(a,34*g(edge,.011)-32*g(edge+.06,.014)+20*g(edge-.03,.052)*C(9*t))
 d=v-.52+.085*x*x
 a=mix(a,palette(v,(.05,'cf6441'),(.37,'ffcd8b'),(.53,'ffe9b1'),(.61,'ff9452')),(1-smooth(.04,.138,d))*smooth(.95,.36,x))
 a=add(a,6*noise(u*33,v*10)+tooth(u,v)+3*S(t*12))
 a=mix(a,'f78057',g(x-.44,.1)*g(v-.5,.06))
 mouth=v-.483-.059*(t/.215)**2
 a=mix(a,'fff1ae',g(mouth+.026,.017)*smooth(.246,.18,x))
 a=mix(a,'642026',smooth(.044,.016,abs(mouth))*smooth(.265,.188,x))
 for i,p in enumerate([(.23,.87,.025,.035),(.5,.77,.014,.032),(.36,.827,.017,.037),(.41,.74,.009,.018),(.29,.758,.009,.018),(.08,.68,.014,.018),(.146,.809,.01,.024),(.176,.76,.025,.028),(.27,.66,.015,.018),(.35,.54,.01,.015)]):
  xx,y,w,h=p
  a=mix(a,'ffdc91',disc((abs(u-.5)-(.5-xx))/w,(v-y)/h))
 return mix(a,"ff8053",smooth(.82,.98,v))
def limb(u,v,kind):
 t=u*tau
 a=palette(v,(0,'812323'),(.18,'ea431d'),(.4,'ff7e43'),(.53,'bb2919'),(.59,'fe5025'),(.89,'ff9060'),(1,'ef5831'))
 if kind in ('leg','finger'):
  k=.63 if kind=='leg' else .29
  a=mix(a,palette(v,(0,'ffa557'),(.5,'ffcb7c'),(1,'ffe2a7')),smooth(k-.06,k+.09,v+.036*C(t*3)))
 if kind=='finger':
  a=mix(a,'ff7637',smooth(.31,.03,v)*.84)
 if kind=='stalk':
  a=palette(v,(0,'ed7c48'),(.44,'dc4123'),(.78,'ff7e4b'),(1,'e9512b'))
 if kind=='palm':
  a=palette(v,(0,'93322e'),(.23,'ef4921'),(.37,'ab2820'),(.54,'f94723'),(.9,'ff7c3d'),(1,'ff7c41'))
  a=spots(a,u,v,[(.57,.88,.032,.055),(.71,.79,.045,.062),(.83,.955,.03,.041),(.8,.67,.018,.033)],'ffda8a')
 if kind=='eye':
  # The eye wraps the stalk
  w=(u-.125+.5)%1-.5
  a=palette(v,(0,'b53d2b'),(.26,'ff7339'),(.4,'b12721'),(.62,'ff7339'),(1,'ffb163'))
  d=np.hypot(w/.327,(v-.644)/.401)
  eye=palette(v,(.22,'a0523c'),(.45,'381d34'),(.66,'271830'),(.91,'614057'))
  eye=mix(eye,'fff9e1',disc((w+.047)/.064,(v-.704)/.091,1,.23)+disc((w-.048)/.028,(v-.639)/.033))
  return mix(mix(a,eye,smooth(1.08,.87,d)),"7a3736",smooth(.81,.99,v))
 return add(a,-21*S(t)+15*g(u-.665,.07)*g(v-.74,.19)+tooth(u*.3,v*.5))
def cord(u,v):
 # circumference u starts below; three lays of hemp yarn with fine spun fibres
 t=tau*u
 q=(u*3+v*59+.025*S(v*41))%1
 fiber=S(29*t+v*3640)*2.6+S(11*t+v*1345)*3.5+tooth(u,v*5)
 a=palette(q,(0,'965a2f'),(.1,'cb8941'),(.34,'eab870'),(.6,'ffe294'),(.8,'eac17c'),(.98,'995d37'))
 a=add(a,-29*C(t)+10*S(t)-41*g(u,.14)-31*g(1-u,.14)+fiber+5*S(tau*3*v))
 a=mix(a,'87522f',.34*g(u-.5,.22)*smooth(.85,.5,v)*smooth(.09,.2,v)*g(u-.31,.085))
 w=np.minimum(v,1-v)
 binding=palette(w,(0,'bb7c49'),(.008,'fff0be'),(.012,'6e3527'),(.018,'d25836'),(.03,'a53928'),(.034,'ffcb68'),(.037,'6c3524'))
 return mix(a,add(binding,-24*C(t)+9*S(v*1500)),smooth(.038,.035,w))
def leaf(u,v,j):
 x=(u*2)%1-.5
 x=x+.015*S(20*v+j)
 a=palette(v,(0,'33452b'),(.22,'536728'),(.48,'829131'),(.78,'a3ad40'),(1,'dece61'))
 a=add(a,14*S(v*10+j)+9*S(17*v-j*2)-41*(u<.5)-28*x+7*C(18*x+v*5)+tooth(u,2*v))
 a=add(a,(38*g(x,.044)-18*g(x+.092,.048)+35*g(abs(x)-.48,.024))*smooth(.97,.72,v),(1,1,.65))
 a=add(a,21*g(S(v*26-abs(x)*4),.22)*smooth(.48,.14,abs(x)))
 a=add(a,22*g(x-.045,.037)-13*g(x-.09,.031))
 a=spots(a,u,v,[(.84,.61,.017,.019),(.868,.664,.011,.012),(.66,.731,.013,.013)],'d8d461')
 a=add(a,14*S(u*14+v*9)+7*S(x*87+3*v)+6*noise(u*40,5*v))
 return mix(a,'e3d769',g(x-.127,.04)*g(v-.69,.17)*.72)
def stone(u,v,kind,j):
 t=tau*u
 k=kind*3+j
 nx=noise(S(t)*2+C(t)*2,v*7,k)
 stain=noise(C(t)*4,v*9+S(t)*3,k+4)
 h=v+.046*S(2*t+k)+.018*S(5*t+2*k)+.014*nx
 if kind==2 or kind==3:
  a=palette(v,(0,'51474b'),(.2,'70605b'),(.35,'988574'),(.59,'aa9d8e'),(.71,'c5b6a1'),(.84,'e8d7bd'),(1,'ecdbc6'))
 elif kind==0 and j==2:
  a=palette(v,(0,'665361'),(.23,'87716d'),(.46,'a7978a'),(.65,'b5ac9f'),(.81,'d1c8bb'),(1,'efe2cb'))
 else:
  a=palette(v,(0,'88736a'),(.22,'bba38f'),(.44,'d8c7ad'),(.62,'eadcc7'),(.8,'f9efdc'),(1,'fff1db'))
 # warm chalk face, ledges, varying plane values, bands of mineral
 facet=np.floor(u*9)+.5
 level=10*C(facet*tau/9*4+k)-14*S(facet*tau/9+1)+5*C(t*3+1.1)
 a=add(a,(level+nx*7+stain*6+tooth(u,v))*smooth(.97,.7,v))
 a=add(a,17*g(v-.684,.023)+12*g(v-.28,.024)-11*g(h-.447,.038)+7*g(h-.404,.021))
 veins=h+.055*S(t+k)-.022*stain
 a=mix(a,'fff5da',(.67*g(veins-.54,.025)+.36*g(veins-.493,.009))*(.55+.43*C(t*3)))
 for i in range(7):
  x=.053+.137*i+.021*cos(23*i+j)
  y=.677+.14*sin(35*i+k)
  a=add(a,-55*disc((u-x)/.012,(v-y)/.019)+36*disc((u-x)/.013,(v-y+.023)/.013))
  a=add(a,-23*disc((u-x-.02)/.006,(v-y-.008)/.01))
 if kind==2:
  for x,y in [[(.23,.32),(.81,.65),(.485,.487)],[(.14,.56)],[(.58,.58),(.47,.44)]][j]:
   R=np.hypot((u-x)*2.3,v-y)+.029*nx+.039*stain+.014*noise(u*42,v*29)
   r1=np.hypot(2.3*(u-x-.037),v-y+.044)+.011*nx
   r2=np.hypot(2.3*(u-x+.022),v-y-.046)+.023*nx
   R=np.minimum(R*1.5,np.minimum(r1*2.45,r2*2.95))
   a=mix(a,'7f7752',.84*smooth(.093,.06,R))
   a=mix(a,'bca755',.7*smooth(.061,.043,R))
   a=add(a,20*g(R-.052,.015))
 if kind in (0,2):
  for X,Y in [( .18,.756),(.687,.702)]:
   x=u-X+.015*(j-1)
   y=v-Y
   z=x-.02*smooth(0,.081,y)+.01*smooth(.082,.12,y)-.03*smooth(-.057,-.11,y)
   a=add(a,(-63*g(z,.005)+23*g(z-.008,.005))*g(y,.107))
   a=add(a,-44*g(y+x*1.66+.026,.01)*g(x+.021,.03)*smooth(.006,-.01,x))
 if kind!=3:
  a=add(a,-18*g(v-.84,.23)+(-6*nx+9*noise(u*17,v*11))*smooth(.9,.81,v))
  a=mix(a,['e3d8c5','eee0c7','dbcab2'][kind],smooth(.83,.976,v)*.86)
 if kind==3:
  a=add(a,-34*g(v-.396,.017)+21*g(v-.42,.01))
 return a
def cut(u,v,j):
 x,y=radial(u,v)
 x=x-.13*S(y*3+j);y=y+.1+.05*S(x*8)
 d=np.hypot(x,y)
 a=palette(d,(0,'8f4628'),(.14,'d58840'),(.56,'ffce78'),(.89,'f7ba64'),(.98,'ffd193'),(1.05,'84442c'))
 a=add(a,14*S(d*30)+5*S(52*d)-32*g(S(d*17+.3),.21)+tooth(u,v))
 a=add(a,-68*g(y+.06*S(x*9),.052)*smooth(.27,.75,-x))
 return a
def timber(u,v,j,beam=False):
 t=tau*u
 scale=[.12,-.05,.19][j%3]
 # wood fibres turn to flank tiny knots
 kx=[.52,.481,.55][j] if not beam else .42
 ky=.33+.21*(j%3)
 d=np.hypot((u-kx)/(.042+.005*j),(v-ky)/(.056+.016*j))
 w=u+.009*S(v*13+t*3)+.013*S(t*5+v*8+j)+.004*noise(20*u,v*4,j)
 w=w+.019*g(d,1.45)*np.tanh((u-kx)*90)
 a=palette(u,(0,'ad7449'),(.14,'865535'),(.26,'b57445'),(.33,'d59856'),(.414,'ffcc76'),(.51,'ffe19a'),(.65,'ffdb89'),(.736,'eeb467'),(.81,'ba7647'),(.95,'945634'),(1,'ad7449'))
 if beam:
  a=palette(u,(0,'70402e'),(.18,'986039'),(.45,'c17b47'),(.68,'ab6338'),(.84,'844127'),(1,'70402e'))
  a=add(a,16*C(8*t))
 else:a=add(a,scale*118,(.43,1,1))
 grain=S(w*24*tau)
 a=add(a,12*grain+6*S(w*44*tau)+9*noise(59*u,4*v)+tooth(u,v)-19*g(grain+.88,.2))
 a=mix(a,'83422b',g(d,.57)*.95+g(d-.91,.106)*.8+g(d-1.38,.093)*.4)
 a=add(a,31*g(d-1.13,.14))
 a=add(a,35*g(v-.068,.016)+36*g(v-.926,.017)-36*g(v,.033)-28*g(v-1,.038))
 for x,y in [(.44,.19+.16*j),(.58,.82),(.27,.09),(.84,.65)]:
  f=u-x-.008*S(24*v+j)-.005*S(45*v)
  a=add(a,(-72*g(f,.0068)+27*g(f-.012,.006))*g(v-y,.098))
 if beam:
  b=abs(v-.71)
  twine=palette((v*24)%1,(0,'75422b'),(.4,'ffe391'),(.68,'e7ac59'),(1,'7c432a'))
  a=mix(a,add(twine,-14*S(t)+9*S(u*217-v*176)),smooth(.089,.079,b))
  a=add(a,-31*g(b-.094,.02)-59*g(v,.18))
 return a
def brass(u,v):
 return palette(v,(0,'7e3e21'),(.3,'e69c33'),(.65,'ffe483'),(.9,'ffbf4d'),(1,'895029'))
def lacquer(u,v):
 t=tau*u
 a=palette(u,(0,'794022'),(.23,'b96429'),(.5,'efb755'),(.62,'cd8135'),(.8,'8c4627'),(1,'794022'))
 a=add(a,10*S(12*t+22*v)+6*S(4*t+8*v)+tooth(u,v*5))
 a=mix(a,add(mix('582939','a54526',.5-.5*C(t)),17*S(760*v+t)),smooth(.183,.177,v))
 for y in [.018,.175,.205,.421,.665,.865,.96]:
  b=v-y
  a=mix(a,add(palette(b,(-.012,'6b3522'),(-.008,'ef9a42'),(-.004,'ffe677'),(.001,'932b21'),(.008,'bc4322'),(.011,'59242b')), -27*C(t)),smooth(.015,.012,abs(b)))
 return mix(a,'582231',smooth(.969,.99,v))
def citrus(u,v,j):
 t=tau*u
 a=palette(v,(0,'994122'),(.13,'d9580c'),(.36,'fa7c11'),(.59,'ff9e15'),(.8,'ffbf2e'),(.91,'ffac13'),(.97,'be6012'))
 a=add(a,-14*S(t)+10*S(t*2+v*3)+5*noise(u*15,v*7,j)+tooth(u,v))
 a=add(a,-15*g(C(t*3),.3)*smooth(.67,.98,v))
 for i in range(20):
  dx=u-.5-.46*sin(i*53+j);dy=v-.55-.23*sin(i*19+j)
  a=add(a,-23*disc(dx/.009,dy/.018)+27*disc(dx/.01,(dy+.018)/.012))
 a=spots(a,u,v,[(.612,.71,.041,.048),(.697,.686,.015,.023),(.661,.761,.009,.017)],'fff594')
 return mix(a,'746221',smooth(.885,.96,v))
def orangeleaf(u,v):
 x=u-.75
 a=palette(v,(0,'505016'),(.5,'79911e'),(.96,'bfce39'))
 return add(a,37*g(x,.025)-19*S(tau*u)+tooth(u,v))
def daisy(a,x,y):
 # raised cream enamel petals, drawn twice around the body
 r=np.hypot(x,y);t=np.arctan2(y,x)
 def petal(x,y):
  z=(np.arctan2(y,x)+pi/6)%(pi/3)-pi/6
  R=np.hypot(x,y)
  return np.hypot((R*C(z)-.51)/.421,R*S(z)/.219)
 a=mix(a,'256083',.8*smooth(1.26,.95,petal(x-.018,y+.09)))
 p=petal(x,y)
 a=mix(a,add(mix('fff9dd','ffcc8a',p*.6),15*y+8*g(p-.75,.12)),smooth(1.12,.91,p))
 a=mix(a,palette(r,(0,'ffe980'),(.17,'ffbd21'),(.25,'c66421'),(.32,'e48d20')),smooth(.305,.232,r))
 a=add(a,52*disc((x+.087)/.072,(y-.105)/.053))
 for side in [-1,1]:
  xx=x*side-1.13;yy=y+.31
  for ang,xo,yo in [(.37,.18,0),(1.3,.033,.34),(.77,.34,.33)]:
   X=xx-xo;Y=yy-yo
   d=np.hypot((X*cos(ang)+Y*sin(ang))/.293,(-X*sin(ang)+Y*cos(ang))/.107)
   a=mix(a,mix('467049','b6bf58',.4+2*Y),smooth(1.23,.82,d))
 return a
def enamel(u,v):
 t=tau*u
 a=palette(v,(0,'264a67'),(.148,'4b799b'),(.357,'65aed1'),(.545,'92d3e9'),(.621,'cceff7'),(.735,'4883ab'),(.82,'214866'),(.93,'18253f'))
 a=add(a,9*C(t*4)+6*S(t*6)+8*C(t*9)+tooth(u,v)*.5)
 edge=v-.253-.023*C(t*12)
 a=mix(a,'215579',g(edge+.013,.021))
 a=mix(a,'ffcd56',smooth(.023,.012,abs(edge)))
 a=mix(a,'ffe783',disc(((u*12)%1-.5)/.09,(v-.293)/.014))
 for center in [.2,.7]:
  a=daisy(a,(u-center)*14,(v-.453)*7.3)
 for y,w in [(.11,.039),(.737,.04)]:
  a=mix(a,add(brass(u,.5+(v-y)/w*.5),15*S(t*4)),smooth(w+.007,w-.006,abs(v-y)))
 return mix(a,'172c49',smooth(.775,.86,v))
def nozzle(u,v):
 t=tau*u
 a=palette(v,(0,'346081'),(.32,'66b2d6'),(.562,'99cef1'),(.61,'234165'),(.641,'eb932c'),(.692,'ffcd56'),(.731,'89391a'),(.87,'e59928'),(.91,'99441d'),(1,'ffda72'))
 return add(a,-27*S(t)+13*C(3*t)+21*g(u-.69,.07)+tooth(u,v))
def spray(u,v):
 x,y=radial(u,v)
 d=np.hypot(x,y)
 a=palette(d,(0,'ffda67'),(.68,'f4aa33'),(.79,'b26924'),(.897,'ffe48a'),(1,'ffa129'))
 for i,j in [*circle(8),(0,0)]:
  a=mix(a,'fff299',disc((x-i*.56)/.132,(y-j*.56+.06)/.119))
  a=mix(a,'794124',disc((x-i*.56)/.105,(y-j*.56)/.119))
 return a
def arch(u,v):
 return add(palette(u,(0,'295579'),(.14,'34608b'),(.345,'4888bc'),(.573,'a4d7ed'),(.672,'659cce'),(.87,'4075a1'),(1,'295579')),14*S(21*v)+tooth(u,v)-42*g(np.minimum(v,1-v),.08))
def soil(u,v,j):
 t=tau*u
 nx=noise(C(t)*7,S(t)*6+v*16,j)
 n=tooth(u,v)+7*nx+5*noise(u*42,v*35)+5*noise(u*16,v*14)
 h=v+.02*C(t*6)+.015*nx
 if j:
  a=palette(h,(0,'524239'),(.18,'695442'),(.33,'82623b'),(.409,'6a5033'),(.55,'846334'),(.693,'ab8244'),(.84,'bb9753'),(1,'dfb464'))
 else:
  a=palette(h,(0,'544444'),(.185,'5c5345'),(.32,'79715b'),(.43,'605239'),(.57,'817759'),(.7,'938861'),(.86,'a69b6e'),(1,'cec082'))
 a=add(a,n-12*S(t)+9*C(6*t+3*v)+7*S(t*9-v*13))
 # shadow the stones into the soil and model ridges of displaced earth
 a=add(a,-37*g(v-.391,.057)*(.77+.23*C(16*t))*(.7+.3*S(4*t)))
 a=add(a,-17*g(h-.62,.023)+16*g(h-.66,.031)+11*g(h-.801,.029))
 for i in range(18):
  xx=.048+.906*((i*.619+.14*j)%1);yy=.54+.34*((i*.321+.04)%1)
  dx=(u-xx)*2.45;dy=v-yy
  w=.024+.019*sin(32*i)
  d=np.hypot(dx,dy+.26*dx)
  a=add(a,-23*disc(dx/(w+.007),(dy+.013)/(w*.69+.009),1,.24)+34*disc(dx/w,dy/(w*.68),1,.37))
  a=add(a,13*disc((dx-.005)/w,(dy-.009)/(w*.52),1,.25))
  a=add(a,-27*disc((dx+.037)/.012,(dy+.021)/.01)+23*disc((dx+.041)/.012,(dy+.013)/.01))
 # angular drying fissures with a lighter lip
 for i in range(6):
  x=.086+i*.156
  y=.64+.115*sin(i*26+j)
  for x1,y1,x2,y2 in [(0,.07,-.009,0),(-.009,0,.012,-.05),(.012,-.05,.006,-.102),(-.009,0,-.033,-.012),(-.033,-.012,-.051,.012)]:
   q=smooth(y1,y2,v-y)
   dist=u-x-x1-q*(x2-x1)
   strength=clamp(1-abs(v-y)/.12)*smooth(-.008,.002,v-y-min(y1,y2))*smooth(.008,-.002,v-y-max(y1,y2))
   a=add(a,(-50*g(dist,.0042)+24*g(dist-.006,.004))*strength)
 return mix(a,'d2b66d' if j else 'afa16d',smooth(.899,.986,v))
def border(u,v,j):
 a=palette(v,(0,'776251'),(.24,'c0a57a'),(.35,'deca9d'),(.67,'fff4d9'),(.91,'fffee9'),(1,'f3e9d6'))
 return add(a,(12*C(tau*u+j)+10*C(tau*u*3)+tooth(u,v))*smooth(.97,.56,v))
def iris(u,v):
 x,y=radial(u,v)
 d=np.hypot(x,y)
 a=palette(y,(-1,'81403a'),(-.5,'633340'),(-.2,'321f36'),(.39,'221b30'),(.84,'513047'))
 a=mix(a,'302031',smooth(.51,.694,d))
 a=mix(a,'ed6038',smooth(.695,.894,d))
 a=add(a,39*g(y+.41,.144)*g(x,.37))
 a=mix(a,'fff8d5',disc((x+.218)/.207,(y-.312)/.202)+disc((x-.141)/.091,(y-.127)/.089))
 return a
