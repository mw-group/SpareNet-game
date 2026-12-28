from studio import *
def barrel():
 p=Part()
 # A single turned stave surface with inset heads and rolled hoop profiles.
 ts=[0,.038,.046,.058,.095,.105,.115,.22,.31,.32,.33,.37,.38,.395,.5,.58,.596,.61,.64,.655,.67,.78,.875,.885,.9,.928,.94,.95,1]
 n=20
 def ring(t,delta=0,dz=0):
  a=[]
  for j in range(n):
   th=tau*j/n-pi
   a.append(((.447+.10*sin(t*pi)+delta)*cos(th),(.448+.105*sin(t*pi)+delta)*sin(th),1.05*(1-t)+dz+.008*sin(4*th+1.1)*abs(1-t*2)**4))
  return a
 loops=[]
 for t in ts:
  bulge=max([.019*max(0,min(1,(w-abs(t-c))/.014)) for c,w in [(.075,.038),(.35,.043),(.625,.045),(.913,.04)]])
  loops.append(ring(t,bulge))
 for i in range(len(ts)-1):p.connect(loops[i+1],loops[i],'cask',ts[i+1],ts[i],2)
 prev=loops[0]
 for d,dz,k,a,b in [(-.019,.012,'oak',.29,0),(-.049,.009,'oak',.17,.42),(-.057,-.03,'walnut',.58,.93)]:
  r=ring(0,d,dz);p.connect(prev,r,k,a,b,2);prev=r
 p.face(prev,'lid')
 p.face(loops[-1],'smoke',inv=True)
 return {'hard':p}
def square(j,t,r,z):
 x,y=[(t,-r),(r,t),(-t,r),(-r,-t)][j%4]
 return x,y,z
def crate():
 p=Part()
 # Deep frame, with joined mitres at the edges, inset field and splayed feet.
 U=[0,.018,.072,.083,.092,.18,.52,.817,.903,.916,.928,.982,1]
 Z=[0,.021,.09,.104,.126,.306,.502,.704,.873,.892,.915,.979,1]
 for side in range(4):
  def vertex(u,v):
   d=min(u,1-u);e=min(v,1-v)
   x=(u-.5)*1.353
   r=.695+.018*max(0,1-d/.085)-.017*(e<.01)
   r-=.051*np.clip((d-.074)/.018,0,1)*np.clip((e-.09)/.035,0,1)
   r-=.012*(u in [.083,.916])
   r-=.013*sin(pi*u)**2*sin(pi*v)**2
   z=(1-v)*1.1+.016*sin(pi*u)**2*(2*v-1)
   return square(side,x,r,z)
  for i,(a,b) in enumerate(zip(U,U[1:])):
   for c,d in zip(Z,Z[1:]):
    uv=span(a,b,d,c)
    if side%2:uv=[(1-u,v) for u,v in uv]
    if side in [1,2] and min(t[0] for t in uv)>.48 and max(t[0] for t in uv)<.94 and c<.306:
     uv=[(.58+(u-.48)*.37,v) for u,v in uv]
    p.face([vertex(u,v) for u,v in span(a,b,d,c)],'crate',uv)
  for c,d in zip(Z,Z[1:]):
   p.face([vertex(1,d),square(side+1,-.6765,.713-.017*(min(d,1-d)<.01),1.1*(1-d)),square(side+1,-.6765,.713-.017*(min(c,1-c)<.01),1.1*(1-c)),vertex(1,c)],'walnut',[(d,.8),(d,.2),(c,.2),(c,.8)])
  for j in (0,1):
   edge=[vertex(u,j) for u in U]
   end=square(side+1,-.6765,.696,(1-j)*1.1)
   inset=[square(side,(u-.5)*1.14,.57,(1-j)*1.064+.018) for u in U]
   for i,(a,b) in enumerate(zip(U,U[1:])):
    p.face([edge[i],edge[i+1],inset[i+1],inset[i]],'oak' if j==0 else 'smoke',span(a,b,1,0),j==1)
   p.face([edge[-1],end,inset[-1]],'walnut',[(0,.5),(.05,1),(.13,.1)],j==1)
 for z,k in [(1.082,'lid'),(.018,'smoke')]:
  loop=[square(j,(u-.5)*1.14,.57,z) for j in range(4) for u in U[:-1]]
  for i in range(len(loop)):
   f=[loop[i-1],loop[i],(0,0,z)]
   p.face(f,k,[(.5+x/1.14,.5-y/1.14) for x,y,z in f],z<.5)
 return {'hard':p}
