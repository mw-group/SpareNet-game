"""Night porter. Build in Blender 5.1 with node blender.mjs make.py"""
import os, sys, math, bpy, bmesh
from math import sin,cos,pi,sqrt,atan2
from mathutils import Vector, Matrix
import numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
for directory in ("out","tmp"): (root/directory).mkdir(exist_ok=True)
def include(path):
    exec(compile(Path(path).read_text(),path,'exec'),globals())
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.view_settings.view_transform='Standard'
scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.quality=98
TAU=2*pi
A=np.array
def norm(v): return A(v)/np.linalg.norm(v)
def polar(i,n): return TAU*i/n-pi/2
include('pigment.py')
models={}
class Model:
    def __init__(self,name,limit):
        self.name='np-'+name
        self.limit=limit
        models[self.name]=self
        self.v=[];self.faces=[];self.part=0;self.count=0
    def pt(self,v):
        self.v.append(A(v,dtype=float))
        return len(self.v)-1
    def ring(self,seq): return [self.pt(v) for v in seq]
    def face(self,indices,tex,uv):
        assert len(indices)==len(uv) and len(set(indices))==len(indices)
        assert tex in tiles,tex
        assert np.min(uv)>-1e-5 and np.max(uv)<1.00001,(self.name,tex,uv)
        self.faces.append((tuple(indices),tex,list(uv),self.part))
        self.count+=len(indices)-2
    def surface(self,a,b,t,l=0,h=1,u=None,skip=(),closed=True):
        n=len(a);assert n==len(b)
        m=n if closed else n-1
        if u is None: u=np.linspace(0,1,m+1)
        for i in range(m):
            if i in skip: continue
            j=(i+1)%n
            self.face([a[i],a[j],b[j],b[i]],t,[(u[i],l),(u[i+1],l),(u[i+1],h),(u[i],h)])
    def loft(self,rows,t,v=None,u=None,closed=True):
        if v is None: v=np.linspace(0,1,len(rows))
        for k,(a,b) in enumerate(zip(rows,rows[1:])):self.surface(a,b,t,v[k],v[k+1],u,closed=closed)
    def flat(self,r,t,ax=(0,1),bounds=None,flip=False):
        vs=A([self.v[i][list(ax)] for i in r])
        x,y,w,h=bounds if bounds else (*vs.min(0),*np.ptp(vs,axis=0))
        uv=(vs-[x,y])/[w,h]
        if flip:uv[:,0]=1-uv[:,0]
        self.face(r,t,uv)
    def disc(self,r,t,offset=0,rad=.49):
        self.face(r,t,[(.5+rad*cos(polar(i+offset,len(r))),.5+rad*sin(polar(i+offset,len(r)))) for i in range(len(r))])
    def tube(self,path,radii,n,t,ref=(0,1,0),cap=None,v=None,loop=False,offset=0):
        path=A(path,float);rows=[]
        for i,p in enumerate(path):
            d=norm(path[(i+1)%len(path) if loop else min(i+1,len(path)-1)]-path[i-1 if loop or i else 0])
            x=norm(np.cross(ref,d));y=np.cross(d,x)
            r=radii if np.isscalar(radii) else radii[i]
            a,b=(r,r) if np.isscalar(r) else r
            rows.append(self.ring(p+x*a*cos(polar(j+offset,n))+y*b*sin(polar(j+offset,n)) for j in range(n)))
        self.loft(rows+([rows[0]] if loop else []),t,v)
        if cap:
            for r in (rows[0],rows[-1]): self.disc(r,cap)
        return rows
    def bounds(self):return A(self.v).min(0),A(self.v).max(0)
    def fit(self,dims,ground=True):
        lo,hi=self.bounds()
        scale=A([d/s if d else 1 for d,s in zip(dims,hi-lo)])
        offset=(hi+lo)/2
        if ground:offset[2]=lo[2]
        self.v=list((self.v-offset)*scale)
    def build(self):
        print(self.name,self.count,'/',self.limit,np.round(np.ptp(self.v,axis=0),2),flush=True)
        vs=A(self.v)*.001
        # Unify winding across all seams before separating the chimney
        mesh=bpy.data.meshes.new(self.name)
        mesh.from_pydata(vs.tolist(),[],[f[0] for f in self.faces])
        layer=mesh.uv_layers.new(name="Hotel")
        for p,(_,t,uv,part) in zip(mesh.polygons,self.faces):
            p.material_index=part
            p.use_smooth=True
            for i,q in zip(p.loop_indices,uv):layer.data[i].uv=atlas_uv(t,*q)
        bm=bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_edges],context="VERTS")
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        # Lock triangulation before glTF export
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
        bm.normal_update()
        bad=[e for e in bm.edges if not e.is_manifold]
        if bad:print('  boundary/nonmanifold',len(bad))
        self.shells=0
        todo=set(bm.verts)
        while todo:
            self.shells+=1;stack=[todo.pop()];seen=[]
            while stack:
                x=stack.pop();seen.append(x)
                for e in x.link_edges:
                    y=e.other_vert(x)
                    if y in todo:todo.remove(y);stack.append(y)
            if len(seen)<8:print("loose",[(v.index,v.co) for v in seen])
        print("  shells",self.shells)
        if 'check' in args or 'test' not in args:
            from mathutils.bvhtree import BVHTree
            bm.faces.ensure_lookup_table()
            tree=BVHTree.FromBMesh(bm)
            pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts)]
            for i,j in pairs[:5]:print(' intersect',*(np.round(A(bm.faces[k].calc_center_median(),float)*1000,1).tolist() for k in (i,j)))
            if pairs:print('  intersections',len(pairs))
            if 'test' not in args:assert not pairs and not bad,self.name
        self.objects=[]
        for part in sorted(set(f[3] for f in self.faces)):
            m=mesh if part==0 else bpy.data.meshes.new('glass')
            sub=bm.copy()
            bmesh.ops.delete(sub,geom=[f for f in sub.faces if f.material_index!=part],context='FACES')
            for f in sub.faces:f.material_index=0
            sub.to_mesh(m);sub.free();m.update()
            obj=bpy.data.objects.new(m.name,m);scene.collection.objects.link(obj)
            obj.data.materials.append(mats[part])
            self.objects.append(obj)
        bm.free()
    def export(self):
        bpy.ops.object.select_all(action='DESELECT')
        for obj in self.objects: obj.select_set(True)
        bpy.ops.export_scene.gltf(filepath=str(root/'out'/(self.name+'.glb')),use_selection=True,
            export_format='GLB',export_yup=True,export_texcoords=True,export_normals=True,
            export_image_format='AUTO',export_jpeg_quality=98,export_animations=False,
            export_cameras=False,export_lights=False,export_draco_mesh_compression_enable=False)
def circle(cx,cy,z,rx,ry,n,phase=0):
    return [(cx+rx*cos(polar(i+phase,n)),cy+ry*sin(polar(i+phase,n)),z) for i in range(n)]
for path in ['porter.py','wardrobe.py','keepsakes.py','rail.py']:
    include(path)
pack()
def material(name):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.use_backface_culling=True
    nodes=m.node_tree.nodes;links=m.node_tree.links
    tex=nodes.new('ShaderNodeTexImage');tex.image=atlas
    p=nodes.get('Principled BSDF')
    links.new(tex.outputs[0],p.inputs[0])
    p.inputs['Roughness'].default_value=1
    return m
mats=[material('Belvedere'),material('Belvedere_shine')]
for model in models.values():
    model.build()
    if 'test' not in args: model.export()
if "check" in args or "test" not in args:include("fit.py")
if 'test' not in args:
    context={'__name__':'audit'}
    exec(compile(Path('verify.py').read_text(),'verify.py','exec'),context)
    report=context['checkset'](True)
    include('notes.py')
include('proof.py')
