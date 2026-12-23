def boxring(x,y,z,c=0,d=0):return [(c-x,d-y,z),(c+x,d-y,z),(c+x,d+y,z),(c-x,d+y,z)]
def farhouse(long):
 init()
 w=5.03 if long else 3.63;d=2.73 if long else 2.63
 E=w+.3;D=d+.526;pk=5.33 if long else 5.12
 name='b' if long else 'a'
 x=-1.75 if long else -1.26
 ch=[w-.38] if not long else [-w+.38,w-.38]
 L=boxring(w,d,-1);A=boxring(w,d,2.57);B=boxring(E,D,2.51)
 planar('farrock',L)
 foot=boxring(w,d,.0)
 tie(('farrock',0,.8,1,1),foot,L,4)
 for i in [0,2]:
  key=('f' if i==0 else 'r')+name
  if i==0 and not long:
   # threshold attached to the door bay
   l=(x-.842,-d,0);r=(x+.842,-d,0)
   S=[l,r,(r[0],-d,.14),(l[0],-d,.14)]
   T=[(u,-d-.789,h) for u,v,h in S]
   tie('farrock',S,T,4);planar('farrock',T,0,2)
   W=[foot[0],S[0],S[3],S[2],S[1],foot[1],A[1],A[0]]
   face(key,W,[(.5+u/(2*w),1-h/2.57) for u,v,h in W])
   split_edge(foot[0],foot[1],l);split_edge(l,foot[1],r)
  else:quad(key,A[i],A[i+1],foot[i+1],foot[i])
  quad(('farbeam',0,.65,1,1),A[i],A[i+1],B[i+1],B[i])
 for s,j in [(-1,3),(1,1)]:
  sides=[A[j],A[(j+1)%4],foot[(j+1)%4],foot[j]]
  def end(P):face('end',P,[(.5-s*y/(2*d),1-z/4.81) for x,y,z in P])
  if s==1:
   Q=[(w,-.54,0),(w,1.512,0),(w,1.12,.92),(w,-.08,.92)]
   T=[(x+.608,y,z) for x,y,z in Q]
   tie(('farbeam',.1,.63,.87,.96),T,Q,4);planar(('farbeam',.0,.53,1,.91),T,1,2)
   end([foot[1],Q[0],Q[3],Q[2],Q[1],foot[2],A[2],A[1]])
   split_edge(foot[1],foot[2],Q[0]);split_edge(Q[0],foot[2],Q[1])
  else:end(sides)
 xs=sorted([-E,0,E]+[x+f for x in ch for f in [-.401,.401]])
 z=lambda x:pk-(.342 if long else .21)*(1-(x/E)**2)
 rings=[]
 for i,x in enumerate(xs):
  e=(abs(x)/E)**2
  t=(2.597+.099*e) if e<1 else 2.51
  rings.append([(x,-D,t),(x,-.455,z(x)-.393),(x,0,z(x)),(x,.455,z(x)-.393),(x,D,t)])
 for i,(R,S) in enumerate(edges(rings)):
  hole=any(abs((xs[i]+xs[i+1])*.5-c)<.08 for c in ch)
  for j in range(4):
   if hole and j in (1,2):continue
   uv=[1,.181,0,.181,1]
   quad('tiles',R[j],S[j],S[j+1],R[j+1],(xs[i]+E)/(2*E),uv[j],(xs[i+1]+E)/(2*E),uv[j+1])
  if hole:
   center=(xs[i]+xs[i+1])*.5
   a=[R[1],S[1],S[2],S[3],R[3],R[2]]
   C=boxring(.392,.43,pk+.63,center);D1=boxring(.209,.21,pk+.996,center)
   for j,plist in enumerate([[0,1],[1,2,3],[3,4],[4,5,0]]):
    p=[a[k] for k in plist]
    face('tree',[C[j],C[(j+1)%4]]+inv(p),[(0,0),(1,0)]+[(1-u,1 if u!=.5 else .69) for u in lin(len(p)-1)])
   tie(('farbeam',0,0,1,.5),D1,C);planar('farbeam',D1)
 for side,j in [(0,0),(4,2)]:
  planar(('tiles',0,.914,1,1),[r[side] for r in rings],0,2)
 for P,ii in [(rings[0],(0,3)),(rings[-1],(1,2))]:
  T=[A[ii[0]]]+P+[A[ii[1]]]
  face('end',T,[(.5+y/(2*D),max(.0,1-h/5.18)) for x,y,h in T])
 export('house-'+name+'-far',140 if long else 130)
