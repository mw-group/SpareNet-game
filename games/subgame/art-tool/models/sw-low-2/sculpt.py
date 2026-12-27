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

def kettle(s):
    X,Y=-.529,.35
    # The bail grows out of two sockets in the shoulder. The spout takes
    # the place of the eastern wall panel. Neither has a buried cap.
    bot=arc(X,Y,0,.389,.342,8,-.5)
    body=arc(X,Y,.234,.363,.32,8,-.5)
    lid=arc(X,Y,.294,.236,.205,8,-.5)
    for i in range(8):
        j=(i+1)%8
        if i:
            face=[bot[i],bot[j],body[j],body[i]]
            uv=project(face,(194,306,62,366),(0,2),((X-.35,0),(X+.35,.164)))
            s.face(face,uv if i!=4 else (148,314,98,365))
        if i not in (0,4):
            s.face([body[i],body[j],lid[j],lid[i]],cut((35,879,373,917),i/8,(i+1)/8))
    # Swinging handle cast in place, six-sided arc, triangular section.
    hoops=[[body[1],body[0],lid[0],lid[1]]]
    for k in range(1,6):
        a=k*tau/12
        def p(r,o):return X+r*cos(a),Y+o+(.026-.139*cos(a))*sin(a),.201+r*(sin(a)**.846)
        hoops.append([p(.339,.072),p(.339,-.072),p(.234,0)])
    hoops.append([body[4],body[5],lid[5],lid[4]])
    for k,(p,q) in enumerate(zip(hoops,hoops[1:])):
        for i,r in enumerate([(24,856,334,898),(65,937,380,983),(17,980,347,1006)]):
            # merge the two inside rim points into the ridge of the bail
            j=(i+1)%3
            a=p[i] if i<2 else p[-1]
            b=q[i] if i<2 else q[-1]
            if i==1:
                verts=[p[1],q[1],q[2],p[2]]
            else:verts=[a,b,q[j],p[j]]
            s.face(verts,cut(r,k/6,(k+1)/6))
        if len(p)==4:s.face([p[2],q[2],p[3]],[(166,963),(208,988),(167,999)])
        if len(q)==4:s.face([q[2],p[2],q[3]],[(166,963),(208,988),(167,999)])
    # Flared rising spout, with a dark mouth painted over its closed end.
    base=[bot[0],bot[1],body[1],body[0]]
    neck=[(X+x,Y+y,z) for x,y,z in [(.487,-.121,.12),(.487,.101,.12),(.394,.069,.233),(.394,-.069,.233)]]
    rim=[(X+x,Y+y,z) for x,y,z in [(.567,-.117,.372),(.567,.103,.372),(.443,.096,.38),(.443,-.104,.38)]]
    for k,(p,q) in enumerate([(base,neck),(neck,rim)]):
        s.belt(p,q,[cut((26,952,237,999),k/2,(k+1)/2), (206,880,263,923),(170,858,216,890),(92,869,144,915)])
    s.face(rim,(568,477,610,522))
    knob=arc(X,Y,.351,.086,.086,4,-.25)
    s.strip(lid+[lid[0]],knob+[knob[0]],(28,854,357,900))
    s.cap(knob,(464,921,494,947))

