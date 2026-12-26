"""Hand laid courses. All distances in metres, atlas locations in top-origin pixels."""
from math import sin, cos, pi, atan2, radians, sqrt
import numpy as np

limits={'slates-a':(64,6),'slates-b':(64,6),'slates-gone':(84,8),'ridge':(56,8),'eave':(88,12),'verge':(40,6),'weight':(120,14),'beam':(44,8)}
# (centre x, centre y, available width, height, rotation, reflect)
# Each window lies in a single field of the brush painting.
quarry=[
 (496,92,112,61,0,0), (634,95,124,56,2,1), (770,93,111,61,180,1),
 (477,169,88,58,179,0),(710,168,120,55,0,1),(490,247,115,57,180,1),
 (626,247,114,55,1,0),(763,244,115,53,178,0),(572,319,91,51,180,0),
 (677,316,89,48,0,0),(785,319,82,50,-2,1),
 (69,737,108,89,9,0),(229,737,87,90,-13,0),(339,731,116,91,169,1),
 (78,723,125,82,-8,1),(308,743,129,93,8,0),(112,737,109,94,91,0),
 (352,717,103,79,5,1),(270,720,122,80,-2,1),(54,755,89,63,-7,1),
 (762,97,104,52,-2,0),(694,169,83,50,178,1),(481,97,93,53,177,0),
 (624,97,103,54,179,0),(769,248,108,51,-2,1),
 (795,536,115,95,-10,1),(345,750,116,79,3,1),
 (204,729,377,93,0,0),(210,743,382,91,180,0),
 (261,759,258,61,0,1),(777,319,78,47,181,0),
 (69,707,118,76,0,1),(354,730,86,87,91,0),
 (117,744,114,89,181,1),(636,99,110,52,0,0),
 (255,724,97,88,104,0),(319,740,108,94,-5,1)]
# Grain, splits, backs, worn cleft and the iron-black shadow tucked under a lap.
patches={
 'oak':(210,627,304,37,0,0),'oak2':(210,626,300,34,180,1),
 'split':(209,624,301,31,0,0),'shade':(113,635,104,24,179,0),
 'end':(103,629,39,36,1,1), 'end2':(184,629,43,40,0,0),
 'back':(223,654,276,8,0,1), 'wall':(250,653,215,9,180,1),
 'soot':(566,407,266,17,1,0),'pit':(646,433,369,24,0,0),
 'char':(198,895,69,91,90,0),
 'dark':(139,800,222,29,180,0),'rim':(477,19,87,26,0,0),
 'flake':(264,677,166,22,0,0),'weather':(653,370,132,20,0,0),
 'chip':(507,361,133,12,0,0),'rough':(651,383,155,40,178,1),
 'edge':(699,393,180,24,0,0),'axe':(306,624,99,25,0,0),
 'hewn':(202,635,268,26,0,0), 'knot':(599,813,75,25,0,0)}
def norm(a):return float(np.linalg.norm(a))
def unit(a):return np.array(a)/norm(a)
def mix(a,b,t):return tuple(np.array(a)*(1-t)+np.array(b)*t)
def proj(p,mat,axes=None):
    p=np.asarray(p,dtype=float)
    if axes is None:
        u=unit(p[1]-p[0]); v=unit(np.cross(np.cross(u,p[-1]-p[0]),u))
        q=p@np.array([u,v]).T
    else:q=p[:,list(axes)]
    x,y,w,h,a,flip=quarry[mat] if isinstance(mat,int) else (patches[mat] if isinstance(mat,str) else mat)
    a=radians(a)
    r=np.array([[cos(a),sin(a)],[-sin(a),cos(a)]])
    q=(q-(q.min(0)+q.max(0))/2)*[-1 if flip else 1,-1]
    size=np.maximum(q.max(0)-q.min(0),.000001)
    scale=min(w/size[0],h/size[1])
    return (q*scale)@r+[x,y]