def farwheel():
 init()
 # Closed annulus with lenticular spokes and integral boss.
 def R(n,r,y,offset):return [(r*cos(a+offset),y,r*sin(a+offset)) for a in [2*pi*j/n for j in range(n)]]
 outer=[(.99*x,y,z*1.033) for x,y,z in R(10,2.812,0,0)]
 def inner(y):
  return [(r*cos(ang*pi/180),y,r*sin(ang*pi/180)) for ang,r in [(5,2.34),(74,2.499),(145,2.49),(215,2.49),(286,2.499),(355,2.34)]]
 A=inner(-.184);B=inner(.184)
 def iron(P):
  face('wheel',P,[(.5+x*.484/2.812,.5-z*.484/2.812) for x,y,z in P])
 for L in [A,B]:
  i=0;j=0
  while i<10 or j<6:
   a=outer[i%10];b=L[j%6]
   if (i+1)/10 < [.208,.402,.596,.794,.986,1.014,1.5][j]:
    i+=1;iron([a,b,outer[i%10]])
   else:
    j+=1;iron([a,b,L[j%6]])
 H=R(6,.53,0,pi/6);tips=[]
 for i in range(6):
  # Stop each tapered tip just inside the corresponding chord of the rim.
  P=V(A[i]);Q=V(A[i-1])
  normal=V((P.z-Q.z,0,Q.x-P.x)).normalized()
  r=V((cos(i*pi/3),0,sin(i*pi/3)))
  tips.append(r*(P.dot(normal)/r.dot(normal)-.025))
 for i in range(6):
  if i:quad(('wheel',0,.04,.09,.491),A[i-1],A[i],B[i],B[i-1])
  for e,L in [(-1,A),(1,B)]:
   C=(0,e*.20,0)
   if i:
    for P in [H[i-1],H[i]]:
     face('wheel',[C,P,tips[i]],[(.5,.5),(.5+P[0]/5.8,.5-P[2]/5.8),(.5+tips[i][0]/5.8,.5-tips[i][2]/5.8)])
   else:
    face('wheel',[C,H[-1],L[-1]],[(.5,.5),(.577,.55),(.87,.55)])
    face('wheel',[C,H[0],L[0]],[(.5,.5),(.577,.45),(.87,.45)])
    face('wheel',[C,L[-1],L[0]],[(.5,.5),(.87,.55),(.87,.45)])
  if i==0:
   for j in [-1,0]:face('farbeam',[H[j],A[j],B[j]],[(0,0),(1,.1),(1,1)])
 export('wheel-far',70)
def farwinder():
 init()
 A=boxring(4.043,3.715,-1.02)
 planar('farrock',A)
 for w,d,z,k in [(4.04,3.73,0,('farrock',0,.8,1,1)),(4.04,3.73,5.065,'stone1'),(4.23,3.94,5.32,'farcu'),(2.99,2.99,5.32,'farbeam'),(2.97,2.97,11.263,'tower')]:
  B=boxring(w,d,z)
  for j,(a,b) in enumerate(cycle(B)):
   key=['stone1','stone2','stone3','stone2'][j] if k=='stone1' else k
   quad(('farcu',0,.3,1,1) if key=='farcu' else key,a,b,A[(j+1)%4],A[j])
  A=B
 B=roundrect(3.193,3.193,11.61,.334)
 for i,(a,b) in enumerate(cycle(A)):
  j=2*i;quad(('farcu',0,.3,1,1),a,b,B[j+1],B[j])
  # sloping posts socketed directly into the four corners
  s,t=[(-1,-1),(1,-1),(1,1),(-1,1)][i]
  lo=ring(5,s*5.60,t*4.894,-1.027,.274,offset=pi*(i/2-.526))
  top=[B[j],B[j-1],a]
  # regularize bottom to follow the triangular socket's winding
  O=np.mean(top,0)
  ang=np.arctan2(np.array(top)[:,1]-O[1],np.array(top)[:,0]-O[0]);ang=np.unwrap(ang)
  lo=ring(5,s*5.60,t*4.894,-1.027,.274,offset=ang[0])
  if ang[1]<ang[0]:lo=[lo[0]]+inv(lo[1:])
  mid=[(s*4.428+(x-O[0])*1.18,t*4.025+(y-O[1])*1.18,5.314) for x,y,z in top]
  for k,(p,q) in enumerate(cycle(top)):quad('farbeam',p,mid[k],mid[(k+1)%3],q)
  top=mid
  for k,seq in enumerate([[0,1,2],[2,3],[3,4,0]]):
   P=[lo[h] for h in seq]
   face('farbeam',[top[k],top[(k+1)%3]]+inv(P),[(0,0),(0,1)]+[(1,1-u) for u in lin(len(P)-1)])
  planar('farbeam',lo)
 A=boxring(2.115,2.11,11.61)
 for j,(a,b) in enumerate(cycle(A)):
  quad('farbeam',a,b,B[2*j+1],B[2*j]);face('farbeam',[a,B[2*j],B[2*j-1]],[(0,0),(1,0),(1,1)])
 for w,z,k in [(2.071,17.19,'tower2'),(2.305,17.51,'farcu')]:
  B=boxring(w,w,z);tie(("farcu",0,.28,1,1) if k=="farcu" else k,B,A,4);A=B
 for w,z,k in [(.145,17.51,'farbeam'),(.13,19.248,'farbeam'),(.417,19.421,'farcu'),(.419,20.234,('farcu',.08,.04,.9,.24)),(.11,20.57,'farcu')]:
  B=boxring(w,w,z,-1.75,1.75);tie(k,B,A,4);A=B
 planar('farcu',A)
 export('winder-far',190)