def well():
 p=Part()
 # Each course narrows at the mortar; adjacent courses share their bonding edge.
 def line(j,r,z,corner=.055):
  return [square(j,-r+corner,r,z),square(j,r-corner,r,z)]
 def pt(j,t,r,z):
  c=.067
  return square(j,(r-c)*(t*2-1),r,z)
 for j in range(4):
  last=None
  for l,(v0,v1,div) in enumerate([(1,.637,[.264,.505,.749]),(.637,.323,[.15,.61]),(.323,0,[.262,.51,.743])]):
   U=[0,.024]+[x+dt for x in div for dt in (-.025,0,.024)]+[.977,1]
   for o,b in [(0,-.045),(.093,.002),(.38,.009),(.88,0),(1,-.045)]:
    v=v0+(v1-v0)*o
    z=.01+.937*(1-v)
    row=[]
    for t in U:
     r=.99+b
     zz=z
     if o not in (0,1):
      zz+=.006*sin((j+1)*2+t*11+l+o*.9)*sin(pi*t)
      if t in div:r-=.047
      r+=.014*sin(30*t+j*2+l)*sin(pi*t)
     row.append(pt(j,t,r,zz))
    if o==0 and last!=None:
     # zip two differently spaced masonry courses together without T joints
     row=last;Utop=prevU
    else:Utop=U
    if o:
     ii=kk=0
     while ii<len(prevU)-1 or kk<len(U)-1:
      a=prevU[ii+1] if ii+1<len(prevU) else 2
      c=U[kk+1] if kk+1<len(U) else 2
      face=[last[ii]];uv=[(prevU[ii],prevV)]
      if a<=c:ii+=1;face.append(last[ii]);uv.append((a,prevV))
      if c<=a:
       face.append(row[kk+1]);uv.append((c,v))
      face.append(row[kk]);uv.append((U[kk],v))
      if c<=a:kk+=1
      p.face(face,'wall',[(1-a if j%2 else a,b) for a,b in uv])
     p.face([last[-1],pt(j+1,0,prevr,prevz),pt(j+1,0,.99+b,z),row[-1]],'wall',span(.953,.982,prevV,v))
    last=row;prevU=Utop;prevV=v;prevr=.99+b;prevz=z
    if v==1:base=row
  # overhanging coping and throat
  path=[(.945,.947),(1.012,.951),(1.034,.98),(1.031,1.043),(1,1.078),(.72,1.078),(.688,1.047),(.69,.962),(.726,.944),(.726,.797)]
  for i,((r,z),(s,w)) in enumerate(zip(path,path[1:])):
   key=['wall','cope','cope','cope','ledge','cope','wall','wall','wall'][i]
   if j in [0,3] and i in [1,2,3]:key='spill'
   if i==4 and j in [1,2]:key='cope'
   U=prevU if i==0 else [0,1]
   f=[pt(j,u,r,z) for u in U]+[pt(j,1,s,w),pt(j,0,s,w)]
   vv=[(0,.07),(.99,.88),(.88,.12),(.12,0),(0,1),(.01,.24),(.08,.275),(.29,.32),(.32,.6)][i]
   if key=='spill':vv=[(1,.89),(.89,.292),(.292,0)][i-1]
   if i==0:
    for a,b in zip(prevU,prevU[1:]):
     p.face([pt(j,a,r,z),pt(j,b,r,z),pt(j,0,s,w)],key,[(a,.01),(b,.01),(0,.07)])
    p.face([pt(j,1,r,z),pt(j,1,s,w),pt(j,0,s,w)],key,[(1,.01),(1,.07),(0,.07)])
   else:p.face(f,key,span(0,1,*vv))
   p.face([pt(j,1,r,z),pt(j+1,0,r,z),pt(j+1,0,s,w),pt(j,1,s,w)],'cope' if key in ['spill','ledge'] else key,span(.02,.09,*vv))
  for a,b in zip(base,base[1:]+[pt(j+1,0,.945,.01)]):
   p.face([b,a,(0,0,.01)],'wall',[(.1,.82),(.2,.82),(.15,1)])
 p.face(rect(.726,.726,.797,.067),'water')
 return {'hard':p}
