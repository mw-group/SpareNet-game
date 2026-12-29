"""Construct the room interiors in map axes. All cuts made before triangulation.
A boundary representation: discard the internal spans first, then skin individual
patches with continuous folded profiles. Coordinates in plan metres."""
from math import *
import collections,random,json
from bisect import bisect_left,bisect_right
plan=json.load(open('refs/plan.json'))
NAMES=['offices','vault','lab']
def rnd(x):return round(x,5)
def xyz(p):return tuple(map(rnd,p))
def cuts(a,b,step):
    n=max(1,ceil((b-a-.0001)/step))
    return [rnd(a+i*(b-a)/n) for i in range(n+1)]
def ticks(a,b,step):
    if b-a<=step:return [a,b]
    t=rnd(ceil((a+.14)/step)*step)
    if t>a+step:t-=step
    return [a]+[rnd(t+i*step) for i in range(ceil((b-t)/step)) if a+.0001<t+i*step<b-.0001]+[b]
def pairs(seq):return zip(seq,seq[1:])
def intervals(seq,step):
    out=[seq[0]]
    for a,b in pairs(seq): out.extend(cuts(a,b,step)[1:])
    return out
def dif(a,b):return tuple(i-j for i,j in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):
    x,y,z=a;u,v,w=b
    return y*w-z*v,z*u-x*w,x*v-y*u
def lerp(a,b,w):return tuple(i*(1-w)+j*w for i,j in zip(a,b))
polys=[]
def patch(pp,uv,style,flip=False,gain=1):
    p=[xyz(x) for x in pp]
    if flip:p.reverse();uv=uv[::-1]
    if len(set(p))<len(p):
        ii=[i for i,x in enumerate(p) if x!=p[i-1]]
        p=[p[i] for i in ii];uv=[uv[i] for i in ii]
    if len(p)>2:polys.append((room,p,uv,style,gain))
def flat(u,v):return u*.25,-v*.25

def span(a,b,x):return (x-a)/(b-a)
def grid(P,us,vs,style,UV=flat,flip=False,gain=1):
    for a,b in pairs(us):
        for c,d in pairs(vs):
            abcd=[(a,c),(b,c),(b,d),(a,d)]
            patch([P(u,v) for u,v in abcd],[UV(u,v) for u,v in abcd],style,flip,gain)
def rectdiff(r,q):
    a,b,c,d=r;l,h,j,k=q
    if a>=h or b<=l or c>=k or d<=j:return [r]
    parts=[]
    if c<j:parts.append((a,b,c,j));c=j
    if d>k:parts.append((a,b,k,d));d=k
    if a<l:parts.append((a,l,c,d))
    if b>h:parts.append((h,b,c,d))
    return parts
solids=[]
def add(id,m,a,b):solids.append((id,m,xyz(a),xyz(b)))
S=plan['solids']
for i,s in enumerate(S):
    n=s['object'][5:]
    if n in NAMES and i<180:
        add(i,n,s['min'],s['max'])
# High end returns and dropped roof soffits
add(200,'vault',(-15,5,-22),(-14,7.4,-10))
add(201,'vault',(7,5,-22),(8,7.4,-10))
for i,(m,l,r,y) in enumerate(zip(NAMES,[-30,-14,7],[-14,7,30],[5,7.4,5])):
    add(210+i,m,(l,y,-22),(r,y+.26,-10))
# Interior skin of the boundary, exactly to the neighbour's reveals.
for i,(m,l,r,y,a,b,c,d) in enumerate([('offices',-30,-14,5,-27,-23,0,2.6),('vault',-14,7,7.4,3,6.2,3,5.65),('lab',7,30,5,23,27,0,2.6)]):
    for j,(x,u,z,v) in enumerate([(l,a,0,y),(b,r,0,y),(a,b,c,c),(a,b,d,y),(a,b,0,c)]):
        if u>x and v>z:add(220+i*6+j,m,(x,z,-10),(u,v,-9))
