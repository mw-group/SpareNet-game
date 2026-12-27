"""The Low Pan, second street kit. Coordinates in metres. Atlas coordinates in pixels,
with (0,0) at the upper left. All shapes made as boundary surfaces."""
from math import sin, cos, tau, hypot, radians
from collections import defaultdict
import numpy as np

# Paint chart. A rect is left, top, right, bottom. Flips are intentional.
DARK=(571,471,638,530)
INK=(514,60,758,80)
IRON=(417,683,440,703)
LEAD=(18,855,383,930)
LEAD2=(15,937,385,1008)
WASH=(415,920,745,1007)
SLATE=(458,346,809,394)
SLATE_END=(458,398,809,434)
WARM=(772,714,1010,787)
WOOD=(935,15,1010,475)
SPLIT=(836,15,910,474)
def flip(r):return r[2],r[1],r[0],r[3]
def turn(r):return r[0],r[3],r[2],r[1]
def cut(r,a=0,b=1,c=0,d=1):
    x,y,u,v=r
    return x+(u-x)*a,y+(v-y)*c,x+(u-x)*b,y+(v-y)*d
def uvrect(r):
    x,y,u,v=r
    return [(x,v),(u,v),(u,y),(x,y)]
def mix(a,b,t):return tuple(x*(1-t)+y*t for x,y in zip(a,b))
def box(x,y,z,w,h):
    return [(x-w,y-h,z),(x+w,y-h,z),(x+w,y+h,z),(x-w,y+h,z)]
def arc(x,y,z,w,h,n,offset=0):
    return [(x+w*cos(tau*(i+offset)/n),y+h*sin(tau*(i+offset)/n),z) for i in range(n)]
def project(points,rect,axes=(0,1),bounds=None):
    p=np.array(points)[:,axes]
    low,high=(p.min(0),p.max(0)) if bounds is None else bounds
    return [tuple(q) for q in (p-low)/(np.array(high)-low)*(rect[2]-rect[0],rect[1]-rect[3])+(rect[0],rect[3])]
def dist(p,q):return sum((x-y)**2 for x,y in zip(p,q))**.5
def path(p):
    lengths=np.cumsum([0]+[dist(x,y) for x,y in zip(p,p[1:])])
    return lengths/lengths[-1]
def pairs(p):return zip(p,p[1:]+p[:1])

class Surface:
    def __init__(self,fn,far=False):
        self.name='sw-'+fn+('-far' if far else '')
        self.v=[]; self.keys={}; self.faces=[]
    def vertex(self,p):
        key=tuple(round(float(x),7) for x in p)
        if key not in self.keys:
            self.keys[key]=len(self.v)
            self.v.append(key)
        return self.keys[key]
    def face(self,p,uv,rot=0):
        if len(uv)==4 and np.isscalar(uv[0]):
            uv=uvrect(uv)
            uv=uv[rot:]+uv[:rot]
        assert len(p)==len(uv),(p,uv)
        ids=[self.vertex(q) for q in p]
        for i in range(1,len(p)-1):
            self.faces.append([(ids[j],uv[j]) for j in (0,i,i+1)])
    def cap(self,p,r,axes=(0,1)):self.face(p,project(p,r,axes))
    def strip(self,a,b,r,rot=False,counts=None):
        # Sew unequal edge counts together without T joints.
        n,m=len(a)-1,len(b)-1
        t,u=(path(a),path(b)) if counts==None else counts
        x,y,X,Y=r
        def uv(s,h):
            if rot:s,h=h,s
            return (x+(X-x)*s,Y+(y-Y)*h)
        i=j=0
        while i<n or j<m:
            ai=t[i+1] if i<n else 100
            bj=u[j+1] if j<m else 100
            pts=[a[i]]; tex=[uv(t[i],0)]
            if ai<=bj+1.e-5:
                pts.append(a[i+1]); tex.append(uv(ai,0))
            if bj<=ai+1.e-5:
                pts.append(b[j+1]); tex.append(uv(bj,1))
            pts.append(b[j]); tex.append(uv(u[j],1))
            self.face(pts,tex)
            if ai<=bj+1.e-5:i+=1
            if bj<=ai+1.e-5:j+=1
    def belt(self,p,q,r):
        for i,((a,b),(d,c)) in enumerate(zip(pairs(p),pairs(q))):
            self.face([a,b,c,d],r[i] if isinstance(r,list) else r)
    def finish(self):
        # Consistent winding for each connected orientable sheet.
        uses=defaultdict(list)
        for k,f in enumerate(self.faces):
            for (a,_),(b,_) in pairs(f):
                uses[min(a,b),max(a,b)].append((k,a<b))
        adj=defaultdict(list)
        for edge,l in uses.items():
            assert len(l)<=2,(self.name,edge,l)
            if len(l)==2:
                (a,A),(b,B)=l
                adj[a].append((b,A==B)); adj[b].append((a,A==B))
        seen={}; groups=[]
        for i in range(len(self.faces)):
            if i in seen:continue
            seen[i]=False; group=[i]
            for j in group:
                for k,diff in adj[j]:
                    if k in seen:assert seen[k]==(seen[j]^diff)
                    else:seen[k]=seen[j]^diff;group.append(k)
            groups.append(group)
        for i,v in seen.items():
            if v:self.faces[i].reverse()
        pts=np.array(self.v)
        for g in groups:
            # Place volume origin on the omitted cap, or midway between the two end cuts.
            ref=np.array([0,.3,0]) if 'wall' in self.name else np.zeros(3)
            volume=sum(np.linalg.det(pts[[a for a,_ in self.faces[j]]]-ref) for j in g)
            if volume<0:
                for j in g:self.faces[j].reverse()
        for (a,b),l in uses.items():
            if len(l)==1:
                valid=False
                for key,idx,vals in [('eaves',0,[-2,2]),('wall',1,[.3]),('chimney',2,[0]),('first',2,[0])]:
                    if key in self.name and self.v[a][idx]==self.v[b][idx] in vals:valid=True
                assert valid,(self.name,'hole',self.v[a],self.v[b])
        for f in self.faces:
            a,b,c=pts[[i for i,uv in f]]
            assert np.linalg.norm(np.cross(b-a,c-a))>1.e-7,(self.name,a,b,c)
        self.shells=len(groups)
        return self

