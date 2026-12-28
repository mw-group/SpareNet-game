"""Write compact unlit glTF directly from Blender's triangulated corner data.
Read back the two binaries and check against the originals, independent of the scene."""
from pathlib import Path
import json,struct,hashlib
import bpy
import numpy as np
from collections import Counter

def aligned(data,byte=b'\0'):
    return data+byte*((-len(data))%4)
def y_up(v):
    return (v.x,v.z,-v.y)

def export_glb(obj,path,atlas):
    # One interleaved stream, split at UV seams and hard normals only.
    mesh=obj.data
    stream={}
    triangles=[]
    for face in mesh.loop_triangles:
        for j in face.loops:
            pos=mesh.vertices[mesh.loops[j].vertex_index].co
            normal=mesh.corner_normals[j].vector
            uv=mesh.uv_layers.active.data[j].uv
            vertex=(*y_up(pos),*y_up(normal),uv.x,1-uv.y)
            triangles.append(stream.setdefault(vertex,len(stream)))
    rows=np.array(list(stream),dtype='<f4')
    tris=np.array(triangles,dtype='<u2')
    assert len(rows)<65536
    positions=rows[:,:3]
    data=rows.tobytes()
    ibuf=aligned(tris.tobytes())
    binary=data+ibuf+aligned(atlas)
    g={
        'asset':{'version':'2.0','generator':'Blender '+bpy.app.version_string+' / Windbend'},
        'extensionsUsed':['KHR_materials_unlit'],
        'scene':0,'scenes':[{'nodes':[0]}],
        'nodes':[{'name':obj.name,'mesh':0}],
        'meshes':[{'name':mesh.name,'primitives':[{'attributes':{'POSITION':0,'NORMAL':1,'TEXCOORD_0':2},'indices':3,'material':0}]}],
        'materials':[{'name':obj.active_material.name,'extensions':{'KHR_materials_unlit':{}},
                      'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0.0,'roughnessFactor':.75}}],
        'textures':[{'source':0,'sampler':0}],
        'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}],
        'images':[{'name':'Windbend','bufferView':2,'mimeType':'image/jpeg'}],
        'buffers':[{'byteLength':len(binary)}],
        'bufferViews':[{'buffer':0,'byteOffset':0,'byteLength':len(data),'byteStride':32,'target':34962},
                       {'buffer':0,'byteOffset':len(data),'byteLength':tris.nbytes,'target':34963},
                       {'buffer':0,'byteOffset':len(data)+len(ibuf),'byteLength':len(atlas)}],
        'accessors':[{'bufferView':0,'byteOffset':0,'componentType':5126,'count':len(rows),'type':'VEC3',
                      'min':positions.min(0).tolist(),'max':positions.max(0).tolist()},
                     {'bufferView':0,'byteOffset':12,'componentType':5126,'count':len(rows),'type':'VEC3'},
                     {'bufferView':0,'byteOffset':24,'componentType':5126,'count':len(rows),'type':'VEC2'},
                     {'bufferView':1,'byteOffset':0,'componentType':5123,'count':len(tris),'type':'SCALAR'}]
    }
    header=aligned(json.dumps(g,ensure_ascii=True,separators=(',',':')).encode('ascii'),b' ')
    Path(path).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(binary)+len(header),len(header),b'JSON')+header+
                           struct.pack('<I4s',len(binary),b'BIN\0')+binary)

