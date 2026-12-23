def surround(k,L,M,count=2):
 for i,(a,b) in enumerate(cycle(L)):
  n=count if i%2==0 else 1
  c=M[(i+1)%len(L)];d=M[i]
  quad(k,a,b,c,d,0,0,1 if n>1 else .17,1)
def tower():
 init()
 # battered slate foot
 w=4.025;d=3.73
 rim=[];last=[];sockets={}
 for i in range(4):
  z=[d,w,d,w][i];l=[w,d,w,d][i]-.29
  def f(x,h,q):return [(x,-z-q,h),(z+q,x,h),(-x,z+q,h),(-z-q,-x,h)][i]
  ft=[[(-2.6,1.035,'glass'),(0,2.14,'teal'),(2.6,1.035,'glass')],[(0,1.035,'glass')],[],[(0,1.035,'glass')]][i]
  R,B=wallface(f,-l,l,ft,lambda x:4.91,0,True)
  rim.append(R);last.append(B)
 step(0,d,1.17)
 cur=roundrect(4.20,3.9,5.036,.32)
 for i in range(4):
  a=last[i][1];b=last[(i+1)%4][0]
  for j in range(len(a)-1):quad('rock' if j!=4 else 'stone',a[j+1],b[j+1],b[j],a[j])
  k=i*2
  bridge('tar',rim[i],[cur[k],cur[k+1]],i%2)
  quad('iron',a[-1],b[-1],cur[(k+2)%8],cur[k+1])
 for x,z,k in [(4.248,5.192,'copper'),(4.2,5.32,'brass')]:
  B=roundrect(x,x-.30,z,.31)
  surround(k,B,cur);cur=B
 for level,h0,h1,w,r in [(0,5.32,11.61,2.9,3.2),(1,11.61,17.51,2,2.3)]:
  def sq(rad,z,b=.27):
   return roundrect(rad,rad,z,b,.066*sin((z-h0)*.66),.042*(z-h0)/(h1-h0))
  foot=sq(w+.15,h0)
  surround('deck',foot,cur);cur=foot
  for R,z,k in [(w+.17,h0+.16,'iron'),(w+.13,h0+.305,'oak'),(w+.094,h0+.415,'copper')]:
   B=sq(R,z);surround(k,B,cur);cur=B
  h2=h0+.415;h3=h1-.57;half=(h2+h3)/2
  # corner uprights rise as folds from the same surface as the woodwork
  rings=[]
  for Z,R in [(h2,w+.094),(half,w+.036),(h3,w+.119)]:
   S=sq(R,Z)
   B=[]
   for i in range(4):
    a,b=S[2*i:2*i+2]
    P=V(b)-V(a);U=P.normalized()
    N=V((U.y,-U.x,0))
    B+= [a,V(a)+U*.148,V(a)+U*.233-N*(R-w+.033),V(a)+P*.5-N*(R-w+.052),V(b)-U*.233-N*(R-w+.033),V(b)-U*.148,b]
   rings.append(B)
  for L in [rings[0]]:
   for i in range(4):
    for j in [1,2,3,4,5]:split_edge(L[7*i],L[7*i+6],L[7*i+j]) if j==1 else split_edge(L[7*i+j-1],L[7*i+6],L[7*i+j])
  for g,(A,B) in enumerate(edges(rings)):
   for j,(a,b) in enumerate(cycle(B)):
    m=j%7;l=(j+1)%28
    if m in (2,3):
     continue
    else:
     quad('tar' if m in (1,4) else 'post',a,A[j],A[l],b)
  cur=sq(w+.119,h3)
  for R,z,k in [(w+.19,h3+.177,'oak'),(r-.043,h1-.245,'iron'),(r,h1-.089,'copper'),(r-.052,h1,'brass')]:
   B=sq(R,z,.29)
   if level==0 and k=='oak':
    for j,(a,b) in enumerate(cycle(B)):
     u,v=cur[j],cur[(j+1)%8]
     if j%2==0:quad(k,a,b,v,u)
     else:sockets[1 if a[0]>0 else -1,1 if a[1]>0 else -1]=[a,b,v,u]
   else:surround(k,B,cur)
   cur=B
  for i in range(4):
   for j in range(1,6):
    L=rings[-1];a=i*7;split_edge(L[a+j-1],L[a+6],L[a+j])
  for i in range(4):
   def t(u,z,dr):
    r0=w+dr
    x,y=[(u,-r0),(r0,u),(-u,r0),(-r0,-u)][i]
    return V((x+.066*sin((z-h0)*.66),y+.042*(z-h0)/(h1-h0),z))
   # Four triangular plank panels set into the trestle. Chamfered
   # X braces share the cut edges of the boards and meet at a brass boss.
   ix=i*7
   K=[V(rings[z][ix+u]) for z,u in [(0,2),(0,3),(0,4),(1,4),(2,4),(2,3),(2,2),(1,2)]]
   N=[V((0,-1,0)),V((1,0,0)),V((0,1,0)),V((-1,0,0))][i]
   circ=lambda a,r,d:t(r*cos(a),half+r*sin(a),d)
   rim=[];bays=[]
   for j in range(4):
    P=K[2*j];Q=K[2*j+1];R=K[2*j-1]
    X=P+(R-P).normalized()*.227;Y=P+(Q-P).normalized()*.227
    split_edge(P,R,X);split_edge(P,Q,Y)
    lift=V((0,0,.104 if j<2 else -.104))
    f=P.lerp(X,.885)+N*.191+lift;g=P.lerp(Y,.885)+N*.191+lift
    a=-pi*.75+j*pi*.5
    A=circ(a-.325,.455,-.037);B=circ(a+.325,.455,-.037)
    C=circ(a-.295,.432,.148);D=circ(a+.295,.432,.148)
    E=circ(a+pi/4,.41,-.049)
    face('tar',[X,P,Y,g,f],[(0,1),(.49,.95),(1,.88),(.942,.02),(.08,.02)])
    quad('tar',X,A,C,f);quad('oak',f,C,D,g);quad('tar',g,D,B,Y)
    rim.extend([A,C,D,B,E])
    bays.append([X,Y,A,B,E,Q])
   for j,(L,M) in enumerate(cycle(bays)):
    def plank(P):
     def uv(p):
      u=(p-t(0,half,0)).dot(V((-N.y,N.x,0)))
      return (.5+u/(2*w-.56),1-(p.z-h2)/(h3-h2))
     U=[uv(p) for p in P]
     # each split side spans at most one tile
     if j%2==0:U=[((u)*2 if sum(p[0] for p in U)<2 else (1-u)*2,v*2 if j==2 else (1-v)*2) for u,v in U]
     else:U=[(2*u if j==3 else 2*(1-u),v*2 if sum(p[1] for p in U)<2 else 2*(1-v)) for u,v in U]
     face('plank',P,U)
    if level==1 and i==0 and j%2==1:
     # Tenoned wheel bearing emerging from a cutout in the centre of each panel.
     sign=1 if j==1 else -1
     start=V((.572*sign,-1.957,half))
     hole=[start+V((.084*sign*cos(z*pi/3+pi),0,.155*sign*sin(z*pi/3+pi))) for z in range(6)]
     mount=[L[4],L[3],L[1],L[5],M[0],M[2]]
     for n,(a,b) in enumerate(cycle(mount)):plank([a,b,hole[(n+1)%6],hole[n]])
     B=rod([(sign*.55,y,14.30) for y in [-2.284,-2.42,-3.12,-3.24,-3.35]],
      [(.129,.225),(.158,.257),(.149,.217),(.176,.24),(.153,.207)],6,['tar','oak','copper','rivet'],'star',dirs=(1,0,0),angle=pi if sign==1 else 0)[0]
     for n,(a,b) in enumerate(cycle(hole)):quad('iron',a,B[n],B[(n+1)%6],b)
    else:
     plank([L[1],L[5],L[4],L[3]])
     plank([L[5],M[0],M[2],L[4]])
   boss=[circ(-pi*.75+j*pi*.25,.368,.212) for j in range(8)]
   for j in range(4):
    a,b,c,d,e=rim[5*j:5*j+5]
    h=boss[2*j];h2p=boss[2*j+1];h3p=boss[(2*j+2)%8]
    face('copper',[a,b,h],[(0,1),(.28,.7),(.5,0)])
    face('copper',[b,c,h],[(.28,.7),(.72,.7),(.5,0)])
    face('copper',[c,d,h],[(.72,.7),(1,1),(.5,0)])
    quad('copper',d,e,h2p,h)
    quad('copper',e,rim[(j*5+5)%20],h3p,h2p)
   face('star',boss,[(.5+.5*cos(-pi*.75+a*pi/4),.5-.5*sin(-pi*.75+a*pi/4)) for a in range(8)])
 # open a socket in the top deck for the beacon
 x=-1.75;y=1.75
 top=ring(8,x,y,17.51,.169,offset=-pi*.75)
 tie('deck',cur,top,4)
 prev=top
 for z,r,k in [(17.78,.187,'copper'),(17.9,.134,'brass'),(19.24,.102,'post'),(19.37,.376,'copper'),(19.47,.403,'brass'),(20.08,.4,'lamp'),(20.168,.481,'iron'),(20.255,.49,'brass'),(20.545,.131,'copper'),(20.615,.09,'brass')]:
  A=ring(8,x,y,z,r,offset=-pi*.75)
  if k=='post':
   for i,(a,b) in enumerate(cycle(A)):quad(k,a,prev[i],prev[(i+1)%8],b)
  else:tie(k,A,prev,4)
  prev=A
 planar('brass',prev)
 for s in [-1,1]:
  for e in [-1,1]:
   L=V((s*5.6,e*4.9,-1.06));B=V((s*3.073-.049,e*3.069+.035,11.26))
   Z=[-1.06,.35,.57,.915,1.12,3.697,5.61,5.91,8.45,10.55,10.82,10.985]
   P=[L.lerp(B,(z-L.z)/(B.z-L.z))+V((s*.139,e*.124,0))*sin(pi*(z+1.06)/12.338) for z in Z]
   neck=rod(P,[.265,.29,.322,.307,.252,.223,.243,.243,.196,.202,.209,.191],7,
       ['tar','iron','copper','rivet','post','tar','rivet','post','tar','copper','iron'],div=2)[-1]
   # Find the rotation about the inclined post with the shortest joins.
   opt=[]
   for loop in [neck,inv(neck)]:
    for offset in range(7):
     U=loop[offset:]+loop[:offset]
     up=sockets[s,e];idx=[0,2,4,6,7]
     loss=sum((V(q)-U[idx[j]]).length for j,q in enumerate(up))
     opt.append((loss,U))
   U=min(opt,key=lambda a:a[0])[1]
   for j,(a,b) in enumerate(cycle(up)):
    V0=inv((U+U[:1])[idx[j]:idx[j+1]+1])
    face('iron',[a,b]+V0,[(0,0),(1,0)]+[(1-t,1) for t in lin(len(V0)-1)])
 export('winder',2800)