def cart():
 p=Part();s=Part()
 # Flared coach tub. The lower ledge, sides and return to the bed form a single skin.
 def tub(x,y,z,bend=0):
  a=[]
  for j in range(4):
   w,r=(x,y) if j%2==0 else (y,x)
   for t in [-1,-.86,-.62,-.3,0,.3,.62,.86,1]:
    a.append(square(j,(w-.043)*t,r-bend*.44*(1-t*t),z-bend*(1-t*t)+.005*sin(5*t+j)*bend*15))
  return a
 prev=None
 for x,y,z,bend,k,vt in [
  (.557,.827,.57,0,'smoke',1),(.603,.86,.60,0,'oak',.9),(.62,.866,.643,0,'walnut',.06),
  (.606,.858,.66,0,'oak',.01),(.627,.873,.86,.009,'wagon',.51),
  (.656,.904,1.066,.05,'wagon',.13),(.68,.925,1.103,.046,'wagon',.024),
  (.654,.901,1.115,.045,'oak',.14),(.604,.851,1.103,.046,'oak',.52),
  (.59,.833,1.076,.044,'walnut',.12),(.544,.789,.86,.014,'walnut',.96),
  (.533,.777,.677,0,'smoke',.8)]:
  row=tub(x,y,z,bend)
  if prev is None:p.face(row,'smoke',inv=True)
  else:
   for i in range(len(row)):
    j=i%9;u=[0,.075,.19,.35,.5,.65,.81,.925,1]
    if k=='wagon' and j!=8:
     vs=span(u[j],u[j+1],pv if pk==k else 1,vt)
     if i//9 in [1,3]:
      # Place the guildmark on the exposed section ahead of the wheel.
      alt=[0,.075,.356,.66,.747,.813,.87,.925,1]
      if i//9==3:alt=alt[::-1]
      vs=span(alt[j],alt[j+1],pv if pk==k else 1,vt)
     if i//9==2:vs=[(1-a,b) for a,b in vs]
     p.face(bridge(prev,row,i),k,vs)
    else:
     p.face(bridge(prev,row,i),k if j!=8 else 'iron',span(u[j] if j!=8 else .04,u[j+1] if j!=8 else .19,pv if k==pk else .97,vt))
  pv=vt;pk=k;prev=row
 floor=len(p.faces);bottoms=[]
 p.face(row,'smoke')
 p.tube([(-.726,.10,.5),(.726,.10,.5)],.055,20,'iron',(0,1,0),ph=0,caps=(False,False))
 # Bowed shafts run back to the axle mount.
 for f in [-1,1]:
  p.tube([(f*x,y,z) for x,y,z in [(.366,-1.416,.49),(.363,-1.39,.49),(.359,-1.31,.50),(.354,-1.12,.552),(.35,-.973,.543),(.347,-.734,.493),(.34,-.55,.508),(.34,-.072,.508),(.34,.044,.50)]],[.04,.06,.051,.055,.054,.062,.06928,.06928,.044],6,['gold','walnut','oak','oak','inlay','walnut','walnut','smoke'],ph=0,fit=(False,True))
 for f in [-1,1]:
  # Cross section includes tire, felloe and inner wear lip
  def wheel(x,r,n=20):
   return [(x*f,.10+r*cos(tau*i/n),.5+f*r*sin(tau*i/n)) for i in range(n)]
  last=None
  for x,r,k,t in [(.744,.405,'smoke',1),(.753,.455,'walnut',0),(.758,.49,'iron',.72),(.821,.49,'iron',.27),(.834,.478,'iron',.04),(.834,.456,'iron',.93),(.828,.45,'oak',.04),(.828,.409,'oak',.92),(.814,.394,'walnut',.12),(.751,.394,'walnut',.92),(.744,.405,'smoke',.2)]:
   a=wheel(x,r)
   if last:
    if x==.751:
     felloe=[a,last]
     for i in range(1,20,2):p.face(bridge(last,a,i),k,span(i/20,(i+1)/20,vt,t))
    else:p.connect(last,a,k,vt,t,4)
   last=a;vt=t
  last=None
  for x,r,k in [(.726,.055,'iron'),(.746,.096,'iron'),(.807,.1,'walnut'),(.841,.076,'inlay'),(.871,.043,'gold'),(.877,.026,'gold')]:
   a=wheel(x,r)
   if x==.807:
    nave=[last,a]
    for i in range(1,20,2):p.face(bridge(last,a,i),k,span(i/20,(i+1)/20,.91,.21))
   elif last:p.connect(last,a,k,.91,.21)
   last=a
  p.face(a,'gold',capuv(a,1,2))
  for i in range(0,20,2):
   inner=bridge(*nave,i)
   outer=bridge(*felloe,i)
   theta=tau*(i+.5)/20
   mid=[(x*f,.1+.226*cos(theta+dt),.5+f*.226*sin(theta+dt)) for x,dt in [(.76,-.09),(.76,.09),(.806,.09),(.806,-.09)]]
   rim=[(x*f,.1+.342*cos(theta+dt),.5+f*.342*sin(theta+dt)) for x,dt in [(.755,-.07),(.755,.07),(.809,.07),(.809,-.07)]]
   for v,w,u,t in [(inner,mid,0,.45),(mid,rim,.45,.89),(rim,outer,.89,1)]:
    for l in range(4):
     p.face(bridge(v,w,l),'oak',[(u,.2),(u,.87),(t,.87),(t,.2)])
 # Plump pear-shaped grain bags with gathered, lobed, hollow mouths.
 for index,(x,y,rx,ry,h,dx,dy) in enumerate([(-.251,-.412,.26,.336,.626,-.05,-.102),(.26,.002,.25,.396,.598,.039,-.033),(-.22,.411,.28,.342,.562,.041,-.055)]):
  last=None
  for l,(z,r,v) in enumerate([(0,.48,1),(.072,.78,.9),(.265,1,.68),(.48,.976,.505),(.674,.8,.34),(.771,.56,.235),(.815,.254,.188),(.864,.225,.137),(.94,.402,.077),(1,.43,0),(.997,.323,.022),(.912,.168,.12)]):
   a=[]
   for i in range(12):
    th=tau*i/12-pi+index*.6
    pleat=.5*sin(th*5+index)+.49*cos(6*th)
    w=r*(1+(.019+.123*z**4)*pleat)
    a.append((x+dx*z**3+rx*w*cos(th),y+dy*z**3+ry*w*sin(th),.677+z*h+.021*z*sin(th*2+index)+.03*z**5*pleat))
   if not l:bottoms.append(a)
   if last:s.connect(last,a,'sack' if l<11 else ('sack',.01,.94,.92,.055),vt,v)
   vt=v;last=a
  s.face(a,('sack',.81,.904,.18,.09))
 p.punch(floor,bottoms)
 return {'hard':p,'soft':s}
