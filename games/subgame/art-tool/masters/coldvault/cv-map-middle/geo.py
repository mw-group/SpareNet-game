"""Surface extraction and inlaid architectural finishes. All design coordinates use plan axes."""
import json,math,random
import numpy as np
from collections import defaultdict,Counter
from math import ceil,sqrt,sin,cos
plan=json.load(open('refs/plan.json'))
rooms=('gate','switch','yard','bridge','sluice')
data={k:[] for k in rooms}
solids={i:(s['object'][5:],tuple(s['min']),tuple(s['max'])) for i,s in enumerate(plan['solids']) if s['object'].startswith('room-')}
art=['concrete','wall','tiles','metal','rock','dust','asphalt','trim','blued','hoist','patina','apron','wired','service']
# trim row, material, tint, direction
C,W,T,M,R,D,A,H,B,G,Q,P,F,I,L='CWTMRDAHBGQPFIL'
idx={ch:min(i,7) for i,ch in enumerate('CWTMRDAHBGQPFIL')}
idx.update({'N':8,'Y':9,'V':10,'E':11,'O':1,'Z':12,**{c:13 for c in 'swbrlgpa'}})
up=list('HBGQPFIL')
axes=[(2,1),(0,2),(0,1)]
def rnd(v): return round(v,5)+0.
def key(p): return tuple(map(rnd,p))
def rectdiff(r,s):
 a,b,c,d=r;e,f,g,h=s
 e,f,g,h=max(a,e),max(b,f),min(c,g),min(d,h)
 if e>=g-1e-6 or f>=h-1e-6: return [r]
 return [(x,y,w,t) for x,y,w,t in ((a,b,c,f),(a,h,c,d),(a,f,e,h),(g,f,c,h)) if w>x+1e-6 and t>y+1e-6]
def crop(r,s):
 a,b,c,d=r;e,f,g,h=s
 e,f,g,h=max(a,e),max(b,f),min(c,g),min(d,h)
 return None if e>g-1e-6 or f>h-1e-6 else (e,f,g,h)
def clip(poly,func):
 res=[]
 for p,q in zip(poly,poly[1:]+poly[:1]):
  a,b=func(*p),func(*q)
  if a>=-1e-6: res.append(p)
  if a*b<0 and abs(a)>1e-6 and abs(b)>1e-6:
   res.append(tuple(v+(w-v)*a/(a-b) for v,w in zip(p,q)))
 return res if len(res)>=3 else []
def split(lo,hi,step):
 n=max(1,ceil((hi-lo-1.e-6)/step))
 return [(lo+(hi-lo)*i/n,lo+(hi-lo)*(i+1)/n) for i in range(n)]
def raw(room,verts,uv,ma,tint='',ref=0):
 vs=list(map(key,verts))
 if len(set(vs))!=len(vs):raise ValueError((ref,vs))
 data[room].append((vs,uv,idx[ma],tint,ref,ma))
