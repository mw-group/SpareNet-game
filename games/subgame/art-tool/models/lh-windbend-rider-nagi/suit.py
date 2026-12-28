mark('suit')
H='hips';S='spine';D='head'
R=[]
# Continuous waist, ribcage, clavicle, neck and gathered collar
for j,(y,z,width,depth,slope,w) in enumerate([
 (.372,.974,.15,.146,-.235,H),
 (.336,1.048,.157,.126,.24,H),
 (.293,1.097,.148,.110,.55,mix(H,S,.24)),
 (.268,1.119,.145,.104,.69,mix(H,S,.51)),
 (.213,1.156,.142,.102,.77,mix(H,S,.88)),
 (.111,1.216,.178,.129,.84,S),
 (.032,1.274,.201,.139,.80,S),
 (-.015,1.327,.181,.109,.72,S),
 (-.05,1.351,.105,.087,.61,S),
 (-.055,1.355,.118,.102,.61,S),
 (-.076,1.381,.122,.105,.49,mix(S,D,.14)),
 (-.098,1.412,.102,.096,.31,mix(S,D,.38)),
 (-.139,1.451,.064,.073,.12,mix(S,D,.82))]):
 r=ring((0,y,z),(0,-depth*cos(slope),-depth*sin(slope)),(width,0,0),12,w,power=.90)
 R.append(r)
 for k,i in enumerate(r):
  x,p,q=V[i]
  if j==0:
   setv(i,x*1.06,p-.024*max(0,-cos(k*pi/6))**5,q-.041*(1-cos(2*pi*k/12))/2+.019*sin(k*pi/6)**2)
  if j==6 and k in (2,10):mov(i,x=-.018*np.sign(x),z=.009)
  if j in (5,6,7) and k in (3,9): mov(i,x=(-1 if x>0 else 1)*(.032 if j==5 else .006))
  if j==6 and k in (1,11):mov(i,y=-.012,z=-.006)
  if j>=9:mov(i,z=.008*sin(4*pi*k/12+j*1.5))
  if j==9 and k in (5,6,7):mov(i,z=-.003,y=.017)
  if j==8 and k in (5,6,7):mov(i,z=-.021,y=-.022)
  if j==7 and k in (5,6,7):mov(i,z=-.026)
  if j==11 and k in (5,6,7):mov(i,z=.004)
  if j==12:W[i]=mix(S,D,.86)
