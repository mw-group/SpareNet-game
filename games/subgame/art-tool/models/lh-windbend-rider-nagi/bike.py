mark('chassis')
M='frame';K='fork'
# Chassis sections sweep from the steering head through the fuel tank, saddle and upswept tail.
ch=[]
for j,(y,w,top,bot,rim) in enumerate([
 (-.473,.072,.915,.738,.845),(-.362,.132,.967,.554,.813),(-.263,.159,1.005,.406,.84),(-.171,.17,1.016,.35,.86),
 (-.044,.164,1.006,.335,.857),(.087,.132,.966,.357,.812),(.17,.12,.903,.431,.766),
 (.245,.113,.867,.641,.772),(.342,.126,.866,.728,.786),(.492,.118,.893,.772,.812),
 (.581,.12,.944,.815,.862),(.716,.12,1.006,.854,.904),(.88,.096,1.054,.944,.995),(.958,.076,1.067,.995,1.029)]):
 r=[]
 for i in range(12):
  k=min(i,12-i)
  xx=[0,.65,.93,1,.98,.73,0][k]*w
  if j<7:
   zz=[top,top-.018,top-.053,rim,rim*.37+bot*.63,bot+.035,bot][k]
   if k in (3,4) and j in (2,3,4):xx*=.74 if j==4 else .90
  else: zz=[top,top-.003,top-(top-rim)*.32,rim,rim*.5+bot*.5,bot+.016,bot][k]
  yy=y
  if j==0:yy+=.14*(k/6)**1.5
  if j in (6,7,8) and k>=4:yy-=.04
  if j>=11:yy-=.035*(k/6)
  r.append(pt((xx if i<=6 else -xx,yy,zz),M))
 ch.append(r)
loft('chassis',ch,(434,425),[0,36,73,106,144,184,216,249,278,323,355,400,457,485],caps='a',cs=39,skip=lambda j,k: (j<4 and k in (2,3,8,9)) or (j in (5,6) and k in (5,6)) or (j in (2,3) and k in (4,5)) or (j==11 and k in (5,6)))
# jewel of rear lamp, set into tail
def lens(tag,r,bon,shift,base,size):
 a=np.mean([V[i] for i in r],0)
 l=[r]+[[pt(a+(np.array(V[i])-a)*m+np.array(shift)*t,bon) for i in r] for m,t in [(.85,.52),(.74,1.21)]]
 loft(tag+'bezel',l[:2],(size[0]*2,12),tag='bezel')
 loft(tag+'edge',l[1:],(size[0]*2,13),tag=tag+'edge',light=True)
 if tag=='rear':
  tile(tag,*size)
  r=l[-1]
  xy=np.array([V[i] for i in r])[:,(0,2)]
  uv=(xy-xy.min(0))/np.ptp(xy,axis=0)
  mid=pt(np.mean([V[i] for i in r],axis=0)+np.array((0,.005,0)),bon)
  for i in range(len(r)):quad(tag,[r[i-1],r[i],mid],[uv[i-1],uv[i],(.5,.5)],tag,True)
 else:cap(tag,l[-1],size,tag,True,(0,2))