# Ramp exclusion envelope. Replace its exposed skin with the actual wedge.
add(250,'vault',(-11,0,-12.8),(-5,3,-10))
# (normal dimension, chart horizontal, chart vertical, positive winding)
axes=[(0,2,1,-1),(1,0,2,-1),(2,0,1,1)]
def skin():
    for i,m,lo,hi in solids:
        for k,u,v,w in axes:
            for s,t in [(-1,lo[k]),(1,hi[k])]:
                if i in (52,62,97) and (k,s)!=(1,1):continue
                if 210<=i<220 and (k,s)!=(1,-1):continue
                if 220<=i<250 and (k,s)!=(2,-1):continue
                if i in (200,201) and (k!=0 or t not in (-14,7)):continue
                if i==250 and (k,s)!=(0,1):continue
                if k==1 and (t<=0 and s<0 or t>=dict(vault=7.4,lab=5,offices=5)[m] and s>0):continue
                if k==0 and (t==-31 or t==31):continue
                if k==2 and (t==-23 or (t==-10 and s>0)):continue
                rr=[(lo[u],hi[u],lo[v],hi[v])]
                for j,other,p,q in solids:
                    if i==j or not rr:continue
                    if ((p[k]<=t<q[k]) if s>0 else (p[k]<t<=q[k])):
                        rr=[rect for r in rr for rect in rectdiff(r,(p[u],q[u],p[v],q[v]))]
                for a,b,c,d in rr:
                    if k==0 and ((t==-14 and s==1) or (t==7 and s==-1)):
                        c=max(c,-22)
                    if k==0 and (t==-15 or t==8) and c< -22:c=-22
                    if c<d and a<b:
                        yield m,i,k,t,s,(a,b,c,d),w*s<0

# Interlocking inlays, component profiles and lining panels.
from fixtures import hatch,windowrow,throat,bundle,pad,frame,tray,i_beam,parapet,pier
def portal(P,r,F,header=False):
    hatch(P,r,F,'danger' if header else 'bolt',not header,.028,1.18)
def soffit(P,r,F):
    a,b,c,d=r
    if room=='vault' and d<=-20.4:
        grid(P,cuts(a,b,.39),cuts(c,d,.39),'ceiling',flat,F,.79);return
    xs=cuts(a,b,5.3 if room=="vault" else 4.54)
    for i,(l,h) in enumerate(pairs(xs)):
        ux=[l,l+.12,l+.37,h-.37,h-.12,h]
        ht=[.24,.24,0,0,.24,.24]
        if i==0:ht[:3]=[0]*3
        if i==len(xs)-2:ht[-3:]=[0]*3
        start=-20.4 if room=='vault' else -22
        for j,(x,X) in enumerate(pairs(ux)):
            st=['bolt','cast','cast','cast','bolt'][j]
            if not ht[j] and not ht[j+1] and j!=2:continue
            if j==2:
                if i==0:x=l
                if i==len(xs)-2:X=h
            if j==2 and d-c>2.25 and ((room=='vault' and i in (1,3)) or (room=='offices' and i in (1,2)) or (room=='lab' and i in (1,4))):
                centre=(x+X)/2+.41
                lo,hi=centre-.36,centre+.36
                for L,R in [(x,lo),(hi,X)]:
                    grid(P,cuts(L,R,.395),cuts(c,d,.39),'ceiling',flat,F,.81)
                tray(P,(lo,hi,c,d),F,i)
                continue
            Z=intervals([c]+([start+.27] if c==start else [])+([-10.27] if d==-10 else [])+[d],.393)
            grid(lambda x1,z:P(x1,z,(ht[j]+span(x,X,x1)*(ht[j+1]-ht[j]))*min(1,(z-start)/.27,(-10-z)/.27)),cuts(x,X,.392),Z,'ceiling' if st=='cast' and j==2 else st,flat if st=='cast' else lambda x1,z:(z/3,span(x,X,x1)),F,[1,.76,.88,.85,1][j])