def chair(s):
    # Inclined seat emerges from the street. The back leans both sideways
    # and away, with a soft bowed crest cut from the same casting.
    def at(x,y,z):
        return (.463+x-z*.118-y*.052,.304+y-.006*x+.22*z,z)
    X=[-.397,-.237,.23,.39]
    def h(x):return .139-.13*x
    a=[at(x,-.286,0) for x in [X[0],X[-1]]]
    b=[at(x,-.286,h(x)+.018) for x in [X[0],X[-1]]]
    c=[at(x,.08,h(x)) for x in X]
    d=[at(x,.245,h(x)) for x in X]
    e=[at(x,.245,0) for x in [X[0],X[-1]]]
    s.face(a+b[::-1],(34,938,180,968))
    s.strip(b,c,(831,716,930,780))
    s.face([c[1],c[2],d[2],d[1]],(25,862,129,881))
    s.face([e[0],e[1],d[2],d[1]],(77,938,243,977))
    for i in (0,-1):
        v=[a[i],b[i],c[i],e[i]]
        s.cap(v,(121,948,206,982),(1,2))
        d[i]=e[i]
    rails=[]
    for y,line in [(.08,c),(.245,d)]:
        q=[at(x*1.04,y,.354-x*.069) for x in X]
        r=[at(x*1.04,y,z) for x,z in zip(X,[.511,.55,.519,.469])]
        rails.append((q,r))
        for i in ((0,2) if line is c else ()):
            s.face([line[i],line[i+1],q[i+1],q[i]],(776,714,799,784) if i==0 else (920,714,940,785))
        s.strip(q,r,(18,854,205,899))
    (q,r),(Q,R)=rails
    for j in (0,2):
        s.face([d[j],d[j+1],rails[1][0][j+1],rails[1][0][j]],(172,938,197,995))
    for i in range(4):
        s.face([c[i],d[i],Q[i],q[i]],(48,950,69,1006))
    s.face([q[1],Q[1],Q[2],q[2]],(39,990,206,1007))
    s.strip(r,R,(214,857,378,880))
    for i in (0,-1):
        s.face([q[i],Q[i],R[i],r[i]],(96,944,133,982))

def dog(s):
    # The spine bends forward at the ruff. The hanging ears and paired
    # forelegs are continuations of this single sectioned surface.
    def back(x,y,w,z,k=0):
        return [(x+k,y-w,0),(x,y-w*.788,z*.701),(x-.034,y,z),(x,y+w*.752,z*.735),(x+.026,y+w,0)]
    rump=[(-.8,-.52,0),(-.855,-.292,.142),(-.79,-.06,0)]
    hip=back(-.588,-.316,.289,.309,.094)
    flank=back(-.289,-.305,.281,.23,.046)
    chest=back(-.042,-.31,.29,.352,-.062)
    collar=back(.118,-.27,.247,.297,-.03)
    def p(t,v,z):return (.366+.836*t+.548*v,-.311-.548*t+.836*v,z)
    def sym(left,mid=[]):
        return [p(*q) for q in left]+[p(*q) for q in mid]+[p(a,-v,z) for a,v,z in reversed(left)]
    ear=sym([(-.105,-.258,0),(-.078,-.276,.116),(-.1,-.255,.23),(-.05,-.136,.335)],[(-.064,0,.37)])
    brow=sym([(.103,-.244,0),(.106,-.194,.116),(.088,-.158,.202),(.106,-.103,.309)],[(.096,0,.332)])
    bridge=sym([(.205,-.22,0),(.22,-.182,.115),(.172,-.12,.163),(.171,-.064,.224)])
    nose=sym([(.352,-.194,0),(.35,-.154,.113),(.299,-.083,.124),(.3,-.068,.205)])
    paws=sym([(.466,-.148,0),(.479,-.119,.081),(.475,-.046,.073),(.346,-.021,0)])
    for i in (-1,-2,-3):
        x,y,z=brow[i]
        brow[i]=(x+.025,y+.038,z)
    for rail in (bridge,nose,paws):
        for i in range(-3,0):
            x,y,z=rail[i]
            rail[i]=(x+.018,y+.066,z)
    s.face(rump,[(88,987),(119,958),(162,987)])
    s.strip(rump[:2],hip[:3],(23,954,98,996))
    s.strip(rump[1:],hip[2:],(141,954,204,1003))
    for m,(a,b) in enumerate(zip([hip,flank,chest],[flank,chest,collar])):
        for i,(l,h) in enumerate([(0,1),(1,2),(2,3),(3,4)]):
            r=[(34,974,276,1007),(19,867,265,921),(225,953,376,1002),(221,975,381,1003)][i]
            s.face([a[l],b[l],b[h],a[h]],cut(r,[0,.42,.78][m],[.42,.78,1][m]))
    s.strip(collar[:3],ear[:5],(54,944,136,995))
    s.strip(collar[2:],ear[4:],(153,944,244,996))
    def panels(a,b,rs):
        for i,r in enumerate(rs+[flip(r) for r in reversed(rs)]):
            s.face([a[i],a[i+1],b[i+1],b[i]],r)
    panels(ear,brow,[(175,973,220,1005),(574,485,620,528),(512,74,544,104),(193,862,234,908)])
    # The dark lower edge of a slate describes a pair of shut eyes.
    for a,b in [(brow,bridge),(brow[::-1],bridge[::-1])]:
        for i,r in enumerate([(261,961,302,1007),(192,879,216,915),(330,676,352,707)]):
            s.face([a[i],a[i+1],b[i+1],b[i]],r)
    s.strip(brow[3:6],bridge[3:5],(45,870,90,891))
    for i,r in enumerate([(37,978,82,1006),(75,875,110,913),(38,958,75,996),(299,866,328,911),(225,950,265,994),(179,870,215,913),(87,979,129,1006)]):
        s.face([bridge[i],bridge[i+1],nose[i+1],nose[i]],r)
    panels(nose[:3],paws[:3],[(274,956,315,989)])
    panels(nose[5:],paws[5:],[(89,955,127,983)])
    tip=sym([(.351,-.058,.139)])
    s.strip(nose[2:6],tip,(577,479,624,527))
    s.strip(tip,paws[2:6],(162,967,203,1005))
    for k in [0,1]:
        j=2 if k==0 else 5
        s.face([nose[j],tip[k],paws[j]],[(238,973),(249,971),(231,1004)])
    for v in [paws[:4],paws[4:]]:s.face(v,(124,870,153,894))

