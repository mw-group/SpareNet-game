from mathutils.geometry import delaunay_2d_cdt

def table(M,boundary,holes,texture,swivel=False):
    """Constrained triangulation of the visible portion only, with fitted sockets."""
    points=[];faces=[]
    for hole in [boundary]+holes:
        faces.append(list(range(len(points),len(points)+len(hole))))
        points.extend(hole)
    verts,edges,faces,orig,_,src=delaunay_2d_cdt([Vector(p[:2]) for p in points],[],faces,1,1.e-6)
    assert len(verts)==len(points),(len(verts),len(points))
    for face,base in zip(faces,src):
        if len(base)>1 or 0 not in base:continue
        pts=[points[orig[i][0]] for i in face]
        if swivel:pts=pts[::-1]
        M.face(pts,texture,[(.5+p[0]*.409,.5+p[1]*.508) for p in pts])

def counter(M):
    foot=octagon(0,0,-.1,1.181,.866,.17)
    curb=octagon(0,0,.069,1.104,.77,.106)
    base=octagon(0,0,.181,1.125,.785,.11)
    corn=octagon(0,0,.708,1.084,.742,.096)
    board=octagon(0,0,.753,1.197,.881,.096)
    top=octagon(0,0,.88,1.167,.847,.10)
    for i in range(8):
        j=(i+1)%8
        def wall(A,B,t,u=0,r=1):M.quad(A[i],A[j],B[j],B[i],t,u,r)
        wall(foot,curb,'collar')
        wall(curb,base,'rim')
        wall(base,corn,('heart' if i%4==0 else 'rail') if i%2==0 else 'post')
        wall(corn,board,'shade')
        wall(board,top,'oak' if i%2==0 else 'brass')
    return top

