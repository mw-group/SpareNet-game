from kit import *
def family():
 yield sign();yield fence()
 for pier in [False,True]:
  yield deck(pier);yield farwood(pier)
def upright(m,x,z,twist,sign=False):
 n=6
 profile=[(-.3,0),(z-.092,twist),(z,twist+.012)]
 if sign:profile.insert(1,(.89,-.033))
 for j,(h,dx) in enumerate(profile):
  r=(.092 if not sign else .087)*(.81 if h==z else 1)
  L=m.pts([(x+dx+r*u,.006+r*v,h+.039*u*twist/.05 if j==len(profile)-1 else h) for u,v in ring(n)])
  if j:
   for i in range(n):
    a=(i%3)/3
    m.f(join(prev,L,i),'beam',[(.91,a),(.91,a+.33),(.02,a+.33),(.02,a)] if h!=z else box(0,0,.24,.28))
  prev=L
 m.cap(L,'end')
def sign():
 m=Shape('sign')
 upright(m,0,2.09,.016,True)
 for s,z,x,h in [(1,1.75,1.05,.18),(-1,1.30,.92,.16)]:
  # A split tail, softened shoulders and a hewn arrowhead
  P=[(-.238,-h*.74),(-.168,-h),(x-.222,-h),(x,0),(x-.207,h),(-.171,h*.984),(-.243,h*.68),(-.215,h*.11)]
  if s==-1:P=P[::-1]
  st=[((u+.25)/(x+.25),.5-v/(2*h)) for u,v in P]
  for j,y in enumerate([-.14,-.062]):
   L=m.pts([(u*s,y,z+v+.051*u*s+.013*sin(u*4)) for u,v in P])
   if not j:m.f(L,'letter',st)
   else:
    m.f(L[::-1],'rail',st[::-1])
    for i in range(len(L)):m.f(join(L,B,i),'beam',box(.03,.08 if P[i][1]>=0 else .51,.75,.32 if P[i][1]>=0 else .97))
   B=L
 return m
def fence():
 m=Shape('fence')
 for x,h,dx in [(-1.445,1.075,-.026),(.032,1.057,-.058),(1.418,1.1,.047)]:upright(m,x,h,dx)
 for j in range(2):
  for i,x in enumerate([-1.55,-.77,-.044,.693,1.55]):
   z=[.457,.407,.44,.486,.448][i]+j*.414+.017*cos(i*3+j*2)
   h=.103+.007*sin(i*3+j)
   L=m.pts([(x+(.042*s if i==0 or i==4 else 0),y,z+h*s) for y,s in [(-.129,-.87),(-.06,-1),(-.06,1),(-.129,.82)]])
   if i:
    for a in range(4):
     u=(i-1)*.25;v=i*.25
     t,b=[(.64,.98),(.09,.99),(.01,.24),(.00,1)][a]
     st=[(u,b),(u,t),(v,t),(v,b)]
     if a==3:st=st[1::-1]+st[3:1:-1]
     m.f(join(B,L,a),'rail' if j else 'beam',st)
   else:m.cap(L,'end',True,(1,2))
   B=L
  m.cap(L,'end',False,(1,2))
 m.scale(((-1.551,-.125,-.30),(1.551,.080,1.1)))
 return m
def post(m,pier,x,y,s):
 z=.90 if pier else 1.75;depth=.14 if pier else .34
 r=.165 if pier else .183;top=1.4 if pier else 3.
 # Inside three facets are shared with the floor cut-out. Only the three
 # exterior facets continue through the depth of the deck.
 rings=[]
 for j,(h,radius) in enumerate([(-2 if pier else -1.4,r*.96),(z-depth,r),(z,r),(top-.37,r*1.064),(top-.121,r*1.108),(top-.03,r*.95)]):
  L=m.pts([(s*(x+u*radius),y+v*radius,h+(.027*u if j==5 else 0)) for u,v in ring(6,-pi/2)])
  if j:
   for i in range(3 if j==2 else 6):
    a=i%3/3
    if j==4:st=box(i/6,0,(i+1)/6,1);key='rope'
    else:
     key='beam'
     v,b={1:(0,1),2:(.14,.29),3:(.31,.83),5:(.016,.16)}[j]
     st=[(b,a),(b,a+1/3),(v,a+1/3),(v,a)]
    m.f(join(rings[-1],L,i),key,st)
  rings.append(L)
 m.cap(L,'end')
 return rings[1:3]