def bench():
 p=Part()
 # Compound-curved seat shell carved out of a solid timber slab.
 def sweep(profiles,front,back,edge):
  xx=[-1,-.958,-.78,-.48,-.23,0,.23,.48,.78,.958,1]
  prev=None
  for l,(x,y,z,w,h) in enumerate(profiles):
   ring=[(i*x,y+abs(i)**2*w,z+abs(i)**2*h) for i in xx]
   if prev:
    k=[front,edge,back,edge][l-1]
    for i in range(len(xx)-1):
     p.face([prev[i],prev[i+1],ring[i+1],ring[i]],k,span(.5+xx[i]*.5,.5+xx[i+1]*.5,1,0))
   if not prev:ends=[[],[]]
   if l<4:
    ends[0].append(ring[0]);ends[1].append(ring[-1])
   prev=ring
  for i,f in enumerate(ends):p.face(f,'walnut',span(0,1),i==1)
 a=(.92,-.148,.471,.041,.019)
 sweep([a,(.90,.491,.459,.029,.021),(.882,.485,.4,.028,.02),(.906,-.134,.41,.041,.018),a],'seat','smoke','oak')
 for z,w,h,k in [(.621,.909,.132,'oak'),(.787,.92,.178,'carve')]:
  a=(w,.505+.26*(z-.6),z,-.041,.03)
  sweep([a,(w-.019,a[1]+.053,z+h,-.041,-.013), (w-.016,a[1]+.106,z+h-.009,-.04,-.013),(w,a[1]+.06,z-.008,-.04,.03),a],k,'walnut','oak')
 for f in [-1,1]:
  # Cast side standards and recurved arms
  def cast(seq,ks,fit=(False,True)):
   p.tube([(x*f,y,z) for x,y,z,r in seq],[r for x,y,z,r in seq],5,ks,ph=.38,fit=fit)
  cast([(.805,-.106,.006,.056),(.8,-.087,.076,.037),(.787,.004,.288,.031),(.766,-.043,.419,.047)],['gold','iron','iron'])
  cast([(.79,.628,.009,.05),(.787,.58,.106,.035),(.776,.473,.275,.033),(.767,.44,.427,.048)],['gold','iron','iron'])
  cast([(.76,.433,.465,.038),(.76,.563,.607,.027),(.76,.620,.755,.026),(.76,.627,.784,.026),(.76,.673,.966,.024),(.76,.673,1.013,.024)],['iron','iron','gold','iron','gold'],(True,False))
  cast([(.78,.002,.478,.04),(.801,-.044,.582,.036),(.8,-.027,.659,.035),(.79,.045,.679,.043),(.776,.258,.689,.032),(.76,.51,.708,.026)],['iron','gold','iron','iron','iron'],(True,True))
 return {'hard':p}