lens('rear',ch[-1],M,(0,.023,0),0,(66,30))
for side,d in [('R',1),('L',-1)]:
 mark('panel'+side)
 # molded side panels wrap from the shroud to a kicked out vent
 panel=[]
 for h in range(4):
  r=[]
  for k,(y,z,x) in enumerate([(-.586,.846,.149),(-.442,.89,.183),(-.28,.895,.195),(-.181,.849,.187),(-.102,.754,.178),(-.055,.607,.184),(-.097,.56,.185),(-.202,.519,.195),(-.273,.378,.172),(-.354,.464,.176),(-.432,.676,.18),(-.50,.771,.175)]):
   yc,zc=-.288,.71
   t=[.88,1,.915,.54][h]
   xx=x+[-.047,0,.016,.027][h]
   if h==0:
    if k in (4,5,6):xx=.171
    if k in (0,1,10,11):xx=.164
   if k==0:xx+=.036 if h else .002
   if k in (3,4,5) and h>=1:xx-=.016
   if h>=2 and k in (5,6,7,8,9):xx-=.013
   if h==3 and k>=6:zc-=.016
   r.append(pt((d*xx,yc+(y-yc)*t,zc+(z-zc)*t),M))
  panel.append(r)
 opening=[ch[j][i*d] for j,i in [(0,2),(1,2),(2,2),(3,2),(4,2),(4,3),(4,4),(3,4),(2,4),(1,4),(0,4),(0,3)]]
 panel[0][3]=pt((d*.17,-.171,.89),M)
 for k,i in enumerate(panel[0]):
  if k in (2,4,5,6,7):mov(i,x=d*.01)
 # kick the leading ridge outboard to clear the turning fork
 for k in [10,11,0,1]:
  v0=Vector(V[opening[k]]);v1=Vector(V[panel[1][k]])
  xx,yy,zz=(.5*v0+.5*v1)
  setv(panel[0][k],d*.168,yy+.055,zz-.006)
 inner=[]
 for k in range(12):
  if k in (0,1,10,11):inner.append(panel[0][k])
  else:
   v0=Vector(V[opening[k]]);v1=Vector(V[panel[1][k]])
   inner.append(pt(v0*.48+v1*.52,M))
 loft('flank'+side,[opening,inner,panel[1],panel[2],panel[3]],(315,60),[0,12,20,33,81],tag='flank',caps='',cs=46)
 r=panel[-1]
 center=pt((d*.229,-.303,.722),M)
 # planar paint coordinates over the whole outer panel
 key='wing'+side
 tile(key,188,175)
 def paneluv(i):
  x,y,z=V[i];return ((y+.60)/.61,(z-.36)/.56)
 for k,i in enumerate(r):
  ids=[i,r[(k+1)%12],center]
  quad(key,ids,list(map(paneluv,ids)),'wing')
 for i,(a,b,c,t,l) in enumerate(F):
  if a=='flank'+side and min(q[1] for q in c)>=.24:
   F[i]=(key,b,list(map(paneluv,b)),'wing',l)
 mark('swing'+side)
 sw=[ring((x*d,y,z),(.034*d,0,0),(0,0,h),6,M,power=.62) for y,z,x,h in [(.182,.51,.084,.059),(.252,.43,.096,.058),(.658,.338,.127,.041),(.733,.33,.127,.03)]]
 rootring=[ch[j][k*d] for j,k in [(6,5),(7,5),(7,6),(6,6),(5,6),(5,5)]]
 loft('swing'+side,[rootring]+sw,(67,170),[0,22,47,145,174],tag='swing',caps='b',cs=16,skip=lambda j,k:j==1 and k==5)
 peg=[ring((x*d,.223,.389),(0,.035,0),(0,0,.017),4,M,.5,.4) for x in (.146,.266)]
 loft('peg'+side,[[sw[1][0],sw[0][0],sw[0][5],sw[1][5]]]+peg,(38,44),caps='b',cs=12,tag='peg')
mark('exhaust')
ex=[]
for i,(x,y,z,w,r,a) in enumerate([(.13,-.129,.358,.032,.032,-42),(.13,-.043,.327,.027,.029,-19),(.146,.049,.319015625,.027,.028,0),(.184,.29,.334,.027,.028,10),(.212,.442,.365,.031,.031,14),(.225,.482,.381,.054,.059,17),(.228,.56,.403,.064,.07,17),(.222,.866,.497,.065,.076,17),(.222,.912,.51,.063,.071,17),(.222,.961,.525,.052,.063,17),(.222,.968,.527,.038,.047,17),(.222,.931,.516,.035,.045,17)]):
 a=math.radians(a)
 ex.append(ring((x,y,z),(w,0,0),(0,-r*sin(a),r*cos(a)),8,M))
