"""Low-distance meshes, all closed. Port loops have a consistent orientation.
A face may be left open here to take a neighbouring branch of the same surface."""
from form import *
import form as F
def long(a,b,t='oak'):
    for i in range(len(a)):
        j=link(i,len(a))
        tag=t(i) if callable(t) else t
        if not tag:continue
        face([a[i],a[j],b[j],b[i]],tag,[(0,0),(0,1),(1,1),(1,0)])
def closed():
    # Propagate oriented edge winding over every branch; choose outward signed volume.
    adj={}
    for i,t in enumerate(F.tris):
        for a,b in cycle(t):adj.setdefault(tuple(sorted((a,b))),[]).append((i,a<b))
    assert all(len(z)==2 for z in adj.values()),[(k,v) for k,v in adj.items() if len(v)!=2]
    order={0:False};queue=[0]
    while queue:
        i=queue.pop()
        for a,b in cycle(F.tris[i]):
            for j,d in adj[tuple(sorted((a,b)))]:
                if j==i:continue
                rev=order[i]^(d==(a<b))
                if j in order:assert rev==order[j]
                else:order[j]=rev;queue.append(j)
    assert len(order)==len(F.tris)
    v=V(F.vertices)[F.tris]
    vol=sum((1-2*order[i])*np.linalg.det(x) for i,x in enumerate(v))
    for i,rev in order.items():
        if rev^(vol<0):F.tris[i]=F.tris[i][::-1];F.uvs[i]=F.uvs[i][::-1]
def boxcut(p,w,d):
    return ring(p,X,Y,(w,d),square())
def crates():
    # A stepped sill with different heights, fitted lid and a sloping front of tied freight
    floor=[V(-1.27,-.149,0),V(.128,-.163,0),V(1.274,-.163,0),V(1.276,.785,0),V(1.276,.785,0),V(-1.274,.818,0)]
    c=[v+Z*(.928 if i in (0,5) else .827 if i==1 else .754) for i,v in enumerate(floor)]
    c[1]=V(.107,-.158,.886);c[4]=V(.091,.78,.891)
    for i,(p,q) in enumerate(cycle(floor)):
        j=link(i,6)
        if i==0:continue
        face([p,q,c[j],c[i]],'crate' if i==1 else 'panel')
    face([floor[i] for i in (0,1,4,5)],'shade')
    face([floor[i] for i in (1,2,3,4)],'shade')
    face([c[i] for i in (1,2,3,4)],'panel')
    lid=[V(-1.106,.096,1.493),V(-.326,-.02,1.51),V(-.651,.695,1.497)]
    bridge([c[i] for i in (0,1,4,5)],lid+[lid[2]],lambda i:'crate' if not i else 'panel')
    cap(lid,'panel')
    a=V(-1.12,-.713,.035);b=V(.14,-.782,.012)
    q=V(-.683,-.485,1.016)
    face([floor[1],b,a,floor[0]],'shade')
    face([floor[0],a,q,c[0]],'sack')
    face([a,b,q],'sack',[(0,1),(1,1),(.46,0)])
    face([b,floor[1],c[1],q],'sack')
    face([q,c[1],c[0]],'sack')