class Craft:
    def __init__(self):
        self.tris=[]
    def face(self,p,m,d=(0,0,1),axes=None,uv=None):
        if uv is None:uv=proj(p,m,axes)
        for j in range(1,len(p)-1):
            inds=[0,j,j+1]
            a,b,c=np.array([p[i] for i in inds])
            n=np.cross(b-a,c-a)
            assert norm(n)>1e-7,(p,m)
            if np.dot(n,d)<0:inds.reverse()
            self.tris.append(([tuple(round(float(t),7) for t in p[k]) for k in inds],[tuple(uv[k]) for k in inds],m))
    def polygon(self,p,m,d=(0,0,-1),axes=(0,1)):
        # Concave boundary, retain the grain across internal diagonals.
        uv=proj(p,m,axes); q=np.array(p)[:,list(axes)]
        def turn(i,j,k):
            x,y=q[j]-q[i]; u,v=q[k]-q[i]
            return x*v-y*u
        seq=list(range(len(p)))
        if sum(turn(0,i,i+1) for i in range(len(p)-1))<0:seq.reverse()
        while len(seq)>2:
            cand=[]
            for i,j in enumerate(seq):
                a,b=seq[i-1],seq[(i+1)%len(seq)]
                if turn(a,j,b)<=1e-8:continue
                if any(min(turn(a,j,k),turn(j,b,k),turn(b,a,k))>=-1e-9 for k in seq if k not in (a,j,b)):continue
                cand.append((norm(q[b]-q[a]),i,[a,j,b]))
            _,i,inds=min(cand)
            self.face([p[k] for k in inds],m,d,uv=uv[inds])
            seq.pop(i)
    def strip(self,a,b,m,d=(0,0,1),axes=(0,1)):
        # Stitch two cut edges with the shorter diagonal at each advance.
        i=j=0
        uv=proj(a+b,m,axes)
        while i+1<len(a) or j+1<len(b):
            go=j+1==len(b) or (i+1<len(a) and norm(np.subtract(a[i+1],b[j]))<=norm(np.subtract(a[i],b[j+1])))
            inds=[i,len(a)+j,i+1 if go else len(a)+j+1]
            self.face([(a+b)[k] for k in inds],m,d,uv=uv[inds])
            if go:i+=1
            else:j+=1
    def band(self,a,b,m,d=(0,-1,0),axes=None):
        for i in range(len(a)-1):
            self.face([a[i],a[i+1],b[i+1],b[i]],m[i%len(m)] if isinstance(m,list) else m,d,axes)
D=(0,0,-1); F=(0,-1,0); B=(0,1,0); R=(1,0,0); L=(-1,0,0)
def down(p,dz,dy=0):return [(x,y+dy,z-dz) for x,y,z in p]
def crosscut(path,x):
    for a,b in zip(path,path[1:]):
        if a[0]<=x<=b[0]:return mix(a,b,(x-a[0])/(b[0]-a[0]))
    raise ValueError(x)
def lay(c,front,back,cuts,materials):
    # Cut indices for the different stones in a course, with the returning
    # corners registered to the irregular pitch of the next butt line.
    for ((i,j),(k,l)),mat in zip(zip(cuts,cuts[1:]),materials):
        c.strip(front[i:k+1],back[j:l+1],mat)
def apron(f):
    return [(x,y,.089+(z-.13)*.32) for x,y,z in f]
def tail(f):
    return [(x,y,z*.42) for x,y,z in f]