def lining(P,r,F,i,k,t,s):
    a,b,c,d=r
    # Special sections, in local horizontal/height coordinates
    def band(a,b,lo,hi,st,step=.8,gain=1):
        if hi-lo<.0001 or b-a<.0001:return
        if st=='enamel':
            uv=lambda x,y:((x+(.31*i)%4)/4,1-(y+.02)/4)
        elif st in ['cast','steel','deck']:uv=flat
        else:uv=lambda x,y:(x/(2.4 if st in ('jamb','danger') else 3.7),span(hi,lo,y))
        grid(P,cuts(a,b,min(.394,step)),cuts(lo,hi,min(.394,step)),st,uv,F,gain)
    if i==70:throat(P,F);return
    if i in (107,108,109,68,69,64,79):
        if i in (107,108,109):
            if b-a>2.5:
                l=a+.27*(b-a);h=l+.85
                band(a,l,c,d,'duct',.8,.86)
                hatch(P,(l,h,c,d),F,'vent',False,-.026)
                band(h,b,c,d,'duct',.8,.86)
            else:band(a,b,c,d,'duct',.8,.86)
        elif i in (68,69,64):
            i_beam(P,r,F,i)
        else:band(a,b,c,d,'bolt' if i!=79 else 'brass')
        return
    if i in (65,66,67):
        if k==2:
            parapet(P,r,F);return
        band(a,b,c,c+.12,'skirt')
        if k==2 and b-a>2:
            grid(P,cuts(a,b,.8),[c+.12,d-.18],'rib',lambda u,v:(span(a,b,u),span(d-.18,c+.12,v)),F)
        else:band(a,b,c+.12,d-.18,'steel')
        band(a,b,d-.18,d,'brass')
        return
    if i in (77,78):
        if k==2:
            pier(P,r,F,i==77);return
        for lo,hi,st in [(0,.15,'skirt'),(.15,.76,'danger'),(.76,5.99,'cast'),(5.99,6.29,'bolt'),(6.29,6.85,'steel')]:
            band(a,b,max(c,lo),min(d,hi),st,.46 if k==2 and st=='cast' else .8)
        return
    if i in (55,56,100,101) and k==2:
        for x,X,st in [(a,a+.14,'bolt'),(a+.14,b-.14,'steel'),(b-.14,b,'bolt')]:
            band(x,X,c,d,st)
        return
    rr=[r]
    def inset(bounds,fn,*args):
        nonlocal rr
        l,h,j,n=bounds
        if not(a-1.e-4<=l<h<=b+1.e-4 and c-1.e-4<=j<n<=d+1.e-4):return
        left=sum(max(0,min(x1,h)-max(x,l))*max(0,min(y1,n)-max(y,j)) for x,x1,y,y1 in rr)
        if abs(left-(h-l)*(n-j))>.00001:return
        rr=[q for rr0 in rr for q in rectdiff(rr0,bounds)]
        fn(P,bounds,F,*args)
    if k==0 and i in (55,56,100,101):
        side=b if i in (55,100) else a
        inset((side-.26,side,0,2.6) if side==b else (a,a+.26,0,2.6),portal)
    if i in (57,102,223,235) or i==229 and c==5.65:
        inset((a,b,c,c+.29),portal,True)
    if i in (220,233,226,227,232) or i==221 and a==-23:
        for doorL,doorR,bt,top in [(-27,-23,0,2.6),(23,27,0,2.6),(3,6.2,3,5.5)]:
            if b==doorL:inset((b-.23,b,bt,top),portal)
            if a==doorR:inset((a,a+.23,bt,top),portal)
    if i in (103,104,105,106,58,59,76) and c==0:
        if b-a>1.6 and (i not in (105,76) or k==2):
            inset((a+.19,b-.19,1.02,2.79 if i not in (59,58) else 2.57),windowrow,i)
            if k!=2 or i not in [103,104]:inset((a+.37,min(a+1.23,b-.24),.34,.68),hatch,'vent')
            if b-a>5 and i!=58:inset((b-1.38,b-.39,.34,.68),hatch,'vent')
        elif b-a>=1.24:
            inset((a+.2,b-.2,.76,2.51),hatch,'cable',True)
        if i in (103,104,105,106) and d>3 and b-a>1.45:
            inset((a+.13,b-.13,2.87,3.06),hatch,'cable')
    if i==58 and k==0:
        inset((a+.22,b-.22,2.66,2.98),hatch,'cable')
    if i==58 and k==2:
        inset((a+.37,b-.37,2.78,3.18),hatch,'light')
    if i==54:
        inset((-28.8,-19.4,3.12,3.41),hatch,'cable')
        inset((-24.9,-19.5,1.13,2.68),windowrow,i)
        inset((-18.97,-18.59,.2,4.8),hatch,'cable',True)
    if i==53:
        inset((-20.82,-10.78,3.27,3.62),hatch,'cable')
        inset((-16.29,-11.18,1.21,2.76),windowrow,i)
        inset((-19.82,-17.93,2.58,3.16),hatch,'vent')
    if i==99:
        inset((16.55,21.36,1.02,2.79),windowrow,i)
        inset((22.47,22.82,.27,3.7),hatch,'cable',True)
        inset((8.93,11.58,2.78,3.29),hatch,'vent')
    if i==56 and k==0 and t==-14 and c==0:
        inset((-14.04,-11.27,2.53,2.91),hatch,'light')
        inset((-13.87,-11.47,2,2.31),hatch,'cable')
    if i==57 and t==-15:
        inset((-17.74,-15.77,2.98,3.31),hatch,'light')
    if i in (221,232,98) and b-a>4.5:
        inset((a+1,a+1.42,.16,3.67),hatch,'cable',True)
        inset((a+1.8,b-.39,2.78,3.3),hatch,'vent')
    if i==63 and a==-1.4 and c==0:
        inset((-.24,4.31,3.77,4.15),hatch,'cable')
    if i==63:
        inset((-.94,-.47,.19,4.84),hatch,'cable',True)
        inset((.36,3.8,2.84,3.4),hatch,'vent')
    if i==226 and c==3:
        inset((-9.1,-1,4.01,5.37),windowrow,i)
        inset((-.59,-.23,3,5.5),hatch,'cable',True)
    if i==71 and k==2:
        inset((a+.1,b-.1,1.19,1.71),hatch,'gauge')
    if i==63 and a==-1.4 and c==0:
        inset((.71,2.86,1.15,1.8),hatch,'gauge')
        inset((.59,3.2,1.92,2.22),hatch,'cable')
    if i in [103,104] and k==2 and c==0:
        inset((a+.44,b-.44,.32,.87),hatch,'gauge')
    if i==98 and c==0:
        inset((-14.67,-12.71,1.16,1.72),hatch,'gauge')
    if i==226 and c==0 and a==-5:
        inset((-3.9,-1.98,1.15,1.68),hatch,'gauge')
        inset((.4,.87,.19,2.6),hatch,'cable',True)
        inset((-3.95,-1.92,1.93,2.22),hatch,'cable')
    if i==226 and c==3:
        inset((-12.28,-9.78,3.54,3.92),hatch,'light')
    if i in (71,76) and b-a>1.6:
        inset((a+.2,b-.2,3.51,4.1),hatch,'vent')
    if i==232 and c==0 and a==8:
        inset((12.83,15.3,2.22,2.54),hatch,'light')
        inset((11.39,11.78,.22,2.78),hatch,'cable',True)
    if i in (200,201):
        inset((-20,-13,6.39,6.96),hatch,'vent')
    if i in (55,56,100,101) and k==0 and b-a>3:
        inset((a+.54,a+.86,.18,4.03),hatch,'cable',True)
    for x,X,y,Y in rr:
        for lo,hi,st in [(0,.17,'skirt'),(.17,3.48,'enamel'),(3.48,3.68,'jamb'),(3.68,4.79,'cast'),(4.79,5,'bolt'),(5,8,'cast')]:
            if i in (58,59) and st=='cast':st='steel'
            if i in (103,104,105,106) and st=='cast':st='duct'
            if i in (71,76) and st=='enamel' and k==0:st='cast'
            band(x,X,max(y,lo),min(Y,hi),st,.8 if max(y,lo)<3.48 else 1.23)