def scale():
    # Branch the stone pedestal into the two legs, then reunite below the pivot.
    curb=boxcut((0,0,.493),2.195,1.13)
    a=V(-1.53,0,-.3);b=V(1.53,0,-.3)
    face([a,b,curb[1],curb[0]],'stone')
    face([b,a,curb[3],curb[2]],'stone')
    face([a,curb[0],curb[3]],'stone',[(.42,1),(0,0),(.52,0)])
    face([b,curb[2],curb[1]],'stone',[(.74,1),(.37,0),(.91,0)])
    g=V(0,0,2.75)
    wings=[]
    for sign in (-1,1):
        l,r=(0,3) if sign<0 else (1,2)
        a,b=curb[l],curb[r];m=V(.451*sign,0,.493)
        start=[a,b,m]
        u=V(.34*sign,-.279,3.838+.036*sign)
        v=V(.34*sign,.279,3.838+.036*sign)
        long(start,[u,v,g],lambda i:['shade','leg','leg'][i])
        z=4.09+sign*.202
        p=V(2.347*sign,0,z+.224)
        q=V(1.955*sign,-.091,z-.238)
        r=V(1.955*sign,.091,z-.238)
        s=V(1.837*sign,0,z-.22)
        face([q,r,p],'shade')
        face([v,u,q,s],'shade')
        face([v,s,r],'shade')
        # narrowly tapered suspension merging into an angular dished rim
        c=V(sign*1.9,0,z-2.6)
        A=c+V(-.85,-.294,.279); B=c+V(.85,.294,.279)
        C=c+V(.53,-.816,-.034);D=c+V(-.53,.814,-.017)
        M=c+V(sign*.056,-.127,.282); N=c+V(sign*.056,.127,.282)
        O=c+V(-sign*.049,0,.292)
        long([q,r,s],[M,N,O],'rope')
        # slit in top face for suspension
        P,Q=(B,A) if sign==1 else (A,B)
        face([C,P,M],'iron');face([P,M,N],'iron');face([P,N,D],'iron')
        face([D,N,O,Q],'iron');face([Q,O,M,C],'iron')
        face([C,P,D],'shade');face([C,D,Q],'shade')
        wings.append((a,b,m,u,v,p,q,r,s))
    L,R=wings
    for i,j in [(0,1)]:
        a,b,m=L[:3];c,d,n=R[:3]
        face([a,m,n,c],'top');face([b,d,n,m],'top')
    for k,t in [(3,6),(4,7)]:
        a,b=L[k],R[k]
        face([a,b,g],'shade')
        for wing,capend in [(L,0),(R,1)]:
            face([wing[t],wing[k],wing[5]],'girder',[(.087+.826*capend,1),(.426+.148*capend,1),(capend,0)])
        face([L[5],R[5],b,a],'girder',[(0,0),(1,0),(.574,1),(.426,1)])
def terrace(lower,inner,t='deck'):
    # a quadrangle with triangular hole
    a,b,c,d=lower;i,j,k=inner
    for p in ([a,b,j,i],[b,c,j],[c,k,j],[c,d,k],[d,i,k],[d,a,i]):
        face(p,t,[(.5+x*.411,.5-y*.411) for x,y,z in p])
def cone(edge,end,tex):
    for p,q in cycle(edge):
        face([p,q,end],tex,[(0,1),(0,0),(1,.48)])
def hoist():
    roof=boxcut((0,0,0),2.4,2.4)
    a,b,c,d=roof
    u,v=V(-.738,-1.178,-.398),V(.738,-1.178,-.398)
    face([u,v,b,a],'oak')
    base=[V(-.218,.018,0),V(.228,.018,0),V(0,.533,0)]
    terrace(roof,base)
    head=[V(-.337,-.094,3.007),V(.069,-.094,3.007),V(-.144,.311,3.40)]
    long(base,head,lambda i:['oak','shade','oak'][i])
    end=[V(-.285,-1.674,3.031),V(.021,-1.674,3.031),V(-.132,-1.99,3.39)]
    long(head,end,lambda i:['tar','oak','oak'][i])
    l,r,k=end
    L=V(-.475,-1.871,2.423);R=V(.194,-1.748,2.414)
    face([l,r,R,L],'block',[(.12,.28),(.12,.72),(.50,1),(.50,0)])
    face([l,k,L],'shade');face([r,k,R],'shade')
    tip=V(-.119,-1.929,1.37)
    face([k,L,tip],'block',[(0,.56),(.5,0),(1,.48)])
    face([L,R,tip],'block',[(.50,0),(.50,1),(1,.44)])
    face([R,k,tip],'block',[(.5,1),(0,.5),(1,.56)])
    i,j,k=top=[V(-.086,-.102,-.311),V(.092,-.102,-.311),V(0,.098,-.297)]
    face([c,d,k],'tar')
    for s,A,B,I,T in [(-1,u,d,i,a),(1,v,c,j,b)]:
        p=V(s*1.119,-.695,-.351)
        face([T,B,p],'shade');face([B,k,I],'tar');face([I,A,p,B],'tar')
        cone([T,p,A],V(s*.9,1.185,-2.109),'shade')
    face([u,v,j,i],'tar')
    i,j,k=bottom=[V(-.133,-.126,-3.182),V(.109,-.121,-3.182),V(0,.173,-3.19)]
    long(top,bottom,'rope')
    a=V(-.775,-.266,-3.245);b=V(.764,.26,-3.245);c=V(-.379,.732,-3.50);d=V(.31,-.781,-3.478)
    face([a,i,d],'iron');face([d,i,j,b],'iron');face([b,j,k],'iron')
    face([c,b,k],'iron');face([a,c,k,i],'iron');face([d,b,c,a],'tar')