def firstcasts(far):
    s=Surface('firstcasts',far)
    if far:
        # Preserve three ridges, with a valley between the larger two.
        v=[(-.833,-.544,0),(.77,-.699,0),(.856,.538,0),(-.111,.555,0),
           (-.537,.7,0),(-.87,.579,0),(-.656,.555,.55),(.002,.673,.55),
           (.79,.663,.507),(.381,-.474,.302)]
        indices=[(0,1,9),(1,2,8),(2,3,8),(3,4,6),(4,5,6),(5,0,6),
                 (0,6,9),(1,8,9),(9,7,8),(7,3,8),(3,7,9),(3,9,6)]
        for i,face in enumerate(indices):
            r=[(82,950,274,1008),(132,947,250,1004),(20,859,105,920),
               (102,867,190,923),(150,867,235,924),(182,941,267,1005),
               (176,870,316,920),(120,861,251,923),(825,718,943,776),
               (36,854,148,921),(151,945,261,994),(30,869,156,923)][i]
            pt=[v[j] for j in face]
            if i in (5,6,11,3,4):
                # Reflect the kettle emblem across the ridge.
                s.face(pt,[(192,396),(35,392),(119,206)] if i in (3,4,5) else
                       ([(50,386),(123,211),(198,396)] if i==6 else [(201,388),(39,375),(118,215)]))
            elif i in (8,10,9,2):
                q={7:(258,210),8:(387,209),9:(341,325),3:(265,335),2:(391,350)}
                s.face(pt,[q[x] for x in face])
            else:
                s.face(pt,[(r[0],r[3]),(r[2],r[3]),(r[0]+(r[2]-r[0])*.63,r[1])])
        return s
    kettle(s)
    # Turn the kettle towards the hound so the spout clears the seat.
    a=radians(-21)
    for j,(x,y,z) in enumerate(s.v):
        u=x+.529;v=y-.35
        s.v[j]=(-.507+cos(a)*u-sin(a)*v,.35+sin(a)*u+cos(a)*v,z)
    # The foot of the pot spreads into its casting where the street cuts it.
    for i,(x,y) in {0:(-.097,.354),1:(-.18,.558),14:(-.816,.046),21:(-.157,.039)}.items():
        s.v[i]=(x,y,0.)
    chair(s)
    dog(s)
    return s
kit.insert(-1,firstcasts)