def paving(P,r,F,i,k,t,s):
    a,b,c,d=r
    if i in (210,211,212):
        soffit(P,r,F);return
    rr=[r]
    def inlay(x,X,y,Y,st,vertical=False):
        nonlocal rr
        for q in rr:
            l,h,j,n=max(x,q[0]),min(X,q[1]),max(y,q[2]),min(Y,q[3])
            if h>l and n>j:
                uv=(lambda u,v:(v/2.7,span(x,X,u))) if vertical else lambda u,v:(u/2.7,span(y,Y,v))
                grid(P,cuts(l,h,.39),cuts(j,n,.39),st,flat if st in ['steel','deck','cast'] else uv,F)
        rr=[z for q in rr for z in rectdiff(q,(x,X,y,Y))]
    if s<0 and i in (107,108,109,64,79):
        lights={107:[(17.2,-17.7)],108:[(12.3,-12),(17.25,-12)],109:[(24.87,-18.62)],64:[(-1.8,-11.4),(4.31,-11.4)],79:[(-5.5,-20.7)]}
        for u,v in lights[i]:
            l,h=u-.92,u+.92
            j,n=v-.197,v+.197
            if a<l<h<b and c<j<n<d:
                hatch(P,(l,h,j,n),F,'light',False,-.028)
                rr=[z for q in rr for z in rectdiff(q,(l,h,j,n))]
    if i==62:
        for x in [-9.3,-1.88]:
            inlay(x,x+.18,-21,-17.85,'brass',True)
        inlay(-9.3,-1.7,-17.85,-17.67,'danger')
        inlay(-8.7,-2.3,-21.55,-21.21,'danger')
        inlay(-9.3,-1.7,-21.55,-17.85,'steel')
        inlay(-11,-5,-13.03,-12.8,'vent')
        inlay(-5,7,-13.03,-12.8,'bolt')
    if i==97:
        inlay(7,8,-19,-16.5,'deck')
        inlay(8,30,-21.62,-21.4,'vent')
        inlay(16,16.13,-21.4,-10,'brass',True)
        inlay(23,27,-10.28,-10,'bolt')
    if i==52:
        inlay(-15,-14,-18.5,-15,'deck')
        inlay(-27,-23,-10.28,-10,'bolt')
        inlay(-30,-15,-16.97,-16.81,'jamb')
    if i==64 and s>0:
        inlay(-5,7,-12.8,-12.57,'danger')
    for x,X,y,Y in rr:
        st='paving' if i==62 else 'floor' if i in (52,97) else 'deck' if i==64 and s>0 else 'cast' if i in (71,76) else 'steel'
        if i in (107,108,109):st='duct' if s<0 else 'steel'
        if i in (65,66,67):st='brass'
        if i in (68,69,79):st='steel'
        uv=flat
        if st in ('duct','brass'):
            uv=(lambda u,v:(v/4,span(x,X,u))) if X-x<Y-y else lambda u,v:(u/4,span(y,Y,v))
        grid(P,cuts(x,X,.39),cuts(y,Y,.39),st,uv,F)