manifold=[ch[j][k] for j,k in [(3,4),(4,4),(4,5),(4,6),(3,6),(2,6),(2,5),(2,4)]]
loft('exhaust',[manifold]+ex,(122,295),[0,14,35,55,117,157,170,192,270,282,294,300,310],caps='b',cs=26)
mark('plate')
pl=[]
for y,z,w,depth in [(.843,.893,.021,.017),(.97,.73,.021,.015),(.987,.719,.078,.018),(1.05,.58,.071,.016)]:
 pl.append(ring((0,y,z),(w,0,0),(0,depth,.5*depth),4,M,.5,.16))
# underside bracket
support=[ch[j][k] for j,k in [(12,5),(12,6),(12,7),(11,7),(11,6),(11,5)]]
def adapt(key,src,dst,corr,size,tag='stem'):
 tile(key,*size)
 for i,v in enumerate(src):
  a,b=corr[i:i+2]
  verts=[v,src[(i+1)%len(src)],dst[b%len(dst)]]
  uv=[(i/len(src),0),((i+1)/len(src),0),(b/len(dst),1)]
  if b!=a:
   verts.append(dst[a]);uv.append((a/len(dst),1))
  quad(key,verts,uv,tag)
adapt('support',support,pl[0],[0,0,1,2,2,3,4],(55,17))
loft('plate',pl,(88,114),[0,60,72,115],caps='b',cs=(46,11))
mark('front')
front=[]
for j,(y,w,top,mid,bot) in enumerate([(-.522,.065,1.028,.957,.867),(-.565,.113,1.07,.956,.755),(-.661,.15,1.115,.975,.751),(-.743,.148,1.102,.976,.75),(-.854,.123,1.034,.97,.795),(-.927,.097,.999,.957,.874),(-.941,.083,.992,.954,.908)]):
 r=[]
 for i in range(12):
  k=min(i,12-i)
  x=w*[0,.67,.90,1,.94,.70,0][k]
  z=[top,top-.008,(top+mid)*.5,mid,mid*.5+bot*.5,bot+.012,bot][k]
  if j==6:z=[top,top-.002,top-.009,mid,bot+.012,bot+.002,bot][k]
  yy=y
  if j in (2,3,4,5):yy+=[0,0,-.04,-.035,.029,.025][j]*max(0,(k-3)/3)
  if j==1:yy-=.046*(k/6)
  if j==0:yy-=.027*(k/6)
  if j==6:yy+=.008*(k/6)
  r.append(pt((x if i<=6 else -x,yy,z),K))
 front.append(r)
loft('front',front,(295,170),[0,32,70,98,132,160,170],caps='',cs=51,skip=lambda j,k: j in (1,2) and k in (11,0))
lens('headlamp',front[-1],K,(0,-.016,0),0,(78,44))
mark('screen')
wind=[]
for y,z,w,b in [(-.678,1.092,.109,.015),(-.667,1.134,.112,.016),(-.559,1.257,.12,.012),(-.536,1.273,.104,.011)]:
 wind.append([pt((w*p,y+q*b+.034*p*p,z-q*b-.021*p*p),K) for p,q in [(-1,0),(-.82,-1),(0,-1),(.82,-1),(1,0),(.8,1),(0,1),(-.8,1)]])
