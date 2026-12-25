"""Blender face builder. Corners are welded before triangulation, including UV seams."""
import bpy, json, struct
import numpy as np
from pathlib import Path
from pigment import uv

def zip_rows(a,b):
    # Rows need not have the same sample count. Prefer short, well-shaped diagonals.
    i=j=0
    while i+1<len(a) or j+1<len(b):
        if j+1==len(b) or (i+1<len(a) and
            sum((x-y)**2 for x,y in zip(a[i+1],b[j])) < sum((x-y)**2 for x,y in zip(b[j+1],a[i]))):
            yield [a[i],a[i+1],b[j]]
            i+=1
        else:
            yield [a[i],b[j+1],b[j]]
            j+=1

class Part:
    def __init__(self,limit):
        self.limit=limit
        self.points={}
        self.polys=[]
        self.uvs=[]
    def face(self,verts,tex,normal):
        # Reverse both the geometry and the UVs when modelling the opposite side.
        pts=[tuple(round(float(c),6) for c in p) for p in verts]
        coords=[tex(v) for v in verts] if callable(tex) else list(tex)
        if normal is not None and np.dot(np.cross(np.subtract(pts[1],pts[0]),np.subtract(pts[-1],pts[0])),normal)<0:
            pts.reverse()
            coords.reverse()
        poly=[self.points.setdefault(v,len(self.points)) for v in pts]
        assert len(set(poly))==len(poly),(pts,poly)
        self.polys.append(poly)
        self.uvs.extend([(u,1-v) for u,v in coords])
    def panel(self,verts,key,normal,box=(0,0,1,1)):
        x,y,r,s=box
        self.face(verts,[uv(key,u,v) for u,v in [(x,y),(r,y),(r,s),(x,s)]],normal)
    def patch(self,rows,tex,normal):
        for a,b in zip(rows,rows[1:]):
            for tri in zip_rows(a,b):
                self.face(tri,tex,normal)
    def mesh(self):
        m=bpy.data.meshes.new('hard')
        m.from_pydata(list(self.points),[],self.polys)
        m.update()
        layer=m.uv_layers.new(name='UVMap')
        for item,xy in zip(layer.data,self.uvs): item.uv=xy
        assert not m.validate(verbose=True)
        m.calc_loop_triangles()
        assert len(m.loop_triangles)<=self.limit,(len(m.loop_triangles),self.limit)
        return m
    def export(self,name):
        # Pack the evaluated Blender mesh directly. This keeps every embedded
        # JPEG identical, with one indexed primitive, and omits scene defaults.
        m=self.mesh()
        # The hand-fitted cliff crop has fixed knots along a tonal contour.
        if not name.endswith("-far") and name!='sw-cliff-b':
            from relax import fit
            fit(m)
        uvl=m.uv_layers.active.data
        unique={}
        indices=[]
        def y_up(v):return (v[0],v[2],-v[1])
        for tri in m.loop_triangles:
            assert tri.area>1e-6
            n=y_up(tri.normal)
            for k in tri.loops:
                p=y_up(m.vertices[m.loops[k].vertex_index].co)
                t=uvl[k].uv
                indices.append(unique.setdefault((*p,*n,t.x,1.-t.y),len(unique)))
        binary=bytearray()
        views=[]
        access=[]
        def add_view(buf,kind=None):
            obj={'buffer':0,'byteOffset':len(binary),'byteLength':len(buf)}
            if kind: obj['target']=kind
            views.append(obj)
            binary.extend(buf)
            binary.extend(bytes(-len(binary)%4))
            return len(views)-1
        def accessor(buf,dtype,typ,pos=False):
            a=np.ascontiguousarray(buf,dtype=dtype)
            index=dtype=='<u2'
            attr={'bufferView':add_view(a.tobytes(),34963 if index else 34962),
                  'componentType':5123 if index else 5126,'count':len(a),'type':typ}
            if pos:attr.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
            access.append(attr)
            return len(access)-1
        stream=np.array(list(unique))
        attrs={k:accessor(stream[:,i:j],'<f4','VEC'+str(j-i),i==0)
               for k,i,j in [('POSITION',0,3),('NORMAL',3,6),('TEXCOORD_0',6,8)]}
        prim={'attributes':attrs,'indices':accessor(indices,'<u2','SCALAR'),'material':0,'mode':4}
        jpeg=add_view(Path('tmp/ink.jpg').read_bytes())
        data={'asset':{'version':'2.0','generator':'Blender '+bpy.app.version_string+' / Weighing Gate'},
              'extensionsUsed':['KHR_materials_unlit'],'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'hard'}],
              'meshes':[{'name':'hard','primitives':[prim]}],
              'materials':[{'name':'set','extensions':{'KHR_materials_unlit':{}},'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0}}],
              'textures':[{'source':0,'sampler':0}],
              'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}],
              'images':[{'mimeType':'image/jpeg','bufferView':jpeg,'name':'ink'}],
              'accessors':access,'bufferViews':views,'buffers':[{'byteLength':len(binary)}]}
        header=json.dumps(data,separators=(',',':')).encode()
        header+=b' '*(-len(header)%4)
        glb=struct.pack('<4sIII4s',b'glTF',2,len(header)+len(binary)+28,len(header),b'JSON')+header
        glb+=struct.pack('<I4s',len(binary),b'BIN\0')+binary
        Path('out/'+name+'.glb').write_bytes(glb)
        print(name,len(indices)//3,'/',self.limit)
        bpy.data.meshes.remove(m)
