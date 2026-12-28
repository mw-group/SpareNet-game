mark('helmet')
# Helmet meridians. Three narrow crown paths create the central yellow fin.
# section from nape to forward chin spoiler then recessed edging
h=[]
for j,(y,z,rx,rz,lift,lean) in enumerate([
 (-.019,1.589,.065,.064,.003,.007),
 (-.052,1.591,.110,.103,.017,.013),
 (-.113,1.590,.143,.133,.025,.023),
 (-.195,1.585,.155,.149,.018,.031),
 (-.26,1.575,.148,.144,.013,.023),
 (-.317,1.566,.134,.118,.009,.006),
 (-.357,1.562,.115,.095,.0,-.006),
 (-.349,1.563,.109,.087,.0,-.006),
 (-.335,1.566,.102,.080,.0,-.005)]):
 r=[]
 for k in range(24):
  t= (k if k<=12 else 24-k)
  a=math.radians([0,6.2,12,31,49,64,80,98,116,135,153,167,180][t])
  X=rx*sp(sin(a),.88 if j<5 else .78)*(1 if k<=12 else -1)
  Z=z+rz*sp(cos(a),.93 if j<5 else .78)
  Y=y+lean*cos(a)
  if j<6 and t<2:
   Z+=lift*(1 if t==0 else .88)
   Y+=[0,.031,.013,0,0,0][j]
  if j>=5:
   Y+=([.017,.064,.083,.075][j-5])*sin(a)**2
   Y-=[.008,.024,.024,.021][j-5]*max(0,-cos(a))**3
   if t>=9: Z+=.012*(t-9)/3
   if t>=8 and t<=11:X*=1.045
  if j==8 and t==4: Z-=.0045

  if j==3 and t==0:Z=1.7529296875
  if j in (2,3) and t>8: Z-=.012
  r.append(pt((X,Y,Z),D))
 h.append(r)
loft('helmet',h,(345,184),[0,27,59,95,123,150,170,175,184],caps='',cs=43,skip=lambda j,k: j in (2,3) and 10<=k<14)
# smoothly rounded nape
pole=pt((0,-.008,1.59),D)
tile('helmeta',66,66)
for k,i in enumerate(h[0]):
 def uvn(k):return (.5+.49*sin(k*pi/12),.5+.49*cos(k*pi/12))
 quad('helmeta',[i,h[0][(k+1)%24],pole],[uvn(k),uvn(k+1),(.5,.5)],'helmetend')
# neck terminates at the lower rim rather than passing inside
ns=[h[j][k] for j,k in [(4,12),(4,11),(4,10),(3,10),(2,10),(2,11),(2,12),(2,13),(2,14),(3,14),(4,14),(4,13)]]
for i in ns:mov(i,z=.009)
for k,i in enumerate(R[-1]):
 a=k*math.pi/6
 setv(i,.069*sin(a),-.162-.086*cos(a),1.43-.011*cos(a))
loft('neck',[R[-1],ns],(164,33))
mark('face')
# the face tessellates the aperture with a 6x6 grid (creased upper lip of eye socket, tapering jaw)
prev=h[-1]
# map 24 loop to boundary of array 7 x 7, top row corresponds to k -3...3
rows=[]
for j in range(7):
 row=[]
 for i in range(7):
  if j==0:id=prev[i-3]
  elif i==0:id=prev[-3-j]
  elif i==6:id=prev[3+j]
  elif j==6:id=prev[15-i]
  else:
   x=[.022,.023,.02,.0095,.018][j-1] if abs(i-3)==1 else [.059,.061,.061,.056,.046][j-1]
   if i==3:x=0
   z=[1.622,1.598,1.572,1.55,1.525][j-1]
   y=[-.33,-.346,-.351,-.354,-.348][j-1]+x*x*5.5
   if i==3:y-=[0,.001,.002,.010,.001][j-1]
   if j==5:z+=x*.18
   id=pt((x*(1 if i>3 else -1),y,z),D)
  row.append(id)
 rows.append(row)
tile('face',220,181)
for j in range(1,6):
 for i in range(6):
  r=[rows[j][i],rows[j][i+1],rows[j+1][i+1],rows[j+1][i]]
  quad('face',r,[(.5+V[v][0]/.216,(V[v][2]-1.48)/.18) for v in r])
# bang roots share the entire upper rim with the face and the helmet
for j,pts in enumerate([
 [(-.055,-.343,1.623,.014),(-.074,-.345,1.607,.014),(-.073,-.334,1.584,.009)],
 [(.005,-.36,1.625,.016),(-.026,-.373,1.613,.013),(-.055,-.376,1.608,.009)],
 [(.043,-.354,1.622,.016),(.068,-.345,1.609,.014),(.078,-.326,1.582,.009)]]):
 k=j*2
 rr=[[rows[0][k+2],rows[0][k+1],rows[0][k],rows[1][k],rows[1][k+1],rows[1][k+2]]]
 for i,(x,y,z,r) in enumerate(pts):
  d=Vector(pts[min(2,i+1)][:3])-Vector(pts[max(0,i-1)][:3])
  u=d.cross(Vector((0,1,0))).normalized()*r
  rr.append(ring((x,y,z),u,(0,-min(r,.012),0),6,D,0 if j!=1 else 1))
 loft('lock'+str(j),rr,(49,74),[0,30,58,86],tag='lock',caps='b',cs=10)
