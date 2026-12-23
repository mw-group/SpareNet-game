"""Masonry. Each voussoir and each stone is a patch of the same welded wall skin."""
import numpy as np
from math import *
def block(index,row,u,v):
    return (8+122.4*(index+u),608+74*(row+v))
def wall(Clay,key):
    L,limit,seed={'long':(3.02,520,323),'low':(2.52,320,585),'end':(1.62,460,28)}[key]
    m=Clay('wall-'+key,limit)
    rng=np.random.default_rng(seed)
    def rand(w):return rng.uniform(-w,w)
    if key=='long':
        z=[-1.005,-.095,.695,1.49,2.18,2.79]
        joints=[[-1.77,-.55,.78,1.89],[-2.12,-1.04,.26,1.3,2.24],[-1.74,-.52,.66,1.93],[-2.15,-.96,.01,1.17,2.18],[-1.95,-.43,.7,1.9],[-1.81,-.61,.60,1.82]]
        layers=[3,3,2,1,1,0]
        cap=[(3.406,3.448),(3.185,3.194),(3.442,3.425),(3.23,3.17),(3.385,3.397)]
    elif key=='low':
        z=[-1.005,-.105,.546,.999]
        joints=[[-1.31,-.04,1.22],[-1.64,-.54,.62,1.65],[-1.05,.28,1.51],[-1.254,0,1.252]]
        layers=[3,3,2,0]
        cap=[(1.48,1.507),(1.346,1.315),(1.51,1.54),(1.263,1.285)]
    else:
        z=[-1.005,-.12,.748,1.526,2.175]
        joints=[[-.45,.67],[-.81,.17,.989],[-.49,.61],[-.827,.19,.86],[-.498,.19]]
        layers=[3,3,2,1,0]
        cap=[(4.61,4.635),(4.401,4.375)]
    # map heights on both faces; the short sweep at either end wraps the corner
    knots={};endmarks={};bord=[[],[]]
    for j,h in enumerate(z):
        cuts=sorted(set([-L,-L+.166,L-.169,L]+joints[j]+(joints[j-1] if j else [])))
        for x in cuts:
            off=rand(.025); dz=rand(.032) if j else 0
            for side in [0,1]:
                y=(1 if side else -1)*(.303 if abs(x)==L else .473+rand(.022))
                a=m.pt(x+off+rand(.016),y,h+dz+(rand(.011) if j else 0))
                knots[j,x,side]=a
                if abs(x)==L:endmarks[a]=(j,x,side)
    def along(j,side,a,b):
        return [knots[j,x,side] for x in sorted(q for h,q,s in knots if s==side and h==j and a<=q<=b)]
    def params(r):
        ds=[0]
        for a,b in zip(r,r[1:]):ds.append(ds[-1]+np.linalg.norm(m.P[a]-m.P[b]))
        return np.array(ds)/ds[-1]
    def surface(bottom,top,side,col,row,vbot=1,vtop=0,bulge=0):
        # ascending chains run left to right seen from -Y
        u0=params(bottom);u1=params(top)
        def face(tri,tex):
            if side:tri=tri[::-1];tex=tex[::-1]
            m.put(tri,[block(col,row,u,v) for u,v in tex])
        if bulge:
            p=(m.P[bottom[0]]+m.P[bottom[-1]]+m.P[top[0]]+m.P[top[-1]])/4
            p[1]=(1 if side else -1)*(.516+rand(.021))
            p[0]+=rand(.078);p[2]+=rand(.045)
            mid=m.pt(p)
            r=bottom+top[::-1]
            uv=[(u,vbot) for u in u0]+[(u,vtop) for u in u1[::-1]]
            for i in range(len(r)):face([r[i-1],r[i],mid],[uv[i-1],uv[i],(.5,(vbot+vtop)*.5)])
            return
        i=k=0
        while i<len(bottom)-1 or k<len(top)-1:
            a,b=bottom[i],top[k]
            if k==len(top)-1 or (i<len(bottom)-1 and u0[i+1]+u0[i]<u1[k+1]+u1[k]):
                face([a,bottom[i+1],b],[(u0[i],vbot),(u0[i+1],vbot),(u1[k],vtop)])
                i+=1
            else:
                face([a,top[k+1],b],[(u0[i],vbot),(u1[k+1],vtop),(u1[k],vtop)])
                k+=1
    for j,layer in enumerate(layers[:-1]):
        cuts=[-L]+joints[j]+[L]
        for side in [0,1]:
            idx=list(rng.permutation(5))+list(rng.permutation(5))
            if idx[4]==idx[5]:idx[5],idx[6]=idx[6],idx[5]
            for k,(a,b) in enumerate(zip(cuts,cuts[1:])):
                surface(along(j,side,a,b),along(j+1,side,a,b),side,idx[k],layer,bulge=j>0)
        for x in [-L,L]:
            edges=[[knots[k,x,s] for s in range(2)] for k in [j,j+1]]
            surface(*edges,x<0,(j+(x<0)+2)%5,layer)
    J=len(z)-1
    if key!='end':
        base=[[-L]+joints[-1]+[L]]*2
        foot=[[along(J,s,a,b) for a,b in zip(base[s],base[s][1:])] for s in [0,1]]
    else:
        foot=arch(m,L,knots,J,surface,along,rand)
        base=[[-L,-.01,L]]*2
    # Hand-shaped ridge. Low mortar troughs between the uneven, walkable capstones
    last=[]
    for s in range(2):
        sign=2*s-1
        cut=base[s];r=[];inner=[];marks=[]
        for i,(a,b) in enumerate(zip(cut,cut[1:])):
            za,zb=cap[i]
            if i==0:
                r.append(m.pt(a+rand(.02),sign*.296,za-.19+rand(.025)))
                inner.append(m.pt(a+.096,sign*.237,za-.074))
            for x,h in [(a+.161,za),(b-.135,zb)]:
                r.append(m.pt(x+rand(.045),sign*(.49+rand(.032)),h-.103+rand(.031)))
                inner.append(m.pt(x+rand(.025),sign*(.37+rand(.039)),h+rand(.019)))
            if i<len(cap)-1:
                valley=min(zb,cap[i+1][0])-.097+rand(.018)
                r.append(m.pt(b+rand(.033),sign*(.448+rand(.02)),valley-.092))
                inner.append(m.pt(b+rand(.024),sign*.335,valley))
            else:
                r.append(m.pt(b+rand(.023),sign*.296,zb-.182+rand(.026)))
                inner.append(m.pt(b-.098,sign*.219,zb-.086))
            idx=[1,2,4,0,3][(i+2*s+int(key=='low'))%5]
            surface(foot[s][i],r[-4:],s,idx,0,vtop=.168)
            # top chamfer: use the edge light of the block
            for k in range(len(r)-4,len(r)-1):
                t=(k%3)
                f=[r[k],r[k+1],inner[k+1],inner[k]]
                uu=[.026,.24,.79,.973]
                uv=[block(idx,0,u,v) for u,v in [(uu[t],.34),(uu[t+1],.34),(uu[t+1],.05),(uu[t],.05)]]
                m.quad(f[::-1] if s else f,uv[::-1] if s else uv)
        last.append((r,inner))
    for side,x in enumerate([-L,L]):
        a=0 if not side else -1
        q=[last[s][0][a] for s in range(2)]
        u=[last[s][1][a] for s in range(2)]
        surface([foot[s][a][a] for s in range(2)],q,1-side,(side+2)%5,0,vtop=.21)
        surface(q,u,1-side,2,0,vbot=.31,vtop=.046)
    for i in range(len(cap)):
        for t in range(3):
            a=i*3+t
            uu=[0,.202,.798,1] if key!="end" else [0,.179,.821,1]
            f=[last[side][1][k] for side,k in [(0,a),(0,a+1),(1,a+1),(1,a)]]
            uv=[block([2,4,1,3,0][i],0,u,v) for u,v in [(uu[t],.967),(uu[t+1],.967),(uu[t+1],.032),(uu[t],.032)]]
            m.quad(f,uv)
    return m
