"""Contour networks, in millimetres. Join open boundaries with aligned courses.
All UV coordinates in the layout are pixel edges, measured from the top left."""
import numpy as np, bpy,bmesh
from math import *
verts=[];weights=[];faces=[];charts={};labels=[];attr=[];rects={}

def smooth(x,a,b):
    t=min(1,max(0,(x-a)/(b-a)))
    return t*t*(3-2*t)
def mixw(a,b,f):
    return {a:1-f,b:f}
def vtx(p,w='head'):
    verts.append(np.array(p,dtype=float))
    weights.append({w:1} if type(w)==str else w)
    return len(verts)-1

def chart(name,box):
    rects[name]=box
    charts[name]=len(charts)

def emit(name,ids,coords):
    assert len(set(ids))==3
    faces.append(ids);labels.append(charts[name]);attr.append(coords)
def band(name,A,B,y0,y1,au=None,bu=None,extra=None,omit=None):
    # A and B are chains including their last vertex
    if au is None:au=np.linspace(0,1,len(A))
    if bu is None:bu=np.linspace(0,1,len(B))
    def c(k,u,y):return (u,y,*extra(k,u,y)) if extra else (u,y)
    i=j=0
    while i<len(A)-1 or j<len(B)-1:
        pickA=j==len(B)-1 or (i<len(A)-1 and au[i+1]<bu[j+1]-1e-6)
        if i<len(A)-1 and j<len(B)-1 and abs(au[i+1]-bu[j+1])<1e-6 and abs(au[i]-bu[j])<1e-6:
            pickA=np.linalg.norm(verts[A[i+1]]-verts[B[j]]) < np.linalg.norm(verts[A[i]]-verts[B[j+1]])
        D,E,U,Y=(A,i,au,y0) if pickA else (B,j,bu,y1)
        if omit is None or not omit(E):
            ids=[A[i],B[j],D[E+1]]
            cs=[c(ids[0],au[i],y0),c(ids[1],bu[j],y1),c(ids[2],U[E+1],Y)]
            if not pickA:ids.reverse();cs.reverse()
            emit(name,ids,cs)
        if pickA:i+=1
        else:j+=1
def close(a):return a+[a[0]]
def strip(name,rows,ys=None,skip=None,extra=None):
    if ys is None:ys=list(range(len(rows)))
    for k in range(len(rows)-1):
        band(name,close(rows[k]),close(rows[k+1]),ys[k],ys[k+1],extra=extra,omit=(lambda i:skip(k,i)) if skip else None)
def cap(name,row,tip,y0,y1,extra=None):
    for i,k in enumerate(row):
        ids=[k,tip,row[(i+1)%len(row)]]
        cs=[]
        for v,u,y in zip(ids, [i/len(row),.5,(i+1)/len(row)],[y0,y1,y0]):
            cs.append((u,y,*extra(v,u,y)) if extra else (u,y))
        emit(name,ids,cs)
def build(arm):
    ids=sorted(set(k for f in faces for k in f))
    lookup={j:i for i,j in enumerate(ids)}
    m=bpy.data.meshes.new("body")
    m.from_pydata([verts[k]/1000 for k in ids],[],[[lookup[k] for k in f] for f in faces])
    m.update()
    o=bpy.data.objects.new("body",m);bpy.context.collection.objects.link(o)
    for b in arm.data.bones:o.vertex_groups.new(name=b.name)
    for i,k in enumerate(ids):
        for group,w in weights[k].items():
            if w>.0001:o.vertex_groups[group].add([i],w,'REPLACE')
    m.attributes.new("cloth","INT","FACE").data.foreach_set('value',np.array(labels,'i'))
    uv=m.uv_layers.new()
    coords=np.zeros((len(faces),3,12),dtype='f')
    tex=np.empty((len(faces),3,2),'f')
    counts={}
    for i,key in enumerate(charts):
        ix=np.where(np.array(labels)==i)[0]
        counts[key]=len(ix)
        if not len(ix):continue
        values=np.array([attr[t] for t in ix])
        coords[ix,:,:values.shape[-1]]=values
        x,y,w,h=rects[key]
        C=values[:,:,:2];base=C.min((0,1));size=C.max((0,1))-base
        tex[ix]=(C-base)/size*[w,h]+[x,y]
    print(len(ids),'verts',len(faces),'TRIS',counts)
    uv.data.foreach_set('uv',np.array((tex-[0,1024])/[1024,-1024],'f').ravel())
    # Orient all faces through the joined boundaries, preserving corner paint coordinates
    bm=bmesh.new();bm.from_mesh(m)
    print('nonmanifold edges',sum(not e.is_manifold for e in bm.edges))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    bm.to_mesh(m);bm.free()
    m.update()
    for p in m.polygons:
        p.use_smooth=True
        orig=[lookup[t] for t in faces[p.index]]
        coords[p.index]=coords[p.index,[orig.index(k) for k in p.vertices]]
    import rig
    rig.bind(o,arm)
    return o,coords

