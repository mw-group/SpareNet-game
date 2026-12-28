import bpy,bmesh,math
import numpy as np
from math import cos,sin,sqrt,pi,tau,radians
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
from paint import uv
V=Vector
def circ(i,n):return (cos(tau*i/n),sin(tau*i/n))
def rad(tile,i,n,r,phase=0):
    a=tau*i/n+phase
    return uv(tile,.5+.5*r*cos(a),.5+.5*r*sin(a))
def lerp(a,b,f):return a+(b-a)*f
def cycle(L,i):return L[i%len(L)]
def center(L):return sum(L,V((0,0,0)))/len(L)
def between(m,src,dst,tile,va,vb,offset=0,skip=(),rep=1):
    n=len(src)
    for i in range(n):
        if i in skip:continue
        j=(i+1)%n
        x=(i*rep+offset)/n%1
        if x>.999999:x=0
        y=x+rep/n
        m.poly([src[i],src[j],dst[j],dst[i]],[uv(tile,x,va),uv(tile,y,va),uv(tile,y,vb),uv(tile,x,vb)])
def disk(m,src,dst,tile,ra,rb,phase=0):
    n=len(src)
    for i in range(n):
        j=(i+1)%n
        if type(dst)==int:
            m.poly([src[i],src[j],dst],[rad(tile,i,n,ra,phase),rad(tile,j,n,ra,phase),uv(tile,.5,.5)])
        else:
            m.poly([src[i],src[j],dst[j],dst[i]],[rad(tile,i,n,ra,phase),rad(tile,j,n,ra,phase),rad(tile,j,n,rb,phase),rad(tile,i,n,rb,phase)])
def tip(m,src,c,k,a,b):
    n=len(src)
    for i in range(n):m.poly([src[i],src[(i+1)%n],c],[uv(k,i/n,a),uv(k,(i+1)/n,a),uv(k,(i+.5)/n,b)])
class Sculpt:
    def __init__(self,obj='soft'):
        self.verts=[];self.faces=[];self.uv=[];self.groups=[];self.obj=obj
    def p(self,v):
        self.verts.append(V(v))
        return len(self.verts)-1
    def ring(self,n,fn):return [self.p(fn(i,tau*i/n)) for i in range(n)]
    def poly(self,p,tex):
        assert len(set(p))==len(p)==len(tex)
        self.faces.append(list(p));self.uv.append(list(tex));self.groups.append(self.obj)
    def fit(self,lo,hi):
        v=np.array(self.verts)
        s=(np.asarray(hi)-lo)/np.ptp(v,axis=0)
        print('raw range',np.round(v.min(0),3),np.round(v.max(0),3),'scale',s.round(3))
        self.verts=list(map(V,(v-v.min(0))*s+lo))
    def check(self):
        me=bpy.data.meshes.new('sculpt')
        me.from_pydata(self.verts,[],self.faces)
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
        for f in bm.faces:
            old=self.faces[f.index];tex=self.uv[f.index]
            p=[v.index for v in f.verts]
            self.uv[f.index]=[tex[old.index(i)] for i in p]
            self.faces[f.index]=p
        edges=[e for e in bm.edges if not e.is_manifold or not e.is_contiguous]
        lens=sorted(e.calc_length() for e in bm.edges)
        print('triangles',sum(len(f)-2 for f in self.faces),'bad edges',len(edges),'shortest',round(lens[0],4),'v',len(self.verts),'volume',round(bm.calc_volume(signed=True),3))
        for e in edges[:3]:print('BAD',list(v.index for v in e.verts))
        bm.free()
        bpy.data.meshes.remove(me)
    def objects(self):
        self.check()
        obs=[]
        image=bpy.data.images.load(str(Path.cwd()/'tmp/tidelight.jpg'))
        for group in sorted(set(self.groups),reverse=True):
            mats={'soft':'wax','hard':'solid'}
            mat=bpy.data.materials.new(mats[group])
            mat.use_nodes=True
            mat.use_backface_culling=True
            nodes=mat.node_tree.nodes
            node=nodes.new('ShaderNodeTexImage');node.image=image
            mat.node_tree.links.new(node.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
            mesh=bpy.data.meshes.new(group)
            fs=[i for i,g in enumerate(self.groups) if g==group]
            ids=sorted(set(j for i in fs for j in self.faces[i]))
            links={a:i for i,a in enumerate(ids)}
            mesh.from_pydata([self.verts[i] for i in ids],[],[[links[p] for p in self.faces[i]] for i in fs])
            mesh.materials.append(mat)
            layer=mesh.uv_layers.new()
            layer.uv.foreach_set('vector',np.asarray([u for i in fs for u in self.uv[i]],'f').ravel())
            for poly in mesh.polygons:poly.use_smooth=True
            mesh.update()
            o=bpy.data.objects.new(group,mesh)
            bpy.context.collection.objects.link(o)
            obs.append(o)
        return obs
def export(name,m):
    obs=m.objects()
    vs=[];fs=[]
    for o in obs:
        mesh=o.data
        mesh.calc_loop_triangles()
        fs.extend(tuple(j+len(vs) for j in f.vertices) for f in mesh.loop_triangles)
        vs.extend(v.co.copy() for v in mesh.vertices)
    b=BVHTree.FromPolygons(vs,fs,all_triangles=True)
    bad=[(i,j) for i,j in b.overlap(b) if i<j and not any((vs[a]-vs[c]).length<.00001 for a in fs[i] for c in fs[j])]
    print('overlaps',len(bad))
    for i,j in bad[:5]:print('cross',fs[i],fs[j],[(np.array(vs[k]).round(3)).tolist() for k in fs[i]+fs[j]])
    bpy.ops.export_scene.gltf(filepath=str(Path.cwd()/'out'/(name+'.glb')),export_format='GLB',export_image_format='AUTO',export_yup=True,export_texcoords=True,export_normals=True,export_tangents=False,export_animations=False,export_cameras=False,export_lights=False,export_draco_mesh_compression_enable=False)
    # The exporter emits one texture record per node tree even for a single image.
    # Share the sampler as well as the compressed bytes.
    import json,struct
    file=Path('out')/(name+'.glb')
    raw=file.read_bytes()
    end=20+struct.unpack_from('<I',raw,12)[0]
    g=json.loads(raw[20:end])
    if len(g['textures'])>1:
        assert all(item==g['textures'][0] for item in g['textures'])
        g['textures']=g['textures'][:1]
        for mat in g['materials']:mat['pbrMetallicRoughness']['baseColorTexture']['index']=0
        txt=json.dumps(g,separators=(',',':')).encode()
        txt+=b' '*((-len(txt))%4)
        data=struct.pack('<I',len(txt))+b'JSON'+txt+raw[end:]
        file.write_bytes(raw[:8]+struct.pack('<I',12+len(data))+data)
