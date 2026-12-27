"""Construction of continuous cages, corner UVs and a minimal GLB writer.
Use a single copy of the original JPEG bitstream in each asset.
"""
import bpy,bmesh,numpy as np,mathutils,json,struct
from pathlib import Path
from math import *
from collections import Counter
A=np.asarray
V=mathutils.Vector
trims=[(0,0,1024,160),(0,160,1024,304),(0,304,334,760),(334,304,536,780),(536,304,1024,550),(536,550,1024,882),(0,760,334,1024),(334,780,536,1024),(536,882,754,1024),(754,882,918,1024),(918,882,1024,1024)]
def cycle(r):
    return zip(r,r[1:]+r[:1])
def lerp(a,b,w):return a*(1-w)+b*w
def arc(n,phase=0):return [phase+tau*i/n for i in range(n)]
def make_set():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat=bpy.data.materials.new('set')
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    nodes.clear()
    tex=nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(Path('tmp/set.jpg').resolve()))
    em=nodes.new('ShaderNodeEmission')
    out=nodes.new('ShaderNodeOutputMaterial')
    mat.node_tree.links.new(tex.outputs[0],em.inputs[0])
    mat.node_tree.links.new(em.outputs[0],out.inputs[0])
    return mat
def correct(p,q):
    # True tangent-plane Jacobian. Limit foreshortening at bevels and forks.
    t=p[1:]-p[:1]
    l=np.linalg.norm(t[0]); proj=t[0]@t[1]/l
    basis=np.array([[l,0],[proj,np.sqrt(max(0,t[1]@t[1]-proj**2))]])
    assert basis[1,1]>1e-6,(p,q)
    u,s,v=np.linalg.svd(np.linalg.solve(basis,q[1:]-q[:1]))
    if s[1]<101 or s[0]/s[1]>1.49:
        ref=np.clip(np.sqrt(np.prod(s)),135,550)
        s=np.clip(s,max(104,ref*.83),ref*1.215)
        r=np.vstack(([0,0],basis@(u*s)@v))
        q=r-r.mean(0)+q.mean(0)
    cen=q.mean(0)
    rect=next((x for x in trims if x[0]<=cen[0]<x[2] and x[1]<=cen[1]<x[3]),None)
    assert rect is not None,q
    low=A(rect[:2])+9;high=A(rect[2:])-9
    scale=np.min((high-low)/np.maximum(.001,np.ptp(q,0)))
    if scale<1:
        q=(q-cen)*scale+cen
        if min(s)*scale<100:print('density',round(min(s)*scale),rect)
    return q+np.maximum(0,low-q.min(0))+np.minimum(0,high-q.max(0))