def eaves(far):
    s=Surface('eaves',far)
    def row(y,z):return [(-2,y,z),(2,y,z)]
    ridge=row(.30,.15); heel=row(.30,-.30)
    s.strip(ridge,heel,(20,941,378,986))
    if far:
        lip=row(-.492,-.111)
        foot=row(-.028,-.30)
        p=(-.47,-.402,-.30)
        q=(.94,-.028,-.133)
        s.strip(lip,ridge,(458,404,809,346))
        s.strip(heel,foot,(38,978,353,1006))
        # The creased fascia also projects the rafter silhouette end-on.
        panels=[[lip[0],foot[0],p],[lip[0],p,lip[1]],[foot[0],foot[1],p],
                [lip[1],p,q],[foot[1],q,p],[lip[1],q,foot[1]]]
        for i,f in enumerate(panels):
            if i==1:s.face(f,[(512,65),(592,84),(758,65)])
            elif i==2:s.face(f,[(17,960),(372,960),(164,1004)])
            else:s.face(f,[(770,965),(865,984),(994,963)])
        return s
    # Unequal courses break up the front and leave the cut at either end identical.
    r3=[(-2,.025,.127),(-.28,.031,.13),(2,.025,.127)]
    r2=[(-2,-.218,.062),(-.92,-.215,.065),(.417,-.222,.058),(2,-.218,.062)]
    q3=[(x,y+.009,z-.043) for x,y,z in r3[::2]]
    q2=[(x,y+.011,z-.044) for x,y,z in r2]
    xs=[-2,-1.6,-1.28,-.16,.15,1.18,1.53,2]
    ys=[-.478,-.50,-.456,-.491,-.47,-.448,-.497,-.478]
    zs=[-.009,-.002,-.014,-.006,-.02,-.011,-.004,-.009]
    lip=list(zip(xs,ys,zs))
    hem=[(x,y+.007,z-h) for (x,y,z),h in zip(lip,[.115,.119,.112,.105,.118,.111,.123,.115])]
    s.strip(r3,ridge,(459,375,809,346))
    s.strip(q3,r3,(460,420,808,434))
    s.strip(r2,q3,(789,377,459,346))
    s.strip(q2,r2,(802,415,469,434))
    s.strip(lip,q2,(459,379,809,346))
    s.strip(hem,lip,(459,397,809,434))
    # Fold the continuous underside into three exposed rafter tails.
    inside=[(x,-.028,-.142) for x in xs]
    bottom=[(x,-.028,-.30) for x in xs]
    for i in range(7):
        a,b=hem[i:i+2]; c,d=inside[i:i+2]; e,f=bottom[i:i+2]
        if i%2==0:
            s.face([a,b,d,c],(573,476,640,518))
            s.face([c,d,f,e],(518,60,656,79))
        else:
            p=(a[0],a[1]+.093,-.3);q=(b[0],b[1]+.093,-.3)
            s.face([a,b,q,p],(773,796,827,839) if i!=3 else (272,713,313,751))
            s.face([p,q,f,e],(842,86,906,173))
            for h,j,k,l in [(a,c,e,p),(b,d,f,q)]:
                s.face([h,j,k,l],(837,200+i*14,892,298+i*14),1)
    s.strip(bottom,heel,(39,979,343,1003))
    return s

