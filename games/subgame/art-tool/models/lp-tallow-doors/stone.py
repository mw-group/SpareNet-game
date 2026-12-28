from build import *
def model(s):
 seal=s.key=='seal'
 s.part='hard'
 n=6 if seal else 8
 def loop(z,r,b=.15):
  if seal:return [(r*sin(a),r*cos(a),z) for a in angles(6)]
  return [(x*r,y*r,z) for x,y in [(-1+b,1),(1-b,1),(1,1-b),(1,-1+b),(1-b,-1),(-1+b,-1),(-1,-1+b),(-1,1-b)]]
 def course(p,q,style,u=.0,t=1):
  # Pale hand chipped edge and dark return on the underside of the molding
  tile,y,z=style
  for i,j in edges(n):
   l,r=u,t
   if seal and tile=='marble' and y==.478:l,r=.334,.67
   if not seal and i%2:
    if tile=='shaft':s.quad(p[i],p[j],q[j],q[i],'marble',.68,.202,.843,.023);continue
    l,r=.09,.33
   if tile=='marble' and .47<y<.51 and not seal:
    if not i%2:
     s.quad(p[i],p[j],q[j],q[i],tile,.018,y,.982,z)
     continue
   s.quad(p[i],p[j],q[j],q[i],tile,l,y,r,z)
 def stack(profile):
  prev=None
  for z,r,*tag in profile:
   row=loop(z,r)
   if prev:course(prev,row,tag)
   prev=row
  return prev
 if seal:
  profile=[
   (0,.516),(.035,.56,'marble',.958,.919),(.121,.56,'marble',.932,.786),(.153,.519,'marble',.779,.732),
   (.153,.463,'rock',.7,.14),(.18,.441,'marble',.708,.681),(.255,.441,'marble',.682,.533),
   (.276,.41,'marble',.035,.0),(.291,.255,'rock',.95,.08),
   (.367,.195,'marble',.936,.789),(.4,.171,'marble',.78,.73),(.61,.16,'marble',.478,.271),
   (.654,.193,'marble',.778,.73),(.682,.238,'marble',.224,.041),(.72,.244,'marble',.043,0),(.767,.258,'marble',.94,.798),(.8,.242,'marble',.786,.735)]
 else:
  profile=[
   (0,.60),(.044,.65,'marble',.945,.882),(.227,.65,'marble',.926,.781),(.267,.604,'marble',.774,.724),
   (.272,.555,'rock',.75,.13),(.301,.57,'marble',.515,.46),(.374,.57,'marble',.221,.04),(.406,.537,'marble',.042,.008),
   (.458,.491,'marble',.95,.802),(.496,.513,'marble',.516,.479),(.547,.506,'marble',.202,.031),(.589,.443,'marble',.041,.001),
   (.633,.423,'rock',.81,.19),(2.689,.397,'shaft',.998,.002),(2.749,.454,'marble',.954,.843),
   (2.798,.47,'marble',.788,.743),(2.858,.46,'marble',.224,.087),(2.928,.513,'marble',.934,.783),(3.021,.512,'marble',.958,.815)]
 s.cap(loop(*profile[0]),'rock')
 lip=stack(profile)
 # The drapery is a continuous U profile, shared with the stone at the underside.
 N=n*6
 lens=[.232,.291,.194,.306,.238,.28] if seal else [.561,.383,.467,.292,.518,.435,.356,.494]
 top= .8 if seal else 3.212
 scale=.536 if seal else 1
 rr=[.256,.276,.30,.322,.311,.315,.28] if seal else [.543,.561,.602,.644,.631,.635,.604]
 def fold(i,j):
  seq=i//6
  t=i%6
  h=[.0,.162,.937,1,.938,.184][t]
  # swells at the tip, narrows at the neck
  u=[.0,.302,.414,.5,.589,.701][t]
  if t!=0:
   u=.5+(u-.5)*[.96,1.,1.02,1.10,.86,.98,1][j]
   u+=sin(seq*3.31+j*.53)*.034
  r=rr[j]-([.006,.004,.011,.026,.012,.012,.016][j]*(1-h))*scale+scale*.007*sin(i*1.3+j*.78)
  if seal:
   a=tau*(seq+u+.05)/6
   x=r*sin(a);y=r*cos(a)
   z0=.842
  else:
   a=seq//2
   L=(u+seq%2-1)
   X=(.83*L+.155*L**3)*r
   Y=rr[j] if j in (0,6) else (1-.021*L**6)*r
   x=X*cos(a*pi*.5)+Y*sin(a*pi*.5)
   y=Y*cos(a*pi*.5)-X*sin(a*pi*.5)
   z0=top
  dz=lens[seq]-.218*scale
  H=([.035,.21,.224,.18,.134,.064,.009] if seal else [.204,.22,.224,.18,.134,.064,.009])[j]*scale
  dz=(dz+(.037 if seal else .0))*[0,.79,1,.973,.64,.22,0][j]
  z=z0-H-h*dz +.0095*scale*sin(seq*4.73+j*.28+i*.93)
  if not seal and j in [0,6]:z=z0-H
  return (x,y,z)
 hems=[[fold(i,j) for i in range(N)] for j in range(7)]
 def adapter(P,Q,ns,tile,y,z,offset=0):
  for i,j in edges(len(P)):
   # split down center to avoid concave fan triangles
   B=[Q[(i*ns+k+offset)%len(Q)] for k in range(ns+1)]
   for k in range(ns):
    m=0 if k<ns//2 else 1
    f=[P[i if not m else j],B[k],B[k+1]]
    s.face(f,[uv(tile,m,y),uv(tile,k/ns,z),uv(tile,(k+1)/ns,z)])
   s.face([P[i],P[j],B[ns//2]],[uv(tile,0,y),uv(tile,1,y),uv(tile,.5,z)])
 def lipbridge(P,Q):
  # subdivided straight edges except for the corner bevels
  if seal:adapter(P,Q,6,'tear',.95,.91)
  else:
   for a in range(4):
    faces=[P[2*a],P[2*a+1],P[(2*a+2)%8]]
    row=[Q[(12*a+k)%48] for k in range(13)]
    for k in range(12):
     ix=0 if k<6 else 1
     s.face([faces[ix],row[k],row[k+1]],[uv('rock',ix,.1),uv('rock',k/12,.87),uv('rock',(k+1)/12,.87)])
    s.face([faces[0],faces[1],row[6]],[uv('rock',0,.1),uv('rock',1,.1),uv('rock',.5,.87)])
    s.face([faces[1],faces[2],row[12]],[uv('rock',.1,.1),uv('rock',.9,.1),uv('rock',.5,.87)])
 s.part='soft' if seal else 'hard'
 lipbridge(lip,hems[0])
 s.part='soft'
 levels=[.10,.57,.963,.843,.54,.193,.07]
 for j,(P,Q) in enumerate(zip(hems,hems[1:])):
  # Custom u spacing keeps a bright center to every pendant
  for i,k in edges(N):
   a,b=[.0,.114,.231,.502,.781,.884,1][i%6:i%6+2]
   s.quad(P[i],P[k],Q[k],Q[i],'tear',a,levels[j],b,levels[j+1])
 if seal:
  # A slumping pillar candle with a pooled, dished crown
  R=[]
  for j,(r,z) in enumerate([(.206,.852),(.178,.887),(.169,1.014),(.171,1.248),(.145,1.293),(.093,1.273),(.042,1.233)]):
   seq=[]
   for a in angles(12,.1):
    t=r+.009*sin(5*a+.5*j)+.005*cos(3*a+.7)
    Z=z+(.013*sin(4*a+2)+.009*cos(a-.8))*min(1,j*.8)
    seq.append((t*sin(a)-.004*j,t*cos(a),Z))
   R.append(seq)
  for i,j in edges(12):
   for k in range(3):
    s.face([R[0][i if k<2 else j],hems[6][3*i+k],hems[6][(3*i+k+1)%36]], [uv('honey',.09+.067*(i+(k==2)),.888),uv('honey',.09+.067*(i+k/3),.95),uv('honey',.09+.067*(i+(k+1)/3),.95)])
   s.face([R[0][i],R[0][j],hems[6][(3*i+2)%36]],[uv('honey',.09+.067*i,.888),uv('honey',.09+.067*(i+1),.888),uv('honey',.09+.067*(i+2/3),.95)])
  s.loft(R[:5],[('candle',1,.91),('candle',.91,.59),('candle',.59,.075),('candle',.075,.01)],2)
  m=lambda x,y,z:((x+.02)/.332+.5,.5-y/.332)
  for P,Q in zip(R[4:],R[5:]):
   for i,k in edges(12):s.panel([P[i],P[k],Q[k],Q[i]],'well',m)
  s.panel(R[-1],'well',m)
 else:
  s.part='hard'
  rim=[(3.221,.622),(3.253,.65,'marble',.786,.754),(3.36,.65,'marble',.212,.034),(3.4,.61,'marble',.034,.001)]
  lipbridge(loop(*rim[0]),hems[-1])
  head=stack(rim)
  s.panel(head,'rock',lambda x,y,z:(.5+x/1.26,.5-y/1.26))
