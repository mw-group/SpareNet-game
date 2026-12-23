def wheel():
 # hub, cast spokes and cable groove share their entire boundary
 def r(rad,z,a=6):
  return [(rad*cos(radians(k*60+v)),rad*sin(radians(k*60+v)),z) for k in range(6) for v in [-a,a,30]]
 p=[r(rad,h) for rad,h in [(1.305,-.08),(1.60,-.116),(1.62,-.065),(1.517,0),(1.62,.065),(1.60,.116),(1.305,.08)]]
 for j,t in enumerate(['red','bone','metal','iron','bone','red']):
  band(p[j],p[j+1],lambda k:'cream' if j in (0,5) and k%3==0 else t)
 hub=[r(.335,-.20,19),r(.36,-.08,19),r(.36,.08,19),r(.274,.32,19)]
 for j in range(18):
  k=(j+1)%18
  if j%3:
   face([p[-1][j],p[-1][k],p[0][k],p[0][j]],'ruby')
   face([hub[1][j],hub[1][k],hub[2][k],hub[2][j]],'cream')
  else:
   for b,rev in [(0,True),(-1,False)]:
    c=hub[1 if b==0 else 2]
    face([c[j],p[b][j],p[b][k],c[k]],'red',rev=rev)
   for i,rev in [(j,False),(k,True)]:
    face([hub[1][i],p[0][i],p[-1][i],hub[2][i]],'metal',rev=rev)
 band(hub[0],hub[1],'metal')
 band(hub[2],hub[3],lambda j:'brass' if j%3==0 else 'ruby')
 cap(hub[0],'iron',True);cap(hub[-1],'iron')
def sock():
 # Catenary centreline and rotated cross sections, hollow down to the rolled seam
 N=8
 def hoop(x,z,r,a=0):
  return [(x+sin(a)*r*cos(tau*j/N),r*sin(tau*j/N),z+cos(a)*r*cos(tau*j/N)) for j in range(N)]
 p=[hoop(-.03,0,.274),hoop(-.03,0,.330),hoop(.066,0,.32),hoop(.47,-.005,.27,.135),hoop(.862,-.083,.227,.32),hoop(1.283,-.27,.19,.54),hoop(1.64,-.482,.144,.6),hoop(1.64,-.482,.089,.6),hoop(.807,-.091,.17,.31)]
 for j,t in enumerate(['brass','metal','cloth','cloth','cloth','cloth','bone','cloth','cloth']):
  def uv(i):
   if j>=7:return (.76,.24,.98,.69) if j==7 else (.01,.18,.22,.74)
   if t=='cloth':return [((j-2)/4,i/N),((j-2)/4,(i+1)/N),((j-1)/4,(i+1)/N),((j-1)/4,i/N)]
   return (0,0,1,1)
  band(p[j],p[(j+1)%len(p)],t,uv,True)