def sinkfloor(far):
    s=Surface('sinkfloor',far)
    base=box(0,0,-.3,1.94,1.94)
    if far:
        top=box(0,0,0,1.94,1.94)
        s.face(top,(84,646,313,831))
        for (a,b),(c,d) in zip(pairs(base),pairs(top)):
            s.face([a,b,d,c],(868,18,909,465),1)
        s.face(base,(88,646,313,831))
        return s
    # 30 cm scarfed rim. The four black corner plates share the window ironwork.
    rim=box(0,0,0,1.94,1.94)
    pit=box(0,0,-.009,1.64,1.64)
    for i in range(4):
        a,b=rim[i],rim[(i+1)%4]; c,d=pit[i],pit[(i+1)%4]
        u,v=base[i],base[(i+1)%4]
        t1=.30/3.88
        p,q=mix(a,b,t1),mix(b,a,t1)
        op=mix(a,rim[i-1],t1)
        s.face([a,p,c,op],(414,680,442,707),3)
        edge=[mix(c,d,t/3) for t in range(4)]
        ts=[0,t1,.315,.652,1-t1,1]
        s.strip([mix(a,b,t) for t in ts[1:-1]],edge,(933,18,986,463) if i%2 else (873,473,910,16),True)
        low=[mix(u,v,t) for t in ts]
        s.face([low[0],low[1],p,a],(415,732,439,762))
        s.face([low[4],low[5],b,q],(419,811,438,838))
        for j in range(1,4):
            l,h=low[j],low[j+1]; k=i*61+j*20
            dx=882 if (i+j)%2 else 985
            rect=(dx-37,23+k,dx+27,47+k)
            s.face([l,h,mix(p,q,(ts[j+1]-t1)/(1-2*t1)),mix(p,q,(ts[j]-t1)/(1-2*t1))],rect if j%3 else flip(rect))
    # Split long outer edges consistently with scrape divisions.
    def grid(i,j):
        return ((i-1.5)*3.28/3,(j-1.5)*3.28/3,-.009)
    for j in range(3):
        for i in range(3):
            tile=[grid(i,j),grid(i+1,j),grid(i+1,j+1),grid(i,j+1)]
            if i==j==1:
                crown=[(x*.64+.046,y*.59-.021,-.019) for x,y,_ in tile]
                def worn(pts):
                    s.face(pts,project(pts,(277,855,347,920),bounds=((-.547,-.547),(.547,.547))))
                for (a,b),(c,d) in zip(pairs(tile),pairs(crown)):
                    worn([a,b,d,c])
                worn(crown)
            else:
                x=[10,86,162,239,315,390][[2,1,4,0,3,1,3,4,0][3*j+i]]
                y=[772,708,645][j]
                s.face(tile,(x-1,y,x+77,y+63))
    # fan underside to the boundary divisions
    for i in range(4):
        u,v=base[i],base[(i+1)%4]
        for l,h in zip(ts,ts[1:]):
            a,b=mix(u,v,l),mix(u,v,h)
            pts=[a,b,(0,0,-.30)]
            s.face(pts,project(pts,(16,646,386,831),bounds=((-1.94,-1.94),(1.94,1.94))))
    return s