def farpump():
 init()
 L=boxring(1.671,2.811,-.5,0,-.126);A=boxring(1.685,2.811,.908,0,-.126)
 planar('farrock',L);tie(('farrock',0,.0,1,.74),A,L,4)
 # Hexagonal boiler with a painted outlet
 def boiler(z,r):return ring(6,0,-1.51,z,r,offset=-2*pi/3)
 B=boiler(.908,1.12)
 W=boiler(2.50,1.163);T=[(0,-1.51,3.03)]*6
 B[0]=(-.55,-2.604,.908);B[1]=(.55,-2.604,.908)
 W[0]=(-.50,-2.645,2.43);W[1]=(.50,-2.645,2.43)
 for i,(a,b) in enumerate(cycle(W)):
  j=(i+1)%6
  key='kettle' if i in [5,0,1] else ('kettle',.0,.04,.324,.973)
  if i in (5,0,1):u,v=[(0,.264),(.264,.736),(.736,1)][(i+1)%6]
  else:u,v=0,1
  quad(key,a,b,B[j],B[i],u,.32,v,1)
  face(key,[a,b,T[i]],[(u,.32),(v,.32),(.5,0)])
 C=boxring(.521,.52,.908,0,1.9);D=boxring(.494,.504,2.18,0,1.9)
 tie(('farcu',0,.28,1,1),D,C,4);planar('farrock',D)
 # deck laid out around both sockets and the timber legs
 p=(1.685,-.21,.908);q=(-1.685,-.21,.908)
 j=(1.685,.418,.908);k=(-1.685,.418,.908)
 split_edge(A[1],A[2],p);split_edge(p,A[2],j)
 split_edge(A[3],A[0],q);split_edge(A[3],q,k)
 for R,O,indices in [(B,[A[0],A[1],p,q],[0,1,3,4,6]),(C,[k,j,A[2],A[3]],[0,1,2,3,4])]:
  for i,(a,b) in enumerate(cycle(O)):planar('farrock',[a,b]+[R[t%len(R)] for t in range(indices[i+1],indices[i]-1,-1)])
 # tapering A frame
 a=(0,-.21,.908);b=(0,.418,.908);top=[]
 for s in (-1,1):
  X=boxring(.159,.154,.908,.73*s,.1);Y=boxring(.162,.145,4.114,.239*s,.1)
  O=[q,a,b,k] if s<0 else [a,p,j,b]
  tie('farrock',O,X,4);tie('farbeam',Y,X,4);top.append(Y)
 split_edge(p,q,a);split_edge(j,k,b)
 X,Y=top;quad('farbeam',X[1],X[2],Y[3],Y[0])
 prev=[X[0],X[1],Y[0],Y[1],Y[2],Y[3],X[2],X[3]]
 cap=boxring(.417,.143,4.413,0,.1)
 for i,seq in enumerate([[0,1,2,3],[3,4],[4,5,6,7],[7,0]]):
  face('farcu',[cap[i],cap[(i+1)%4]]+[prev[j] for j in inv(seq)],[(0,0),(1,0)]+[(1-t,1) for t in lin(len(seq)-1)])
 planar('farcu',cap)
 export('pump-far',110)
def distant():
 farhouse(False);farhouse(True);farwinder();farwheel();farpump()