# Art direction. Rectangular masks in wall-local metres. First mask wins.
def style(n,k,t,d,orig):
 room,lo,hi=solids[n]
 a,b,c,e=orig
 masks=[]
 def band(i,j,l,h,code,tint='',vertical=False):
  if l>i and h>j:masks.append(((i,j,l,h),code,tint,vertical))
 def row(j,h,code,tint=''):band(a,j,c,h,code,tint)
 def col(i,l,code,tint=''):band(i,b,l,e,code,tint,True)
 def base(code,tint='',vertical=False):band(a,b,c,e,code,tint,vertical)
 def portal(x0,x1,y0,y1,outer=.21):
  # Rebated jambs, rolled head, overrun ends and warning fascia
  band(x0-outer,y1,x1+outer,y1+.27,H)
  band(x0-.36,y1+.27,x1+.36,y1+.45,B)
  for p in [x0-outer,x1]:
   band(p,y0,p+outer,y0+.52,H,'',True)
   band(p,y0+.52,p+outer,y1,B,'',True)
 def vent(x,y,w=1.68,h=.78):
  band(x-w/2,y,x+w/2,y+h,L)
  band(x-w/2-.08,y-.08,x+w/2+.08,y+h+.08,M,'dark')
 if k==1:
  if n in (0,19,42,137):
   if n==0:
    # asphalt, stall markings, drainage swale
    band(-29.6,-8.92,-29.34,8.96,Q,'',True)
    for z in (-6.6,-3.92,-1.24,1.44,4.12,6.8):
     band(-29.2,z,-25.33,z+.1,I,'faded')
    band(-23.2,-8.5,-23.08,5.45,I,'yellow',True)
    for z in [-8.86,8.5]:band(-27,z,-23,z+.36,Q)
    band(-30,-9,-29.6,9,D)
    base(A)
   elif n==137:
    for x in [-11.36,7.62]:
     band(x,-9,x+.3,9,Q,'',True)
     for z in (-6,5.87):
      band(x+.3,z,x+2.63,z+.13,I,'yellow')
    for z in [-6.2,6.08]:
     band(-10.66,z,6.3,z+.12,I,'yellow')
    for x in [-8.27,-6.62]:
     for z in [-5.72,4.1]:band(x,z,x+.13,z+1.62,I,'yellow',True)
    band(2.65,-6.08,3.02,6.08,M,'',True)
    band(6.19,-6.08,6.56,6.08,M,'',True)
    band(-13,-9,0,9,'E');band(0,4,13,9,'E');base(T)
   else:
    x=-18.30 if n==19 else 18.05
    band(x,-9,x+.25,9,Q,'',True)
    for z in [-6.22,5.94]:band(a,z,c,z+.28,M)
    if n==19:
     band(-17.83,-9,-17.71,1.86,I,'yellow',True)
     band(-21,1.85,-17.71,1.97,I,'yellow')
     base(A,'warm')
    else:
     band(17.70,-2.,17.82,9,I,'yellow',True)
     band(17.7,-2.12,21,-2,I,'yellow')
     base(T,'warm')
  elif n in [169,170,171,176,142,153,140,151]:
   if n==169 and d>0:
    for x in (3.43,5.67):
     band(x,b,x+.1,e,I,'yellow',True)
    for z in (-5.8,-2.2,1.97,5.6):
     band(a,z,c,z+.2,Q)
    band(3.3,b,3.43,e,B,'',True);band(5.77,b,5.9,e,B,'',True)
    base(M,'floor')
   elif n in (142,153,140,151) and d>0:
    if n in (142,153):
     for z in (-6.36,6.20):band(1.5,z,3.28,z+.16,I,'yellow')
     for z in (-9,8.84):band(1.5,z,3,z+.16,I,'yellow')
    base(T)
   elif n in (169,170):
    for z in [-6.2,-2.25,1.95,5.9]:band(a,z,c,z+.3,B)
    if n==170 and d<0:
     for x in (3.36,5.58):band(x,b,x+.26,e,P,'',True)
    base(M,'ceiling')
   else:base(M)
  elif n in (147,158):base(C)
  elif n in (160,161,162,163,14,16,10,24,47,7,4,141,152,146,157):
   if n in (160,162,14,146,157) and d<0:
    if n in (146,157):row(b if t<0 else e-.29,b+.29 if t<0 else e,B)
    if n==14:
     for x in (-26.48,-24.6,-22.85):band(x,b,x+.27,e,B,'',True)
    if n==160:
     for x in (-8.15,-6.85):band(x,b,x+.25,e,G,'',True)
    if n==162:base(Q)
   base(M,'ceiling' if d<0 else '')
  else:base(C)
 elif n in (148,159):
  row(1.2,1.36,B);row(1.36,1.63,H);row(5.38,5.65,G)
  for y in (1.63,3,4.34):
   row(y,y+.115,G,'band')
  col(a,a+.105,G,'band');col(c-.105,c,G,'band');col(a+.105,(a+c)/2,G,'post');col((a+c)/2,c-.105,G,'post')
 elif n in (147,158):
  row(1.02,1.2,B);row(0,.19,C,'foot');base(C)
 elif n==160:
  row(5.65,5.78,B);row(5.78,6.05,H);row(6.62,6.75,G,'band')
  if k==0:
   for z in [-6.9,-5.47,-4.57,-.37,1.97,4.44,5.35,6.73]:
    col(z,z+.15,G,'band')
  base(G)
 elif n==161:base(B)
 elif n==162:
  row(4.9,5.12,H);row(5.47,5.65,G);base(B)
 elif n==163:
  row(3.9,4.08,H);row(4.08,4.22,B);row(4.75,4.9,B);base(G)
 elif n in (14,16,169,170,142,153,146,157):
  if n==170:row(5.65,5.76,F)
  if n in (142,153):row(2.6,2.78,H)
  base(B)
 elif n in (171,176):
  row(3,3.17,B);row(3.77,3.92,B)
  for z in (-6.2,-2.25,1.95,5.9):col(z,z+.30,B)
  base(F,'blue')
 elif 172<=n<=180:base(B,'',True)
 elif n in [13,15,17,18,143,154,144,155,145,156]:
  row(0,.34,C,'foot')
  row(1.8,1.95,I,'faded')
  if n in (144,155,145,156):
   row(6.24,6.6,B);row(.34,.73,H)
  if n in (13,15,17,18):
   row(3.02,3.2,B);row(.34,.46,M)
  base(C)
 elif n in (25,26,48,49):
  # Service enclosures
  row(4.62,5,B);row(4.24,4.45,P)
  row(0,.24,C,'foot');row(.24,.34,M)
  x=(a+c)/2
  if c-a>3.2:
   # A pair of recessed heat exchanger returns and a shared riser
   if c-a>4.5:
    vent(x-.62,2.68,1.02,.48)
    vent(x+.62,2.68,1.02,.48)
   else:
    band(x-1.04,1.96,x+1.04,3.77,M)
    band(x-1.12,1.96,x+1.12,3.91,B)
   if c-a>4.5:
    band(a+.47,.34,a+.74,4.24,P,'',True)
    band(c-.98,1.46,c-.66,4.24,P,'',True)
    band(c-1.06,.73,c-.58,1.51,B,'',True)

   col(a+.21,a+.39,B);col(c-.39,c-.21,B)
  else:
   band(x-.16,.34,x+.16,4.24,P,"",True)
  if n in (25,49):
   row(1.82,1.96,I);row(0,1.82,M);base(C)
  else:row(3.9,5,C);base(W,'cool')
 else:
  top=hi[1]
  # Portal returns are hard zinc. The uncut wall is masked for paired doorway heads.
  if (k==0 and n in (2,3,5,6,138,139,149,150) and t in (-27,-23,3,6.2)) or (k==2 and n in (8,9,22,23,45,46) and abs(t) in (6.95,5.85,8.55)):
   row(0,.5,H);base(M)
  if k==2 and abs(t)==10:
   if n in (138,140,139,149,151,150):
    band(-5.,0.,7.,2.6,M,'ceiling')
   row(top-.26,top,B);base(C);return masks
  if k==2 and n in (2,3,4,5,6,7):portal(-27,-23,0,2.6)
  if k==0 and n in (8,9,10):portal(6.95,9,0,3.4)
  if k==0 and n in (22,23,24):portal(-8.55,-5.85,0,3.5)
  if k==0 and n in (45,46,47):portal(5.85,8.55,0,3.5)
  if k==2 and 138<=n<=152:portal(3,6.2,3,5.65)
  if n in (140,151):row(2.7,3,B)
  if n in (1,8,23,45,138,149,139,150,20,21,43,44):
   inside=(k==0 or abs(t)==9)
   if inside:
    if n==1:
     vent(-5.5,.54,1.31,.55)
     band(5.66,.22,5.98,3.61,P,"",True)
    if n==8:
     vent(-1.09,.69,1.52,.55)
     band(1.39,.22,1.67,4.10,P,"",True)
    if n in (23,45) and k==0:
     if t in (-13,13):
      band(1.1,.22,1.48,4.54,P,"",True)
      band(1.58,.22,1.92,4.54,P,"",True)
      vent(-3.1,.60,1.71,.61)
     else:
      band(-.84,.22,-.53,4.54,P,"",True)
      vent(.89 if n==23 else 1.41,2.43,1.86,.51)
    if n in (138,149):
     vent(-6.1,.55,1.83,.54)
    if n==139:vent(9.7,.61,1.66,.55)
    if n==150:band(8.36,.22,8.72,5.65,P,"",True)
    y={1:3.61,8:4.10,23:4.54,45:4.54}.get(n,top-.95)
    row(y,y+(.27 if top==6.6 else .24),P)
    if n in (1,8,23,45):
     for x in ([-7.34,-2.34,2.65,7.65] if n==1 else [-4.68,4.68]):
      if a+.19<x<c-.2:col(x,x+.14,B)
    if n in (138,149):
     for x in [-8.71,-4.84,-.97,2.5]:col(x,x+.16,B)
    if n in (139,150):col(11.83,12.0,B)
  if top>=5:
   row(top-.26,top,B)
  row(0,.22,C,'foot')
  if n in [140,151]:base(C)
  elif n in [141,152,4,7,10,24,47]:base(M)
  else:
   row(3.95,8,C,'high')
   base(W,'east' if room=='sluice' else '')
 return masks