def deadwall(far):
    s=Surface('deadwall',far)
    def bar(y,z,x=2):return [(-x,y,z),(x,y,z)]
    foot=bar(.30,0); crown=bar(.30,3.6)
    if far:
        a=bar(-.266,0); b=bar(-.30,3.6)
        s.strip(a,b,(823,861,1001,976))
        s.strip(b,crown,(19,855,381,912))
        s.strip(foot,a,(14,964,381,1003))
        for i in [0,1]:
            v=[foot[i],a[i],b[i],crown[i]]
            s.cap(v,WOOD,(1,2))
        return s
    # A slightly bellied casting with a planished, shallowly recessed shoulder band.
    # Keep the rear perimeter on the exact cut plane. A thick return at the
    # bottom conceals a four-centimetre throat behind the crust of mud.
    top=bar(-.213,3.60,1.926)
    lint=[(-1.926,-.289,3.511),(-.56,-.30,3.53),(1.926,-.29,3.504)]
    belly=[(-1.926,-.282,2.49),(-1.34,-.29,2.425),(-.98,-.24,2.55),(-.51,-.275,2.62),(.86,-.268,2.59),(1.926,-.296,2.51)]
    upper=[(-1.926,-.29,1.53),(.46,-.25,1.49),(1.926,-.291,1.564)]
    lower=[(-1.926,-.29,1.226),(.25,-.225,1.172),(1.926,-.295,1.26)]
    toe=[(-1.926,-.283,.126),(-1.23,-.19,.119),(-.415,-.162,.137),(.97,-.18,.127),(1.926,-.269,.128)]
    under=bar(0,.081,1.926)
    crack=bar(0,.041,1.926)
    ooze=[(-1.926,-.089,.041),(-1.34,-.142,.041),(-.54,-.3,.045),(.07,-.204,.042),(.68,-.291,.047),(1.926,-.087,.041)]
    dry=[(x,y,0) for x,y,z in ooze]
    s.strip(top,crown,(15,855,383,912))
    s.strip(lint,top,(17,854,382,865))
    s.strip(belly,lint,(476,925,668,965))
    s.strip(upper,belly,(476,965,668,1004))
    s.strip(lower,upper,(436,919,739,944))
    s.strip(toe,lower,(36,941,332,1009))
    s.strip(under,toe,(574,499,640,527))
    s.strip(crack,under,INK)
    s.strip(ooze,crack,(880,548,974,564))
    s.strip(dry,ooze,(511,60,760,74))
    s.strip(foot,dry,(512,68,744,92))
    for i in [0,-1]:
        sign=-1 if i==0 else 1
        side=[(2*sign,-.181,.118),(2*sign,-.21,1.23),(2*sign,-.218,3.50)]
        s.strip([toe[i],lower[i],upper[i],belly[i],lint[i]],side,(780,798,1011,807))
        s.strip(side,[foot[i],crown[i]],(943,14,1006,472),True)
        s.face([top[i],lint[i],side[-1],crown[i]],(115,858,190,872))
        # Narrow returns into the mud and the underside, in the end plane.
        v=[side[0],toe[i],under[i],crack[i],ooze[i],dry[i],foot[i]]
        for ids in ((0,1,2),(0,2,6),(2,3,6),(3,5,6),(3,4,5)):
            poly=[v[j] for j in ids]
            s.face(poly,project(poly,(579,485,633,517),(1,2),((-.3,0),(.3,.13))))
    return s

def chimney(far):
    s=Surface('chimney',far)
    if far:
        bottom=box(0,0,0,.45,.35);cap=box(0,0,.75,.426,.325)
        s.belt(bottom,cap,[(12,689,82,767),(243,689,313,769)]*2)
        s.face(cap,(91,858,193,927))
        return s
    # A broken corner undercut through the stone. The 12-point belt changes
    # from masonry to alternating piers and vents without internal faces.
    a=[(-.45,-.35,0),(.289,-.35,0),(.45,-.234,0),(.45,.35,0),(-.45,.35,0)]
    b=box(-.003,.005,.174,.397,.303)
    c=box(0,0,.484,.38,.285)
    d=box(.005,-.005,.624,.405,.303)
    top=[(-.43,-.338,.75),(.254,-.338,.75),(.44,-.19,.747),(.44,.33,.747),(-.43,.33,.75)]
    s.strip(a[:3],b[:2],(458,346,630,434))
    for i in range(1,4):s.face([a[i+1],a[(i+2)%5],b[(i+1)%4],b[i]],cut((459,346,808,434),(i-1)*.24,(i+1)*.24))
    for i in range(4):
        j=(i+1)%4
        low=[c[i],mix(c[i],c[j],.223),mix(c[i],c[j],.777),c[j]]
        high=[d[i],mix(d[i],d[j],.223),mix(d[i],d[j],.777),d[j]]
        s.strip([b[i],b[j]],low,[(27,857,207,930),(155,937,303,1010),(207,855,381,930),(42,937,179,1011)][i])
        for k,r in enumerate([(319,650,356,694), (516,59,675,86),(169,715,205,757)]):
            s.face([low[k],low[k+1],high[k+1],high[k]],r if i%2==0 else flip(r))
        ring=[top[i+(i>0)],top[(j+(j>0))%5]]
        if i==0:ring.insert(1,top[1])
        s.strip(high,ring,cut(LEAD2,.16*i,.16*i+(.41 if i%2==0 else .34),0,.47))
    s.cap(top,(91,858,193,927))
    return s