def lamppost():
 p=Part();g=Part()
 # Scalloped plinth narrowing to a cast-iron column, stepped lantern and pointed crown.
 p.lathe(.8,-.8,6,[(0,.176),(.038,.19,'iron'),(.105,.183),(.126,.163,'gold'),(.17,.156),(.435,.12),(.51,.077),(.565,.066,'gold'),(.59,.058),(1.34,.054),(1.392,.089),(1.446,.082,'inlay'),(1.505,.047),(2.295,.055),(2.42,.055,'gold'),(2.59,.045),(2.674,.078,'gold'),(2.738,.128),(2.782,.191,'iron'),(2.82,.146,'gold')],top=False,ph=-pi/2)
 # Planar tapered lights; shared corners read as the bronze mullions.
 x,y=.8,-.8
 a=oval(x,y,2.82,.146,.146,6,-pi/2)
 b=oval(x,y,3.26,.207,.207,6,-pi/2)
 g.connect(a,b,'glass',1,0,6)
 last=b
 for z,r,k in [(3.274,.247,'gold'),(3.302,.282,'iron'),(3.335,.218,'inlay'),(3.42,.124,'iron'),(3.491,.065,'iron'),(3.51,.032,'gold'),(3.566,.051,'gold'),(3.64,.012,'gold')]:
  ring=oval(x,y,z,r,r,6,-pi/2)
  p.connect(last,ring,k,.92 if z!=3.491 else .44,.44 if z==3.42 else .1,6 if k=='inlay' else 1)
  last=ring
 p.face(last,'gold')
 for f in [-1,1]:
  p.tube([(.8+f*u,-.8,z) for u,z in [(.037,2.36),(.117,2.415),(.235,2.43),(.266,2.46),(.292,2.514)]],[.027,.021,.023,.04,.014],5,['iron','iron','gold','gold'],axis=(0,1,0),caps=(False,True),fit=(True,False))
 return {'hard':p,'hard-light':g}
