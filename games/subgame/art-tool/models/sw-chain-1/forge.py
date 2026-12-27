"""Low-poly surface tools. Points in metres. Paint coordinates measured down from top left."""
import bpy,bmesh,math,json,struct
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,dist
import numpy as np
from collections import defaultdict

trim=json.load(open('paint/trims.json'))
def sample(t,s,v):
    x,y,w,h=trim[t]
    assert -.0001<=s<=1.0001 and -.0001<=v<=1.0001,(t,s,v)
    return ((x+s*w)/1024,1-(y+v*h)/1024)
def rect(u=0,v=0,r=1,b=1):
    return [(u,v),(r,v),(r,b),(u,b)]
def project(points,a,b,x0,x1,y0,y1):
    return [((p[a]-x0)/(x1-x0),(p[b]-y0)/(y1-y0)) for p in points]
def rim(a,i):
    return (a[i%len(a)],a[(i+1)%len(a)])
def band(a,b,i):
    return [*rim(a,i),*rim(b,i)[::-1]]
def lerp(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))

class Body:
    def __init__(self,name,far):
        self.name='sw-'+name+('-far' if far else '')
        self.far=far
        self.verts=[];self.ids={};self.faces=[];self.tex=[]
    def vertex(self,p):
        p=tuple(round(k,7) for k in p)
        if p not in self.ids:
            self.ids[p]=len(self.verts);self.verts.append(p)
        return self.ids[p]
    def f(self,points,t,coords=None):
        if coords is None: coords=rect()
        assert len(points)==len(coords),(t,points,coords)
        indices=[self.vertex(p) for p in points]
        assert len(set(indices))==len(indices),indices
        self.faces.append(indices)
        self.tex.append([sample(t,*p) for p in coords])
    def plane(self,points,t,a,b,x0,x1,y0,y1):
        self.f(points,t,project(points,a,b,x0,x1,y0,y1))
    def strip(self,points,t,ofs=.5,h=.5,ppm=230,flip=False):
        # Align length of the first edge to the trim's long axis
        a,b,c,d=points
        L=(dist(a,b)+dist(c,d))*.5; H=(dist(a,d)+dist(b,c))*.5
        w,v=trim[t][2:]
        d=min(w/L,v/H,ppm)
        l,r=L*d/w,H*d/v
        x=(1-l)*ofs;y=(1-r)*h
        self.f(points,t,rect(x+l if flip else x,y,x if flip else x+l,y+r))
    def build(self):
        mesh=bpy.data.meshes.new('hard')
        mesh.from_pydata(self.verts,[],self.faces)
        mesh.update()
        uv=mesh.uv_layers.new(name='UVMap')
        for p,coords in zip(mesh.polygons,self.tex):
            for j,c in zip(p.loop_indices,coords): uv.data[j].uv=c
        bm=bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        remaining=set(bm.faces)
        shell=0; opened=0
        while remaining:
            shell+=1
            visit=[remaining.pop()]
            group=[]
            while visit:
                face=visit.pop()
                group.append(face)
                for e in face.edges:
                    if len(e.link_faces)==1:
                        opened+=1
                        if not (('gallery' in self.name and all(abs(abs(v.co.x)-1)<1e-5 for v in e.verts)) or
                                ('steps' in self.name and (self.far or all(abs(abs(v.co.y)-1.5)<1e-5 for v in e.verts)))):
                            raise RuntimeError((self.name,'open edge',list(e.verts[0].co),list(e.verts[1].co)))
                    elif len(e.link_faces)>2 and not (self.far and 'steps' in self.name):
                        raise RuntimeError((self.name,'nonmanifold',list(e.verts[0].co),list(e.verts[1].co)))
                    for neighbor in e.link_faces:
                        if neighbor in remaining: remaining.remove(neighbor);visit.append(neighbor)
            volume=sum(f.verts[0].co.dot(f.normal)*f.calc_area() for f in group)/3
            if volume<0 and not ('steps' in self.name and self.far): bmesh.ops.reverse_faces(bm,faces=group)
        for f in bm.faces:
            if f.calc_area()<1e-9:raise RuntimeError((self.name,'zero area', [list(v.co) for v in f.verts]))
        print(self.name,len(bm.faces),'tris',shell,'shells',opened,'border edges',flush=True)
        bm.to_mesh(mesh);bm.free()
        mesh.update()
        from uv import relax
        relax(mesh,trim)
        write_glb(mesh,self.name)
        bpy.data.meshes.remove(mesh)
        return (len(self.faces),shell,opened)

def write_glb(mesh,name):
    """Interleaved by attribute, exact same embedded JPEG per asset."""
    data=bytearray()
    doc={'asset':{'version':'2.0','generator':'Blender 5.1 / Chain'},'scene':0,
         'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'hard'}],
         'extensionsUsed':['KHR_materials_unlit'],
         'meshes':[{'name':'hard','primitives':[{'attributes':{'POSITION':0,'NORMAL':1,'TEXCOORD_0':2},'indices':3,'material':0}]}],
         'materials':[{'name':'set','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0},
         'doubleSided':True,'extensions':{'KHR_materials_unlit':{}}}],
         'textures':[{'source':0,'sampler':0}],'samplers':[{'magFilter':9729,'minFilter':9987}],
         'images':[{'name':'set','mimeType':'image/jpeg','bufferView':4}],
         'bufferViews':[],'accessors':[]}
    def view(b,target=0):
        entry={'buffer':0,'byteOffset':len(data),'byteLength':len(b)}
        if target:entry['target']=target
        doc['bufferViews'].append(entry)
        data.extend(b);data.extend(bytes(-len(data)%4))
    def acc(lst,n,kind):
        idx=kind=='SCALAR'
        arr=np.array(lst,dtype='<u2' if idx else '<f4')
        doc['accessors'].append(dict(bufferView=n,componentType=5123 if idx else 5126,count=len(lst),type=kind,
                min=arr.reshape(len(lst),-1).min(axis=0).tolist(),max=arr.reshape(len(lst),-1).max(axis=0).tolist()))
        view(arr.tobytes(),34963 if idx else 34962)
    pos=[];norm=[];tex=[];ind=[];seen={}
    uv=mesh.uv_layers.active.data
    for f in mesh.polygons:
        for i in f.loop_indices:
            v=mesh.loops[i].vertex_index
            x,y,z=mesh.vertices[v].co
            a,b,c=f.normal
            s,t=uv[i].uv
            key=(v,a,b,c,s,t)
            if key not in seen:
                seen[key]=len(pos)
                pos.append((x,z,-y));norm.append((a,c,-b));tex.append((s,1-t))
            ind.append(seen[key])
    acc(pos,0,'VEC3');acc(norm,1,'VEC3');acc(tex,2,'VEC2');acc(ind,3,'SCALAR')
    view(Path('paint/set.jpg').read_bytes())
    doc['buffers']=[{'byteLength':len(data)}]
    header=json.dumps(doc,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    Path('out/'+name+'.glb').write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(header)+len(data),len(header),0x4e4f534a)+header+struct.pack('<I4s',len(data),b'BIN\0')+data)

