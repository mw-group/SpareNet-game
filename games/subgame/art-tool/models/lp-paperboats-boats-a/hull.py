"""Fold net for Pond Post. Measures in metres, atlas addresses in texels."""
from math import sin,cos,pi
import numpy as np
import bpy,bmesh

# Longitudinal stations from the centre fold to either end of each flap
U=[0,.115,.206,.272,.334,.428,.49,.547,.645,.704,.758,.838,.926,1.]
N=len(U)-1

def mesh(hue,wet):
    verts=[]; faces=[]; patches=[]
    def vertex(p):
        verts.append(p)
        return len(verts)-1
    def face(ids,coords):
        assert len(set(ids))==len(ids)
        faces.append(tuple(ids)); patches.append(coords)
    X=8+340*wet; Y=14+200*hue
    # Four gores on each closed contour. Both ends have a narrow turned fold.
    def shape(i,s,e,part,t):
        u=U[i]
        # s is across (+ starboard), e along (+ aft)
        a=wet/2
        cut=0
        roll=0
        if wet:
            # Torn gunwales. The V cuts follow a different set of folds on each side.
            tears={(1,1):[(6,.191),(10,.125)],(-1,-1):[(3,.195),(9,.21)],
                   (-1,1):[(9,.215),(2,.145)],(1,-1):[(4,.128),(11,.198)]}
            for k,(mark,depth) in enumerate(tears[s,e]):
                if k==1 and wet==1:continue
                if i==mark: cut+=depth*(.61 if wet==1 else 1)
                if i==mark+1: roll+=a
                if i==mark-1: roll-=.44*a
        # Wet paper crumples along the join between the corners and the sides.
        wob=a*(.021*sin(10*u+e*.8)*sin(pi*u)+.01*sin(22*u+s)*sin(pi*u)+.016*s*(1-u))
        dent=a*(.026*cos(9*u-e*.6)*sin(pi*u)+.026*s*(1-u)-.026*sin(pi*u))
        def outer(t):
            w=.5195*(1-.19*min(u,.272)-1.302*max(0,u-.272))
            x=.016+w*t+.014*sin(pi*t)*sin(pi*(1-u)*.5)
            y=u*(.638+.761*t)+.022*t*sin(pi*u)
            z=-.01074+t*(.464+.281*u**1.38)+.02*t*max(0,1-u/.272)
            # A narrow pressed shoulder either side of the racing stripe
            if t>.57 and t<.69: x+=.009*(1-u)
            return x,y,z
        def inside(t):
            f=1-.16*min(u,.272)-1.314*max(0,u-.272)
            x=.016+(.232+.244*t)*f
            y=u*(.776+.56*t)+.02*t*sin(pi*u)
            z=.245+.058*u+.016*abs(sin(pi*u))+t*(.201+.21*u**1.45+.012*max(0,1-u/.272))
            return x,y,z
        if part=='crown':
            x,y,z=inside(0)
            x=.016+(.232*(1-.995*u))*(1-t)+(.232*(1-.16*min(u,.272)-1.314*max(0,u-.272))-.232*(1-.995*u))*(1-t)**4
            x-=.009*t
            x+=.008*sin(pi*u)*sin(pi*t)+.036*(1-u)*sin(pi*t)
            y=y*(1-t)
            z=z+(1.201-z)*t
            x+=wob*(1-t)*.25
            lean=(.028+.058*t)*a
            y+=a*.054*sin(pi*t)*u
            z-=wet*(.05+.04*t)
            z+=a*(.018*cos(15*u+e)*sin(pi*u)*sin(2*pi*t)+dent*.22*(1-t))
            return (s*x+lean,e*y,z),0
        if part=='outer':
            x,y,z=outer(t); b=t
        if part=='lip':
            x,y,z=outer(1); xt,yt,zt=inside(1)
            x+=t*(xt-x);y+=t*(yt-y);z+=.014 if t<.5 else -.004
            b=1
        if part=='inner':
            x,y,z=inside(t); b=.32+.68*t
        # Creased paper pressed down and in at the torn edges. Move the UV as well.
        cr = cut*(max(0,(b-.55)/.45)**1.07)
        x+=wob*(b-cr)+.003*roll*b*b-(.511*(1-.19*min(u,.272)-1.302*max(0,u-.272)))*cr
        z+=dent*(b-cr)-(.46+.28*u**1.38)*cr+.022*roll*b**4
        y+=.012*roll*b*b-.69*u*cr
        z-=wet*(.064*z+.021*b)
        # Downturned ends of the waterlogged boat
        z-=a*(.071 if e==1 else .028)*u**6*b
        x=s*x+.028*a*(1-b)*min(1,(b/.32))
        return (x,e*y,z),cr
    def ring(part,t):
        r={}; c={}
        for s in (1,-1):
            for e in (1,-1):
                for i in range(N+1):
                    key=s,e,i
                    if not i and e==-1:
                        r[key]=r[s,1,0];c[key]=c[s,1,0]
                        continue
                    p,d=shape(i,s,e,part,t)
                    r[key]=vertex(p);c[key]=d
        return r,c
    # Unfold one sector, with separate texel space for the small edge return.
    def chart(kind,t,k,d=0):
        s,e,i=k; u=U[i]
        if kind=='o': return X+313*u,Y+174*t-142*d
        if kind=='l': return X+313*u,Y+174+t
        if kind=='i': return X+313*u,410+113*t-110*d
        return peakuv(t,u)
    def peakuv(t,u):
        px=u*(270-240*t)
        return (X+px,542+256*t) if not hue else (X+326-px,798-256*t)
    def link(R,Q,kind,t,v):
        r,rc=R;q,qc=Q
        for s in (1,-1):
            for e in (1,-1):
                for i in range(N):
                    j=s,e,i; k=s,e,i+1
                    face([r[j],r[k],q[k],q[j]],[chart(kind,t,j,rc[j]),chart(kind,t,k,rc[k]),chart(kind,v,k,qc[k]),chart(kind,v,j,qc[j])])
        for e in (1,-1):
            j=1,e,N;k=-1,e,N
            a,b=chart(kind,t,j),chart(kind,v,j)
            w=9 if kind!='p' else (-5 if hue else 5)
            face([r[j],r[k],q[k],q[j]],[a,(a[0]+w,a[1]),(b[0]+w,b[1]),b])
    R=ring('outer',0)
    for e in (1,-1):
        for i in range(N):
            ids=[(1,e,i),(1,e,i+1),(-1,e,i+1),(-1,e,i)]
            face([R[0][k] for k in ids],[(X+313*U[k[2]],Y if k[0]==1 else Y-6) for k in ids])
    prev=0
    for t in [.064,.34,.576,.637,.842,1]:
        Q=ring('outer',t); link(R,Q,'o',prev,t)
        R=Q;prev=t
    # fold over the lip and in, to the crease at the base of the central peak
    Q=ring('lip',.38); link(R,Q,'l',0,4)
    R=ring('inner',1);link(Q,R,'l',4,9)
    prev=1
    for t in [.86,.56,.17,0]:
        Q=ring('inner',t);link(R,Q,'i',prev,t)
        R=Q;prev=t
    prev=0
    for t in [.172,.391,.585,.747]:
        Q=ring('crown',t);link(R,Q,'p',prev,t)
        R=Q;prev=t

    # The apex is pinched shut around a wooden pin. The mast, pennant and
    # finial share their boundary loops, leaving no buried caps or loose parts.
    a=wet*.5
    def lean(z): return a*(.086+.054*(z-1.201)/.69)
    def mast(r,z):
        return [vertex((lean(z)+r*sin((i-.5)*2*pi/10), r*cos((i-.5)*2*pi/10), z-.09*wet)) for i in range(10)]
    first=mast(.041,1.171)
    for s in (1,-1):
        for e in (1,-1):
            ids=[R[0][s,e,i] for i in range(N+1)]
            top={ (1,1):[3,2,1],(-1,1):[8,9,0],(1,-1):[3,4,5],(-1,-1):[8,7,6]}[s,e]
            cuts=[0,3,9,N]
            # Connect the coarse collar to the four highly folded panels
            ip=0
            for j in range(3):
                while ip<cuts[j+1]:
                    u1=U[ip]; u2=U[ip+1]
                    face([ids[ip],ids[ip+1],first[top[j]]],[peakuv(prev,u1),peakuv(prev,u2),peakuv(1,j/2)])
                    ip+=1
                if j<2: face([ids[ip],first[top[j]],first[top[j+1]]],[peakuv(prev,U[ip]),peakuv(1,j/2),peakuv(1,(j+1)/2)])
    for e,k,l in [(1,1,0),(-1,5,6)]:
        p=peakuv(prev,1);q=peakuv(1,1);w=-5 if hue else 5
        face([R[0][1,e,N],R[0][-1,e,N],first[l],first[k]],[p,(p[0]+w,p[1]),(q[0]+w,q[1]),q])
    def tube(A,B,u,v,orb=False,omit=False):
        for i in range(10):
            if i==0 and omit:continue
            j=(i+1)%10
            if orb:
                uv=lambda i,t:(741+26.7*i,910+102*t)
            else:
                uv=lambda i,t:(741+267*t,822+7.2*i)
            face([A[i],A[j],B[j],B[i]],[uv(i,u),uv(i+1,u),uv(i+1,v),uv(i,v)])
    A=first
    wind=[0,.255,.525,.76,1]
    start=1.352; end=1.765
    courses=[(1.198,.036),(1.235,.031),(start,.032)]+[(start+v*(end-start),.032) for v in wind[1:]]+[(1.786,.042),(1.806,.045)]
    h=1.171
    poles=[]
    for z,r in courses:
        B=mast(r,z)
        tube(A,B,(h-1.171)/.635,(z-1.171)/.635,omit=h>=start-.00001 and z<=end+.00001)
        if start-.00001<=z<=end+.00001:poles.append((B[0],B[1]))
        A=B; h=z
    for i,(z,r) in enumerate([(1.824,.071),(1.851,.064),(1.874,.046),(1.886,.025)]):
        B=mast(r,z); tube(A,B,i*.216,(i+1)*.216,True)
        A=B
    pin=vertex((lean(1.89),0,1.89-.09*wet))
    for i in range(10):
        face([A[i],A[(i+1)%10],pin],[(741+26.7*i,998.128),(741+26.7*(i+1),998.128),(741+26.7*(i+.5),1012)])

    F=[0,.065,.145,.24,.336,.407,.48,.558,.62,.685,.76,.827,.876,.936,1]
    def flagpoint(u,v,j):
        # slackens progressively as it picks up pond water
        cut1=a*.36 if u==.558 else 0
        cut2=a*.39 if u==.827 and wet==2 else 0
        v=v+(1-v)*cut1-v*cut2
        y=.032*.951+.814*u
        z=(1-u)*(start+(end-start)*v)+u*(1.468+.019*v)-.046*sin(1.55*pi*u)*u-.098*u
        z+=.051*sin(2*pi*u)-a*(.278*u**1.38+.056*sin(pi*u))
        x=lean(z)+(.012 if j else -.012)+.067*sin(2*pi*u)*(.79+.21*v)+.369*u+.033*u*(1-u)*(1-v)
        return (x,y,z-.09*wet),v
    def flaguv(u,v):
        return (8+360*hue+343*u,914+(v-.5)*(174-160*u))
    T={}
    for i,u in enumerate(F):
        S={}
        for m,v in enumerate(wind):
            if i==len(F)-1 and 0<m<4:continue
            for j in range(2):
                p,vv=flagpoint(u,v,j)
                S[j,m]=(vertex(p) if i else poles[m][j],flaguv(u,vv))
        def panel(*pairs):face([d[0] for d in pairs],[d[1] for d in pairs])
        if i:
            for j in (0,1):
                if i==len(F)-1:
                    panel(T[j,0],S[j,0],T[j,1])
                    panel(T[j,1],S[j,0],T[j,2])
                    panel(T[j,2],S[j,0],S[j,4])
                    panel(T[j,2],S[j,4],T[j,3])
                    panel(T[j,3],S[j,4],T[j,4])
                else:
                    for m in range(4):panel(T[j,m],S[j,m],S[j,m+1],T[j,m+1])
            for m,sign in [(4,1),(0,-1)]:
                def offset(d):
                    k,(x,y)=d;return k,(x,y+sign*6)
                panel(T[0,m],S[0,m],offset(S[1,m]),offset(T[1,m]))
        T=S
    def endUV(d):
        k,(x,y)=d;return k,(x+6,y)
    panel(T[0,0],T[0,4],endUV(T[1,4]),endUV(T[1,0]))

    P=np.array(verts)
    dims=np.array([1.0712890625 if wet<2 else 1.0703125,2.7978515625,[1.90087890625,1.8115234375,1.72216796875][wet]])
    P=(P-P.min(0))/np.ptp(P,axis=0)*dims-dims*[.5,.5,0]+[0,0,[-.0107421875,-.01171875,-.01220703125][wet]]
    me=bpy.data.meshes.new('hard'); me.from_pydata(P.tolist(),[],faces)
    me.update(); assert not me.validate()
    uv=me.uv_layers.new(name='Pond')
    uv.data.foreach_set('uv',(np.array([t for patch in patches for t in patch],np.float32)/1024).ravel())
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges)
    from mathutils.bvhtree import BVHTree
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
    bm.faces.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    for j,k in tree.overlap(tree):
        # BVH overlap can also report two faces meeting at a common vertex.
        assert set(bm.faces[j].verts).intersection(bm.faces[k].verts)
    assert min(e.calc_length() for e in bm.edges)>=.01
    assert all(f.calc_area()>1e-7 for f in bm.faces)
    assert bm.calc_volume(signed=True)>0
    print('Surface',len(verts), 'vertices,',len(bm.faces),'triangles')
    bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new('hard',me);bpy.context.scene.collection.objects.link(ob)
    return ob