def wedge():
    # low folded nosings stay within 24 mm of the tested climbing plane
    us=[(-11,0)]
    for j in range(18):
        x=-11+j/3.
        us.extend([(x+.284,(x+11+.284)/2-.024),(x+1/3,(j+1)/6+(.022 if j<17 else 0))])
    zs=intervals([-12.8,-12.61,-10.19,-10],.38)
    for ii,((x,h),(X,H)) in enumerate(pairs(us)):
        for j,(z,Z) in enumerate(pairs(zs)):
            st=('brass' if ii%2 else 'danger') if j in (0,len(zs)-2) else ('skirt' if ii%2 else 'deck')
            uv=flat if st=='deck' else (lambda u,v:(v/3,span(x,X,u)) if ii%2 else (u/2.7,span(z,Z,v)))
            grid(lambda u,v:(u,h+span(x,X,u)*(H-h),v),[x,X],[z,Z],st,uv,True)
    # A sloping facing plate with an upper steel stringer.
    for z,base in [(-10,3),(-12.8,0)]:
        for j,((x,h),(X,H)) in enumerate(pairs(us)):
            for k in range(4):
                p=[(x,base+(h-base)*k/4,z),(X,base+(H-base)*k/4,z),(X,base+(H-base)*(k+1)/4,z),(x,base+(h-base)*(k+1)/4,z)]
                st='cast' if base else ('bolt' if k==3 else 'steel')
                patch(p,[(p0/3.7,-h0/4) for p0,h0,_ in p] if st!='bolt' else [(x/4,1),(X/4,1),(X/4,0),(x/4,0)],st,not base)
