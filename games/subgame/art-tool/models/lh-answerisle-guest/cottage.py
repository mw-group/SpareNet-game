"""Construct one boundary mesh in metres, then split at the glass boundaries."""
import math, bpy, bmesh
from math import sin,cos,pi,exp,sqrt
from mathutils import Vector,geometry

# Vertex coordinates are in metres and atlas coordinates are relative to each chart.
charts={}
for l in open('layout.txt'):
    x,y,w,h,key=l.split()
    charts[key]=tuple(map(int,(x,y,w,h)))
def uv(key,u,v):
    x,y,w,h=charts[key]
    return ((x+u*w)/1024,1-(y+v*h)/1024)
def seq(n): return [i/n for i in range(n+1)]
def ring(a): return a+[a[0]]
def interpolate(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
verts=[]; ids={}; faces=[]; uvs=[]; mats=[]; tags=[]
def add(p):
    p=tuple(round(float(x),6) for x in p)
    if p not in ids:
        ids[p]=len(verts);verts.append(p)
    return ids[p]
def face(ps,tu,lit=False,tag=''):
    ii=[];uu=[]
    for p,t in zip(ps,tu):
        i=add(p)
        if not ii or i!=ii[-1]: ii.append(i);uu.append(t)
    if ii and ii[0]==ii[-1]: ii.pop();uu.pop()
    if len(ii)<3:return
    faces.append(ii); uvs.append(uu);mats.append(int(lit));tags.append(tag)
def strip(a,b,key,v0,v1,us=None,vs=None,lit=False):
    if us==None: us=seq(len(a)-1)
    if vs==None: vs=us
    assert len(a)==len(b)==len(us)==len(vs),(key,len(a),len(b),len(us),len(vs))
    for i in range(len(a)-1):
        face([a[i],a[i+1],b[i+1],b[i]], [uv(key,us[i],v0),uv(key,us[i+1],v0),uv(key,vs[i+1],v1),uv(key,vs[i],v1)],lit,key)
def fill(poly,holes,axes,key,mapper,lit=False):
    def xy(p):return (p[axes[0]],p[axes[1]])
    def inside(x,y,r):
        c=False
        x0,y0=xy(r[-1])
        for p in r:
            x1,y1=xy(p)
            if (y0>y)!=(y1>y) and x<(x1-x0)*(y-y0)/(y1-y0)+x0:c=not c
            x0,y0=x1,y1
        return c
    pts=[]; edges=[]
    for r in [poly]+holes:
        ofs=len(pts)
        for j,p in enumerate(r):
            pts.append(p);edges.append((ofs+j,ofs+(j+1)%len(r)))
    flat=[Vector(xy(p)) for p in pts]
    out,_,fs,orig,*_=geometry.delaunay_2d_cdt(flat,edges,[],1,0.000005)
    assert all(len(o)==1 for o in orig) and len(orig)==len(flat),(key,orig,pts)
    for f in fs:
        x,y=sum((out[i] for i in f),Vector((0.,0.)))/3
        if inside(x,y,poly) and not any(inside(x,y,h) for h in holes):
            ps=[pts[orig[i][0]] for i in f]
            face(ps,[uv(key,*mapper(*p)) for p in ps],lit,key)
def rect(w,h,c):
    return [(-w+c,-h),(w-c,-h),(w,-h+c),(w,h-c),(w-c,h),(-w+c,h),(-w,h-c),(-w,-h+c)]
def wallpt(side,x,z,d=0):
    if side==0:return (x,-1.50-d,z)
    if side==2:return (-x,1.50+d,z)
    s=2-side
    return (s*(2.6+d),s*x,z)
holes=[[],[],[],[]]
def window(side,x,z,w,h):
    # Rounded, tapered jambs with a deeper ledge at the foot and recessed lights.
    def P(a,b,d):return wallpt(side,x+w*a,z+h*b,d)
    def frame(a,b,c,d,bias,extra):
        r=rect(a,b,c)
        return [P(u*(1+extra if v<0 else 1),v+bias,d+(.048 if v<0 and d>.09 else 0)) for u,v in r]
    profiles=[(1.285,1.35,.11,.0,-.045,.03),(1.326,1.39,.12,.087,-.045,.05),(1.247,1.315,.084,.124,-.045,.062),(1.07,1.09,.06,.126,0,0),(1,1,.0,.097,0,0)]
    loops=[frame(*row) for row in profiles]
    holes[side].append(loops[0])
    # A continuous radial chart for the bevel, with its mitres painted in.
    D=[(1.57,1.61),(1.422,1.49),(1.326,1.39),(1.095,1.13),(1,1)]
    def chart(i):
        a,b=D[i]
        return [uv('window',.5+u/3.15,.5-v/3.24) for u,v in rect(a,b,[.17,.15,.10,.05,0][i])]
    for i in range(3):
        for j in range(8):
            k=(j+1)%8
            face([loops[i][j],loops[i][k],loops[i+1][k],loops[i+1][j]],[chart(i)[j],chart(i)[k],chart(i+1)[k],chart(i+1)[j]],False,'window')
    # Muntins and panes share the same edges. Only the glass is on hard-light.
    a=.068
    ts=[-1,-a,a,1]
    def inner(u,v):return P(u,v,.072)
    def gUV(u,v):return uv('glass',.5+u*.5,.5-v*.5)
    for i in range(3):
        for j in range(3):
            q=[(ts[i],ts[j]),(ts[i+1],ts[j]),(ts[i+1],ts[j+1]),(ts[i],ts[j+1])]
            face([inner(*p) for p in q],[gUV(*p) for p in q],i!=1 and j!=1,'glass')
    A=loops[3];ta=chart(3)
    for i in range(4):
        def rot(t):
            u,v=t,-1
            for _ in range(i):u,v=-v,u
            return u,v
        I=[inner(*rot(t)) for t in ts]
        it=[uv('window',.5+rot(t)[0]/3.15,.5-rot(t)[1]/3.24) for t in ts]
        j=i*2;k=(j+2)%8
        face([A[j+1],A[k],I[-1]],[ta[j+1],ta[k],it[-1]],False,'window')
        for r in range(3):
            m=j+(r>0)
            face([A[m],I[r],I[r+1]],[ta[m],it[r],it[r+1]],False,'window')
        face([I[1],A[j],A[j+1]],[it[1],ta[j],ta[j+1]],False,'window')
def door():
    # Radiating frame around a continuous arched opening.
    def arch(r,d,b):
        return [(x,-1.50-d,z) for x,z in [(-r,b),(-r,.68)]+[(-r*cos(pi*i/14),1.247+r*sin(pi*i/14)) for i in range(15)]+[(r,.68),(r,b)]]
    rows=[(.614,0,.283,0),(.623,.069,.287,.2),(.59,.11,.301,.37),(.522,.118,.318,.63),(.495,.095,.333,.81),(.495,.059,.333,1)]
    U=[0,.093]+[.232+.536*i/14 for i in range(15)]+[.91,1]
    loops=[arch(r,d,b) for r,d,b,v in rows]
    holes[0].append(loops[0])
    for i in range(len(rows)-1):
        a,b=loops[i:i+2]
        strip(a,b,'arch',rows[i][-1],rows[i+1][-1],U)
        strip([a[-1],a[0]],[b[-1],b[0]],'trim',rows[i][-1],rows[i+1][-1],[0,1])
    fill(loops[-1],[],(0,2),'door',lambda x,y,z:(.5+x/.99,(1.742-z)/1.409))
def pot(s):
    x=1.70*s
    # Carved wooden window box, with an undulating canopy of blossoms spilling over it.
    def bowl(w,h,r,z):
        return [(x+a,-1.75+b,z) for a,b in rect(w,h,r)]
    rows=[(.427,.205,.044,.426,1),(.47,.25,.05,.46,.85),(.49,.25,.06,.595,.45),(.513,.25,.056,.610,.4),(.525,.25,.05,.665,.21),(.50,.25,.05,.686,.15)]
    loops=[bowl(*row[:4]) for row in rows]
    for i in range(1,len(loops)):
        for j in range(8):
            if j==4 and i>1: continue
            k=(j+1)%8
            U=[0,1] if j%2==0 else [.01,.09]
            strip([loops[i-1][j],loops[i-1][k]],[loops[i][j],loops[i][k]],'pot',rows[i-1][-1],rows[i][-1],U)
    fill(loops[0],[],(0,1),'bottoms',lambda x,y,z:((x+2.71)/5.42,(y+2.8)/5))
    # Branch top outline around the long sides, close to a bowed centre.
    prev=loops[-1]
    holes[0].append([l[4] for l in loops[1:]]+[l[5] for l in reversed(loops[1:])])
    us=[0,.079,.166,.245,.334,.416,.50,.576,.657,.755,.83,.927,1]
    waves=[0,.004,.019,.011,-.009,.002,.026,.021,-.005,.006,.014,-.004,0]
    def garland(w,depth,z,k,coef):
        return [(x+(2*u-1)*w,-1.50-depth+abs(2*u-1)**6*.044+waves[i]*k,z+waves[i]*coef-.041*abs(2*u-1)**4) for i,u in enumerate(us)]
    hedges=[garland(*p) for p in [(.518,.538,.745,.05,.53),(.568,.592,.816,-.75,.59),(.553,.544,.938,-.63,.75),(.513,.436,.985,-.26,1.12),(.496,.326,.944,.26,1.42),(.46,.268,.801,.35,.86)]]
    V=[.946,.745,.496,.369,.216,.056]
    for i in range(5):strip(hedges[i],hedges[i+1],'bush',V[i],V[i+1],us)
    lip=[(x+dx,-1.708,.689) for dx in [-.45,.45]]
    strip([prev[5],prev[4]],lip,'bush',.002,.027)
    # underside falls toward back of planter
    for j,inds in [(0,(0,1)),(-1,(5,4))]:
        A,B=([prev[i] for i in inds] if j==0 else lip)
        H=hedges[j]
        for k in range(12):
            face([A if k<6 else B,H[k],H[k+1]],[uv('bush',us[k],1 if j==0 else .027),uv('bush',us[k],V[j]),uv('bush',us[k+1],V[j])],False,'bush')
        face([A,B,H[6]],[uv('bush',0,1 if j==0 else .027),uv('bush',1,1 if j==0 else .027),uv('bush',.5,V[j])],False,'bush')
    for j,inds in [(0,[0,7,6,5]),(-1,[1,2,3,4])]:
        path=[prev[i] for i in inds]+[lip[j]]+[h[j] for h in reversed(hedges)]
        centre=(x+(.551 if j else -.551),-1.84,.813)
        for m,p in enumerate(path):
            q=path[m-1]
            face([centre,p,q],[uv('green',.5+(y+1.793)*1.59,1-(z-.675)*3.268) for _,y,z in (centre,p,q)],False,'green')
def beam(x):
    x=abs(x);return 3.32-.56*x+.052*x*x
def walls():
    corners=[]; lower=[]; upper=[]
    for i in range(4):
        s,t=[(1,-1),(1,1),(-1,1),(-1,-1)][i]
        c=[(2.43,1.50),(2.45,1.553),(2.485,1.58),(2.606,1.58),(2.68,1.506),(2.68,1.393),(2.653,1.355),(2.6,1.33)]
        corners.append([(s*x,t*y) for x,y in (c if i%2==0 else c[::-1])])
    for i,c in enumerate(corners):
        a=[(x,y,.27) for x,y in c];b=[(x,y,beam(x)) for x,y in c]
        cu=[0,.111,.194,.411,.589,.806,.889,1]
        for m in range(7):
            face([a[m],a[m+1],b[m+1],b[m]],[uv('corner',u,v) for u,v in [(0,cu[m]),(0,cu[m+1]),(1,cu[m+1]),(1,cu[m])]],False,'corner')
        cc=corners[i-1][-1]
        w=2.43 if i%2==0 else 1.33
        top=[wallpt(i,u*w,0) for u in ([-1,-.8,-.6,-.4,-.20,0,.2,.4,.6,.8,1] if i%2==0 else [-1,1])]
        top=[(x,y,beam(x)) for x,y,_ in top]
        upper.extend(top[1:-1]+b);lower.extend(a)
        l=[(*cc,.27),a[0]]+top[::-1]
        key=['front','side','back','side'][i]
        def proj(x,y,z):
            return ((.5+x/4.86,.5+y/2.66,.5-x/4.86,.5-y/2.66)[i],1-(z-.27)/((beam(2.6) if i%2 else 3.32)-.27))
        fill(l,holes[i],(i%2,2),key,proj)
    return lower,upper
def base(lower):
    levels=[(2.66,1.555,.129,-.06982421875,1),(2.71,1.61,.115,-.007,.876),(2.71,1.61,.115,.246,.184),(2.676,1.58,.064,.27,.081)]
    # top rim has to enclose the timber arrises
    levels[-1]=(2.696,1.596,.098,.27,.07)
    loops=[[(x,y,z) for x,y in rect(w,h,r)] for w,h,r,z,v in levels]
    for i in range(3):
        for j in range(8):
            k=(j+1)%8
            if i==1 and j==0:continue
            strip([loops[i][j],loops[i][k]],[loops[i+1][j],loops[i+1][k]],'base',levels[i][-1],levels[i+1][-1],([0,1] if j%4==0 else ([0,.601] if j%2==0 else [.68,.721])))
    fill(loops[-1],[lower],(0,1),'base',lambda x,y,z:(.5+x/5.4,.038+y*.022))
    fill(loops[0],[],(0,1),'bottoms',lambda x,y,z:(.5+x/5.42,(y+1.61)/3.22))
    join=deck()
    fill(loops[1][:2]+loops[2][:2][::-1],[join],(0,2),'base',lambda x,y,z:(.5+x/5.19,.876-(z+.007)*.692/.253))
def deck():
    levels=[(1.60,2.596,.071,.016,1),(1.613,2.622,.066,.102,.65),(1.674,2.659,.074,.125,.56),(1.70,2.675,.085,.209,.17),(1.668,2.642,.068,.235,0)]
    loops=[]
    for w,b,r,z,v in levels:
        L=[(x,y,z) for x,y in [(-w,-1.61),(-w,-b+r),(-w+r,-b),(w-r,-b),(w,-b+r),(w,-1.61)]]
        if loops:
            strip(loops[-1],L,'deckside',lv,v,[0,.246,.27,.73,.754,1])
        loops.append(L);lv=v
    fill(loops[-1],feet,(0,1),'deck',lambda x,y,z:(.5+x/3.336,(-y-1.61)/1.032))
    fill(loops[0],[],(0,1),'bottoms',lambda x,y,z:(.5+x/5.42,(y+2.7)/3.22))
    return [l[0] for l in loops]+[l[-1] for l in reversed(loops)]
feet=[]; under=[]
def canopy(x,d):
    return 1.971-.267*d+.067*d*d+.026*(x/1.81)**2
def post(s):
    rows=[(.103,.235,1),(.114,.263,.953),(.111,.423,.813),(.091,.452,.781),(.074,.458,.744),(.066,1.396,.255),(.091,1.47,.21),(.102,1.486,.186),(.105,1.613,.109),(.118,None,0)]
    for i,(w,z,v) in enumerate(rows):
        r=[(1.55*s+a,-2.5+b,(z if z!=None else canopy(1.55*s+a,1-b))) for a,b in rect(w,w,w*.32)]
        if i:strip(ring(L),ring(r),'post',lv,v,[0,.189,.25,.439,.5,.689,.75,.939,1])
        else:feet.append(r)
        L=r;lv=v
    under.append(r)
def lamp():
    rows=[(.028,1.085,1),(.062,1.125,.925),(.058,1.164,.868),(.138,1.206,.75),(.144,1.231,.71),(.125,1.249,1),(.138,1.357,.52),(.116,1.479,0),(.157,1.492,.58),(.164,1.524,.51),(.129,1.539,.45),(.078,1.618,.306),(.044,1.63,.25),(.029,1.665,.20),(.029,None,0)]
    for i,(r,z,v) in enumerate(rows):
        L=[(.95+r*sin(2*pi*t),-2.55-r*cos(2*pi*t),z or canopy(.95+r*sin(2*pi*t),1.05+r*cos(2*pi*t))) for t in seq(10)[:-1]]
        if i:
            if 6<=i<=7:strip(ring(A),ring(L),'lantern',lv,v,lit=True)
            else:strip(ring(A),ring(L),'lamp',.674 if i==5 else (.63 if i==8 else lv),.63 if i==5 else v)
        else:fill(L,[],(0,1),'lamp',lambda x,y,z:(.5+(x-.95),.97+y+2.55))
        A=L;lv=v
    under.append(L)
def tent():
    for s in [-1,1]:post(s)
    lamp()
    # A single canvas shell, including the return at its scalloped hem.
    def curve(n,d,off,drop=0,amp=0):
        res=[]
        for t in seq(n):
            x=(2*t-1)*1.81
            q=sin(pi*t*13)**2
            res.append((x,-1.50-d-amp*q,canopy(x,d)+off-drop*(.5-.5*cos(2*pi*t*13))**.48))
        return res
    top=[curve(26,d,h,0,amp) for d,h,amp in [(0,.059,0),(.436,.049,0),(.941,.054,.004),(1.226,.056,.005),(1.277,.028,.007)]]
    V=[0,.265,.575,.762,.8]
    for i in range(4):strip(top[i],top[i+1],'tent',V[i],V[i+1])
    a=top[-1];b=curve(52,1.288,-.084,.074,.01278125)
    for i in range(26):
        p,q=a[i:i+2];r,s,t=b[i*2:i*2+3]
        for ps,ts in [([p,r,s],[(0,.8),(0,.968),(1,.977)]),([p,s,q],[(0,.8),(1,.977),(2,.8)]),([q,s,t],[(2,.8),(1,.977),(2,.968)])]:
            face(ps,[uv('tent',(i*2+u)/52,v) for u,v in ts],False,'tent')
    c=curve(52,1.26,-.095,.074,.011)
    strip(b,c,'tent',.974,1)
    base=curve(26,0,0)
    back=curve(26,1.212,0)
    loops=[curve(26,d,0) for d in (.436,)]
    strip(base,loops[0],'tentback',0,.36)
    fill(loops[0]+back[::-1],under,(0,1),'tentback',lambda x,y,z:(.5+x/3.62,(-y-1.5)/1.212))
    for i in range(26):
        p,q=back[i:i+2];r,s,t=c[i*2:i*2+3]
        for ps,ts in [([p,r,s],[(0,.87),(0,1),(1,1)]),([p,s,q],[(0,.87),(1,1),(2,.87)]),([q,s,t],[(2,.87),(1,1),(2,1)])]:
            face(ps,[uv('tentback',(i*2+u)/52,v) for u,v in ts],False,'tentback')
    for j in (0,-1):
        A=[l[j] for l in top]+[b[j],c[j],back[j],loops[0][j],base[j]]
        fill(A,[],(1,2),'awningside',lambda x,y,z:((-1.50-y)/1.288,.014+(.059+canopy(x,-1.50-y)-z)*6.3))
    holes[0].append(base+top[0][::-1])
def roof(upper):
    border=[]
    def eave(x,y):
        return beam(x)+.046*(abs(y)/1.91)**3
    n=28
    T=seq(n)
    for s in (-1,1):
        for k in range(6):
            vals=[.166,.735,1.31,1.88,2.446,3.004]
            x=vals[k]
            W=[]
            for t in T:
                a=sin(7*pi*t)**2
                b=sin(14*pi*t)**2
                q=(.94*a+.36*b) if k else 0
                y=(2*t-1)*1.91+(.079*sin(pi*t)*sin(k*2.91+.51) if k and k!=5 else 0.)
                xi=x+(.071 if k!=5 else .04744)*q
                if k==0:xi=x
                W.append((s*xi,y,eave(xi,y)+.178+q*.013))
            if k==0:
                R=[W];V=[0]
            else:
                outer=[];edge=[]
                for j,(xx,y,z) in enumerate(W):
                    q=sin(7*pi*T[j])**2
                    dx=.010 if k==5 else .023
                    edge.append((xx+s*dx,y,z+.038))
                    outer.append((xx-s*.016,y,z+.067+.029*q))
                R.extend([outer,edge,W]);V.extend([(k-.136)/5,(k-.073)/5,k/5])
        for j in range(15):
            strip(R[j],R[j+1],'roof',V[j],V[j+1])
        C=[];M=[]
        for x,y,z in R[-1]:
            C.append((s*2.976,y,eave(2.976,y)+.036))
            M.append((s*3.01,y,eave(3,y)+.118))
        # Eave return and continuous soffit
        strip(R[-1],M,'roofside',0,.246)
        strip(M,C,'roofside',.246,.78)
        D=[(2.933*s,y*.977,eave(2.933,y*.977)-.044) for _,y,z in C]
        strip(C,D,'roofside',.78,1)
        border.extend(D if s==1 else D[::-1])
        for i,sign in [(0,-1),(-1,1)]:
            row=[r[i] for r in R]
            Q=[(s*x,sign*1.91,eave(x,1.91)+.147) for x in [0,.166,.735,1.31,1.88,2.446,3]]
            A=[(s*x,sign*1.935,eave(x,1.935)+.119) for x in [0,.166,.735,1.31,1.88,2.446,2.974]]
            B=[(s*x,sign*1.935,eave(x,1.935)-.003) for x in [0,.166,.735,1.31,1.88,2.446,2.954]]
            E=[(s*x,sign*1.91*.977,eave(x,1.91*.977)-.044) for x in [0,.166,.735,1.31,1.88,2.446,2.933]]
            U=[abs(x)/3 for x,y,z in Q]
            strip(Q,A,'fascia',.054,.188,U)
            # Carved lower edge of the barge board, softly scalloped.
            for j in range(6):
                if j==0:
                    strip(A[:2],B[:2],'fascia',.188,.796,U[:2])
                    strip(B[:2],E[:2],'fascia',.796,1,U[:2])
                else:
                    def arc(L):
                        x,y,z=interpolate(L[j],L[j+1],.56)
                        return (x,y,z-.031)
                    X=arc(B);Y=arc(E)
                    border.append(Y)
                    mid=U[j]*.44+U[j+1]*.56
                    P=[A[j],A[j+1],B[j+1],X,B[j]]
                    UT=[(U[j],.188),(U[j+1],.188),(U[j+1],.796),(mid,.796),(U[j],.796)]
                    for ids in [(0,1,3),(1,2,3),(3,4,0)]:
                        face([P[h] for h in ids],[uv('fascia',*UT[h]) for h in ids],False,'fascia')
                    strip([B[j],X,B[j+1]],[E[j],Y,E[j+1]],'fascia',.796,1,[U[j],mid,U[j+1]])
            border.extend(E[:-1])
            for j in range(5):
                ps=row[3*j:3*j+4]+[Q[j+2],Q[j+1]]
                inds=([5,0,1],[5,1,4],[4,1,3],[1,2,3])
                for f in inds:
                    face([ps[h] for h in f],[uv('roofside',(.2*j+[0,.167,.185,.2,.2,0][h]),[.73,.074,.32,.73,1,1][h]) for h in f],False,'roofside')
            # front corners of rafter
            # last Q is the bevel of the edge return
            
            p=[Q[-1],M[i],C[i],D[i],B[-1],A[-1]]
            face([row[-1],Q[-1],M[i]],[uv('roofside',u,v) for u,v in [(.9,0),(.83,.24),(.91,.25)]],False,'roofside')
            for j in range(1,5):
                face([p[0],p[j],p[j+1]],[uv('fascia',.988-(abs(y)-1.91)*.211+(abs(x)-3)*.179,.1+(Q[-1][2]-z)*4.7) for x,y,z in [p[0],p[j],p[j+1]]],False,'fascia')
    # Delete duplicate endpoints before sorting the four runs of the soffit outline.
    border=sorted(list(dict.fromkeys(border)),key=lambda p:math.atan2(p[1],p[0]))
    fill(border,[upper],(0,1),'soffit',lambda x,y,z:(.5+x/5.87,.5+y/3.74))
    def crown(y):
        r=abs(y)/1.91
        # swept blue ceramic saddle
        rise=.13482421875*r**5
        return [(x,y,z+lift) for x,z,lift in [(-.166,beam(.166)+.178,.046*r**3),(-.18,3.45,rise*.78),(-.139,3.519,rise),(-.066,3.56,rise),(.066,3.56,rise),(.139,3.519,rise),(.18,3.45,rise*.78),(.166,beam(.166)+.178,.046*r**3)]]
    for j in range(0,n,2):
        a,b,c=[crown((2*t-1)*1.91) for t in T[j:j+3]]
        for i in range(7):
            pp=[a[i],a[i+1],c[i+1],c[i]]
            if i==0:pp.append(b[i])
            if i==6:pp.insert(2,b[i+1])
            face(pp,[uv('ridge',.5+y/3.82,(i+(m in ([1,2,3] if i==6 else [1,2])))/7) for m,(x,y,z) in enumerate(pp)],False,'ridge')
    for s in (-1,1):
        L=crown(s*1.91)+[(x,1.91*s,eave(x,1.91)+.147) for x in (.166,0,-.166)]
        N=[(x*.87,s*1.970215,3.518+(z-3.518)*.87) for x,y,z in L]
        for i,p in enumerate(L):
            a=[p,L[i-1],N[i-1],N[i]]
            face(a,[uv('end',.5+x/.37,(3.70-z)/.29) for x,y,z in a],False,'end')
        fill(N,[],(0,2),'end',lambda x,y,z:(.5+x/.37,(3.70-z)/.29))
def build():
    for s in (-1,1):
        window(0,1.70*s,1.25,.391,.358)
        pot(s)
        window(2-s,0,1.25,.352,.351)
    window(0,0,2.716,.262,.218)
    door()
    tent()
    lower,upper=walls()
    base(lower)
    roof(upper)
    import collections
    counts=collections.Counter()
    for a,b in zip(tags,faces):counts[a]+=len(b)-2
    print('GEOMETRY',len(verts),sum(counts.values()),counts)
    me=bpy.data.meshes.new('Cottage')
    me.from_pydata(verts,[],faces)
    uv_layer=me.uv_layers.new(name='Atlas')
    for j,p in enumerate(me.polygons):
        p.material_index=mats[j]
        for l,t in zip(p.loop_indices,uvs[j]):uv_layer.data[l].uv=t
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    print('edges',len(bm.edges),'defects',sum(not e.is_manifold or not e.is_contiguous for e in bm.edges))
    bad=[e for e in bm.edges if not e.is_manifold or not e.is_contiguous]
    for e in bad[:10]:print('EDGE',*[tuple(round(c,4) for c in v.co) for v in e.verts],[tags[f.index] for f in e.link_faces])
    print('short',sum(e.calc_length()<.008 for e in bm.edges))
    for e in [e for e in bm.edges if e.calc_length()<.008][:6]:print('SHORT',*[tuple(round(c,5) for c in v.co) for v in e.verts])
    from mathutils.bvhtree import BVHTree
    bm.faces.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    cross=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(bm.faces[a].verts)&set(bm.faces[b].verts)]
    print('CROSS',len(cross))
    for a,b in cross[:20]:print(tags[a],tags[b],faces[a],faces[b],*(tuple(round(x,4) for x in bm.faces[i].calc_center_median()) for i in [a,b]))
    bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY')
    bm.to_mesh(me);bm.free()
    return me
