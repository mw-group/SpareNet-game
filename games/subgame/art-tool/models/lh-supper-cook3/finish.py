from collections import Counter,defaultdict
from mathutils.bvhtree import BVHTree
used=sorted(set(i for f in F for i in f));remap={k:i for i,k in enumerate(used)}
F=[tuple(remap[i] for i in f) for f in F]
V=[V[i] for i in used];W=[W[i] for i in used]
# A few local fairing passes to round the webs of the hands, armholes, jaw and hem.
adj=defaultdict(set);tags=defaultdict(set)
for f,n in zip(F,parts):
    for j,i in enumerate(f):
        adj[i].update((f[j-1],f[(j+1)%len(f)]));tags[i].add(n)
for iteration in range(3):
    raw=[q.copy() for q in V]
    for i,p in enumerate(V):
        tag=tags[i];x,y,z=p
        k=0
        if 'vest' in tag:k=.28
        if any(n.startswith('arm') for n in tag):
            k=.28 if z>325 else .1
            if z<244:k=.34
        if 'binding' in tag and len(tag)>1 and 'carapace' not in tag:k=.1
        if 'tail' in tag:k=.08
        if 'scarf' in tag:k=.11
        if 'knot' in tag:k=.26
        if 'tie' in tag:k=.19
        if 'curl' in tag:k=.17
        if 'brow' in tag and 'cap' not in tag:k=.10
        if 'chin' in tag:k=.14
        if k:V[i]=p.lerp(sum((raw[q] for q in adj[i]),Vector())/len(adj[i]),k)
# Relax the grasp, opening the silhouette towards the camera.
for i,p in enumerate(V):
    if any(t.startswith(('digit','thumb','arm')) for t in tags[i]):
        side=-1 if p.x<0 else 1
        angle=.45*step(288,174,p.z)
        dx,dy=side*p.x-310,p.y+52
        p.x=side*(310+dx*cos(angle)+dy*sin(angle))
        p.y=-52-dx*sin(angle)+dy*cos(angle)
        # add a slight forward sweep on the inside of the lifting arm
        p.y-=16*step(400,335,p.z)*step(152,262,p.z)*step(175,240,abs(p.x))
        p.x-=side*5*step(397,323,p.z)*step(182,258,p.z)*step(192,253,abs(p.x))
# Redistribute the close-spaced support loops so that even the small
# features have enough space for their bevels.
short=[(i,j) for i in adj for j in adj[i] if i<j and (V[i]-V[j]).length<16]
for _ in range(20):
    for i,j in short:
        d=V[j]-V[i]
        if d.length<8.15:
            correction=d.normalized()*(8.15-d.length)*.5
            V[i]-=correction;V[j]+=correction
# tune pom height at the very top
H=1125.9765625
zh=max(p.z for p in V)
for p in V:p.z+=(H-zh)*step(997,zh,p.z)
print('height',zh,max(p.z for p in V),len(V),'expected',2*len(V)-4)
def check(verts,desc):
    b=BVHTree.FromPolygons(verts,F)
    hits=sorted((i,j) for i,j in b.overlap(b) if i<j and set(F[i]).isdisjoint(F[j]))
    print(desc,len(hits),Counter((parts[i],parts[j]) for i,j in hits))
    with open('tmp/'+desc+'.txt','w') as f:
        for i,j in hits:
            f.write(' / '.join('%s %d '%(parts[k],k)+' '.join('(%d,%d,%d)'%tuple(verts[vi]) for vi in F[k]) for k in (i,j))+'\n')
check(V,'rest')
mesh=bpy.data.meshes.new('turtle')
mesh.from_pydata([p*.001 for p in V],[],F)
bm=bmesh.new();bm.from_mesh(mesh)
print('open edges',len([e for e in bm.edges if not e.is_manifold]))
for e in bm.edges:
    if not e.is_manifold:print([tuple(round(z*1000) for z in vv.co) for vv in e.verts],len(e.link_faces))
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
bm.to_mesh(mesh);bm.free()
mesh.update()
# Fair thin triangular corners left by the diagonal splits of quads.
# Spread their vertices in the local triangle plane, preserving the sole.
for repeat in range(26):
    mesh.calc_loop_triangles()
    T=np.array([f.vertices[:] for f in mesh.loop_triangles])
    Y=np.array(V)
    for k in range(3):
        a,b,c=np.roll(T,k,axis=1).T
        e=Y[c]-Y[b]
        u=np.clip(((Y[a]-Y[b])*e).sum(1)/(e*e).sum(1),0,1)
        d=Y[a]-Y[b]-e*u[:,None]
        L=np.linalg.norm(d,axis=1)
        for j in np.where(L<7.15)[0]:
            r=Vector(d[j])*(.39*(7.15-L[j])/L[j])
            for ind,coef in [(a[j],1),(b[j],u[j]-1),(c[j],-u[j])]:
                move=r*float(coef)
                if Y[ind,2]<.1:move.z=0
                V[ind]+=move
    for i,j in short:
        d=V[j]-V[i]
        if d.length<8.13:
            correction=d.normalized()*(8.13-d.length)*.49
            V[i]-=correction;V[j]+=correction
    mesh.vertices.foreach_set('co',(np.array(V)*.001).astype('f').ravel())
    mesh.update()
print('minimum triangle width',min(L))
ob.data=mesh
for p in mesh.polygons:p.use_smooth=True

for b in arm.data.bones:
    if not ob.vertex_groups.get(b.name):ob.vertex_groups.new(name=b.name)
for i,w in enumerate(W):
    assert abs(sum(w.values())-1)<1.e-4
    for key,a in w.items():ob.vertex_groups[key].add([i],a,'REPLACE')
mat=bpy.data.materials['wax'];mesh.materials.append(mat)
bpy.context.view_layer.update()
exec(open('moves.py').read())
if mode=='audit':exec(open('audit.py').read())
if mode not in ('clay','test','audit'):
    exec(open('paint.py').read())
exec(open('views.py').read())
if mode=='build':
    exec(open('export.py').read())
    exec(open('gallery.py').read())
