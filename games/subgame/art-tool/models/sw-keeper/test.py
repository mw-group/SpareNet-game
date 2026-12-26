from sculpt import *
from mathutils.bvhtree import BVHTree
from collections import Counter
import bmesh,bpy
def check(objects):
    for ob in objects:
        bm=bmesh.new();bm.from_mesh(ob.data)
        bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
        tree=BVHTree.FromBMesh(bm)
        tight=[];shells=[]
        visited=set()
        for a in bm.verts:
            if a not in visited:
                shell=[a];visited.add(a)
                for i in shell:
                    for e in i.link_edges:
                        j=e.other_vert(i)
                        if j not in visited:shell.append(j);visited.add(j)
                shells.append(len(shell))
            for co,n,i,d in tree.find_nearest_range(a.co,.006):
                f=bm.faces[i]
                if a in f.verts or n.dot(a.normal)<.65:continue
                if any(e.other_vert(a) in f.verts for e in a.link_edges):continue
                tight.append((a.index,i,int(d*1000),tuple(round(q,3) for q in a.co)))
        print(ob.name,'rest near',len(tight),tight[:12],'shells',shells,'open edges',sum(not e.is_manifold for e in bm.edges))
        def disjoint(i,j):return i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts)
        hits=[(i,j) for i,j in tree.overlap(tree) if disjoint(i,j)]
        print('mesh crosses',len(hits),hits[:15])
        uv=bm.loops.layers.uv.active
        ps=[(*l[uv].uv,0) for f in bm.faces for l in f.loops]
        tr=BVHTree.FromPolygons(ps,[(3*i,3*i+1,3*i+2) for i in range(len(bm.faces))],all_triangles=True)
        hits=[(i,j) for i,j in tr.overlap(tr) if disjoint(i,j)]
        print('uv overlap',len(hits),hits[:5])
def geometry(ob):
    me=ob.data
    P=np.array([p.co[:] for p in me.vertices])*[-1,-1,1]
    W=np.zeros((len(P),len(names)))
    for p in me.vertices:
        for g in p.groups:W[p.index,g.group]=g.weight
    F=np.array([p.vertices[:] for p in me.polygons])
    UV=np.array([u.uv[:] for u in me.uv_layers[0].data]).reshape(-1,3,2)
    return P,W,F,UV
def deform(P,W,f):
    mat=W@f.palette(names).reshape(len(names),12)
    return np.einsum("ijk,ik->ij",mat.reshape(-1,3,4),np.c_[P,np.ones(len(P))])
def inspect(objects,anims,verbose=False):
    (P,W,F,_),(P2,W2,F2,_)=map(geometry,objects)
    labels=objects[0]['labels'].split()
    for name,poses in anims.items():
        cross=Counter();prop=Counter();err=Counter()
        records={}
        for t,f in enumerate(poses):
            if f is None:A=P;B=P2
            else:
                A=deform(P,W,f);B=deform(P2,W2,f)
                err|=Counter(f.errors)
            ta=BVHTree.FromPolygons(A.tolist(),F.tolist(),all_triangles=True)
            tb=BVHTree.FromPolygons(B.tolist(),F2.tolist(),all_triangles=True)
            for i,j in ta.overlap(ta):
                if i>=j or set(F[i])&set(F[j]):continue
                key=tuple(sorted((labels[i],labels[j])))
                cross[key]+=1
                if key not in records:records[key]=(t,i,j,F[i],F[j])
            for i,j in ta.overlap(tb):
                prop[labels[i]]+=1
                if labels[i] not in records:records[labels[i]]=(t,i,j,F[i],F2[j])
        print(name,'cross',cross,'prop',prop,'err',err)
        if verbose:print(records)
def contact(obs,anims):
    P,W,F,_=geometry(obs[0])
    labels=obs[0]['labels'].split()
    tags={n:np.unique(F[np.array(labels)==n]) for n in set(labels)}
    for n,tt in [('stay',[0,38,42,50,68,74,82,128]),('flinch',[6,19,21,22,23,24,25,26,27,28])]:
        for t in tt:
            f=anims[n][t];A=deform(P,W,f)
            box=(A-f.box[0])@f.box[1]
            dist=np.linalg.norm(np.maximum(abs(box)*scale-[.11,.074,.072],0),axis=1)
            def mm(a):return np.round(a*1000,1).tolist()
            print(n,t,'parcel',[(a,mm(dist[tags[a]].min())) for a in ['gloveL','thumbL','gloveR','thumbR','rag']])
            if n=='flinch':
                skin=BVHTree.FromPolygons(A.tolist(),[list(tr) for tr,label in zip(F,labels) if label=='breast'],all_triangles=True)
                close=sorted((skin.find_nearest(A[b])[3],b) for a in ('gloveR','rag','thumbR') for b in tags[a])
                print('coat',mm(close[0][0]),mm(f.rot('chest').T@(A[close[0][1]]-f.pos('chest'))+rest['chest'][0]))