def tex(u,v,s,code,vertical,tint,n):
 a,b,c,e=s
 if code in up:
  frac=(u-a)/(c-a) if vertical else (v-b)/(e-b)
  i=up.index(code)
  # 10-texel bleed protection between adjacent strips. 
  if tint=='post':
   frac=((u-a)/(c-a))
   frac=.09+.82*frac
  if tint=='yellow':
   i=2
   frac=.44+.12*frac
  if tint=='band':
   frac=.13+.74*frac
  return ((v if vertical else u)/(3.52 if code in (H,Q) else 4),1-(i+.902-.804*frac)/8)
 if code in (W,'O'):return (u/4+(.5 if n%2 else 0), .01+v/4)
 if code in (T,'E') and n==42:return ((-v+.45)/4,(u-.42)/4)
 if code==C:return (u/4,v/4)
 return (u/4,v/4)
def grid(a,b,step):
 if b-a<=step+.000001:return [(a,b)]
 pitch=.38 if step<=.41 else step
 seg=[a]+[pitch*i for i in range(math.floor(a/pitch)+1,ceil(b/pitch)) if a+.052<pitch*i<b-.052]+[b]
 return [p for x,y in zip(seg,seg[1:]) for p in split(x,y,step+.0001)]
# Radius and height of exposed arrises. The original plane is retained up to a
# cut 6.5 cm before the outside corner. Two tangent faces meet on the fillet.
posts=[13,15,17,18,25,26,48,49,143,154,144,145,155,156,147,158]
arris={}
for n in posts:
 _,l,h=solids[n]
 for sx in (-1,1):
  for sz in (-1,1):
   x,z=(l if sx<0 else h)[0],(l if sz<0 else h)[2]
   if x in (-22.,-21.,-14.,14.,21.) or abs(z)==9:continue
   arris[x,z]=(l[1],h[1],-sx,-sz)