loft('suit',R,(290,229),[0,30,51,61,84,121,152,175,191,196,207,219,230],skip=lambda j,k:(j in (5,6) and k in (2,3,8,9)) or (j in (9,10) and k in (5,6)),caps='',cs=32)
crotch=pt((0,.34,.868),H)
for side,sign in [('R',1),('L',-1)]:
 mark('leg'+side)
 A='thigh'+side;B='shin'+side
 L=[[R[0][k*sign] for k in range(7)]+[crotch]]
 for j,(x,y,z,rx,ry,angle,w) in enumerate([
  (.155,.288,.944,.094,.088,  9,mix(H,A,.47)),
  (.188,.198,.932,.093,.095, 10,mix(H,A,.9)),
  (.215,.094,.900,.082,.083,  9,A),
  (.239,-.005,.869,.070,.072, 18,mix(A,B,.11)),
  (.248,-.06,.858,.079,.088, 49,mix(A,B,.39)),
  (.25,-.068,.844,.082,.092, 90,mix(A,B,.58)),
  (.247,-.043,.813,.070,.075,113,mix(A,B,.83)),
  (.242,.001,.754,.061,.065,124,B),
  (.236,.044,.707,.062,.063,124,B),
  (.236,.055,.696,.072,.073,124,B),
  (.229,.095,.642,.069,.075,124,B),
  (.219,.173,.527,.053,.057,113,B),
  (.217,.186,.498,.061,.077,104,B),
  (.218,.123,.473,.065,.157,95,B),
  (.218,.112,.446,.069,.173,94,B),
  (.218,.11,.422,.071,.177,92,B),
  (.218,.11,.405,.068,.17,92,B)]):
  a=math.radians(angle)
  r=ring((sign*x,y,z),(0,-ry*sin(a),ry*cos(a)),(sign*rx,0,0),8,w,-1,.69 if j>11 else .92)
  L.append(r)
  for k,i in enumerate(r):
   if j==0 and k in (0,1,2):mov(i,y=-.063,z=-.005)
   if j==0 and k in (4,5,6):mov(i,z=.009,y=.035)
   if j<3:
    mov(i,y=-(1 if j==0 else .34)*.044*cos((k-1)*pi/4))
    if k in (0,6,7):mov(i,x=sign*[.009,.012,.008][j])
   if j in (3,4,5,6,7) and k in (4,5,6):
    # soften compressed bend
    x1,y1,z1=V[i]
    setv(i,x1,[.052,.033,.03,.043,.067][j-3]-.014*abs(k-5),[.811,.806,.793,.777,.758][j-3]+.012*abs(k-5))
   if j>=13:
    if k in (0,1,2):mov(i,x=.025*sign,z=-.006)
    if k in (3,7):mov(i,y=-.042)
   if j==12 and k in (0,1,2):mov(i,y=-.034)
 loft('leg'+side,L,(153,351),[0,35,66,98,128,150,170,187,209,226,232,251,294,306,323,334,344,351],caps='b',tag='leg',cs=(42,68))
 mark('arm'+side)
 A='arm'+side;B='fore'+side
 Ar=[[R[j][k*sign] for j,k in [(7,3),(7,4),(6,4),(5,4),(5,3),(5,2),(6,2),(7,2)]]]
 # joint section normals follow the bent sleeve
 for j,(x,y,z,ru,rv,ax,w) in enumerate([
  (.207,-.023,1.31,.087,.095,(.94,-.39,-.40),.41),
  (.235,-.048,1.276,.087,.089,(.66,-.49,-.62),.82),
  (.266,-.076,1.242,.078,.078,(.56,-.48,-.73),1),
  (.28,-.09,1.222,.066,.066,(.56,-.48,-.73),1),
  (.315,-.112,1.17,.059,.065,(.56,-.48,-.73),1),
  (.346,-.145,1.119,.056,.056,(.44,-.63,-.73),1.16),
  (.363,-.172,1.096,.061,.060,(.30,-.8,-.59),1.48),
  (.363,-.202,1.075,.055,.055,(.04,-.92,-.42),1.85),
  (.361,-.235,1.058,.056,.053,(-.16,-.92,-.42),2),
  (.360,-.244,1.054,.066,.064,(-.16,-.92,-.42),2),
  (.354,-.292,1.035,.061,.059,(-.16,-.92,-.42),2),
  (.342,-.362,1.006,.042,.042,(-.16,-.92,-.42),2),
  (.341,-.372,1.003,.048,.046,(-.16,-.92,-.42),2)]):
  ax=norm(ax)
  v=Vector((0,.72,.77))
  u=ax.cross(v).normalized()
  t=min(1,j/8)
  u=((1-t)*u+t*Vector((1,0,.18))).normalized()
  v=u.cross(ax).normalized()
  u=ax.cross(v)
  # u tilts progressively around elbow
  rr=ring((x,y,z),u*ru,v*rv,8,mix(S,A,w) if w<=1 else mix(A,B,w-1))
  for k,i in enumerate(rr):
   X,Y,Z=V[i]
   setv(i,X*sign,Y,Z)
   if j==0 and k in (4,5,6):mov(i,x=sign*.018,y=.021,z=.012)
   if j==0 and k in (0,1,7):mov(i,z=-.008,x=-sign*.004)
   if j in (0,1) and k==1:mov(i,z=-.006)
   if j==1 and k==0:mov(i,z=.007)
  Ar.append(rr)
 # relax elbow folds over adjacent rings while keeping the section
 for _ in range(2):
  corrections={}
  for i in (5,6,7,8):
   for k in range(8):
    p=Vector(V[Ar[i][k]]);q=Vector(V[Ar[i-1][k]]);t=Vector(V[Ar[i+1][k]])
    corrections[Ar[i][k]]=p.lerp((q+t)*.5,.405)
  for idx,val in corrections.items():V[idx]=tuple(val)
 loft('arm'+side,Ar,(139,210),[0,23,39,55,64,84,109,123,136,148,153,170,198,206],tag='arm')
 mark('hand'+side)
 # cuff transitions into a grip. The ridges are the backs of four curled fingers
 ha=[[Ar[-1][-k] for k in range(8)]]
 # glove has an arched palm, four knuckles and scalloped finger tips
 r=ring((sign*.343,-.389,.999),(sign*.055,0,0),(0,0,.042),8,B,power=.59)
 for k in [1,2,3]:mov(r[k],y=-.011)
 ha.append(r)
 loft('wrist'+side,ha,(106,20),tag='wrist')
 a=r
 ha=[]
 for j,(y,z,dy,dz,w) in enumerate([(-.425,.987,-.001,.041,.060),(-.454,.979,-.012,.031,.059),(-.468,.956,-.015,.007,.058),(-.458,.936,-.01,-.011,.055),(-.430,.932,.005,-.012,.051)]):
  r=[]
  for k in range(9):
   s1=(4-k)/4
   amount=1-.49*abs(s1)**4-(k%2==0)*.16
   r.append(pt((sign*(.343+w*s1),y+amount*dy,z+amount*dz),B))
  for k in (-1,0,1):
   off=1-.16*abs(k)
   r.append(pt((sign*(.343+w*.80*k),[-.39,-.425,-.442,-.447,-.43][j], [1.001,1.002,.977,.952,.948][j]+.002*abs(k)),B))
  if j==0:mov(r[8],x=-.007*sign,z=-.001,y=.004)
  if j==1:mov(r[8],x=-.01*sign,z=-.006,y=.004)
  ha.append(r)
 key='palm'+side
 tile(key,112,26)
 r=ha[0]
 for k in range(8):
  m=min(k*2,k+4);l=min(k*2+2,k+5)
  f=[a[k],a[(k+1)%8],r[l%12],r[m]]
  uv=[(m/12,0),(l/12,0),(l/12,1),(m/12,1)]
  if k>=4:quad(key,f,uv,'palm')
  else:
   for i,h in [(0,1),(1,2),(3,0)]:quad(key,[f[i],f[h],r[m+1]],[uv[i],uv[h],((m+1)/12,1)],'palm')
 loft('hand'+side,ha,(136,66),[0,26,46,63,78],tag='hand')
 # radial closing patch at fingertips
 mid=pt((.343*sign,-.426,.935),B)
 tile('fingers'+side,38,16)
 r=ha[-1]
 for i,v1 in enumerate(r):
  uv=lambda k:(.50+.48*cos(k*pi/6),.5+.48*sin(k*pi/6))
  quad('fingers'+side,[mid,v1,r[(i+1)%12]],[(.5,.5),uv(i),uv(i+1)],'handend')
mark('scarf')
tail=[[R[j][k] for j,k in [(10,7),(9,7),(9,6),(9,5),(10,5),(11,5),(11,6),(11,7)]]]
for j,(x,y,z,dx,dz) in enumerate([(-.005,.067,1.432,.073,-.009),(.026,.116,1.446,.094,-.021),(.099,.17,1.437,.085,-.05),(.186,.218,1.427,.055,-.081),(.282,.253,1.45,.053,-.076),(.379,.293,1.491,.024,-.068)]):
 r=[]
 for k,(a,b) in enumerate([(-1,0),(-.51,1),(0,.3),(.55,1),(1,0),(.55,-1),(0,-1.7),(-.51,-1)]):
  zz=-.016*b*(1-j*.13)+.012*sin(4*a+j*.72)
  xx=-.006*b
  r.append(pt((x+dx*a+xx,y-min(.043,.017*j)*a+(.003+.003*j)*b,z+dz*a+zz),mix(S,D,.27)))
 tail.append(r)
for k in (2,6):mov(tail[-1][k],x=-.027,y=-.018,z=-.014)
loft('tail',tail,(141,210),[0,19,40,78,120,166,209],tag='tail',caps='b',cs=(30,12))