def slates(v,far):
    c=Craft()
    if far:
        f=[(-2,0,.092),(2,0,.092)]
        k=[(-2,.524,.139),(2,.524,.139)]
        r=[(-2,1.12,.0),(2,1.12,.0)]
        c.band(f,down(f,.058,.008),'edge')
        c.strip(f,k,(167,762,295,55,0,0) if v=='gone' else (27 if v=='a' else (211,699,371,66,180,0)))
        if v=='gone':
            c.strip(k,[(-2,1.12,.0),(2,1.12,.0)],(167,718,295,55,0,0))
        else:c.strip(k,r,28 if v=='a' else (210,714,361,68,0,0))
        return c
    if v=='gone':return lost()
    fa=(-2,.022,.130); fb=(2,.022,.130)
    ua=(-2,.521,.123); ub=(2,.521,.123)
    if v=='a':
        # Five butts and four head stones. The cleft piece at the right
        # of the centre joint slipped by 60mm. The wedge is its exposed break.
        f=[fa,(-1.52,.004,.137),(-1.25,.031,.125),(-1.21,.008,.139),
           (-.34,.033,.12),(.285,.015,.13),(.423,.04,.11),(1.19,0,.14),(1.24,.038,.121),fb]
        u=[ua,(-1.12,.554,.118),(-1.065,.504,.135),(-.08,.532,.122),
           (.31,.544,.13),(.36,.484,.102),(.98,.493,.118),(1.63,.543,.119),ub]
        end=[(-2,1.12,.016),(-1.18,1.12,.004),(.012,1.12,.021),(.56,1.12,.0),(1.02,1.12,.014),(2,1.12,.016)]
        # the middle cut tapers to a split in the stone
        cuts=[(-1.3,2),(-1.3,3),(-.46,4),(.34,6),(1.255,7),(1.255,8)]
        ac=[22,'weather',13,(678,316,86,52,178,0),16,'edge',(252,704,95,64,180,1)]
        bc=[(0,0),(1,1),(2,1),(3,2),(4,3),(5,3),(6,4),(8,5)]
        bm=[7,'edge',(91,704,103,73,180,0),4,'pit',21,20]
        lf=['weather','chip','pit','edge','rim','weather','edge','pit','dark']
        lu=['dark','soot','chip','edge','pit','rim','weather','edge']
    else:
        f=[fa,(-1.31,.038,.112),(-1.265,.009,.135),(-.19,0,.14),
           (-.044,.04,.114),(.03,.012,.128),(.898,.033,.12),(1.43,.004,.132),fb]
        u=[ua,(-1.32,.494,.134),(-.50,.551,.12),(-.45,.512,.134),
           (.18,.493,.119),(.39,.54,.101),(.45,.503,.137),(1.38,.55,.106),ub]
        end=[(-2,1.12,.016),(-1.414,1.12,.022),(-.405,1.12,.012),(.356,1.12,.003),(1.27,1.12,0),(2,1.12,.016)]
        cuts=[(-1.36,1),(-1.36,2),(.138,4),(.138,5),(.83,6)]
        ac=[17,'edge',(712,168,123,58,180,1),'soot',0,15]
        bc=[(0,0),(1,1),(2,2),(3,2),(5,3),(6,3),(7,4),(8,5)]
        bm=[9,24,'rough',19,'pit',(477,168,91,60,180,1),22]
        lf=['chip','pit','dark','rim','edge','weather','edge','weather']
        lu=['edge','chip','rough','edge','chip','pit','dark','edge']
    if v=='a':
        f=[p for i,p in enumerate(f) if i not in (1,5)]
        lf=['chip','pit','edge','rim','edge','pit','dark']
        cuts=[(x,i-1-int(i>5)) for x,i in cuts]
    f=apron(f); end=tail(end)
    u=[(x,y,.14 if z>=.135 or (z==.134 and x<0) else z) for x,y,z in u]
    low=down(u,.055,.009)
    mid=sorted(low+[crosscut(low,x) for x in sorted({x for x,i in cuts}) if min(abs(p[0]-x) for p in low)>.05])
    def midx(x):return min(range(len(mid)),key=lambda i:abs(mid[i][0]-x))
    c.band(f,down(f,.057,.009),lf)
    lay(c,f,mid,[(0,0)]+[(i,midx(x)) for x,i in cuts]+[(len(f)-1,len(mid)-1)],ac)
    for j in range(len(u)-1):
        k,l=midx(u[j][0]),midx(u[j+1][0])
        if l-k==1:c.face([u[j],u[j+1],mid[l],mid[k]],lu[j],F)
        else:c.strip(u[j:j+2],mid[k:l+1],lu[j],F,(0,2))
    lay(c,u,end,bc,bm)
    return c