wind[0]=[front[j][k] for j,k in [(2,11),(3,11),(3,0),(3,1),(2,1),(1,1),(1,0),(1,11)]]
loft('screen',wind,(148,80),[0,20,73,80],caps='b',cs=(62,12))
crossbar=ring((0,-.459,.986),(0,.031,0),(0,0,.034),6,K)
bars={};forks={}
for side,d in [('R',1),('L',-1)]:
 mark('fork'+side)
 fork=[]
 for y,z,r in [(-.748,.304,.033),(-.739,.332,.041),(-.719,.379,.033),(-.589,.68,.032),(-.58,.698,.045),(-.489,.895,.041),(-.479,.93,.039)]:
  fork.append(ring((.108*d,y,z),(r*d,0,0),(0,.92*r,-.398*r),6,K))
 forks[d]=fork
 loft('fork'+side,fork,(82,229),[0,12,29,130,140,224,238],caps='a',cs=24,tag='fork',skip=lambda j,k:j==3 and k in (2,3))
 bar=[crossbar]
 for x,y,z,rad in [(.069,-.46,.986,.034),(.151,-.458,.99,.032),(.212,-.43,.981,.024),(.261,-.41,.978,.022),(.285,-.417,.971,.015),(.404,-.42,.969,.015),(.422,-.419,.97,.018)]:
  bar.append(ring((d*x,y,z),(0,rad,0),(0,0,rad),6,K))
 bars[d]=bar
 loft('bar'+side,bar,(54,135),[0,20,42,57,72,80,113,118],tag='bar',caps='b',cs=13,skip=lambda j,k:(j==1 and k in (4,5)) or (j==3 and k in (1,2)) or (j==0 and k in (2,3)))
 br=[bar[j][k] for j,k in [(2,5),(2,0),(1,0),(1,5),(1,4),(2,4)]]
 loft('ferrule'+side,[fork[-1],br],(78,30),tag='bar')
 mark('mirror'+side)
 stem=[ring((d*x,y,z),(r*d,0,0),(0,r,0),6,K) for x,y,z,r in [(.239,-.429,1.025,.014),(.28,-.45,1.069,.012),(.349,-.458,1.102,.013)]]
 mount=[bar[j][k] for j,k in [(4,2),(4,1),(3,1),(3,2),(3,3),(4,3)]]
 loft('stem'+side,[mount]+stem,(27,60),tag='stem')
 mirror=[]
 for x,y,z,h,dp in [(.343,-.459,1.147,.02,.017),(.374,-.464,1.143,.035,.026),(.447,-.459,1.166,.035,.022),(.47509765625,-.45,1.19,.014,.013)]:
  mirror.append(ring((x*d,y,z),(0,-dp,0),(0,0,h),6,K,power=.68))
 loft('mirror'+side,mirror,(69,65),[0,18,53,67],caps='ab',cs=14,tag='mirror',skip=lambda j,k:j==0 and k in (4,5))
 mb=[mirror[j][k] for j,k in [(1,5),(1,4),(0,4),(0,5),(0,0),(1,0)]]
 loft('hinge'+side,[stem[-1],mb],(28,17),tag='stem')
headstock=[crossbar[2],bars[1][1][2],bars[1][1][3],bars[1][1][4],crossbar[4],bars[-1][1][4],bars[-1][1][3],bars[-1][1][2]]
adapt('coupler',front[0],headstock,[0,1,1,2,3,3,4,5,5,6,7,7,8],(106,32))
mark('fender')
mud=[]
for y,z,w in [(-1.031,.619,.053),(-.978,.661,.062),(-.855,.713,.07),(-.742,.732,.073),(-.631,.715,.057),(-.545,.698,.057)]:
 mud.append([pt((a*w,y,z+b),K) for a,b in [(-1,-.024),(-.78,-.004),(0,.004),(.78,-.004),(1,-.024),(.76,-.039),(-.76,-.039)]])
loft('mud',mud,(96,147),caps='ab',cs=(43,12),skip=lambda j,k:j==4 and k in (4,6))
for d,a,b in [(1,4,5),(-1,0,6)]:
 fr=forks[d]
 base=[fr[4][2],fr[4][3],fr[4][4],fr[3][4],fr[3][3],fr[3][2]]
 adapt('link'+str(d),base,[mud[5][a],mud[4][a],mud[4][b],mud[5][b]],[0,0,1,2,2,3,4],(31,19))
# match the envelope of the reference at the fork ends, plate, mirror tips and guard
for p in forks.values():
 delta=.291015625-min(V[i][2] for i in p[0])
 for i in p[0]:mov(i,z=delta)
for i in pl[-1]:mov(i,y=-.011426)
for i in mud[0]:mov(i,y=.00023828)