def strut(M,x,y):
    def rung(z,r):
        return [(x+i*r,y+j*r,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    a=rung(.88,.086)
    b=rung(1.517,.072)
    c=rung(1.571,.105)
    d=rung(1.652,.103)
    e=rung(1.924,.155)
    for k,(p,q,t) in enumerate([(a,b,'tulip'),(b,c,'shade'),(c,d,'brass'),(d,e,'blue')]):
        for i in range(4):
            j=(i+1)%4
            M.quad(p[i],p[j],q[j],q[i],t if k or i%2==0 else 'post')
    return a,e

def canopy(M,ceil):
    # Each canvas gore fans slightly wider at its scalloped edge.
    n=9;m=4; X=1.296;Y=.995
    def edge(i,j):
        x=2*i/n-1;y=2*j/m-1
        if abs(x-1)<1.e-6:x=1
        if abs(y-1)<1.e-6:y=1
        corner=(abs(x*y))**15
        z=1.935+.077*x*x+.039*(1-y*y)
        return x*(X-.041*corner),y*(Y-.041*corner),z
    inside=[]
    for L,H in [(n,0),(m,1),(n,2),(m,3)]:
        def idx(s):
            return [(s,0),(n,s),(n-s,m),(0,m-s)][H]
        def inner(s):
            i,j=idx(s)
            return ((2*i/n-1)*1.202,(2*j/m-1)*.897,1.924)
        def droop(s,t):
            i,j=idx(s+t)
            x,y,z=edge(i,j)
            c=sin(t*pi)**.445
            return x*(.986+.021*c),y*(.983+.026*c),z-.112-.151*c
        for s in range(L):
            t=('cream' if s%2==0 else 'sun') if H%2 else ('sun' if s%2==0 else 'cream')
            inside.append(inner(s))
            a=edge(*idx(s));b=edge(*idx(s+1))
            if H%2==0 and s==4:t='badge'
            # Vertical welt, broad round scallop, inward facing fold.
            steps=[0,.07,.224,.50,.776,.93,1]
            pts=[droop(s,d) for d in steps]
            front=pts+[a,b]
            back=pts+[inner(s),inner(s+1)]
            emblem=[(u,.64+.36*sin(pi*u)**.56 if t=='badge' else 1) for u in steps]+[(0,0 if t=='badge' else .734),(1,0 if t=='badge' else .734)]
            for ids in [(i,i+1,7 if i<3 else 8) for i in range(6)]+[(7,3,8)]:
                M.face([front[k] for k in ids],t,[emblem[k] for k in ids])
                M.face([back[k] for k in ids[::-1]],'shade',[(steps[k],1) if k<7 else (k-7,0) for k in ids[::-1]])
        if H%2:
            peak=(-1 if H==3 else 1)*1.095,0,2.536
            for a in (1,2):
                M.face([edge(*idx(a)),edge(*idx(a+1)),peak],'cream' if a%2==0 else 'sun',[(0,.734),(1,.734),(.5,0)])
    table(M,inside,ceil,'under',True)
    def point(i,k,y):
        s=i*2/n-1
        if k==0:return edge(i,0 if y<0 else m)
        a=[0,.42,.79,1][k]
        return s*(X-.201*a),y*(1-a)*Y,1.935+.077*s*s+.435*a**1.87+.089*a*s*s
    # ridge centre settles gently under its own weight
    for i in range(n):
        t='sun' if i%2==0 else 'cream'
        for y in [-1,1]:
            for k in range(3):
                p=[point(a,b,y) for a,b in [(i,k),(i+1,k),(i+1,k+1),(i,k+1)]]
                if y>0:p=p[::-1]
                v,r=[.734,.465,.19,0][k:k+2]
                if y>0:v,r=r,v
                M.quad(*p,t,0,1,r,v)
    # end returns from the ridge down to the tip of each stripe
    for side,i in [(-1,0),(1,n)]:
        for y in [-1,1]:
            mid=edge(i,1 if y==-1 else 3)
            center=edge(i,2)
            P=[point(i,k,y) for k in range(4)]
            for pts,uv in [([P[0],mid,P[1]],[(0,.734),(1,.734),(.5,.465)]),
                            ([mid,P[2],P[1]],[(1,.734),(.75,.19),(.5,.465)]),
                            ([mid,P[3],P[2]],[(1,.734),(.85,0),(.75,.19)])]:
                if side*y==1:pts=pts[::-1];uv=uv[::-1]
                M.face(pts,'cream' if y<0 else 'sun',uv)

def dish(M,x,y,kettle=False):
    n=12 if kettle else 10
    seq=([(0,.211,1),(.046,.251,.86),(.117,.246,.72),(.293,.181,.365),(.339,.181,.29),(.371,.19,.238),(.419,.063,.11),(.457,.060,.006)] if kettle else
         [(0,.107,1),(.037,.129,.911),(.082,.138,.773),(.175,.139,.248),(.224,.125,.02)])
    def ringpoint(j,i):
        z,r,v=seq[j]
        return x+r*sin(2*pi*i/n),y-r*cos(2*pi*i/n),.88+z
    rings=[[ringpoint(j,i) for i in range(n)] for j in range(len(seq))]
    t='copper' if kettle else 'mug'
    for k,(p,q) in enumerate(zip(rings,rings[1:])):
        for i in range(n):
            if kettle and (k in (2,3) and i in (2,3) or k==4 and i in (8,9,2,3)):continue
            if not kettle and i==2 and k in (1,3):continue
            j=(i+1)%n
            a,b=sorted([((i+n//4)%(n//2))/(n//2),(((i+n//4)%(n//2))+1)/(n//2)])
            M.quad(p[i],p[j],q[j],q[i],t,a,b,seq[k+1][2],seq[k][2])
    last=rings[-1]
    if kettle:
        for i,p in enumerate(last):
            pts=[p,last[(i+1)%n],(x,y,1.356)]
            M.face(pts,'brass',[(.5+(a-x)*8,.5+(b-y)*8) for a,b,c in pts])
    else:
        def disk(p):return .5+(p[0]-x)*3.97,.5-(p[1]-y)*3.97
        M.face(last,'cocoa',[disk(p) for p in last])
        # mug handle is a sweep from one socket in the belly to the other
        P=[rings[1][2],rings[1][3],rings[2][3],rings[2][2]]
        for dx,z,r in [(.184,.062,.024),(.221,.088,.025),(.221,.15,.025),(.183,.201,.024)]:
            a=math.atan2(z-.122,dx-.118)
            Q=[(x+dx+t*r*cos(a),y+j*.024,.88+z+t*r*sin(a)) for t,j in [(1,-1),(1,1),(-1,1),(-1,-1)]]
            M.band(P,Q,'foam',v=.35,s=.76)
            P=Q
        Q=[rings[4][2],rings[4][3],rings[3][3],rings[3][2]]
        M.band(P,Q,'foam')
    if kettle:potparts(M,rings,x,y)
    return rings[0]

def potparts(M,R,x,y):
    # rounded carrying handle
    def root(i):
        return [R[4][i],R[4][i+1],R[4][i+2],R[5][i+2],R[5][i+1],R[5][i]]
    P=root(8)
    for j in range(11):
        a=pi*(.95-j*.90/10)
        r=.032+.008*(abs(j-5)<3)
        Q=[(x+(.238+r*cos(b))*cos(a),y-r*sin(b),1.257+(.203+r*cos(b))*sin(a)) for b in [pi*i/3 for i in [5,6,7,8,9,10]]]
        M.band(P,Q,'brass' if j in (0,3,8) else 'copper2');P=Q
    Q=root(2)
    M.band(P,[Q[i] for i in (2,1,0,5,4,3)],'brass')
    # A turned spout that grows out of its socket. The steam continues from the lip.
    P=[R[2][2],R[2][3],R[2][4],R[3][4],R[4][4],R[4][3],R[4][2],R[3][2]]
    seq=[(.281,.248,.077,.49),(.326,.325,.054,.79),(.369,.391,.06,.86),(.393,.443,.065,1.28),
         (.393,.489,.041,1.57),(.365,.536,.043,1.57),(.412,.587,.046,1.57),(.455,.632,.048,1.57),
         (.458,.693,.04,1.57),(.402,.749,.04,1.57)]
    for j,(dx,z,r,a) in enumerate(seq):
        Q=[(x+dx+r*sin(a)*cos(b),y+r*sin(b),.88+z-r*cos(a)*cos(b)) for b in [pi*i/4 for i in range(-1,7)]]
        if j<5:M.band(P,Q,'copper2' if j<3 else 'brass' if j==3 else 'shade')
        else:M.band(P,Q,'steam',v=(9-j)*.2,s=(10-j)*.2,U=[0,.25,.5,.75,1,.75,.5,.25,0])
        P=Q
    for j in range(8):
        M.face([P[j],P[(j+1)%8],(x+.395,y,1.667)],'steam',[(.5+.45*cos(i*pi/4),.5-.45*sin(i*pi/4)) for i in (j,j+1)]+[(.5,.5)])
def stall():
    M=Skin('stall')
    top=counter(M)
    posts=[strut(M,x,y) for x in (-.945,.945) for y in (-.609,.609)]
    canopy(M,[p[1] for p in posts])
    stuff=[dish(M,-.502,-.415,True),dish(M,.183,-.55),dish(M,.565,-.334)]
    table(M,top,[p[0] for p in posts]+stuff,'table')
stall()
