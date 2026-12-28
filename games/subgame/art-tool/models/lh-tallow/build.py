import bmesh
from glbio import *
clip=lambda q: min(1.,max(0.,q))
def mix(a,b,t):return a+(b-a)*t
def grad(x,*pairs):
    if x<=pairs[0][0]:return {pairs[0][1]:1}
    for (l,a),(h,b) in zip(pairs,pairs[1:]):
        if x<=h:
            t=(x-l)/(h-l)
            return {a:1-t,b:t}
    return {pairs[-1][1]:1}
def blend(a,b,t):
    if type(b)==str:b={b:1.}
    return {k:a.get(k,0)*(1-t)+b.get(k,0)*t for k in set(a)|set(b)}
P=[];W=[];F=[];T=[];G=[];rects={}
def v(x,d,z,w):
    P.append((float(x),float(d),float(z)))
    if type(w)==str:w={w:1.}
    w=dict(sorted(((k,f) for k,f in w.items() if f>1e-5),key=lambda r:-r[1])[:4])
    W.append({k:f/sum(w.values()) for k,f in w.items()})
    return len(P)-1
def patch(name,x,y,r,b):
    global reg
    rects[name]=(x,y,r,b)
    reg=name
def poly(inds,coords,glow=False):
    if len(inds)==4:
        a,b,c,d=inds
        if math.dist(P[a],P[c])>math.dist(P[b],P[d]):
            inds=inds[1:]+inds[:1];coords=coords[1:]+coords[:1]
    for k in range(2,len(inds)):
        ids=[inds[0],inds[k-1],inds[k]]
        if None in ids:raise Exception(reg,inds)
        F.append(ids)
        T.append((reg,np.array([coords[0],coords[k-1],coords[k]],float)))
        G.append(glow)
def strip(a,b,y,h,skip=(),us=None,vs=None):
    # u coordinates sample circumference, y coordinates follow load-bearing loops
    na=len(a);nb=len(b)
    u=us if us is not None else np.linspace(0,1,na+1)
    t=vs if vs is not None else np.linspace(0,1,nb+1)
    i=k=0
    while i<na or k<nb:
        p=(i+1)/na if i<na else 2
        q=(k+1)/nb if k<nb else 2
        ids=[a[i%na]];uv=[(u[i],y)]
        old=i
        if p<=q+1e-6:
            i+=1;ids.append(a[i%na]);uv.append((u[i],y))
        if q<=p+1e-6:
            ids.append(b[(k+1)%nb]);uv.append((t[k+1],h))
        ids.append(b[k%nb]);uv.append((t[k],h))
        if q<=p+1e-6:k+=1
        if old not in skip:poly(ids,uv)
def cap(row,end,y,h):
    for i in range(len(row)):
        poly([row[i],row[(i+1)%len(row)],end],[(i/len(row),y),((i+1)/len(row),y),((i+.5)/len(row),h)])
def ring(n,fn):return [fn(i*2*pi/n-pi) for i in range(n)]
def per(x,tab):return float(np.interp(x,*zip(*tab)))
def num():print(reg,len(P),len(F))
# Head in cross sections. Depth is measured forward from the spine.
exec(open('head.py').read())
num()
exec(open('body.py').read())
num()
exec(open('arms.py').read())
num()
exec(open('legs.py').read())
num()
# Build the welded mesh before splitting off the inlaid light of the eyes.
xyz=np.array(P)*[.001,-.001,.001]
me=bpy.data.meshes.new('Tailored')
me.from_pydata(xyz,[],F)
bm=bmesh.new()
bm.from_mesh(me)
print('nonmanifold',[(e.index,[v.index for v in e.verts]) for e in bm.edges if not e.is_manifold][:40])
print('short',[(e.index,round(e.calc_length()*1000,2),[v.index for v in e.verts]) for e in bm.edges if e.calc_length()<.00799][:50])
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
bm.normal_update()
print('volume',bm.calc_volume(signed=True))
bm.to_mesh(me)
bm.free();me.update()
from mathutils.bvhtree import BVHTree
tree=BVHTree.FromPolygons(xyz,F,all_triangles=True)
coll=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(F[a])&set(F[b])]
print('intersections',len(coll),[(T[a][0],F[a],F[b]) for a,b in coll[:20]])
N=np.array([tuple(j.normal) for j in me.vertices])*[1,-1,1]
for i,f in enumerate(me.polygons):
    order=[F[i].index(j) for j in f.vertices]
    F[i]=list(f.vertices)
    T[i]=(T[i][0],T[i][1][order])
exec(open('bake.py').read())
models=[]
for glow,name,material in [(False,'body','wax'),(True,'glow','eyes_shine')]:
    ob=s.objects[name]
    ids=[k for k,g in enumerate(G) if g==glow]
    use=sorted({p for k in ids for p in F[k]})
    idx={p:k for k,p in enumerate(use)}
    new=bpy.data.meshes.new(name+'_skin')
    new.from_pydata(xyz[use],[],[[idx[p] for p in F[k]] for k in ids])
    ob.data=new
    mat=bpy.data.materials[material]
    new.materials.append(mat)
    mat.use_nodes=True
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=img
    mat.node_tree.nodes.active=tex
    mat.node_tree.links.new(tex.outputs[0],mat.node_tree.nodes.get('Principled BSDF').inputs[0])
    uv=new.uv_layers.new(name='Atlas')
    for i,k in enumerate(ids):
        key,coords=T[k]
        x,y,r,b=rects[key]
        for l,(u,t) in enumerate(coords):
            uv.data[i*3+l].uv=((x+u*(r-x))/1024,1-(y+t*(b-y))/1024)
        new.polygons[i].use_smooth=True
    new.update()
    if not len(ob.vertex_groups):
        for bone in rig.data.bones: ob.vertex_groups.new(name=bone.name)
    for j in use:
        for bn,f in W[j].items():ob.vertex_groups[bn].add([idx[j]],f,'REPLACE')
    models.append(ob)
    print(name,len(ids),len(use),ob.modifiers.keys())
if 'final' not in opts:
    views('turn.png',models,[0,-90,180,90,36],2550,745,2.09)
    views('head.png',models,[0,-38,90,145],1920,650,.65,mid=1.606)
if os.path.exists('export.py'):exec(open('export.py').read())