def table():
 p=Part();s=Part();g=Part()
 # Skirt, rolled lip and top.
 p.slab([rect(.687,.434,.681,.06),rect(.716,.459,.705,.06),rect(.729,.47,.789,.06),rect(.788,.51,.795,.047),rect(.815,.545,.814,.052),rect(.815,.548,.871,.039),rect(.791,.525,.894,.042)],'desk',['walnut','carve','smoke','inlay','oak',('oak',0,0,1,.27)])
 top=len(p.faces)-1;feet=[]
 for fx in [-1,1]:
  for fy in [-1,1]:
   x,y=.618*fx,.341*fy
   profile=[(0,.061),(.022,.079),(.062,.078,'gold'),(.162,.051),(.226,.066),(.25,.074,'gold'),(.289,.048),(.368,.065),(.452,.086),(.552,.061),(.582,.086,'gold'),(.608,.11),(.645,.103),(.681,.055)]
   def knee(v,i,j):
    t=max(0,.37-v[2])/.37
    return (v[0]+fx*.048*t*t,v[1]+fy*.035*t*t,v[2])
   feet.append(p.lathe(x,y,8,profile,'turned',top=False,func=knee))
  p.tube([(.631*fx,y,z) for y,z in [(-.296,.192),(-.238,.171),(0,.162),(.238,.171),(.296,.192)]],[.033,.044,.05,.044,.033],6,'walnut',fit=(True,True))
 p.tube([(x,0,.162) for x in [-.588,-.48,-.42,-.25,.25,.42,.48,.588]],[.026,.036,.052,.032,.032,.052,.036,.026],6,['oak','gold','walnut','oak','walnut','gold','oak'],axis=(0,1,0),fit=(True,True))
 # Bound volumes, raised leather rims over recessed page blocks
 for z,w,h,x,y,a,k in [(.894,.177,.126,.36,-.105,.244,'hide'),(.946,.142,.092,.36,-.104,.045,'book')]:
  def ring(d,b):
   return [(x+u*cos(a)-v*sin(a),y+v*cos(a)+u*sin(a),t) for u,v,t in rect(w-d,h-d,z+b,.012)]
  pp=[ring(.006,0),ring(0,.013),ring(.008,.018),ring(.008,.036),ring(0,.041),ring(.005,.052)]
  if k=='hide':first=pp[0]
  else:p.punch(-1,[pp[0]])
  for j,(a1,a2) in enumerate(zip(pp,pp[1:])):
   for i in range(8):
    key=k if i==0 or j!=2 else ('tuft',.22,.13,.32,.025)
    p.face(bridge(a1,a2,i),key,span(0,1,.6 if key=='hide' else .12,.21 if key=='hide' else .08))
  p.face(pp[-1],k,capuv(rect(w,h,0,.014)))
 # Fluted brass drip pan
 p.lathe(-.42,.05,12,[(.894,.084),(.907,.133,'gold'),(.935,.142,'gold'),(.947,.121,'gold'),(.918,.091,'gold'),(.916,.056,'gold')],'gold',bot=False,top=False)
 p.punch(top,[first,oval(-.42,.05,.894,.084,.084,12)])
 p.punch(0,feet)
 # Wax and flame
 def wax(v,i,j):
  t=tau*j/12
  q=(sin(t*3+2)+.42*cos(t)) if i>0 else 0
  amp=[0,.005,.002,.002,.001,.002,.002,.002,.002,0][i]
  off=[0,.002,.002,.002,.003,.003,.004,.007,.004,0][i]
  return (v[0]+amp*q*cos(t),v[1]+amp*q*sin(t),v[2]+off*q)
 inner=s.lathe(-.42,.05,12,[(.916,.056),(.929,.068),(.943,.058),(.955,.047),(.997,.046),(1.041,.042),(1.056,.045),(1.075,.044),(1.078,.033),(1.063,.021)],'wax',bot=False,top=False,func=wax)
 ring=oval(-.42,.05,1.063,.008,.008,12)
 s.connect(inner,ring,('glass',.35,.395,.31,.09))
 ring2=oval(-.42,.05,1.092,.008,.008,12)
 s.connect(ring,ring2,'smoke')
 def flick(v,i,j):
  return (v[0]+[0,-.002,.006,.011,-.003][i],v[1],v[2])
 g.lathe(-.42,.05,12,[(1.092,.008),(1.105,.019),(1.136,.016),(1.165,.01),(1.197,.005)],'wick',bot=False,func=flick)
 return {'hard':p,'soft':s,'hard-light':g}