class Asset:
    def __init__(self,path):
        b=Path(path).read_bytes()
        magic,version,size,n,tag=struct.unpack_from('<4sIII4s',b)
        assert magic==b'glTF' and version==2 and len(b)==size and tag==b'JSON'
        self.g=g=json.loads(b[20:20+n])
        self.binary=b[28+n:]
        assert len(self.binary)==struct.unpack_from('<I',b,n+20)[0]
        assert len(g['nodes'])==1 and len(g['meshes'])==1 and len(g['materials'])==1
        node=g['nodes'][0]
        assert node.get('scale',[1]*3)==[1]*3 and node.get('rotation',[0,0,0,1])==[0,0,0,1] and 'matrix' not in node
        self.origin=node.get('translation',[0]*3)
        m=g['meshes'][node['mesh']]
        assert len(m['primitives'])==1
        prim=m['primitives'][0]
        self.names=node['name'],m['name'],g['materials'][prim['material']]['name']
        self.pos=self.read(prim['attributes']['POSITION'])
        self.box=np.stack((self.pos.min(0),self.pos.max(0)))
        self.faces=self.read(prim['indices']).reshape(-1,3)
        assert self.faces.max()<len(self.pos)
    def view(self,n):
        d=self.g['bufferViews'][n]
        i=d.get('byteOffset',0)
        return self.binary[i:i+d['byteLength']]
    def read(self,n):
        d=self.g['accessors'][n]
        view=self.g['bufferViews'][d['bufferView']]
        ty=np.dtype({5126:'<f4',5123:'<u2',5125:'<u4'}[d['componentType']])
        width={'SCALAR':1,'VEC3':3,'VEC2':2}[d['type']]
        return np.ndarray(shape=(d['count'],width),dtype=ty,buffer=self.view(d['bufferView']),
                          offset=d.get('byteOffset',0),strides=(view.get('byteStride',ty.itemsize*width),ty.itemsize))
    def verify(self,genus):
        g=self.g
        assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg' and len(g['textures'])==1
        self.atlas=self.view(g['images'][0]['bufferView'])
        assert self.atlas[:2]==b'\xff\xd8' and self.atlas[-2:]==b'\xff\xd9'
        start=self.atlas.index(b'\xff\xc0')
        self.size=struct.unpack_from('>HH',self.atlas,start+5)
        assert self.size==(1024,1024)
        assert not {'cameras','animations','skins'}.intersection(g.keys())
        assert g['extensionsUsed']==['KHR_materials_unlit']
        prim=g['meshes'][0]['primitives'][0]
        assert set(prim['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'} and 'targets' not in prim
        normals=self.read(prim['attributes']['NORMAL'])
        uv=self.read(prim['attributes']['TEXCOORD_0'])
        assert np.isfinite(self.pos).all() and np.allclose(np.linalg.norm(normals,axis=1),1.,atol=1.e-5)
        assert uv.min()>=0 and uv.max()<=1
        a,b,c=(uv[self.faces[:,k]]*1024 for k in range(3))
        d,e=b-a,c-a
        area=np.abs(d[:,0]*e[:,1]-d[:,1]*e[:,0])*.5
        assert np.min(area)>.05
        # The islands repeat on the opposite side. Check the separation
        # between the distinct painted regions, including the rolling panel.
        regions=[(8,8,1016,158),(8,174,1016,324),(8,340,1016,456),(8,472,1016,588),
                 (8,610,408,1010),(426,604,1016,656),(426,672,1016,706),(426,920,1016,1016)]
        for i in range(5):
            for top,bot in [(722,836),(852,904)]:
                regions.append((426+121*i,top,532+121*i,bot))
        lo=np.minimum(np.minimum(a,b),c)
        hi=np.maximum(np.maximum(a,b),c)
        covers=np.zeros(len(lo),int)
        for i,(x,y,X,Y) in enumerate(regions):
            for j,k,J,K in regions[:i]:
                assert max(j-X,x-J,k-Y,y-K)>=8
            covers+=((lo>=[x-.001,y-.001]) & (hi<=[X+.001,Y+.001])).all(axis=1)
        assert (covers==1).all()
        # Confirm every exported corner normal faces out, and exclude slivers.
        A,B,C=self.pos[self.faces].transpose(1,0,2)
        face_normals=np.cross(B-A,C-A)
        assert np.all((face_normals[:,None,:]*normals[self.faces]).sum(axis=-1)>0)
        longest=np.max(np.linalg.norm(np.array((A-B,B-C,C-A)),axis=2),axis=0)
        minimum_height=np.min(np.linalg.norm(face_normals,axis=1)/longest)
        print('minimum triangle altitude in mm',minimum_height*1000)
        assert minimum_height>.01
        # Weld equal positions across exported UV seams before walking topology.
        verts,loc=np.unique(self.pos,axis=0,return_inverse=True)
        f=loc.reshape(-1)[self.faces]
        e=Counter()
        parent=list(range(len(verts)))
        def find(q):
            while parent[q]!=q:
                parent[q]=parent[parent[q]]
                q=parent[q]
            return q
        for a,b,c in f:
            assert len({a,b,c})==3
            for i,j in [(a,b),(b,c),(c,a)]:
                e[i,j]+=1
                parent[find(j)]=find(i)
        assert all(k==1 and e[b,a]==1 for (a,b),k in e.items())
        self.shells=len({find(i) for i in range(len(verts))})
        self.shortest=min(np.linalg.norm(verts[a]-verts[b]) for a,b in e)
        assert self.shortest>=.01
        assert self.shells==1
        assert 1-(len(verts)-len(e)//2+len(f))/2==genus
        print('Packed mesh',self.names,len(f),'triangles,',self.shells,'shell, bounds',self.box)
def report():
    lines=['# Windbend wheels','','The reference and export checks below read positions, node transforms and names directly from the GLBs. Coordinates are in metres, in glTF X, Y, Z order.','','| File | Triangles / limit | Shells | Node / mesh / material in both files | Origin in both | Maximum bounds error |',
           '| --- | ---: | ---: | --- | --- | ---: |']
    atlas=None
    boxes=[]
    for name,limit in [('wheel',980),('spin',910)]:
        new=Asset('out/'+name+'.glb')
        ref=Asset('refs/'+name+'.glb')
        new.verify(5 if name=='wheel' else 0)
        assert new.names==ref.names and new.origin==ref.origin==[0]*3
        err=np.max(abs(new.box-ref.box))
        assert err<1.e-6 and len(new.faces)<=limit
        if atlas is None:atlas=new.atlas
        assert atlas==new.atlas
        lines.append(f"| `{name}.glb` | {len(new.faces)} / {limit} | {new.shells} | "+' / '.join('`'+s+'`' for s in new.names)+f" | (0, 0, 0) | {err*1000:.3f} mm |")
        boxes.append(ref.box)
    assert np.allclose(*boxes)
    def coords(v):return '('+', '.join(f'{x:.9f}'.rstrip('0').rstrip('.') for x in v)+')'
    lines.extend(['',f"Both references and both exports span {coords(boxes[0][0])} to {coords(boxes[0][1])}. The axle is on X, centred at the origin. All four nodes have identity transforms.",
      '',"Both models are closed and manifold after welding UV seams. Both have outward normals and every triangle has an altitude above 10 mm. The tyre, rim, brake and hub share one surface. The five open spokes become a solid disc with painted motion streaks on `spin`.",
      '',"Both files embed the same 1024 × 1024 JPEG at quality 98. The tyre, rim and brake use the same UVs. Opposite sides reuse the same paint. The closest distinct atlas regions are 15 pixels apart.",
      '',f"JPEG SHA-256 `{hashlib.sha256(atlas).hexdigest()}`",
      '',"**Close-up limit**  The spoke openings have angular corners, and the painted brake drillings look flat at grazing angles.",''])
    Path('out/notes.md').write_text('\n'.join(lines),encoding='utf-8')