def lost():
    c=Craft()
    # The opening changes width between courses. Cut the reveals and the
    # sarking into the same perimeter so there is no view through.
    f=[(-2,.022,.130),(-1.445,.0,.14),(-.86,.038,.112),(.683,.017,.136),(1.46,.031,.112),(2,.022,.13)]
    u=[(-2,.521,.123),(-1.41,.55,.106),(-.72,.495,.134),(.58,.532,.116),(1.27,.482,.134),(2,.521,.123)]
    r=[(-2,1.12,.016),(-1.53,1.12,.024),(-.61,1.12,.018),(.64,1.12,.013),(1.42,1.12,0),(2,1.12,.016)]
    f=apron(f);r=tail(r)
    k=down(u,.055,.009)
    k[2:4]=down(u[2:4],.055)
    bot=down(f,.057,.009)
    k[1]=mix(k[0],k[2],.45)
    c.band(f[:3],bot[:3],['edge','chip'])
    c.strip(f[:2],[k[0],k[1]],4)
    c.strip(f[1:3],k[1:3],18)
    c.strip([u[0],u[2]],k[:3],'edge',F,(0,2))
    c.strip([u[0],u[2]],[r[0],r[2]],23)
    # broken lower lip and black decking across the breach
    for i in [3,4]:
        c.band(f[i:i+2],bot[i:i+2],['edge','chip','', 'weather','edge'][i])
        c.strip(f[i:i+2],k[i:i+2],[4,16,None,7,11][i])
        c.band(u[i:i+2],k[i:i+2],['chip','edge',None,'weather','dark'][i])
        c.strip(u[i:i+2],r[i:i+2],[13,23,None,0,10][i])
    def base(p):return (p[0],p[1],0)
    a,b=[(f[j][0],.164,.0215) for j in [2,3]]
    h,j=base(k[2]),base(k[3])
    n,o=base(r[2]),base(r[3])
    c.face([a,b,j,h],(93,634,86,21,0,1),axes=(0,1))
    c.face([bot[2],bot[3],b,a],'soot',axes=(0,1))
    c.face([h,j,o,n],(118,651,96,12,0,0),axes=(0,1))
    for i,p,q,t,d in [(2,a,h,n,R),(3,b,j,o,L)]:
        c.face([f[i],k[i],q,p],'weather',d,(1,2))
        c.polygon([u[i],r[i],t,q,k[i]],'edge',d,(1,2))
        c.face([bot[i],f[i],p],'edge',d)
    # Two exposed laths, one snapped off and sagging nearly to the boards.
    def lath(path):
        a=[(x,y,z) for x,y,z in path]; b=[(x,y+.103,z-.008) for x,y,z in path]
        c.band(a,b,['split','oak'],(0,0,1),(0,1))
        c.band(a,down(a,.041),'shade',F,(0,2))
        c.band(b,down(b,.041),'back',B,(0,2))
    lath([(-.764,.174,.09),(.604,.208,.09)])
    lath([(-.657,.636,.09),(-.214,.665,.079),(.18,.708,.051)])
    lath([(.238,.673,.08),(.559,.654,.087)])
    for x,y,z,d in [(.238,.673,.08,L)]:
        t=[(x,y,z),(x,y+.103,z-.008)]
        c.face(t+down(t[::-1],.041),'end',d)
    # Loose tilted slab, the back end lodged on the right reveal.
    s=[(-.302,.352,.128),(.174,.148,.138),(.698,.888,.14),(.04,.932,.124)]
    t=down(s,.04)
    c.face(s,(320,734,134,100,15,0),axes=(0,1))
    for i,m in enumerate(['chip','weather','edge','dark']):
        k=(i+1)%len(s)
        c.face([s[i],s[k],t[k],t[i]],m,(s[k][1]-s[i][1],s[i][0]-s[k][0],0))
    return c

