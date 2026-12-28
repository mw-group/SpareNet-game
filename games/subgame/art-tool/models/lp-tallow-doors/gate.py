from build import *
def model(s):
 # Forged grid. Each mortise has open ports with common edges instead of intersecting rods.
 center=1.302;D=.03
 def V(x,z,w=.024,d=None,y=D):
  if d==None:d=w
  return [(x+a*w,y+b*d,z) for a,b in [(-1,1),(1,1),(1,-1),(-1,-1)]]
 def section(x,z,dx,dz,depth=.022):
  return [(x+a*dx,D+b*depth,z+a*dz) for a,b in [(-1,1),(1,1),(1,-1),(-1,-1)]]
 def node(x,z,w,h,dep,mask='',tex='knob',slope=0):
  a=V(x,z-h,w,dep);b=V(x,z+h,w,dep)
  if slope:
   a,b=[[(X,d,Z+(X-x)*slope) for X,d,Z in q] for q in [a,b]]
  parts={'b':a,'t':b,'l':[a[0],b[0],b[3],a[3]],'r':[a[1],b[1],b[2],a[2]]}
  for i in (0,2):s.quad(a[i],a[i+1],b[i+1],b[i],'bar' if tex=='knob' and w>.05 else tex,0,1,1,0)
  for p in mask:s.face(parts[p],boxuv('dark',0,1,1,0))
  return parts
 def run(a,b,tex='bar',v=1,t=0):
  for i,j in edges(4):
   if tex in ['band','brace','dark']:
    s.quad(a[i],a[j],b[j],b[i],tex,0,v,1,t)
   else:
    tile=tex if i%2==0 else {'gold':'gold','bar':'bar','key':'gold','bolt':'gold'}.get(tex,tex)
    s.quad(a[i],a[j],b[j],b[i],tile,.0 if i%2==0 else .44,v,1 if i%2==0 else .97,t)
 def chain(top,items):
  for q in items:
   if isinstance(q,list):run(top,q);top=q
   else:run(top,*q);top=q[0]
  return top
 def flip(q):return [q[i] for i in [1,0,3,2]]
 C=node(0,center+.246,.024,.024,.028,'b',tex='gold')
 B=node(0,center-.246,.024,.024,.028,tex='gold')
 ends={}
 for m in [-1,1]:
  side='r' if m==1 else 'l'
  inner='l' if m==1 else 'r'
  F=node(m*.246,center,.024,.024,.028,inner,tex='knob')
  M=node(m*.435,center,.022,.022,.023,side,'gold')
  chain(F[side],[(section(m*.312,center,0,.028),'gold'),(section(m*.344,center,0,.045),'gold'),(M[inner],'gold')])
  for k in [-1,1]:
   face='t' if k==1 else 'b'
   # Roundel in quarters
   P=(C if k==1 else B)[side]
   if k==-1:P=flip(P)
   for j in range(1,8):
    a=pi*j/16
    Q=section(.247*m*sin(a),center+.247*k*cos(a),.022*m*sin(a),.022*k*cos(a),.025)
    run(P,Q,'gold',(j-1)/9,j/9);P=Q
   run(P,F[face] if m==1 else flip(F[face]),'gold',.78,.98)
   # Forged volute. The middle pair of pickets bends into the scroll.
   N=ends[m,k]=node(.235*m,center+k*.44,.023,.023,.023,inner,'bar')
   P=M[face]
   for j,(x,z,w,q) in enumerate([(.42,.091,.022,.29),(.382,.157,.021,.72),(.309,.226,.018,.88),(.256,.29,.019,.49),(.235,.358,.021,.11)]):
    Q=section(x*m,center+k*z,1.18*w*cos(q),1.18*w*sin(q)*m*k)
    run(P,Q,'bar',1-j*.16,.84-j*.16);P=Q
   run(P,N['b' if k>0 else 't'],'bar',.18,.06)
   # Smaller returning hook
   P=N[side] if k>0 else flip(N[side])
   # begins horizontally out, rises into a spiralling ogee
   knots=np.array([(.258,.44,.021),(.296,.466,.020),(.316,.533,.018),(.352,.574,.019),(.404,.583,.021),(.446,.56,.022),(.46,.518,.021),(.451,.475,.02),(.414,.448,.018),(.375,.453,.017),(.359,.483,.016),(.382,.508,.009)])
   curve=[knots[0]]
   for j in range(len(knots)-1):
    u,v=knots[j:j+2]
    if 0<j<8:curve.append(.5625*(u+v)-.0625*(knots[j-1]+knots[j+2]))
    curve.append(v)
   for j in range(1,len(curve)):
    x,z,w=curve[j]
    dx,dz,_=curve[min(len(curve)-1,j+1)]-curve[j-1]
    ang=atan2(dz,dx)
    Q=section(m*x,center+k*z,-w*m*sin(ang),w*k*cos(ang),max(.009,w))
    run(P,Q,'gold',1-(j-1)/18,1-j/18);P=Q
   s.face(P,boxuv('gold'))
 mortises=[]
 for i in range(-4,5):
  x=[0,.235,.518,.735,.944][abs(i)]*(1 if i>=0 else -1)
  post=abs(i)==4
  mask=('l' if i<0 else 'r') if post else ''
  w=.057 if post else .025
  dep=.059 if post else .024
  bot=node(x,.174,w,.033,dep,mask)
  rail=node(x,2.275,w,.033,dep,mask)
  z=2.532+.371*(1+cos(x*pi/1.04))*.5
  arch=node(x,z,w,.028,dep,mask,'brace' if not post else 'knob',0 if post else -.56*sin(x*pi/1.04))
  mortises.append([bot,rail,arch])
  if post:
   q=V(x,.02,.072,.072)
   s.face(q,boxuv('dark'))
   chain(q,[(V(x,.069,.076,.076),'brace'),(V(x,.088,.064),'band'),(V(x,.119,.055),'bar'),(bot['b'],'band')])
   if i==4:
    chain(bot['t'],[V(x,1.115,w,dep),(V(.921,1.146,.081,.076),'band'),(V(.921,1.164,.082,.078),'gold'),(V(.921,1.45,.082,.078),'key'),(V(.921,1.47,.081,.076),'band'),(V(x,1.5,w,dep),'gold'),rail['b']])
   else:run(bot['t'],rail['b'])
   run(rail['t'],arch['b'])
   p=chain(arch['t'],[(V(x,2.634,.057),'bar'),(V(x,2.655,.074),'band'),(V(x,2.705,.076),'brace'),(V(x,2.732,.045),'band'),(V(x,2.768,.039),'bar'),(V(x,2.836,.075),'bar',.83,.49),(V(x,2.889,.071),'bar',.49,.39),(V(x,3.063,.012),'bar',.39,.02)])
  else:
   q=V(x,.045,.016)
   s.face(q,boxuv('dark'))
   chain(q,[(V(x,.069,.026),'band'),bot['b']])
   if not i:
    chain(bot['t'],[V(0,.837), (V(0,.889,.046),'gold',1,.67),(V(0,.925,.043),'gold',.67,.49),(V(0,.998,.019),'gold',.49,.13),(B['b'],'band')])
    chain(C['t'],[(V(0,1.612,.051),'gold'),(V(0,1.668),'gold'),rail['b']])
   elif abs(i)==1:run(bot['t'],ends[i,-1]['b']);run(ends[i,1]['t'],rail['b'])
   else:run(bot['t'],rail['b'])
   run(rail['t'],arch['b'])
   h=z+(.257 if not i else .208)
   p=chain(arch['t'],[(V(x,z+.055,.019),'band'),(V(x,z+.097,.049 if i else .059),'gold',.98,.73),(V(x,h,.008),'gold',.73,0)])
  s.face(p,boxuv('gold'))
 def railrun(p,q):
  for k,j in edges(4):
   if k%2:s.quad(p[k],q[k],q[j],p[j],'brace' if k==1 else 'dark',.02,.14,.94,.77)
   else:s.quad(p[k],q[k],q[j],p[j],'brace',.05,1 if k==0 else 0,.91,0 if k==0 else 1)
 for i in range(8):
  for k in range(3):
   a=mortises[i][k]['r'];b=mortises[i+1][k]['l']
   if k==2:
    x=(a[0][0]+b[0][0])*.5
    z=2.532+.371*(1+cos(x*pi/1.04))*.5
    q=section(x,z,0,.028,.027)
    railrun(a,q);railrun(q,b)
   else:railrun(a,b)
 # Basin lip and candle stem grow out of the central socket
 # Loft from the square socket to a twelve-sided chased drip tray
 p=B['t']
 R=[]
 for z,w,d in [(1.103,.062,.056),(1.14,.139,.093),(1.164,.153,.1),(1.182,.14,.092),(1.182,.073,.062),(1.214,.069,.053),(1.348,.064,.056),(1.376,.055,.047)]:
  R.append([(w*sin(a),D+d*cos(a),z+(.006*sin(3*a+.7) if z>1.3 else 0)) for a in angles(12,-1.5)])
 for i,j in edges(4):
  f=[p[i],p[j]]+[R[0][n%12] for n in range(3*j if j else 12,i*3-1,-1)]
  cs=[uv('gold',u,v) for u,v in [(0,.96),(1,.96),(1,.43),(.67,.38),(.33,.38),(0,.43)]]
  for facet in [(0,1,3,4),(0,4,5),(1,2,3)]:
   s.face([f[n] for n in facet],[cs[n] for n in facet])
 s.loft(R[:5],[('gold',.82,.2),('band',.85,.05),('band',.36,.06),('gold',.39,.23)],4)
 s.loft(R[4:],[('candle',.995,.776),('candle',.776,.12),('candle',.12,0)],2)
 wick=V(0,1.379,.009)
 for i,j in edges(4):
  f=[wick[i],wick[j]]+[R[-1][n%12] for n in range(3*j if j else 12,i*3-1,-1)]
  s.panel(f,'well',lambda x,d,z:(.5+x/.12,.5+(d-D)/.11))
 cap=V(.002,1.395,.007)
 run(wick,cap,'dark')
 s.face(cap,boxuv('dark'))
 # Independent flame (ignores town lighting)
 s.part='hard-light'
 rings=[]
 for z,r,x in [(1.400,.011,0),(1.423,.0171,0),(1.449,.015,0),(1.4945,.0075,.004)]:
  rings.append([(x+r*sin(a),D+r*cos(a),z) for a in angles(4)])
 s.loft(rings,[('fire',1,.69),('fire',.69,.4),('fire',.4,0)],rep=2,cap0='fire',cap1='fire')