def bed():
 p=Part();s=Part()
 # High head to negative Y as in the placement reference.
 p.slab([rect(.597,.873,.26,.055),rect(.62,.897,.29,.019),rect(.621,.897,.377,.019)],'smoke',['walnut','inlay'],topface=False)
 for sign in [-1,1]:
  H=1.03 if sign==-1 else .695
  y=.934*sign
  for x in [-.624,.624]:
   p.lathe(x,y,6,[(0,.043),(.051,.047,'gold'),(.105,.027,'gold'),(.269,.028,'gold'),(.313,.04,'gold'),(.382,.04,'gold'),(H+.022,.04,'gold'),(H+.059,.058,'gold'),(H+.108,.037,'gold'),(H+.16,.011,'gold')],'gold',ph=pi/6)
  L=.624-.04*cos(pi/6)-.00002
  def apex(x):return H+(.089 if sign==-1 else .052)*(1-(x/L)**2)
  mid=.643 if sign==-1 else .417
  xx=[-L,-.4,-.21,0,.21,.4,L]
  def rail(top):
   prev=None
   for x in xx if top else [-L,L]:
    z=apex(x) if top else mid
    r=.019 if top else .014
    loop=[(x,y+b,z+c) for b,c in [(-.017,-r),(.017,-r),(.017,r),(-.017,r)]]
    if prev:
     for k in range(4):
      a,b=[(.77,.98),(.82,.33),(.38,.18),(.16,.85)][k]
      p.face(bridge(prev,loop,k),'gold',[(.5+last/1.18,a),(.5+last/1.18,b),(.5+x/1.18,b),(.5+x/1.18,a)])
    last=x;prev=loop
  rail(True);rail(False)
  for i,x in enumerate(xx[1:-1],1):
   def bottom(a):
    other=xx[i+1] if a>x else xx[i-1]
    return apex(x)+(apex(other)-apex(x))*(a-x)/(other-x)-.01902
   last=None
   for l,r in enumerate([.012,.023 if x==0 else .014,.012]):
    row=[]
    for a,b in [(-r,-r),(0,-r),(r,-r),(r,r),(0,r),(-r,r)]:
     row.append((x+a,y+b,[mid+.01402,(mid+apex(x))*.5,bottom(x+a)][l]))
    if last:
     for t in range(6):
      p.face(bridge(last,row,t),'gold',[(.12,.65),(.24,.32),(.86,.32),(.75,.65)])
    last=row
 # Mattress, piping and separately tufted bolster.
 s.slab([rect(.621,.897,.377,.019),rect(.627,.892,.445,.077),rect(.614,.884,.569,.077),rect(.569,.855,.61,.108)],'tuft',[('tuft',0,.85,1,.15),('tuft',0,.17,1,.4),('tuft',0,0,1,.16)],bottom=False)
 s.punch(-1,[rect(.367,.144,.61,.056,0,-.633)])
 s.slab([rect(.367,.144,.610,.056,0,-.633),rect(.46,.192,.668,.077,0,-.633),rect(.411,.169,.713,.093,0,-.632),rect(.27,.094,.747,.057,0,-.641)],('tuft',.17,.22,.65,.43),[('tuft',0,.69,1,.31),('tuft',0,.09,1,.38),('tuft',.05,.06,.9,.37)],bottom=False)
 # Crosswise loops extend down each side into a wandering, weighted hem.
 last=None
 for j,y in enumerate([-.421,-.369,-.281,-.148,.01,.19,.323,.494,.61,.787,.84,.87]):
  uvs=[];ring=[]
  for i,(x,z,t) in enumerate([(-.744,.146,0),(-.728,.362,.07),(-.673,.587,.147),(-.573,.652,.217),(-.379,.666,.301),(-.174,.663,.415),(0,.67,.5),(.175,.673,.586),(.36,.665,.677),(.574,.653,.795),(.676,.595,.852),(.724,.357,.928),(.739,.13,1)]):
   edge=(abs(x)/.744)**4
   fold=sin(26*y+1.2*x)+.46*cos(14*y+5*x)
   dy=.019*sin(x*13+j*.8)+.013*cos(j*2+x*7)
   dz=.012*sin(x*14+4*y)+.007*fold+.046*(j==1)-.038*(j in [0,11])
   
   if j==11:dz+=.013*(1-edge)
   if 3<=i<=9 and j==0:dz=.621-z
   if 3<=i<=9 and 2<=j<=10:dz-=.033*(1-edge)
   if i in [0,12]:dz=.09+.065*cos(8*y+x*3)+.057*cos(y*12-1)+.08*(j in [0,11])
   if 3<=i<=9:dz=max(dz,.621-z)
   ring.append((x+edge*.031*fold,y+dy,z+dz))
   uvs.append((t,[0,.04,.108,.207,.33,.454,.558,.68,.769,.87,.95,1][j]))
  if last:
   for i in range(len(ring)-1):
    v=[last[i],last[i+1],ring[i+1],ring[i]]
    p0=[prev[i],prev[i+1],uvs[i+1],uvs[i]]
    s.face(v,'quilt',p0)
  last=ring;prev=uvs
 return {'hard':p,'soft':s}
