# Single connected low-poly substitutes. The far projections are rendered with the same unlit albedo.
if not args or 'far' in args:
 helper('far.py')
 tiles.update(json.load(open('tmp/far.json')))
def distant(p,i,t,w,z0,z1,rev=False,holes=[]):
 a,b=axes(i)
 def project(q):return (.5+.5*(q[0]*a+q[1]*b)/w,(q[2]-z0)/(z1-z0))
 poly(p,t,project,rev,holes)
def punch(top,rects,t):
 proj=boxproj(top)
 poly(top,t,proj,False,[p[::-1] for p in rects])
def skewplate(W,D,Z,hole,ox,oy,hw,hd):
 return [(x,y,Z(x)) for x,y,_ in rect(hw,hd,0,0,ox,oy)]
def snowroof(w,d,R,D,innerZ,lowerZ,topZ,step=False,chim=None):
 def rim(w,d,z):
  xs=[-w,0,w] if not step else [-w,-2.42,2.42,w]
  return [(x,-d,z(x)) for x in xs]+[(x,d,z(x)) for x in xs[::-1]]
 a=rim(w,d,innerZ)
 b=rim(R-.10,D-.07,lowerZ)
 c=rim(R,D,lambda x:lowerZ(x)+.24)
 e=rim(R-.055,D-.06,topZ)
 band(a,b,'fdark');band(b,c,'fwood');band(c,e,'flip')
 for j in range((len(e)//2)-1):
  p=[e[j],e[j+1],e[-j-2],e[-j-1]]
  t='fsnow' if j==0 or (step and j==1) else 'fsnowblue'
  if chim and j==0:
   x,y,tip=chim
   f=skewplate(R,D,topZ,True,x,y,.414,.42)
   punch(p,[f],t)
   loft([f,up(f,tip-.18),up(f,tip)],['fstone','fruby'],'fmetal')
  elif step and j==1:
   f=ring(1.9,3.31,.119,5,12.22)
   punch(p,[f],t)
   loft([f,up(f,15.60)],['fwood'],'fmetal')
  else:cap(p,t)
def farhouse(B):
 w=2.80+.7*B;d=2.39+.30*B;D=d+1.16;z=7.05+.50*B
 az=-1.005;h=4.56;ridge=z-.53
 side=[(-d,az),(d,az),(d,h),(-d,h),(-d,3.445),(-D,3.445),(-D,2.35),(-d,2.35)]
 for i in [0,2]:
  t='f'+str(B)+str(i)
  if i==0:
   p=[(d,az),(d,2.35),(D,2.35),(D,3.445),(d,3.445),(d,h)]
   for j,((a,l),(b,k)) in enumerate(zip(p,p[1:])):
    q=[(-w,-a,l),(w,-a,l),(w,-b,k),(-w,-b,k)]
    if j%2:face(q,'fdark' if j==1 else 'fwood')
    else:distant(q,0,t,w,az,ridge)
   lp=h
  else:lp=az
  q=[loc(i,-w,d,lp),loc(i,w,d,lp)]+([loc(i,w,d,h)] if i else [])+[loc(i,0,d,ridge)]+([loc(i,-w,d,h)] if i else [])
  distant(q,i,t,w,az,ridge)
 for i in [1,3]:
  q=[(w if i==1 else -w,y,h) for y,h in side]
  holes=[]
  if i==1:
   if B:
    # Attached oven with an integral flue
    X=4.3;Y=.16
    def ov(r,h):
     v=acos((w-X)/r)
     return [(X+r*cos(v*(2*j/7-1)),Y+r*sin(v*(2*j/7-1)),h) for j in range(8)]
    p=ov(1.22,-.6);b=ov(1.22,1.52);e=ov(1.09,1.95)
    loftopen=lambda a,b,t:band(a,b,t,loop=False)
    band(p,b,lambda i:'foven' if i==1 else 'fstone',lambda i:(0,0,1,1) if i==1 else (.01,.01,.39,.91),loop=False);loftopen(b,e,'flip');cap(p,'fstone',True)
    f=rect(.245,.245,1.95,0,X,.29)
    punch(e,[f],'fsnow')
    loft([f,up(f,3.35)],['fstone'],'fmetal')
    holes=[[p[0],b[0],e[0],e[-1],b[-1],p[-1]]]
   else:
    f=[(w,y,z) for y,z in [(-.28,.02),(1.04,.02),(.748,.825),(.034,.825)]]
    g=[(3.32,y,z) for _,y,z in f]
    band(f,g,'fpost');cap(g,'fwood',False,(1,2))
    holes=[f[::-1]]
  # project wall detail onto the side. Balcony returns have a dedicated trim
  qq=q[:5]+[q[-1]]
  distant(qq,1,'f'+str(B)+'1',d,az,h,i==3,holes)
  face([q[4],q[5],q[6],q[-1]],'frail',rev=i==3)
 cap(rect(w,d,az,0),'fstone',True)
 snowroof(w,d,w+.83,d+.735,lambda x:ridge-abs(x)*(ridge-h)/w,lambda x:ridge-abs(x)*(ridge-4.04)/(w+.83),lambda x:z-abs(x)*(z-4.77)/(w+.775),chim=(-1.215-.315*B,.92+.12*B,z+.78))
def farstation():
 a=rect(4.525,4.025,-1.005,0);b=up(a,4.90);c=rect(5.3,4.80,4.93,0);d=up(c,5.33)
 cap(a,'fstone',True)
 for i in range(4):
  j=(i+1)%4
  distant([a[i],a[j],b[j],b[i]],i,'fs'+str(i),4.53 if i%2==0 else 4.03,-1.005,11.815)
 band(b,c,'fdark');band(c,d,'fledge')
 # A through arch. Deck, soffit, and inside faces share the perimeter vertices.
 w=3.52;D=3.10
 def h(x):return 11.815-max(0,abs(x)-2.42)*1.5
 for s in [-1,1]:
  p=[(s*x,y,5.33) for x,y in [(3,-4.8),(5.3,-4.8),(5.3,4.8),(3,4.8),(3,D),(w,D),(w,-D),(3,-D)]]
  poly(p,'fsnow',boxproj(p),s<0)
  i=1 if s>0 else 3
  p=[loc(i,-D,w,5.33),loc(i,D,w,5.33),loc(i,D,w,h(w)),loc(i,-D,w,h(w))]
  distant(p,i,'fs'+str(i),4.03,-1.005,11.815)
 # Front and back projection
 opening=[(-2.22,5.33),(-2.22,7.22),(-1.03,8.45),(1.03,8.45),(2.22,7.22),(2.22,5.33)]
 for i in [0,2]:
  p=[loc(i,x,D,z) for x,z in [(-w,5.33),(-3,5.33)]+opening+[(3,5.33),(w,5.33),(w,h(w)),(2.42,11.815),(-2.42,11.815),(-w,h(w))]]
  distant(p,i,'fs'+str(i),4.53,-1.005,11.815)
  p=[loc(i,x,y,5.33) for x,y in [(-3,4.8),(3,4.8),(3,D),(2.22,D),(-2.22,D),(-3,D)]]
  poly(p,'flog',boxproj(p))
 f=[(x,-D,z) for x,z in opening];g=[(x,D,z) for x,z in opening]
 for j in [0,1,3,4]:face([f[j],g[j],g[j+1],f[j+1]],'flog')
 poly([f[2],f[3],g[3],g[2]],'fdark',boxproj([f[2],g[3]]),True,[ring(0,0,.232,5,8.45)[::-1]])
 pole=ring(0,0,.232,5,5.33)
 punch([f[0],f[-1],g[-1],g[0]],[pole],'flog')
 band(pole,up(pole,8.45),'fwood')
 snowroof(w,D,4.601,3.787,h,lambda x:11.795-max(0,abs(x)-2.42)*1.36,lambda x:12.22-max(0,abs(x)-2.42)*1.303,True)
def farcabin():
 # Corner uprights share the silhouette edges all the way from toe to roof.
 a=rect(.933,1.213,-3.63,0);b=up(a,-1.25)
 floor=[];roof=[]
 for i,(v,w) in enumerate(pairs(a)):
  x,z=inter(v,w,.097),inter(v,w,.903)
  l=-3.30 if i%2==0 else -2.55
  f,g=up([x,z],l);u,h=up([x,z],-1.46)
  floor.extend([f,g]);roof.extend([u,h])
  q,r=up([v,w],-1.25)
  face([v,w,g,f],'fcar' if i%2 else 'fruby')
  face([u,h,r,q],'fruby')
  face([v,f,u,q],'fcar' if i%2 else 'fruby',(.16,.801,.88,.881) if i%2 else (0,0,1,1))
  face([g,w,r,h],'fcar' if i%2 else 'fruby',(.16,.801,.88,.881) if i%2 else (0,0,1,1))
 for i in range(4):
  j=2*i
  face([floor[j],floor[j-1],roof[j-1],roof[j]],'fwood')
 face([floor[j] for j in (0,1,4,5)],'flog')
 for j,k,l,h in [(1,2,3,4),(5,6,7,0)]:
  face([floor[j],floor[k],floor[l],floor[h]],'fwood')
 cap(a,'fmetal',True);cap(roof,'fdark',True)
 g=[(.64,-.40,-1.25),(.88,-.26,-1.25),(.78,.422,-1.25)]
 punch(b,[g],'fsnow')
 loft([g,[(.615,-.526,.17),(.923,-.42,.17),(.77,.493,.17)]],['fmetal'],'fmetal')
def farmast():
 b=rect(1.5,1.5,6.2,0)
 belly=[]
 for i in range(4):
  f=[loc(i-1,u,v,-.81) for u,v in [(1.116,1.515),(1.536,1.536),(1.287,1.038)]]
  g=[loc(i,u,v,5.92) for u,v in [(1.078,1.5),(1.50,1.5),(.981,.878)]]
  f=f[1:]+f[:1];cap(f,'fstone',True);band(f,g,'fleg')
  belly.extend([g[0],g[2],g[1]])
  face([b[i][:2]+(5.92,),g[0],g[1],b[(i+1)%4],b[i]],'flip',[(0,0),(.80,0),(1,0),(1,1),(0,1)])
 poly(belly,'fdark',boxproj(belly),True)
 c=rect(3,.3,9.12,0);d=up(c,9.62)
 f=ring(0,0,1.255,3,6.20,-pi/2,.655);g=ring(0,0,.621,3,9.12,-pi/2,.42)
 punch(b,[f],'fsnow')
 band(f,g,'fpost')
 poly(c,'fdark',boxproj(c),True,[g[::-1]])
 band(c,d,'fruby')
 cap(d,'fsnow')
if not args or 'far' in args:
 for name,fn,budget in [('house-a',lambda:farhouse(0),160),('house-b',lambda:farhouse(1),170),('station',farstation,190),('cabin',farcabin,70),('mast',farmast,80)]:
  new();fn();build(name+'-far',budget)