def channel(room,s):
 # Cut cast slots through the walking surface to a silt bed. Each bevel
 # occupies the original floor, with edges sewn to the paving at both sides.
 a,b,c,d=s
 for start,end in split(b,d,.162):
  mid=(start+end)*.5
  def ring(l,r,z,q,y):
   return [(l,y,z),(l,y,q),(r,y,q),(r,y,z)]
  ext=ring(a,c,start,end,0.)
  rim=ring(a+.043,c-.043,mid-.044,mid+.044,0.)
  bed=ring(a+.053,c-.053,mid-.033,mid+.033,-.025)
  for j in range(4):
   k=(j+1)%4
   front=[ext[j],ext[k],rim[k],rim[j]]
   raw(room,front,[(x/4,z/4) for x,y,z in front],'N','',251)
   lip=[rim[j],rim[k],bed[k],bed[j]]
   raw(room,lip, [((z if j%2==0 else x)/4,.935+y*.39) for x,y,z in lip],'s','smoke',251)
  raw(room,bed,[(z/4,.682+(x-a)*.11) for x,y,z in bed],'b','',251)
def shell():
 for n,(room,lo,hi) in solids.items():
  if room not in data:continue
  for k,(i,j) in enumerate(axes):
   orig=(lo[i],lo[j],hi[i],hi[j])
   for d,t in [(-1,lo[k]),(1,hi[k])]:
    if (k==0 and t==-31) or (k==1 and t<0) or (k!=1 and hi[1]<=0):continue
    cuts=[]
    for m,(other,l,h) in solids.items():
     if n==m: continue
     if l[k]<t+d*.0001<h[k]:
      cuts.append((l[i],l[j],h[i],h[j]))
    if n==137:
     for z in [-9,6.2]:cuts.append((-4.5,z,1.5,z+2.8))
    if n in [142,153] and k==0 and d<0: continue
    if n==1 and k==1:cuts.append((-31,-10,-30.095,10))
    left=[orig]
    for cut in cuts:
     left=[q for r in left for q in rectdiff(r,cut)]
    if not left:continue
    # split boundaries of sloped abutments
    slope=n in (138,149) and k==2 and abs(t) in (9,10)
    foot=-4.5 if abs(t)==9 else -11
    if slope:
     for x in (foot,foot+6):
      left=[s for r in left for s in (crop(r,(-40,-40,x,40)),crop(r,(x,-40,40,40))) if s]
    if n in posts:
     for axis in (i,j):
      if axis==1:continue
      for pos in (lo[axis]+.065,hi[axis]-.065):
       halves=((-40,-40,pos,40),(pos,-40,40,40)) if axis==i else ((-40,-40,40,pos),(-40,pos,40,40))
       left=[s for r in left for half in halves if (s:=crop(r,half))]
    masks=style(n,k,t,d,orig)
    def position(u,v):
     p=[0.,0.,0.];p[k]=t;p[i]=u;p[j]=v
     return p
    for s,code,tint,vertical in masks:
     new=[]
     for r in left:
      sub=crop(r,s)
      if not sub:
       new.append(r);continue
      new.extend(rectdiff(r,s))
      a,b,c,e=sub
      if k==1 and code==Q and vertical and n in (0,137,19,42) and c-a>.22 and e-b>.28:
       channel(room,sub)
       continue
      back=(k==2 and abs(t)==10) or (k==1 and d>0 and t>=5)
      step=.96 if back else .39
      if back and code==M and k==2:step=.395
      for x,w in grid(a,c,step):
       for y,h in grid(b,e,step):
        poly=[(x,y),(w,y),(w,h),(x,h)]
        if slope and x>=foot-.00001 and w<=foot+6.00001:
         poly=clip(poly,lambda u,v:v-.5*(u-foot))
        if not poly:continue
        if d!=(1 if k==2 else -1):poly.reverse()
        # Alternate matched 4 m courses at panel joints.
        mat=code
        if code==T and (n in (42,142,153)):mat='E'
        if code==W and n in (1,23,45,149,26,48,21,43):mat='O'
        if n in (148,159,160,163) and code==G and tint!='band':
         mat='Y'
        if n in (171,176) and code==F:mat='V'
        if code==B and (tint=='ceiling' or e-b>1.5 and c-a>.45):mat='N'
        if code==M and n in (25,49) and k!=1:mat='N'
        if code==P:
         mat='N' if n in (25,26,48,49,170) else (W if s[1]<3.8 and (y+h)*.5<3.9 else C)
        raw(room,[position(*p) for p in poly],[tex(*p,s,mat,vertical,tint,n) for p in poly],mat,tint,n)
     left=new
    assert not left,(n,k,d,left)