def ridge(far):
    c=Craft()
    # Each downturned wing has a rock lip and a folded transverse return.
    # At every lap the hidden end meets the underside of the next cap.
    if far:
        for sign in (-1,1):
            a=[(-2,0,.16),(2.06,0,.16)]
            b=[(-2,sign*.42,-.118),(2.06,sign*.42,-.118)]
            c.band(a,b,(211,694,364,60,0 if sign<0 else 180,0),(0,sign,1))
            c.band(b,down(b,.063),'dark',(0,sign,0))
        return c
    starts=[-2,-1.16,-.491,.372,1.236,2]
    slant=[0,.037,-.106,.059,-.035,0]
    crown=[.157,.145,.16,.138,.152,.157]
    depth=[(.399,.417),(.38,.405),(.416,.38),(.393,.42),(.42,.393),(.399,.417)]
    roll=[0,-.008,.023,-.014,.009,0]
    def section(i,low):
        x=starts[i]+(.06 if low else 0); h=crown[i]-(.055 if low else 0)
        return [(x+slant[i]*s,s*depth[i][j],h-.625*(depth[i][j]-roll[i]*s)) if s else (x,roll[i],h)
                for s,j in [(-1,0),(0,0),(1,1)]]
    for i in range(5):
        a,b=section(i,False),section(i+1,True)
        p=section(i,True)
        for j,s in [(0,-1),(2,1)]:
            m=([3,13,9,11,17],[4,20,1,14,7])[s>0][i]
            c.face([a[1],b[1],b[j],a[j]],m,(0,s,1))
            c.face([a[j],b[j],p[j]],['chip','edge','weather','dark','chip'][(i+j)%5],(0,s,0))
            c.face([p[1],p[j],a[j],a[1]],'weather' if (i+j)%3==0 else 'dark',L)
    return c

def eave(far):
    c=Craft()
    if far:
        # Keep the separated head silhouettes beneath a single dark soffit.
        lines=[(.35,.017),(-.45,.06),(-.44,.003),(-.35,-.082),(.017,-.081)]
        for i in range(len(lines)-1):
            a,b=[[(x,y,z) for x in (-2,2)] for y,z in lines[i:i+2]]
            c.band(a,b,[(213,710,363,83,0,0),'weather','oak','soot'][i],[(0,0,1),F,F,D][i])
        for x in [-1.648,-.637,.531,1.39]:
            c.face([(x-.163,-.335,-.082),(x+.163,-.335,-.082),(x,-.249,-.26)],'shade',F,(0,2))
        return c
    # Fascia and the short return under the slate. No board top is ever
    # emitted. All the rafter seats are cut into the underside of the fascia.
    f=[(-2,-.428,.055),(-1.22,-.45,.06),(-1.167,-.391,.037),
       (-.343,-.43,.047),(.541,-.407,.06),(1.07,-.441,.058),(1.265,-.40,.038),(2,-.428,.055)]
    a=[(-2,.35,-.002),(-1.115,.35,.001),(-.435,.35,-.01),(.473,.35,-.002),(1.224,.35,-.006),(2,.35,-.002)]
    a=[(x,y,z+.020) for x,y,z in a]
    lay(c,f,a,[(0,0),(1,1),(2,1),(3,2),(4,3),(6,4),(7,5)],[13,'pit',3,7,18,16])
    p=down(f,.049,.005)
    c.band(f,p,['edge','pit','chip','dark','weather','rim','dark'])
    t=[(-2,-.352,.006),(0,-.34,0),(2,-.352,.006)]
    c.polygon(p+t[::-1],'dark')
    ends=[(-1.648,-.31,.008),(-.637,-.246,-.02),(.531,-.305,.013),(1.39,-.326,-.012)]
    rail=[(-2,-.353,-.08),(2,-.353,-.08)]
    c.strip(t,rail,'split',F,(0,2))
    back=[(-2,.026,-.08),(2,.026,-.08)]
    # A single planar soffit with four rectangular bites.
    wall=[back[0]]
    for i,(x,y,twist) in enumerate(ends):
        v=[(x-.08,.026,-.08),(x+.08,.026,-.08)]
        q=[(x-.08,y-twist,-.08),(x+.08,y+twist,-.08)]
        b=[(x-.072,y-twist+.029,-.254),(x+.076,y+twist+.015,-.26)]
        w=[(x-.08,.026,-.26),(x+.08,.026,-.26)]
        wall+=q
        c.face([q[0],q[1],b[1],b[0]],['end','end2','shade','end'][i],F,(0,2))
        c.face([b[0],b[1],w[1],w[0]],'shade',D,(1,0))
        for j,d in enumerate([L,R]):
            c.face([q[j],v[j],w[j],b[j]],'axe' if (i+j)%2==1 else 'shade',d,(1,2))
        if i==0:c.face([wall[0],q[0],v[0]],'soot',D,(0,1))
        else:c.face([wall[-3],q[0],v[0],last],'soot',D,(0,1))
        last=v[1]
    c.face([wall[-1],back[1],last],'soot',D,(0,1))
    # Cut around the four rafter seats in the concave return.
    wall.append(back[1])
    c.polygon(rail+wall[::-1],'back')
    return c