def deck(pier):
 m=Shape('pier' if pier else 'bridge');rng=m.rng
 z=.9 if pier else 1.75;dep=.14 if pier else .34;h=4.95 if pier else 7.5
 ys=[-4.6,0,4.6] if pier else [-6.8,-2.3,2.3,6.8]
 cx=1.141 if pier else 1.421;r=.165 if pier else .183
 stations={};posts={}
 for yc in ys:
  pair=[post(m,pier,cx,yc,s) for s in [-1,1]]
  posts[yc-r]=pair
  for dy,i in [(-r,0),(r,3)]:
   stations[yc+dy]=[pair[0][1][i],pair[1][1][i],pair[1][0][i],pair[0][0][i]]
 # Edge offsets show individual groups of boards in silhouette.
 ff=[-h,*sorted(stations),h]
 for lo,hi in zip(ff,ff[1:]):
  if lo in posts:continue
  cuts=(3 if pier else 5) if hi-lo>2 else 1
  for i in range(cuts+1):
   if not i and lo!=-h or i==cuts and hi!=h:continue
   y=lo+(hi-lo)*i/cuts
   a,b=[(1.20 if pier else 1.5)+rng.uniform(-.044,.02) for _ in range(2)]
   stations[y]=m.pts([(-a,y,z),(b,y,z),(b-.044,y,z-dep),(-a+.044,y,z-dep)])
 seq=sorted(stations)
 for i,(lo,hi) in enumerate(zip(seq,seq[1:])):
  a,b=stations[lo],stations[hi]
  st=[(0,1),(1,1),(1,0),(0,0)]
  ids=[a[0],a[1],b[1],b[0]]
  bottom=[a[3],a[2],b[2],b[3]]
  if lo in posts:
   l,g=posts[lo]
   ids[2:2]=[g[1][5],g[1][4]];ids+=l[1][4:6]
   bottom[2:2]=[g[0][5],g[0][4]];bottom+=l[0][4:6]
   st=[(0,1),(1,1),(.94,.75),(.94,.25),(1,0),(0,0),(.06,.25),(.06,.75)]
  else:
   for j in [1,3]:
    m.f(join(a,b,j),'edge',[(0,0),(0,1),(1,1),(1,0)] if j==1 else [(0,1),(0,0),(1,0),(1,1)])
  # Approximately 30 cm planks. Keep a full plank across each narrow mortise.
  nr=round(min(5,max(1,(hi-lo)/.305)))
  off=(3*i)%(6-nr)
  if i%4==3:st=[(1-u,v) for u,v in st]
  m.f(ids,'deck',[(u,(off+v*nr)/5) for u,v in st])
  m.f(bottom[::-1],'beam',st[::-1])
 for j in (0,-1):
  L=stations[seq[j]]
  m.cap(L,'rail',j==0,(0,2))
 if not pier:
  for s in [-1,1]:
   for j,(lo,hi) in enumerate(zip(ys,ys[1:])):
    for k,y in enumerate([lo+r*.79,(lo+hi)/2,hi-r*.79]):
     z0=2.736+(.064*cos(j*3+.59*s) if k==1 else 0)
     L=m.pts([(s*cx+u,y,z0+v) for u,v in [(-.104,-.078),(-.105,.044),(-.065,.103),(.064,.103),(.105,.044),(.104,-.078)]])
     if k:
      for a in range(6):
       u=(k-1)*.5;v=k*.5
       t,b=[(.13,.91),(.04,.26),(0,.44),(.04,.27),(.11,.944),(.65,1)][a]
       st=[(u,b),(u,t),(v,t),(v,b)] if a<3 else [(u,t),(u,b),(v,b),(v,t)]
       m.f(join(prev,L,a),'rail' if j%2 else 'beam',st)
     prev=L
 return m
def farwood(pier):
 m=Shape('pier-far' if pier else 'bridge-far')
 w,h,z,f=(1.245,4.95,.90,-2) if pier else (1.524,7.48,1.75,-1.40)
 def pt(x,y,z):return m.pts([(x,y,z)])[0]
 def deckface(ids,key='fdeck'):
  m.f(ids,key,[(.5+.49*m.v[q][1]/h,.5+.49*m.v[q][0]/w) for q in ids])
 y0=h-(.38 if pier else .55)
 end=[pt(0,-h,z),pt(0,h,z)]
 sections=[]
 for s in [-1,1]:
  x=w*s;arms=[];top=[];bottom=[]
  for i,Y in enumerate([-y0,0,y0]):
   if not pier and i==1:Y=2.3*s
   lo=Y-.213 if i else -h
   hi=Y+.213 if i!=2 else h
   a=pt(x,lo,z-.041);b=pt(x,hi,z-.041)
   c=pt(x-s*.31,Y,z-.22)
   foot=pt(x-s*.102,Y,f)
   root=[a,b,c]
   for j in range(3):
    m.f([root[j-1],root[j],foot],'fpost',[(0,0),(1,0),(.5,1)])
   bottom.extend([a,c,b])
   if i==1:top.extend([a,b]);continue
   sign=i-1;r=[a,b,end[i//2]] if not i else [b,a,end[i//2]]
   if pier:
    m.v[r[0]]=(x,sign*(h-.081),1.39)
    m.f(r,'fpost',[(.5,0),(.08,1),(.89,.94)])
   else:
    elbow=m.pts([(x,Y+.174*sign,2.928),(x-.103*s,Y-.148*sign,2.61),(x-.235*s,Y+.174*sign,2.90)])
    for j in range(3):m.f(join(r,elbow,j),'fpost')
    arms.append(elbow)
   top.append(b if not i else a)
  if not pier:
   for i in range(3):m.f(join(*arms,i),'fside',[(0,0),(0,1),(1,1),(1,0)])
  for a,b in [(0,1),(1,2),(2,3)]:
   deckface([end[0],top[a],top[b]] if a<2 else [end[1],top[a],top[b]])
  deckface([end[1],end[0],top[2]])
  for i in (1,4):deckface([bottom[i],bottom[i+1],bottom[i+2],bottom[i+3]],'fwood')
  sections.append(bottom)
 l,r=sections
 for i in (0,1):
  j=i*3+1
  deckface([l[j],r[j],r[j+3],l[j+3]],'fwood')
 for j,k,p in [(0,1,end[0]),(8,7,end[1])]:
  deckface([l[j],p,r[j],r[k],l[k]],'fwood')
 return m