def cabin():
 # Extrude the open carriage from a continuous cut across the floor, benches and flared sides
 profile=[(0,-3.63),(.715,-3.63),(.816,-3.588),(.892,-3.472),(.917,-3.35),(.935,-2.767),(.948,-2.683),(.94,-2.555),(.898,-2.503),(.768,-2.503),(.755,-2.578),(.772,-3.015),(.476,-3.0),(.418,-3.048),(.42,-3.118),(.754,-3.137),(.749,-3.408),(.655,-3.47),(0,-3.47)]
 trim=['metal','metal','ruby','bone','car','ruby','cream','bone','wood','carve','wood','edge','carve','wood','dark','ruby','wood','log']
 sockets=[]
 for s in [-1,1]:
  def cross(y,inset=0):
   return [(s*(x-min(inset,x*.18)),y,z) for x,z in profile]
  def tint(i):return 'red' if trim[i]=='car' else trim[i]
  for j,(a,b) in enumerate(zip([cross(-1.193,.072),cross(-1.117),cross(1.117)],[cross(-1.117),cross(1.117),cross(1.193,.072)])):
   for l,t in enumerate(trim):
    if l==8 and j==1:
     face([cross(-.813)[8],cross(.813)[8],cross(.813)[9],cross(-.813)[9]],'edge',rev=s<0)
     continue
    tx=t if j==1 else tint(l)
    face([a[l],b[l],b[l+1],a[l+1]],tx,(0,0,1,1) if j==1 or tx=='metal' else (.2,0,.32,1),s<0)
  for sign in [-1,1]:
   q=cross(1.193*sign,.072)
   # paint the reveal on the open ends
   poly(q,'ruby',boxproj(q,(0,2)),s*sign>0)
  # swept corner window frames, interior curved braces
  for sign in [-1,1]:
   shape=[(.813,-2.503),(.967,-2.392),(1.004,-2.235),(1.004,-1.844),(.942,-1.67),(.80,-1.556),(.564,-1.481),(1.117,-1.481),(1.117,-2.503)]
   a=[(s*.768,sign*y,z) for y,z in shape]
   b=[(s*.898,sign*y,z) for y,z in shape]
   sockets.append(rect(.065,.2765,-1.481,0,s*.833,sign*.8405))
   cap(a,'carve',s*sign<0,(1,2));cap(b,'cream',s*sign>0,(1,2))
   for j in range(8):
    if j==6:continue
    face([a[j],a[j+1],b[j+1],b[j]],'ruby' if j==7 else 'brass',rev=s*sign>0)
 # barrel rim to snow, flat standing roof
 levels=[rect(w,d,z,c) for w,d,z,c in [(.913,1.202,-1.481,.075),(.95,1.25,-1.438,.198),(.955,1.248,-1.331,.195),(.914,1.206,-1.312,.17),(.892,1.19,-1.261,.19),(.84,1.115,-1.25,.194)]]
 loft(levels,['wood','red','brass',('lip',(0,.18,.95,.77)),('lip',(0,.77,.9,1))])
 poly(levels[0],'log',boxproj(levels[0]),True,[p[::-1] for p in sockets])
 # right-handed grip. Both forks are integral with the snow deck.
 holes=[]
 for s in [-1,1]:
  def fork(z,x,y,w,h):return rect(w,h,z,.034,x,s*y)
  f=fork(-1.25,.726,.126,.109,.101)
  holes.append(f[::-1])
  bars=[f,fork(-1.056,.757,.163,.104,.099),fork(-1.013,.760,.172,.089,.083),fork(-.226,.888,.32,.071,.088),fork(-.121,.91,.35,.051,.113),fork(.093,.91,.35,.051,.113),fork(.136,.911,.35,.046,.074)]
  loft(bars,['ruby','brass','metal','iron',lambda j:None if j==6 else 'metal','brass'],'metal')
  hinge=[(.859,.35*s+.057*cos(j*tau/7),.057*sin(j*tau/7)) for j in range(7)]
  q=[bars[4][6],bars[4][7],bars[5][7],bars[5][6]]
  poly(q,'metal',boxproj(q,(1,2)),False,[hinge])
  band([(.795,y,z) for x,y,z in hinge],hinge,'brass')
  roller(.75,s*.35,0,.17,.09,10)
 poly(levels[-1],'snow',boxproj(levels[-1]),holes=holes)
def roller(x,y,z,r,w,n):
 p=[]
 for f,k in [(-.5,.75),(-.4,1),(.4,1),(.5,.75)]:
  if n==6 and x*f<0 and abs(f)==.5:continue
  p.append([(x+f*w,y+k*r*cos(j*tau/n),z+k*r*sin(j*tau/n)) for j in range(n)])
 for j,t in enumerate((['metal','brass'] if x>0 else ['brass','metal']) if n==6 else ['brass','metal','brass']):band(p[j],p[j+1],t)
 for k in (0,len(p)-1):
  if n==10 and k>0:
   hole=[(.795,y+.057*cos(j*tau/7),.057*sin(j*tau/7)) for j in range(7)]
   poly(p[k],'iron',boxproj(p[k],(1,2)),False,[hole[::-1]])
   continue
  face(p[k],'iron',[(.5+.5*cos(j*tau/n),.5+.5*sin(j*tau/n)) for j in range(n)],k==0)