def verge(far):
    c=Craft()
    if far:
        edges=[(-.12,.17),(.34,.141),(.245,-.2),(-.12,-.193)]
        for i,d in enumerate([(0,0,1),R,D]):
            a,b=[[(x,.06 if x>0 else 0,z),(x,1.06 if x>0 else 1,z)] for x,z in edges[i:i+2]]
            c.band(a,b,[7,'split','soot'][i],d)
        return c
    # The exposed side of the stone extends below each lap and sits
    # on a rebated timber. Shared back and front cut of the timber.
    top=[(-.12,0,.17),(-.12,.475,.106),(-.12,.475,.166),(-.12,1,.125)]
    lip=[(.32,.060,.158),(.289,.475,.100),(.34,.475,.152),(.32,1.06,.11)]
    bed=[(.31,.060,.050),(.283,.475,.037),(.283,.475,.037),(.31,1.06,.050)]
    seat=[(.227,.060,.047),(.227,.475,.031),(.227,.475,.031),(.227,1.06,.047)]
    for i,m in [(0,24),(2,13)]:
        c.face([top[i],lip[i],lip[i+1],top[i+1]],m,axes=(1,0))
        if i==0:
            c.polygon([lip[i],(.32,.06,.11),bed[i],bed[i+1],lip[i+1]],'chip',R,(1,2))
        else:c.face([lip[i],bed[i],bed[i+1],lip[i+1]],'weather',R,(1,2))
        c.face([bed[i],seat[i],seat[i+1],bed[i+1]],'dark',D,(1,0))
    # Bend the lap around the corner, linking the two profiles in one return.
    c.polygon([top[1],top[2],lip[2],bed[2],lip[1]],'weather',F,(0,2))
    c.face([(.025,.019772727,.120056818),top[0],lip[0],(.32,.060,.11)],'chip',F,(0,2))
    o=[(.227,.06,-.186),(.227,.496,-.2),(.227,1.06,-.186)]
    h=[(-.12,0,-.19),(-.12,1,-.19)]
    c.polygon(seat[:2]+seat[3:]+o[::-1],'oak',R,(1,2))
    c.strip(o,h,'soot',D)

    # Matching splice planes are open end to end.
    low=[(-.12,0,-.024),(-.12,1,-.024)]
    shelf=[(.025,0,-.024),(.025,1,-.024)]
    shoulder=[(.025,.019772727,.120056818),(.025,.491,.091),(.025,.491,.143),(.025,1.019772727,.120056818)]
    c.band(h,low,'shade',L,(1,2))
    c.band(low,shelf,'soot',(0,0,1),(1,0))
    c.polygon(shelf+shoulder[::-1],'axe',L,(1,2))
    c.face([top[0],top[1],shoulder[1],shoulder[0]],'dark',D,(1,0))
    c.face([top[1],top[2],shoulder[2],shoulder[1]],'edge',B,(0,2))
    c.face([top[2],top[3],shoulder[3],shoulder[2]],'dark',D,(1,0))

    return c