def ramps():
 for sign in [-1,1]:
  n=200+sign
  # closure of solid wedge
  for x,w in split(-4.5,1.5,.375):
   for y,h in split(0,3,.375):
    poly=clip([(x,y),(w,y),(w,h),(x,h)],lambda a,b:(a+4.5)*.5-b)
    if poly:
     if sign>0:poly.reverse()
     raw('yard',[(u,v,sign*6.2) for u,v in poly],[(u/4,v/4) for u,v in poly],C,'',n)
  for z,q in split(6.2,9,.375):
   for y,h in split(0,2.6,.375):
    poly=[(z,y),(q,y),(q,h),(z,h)]
    if sign>0:poly.reverse()
    raw('yard',[(1.5,v,sign*u) for u,v in poly],[(u/4,v/4) for u,v in poly],C,'',n)
  # stepped non-slip cast nosings contained in the slope tolerance
  for m in range(16):
   x=-4.5+.375*m
   for l,r in [(0,.305),(.305,.375)]:
    for z,q in [(6.2,6.36),(6.36,6.68),(6.68,7),(7,7.3),(7.3,7.6),(7.6,7.9),(7.9,8.2),(8.2,8.52),(8.52,8.84),(8.84,9)]:
     poly=[(x+l,z),(x+r,z),(x+r,q),(x+l,q)]
     if sign>0:poly.reverse()
     code=I if z in (6.2,8.84) else (M if l else T)
     pts=[(u,.5*(u+4.5)+0,sign*v) for u,v in poly]
     raw('yard',pts,[tex(u*1.118,v,(0,z,4,q),code,False,'',n) for u,v in poly],code,'yellow' if code==I else '',n)
