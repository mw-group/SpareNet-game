from forms import *

def crate(m):
 # Moulded outer frame. The bevels follow the hand-painted mitres.
 rows=[(0,.464,.038,1),(.032,.498,.048,.966),(.127,.504,.059,.889),(.171,.469,.04,.869),(.5,.491,.038,.51),(.829,.469,.037,.134),(.877,.504,.053,.103),(.971,.499,.043,.033),(1,.464,.038,0)]
 rings=[boxring(z,x,x,c) for z,x,c,v in rows]
 for j,(a,b) in enumerate(zip(rings,rings[1:])):
  for i in range(8):
   f,g=rows[j][3],rows[j+1][3]
   if i%2==1:m.quad(section(a,b,i),'beam',.27,.06,f,g,True)
   elif i%4==0:m.quad(section(a,b,i),'mark' if i==0 else 'crate',f,g,*((0,1) if i==0 else (1,0)))
   else:
    tex='oak'
    if j in [0,1,2,5,6,7]:
     tex='crate';f,g=(f,g)
     m.quad(section(a,b,i),tex,f,g,0,.65)
    else:m.quad(section(a,b,i),'crate',f,g,.116,.68)
 m.disk(rings[-1],'crate')
 m.disk(rings[0],'crate',True)
def chest(m):return coffer(m,False)
def chest_open(m):return coffer(m,True)
def coffer(m,opened):
 # Cross section of the basin with integral proud cast corner straps
 def edge(x,y,z,d=.015):
  pts=[]
  for s in (1,-1):
   pts.extend([(a*s,b*s,z) for a,b in [(-x+.154,-y),(x-.154,-y),(x-.127,-y-d),(x-.044,-y-d),(x+d,-y+.042),(x+d,-y+.115),(x,-y+.141),(x,y-.141),(x+d,y-.115),(x+d,y-.042),(x-.044,y+d),(x-.127,y+d)]])
  return pts
 levels=[(.475,.316,-.02),(.513,.352,.025),(.516,.35,.082),(.5,.343,.111),(.509,.346,.435),(.515,.354,.46),(.5,.35,.519)]
 rs=[edge(x,y,z) for x,y,z in levels]
 for k,(a,b) in enumerate(zip(rs,rs[1:])):
  for i in range(24):
   f=i%12
   if f in (0,6):
    tex=[dark,('beam',.42,.08),light,('oak',.995,.012) if f==0 else ('blue',.99,.25),wood,('beam',.62,.1)][k]
   elif f in (2,4,8,10) and k==3:tex=('band',1,0,1,0,1,True)
   else:tex=[dark,gold,light,brim if f in (3,9) else dark,gold,light,dark][k]
   t,v,w,r,u,h,sw=opts(tex)
   m.quad(section(a,b,i),t,v,w,u,h,sw)
 if opened:
  ring=edge(.432,.26,.489,.008)
  # Match lid and lower rim exactly where the lid rests.
  for i in range(24):
   m.quad(section(rs[-1],ring,i),'gold',.42,.67,.05,.54)
  lightmesh=Form()
  lightmesh.disk(ring,'glow')
  for i,(x,y,z,az) in enumerate([(-.214,-.102,.512,.2),(.121,-.074,.56,-.18),(-.032,.108,.62,.11)]):
   def tr(a,b,c):return (x+a*cos(az)-b*sin(az),y+a*sin(az)+b*cos(az),z+c+(.153,.145,.127)[i]*b)
   rings=[[tr(a,b,h) for a,b in [(-.167,-.099),(.167,-.099),(.167,.099),(-.167,.099)]] for h in [0,.022]]
   m.strips(rings,[('paper',.87,.27,4)],'paper','mail')
 # A bent laminated lid. Its rib profiles continue around both ends.
 def place(x,y,z):
  if not opened:return (x,y,z+.54)
  # The lid hangs on the back edge, thrown back by 104 degrees.
  c,s=cos(1.8151),sin(1.8151);y-=.358
  return (x,.352+y*c+z*s,.528-y*s+z*c)
 xs=[(-.53,.935),(-.496,1),(-.477,1.025),(-.383,1.025),(-.36,.97),(.36,.97),(.383,1.025),(.477,1.025),(.496,1),(.53,.935)]
 N=10
 def arc(x,q,inner=False):
  return [place(x,-.358*q*cos(pi*j/N),(.029+.31*sin(pi*j/N))*q if j not in [0,N] else 0) for j in range(N+1)]
 rows=[arc(x,q) for x,q in xs]
 for j,(a,b) in enumerate(zip(rows,rows[1:])):
  for i in range(N):
   pts=[a[i],b[i],b[i+1],a[i+1]]
   if j==4:m.quad(pts,'oak',1-i/N,1-(i+1)/N)
   elif j in [2,6]:
    m.quad(pts,'band',(i%5)/5,((i%5)+1)/5,1,0,True)
   elif j in [1,7]:m.quad(pts,'bronze',.89,.43,.41,.93)
   else:m.quad(pts,'gold',.95-.78*i/N,.95-.78*(i+1)/N,.06,.62)
 for j,s in [(0,-1),(-1,1)]:
  st=[(.5-.5*cos(pi*i/N),1-.94*sin(pi*i/N)) for i in range(N+1)]
  m.face(rows[j],'blue',st,s>0)
 # Closed lid and base share a dark rebated join. Open lid has gilded lining.
 if opened:
  a,b=rows[0],rows[-1]
  inner=[arc(x,.81) for x in [-.46,.46]]
  for i in range(N):
   # Fan at the two hems includes every rim vertex, with no T junctions.
   pts=[inner[0][i],inner[0][i+1],inner[1][i+1],inner[1][i]]
   uv=[(0,i/N),(0,(i+1)/N),(1,(i+1)/N),(1,i/N)]
   if i in (0,N-1):
    k=0 if i==0 else -1
    pairs=[(place(x*.46/.53,(-1 if not k else 1)*.358*.81,0),((x+.53)/1.06,float(i>0))) for x,_ in xs[1:-1]]
    if i==0:pairs.reverse()
    idx=4 if not k else 2
    pts[idx:idx]=[p for p,_ in pairs];uv[idx:idx]=[q for _,q in pairs]
   if i in (0,N-1):
    if i==0:pts=pts[1:]+pts[:1];uv=uv[1:]+uv[:1]
    for ii in range(1,len(pts)-1):
     m.face([pts[0],pts[ii],pts[ii+1]],'blue',[uv[0],uv[ii],uv[ii+1]])
   else:m.face(pts,'blue',uv)
  for j in [0,1]:
   m.face(inner[j],'beam',st,j==0)
  # narrow exposed rim around the hollow
  for k in (0,-1):
   for i in range(9):
    t=(xs[i][0]+.53)/1.06;w=(xs[i+1][0]+.53)/1.06
    p=place(xs[i][0],-.358*xs[i][1]*(1 if not k else -1),0)
    m.quad([rows[i][k],rows[i+1][k],place(xs[i+1][0]*.46/.53,(-1 if not k else 1)*.358*.81,0),place(xs[i][0]*.46/.53,(-1 if not k else 1)*.358*.81,0)],'beam',.33,.08,t,w,rev=k==0)
  for j,k in [(0,0),(-1,1)]:
   m.quad([rows[j][0],inner[k][0],inner[k][-1],rows[j][-1]],'gold',.81,.26,rev=k==0)
 else:
  # Stitch the rounded footprint of the lid to the rebate of the case.
  # Raise the lid just over the chamfer to leave a readable dark reveal.
  lower=rs[-1]
  upper=[r[0] for r in rows]+[r[-1] for r in rows[::-1]]
  for shift in (0,1):
   a=lower[shift*12:]+lower[:shift*12]
   b=upper[shift*10:]+upper[:shift*10]
   pairs=[(-3,0),(-2,1),(-1,2),(0,3),(0,4),(1,5),(1,6),(2,7),(3,8),(4,9),(5,9),(6,9),(7,10),(8,10),(9,10)]
   for (l,t),(r,u) in zip(pairs,pairs[1:]):
    points=[a[l],a[r],b[u],b[t]];uv=[(.18,.96),(.76,.96),(.76,.68),(.18,.68)]
    if l==r:del points[1],uv[1]
    if t==u:del points[3],uv[3]
    m.face(points,'bronze',uv)
 # Seal and escutcheon, the enamelled back of the catch shows when thrown back.
 def clasp(a,b,c):return place(a,-.339-c,.03+b)
 n=16
 rings=[]
 for z,r in [(0,.113),(.044,.129),(.069,.114)]:
  rings.append([clasp(-r*cos(tau*i/n)*(1+.035*cos(tau*5*i/n)),-r*sin(tau*i/n)*(1+.035*cos(tau*5*i/n)),z) for i in range(n)])
 m.strips(rings,[dark,gold])
 st=[(.5-.476*cos(tau*i/n),.5+.476*sin(tau*i/n)) for i in range(n)]
 m.disk(rings[-1],'seal',coords=[(x,1-y) for x,y in st])
 if opened:m.disk(rings[0],'bronze',True,coords=st)
 if opened:return lightmesh