def beam(far):
    c=Craft()
    if far:
        for s in [-1,1]:
            c.face([(-2.6,s*.15,-.012),(2.6,s*.15,-.012),(2.6,s*.15,-.301),(-2.6,s*.15,-.301)],'split',(0,s,0))
        c.face([(-2.6,-.15,-.301),(2.6,-.15,-.301),(2.6,.15,-.301),(-2.6,.15,-.301)],'shade',D)
        for s in [-1,1]:
            c.face([(s*1.9,.015,-.301),(s*2.6,-.15,-.75),(s*2.6,.15,-.743)],'shade',(-s,0,-1))
        return c
    # Five-sided mortise at the spring of each knee, continuous with
    # the waney underside. The wall cuts both pieces off flush.
    for s in [-1,1]:
        t=[(0,-.145,-.04),(0,.15,-.036)]
        h=[(2.6*s,-.15,0),(2.6*s,.148,-.006)]
        a=[(0,-.15,-.32),(0,.136,-.313)]
        b=[(1.90*s,-.133,-.302),(1.90*s,.148,-.29)]
        k=[(2.21*s,-.138,-.287),(2.21*s,.144,-.291)]
        e=[(2.6*s,-.141,-.28),(2.6*s,.15,-.282)]
        f=[(2.6*s,-.132,-.75),(2.6*s,.122,-.73)]
        g=[(2.6*s,-.127,-.501),(2.6*s,.12,-.49)]
        c.band(t,h,'hewn',(0,0,1),(0,1))
        c.band(a,b,'shade',D,(0,1))
        c.band(k,e,'back',D,(0,1))
        c.band(b,f,'shade',(-s,0,-1),(0,1))
        c.band(k,g,'char',(s,0,1),(0,1))
        for j,d in enumerate([F,B]):
            c.strip([t[j],h[j]],[a[j],b[j],k[j],e[j]],'split' if (j==0)==(s<0) else 'oak2',d,(0,2))
            p=[b[j],k[j],g[j],f[j]]
            c.face([p[1],p[2],p[3],p[0]],'hewn',d)
    return c