def cliff():
 # West rim, continuous irregular bedding planes, progressively set back above the coping
 rng=random.Random(108)
 N=104
 rs=[]
 # One continuous wall of windcut strata folded across dry gullies
 # Stagger the thickness of the beds. The joint masks run through many
 # layers instead of shifting the height of the entire stack.
 depths=[(0.,.095)]
 for h,dep in [(1.13,.46),(1.57,.36),(3.45,.44),(3.88,.32),(4.51,.24),(6.51,.43),(7.31,.36),(9.37,.54),(9.84,.42),(10.47,.51)]:
  t=depths[-1][0]
  sc=rng.uniform(.47,1.3)
  for f,d in [(.11,.18),(.73,.05),(.89,0),(.95,.08),(1,.31)]:
   depths.append((t+f*(h-t),dep+(d-.1)*sc))
 for j,(h,depth) in enumerate(depths):
  row=[]
  for i in range(N+1):
   z=-10+20*i/N
   if j:
    z+=(.034*sin(i*3.04)+.032*sin(.38*i+h)) if 0<i<N else 0.
    def shelf(z,k,w):return .5+.5*math.tanh((z-k)/w)
    peak=10.45+.28*sin(z*.72)+.14*sin(z*3.)+.096*sin(z*7.4)
    peak-=3.82*shelf(z,3.15,.43)+1.48*shelf(z,5.72,.34)-.91*shelf(z,7.26,.42)
    peak-=1.32*(1-shelf(z,-3.37,.21))+2.79*(1-shelf(z,-7.35,.31))
    peak-=2.79*max(0,abs(z)-8.79)
    # Narrow fault bands, broad terraces cut away at the rim
    q=z+.063*h+.06*sin(h*1.9)
    k=.24*math.exp(-((q+4.1)/.18)**2)+.33*math.exp(-((q-.35)/.16)**2)+.35*math.exp(-((q-4.22)/.26)**2)+.16*math.exp(-((q+1.58)/.15)**2)
    off=.077*sin(q*1.62)+.048*sin(q*4.83+.37*h)+.028*sin(q*9.22)+.139*math.tanh(2*sin(z*.89+h*.24))
    off+=.054*sin(h*4+.22*z)+rng.uniform(-.028,.028)
    depth_i=depth+off+k+.12*shelf(h,7.24,.4)
    x=-30-max(.042,min(.998,depth_i))
    # At erosion cuts the lower layers remain level
    lev=max(0.,h-peak*.55)/max(.1,10.47-peak*.55)
    rise=h-lev*(10.47-peak)
    y=5+rise*(1+.017*sin(z*1.23+h*.26))+.12*sin(z*.83+h*.6)*min(h,1)+.046*sin(z*4.65+h*.16)*min(h,1)
   else:x,y=-30.095,5.
   row.append((x,y,z))
  rs.append(row)
 # Unroll the overhangs along the surveyed rock section.
 heights=np.array(rs)
 arc=np.vstack([np.zeros((1,N+1)),np.cumsum(np.linalg.norm(np.diff(heights,axis=0),axis=2),axis=0)])
 def st(i,j):
  x,y,z=rs[j][i]
  return ((z+.043*sin(y*1.26))/4,(.16*arc[j,i]+.84*(y-5)+.09*sin(z*.42))/4)
 for j,(ra,rb) in enumerate(zip(rs,rs[1:])):
  for i in range(N):
   p=[ra[i],rb[i],rb[i+1],ra[i+1]]
   raw('gate',p,[st(i,j),st(i,j+1),st(i+1,j+1),st(i+1,j)],R,'ledge' if j%5==0 else ('cap' if j%5==4 else ''),202)
