# Timber rails, mortised directly into their uprights. The same profile meets
# its neighbour on the tile boundary, including the snow.
def octagon(x,y,z,w,d,b=.28):
    return [(x+i*w,y+j*d,z) for i,j in [(-1+b,-1),(1-b,-1),(1,-1+b),(1,1-b),(1-b,1),(-1+b,1),(-1,1-b),(-1,-1+b)]]
def profile(x,y,z,r=.046,h=.097,puff=.05,lip=1.09):
    return [(x,y+a*r,z+b) for a,b in [(-1,0),(1,0),(1,h),(lip,h+puff*.68),(0,h+puff),(-lip,h+puff*.65),(-1,h)]]
def span(M,sections,mat='oak'):
    for index,(a,b) in enumerate(zip(sections,sections[1:])):
        u=index/(len(sections)-1);r=(index+1)/(len(sections)-1)
        if a[0][0]==-1.25:u=.5
        if b[0][0]==1.25:r=.5
        for j,tex in enumerate(['shade',mat,'icing','icing','icing','icing',mat]):
            k=(j+1)%len(a)
            v,s=[(1,0),(1,0),(1,.42),(.42,0),(0,.42),(.42,1),(0,1)][j]
            M.face([a[j],a[k],b[k],b[j]],tex,[(u,v),(u,s),(r,s),(r,v)])
def timber(M,x,y,z,w,top,left,right,free=False,pattern='tulip'):
    # with the outer four vertices facing the viewer and cut-out sections in local coordinates
    B=octagon(x,y,z,w,w,.235)
    T=octagon(x,y,top,w,w,.235)
    if free:
        foot=octagon(x,y,-.1,w*1.52,w*1.54,.45)
        M.band(foot,B,'collar',v=.03,s=.92)
    for i in range(8):
        j=(i+1)%8
        H=left if i==6 else right if i==2 else []
        if H:
            p=[B[i],B[j],T[j],T[i]]
            # Partition the face into a middle strip pierced by rails, and two thin side strips
            rev=i==6
            def patch(face):
                M.face(face,'post',[(.5+(pt[1]-y)*(-1 if rev else 1)/(1.54*w),(top-pt[2])/(top-z)) for pt in face])
            a,b,c,d=p
            prev=None
            for L in H:
                i0,i1,i2,i3,i4,i5,i6=L if not rev else [L[t] for t in [1,0,6,5,4,3,2]]
                if not prev:
                    patch([a,b,i1,i0])
                    patch([a,i0,i6]);patch([a,i6,i5])
                    patch([i1,b,i2]);patch([i2,b,i3])
                else:
                    l,m,r=prev
                    patch([a,l,i0]);patch([a,i0,i6]);patch([a,i6,i5])
                    patch([r,b,i1]);patch([i1,b,i2]);patch([i2,b,i3])
                    patch([l,m,i0]);patch([m,r,i1,i0])
                prev=(i5,i4,i3)
            l,m,r=prev
            patch([a,l,d]);patch([r,b,c])
            patch([l,m,d]);patch([m,r,c,d])
        else:
            M.quad(B[i],B[j],T[j],T[i],pattern if i in (0,4) else 'post' if i%2==0 else 'shade')
    S=octagon(x,y,top+.036,w*1.28,w*1.28,.418)
    U=octagon(x,y,top+.103,w*.902,w*.902,.52)
    M.band(T,S,'icing',v=.56,s=1)
    for i in range(8):
        j=(i+1)%8
        M.quad(S[i],S[j],U[j],U[i],'icing',i/8,(i+1)/8,.14,.56)
        M.face([U[i],U[j],(x-.012,y-.005,top+.136)],'icing',[(i/8,.14),((i+1)/8,.14),(.5,0)])
    return B
def fence():
    M=Skin('fence')
    def rails(x,t):
        return profile(x,0,.132+.231*t,.043,.09,.053+.006*cos(abs(x)*9+t)+.001*sin(x*4*pi))
    for x in [-.625,.625]:
        timber(M,x,0,.072,.121,.587,[rails(x-.121,t) for t in (0,1)],[rails(x+.121,t) for t in (0,1)],True)
    for t in (0,1):
        for run in [[-1.25,-.746],[-.504,.504],[.746,1.25]]:
            span(M,[rails(x,t) for x in run],'oak')
fence()
def bridge():
    M=Skin('bridge')
    def rise(x):return .412-.094*x*x
    w=.108
    def rail(x,y):return profile(x,y,rise(x)+.199,.044,.093,.060+.006*sin(x*12),1.2)
    def cross(x):
        z=rise(x)
        low=max(-.10,.185-.130*x*x)
        return [(x,-.746,low),(x,.746,low),(x,.799,z-.044),(x,.78,z+.027),(x,.488,z),(x,-.488,z),(x,-.78,z+.027),(x,-.799,z-.044)]
    X=[-2,-1.83,-1.49,-1.10,-.65,-.174,.174,.65,1.1,1.49,1.83,2]
    for i,(x,r) in enumerate(zip(X,X[1:])):
        p=cross(x);q=cross(r)
        post=i in (1,5,9)
        for j in range(8):
            k=(j+1)%8
            pts=[p[j],p[k],q[k],q[j]]
            if j==0:
                if p[j][2]==q[j][2]==-.1:continue
                M.quad(*pts,'shade')
            if j in (1,7):
                u,t=[.5+math.copysign(.5*abs(s/2)**.52,s) for s in (x,r)]
                tex='heart'
                v,b=(1,0) if j==1 else (0,1)
                if abs(.5*(x+r))>1.48:
                    tex='stones';u,t=0,.5
                M.face(pts,tex,[(u,v),(u,b),(t,b),(t,v)])
            if j in (2,6):
                v,b=(1,.24) if j==2 else (.24,1)
                M.face(pts,'icing',[(x/4+.5,v),(x/4+.5,b),(r/4+.5,b),(r/4+.5,v)])
            if j==4:
                M.face(pts,'path',[(a/4+.5,.5-y*.98) for a,y,z in pts])
            if j in (3,5):
                def pile(f):
                    M.face(f,'drift',[(a/4+.5,(abs(y)-.488)/.292) for a,y,z in f])
                if not post:
                    pile(pts);continue
                cx=(x+r)*.5;cy=.633 if j==3 else -.633
                L=[rail(cx-w,cy)] if cx>-1 else []
                R=[rail(cx+w,cy)] if cx<1 else []
                inner=timber(M,cx,cy,rise(cx)+.062,w,rise(cx)+(.435 if abs(cx)>1 else .383),L,R,False,'leaf' if i==5 else 'post')
                outer=pts[1:]+pts[:1]
                for a in range(4):
                    b=(a+1)%4
                    pile([outer[a],outer[b],inner[2*a+1],inner[2*a]])
                    pile([outer[b],inner[2*b],inner[2*a+1]])
    for y in [-.633,.633]:
        for l,r in [(-1.66+w,-w),(w,1.66-w)]:
            span(M,[rail(x,y) for x in np.linspace(l,r,5)])
    for x in (-2,2):
        p=cross(x)
        def end(f,t,uv):
            if x<0:f=f[::-1];uv=uv[::-1]
            M.face(f,t,uv)
        end([p[0],p[1],p[2],p[4],p[5],p[7]],'collar',[(0,1),(1,1),(1,.48),(.81,.1),(.19,.1),(0,.48)])
        for i in (2,5):
            end(p[i:i+3],'icing',[(0,.46),(.5,.03),(1,.37)])
bridge()