def arch(m,L,knots,J,surface,along,rand):
    # Springing and radiating stones of a bricked-up arch in the east end
    foot=[]
    edges=[]
    for s in [0,1]:
        b=1 if s else -1
        def p(x,z,y=.49):return m.pt(x+rand(.016),b*(y+rand(.01)),z+rand(.018))
        outer=[knots[J,-.498,s]]+[p(x,z,.525) for x,z in [(-.396,2.804),(-.102,3.405),(.342,3.842),(.93,4.119),(1.449,4.15)]]
        inner=[knots[J,.19,s]]+[p(x,z,.506) for x,z in [(.245,2.61),(.435,3.015),(.754,3.333),(1.127,3.552),(1.45,3.621)]]
        right=[knots[J,L,s]]+[p(L-.035,z,.31) for z in [2.654,3.104,3.609,4.114]]
        left=[knots[J,-L,s]]+[p(-L,z,.31) for z in [2.837,3.436,4.012]]
        edges.append((left,right))
        for i in range(5):
            surface([outer[i],inner[i]],[outer[i+1],inner[i+1]],s,[4,2,1,4,0][i],0)
        surface([outer[-1],inner[-1]],[right[-1],right[-2]],s,4,0)
        A=along(J,s,-L,-.498)
        for i in range(3):
            B=[left[i+1],p(-L+.175,[2.822,3.448,4.01][i]),outer[i+1]]
            if i==2:B.insert(2,p(-.01,4.013))
            surface(A,B,s,(i+s)%5,1,bulge=i!=2)
            A=B
        foot.append([A[:-1],[A[-2],A[-1],outer[4],outer[5],right[-1]]])
        A=along(J,s,.19,L)
        for i in range(2):
            B=[inner[i+1],p(L-.178,[2.64,3.118][i],.445),right[i+1]]
            surface(A,B,s,i+2,2,bulge=False)
            A=B
        # Spandrel inside the arch
        C=[inner[2],inner[3],inner[4],inner[5],right[3],right[2],A[1]]
        c=m.pt(1.188,b*.435,3.316)
        for k in range(len(C)):
            f=[C[k],C[k-1],c]
            if s:f.reverse()
            m.put(f,[block(4,2,(m.P[q][0]-.36)*.77+.04*int(q in right),(3.68-m.P[q][2])*1.433) for q in f])
    for side in range(2):
        A,B=[e[side] for e in edges]
        for i in range(1,len(A)):surface([A[i-1],B[i-1]],[A[i],B[i]],1-side,i%5,1)
    return foot