class Body:
    def __init__(self,name,far,size,budget,*,blades=False):
        self.name='sw-'+name+('-far' if far else '')
        self.far=far;self.limit=budget[int(far)]
        self.blades=blades
        if size is not None:
            x,y,z=size
            self.box=A([(-a,a) if isinstance(a,(int,float)) else a for a in [x,y]]+[(0,z) if isinstance(z,(float,int)) else z]).T
        self.p=[];self.f=[];self.q=[]
    def add(self,*p):
        self.p.append(V(p if len(p)>1 else p[0]))
        return len(self.p)-1
    def center(self,r):
        return sum([self.p[i] for i in r],V())/len(r)
    def tri(self,a,b,c,uv=None):
        self.f.append((a,b,c))
        if uv is None:
            p=A([self.p[j] for j in [a,b,c]])
            t=p[1:]-p[0];d=np.linalg.norm(t[0]);proj=t[0]@t[1]/d
            q=A([[0,0],[d,0],[proj,sqrt(max(0,t[1]@t[1]-proj**2))]])
            uv=(q-q.mean(0))*173+[172,938]
        self.q.append(A(uv,dtype=float))
    def quad(self,r,uv,flip=False):
        for ids in ([(0,1,3),(1,2,3)] if flip else [(0,1,2),(0,2,3)]):
            self.tri(*(r[i] for i in ids),[uv[i] for i in ids])
    def bridge(self,a,b,ua,ub,skip=(),alt=True):
        for i in range(len(a)):
            if i in skip:continue
            j=(i+1)%len(a)
            self.quad([a[i],a[j],b[j],b[i]],[ua[i],ua[(i+1)%len(ua)],ub[(i+1)%len(ub)],ub[i]],alt and i%2)
    def cap(self,r,uv,center=None,uc=None):
        if center is not None:
            for i,(a,b) in enumerate(cycle(r)):
                self.tri(a,b,center,[uv[i],uv[(i+1)%len(uv)],uc])
        else:
            # Alternate ears for short diagonals on sloping closed ends.
            ix=list(range(len(r)))
            while len(ix)>2:
                i,j,k=ix[0],ix[1],ix[-1]
                self.tri(r[i],r[j],r[k],[uv[i],uv[j],uv[k]])
                ix.pop(0)
                ix.reverse()
    def plan(self,r,mid=(150,888),s=165):
        return [A(mid)+A([self.p[i].x,-self.p[i].y])*s for i in r]
    def fitted(self):
        xyz=A(self.p)
        v=(xyz-xyz.min(0))/np.ptp(xyz,0)*np.ptp(self.box,0)+self.box[0]
        # Resolve the inner clearances *after* fitting the collision envelope.
        # For an ellipse the chord must be tangent in unit-circle coordinates.
        for ids,rx,ry in getattr(self,'holes',[]):
            n=len(ids)
            u=v[ids,:2]/[rx,ry]
            a=np.arctan2(u[:,1],u[:,0])
            step=np.abs(np.angle(np.exp(1j*(a-np.roll(a,1)))))
            length=1.001/np.cos(.5*np.maximum(step,np.roll(step,-1)))
            v[ids,:2]=np.c_[np.cos(a),np.sin(a)]*length[:,None]*[rx,ry]
        if Path('fit.json').exists():
            fit=json.loads(Path('fit.json').read_text()).get(self.name)
            if fit:
                lookup={tuple(np.round(z,5)):new for z,new in fit}
                v=np.array([lookup.get(tuple(np.round(z,5)),z) for z in v])
        corrections=json.loads(Path('finish.json').read_text()).get(self.name)
        if corrections:
            coords={tuple(np.round(x,5)):y for x,y in corrections}
            v=np.array([coords.get(tuple(np.round(x,5)),x) for x in v])
        return v
    def finish(self,mat):
        # The grass is drawn to size. Fitting the old box would widen the blades.
        v=A(self.p) if self.blades else self.fitted()
        assert len(self.f)<=self.limit,(self.name,len(self.f))
        me=bpy.data.meshes.new('hard')
        me.from_pydata(v.tolist(),[],self.f)
        me.materials.append(mat)
        uv=me.uv_layers.new(name='Trim')
        for i,(f,q) in enumerate(zip(self.f,self.q)):
            q=correct(v[list(f)],q)
            for j,(x,y) in enumerate(q):
                uv.data[i*3+j].uv=x/1024,1-y/1024
        obj=bpy.data.objects.new('hard',me)
        bpy.context.collection.objects.link(obj)
        bm=bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        bm.normal_update()
        missing=[e for e in bm.edges if not e.is_manifold]
        assert all(e.is_boundary for e in missing)
        if 'nest' in self.name:
            if sum(f.normal.z*f.calc_area() for f in bm.faces)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
        elif self.blades:
            assert len(missing)==len(self.p)
        else:assert not missing,(self.name,len(missing))
        todo=set(bm.verts);shells=0
        while todo:
            stack=[todo.pop()];shells+=1
            while stack:
                vv=stack.pop()
                for edge in vv.link_edges:
                    nxt=edge.other_vert(vv)
                    if nxt in todo:todo.remove(nxt);stack.append(nxt)
        bm.to_mesh(me);bm.free()
        me.update()
        tree=mathutils.bvhtree.BVHTree.FromPolygons([x.co for x in me.vertices],[x.vertices[:] for x in me.polygons],all_triangles=True)
        cross=[(i,j) for i,j in tree.overlap(tree) if i<j and set(me.polygons[i].vertices).isdisjoint(me.polygons[j].vertices)]
        assert not cross,(self.name,cross)
        print(self.name,len(me.polygons),'tri',shells,'shells',len(missing),'boundary edges')
        write_glb(obj,self.name,double_sided=self.blades)
        bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(me)
        return self.name,len(self.f),shells
def gl(v):
    x,y,z=v
    return x,z,-y
def write_glb(obj,name,double_sided=False):
    me=obj.data
    verts=[];uvs=[];norm=[];indices=[];lookup={}
    for loop in me.loops:
        i=loop.vertex_index
        u,v=me.uv_layers[0].data[loop.index].uv
        key=i,u,v
        if key not in lookup:
            lookup[key]=len(verts)
            verts.append(gl(me.vertices[i].co))
            norm.append(gl(me.vertices[i].normal.normalized()))
            uvs.append((u,1-v))
        indices.append(lookup[key])
    blob=bytearray();views=[];access=[]
    def pad():
        blob.extend(bytes(-len(blob)%4))
    def add(data,target=None):
        pad()
        view=dict(buffer=0,byteOffset=len(blob),byteLength=len(data))
        if target:view.update(target=target)
        views.append(view)
        blob.extend(data)
        return len(views)-1
    for ar,k,t in [(verts,'VEC3','<f4'),(norm,'VEC3','<f4'),(uvs,'VEC2','<f4'),(indices,'SCALAR','<u2')]:
        x=np.array(ar,dtype=t)
        i=add(x.tobytes(),34963 if ar is indices else 34962)
        acc=dict(bufferView=i,count=len(ar),componentType=5123 if ar is indices else 5126,type=k)
        if ar is verts:acc.update(min=x.min(0).tolist(),max=x.max(0).tolist())
        access.append(acc)
    jpg=add(Path('tmp/set.jpg').read_bytes());pad()
    doc=dict(asset=dict(version='2.0',generator='Blender 5.1 / Mud Bed'),scene=0,scenes=[dict(nodes=[0])],
        nodes=[dict(mesh=0,name='hard')],extensionsUsed=['KHR_materials_unlit'],
        meshes=[dict(name='hard',primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2),indices=3,material=0)])],
        materials=[dict(name='set',extensions={'KHR_materials_unlit':{}},pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1))],
        images=[dict(bufferView=jpg,mimeType='image/jpeg',name='set')],textures=[dict(source=0,sampler=0)],
        samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],
        buffers=[dict(byteLength=len(blob))],bufferViews=views,accessors=access)
    if double_sided:doc['materials'][0]['doubleSided']=True
    js=json.dumps(doc,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    Path('out',name+'.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(js)+len(blob)+28,len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob)
