"""Single-shell distance meshes and small colour transfers from their detailed partners."""
import numpy as np
from math import *
from atlas import sample,grid
from sculpt import Clay
def insert(sheet,x,y,patch):
    h,w=patch.shape[:2]
    sheet[y-6:y+h+6,x-6:x+w+6]=np.pad(patch,((6,6),(6,6),(0,0)),mode='edge')
def bake_wall(sheet,model,x,y,w,h,L,H):
    # Orthographic albedo transfer. Downsample filtered samples to the LOD strip.
    ss=3
    buf=np.zeros((h*ss,w*ss,3),dtype=np.float32)
    depth=np.full(buf.shape[:2],np.inf)
    P=np.array(model.P)
    for tri,uv in zip(model.F,model.T):
        r=P[list(tri)]
        q=(r[:,[0,2]]-[0,H])*[ss*w/(2*L),-ss*h/(H+1)]+[ss*w*.5,0]
        D=np.stack((q[1]-q[0],q[2]-q[0]))
        if abs(np.linalg.det(D))<.001:continue
        x0,y0=np.maximum(0,np.floor(q.min(0))).astype(int)
        x1,y1=np.minimum([w*ss,h*ss],np.ceil(q.max(0))).astype(int)
        yy,xx=np.mgrid[y0:y1,x0:x1]
        if not len(xx.ravel()):continue
        W=(np.stack([xx,yy],-1)+.5-q[0])@np.linalg.inv(D)
        W=np.dstack([1-W.sum(-1),W])
        z=W@r[:,1]
        valid=(W.min(-1)>=-1e-6)&(z<depth[yy,xx])
        u,v=(W[valid]@uv).T/1024
        depth[yy[valid],xx[valid]]=z[valid]
        buf[yy[valid],xx[valid]]=sample(sheet,u,v)
    # propagate the nearest edge texels beyond the broken skyline
    yy,xx=np.indices(depth.shape)
    ok=depth<np.inf
    rows=np.where(ok,yy,len(yy)-1)
    rows=np.minimum.accumulate(rows[::-1],axis=0)[::-1]
    buf=buf[rows,xx]
    for j in range(3):
        holes=buf.sum(2)==0
        buf[holes]=np.roll(buf,1 if j%2 else -1,axis=1)[holes]
    insert(sheet,x,y,buf.reshape(h,ss,w,ss,3).mean((1,3)))
def wall_lod(sheet,model,end):
    if end:
        x,y,w,h,L,H=448,920,52,96,1.625,4.646
        ridge=[(-1.62,4.4),(-1.485,4.59),(-.837,4.644),(-.14,4.63),(.023,4.317),(.34,4.396),(1.41,4.368),(1.617,4.242)]
    else:
        x,y,w,h,L,H=330,920,106,83,3.033,3.459
        ridge=[(-3.02,3.21),(-2.89,3.432),(-1.97,3.45),(-1.74,3.125),(-.715,3.16),(-.47,3.445),(.45,3.425),(.705,3.15),(1.64,3.151),(1.96,3.39),(3.025,3.337)]
    bake_wall(sheet,model,x,y,w,h,L,H)
    m=Clay(model.name[3:]+'-far',40 if end else 50)
    S=[]
    for side in [0,1]:
        b=2*side-1
        R=[m.pt(-L,b*.54,-1.005),m.pt(L,b*.54,-1.005)]
        R+=[m.pt(X,b*(.485+.016*cos(k*3.7)),Z) for k,(X,Z) in enumerate(ridge[::-1])]
        def uv(i):
            X,Y,Z=m.P[i]
            return x+.4+(w-.8)*(.5+X/(2*L)),y+.25+(h-.6)*(H-Z)/(H+1.005)
        # ear clip the broken profile in XZ
        r=R.copy()
        def area(a,b,c):
            v=m.P[b]-m.P[a];u=m.P[c]-m.P[a]
            return v[0]*u[2]-v[2]*u[0]
        while len(r)>2:
            valid=[]
            for j in range(len(r)):
                a,c,d=r[j-2],r[j-1],r[j]
                if area(a,c,d)<1e-6:continue
                if any(min(area(a,c,p),area(c,d,p),area(d,a,p))>=0 for p in r if p not in (a,c,d)):continue
                valid.append((np.linalg.norm(m.P[a]-m.P[d]),a,c,d))
            _,a,c,d=min(valid)
            f=[a,c,d] if not side else [d,c,a]
            m.put(f,[uv(i) for i in f]);r.remove(c)
        S.append(R)
    for i in range(len(R)):
        a,b=S
        f=[a[i],a[i-1],b[i-1],b[i]]
        if i in (0,2):
            uv=[(x+2+int(p in b)*11,y+(H-m.P[p][2])*h/(H+1.005)) for p in f]
        else:
            uv=[(x+(.5+m.P[p][0]/(2*L))*w,y+1+(m.P[p][1]+.55)*5) for p in f]
        m.quad(f,uv)
    return m