def collect():
 shell();ramps();cliff()
 if __name__=='__main__':
  for room,faces in data.items():
   print(room,len(faces),Counter(v[-1] for v in faces))
  print('pre-sew',sum(len(f[0])-2 for ff in data.values() for f in ff))
if __name__=='__main__':collect()
def line(p,q):
 v=[i for i in range(3) if p[i]!=q[i]]
 if len(v)==1:
  i=v[0];return (i,p[(i+1)%3],p[(i+2)%3])
 if len(v)==2 and v==[0,1] and abs(p[2]) in (6.2,9) and all(abs(t[1]-(t[0]+4.5)*.5)<.00004 for t in (p,q)):
  return (0,'ramp',p[2])
 return None
def sew():
 # Merge T junctions and promote the same samples into UV and lighting domains.
 links=defaultdict(set)
 for room,faces in data.items():
  for ps,*_ in faces:
   for p,q in zip(ps,ps[1:]+ps[:1]):
    ln=line(p,q)
    if ln:links[ln].update((p,q))
 for room,faces in data.items():
  new=[]
  for ps,uv,*rest in faces:
   vs=[];us=[]
   for k,p in enumerate(ps):
    q=ps[(k+1)%len(ps)]
    vs.append(p);us.append(uv[k])
    ln=line(p,q)
    if ln:
     i=ln[0]
     for r in sorted(links[ln],key=lambda r:r[i],reverse=p[i]>q[i]):
      if (p[i]-r[i])*(q[i]-r[i])<0:
       t=(r[i]-p[i])/(q[i]-p[i])
       vs.append(r);us.append(tuple(a+t*(b-a) for a,b in zip(uv[k],uv[(k+1)%len(ps)])))
   new.append((vs,us,*rest))
  data[room]=new
def stats():
 ntri=0
 for room,faces in data.items():
  vert=set();edges=Counter();nt=0
  for ps,*_ in faces:
   nt+=len(ps)-2;vert.update(ps)
   for p,q in zip(ps,ps[1:]+ps[:1]):
    edges[tuple(sorted((p,q)))]+=1
  ntri+=nt
  print(room,'tris',nt,'vertices',len(vert),'edges',Counter(edges.values()), 'tiny',sum(math.dist(*e)<.028 for e in edges))
 print('total',ntri)
if __name__=='__main__':sew();stats()
def reduce():
 # Contract redundant split points at joins while preserving all plan coordinates.
 anchors=[{p[k] for _,lo,hi in solids.values() for p in (lo,hi)} for k in range(3)]
 anchors[0].update([-4.5,1.5])
 keep=set()
 for room,faces in data.items():
  for ps,_,_,_,n,_ in faces:
   if n>=199 or n in (148,159):keep.update(ps)
 def cost(p):
  return 100*(p in keep)+10*sum(v in aa for v,aa in zip(p,anchors))-sum(abs(v/.8-round(v/.8))<.0001 for v in p)
 edge=set()
 for room,faces in data.items():
  for ps,*_ in faces:
   for p,q in zip(ps,ps[1:]+ps[:1]):
    if math.dist(p,q)<.054 and line(p,q):
     edge.add(tuple(sorted((p,q))))
 replace={};used=set()
 for p,q in sorted(edge,key=lambda t:math.dist(*t)):
  if p in used or q in used:continue
  if cost(p)>cost(q):p,q=q,p
  i=line(p,q)[0]
  if line(p,q)[1]!="ramp" and (p[i] in anchors[i] or p in keep):continue
  replace[p]=q;used.update([p,q])
 for room,faces in data.items():
  clean=[]
  for ps,uv,*rest in faces:
   vs=[];us=[]
   for p,u in zip(ps,uv):
    q=replace.get(p,p)
    if q not in vs:vs.append(q);us.append(u)
   if len(vs)>=3 and sum(max(l)>min(l) for l in zip(*vs))>=2:clean.append((vs,us,*rest))
  data[room]=clean