def even_edges():
    edges=sorted({tuple(sorted((a,b))) for f in faces for a,b in zip(f,f[1:]+f[:1])})
    for i in range(3):
        for a,b in edges:
            delta=verts[a]-verts[b];d=np.dot(delta,delta)
            if d<10.1**2:
                adjust=delta*((10.15/sqrt(d)-1)*.5)
                verts[a]+=adjust;verts[b]-=adjust

def finish():
    # Blend the thoracic curve into the head, keeping the beard's weight over the chest.
    parts={name:set() for name in charts}
    for key,f in zip(labels,faces):parts[list(charts)[key]].update(f)
    cranium=set.union(*(parts[k] for k in ['face','locks','earL','earR']))
    neck=parts['nape']-cranium
    for i,(x,y,z) in enumerate(verts):
        if i in cranium:
            verts[i][1]-=51
            verts[i][2]-=max(0,-y-70)*.086
        elif i in neck:
            verts[i][1]-=39
            verts[i][2]-=max(0,-y-70)*.086
        elif i in parts['whiskers']:
            pull=smooth(z,942,1330)
            verts[i][1]+=27-78*pull
            verts[i][2]-=max(0,-y-70)*.086*pull
        elif i in parts['smock']:
            verts[i][1]-=39*smooth(z,982,1260)*smooth(abs(x),175,86)
    # Relax selected silhouettes while holding the seams, eyes, toes and cord
    for k,(x,y,z) in enumerate(verts):
        if k in cranium and 1650<z<1688:
            verts[k][0]*=1.058
            verts[k][2]+=1.8
        if k in cranium and 1600<z<1650:
            verts[k][2]+=6*smooth(z,1600,1628)
        if k in parts['whiskers'] and 1270<z<1320 and y>-200:
            verts[k][1]-=6*smooth(abs(x),83,123)
        if k in parts['nape'] and y>-83:
            verts[k][1]-=14*smooth(1328-z,0,43)
            verts[k][2]+=8*smooth(y,-83,10)
    neighbors=[set() for v in verts]
    for face in faces:
        for k in face:neighbors[k].update(face)
    for i in range(2):
        old=np.array(verts)
        for k,(x,y,z) in enumerate(old):
            f=0
            if k in cranium:
                if k in parts['face']:f=.19 if z>1595 else .055
                if k in parts['locks']:f=.31
                if k in parts['earL']|parts['earR']:f=.22
            if k in parts['smock']:f=.12 if z>1027 else .065
            if k in parts['sleeveL'] or k in parts['sleeveR']:f=.23 if z>987 else .10
            if k in parts['legsL'] or k in parts['legsR']:f=.1 if z>280 else .06
            if k in parts['clogsL'] or k in parts['clogsR']:f=.13 if z>32 else 0
            if k in parts['palmL'] or k in parts['palmR']:f=.10
            if k in parts['thumbL'] or k in parts['thumbR']:f=.33 if k in parts['palmL'] or k in parts['palmR'] else .082
            if k in parts['nape']:f=.165
            if f and z<1688:
                q=list(neighbors[k]-{k})
                diff=old[q]-old[k]
                verts[k]+=f*np.average(diff,axis=0,weights=1/(10+np.linalg.norm(diff,axis=1)))

def diffuse():
    # Blend influences over short edges where the arm changes direction
    pairs=np.array(sorted({tuple(sorted((a,b))) for f in faces for a,b in zip(f,f[1:]+f[:1])}))
    a,b=pairs.T
    groups=sorted(set(g for w in weights for g in w))
    p=np.array(verts)
    m=np.array([[w.get(g,0.) for g in groups] for w in weights],float)
    x,y,z=p.T
    h=abs(x)
    norm=np.linalg.norm(p[b]-p[a],axis=1)
    d=1/(norm+8)**1.62
    sums=np.bincount(a,d,minlength=len(p))+np.bincount(b,d,minlength=len(p))
    amount=np.zeros(len(p))
    for j,(f,i) in enumerate(zip(faces,labels)):
        n=list(charts)[i]
        if n=='smock' or n.startswith('sleeve'):
            for v in f:
                sx=smooth(h[v],62,128)*smooth(z[v],910,974)*smooth(z[v],1240,1170)
                elbow=smooth(h[v],238,287)*smooth(h[v],402,337)*smooth(z[v],806,875)
                amount[v]=max(sx*.55,elbow*.30)
    for _ in range(5):
        delta=np.zeros_like(m)
        diff=(m[b]-m[a])*d[:,None]
        np.add.at(delta,a,diff)
        np.add.at(delta,b,-diff)
        m+=delta*(amount/(sums+1e-10))[:,None]
    for k,arr in enumerate(m):
        if amount[k]>0:weights[k]={g:w for g,w in zip(groups,arr) if w>.003}