def canyon(i):
    # weathered bedding planes, rubble shelves and a broken cap
    a,h,z=S[i]['min'];b,H,Z=S[i]['max']
    side=i==181
    start,end=(z,Z) if side else (a,b)
    rng=random.Random(i)
    us=cuts(start,end,.54)
    gridpts=[]
    for j,u in enumerate(us):
        top=H-h-(.0 if j==len(us)//2 else rng.uniform(.03,.68))
        if i==186 and u==end:top=2.28
        skew=rng.uniform(-.095,.095) if u not in (start,end) else 0
        section=[]
        for k,(v,o) in enumerate([(0,0),(.136,.052),(.203,.144),(.248,.084),(.303,.108),(.392,.195),(.433,.222),(.465,.131),(.592,.122),(.625,.182),(.672,.242),(.737,.171),(.79,.218),(.865,.314),(.92,.28),(1,.37),(.986,.62),(.94,.82),(.82,.974)]):
            hh=h+v*top+(rng.uniform(-.023,.023) if 0<k<15 else 0)
            off=o+(rng.uniform(-.045,.023) if k>0 else 0)
            x=u+skew*v
            if side:P=(a+off,hh,x)
            else:P=(x,hh,Z-off)
            section.append((P,((u+i)*.25,(-hh-off)/4)))
        gridpts.append(section)
    for j,(A,B) in enumerate(pairs(gridpts)):
        for k in range(len(A)-1):
            pts,uv=zip(A[k],B[k],B[k+1],A[k+1])
            patch(pts,uv,'rock',False,[1,.85,1.11,.97,1,.93,1.04,.94][k%8])
    for j in (0,-1):
        sec=gridpts[j]
        # return cut down to the roof line
        def rear(Y):
            return (a+1,Y,us[j]) if side else (us[j],Y,z)
        ring=[p for p,_ in sec]+[rear(h)]
        # Concave overhang cut, clip only ears that contain no other point.
        def area(a,b,c):
            k=0 if side else 2
            return ((b[1]-a[1])*(c[k]-a[k])-(b[k]-a[k])*(c[1]-a[1]))*(1 if side else -1)
        while len(ring)>=3:
            for ix,p in enumerate(ring):
                u=ring[ix-1];v=ring[(ix+1)%len(ring)]
                if area(u,p,v)<1e-7:continue
                if any(min(area(u,p,w),area(p,v,w),area(v,u,w))>=0 for w in ring if w not in (u,p,v)):continue
                patch([u,p,v],[(w[0 if side else 2]/4,-w[1]/4) for w in (u,p,v)],'rock',j==-1)
                del ring[ix]
                break
            else:raise ValueError(ring)

def returns():
    # Short mitres on high-traffic convex edges. Trim the two adjoining
    # vertical facings and the cap, then fill the exposed diagonal and foot.
    global room
    for i,which in [(58,'01'),(59,'0123'),(71,'23'),(76,'2'),(103,'01'),(104,'23'),(105,'2'),(106,'13')]:
        room=S[i]['object'][5:]
        a,_,c=S[i]['min'];b,H,d=S[i]['max']
        for j in map(int,which):
            x,u=(a,1) if not j%2 else (b,-1)
            z,v=(c,1) if j<2 else (d,-1)
            gap=.041
            old=polys[:];polys.clear()
            for record in old:
                m,p,uv,kind,g=record
                if m!=S[i]['object'][5:] or min(q[1] for q in p)>H or max(q[1] for q in p)==0 or not any(abs(w-x)+abs(t-z)<gap for w,_,t in p):
                    polys.append(record);continue
                if min(q[1] for q in p)==H and not all(q[1]==H for q in p):
                    polys.append(record);continue
                dd=[(w-x)*u+(t-z)*v-gap for w,y,t in p]
                out=[];tex=[]
                for l,h in enumerate(dd):
                    if (h>=0)!=(dd[l-1]>=0):
                        f=dd[l-1]/(dd[l-1]-h)
                        out.append(lerp(p[l-1],p[l],f));tex.append(lerp(uv[l-1],uv[l],f))
                    if h>=0:out.append(p[l]);tex.append(uv[l])
                if len(out)>=3:patch(out,tex,kind,False,g)
            A=(x+gap*u,0,z);B=(x,0,z+gap*v)
            patch([(x,0,z),A,B],[(x/4,-z/4),(A[0]/4,-z/4),(x/4,-B[2]/4)],'floor',u*v>0)
            for lo,hi in pairs([0,.17,H]):
                grid(lambda s,h:(x+u*gap*(1-s),h,z+v*gap*s),[0,1],[lo,hi],'skirt' if lo==0 else 'duct',lambda s,h:(h/4,.25+.5*s),u*v<0,1.15)

def construct():
    global room
    polys.clear()
    for room,i,k,t,s,r,F in skin():
        if i==63 and k==0:continue
        def P(u,v,depth=0):
            if k==2 and t==-10 and depth<0:
                return (u,v,-10.002)
            x=t+s*depth
            return ((x,v,u),(u,x,v),(u,v,x))[k]
        if k==1:paving(P,r,F,i,k,t,s)
        else:lining(P,r,F,i,k,t,s)
    returns()
    room='vault';wedge()
    for i in (181,182,186,187):
        room=S[i]['object'][5:];canyon(i)

def map_finish(p):
    x,h,z=p
    if z!=-10 or h>7.4:return p
    if any(a<=x<=b and c<=h<=d for a,b,c,d in ((-27,-23,0,2.6),(3,6.2,3,5.65),(23,27,0,2.6))):return p
    if h in (5.5,6.2) and (-13.8<=x<=-12.85 or 5.95<=x<=6.9):return p
    if x in (-30,30,-14,7,-15,8,31,-23,-20,22,19,-11,-5,-13.8,-12.85,5.95,6.9) and h in (0,3,4,4.6,5,5.5,6.2,7.4):return p
    return x,h,-10.016

def triangulate():
    for room,pts,style,g in topology():
        yield room,[(map_finish(p),uv) for p,uv in pts],style,g

def topology():
    # Split seams on shared lines first so there are no hanging vertices
    lines=collections.defaultdict(set)
    for m,p,uv,st,g in polys:
        for q in p:
            for k in range(3):
                lines[(k,q[k-2],q[k-1])].add(q[k])
    lines={k:sorted(v) for k,v in lines.items()}
    for m,p,uv,st,g in polys:
        pts=[]
        for j,x in enumerate(p):
            y=p[(j+1)%len(p)]
            pts.append((x,uv[j]))
            ds=[k for k in range(3) if x[k]!=y[k]]
            if len(ds)!=1:continue
            k=ds[0];a=x[k];b=y[k]
            seg=lines[(k,x[k-2],x[k-1])]
            mid=seg[bisect_right(seg,min(a,b)):bisect_left(seg,max(a,b))]
            for t in (mid[::-1] if b<a else mid):
                q=list(x);q[k]=t
                pts.append((tuple(q),lerp(uv[j],uv[(j+1)%len(p)],(t-a)/(b-a))))
        # Clip the best conditioned ears without stranding a collinear tail
        while len(pts)>3:
            scores=[]
            for j,(x,_) in enumerate(pts):
                y=pts[j-1][0];z=pts[(j+1)%len(pts)][0]
                c=cross(dif(y,x),dif(z,x))
                if dot(c,c)<1.e-17:continue
                if len(pts)==4:
                    f=pts[j-2][0]
                    r=cross(dif(y,f),dif(z,f))
                    if dot(r,r)<1.e-17:continue
                if len(pts)>4 and sum(y[k]!=z[k] for k in range(3))==1:
                    if all(dot(v,v)<1.e-16 for v in [cross(dif(z,y),dif(w,y)) for w,_ in pts if w!=x]):continue
                scores.append((dot(c,c)**.5/(dist(y,z)**2+.000001),j))
            if not scores:raise RuntimeError((st,pts))
            j=max(scores)[1];yield m,[pts[j-1],pts[j],pts[(j+1)%len(pts)]],st,g
            del pts[j]
        yield m,pts,st,g