def weight(far):
    c=Craft()
    # Bent warp and weft. The third (flat) underside of the three-sided
    # cord sits on the roof. The warp passes over the weft at the crossings.
    weft=[(-.594,-.656,-.579),(-.151,-.239,-.174),(.281,.187,.245),(.665,.562,.635)]
    warp=[(-.733,-.571,-.746),(-.302,-.095,-.253),(.244,.459,.307),(.763,.707,.78)]
    if not far:
        def rope(path,z,peak=0):
            sections=[]
            for i,(x,y) in enumerate(path):
                u=unit(np.subtract(path[min(i+1,len(path)-1)],path[max(i-1,0)]))
                a,b=u[1]*.02,-u[0]*.02
                h=peak[i] if isinstance(peak,list) else (peak if i==1 and peak else z)
                sections.append([(x+a,y+b,h),(x,y,h+.033),(x-a,y-b,h)])
            for j in range(len(path)-1):
                for k in range(2):
                    tex=(615,805+12*k,111,10,0,0)
                    c.face([sections[j][k],sections[j+1][k],sections[j+1][k+1],sections[j][k+1]],tex)
        for i,(a,b,d) in enumerate(weft):
            if i==0:rope([(-.799,-.64),(.039,-.66),(.505,-.402),(.787,-.547)],0,[0,0,.167,.099])
            elif i==3:rope([(-.775,.568),(-.515,.433),(-.042,.642),(.793,d)],0,[.057,.267,.019,0])
            else:rope([(-.7982305+.021*i,a),(-.102+.058*i,b),(.7350018+.021*i,d)],0)
        for i,(a,b,d) in enumerate(warp):
            rope([(a,-.688+.023*i),(b,[-.41,.01,.414,.059][i]),(d,.628+.023*i)],.034,[.160,.243,.14,.034][i])
    # Five knots weighted by individual low split stones, set in the meshes.
    blocks=[
        (-.533,-.414,.347,.296,.147, -.18, 1,0),
        (.48,-.401,.378,.30,.155,.19,30,1),
        (-.051,-.018,.489,.332,.245,-.08,25,2),
        (-.5,.421,.358,.278,.206,-.24,11,1),
        (.478,.393,.382,.284,.116,.165,4,1)]
    for i,(x,y,w,h,z,a,m,v) in enumerate(blocks):
        shape=[
            [(-.48,-.32),(.40,-.53),(.47,.27),(-.36,.47)],
            [(-.5,-.33),(.32,-.49),(.48,.37),(-.24,.50)],
            [(-.46,-.46),(.47,-.37),(.41,.48),(-.52,.30)],
            [(-.34,-.52),(.38,-.28),(.23,.43),(-.45,.38)],
            [(-.49,-.21),(.27,-.51),(.48,.39),(-.31,.5)]][i]
        def rock(u,t,s,height):
            return (x+s*(w*u*cos(a)-h*t*sin(a)),y+s*(w*u*sin(a)+h*t*cos(a)),height)
        base=[rock(u,t,1,0) for u,t in shape]
        top=[rock(u,t,sc,z*hv) for (u,t),sc,hv in zip(shape,[.73,.92,.84,.69,.79],[.73,.86,1,.81,.68])]
        if far:
            # Fold on the long diagonal, with a light face and an
            # inked shoulder. At grazing angles one or the other faces out.
            lo=.035
            crest=.30 if i==2 else z*.83
            q=[rock(u,t,1.11,height) for (u,t),height in zip(shape,[crest*.8,lo,crest,lo])]
            if i in [0,4]:
                q=[rock(u,t,1.11,height) for (u,t),height in zip(shape,[lo,crest,lo,crest*.83])]
                q=q[1:]+q[:1]
            c.face(q[:3],[8,7,5,9,5][i])
            c.face([q[0],q[2],q[3]],[1,10,4,11,21][i])
        else:
            if i==1:top[0]=top[1]=mix(top[0],top[1],.58)
            else:c.face(top,m,axes=(0,1))
            if i==1:c.face(top[1:],m,axes=(0,1))
            for j,p in enumerate(base):
                k=(j+1)%len(base); q=base[k]
                tex=['weather',5,'dark',8,0][(i+j)%5]
                c.face([p,q,top[k]]+([top[j]] if top[k]!=top[j] else []),tex,(q[1]-p[1],p[0]-q[0],0))
    if far:
        # Two low ties remain legible at distance underneath the stones.
        for i,(x,y,xx,yy) in enumerate([(-.8,-.685,.753,.605),(-.768,.632,.80,-.648)]):
            c.face([(x,y,i*.023),(xx,yy,i*.023),(xx,yy+.066,i*.023+.005),(x,y+.066,i*.023+.005)],(613,816,110,10,0,0))
    pts=np.array([t[0] for t in c.tris])
    lo=pts.min((0,1));hi=pts.max((0,1))
    c.tris=[(((np.array(p)-lo)*[1.6,1.4,.3]/(hi-lo)-[.8,.7,0]).tolist(),uv,m) for p,uv,m in c.tris]
    c.tris=[([tuple(a) for a in p],uv,m) for p,uv,m in c.tris]
    return c

def design(n,far):
    c=slates(n[7:],far) if n.startswith('slates-') else globals()[n](far)
    assert len(c.tris)<=limits[n][far],(n,far,len(c.tris))
    return c