def crossbeam(far):
    s=Surface('crossbeam',far)
    if far:
        a=box(0,0,.076,3.60,.224);b=box(0,0,.377,3.6,.26)
        a[0]=(-3.60,-.224,0);a[3]=(-3.6,.224,0)
        b[1]=(3.60,-.26,.42);b[2]=(3.60,.26,.42)
        for i,((p,q),(l,r)) in enumerate(zip(pairs(a),pairs(b))):
            if i%2:s.face([p,q,r,l],(195,856,251,900))
            else:s.face([p,q,r,l],(879,18,911,467),1)
        s.face(b,(17,862,380,917)); s.face(a,(843,23,894,462),1)
        return s
    # Three cross-sections define the loaded top. Extend the bottom corners
    # through the two short shoes. The faces between the shoes are omitted.
    def section(x):
        t=abs(x)/3.6
        return [(x,y,z-.05*(1-t)) for y,z in [(-.223,.09),(-.257,.30),(-.26,.42),(.26,.42),(.257,.30),(.223,.09)]]
    L,C,R=[section(x) for x in (-3.6,0,3.6)]
    for n,(A,B) in enumerate([(L,C),(R,C)]):
        knee=[mix(A[i],B[i],1/6) for i in [0,5]]
        for k,i in enumerate([0,5]):
            j=[1,4][k]
            rect=(850,24,877,468) if (n+k)%2 else (844,453,871,16)
            s.strip([A[i],knee[k],C[i]],[A[j],C[j]],rect,True)
            h=[2,3][k]
            s.face([A[j],C[j],C[h],A[h]],(19,854,383,870) if n else (384,938,23,953))
        s.face([A[2],C[2],C[3],A[3]],(17,862,380,917) if n else (373,865,16,919))
        s.face([knee[0],C[0],C[5],knee[1]],(834,34,890,454),1)
        s.face([A[0],A[5],A[4],A[1]],(164,728,236,757))
        s.face([A[1],A[4],A[3],A[2]],(118,855,193,875))
        shoe=[A[0],knee[0],knee[1],A[5]]
        b=[(x+(.117 if x>0 else -.117) if abs(x)<3.2 else x,y*.91,0) for x,y,z in shoe]
        for j,((a,c),(d,e)) in enumerate(zip(pairs(b),pairs(shoe))):
            if j%2:s.face([a,c,e,d],(45,971,139,991))
            else:s.face([a,c,e,d],(942,165,961,273),1)
        s.face(b,(832,132,891,215))
    return s

def firstlead(far):
    s=Surface('firstlead',far)
    if far:
        foot=arc(0,0,0,.125,.144,6)
        top=arc(0,0,.096,.119,.119,4,-.125)
        s.strip(foot+[foot[0]],top+[top[0]],(128,955,304,1002),counts=(np.linspace(0,1,7),np.linspace(0,1,5)))
        s.cap(top,(297,856,331,882))
        return s
    foot=arc(0,0,0,.122,.117,8,.04)
    rim=arc(0,0,.056,.13,.13,8)
    rim=[(x,y,z+v) for (x,y,z),v in zip(rim,[0,-.004,0,.007,.001,-.004,.004,0])]
    top=arc(-.003,.001,.089,.100,.098,7,.02)
    s.strip(foot+[foot[0]],rim+[rim[0]],(47,985,339,1008))
    s.strip(rim+[rim[0]],top+[top[0]],(48,941,334,962))
    for p,q in pairs(top):
        tri=[p,q,(-.011,.009,.1)]
        s.face(tri,project(tri,(294,855,333,889),bounds=((-.11,-.11),(.11,.11))))
    return s

kit=[eaves,sinkfloor,deadwall,chimney,crossbeam,firstlead]

def firstcasts(far):
    import casts
    return casts.build(far)

kit.insert(-1,firstcasts)