def mast():
 feet=[];upper=[];join=[]
 for i in range(4):
  x,y=loc(i,1,1,0)[:2]
  def leg(r,w,z,c):return rect(w,w,z,c,x*r,y*r)
  p=[leg(r,w,z,c) for r,w,z,c in [(1.22,.35,-.81,.085),(1.22,.35,.26,.075),(1.22,.305,.347,.08),(1.218,.213,.35,.047),(1.201,.195,.575,.049),(1.01,.155,3.062,.041),(.81,.147,5.91,.042)]]
  loft(p,[('stack',(0,.01,.79,.71)),('lip',(0,.26,.66,.86)),'snow','iron',('wood',[(0,0),(0,1),(1,1),(1,0)]),('carve',[(0,0),(0,1),(1,1),(1,0)])])
  feet.append(p[-1][::-1])
  p=ring(x*.768,y*.768,.194,6,6.20,pi/6)
  q=ring(x*.546,y*.128,.139,6,9.12,pi/6,.775)
  upper.append(p[::-1]);join.append(q[::-1])
  band(p,q,lambda j:'wood' if j>2 else 'carve',[(0,0),(0,1),(1,1),(1,0)])
  # Saw the ends of the ties flush with the inner plane of each leg
  def tie(ua,va,za,ub,vb,zb,r,t):
   half=r*sqrt(1+((zb-za)/(ub-ua))**2)
   def rib(u,v,z):
    return [loc(i,u,v+r*cos(tau*k/5),z+half*sin(tau*k/5)) for k in range(5)]
   a=rib(ua,va,za);b=rib(ub,vb,zb)
   band(a,b,t,[(0,0),(0,1),(1,1),(1,0)],rev=ub>ua)
  tie(-.85,1.01,3.08,.85,1.01,3.08,.102,'dark')
  s=(-1)**i
  tie(-s*.99,1.189,.737,s*.855,1.02,2.90,.104,'carve')
  tie(s*.848,.992,3.26,-s*.678,.822,5.666,.101,'wood')
  if i%2==0:
   tie(-s*.607,.724,6.47,s*.448,.18,8.819,.095,'carve')
  # through-tenon posts and a mitred railing
  beam(loc(i,1.324,1.324,6.20),loc(i,1.324,1.324,7.018),.148,.148,'ruby',6,None)
  def miter(s):
   return [loc(i,s*(1.324+.087*cos(j*tau/6)),1.324+.087*cos(j*tau/6),7.094+.089*sin(j*tau/6)) for j in range(6)]
  band(miter(-1),miter(1),'edge',[(0,0),(0,1),(1,1),(1,0)],rev=True)
 deck=[rect(1.5,1.5,5.91,.13),rect(1.493,1.5,6.079,.16),rect(1.475,1.458,6.15,.19),rect(1.425,1.425,6.20,.156)]
 loft(deck,['wood',('lip',(0,.13,1,.55)),('lip',(0,.55,1,1))])
 poly(deck[0],'log',boxproj(deck[0]),True,feet)
 poly(deck[-1],'snow',boxproj(deck[-1]),False,upper)
 # one cast crosshead. The lower polygon has four sockets
 def head(x):
  return [(x,y,z) for y,z in [(-.266,9.12),(.266,9.12),(.30,9.178),(.30,9.41),(.231,9.47),(-.231,9.47),(-.30,9.41),(-.30,9.178)]]
 for a,b in [(head(-3.),head(0)),(head(0),head(3.))]:
  band(a,b,lambda j:None if j==0 else ('red' if j in [2,6] else 'metal'))
 bot=[(-3.,-.266,9.12),(3.,-.266,9.12),(3.,.266,9.12),(-3.,.266,9.12)]
 poly(bot,'dark',boxproj(bot),True,join)
 cap(head(-3.),'iron',True,(1,2));cap(head(3.),'iron',False,(1,2))
 for s in [-1,1]:
  beam((s*.617,-.386,7.946),(s*2.22,0,9.12),.264,.235,'carve',6,None)
  for v in [-.4,.4]:roller(2.7*s,v,9.42,.20,.18,6)
 p=rect(1.80,.229,9.47,.115)
 loft([p,rect(1.77,.285,9.548,.157),rect(1.656,.165,9.62,.098)],[('lip',(0,.06,1,.51)),('lip',(0,.51,1,1))],'snow')
if not args or 'bullwheel' in args:new();wheel();build('bullwheel',420)
if not args or 'sock' in args:new();sock();build('sock',150)
if not args or 'cabin' in args:new();cabin();build('cabin',1000)
if not args or 'mast' in args:new();mast();build('mast',1100)