def small():
    a,b,c,g=boxcut((0,0,-.3),1.114,.975)
    d,e,f=[V(-.486,-.418,1),V(.493,-.421,1),V(0,.396,1)]
    cap([a,b,c,g],'tar')
    for p,q in [([a,b,e,d],0),([b,c,f,e],1),([c,g,f],2),([g,a,d,f],3)]:
        basis=[X,Y,-X,-Y][q]
        face(p,'stone',[(.5+.68*v.dot(basis),1-(v[2]+.3)/1.3) for v in p])
    base=[V(-.091,-.079,1),V(.091,-.079,1),f]
    face([d,e,base[1],base[0]],'top')
    face([d,base[0],f],'top');face([base[1],e,f],'top')
    i,j,k=[V(-.054,-.043,1.394),V(.054,-.043,1.418),V(0,.067,1.65)]
    long(base,[i,j,k],'iron')
    p=V(-.427,-.021,1.48);q=V(.427,-.021,1.51)
    face([i,k,p],'iron');face([j,k,q],'iron')
    face([k,p,q],'band');face([p,i,j],'iron');face([p,j,q],'iron')
def gallery():
    ends=[]
    for s in [-1,1]:
        h=V(2*s,0,3.30)
        i=V(2*s,-1.6,2.821)
        j=V(1.42*s,-1.449,2.562)
        k=V(1.629*s,-1.071,2.689)
        if s>0:j=V(1.406,-.093,2.986);k=V(1.646,-.403,2.94)
        face([h,i,k],'shade')
        b=V(s*2,0,-.078)
        a=V(s*2,-1.531,-.351)
        c=V(s*1.846,-1.48,.941)
        d=V(s*1.398,-1.48,.941)
        e=V(s*1.608,-1.278,.897)
        f=V(s*1.347,-1.113,-.072)
        g=V(s*1.524,-.008,-2)
        cone([a,b,f],g,'shade')
        if s<0:
            face([a,c,d],'gallery',[(.04,1),(.048,0),(.15,0)])
            face([a,b,c],'shade');face([b,e,c],'shade')
            long([c,d,e],[i,j,k],lambda l:['oak','shade','shade'][l])
        else:
            d=V(1.795,-1.492,.912)
            c=V(1.793,-.346,.22);e=V(1.386,-.086,.14)
            face([a,b,c,d],'shade')
            face([c,d,e],'shade')
            long([b,e,c],[h,j,k],lambda l:['oak','shade','shade'][l])
        ends.append((a,b,d,e,f,h,i,j,k))
    (a,b,d,e,f,h,i,j,k),(A,B,D,E,F,H,I,J,K)=ends
    face([a,A,D,d],'gallery',[(0,1),(1,1),(.85,0),(.15,0)])
    face([d,D,E,e],'oak')
    face([e,E,B,b],'gallery',rectangle(0,1,1,0))
    face([f,F,B,b],'tar');face([f,F,A,a],'tar')
    face([h,H,I,i],'roof',rectangle(0,1,1,0))
    face([i,I,K,j],'shade',rectangle(0,1,1,0))
    face([j,K,J,k],'shade')
    face([k,J,H,h],'shade')
builders=[gallery,hoist,scale,small,crates]
def fit(builder):
    source=V(F.vertices)
    delta=V(json.load(open('cages.json'))[builder.__name__])
    if builder==gallery:delta[abs(source[:,0])==2]=0
    F.vertices[:]=[tuple(v) for v in source+delta]
