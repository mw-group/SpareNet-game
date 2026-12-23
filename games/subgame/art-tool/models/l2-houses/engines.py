def wheel():
 init()
 def C(n,r,y,phi=0):
  return [(r*cos(phi+i*2*pi/n),y,r*sin(phi+i*2*pi/n)) for i in range(n)]
 # rim and mortises, side grooves flanking the hemp cable
 loops=[C(18,r,y,-pi/18) for r,y in [(2.295,-.125),(2.414,-.185),(2.736,-.17),(2.79,-.03),(2.714,.152),(2.298,.135)]]
 for i,(A,B) in enumerate(edges(loops)):
  tie(['brass','rivet','iron','rope','rivet'][i],B,A,6)
 for i,(a,b) in enumerate(cycle(loops[-1])):
  if i%3:quad('iron',a,b,loops[0][(i+1)%18],loops[0][i])
 hub=[C(12,r,y,-pi/12) for r,y in [(.461,-.2),(.558,-.121),(.537,.2)]]
 tie('copper',hub[1],hub[0],3)
 for B in [hub[0],hub[2]]:face('star',B,[(.5+x*.494/(.461 if B==hub[0] else .537),.5-z*.494/(.461 if B==hub[0] else .537)) for x,y,z in B])
 for i in range(1,12,2):quad('copper',hub[1][i],hub[1][(i+1)%12],hub[2][(i+1)%12],hub[2][i])
 for i in range(6):
  a=i*pi/3
  def section(r,t,w,b):
   u=V((cos(a),0,sin(a)));v=V((-sin(a),0,cos(a)))
   return [u*r+v*(t+j*w)+V((0,s*b,0)) for j,s in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  L=[[hub[1][i*2],hub[1][i*2+1],hub[2][i*2+1],hub[2][i*2]],
      section(1.29,.202,.157,.082),section(1.983,.139,.171,.092),
      [loops[0][3*i],loops[0][3*i+1],loops[-1][3*i+1],loops[-1][3*i]]]
  for j,(A,B) in enumerate(edges(L)):
   for h,(u,v) in enumerate(cycle(A)):
    quad('tar' if h%2 else ('oak' if j<2 else 'copper'),u,B[h],B[(h+1)%4],v)
 export('wheel',420)
def pump():
 init()
 # Base has integral sockets for the turned vessels.
 corners=[roundrect(w,d,z,b) for w,d,z,b in [(1.62,2.64,-.5,.34),(1.697,2.694,.52,.29),(1.704,2.703,.748,.265),(1.622,2.614,.899,.277)]]
 for i,(A,B) in enumerate(edges(corners)):
  for j,(a,b) in enumerate(cycle(B)):
   k=['stone','base','rock'][i]
   quad(k,a,b,A[(j+1)%8],A[j],0,.15 if i==0 else 0,1 if j%2==0 else .23,.72 if i==0 else 1)
 a=corners[-1];p,q=(1.622,-.18,.899),(-1.622,-.18,.899)
 h,g=(1.622,.417,.899),(-1.622,.417,.899)
 split_edge(a[2],a[3],p);split_edge(p,a[3],h)
 split_edge(a[6],a[7],q);split_edge(a[6],q,g)
 def deck(rim,L):
  n=len(L);indices=([0,n//4,n//4+1,n//2,n*3//4,n-1,n] if n==16 else [0,2,4,5,6,7,8])
  for i,(b,c) in enumerate(cycle(rim)):
   z=[b,c]+[L[j%n] for j in range(indices[i+1],indices[i]-1,-1)]
   planar('slate',z)
 n=16
 # boiler plates, two strong hoops, domed shoulder and flanged neck
 profiles=[(.899,.965),(.997,1.053),(1.135,1.069),(1.414,1.106),(1.465,1.161),(1.566,1.151),(1.612,1.101),(2.112,1.105),(2.145,1.166),(2.263,1.158),(2.30,1.083),(2.553,1.012),(2.748,.824),(2.818,.542),(2.899,.464),(2.988,.488),(3.016,.321)]
 rings=[ring(n,0,-1.5,z,r,offset=-3*pi/4) for z,r in profiles]
 deck([a[0],a[1],a[2],p,q,a[7]],rings[0])
 for i,(A,B) in enumerate(edges(rings)):
  if i==14:continue
  if i==13:B=rings[15]
  k=['iron','rivet','copper','iron','brass','iron','copper','iron','brass','iron','copper','copper','copper','iron','brass','iron'][i]
  for j,(u,v) in enumerate(cycle(B)):
   if 5<=i<=6 and j in (1,2):continue
   if k=='copper':
    bottom,top={2:(.99,.55),6:(.98,.02),10:(.98,.64),11:(.64,.36),12:(.36,0)}[i]
   else:bottom,top=1,0
   t=j%4/4
   if j//4%2:t=1-t;end=t-.25
   else:end=t+.25
   quad(k,u,v,A[(j+1)%n],A[j],t,top,end,bottom)
 planar('deep',rings[-1])
 # discharge pipe emerging from the cutout in the boiler
 boundary=[rings[i][j] for i,j in [(7,3),(7,2),(7,1),(6,1),(5,1),(5,2),(5,3),(6,3)]]
 paths=[(0,-2.65,1.853),(0,-2.821,1.859),(0,-2.945,1.742),(0,-2.985,1.51),(0,-3,.681),(0,-3,.561),(0,-3,.401),(0,-3,.405),(0,-3,.546)]
 rings2=rod(paths[:7],[.212,.194,.174,.154,.162,.201,.207],8,['brass',('pot',0,0,1,1),('pot',0,0,1,1),('copper',.1,.22,.9,.83),'iron','brass'],angle=pi/4,dirs=(1,0,0),div=2)
 S=inv(ring(8,0,-3,.401,.116,offset=0))
 T=inv(ring(8,0,-3,.531,.116,offset=0))
 tie('iron',rings2[-1],S,3);tie('deep',S,T,3);planar('deep',T)
 tie('iron',boundary,rings2[0],2)
 # rear cylinder
 CY=[(.899,.564,'iron'),(1.021,.595,'rivet'),(1.116,.488,'brass'),(1.965,.475,'iron'),(2.034,.582,'copper'),(2.161,.584,'rivet'),(2.208,.268,'brass'),(2.211,.124,'iron')]
 prev=None
 for z,r,k in CY:
  R=ring(8,0,1.9,z,r,offset=-3*pi/4)
  if prev is None:deck([g,h,a[3],a[4],a[5],a[6]],R)
  elif k=='iron' and r==.475:
   for i,(u,v) in enumerate(cycle(R)):
    quad(('copper',.02,.12,.87,.91),u,v,prev[(i+1)%8],prev[i],i%2/2,0,(i%2+1)/2,1)
  else:tie(k,R,prev,3)
  prev=R
 planar('deep',prev)
 # socketed A-frame with bell metal shoes, chamfered rectangular profile
 for s in [1,-1]:
  loop=None
  for z,r,y,k in [(.899,.222,.208,None),(1.09,.223,.207,'iron'),(1.23,.19,.168,'copper'),(2.67,.158,.146,'oak'),(3.67,.136,.148,'post'),(3.82,.145,.171,'rivet'),(4.035,.136,.159,'tar'),(4.192,.103,.118,'copper')]:
   x=s*(.27+.484*(4.325-z)/3.426+.042*sin((z-.9)*1.76))
   L=roundrect(r,y,z,.052,x,.101)
   if k==None:
    off=[(0,-.18,.899),p,h,(0,.417,.899)] if s==1 else [q,(0,-.18,.899),(0,.417,.899),g]
    for j in range(4):
     planar('rock',[off[j],off[(j+1)%4],L[(2*j+2)%8],L[2*j+1],L[2*j]])
   elif k in ['oak','post','tar']:
    for i,(u,v) in enumerate(cycle(L)):quad(k,u,loop[i],loop[(i+1)%8],v)
   else:course(k,L,loop)
   loop=L
  planar('brass',loop)
 split_edge(p,q,(0,-.18,.899));split_edge(g,h,(0,.417,.899))
 rod([(x,.1,4.30) for x in [-.505,-.437,-.392,.393,.439,.504]],[.131,.152,.106,.106,.152,.131],8,['copper','brass','iron','brass','copper'],'star','star')
 export('pump',1200)
def beam():
 init()
 # Swept section with the weight concentrated over the hinge
 A=[]
 for y,z,w,h in [(-1.796,.019,.102,.097),(-1.673,.018,.15,.164),(-1.53,.035,.15,.178),(-1.36,.04,.128,.156),(-.17,.013,.15,.33),(.18,.012,.15,.344),(.273,.02,.131,.301),(1.345,.003,.123,.148),(1.536,.024,.136,.168),(1.714,.022,.15,.226),(1.888,-.018,.15,.221),(1.994,-.092,.116,.125)]:
  A.append([(x,y,z+b) for x,b,_ in roundrect(w,h,0,.048)])
 for i,(a,b) in enumerate(edges(A)):
  for j,(u,v) in enumerate(cycle(a)):
   if i in (1,9) and j==0:continue
   if i in (1,4,7,9):quad('iron' if i!=4 else 'rivet',u,v,b[(j+1)%8],b[j])
   else:quad('tar' if j==0 else 'oak',u,b[j],b[(j+1)%8],v)
 for L in [A[0],A[-1]]:planar('tar',L,0,2)
 for i,y,z in [(1,-1.6,-1.5),(9,1.8,-2.3)]:
  B=[A[i][0],A[i][1],A[i+1][1],A[i+1][0]]
  C=ring(5,0,y,-.331,.077,offset=-pi*.75);D=ring(5,0,y,z+.123,.064,offset=-pi*.75);E=ring(5,0,y,z,.076,offset=-pi*.75)
  for j in range(4):quad('brass',B[j],B[(j+1)%4],C[j+1],C[j])
  face('brass',[B[0],C[-1],C[0]],[(.5,0),(1,1),(0,1)])
  for l,(a,b) in enumerate(cycle(C)):quad('iron',a,D[l],D[(l+1)%5],b)
  tie('brass',D,E);planar('iron',E)
 export('beam',260)