def profile(p):
 x,y,z=p
 # Keep the surveyed tangent at each corner. Offset the roundover's
 # two shoulders instead of cutting back the outer limit of a sightline.
 for (ax,az),(bottom,top,s,r) in arris.items():
  if not bottom+.05<=y<=top-.05:continue
  wear=.0178+.0021*math.sin(y*24+z*11.7+x*5)
  if x==ax and abs(z-az-.065*r)<.0001:return key((x-s*wear,y,z))
  if z==az and az!=6.95 and abs(x-ax-.065*s)<.0001:return key((x,y,z-r*wear))
 # lands, flanges and webs are modelled inside the collision allowance
 if -4.5001<=x<=1.5001 and 6.21<=abs(z)<=8.99 and abs(.5*(x+4.5)-y)<.0001:
  f=(x+4.5+.000001)%.375
  return (x,y+min((f/.305),(.375-f)/.07)*.024,z)
 if 5.65<y<6.75 and x in (-8.15,-6.6) and abs(z)<6.9:
  x+=.024*(1 if x==-8.15 else -1)
 return key((x,y,z))
def build():
 for r in rooms:data[r]=[]
 collect();sew();reduce();sew()
 import solar;solar.split(data,solids)
 return data
if __name__=='__main__':reduce();sew();stats()
def tris(ps):
 # Clip convex ears, retaining collinear boundary samples along material seams.
 if len(ps)==3:return [(0,1,2)]
 dd=[max(x)-min(x) for x in zip(*ps)]
 axis=dd.index(min(dd))
 if min(dd)>0:
  if ps[0][0]<-30 and ps[0][1]>=5:
   if len(ps)==4:return [(0,1,2),(0,2,3)]
   axis=0
  elif -4.51<ps[0][0]<1.51:axis=1
  else:axis=dd.index(min(dd))
 p=[(v[(axis+1)%3],v[(axis+2)%3]) for v in ps]
 def det(i,j,k):
  a,b=p[i];c,d=p[j];e,f=p[k];return (c-a)*(f-b)-(d-b)*(e-a)
 ring=list(range(len(ps)))
 area=sum(det(0,i,i+1) for i in range(1,len(ps)-1));sign=1 if area>0 else -1
 area=abs(area)
 ts=[]
 while len(ring)>3:
  ok=[]
  for m,j in enumerate(ring):
   i=ring[m-1];k=ring[(m+1)%len(ring)]
   s=det(i,j,k)*sign
   if s<1e-9 or s>=area-1e-9:continue
   if any(all(det(a,b,h)*sign>=-1e-10 for a,b in [(i,j),(j,k),(k,i)]) for h in ring if h not in (i,j,k)):continue
   ok.append((s/(math.dist(p[i],p[k])**2),m,s,(i,j,k)))
  if not ok:raise ValueError((ps,area,ts,ring))
  _,m,s,tri=max(ok)
  ts.append(tri);del ring[m];area-=s
 ts.append(tuple(ring))
 return ts
def arrays(faces):
 vert={};tri=[];meta=[];uvs=[]
 for ps,uv,mi,tint,n,code in faces:
  ids=[]
  for p in ps:
   q=profile(p);ids.append(vert.setdefault(q,len(vert)))
  for face in tris(ps):
   tri.append([ids[i] for i in face]);meta.append((mi,tint,n,code));uvs.append([uv[i] for i in face])
 return np.array(list(vert)),np.array(tri),np.array(uvs),meta
if __name__=='__main__':
 for room,faces in data.items():
  v,t,uv,meta=arrays(faces)
  q=v[t];norm=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);area=np.linalg.norm(norm,axis=1)
  print(room,len(t),np.min(area),sum(area<.0001),q[np.argmin(area)].flatten())