def stone_lod(big):
    m=Clay('stack-'+('b' if big else 'a')+'-far',40 if big else 24)
    if big:
        levels=[(5,-1.2,.06,-.43,2.86,2.86,.04,1),(6,1.99,.04,.23,2.962,2.73,-.08,.712),(5,4.304,.04,-.02,1.85,1.945,-.035,.306),(6,6.393,-.428,-.413,2.51,2.50,-.187,.016)]
    else:
        levels=[(5,-1.2,.103,.072,1.888,1.839,.051,1),(4,1.546,-.186,.072,1.266,1.36,-.398,.376),(5,3.197,-.092,-.213,1.425,1.508,-.196,.013)]
    loops=[]
    for n,z,x,y,r,s,t,v in levels:
        B=[]
        for i in range(n):
            ang=t+tau*i/n
            B.append(m.pt(x+r*cos(ang),y+s*sin(ang),z))
        if loops:
            A=loops[-1];N=len(A)
            i=j=0
            while i<N or j<n:
                a=A[i%N];b=B[j%n]
                ta=i/N;tb=j/n
                if (i+.5)/N<=(j+.5)/n:
                    i+=1
                    f=[a,A[i%N],b]
                    q=[(ta,old),(i/N,old),(tb,v)]
                else:
                    j+=1
                    f=[a,B[j%n],b]
                    q=[(ta,old),(j/n,v),(tb,v)]
                if big:
                    # align the same seam on the pentagonal and hexagonal rings
                    q=[(u if z==v and n==6 or z==old and N==6 else np.interp(u,[0,.4,1],[0,.5,1]),z) for u,z in q]
                mid=sum(u for u,vv in q)/3
                def tex(u,z):
                    return (515+min(1,max(0,2*u-int(mid*2)))*104,920.5+z*95) if big else (636.5+u*75,944.5+z*71)
                m.put(f,[tex(*p) for p in q])
        old=v;loops.append(B)
    def top(p):
        X,Y,Z=m.P[p];return 292+21*(X-x)/r,998-16*(Y-y)/s
    m.cap(B,top)
    m.cap(loops[0][::-1],lambda k:(562+15*m.P[k][0],1011+1.25*m.P[k][1]))
    return m
def far(sheet,items):
    # Compress the rock above the water line, preserving the kelp skirt below grade
    u,v=grid(106,96)
    t=np.interp(v,[0,.12,.28,.388,.59,.78,.853,1],[0,.098,.298,.39,.595,.842,.967,.99])
    patch=sample(sheet,(9+776*u)/1024,(10+579*t)/1024)
    insert(sheet,514,920,patch)
    u,v=grid(48,36)
    insert(sheet,268,980,sample(sheet,(655+319*u)/1024,(635+318*v)/1024))
    u,v=grid(76,72)
    t=np.interp(v,[0,.15,.285,.376,.47,.6,.727,1],[0,.096,.23,.38,.714,.866,.975,.998])
    insert(sheet,636,944,sample(sheet,(9+776*u)/1024,(10+579*t)/1024))
    return [stone_lod(False),stone_lod(True),wall_lod(sheet,items[3],False),wall_lod(sheet,items[5],True)]
