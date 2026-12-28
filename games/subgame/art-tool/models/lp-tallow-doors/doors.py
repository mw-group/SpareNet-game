from build import *
from mathutils.geometry import tessellate_polygon
# axes x, outward from the face, up. Both sides seat their fittings on the same plate.
def model(s):
 oak=s.key=='door-wood'
 w=.975 if oak else .97
 t=.052 if oak else .055
 tile='oak' if oak else 'iron'
 def mapuv(x,y,z):return ((x+w)/(w*2),(3.08-z)/3.06)
 def fill(loop,holes=[]):
  if not holes:s.panel(loop,tile,mapuv);return
  polys=[loop]+holes
  points=sum(polys,[])
  triangles=tessellate_polygon([[Vector((x,z,0)) for x,y,z in pp] for pp in polys])
  for tri in triangles:s.panel([points[i] for i in tri],tile,mapuv)
 def rect(x0,x1,b,h,d,r=.025):
  return [(x,d,z) for x,z in [(x0+r,b),(x1-r,b),(x1,b+r),(x1,h-r),(x1-r,h),(x0+r,h),(x0,h-r),(x0,b+r)]]
 def surround(loop,q):
  for i,j in edges(len(q)):fill([loop[i],loop[j],q[j],q[i]])
 def sides(P,Q,tile):
  for i,j in edges(len(P)):
   a,b=P[i],P[j]
   if abs(a[2]-b[2])>.09:
    s.quad(a,Q[i],Q[j],b,tile,0,(3.08-a[2])/3.06,1,(3.08-b[2])/3.06)
   else:s.quad(a,b,Q[j],Q[i],'brace' if not oak else 'oakside',0,.2,1,.88)
 if not oak:
  a=rect(-w,w,.02,3.08,.028,.065)
  sides(a,[(x,-d,z) for x,d,z in a],'bar')
  outer=rect(-w+.022,w-.022,.042,3.058,t,.046)
  surf=[]
  for y0,y1 in [(60,294),(350,539),(597,787),(843,1052)]:
   loops=[]
   for x,y,d,r in [(0,0,t,.029),(.02,.019,.039,.045),(.036,.037,.028,.049)]:
    loops.append(rect(-.807+x,.807-x,3.08-(y1-5)/1110*3.06+y,3.08-(y0-5)/1110*3.06-y,d,r))
   surf.append(loops)
 else:
  # chipped plank ends are cut into a common tongue-and-groove slab
  tops=[0,.018,.007,0,.011,.024];bottom=[.012,.001,.017,.009,.002,.014]
  xs=[-w]+[((x-705)/690-.5)*1.95 for x in [827,940,1051,1156,1268]]+[w]
  def plankedge(top,d,delta):
   path=[]
   for i,(l,r) in enumerate(zip(xs,xs[1:])):
    h=(tops if top else bottom)[i]
    def pos(x,q):return x,d,3.08-q-h if top else .02+q+h
    path += [pos(l+(.0 if i else delta),.055+delta),pos(l+.026+delta,.008*(i%3)+delta),pos(r-.033-delta,delta)]
    if i==5:path.append(pos(r-delta,.044+delta))
   return path
  def outline(d,dt):return plankedge(False,d,dt)+plankedge(True,d,dt)[::-1]
  a=outline(.028,0)
  sides(a,outline(-.028,0),'oakside')
  outer=outline(t,.015)
 for side in [1,-1]:
  def turn(loop):return [(x,d*side,z) for x,d,z in loop]
  surround(turn(a),turn(outer))
  holes=[]
  if not oak:
   for A,B,C in surf:
    holes.append(turn(A));surround(turn(A),turn(B));surround(turn(B),turn(C));fill(turn(C))
   # Reinforced mid rail with a real hinge eye and freely suspended brass ring
   cx=.62;cz=1.533
   def mount(rx,rz,d):return turn([(cx+sin(u)*rx,d,cz-cos(u)*rz) for u in angles(12)])
   A=mount(.111,.067,t);B=mount(.096,.059,.067)
   holes.append(A);s.join(A,B,'band',.86,.12)
   core=turn([(cx+x,.067,cz+z) for x,z in [(0,-.047),(.033,-.047),(.033,.047),(0,.047),(-.033,.047),(-.033,-.047)]])
   # Eye projects from the face. Keep the central opening clear through both ends.
   for j,(a0,a1) in enumerate(edges(6)):
    ids=[0,2,4,6,8,10,12]
    f=[core[a0],core[a1],B[ids[j+1]%12],B[ids[j]+1],B[ids[j]]]
    s.panel(f,'gold',lambda x,d,z:((x-cx)/.21+.5,.5-(z-cz)/.12))
   pairs=[]
   for k in [-1,1]:
    X=cx+k*.033
    out=turn([(X,y,cz+z) for y,z in [(.067,-.047),(.096,-.045),(.118,-.035),(.13,-.017),(.13,.017),(.118,.035),(.096,.045),(.067,.047)]])
    inner=turn([(X,.095+.0225*sin(u),cz-.025*cos(u)) for u in angles(8,-.5)])
    s.join(out,inner,'band',.22,.88)
    pairs.append((out,inner))
   for j in range(2):
    p,q=pairs[0][j],pairs[1][j]
    for k,l in edges(8):
     if j==0 and k==7:continue
     middle=lambda vec:(cx,vec[1],vec[2])
     for f,g,u in [(p,list(map(middle,p)),0),(list(map(middle,p)),q,.5)]:
      s.quad(f[k],g[k],g[l],f[l],'gold' if not j else 'dark',u,1-k/8,u+.5,1-(k+1)/8)
   rings=[]
   for u in angles(32):
    R=.124
    d=.016+.008*((1-cos(u))*.5)**3
    rings.append(turn([(cx+sin(u)*(R+d*cos(v)),.095+d*sin(v),cz-R+cos(u)*(R+d*cos(v))) for v in angles(8)]))
   for i,j in edges(32):s.join(rings[i],rings[j],'gold',i/32,(i+1)/32,2,off=2)
  else:
   # The long hinge leaves roll into the shoulders of the scrollwork.
   edge=np.array([(13,34),(22,31),(36,34),(28,56),(23,79),(28,99),(44,116),(70,124),(94,117),(105,97),(103,80),(92,67),(76,67),(83,82),(91,94),(82,104),(65,99),(53,84),(54,62),(66,48),(85,37),(120,35),(165,42),(255,33),(535,33),(562,37),(579,48),(593,71),(634,34),(663,15),(687,0)],dtype=float)
   contour=np.vstack([edge,edge[:-1][::-1]*[1,-1]])
   delta=[]
   for i,p in enumerate(contour):
    da=p-contour[i-1];da/=np.linalg.norm(da)
    b=contour[(i+1)%len(contour)]-p;b/=np.linalg.norm(b)
    delta.append(np.array([da[1]+b[1],-da[0]-b[0]])*1.95)
   for anchor in [224,899]:
    def strap(loop,depth):
     return turn([(((x-5)/690-.5)*1.95,depth,3.08-(anchor-h-5)/1110*3.06) for x,h in loop])
    low,high=strap(contour,t),strap(contour+delta,.0735)
    holes.append(low);surround(low,high);fill(high)
   cx=.748; cz=1.45
   def plate(k,d):
    return turn([(cx+x*k,d,cz+z*k) for x,z in [(-.048,-.196),(.048,-.196),(.08,-.156),(.072,-.06),(.093,.005),(.081,.077),(.052,.117),(0,.156),(-.052,.117),(-.081,.077),(-.093,.005),(-.072,-.06),(-.08,-.156)]])
   P,Q=plate(1,t),plate(.87,.07)
   holes.append(P)
   s.join(P,Q,'band',.93,.05)
   ring=turn([(cx+.05*sin(v),.07,cz-.049*cos(v)) for v in angles(8)])
   # Escutcheon around a swept return handle
   for l in tessellate_polygon([[Vector((x,z,0)) for x,d,z in loop] for loop in [Q,ring]]):
    f=[(Q+ring)[i] for i in l]
    s.panel(f,'key',lambda x,d,z:((x-cx)/.17+.5,.465-(z-cz+.022)/.35))
   # rising stem rolls into a spoon-shaped thumb grip
   rings=[ring]
   for x,d,z,ang,r,rh in [(-.011,.108,0,.64,.027,.032),(-.055,.116,0,pi/2,.023,.024),(-.175,.116,.003,pi/2,.020,.02),(-.225,.115,.015,pi/2,.026,.032),(-.263,.115,.018,pi/2,.028,.033),(-.287,.115,.014,pi/2,.016,.018)]:
    rings.append(turn([(cx+x+r*sin(v)*cos(ang),d+r*sin(v)*sin(ang),cz+z-rh*cos(v)) for v in angles(8)]))
   s.loft(rings,[('band',.02,.95,1)]+[('gold',.88-i*.13,.75-i*.13,2) for i in range(5)],cap1='gold')
  fill(turn(outer),holes)