def tree():
 p=Part()
 # Grow the tree from one trunk. A fork replaces a patch of two parent
 # quads by a six-edge opening, which becomes the child branch's root.
 def grow(path,n,ports=None,base=None,phase=0,k='bark'):
  centers=[V(pt[:3]) for pt in path]
  if base:centers=[sum(map(V,base),V((0,0,0)))/len(base)]+centers
  prev=base;lastV=1
  for l,(x,y,z,r,v) in enumerate(path):
   h=l+int(bool(base))
   a=centers[h]
   u=(centers[min(len(centers)-1,h+1)]-a).normalized()
   w=(a-centers[h-1]).normalized() if h else u
   axis=(u+w).normalized()
   if l==0:dx=V((0,1,0)) if not base else V(base[0])-centers[0]
   dy=axis.cross(dx).normalized()
   dx=dy.cross(axis).normalized()
   def twig(j):
    t=tau*j/n
    root=not base and l<4
    factor=1+(.285 if root else .066)*sin(4*t+1.4+l*.23)+.13*sin(t*3+l*.51)
    t+=.098*sin(l*1.6)+phase
    d=dx*cos(t)+dy*sin(t)
    pt=a+d*r*factor
    if not base and l in [4,5] and j==4:pt.y+=.066
    if root and l<2:
     pt.x*=1.18
     pt.y*=.79
    if root:pt.z+=(.05+.08*(l==1))*sin(3*t+1.2)
    return tuple(pt)
   row=[twig(j) for j in range(n)]
   if not base:v=[1,.966,.90,.824,.738,.57,.49,.407,.35,.284,.221,.164,.117,.061,.002][l]
   if prev:
    skip=set()
    if ports and l in ports:
     for angle,branch in ports[l]:
      direc=V(angle).normalized()
      mid=max(range(n),key=lambda i:(V(row[i])-a).normalized().dot(direc))
      ii=(mid-1)%n;jj=(mid+1)%n
      skip.update([ii,mid])
      rim=[prev[ii],prev[mid],prev[jj],row[jj],row[mid],row[ii]]
      grow(branch[0],4,branch[1],rim,k=branch[2])
    if len(prev)==6 and n==4:
     for j in range(4):
      b,c=[(0,2),(2,3),(3,5),(5,6)][j]
      f=[prev[i%6] for i in range(b,c+1)]+[row[(j+1)%4],row[j]]
      p.face(f,k,[((j+(i-b)/(c-b))/4,lastV) for i in range(b,c+1)]+[((j+1)/4,v),(j/4,v)])
    else:
     for j in range(n):
      if j not in skip:p.face(bridge(prev,row,j),k,span(j/n,(j+1)/n,lastV,v))
   else:p.face(row,'bark',inv=True)
   prev=row;lastV=v
  p.face(row,('bark',.04,.03,.2,.11),[(.5+.47*cos(tau*i/n),.5+.47*sin(tau*i/n)) for i in range(n)])
 A=('bark',.65,.025,.345,.885);B=('bark',.015,.01,.315,.93)
 def tips(path,k=A,ports=None):
  return ([(*pt,1-(i+1)/len(path)) for i,pt in enumerate(path)],ports,k)
 right=tips([(.403,-.087,2.218,.149),(.675,-.146,2.489,.127),(.766,-.104,2.79,.095),(.724,-.078,3.158,.065),(.817,-.094,3.401,.033),(1.014,-.151,3.634,.012)],B,{
  2:[((1,-.4,0),tips([(.923,-.31,2.697,.079),(1.184,-.412,2.815,.059),(1.213,-.483,3.043,.039),(1.327,-.47,3.189,.011)]))],
  4:[((-1,.1,0),tips([(.52,.042,3.466,.012)]))]})
 left=tips([(-.657,-.061,2.827,.149),(-.912,-.115,2.938,.12),(-1.116,-.179,3.205,.078),(-1.332,-.194,3.337,.037),(-1.357,-.17,3.507,.011)],A,{
  2:[((-.4,-.3,1),tips([(-.991,-.239,3.378,.059),(-1.056,-.294,3.62,.033),(-1.03,-.231,3.756,.012)],B))]})
 top=tips([(-.049,.25,3.328,.129),(.133,.335,3.591,.092),(.108,.405,3.856,.073),(-.055,.429,4.119,.039),(-.057,.466,4.39,.012)],A,{
  2:[((1,0,0),tips([(.33,.329,3.828,.062),(.464,.364,3.961,.043),(.51,.371,4.116,.036),(.674,.391,4.259,.013)],B))]})
 front=tips([(-.103,-.195,2.956,.111),(.107,-.365,3.257,.091),(.112,-.51,3.527,.062),(.279,-.62,3.789,.035),(.284,-.758,4.019,.012)],B)
 grow([(.005,.023,-.215,.412,1),(.01,.025,.042,.447,.95),(.041,.049,.321,.324,.878),(.06,.037,.742,.234,.808),(-.019,.016,1.201,.227,.62),(-.046,.033,1.61,.212,.317),(.017,.046,1.862,.202,.22),(.005,.055,2.31,.224,.142),(-.207,.079,2.58,.216,.122),(-.36,.141,2.967,.209,.106),(-.475,.218,3.341,.151,.043),(-.576,.184,3.594,.129,.03),(-.767,.158,3.817,.086,.02),(-.816,.222,4.065,.046,.01),(-1.049,.348,4.299,.013,.001)],8,{
  7:[((1,-.28,0),right)],9:[((-.91,-.39,0),left),((.5,-.96,0),front)],10:[((1,.2,.35),top)]})
 return {'soft':p}
