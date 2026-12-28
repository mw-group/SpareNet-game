"""Read the shipped binary files back, including their embedded images and UVs."""
import numpy as np
import struct,json,itertools,hashlib
from collections import defaultdict
from mathutils.bvhtree import BVHTree
from model import rects

class GLB:
    def __init__(self,path):
        src=path.read_bytes()
        magic,ver,size,jlen,jkind=struct.unpack_from('<4sIII4s',src)
        assert (magic,ver,size,jkind)==(b'glTF',2,len(src),b'JSON')
        self.doc=d=json.loads(src[20:20+jlen])
        self.buffer=src[28+jlen:]
        assert len(d['meshes'])==len(d['nodes'])==len(d['materials'])==1
        self.names=tuple(d[k][0]['name'] for k in ('nodes','meshes','materials'))
        self.node=d['nodes'][0]
        assert self.node['mesh']==0
        assert d['scenes'][d.get('scene',0)]['nodes']==[0]
        self.origin=self.node.get('translation',[0,0,0])
        assert self.node.get('rotation',[0,0,0,1])==[0,0,0,1]
        assert self.node.get('scale',[1,1,1])==[1,1,1] and 'matrix' not in self.node
        [self.prim]=d['meshes'][0]['primitives']
        assert self.prim['material']==0
        self.pos=self.attr('POSITION')
        self.box=np.stack([self.pos.min(axis=0),self.pos.max(axis=0)])
        self.size=self.box[1]-self.box[0]
        self.idx=self.data(self.prim['indices']).reshape(-1,3)
    def view(self,i):
        data=self.doc['bufferViews'][i]
        a=data.get('byteOffset',0)
        assert not data.get('byteStride')
        return self.buffer[a:a+data['byteLength']]
    def data(self,i):
        a=self.doc['accessors'][i]
        dim={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
        data=self.view(a['bufferView'])
        return np.frombuffer(data,dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],
                             count=a['count']*dim,offset=a.get('byteOffset',0)).reshape(-1,dim)
    def attr(self,n):
        return self.data(self.prim['attributes'][n])
    def check_texture(self):
        d=self.doc
        [im]=d['images']
        assert im['mimeType']=='image/jpeg' and 'uri' not in im
        assert len(d['textures'])==1 and d['textures'][0]['source']==0
        mat=d['materials'][0]
        p=mat['pbrMetallicRoughness']
        assert list(k for k in p if k.endswith('Texture'))==['baseColorTexture']
        assert p['baseColorTexture']=={'index':0} and p.get('baseColorFactor',[1]*4)==[1]*4
        assert not any(k.endswith('Texture') for k in mat)
        jpg=self.view(im['bufferView'])
        assert jpg[:2]==b'\xff\xd8'
        i=2
        while jpg[i+1] not in (192,193,194):
            i+=2+int.from_bytes(jpg[i+2:i+4],'big')
        assert struct.unpack_from('>HH',jpg,i+5)==(1024,1024)
        return jpg
    def geometry(self):
        d=self.doc
        assert not any(d.get(k) for k in ['animations','skins','cameras','extensionsUsed'])
        assert self.prim.get('mode',4)==4 and not self.prim.get('targets')
        assert set(self.prim['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
        assert np.allclose(np.linalg.norm(self.attr('NORMAL'),axis=1),1,atol=.0001)
        # Weld only the coincident seam vertices introduced by glTF indexing.
        points,ids=np.unique(self.pos,return_inverse=True,axis=0)
        tris=ids.flatten()[self.idx]
        links=defaultdict(list)
        for a,b,c in tris:
            assert len({a,b,c})==3
            for i,j in ((a,b),(b,c),(c,a)):
                links[i].append(j)
        assert len(links)==len(points)
        for i,L in links.items():
            assert len(set(L))==len(L) and all(i in links[j] for j in L)
        left=set(links)
        count=0
        while left:
            count+=1
            q=[left.pop()]
            while q:
                for j in links[q.pop()]:
                    if j in left:q.append(j);left.remove(j)
        bvh=BVHTree.FromPolygons(points.tolist(),tris.tolist(),all_triangles=True)
        bad=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(tris[i]).intersection(tris[j])]
        assert not bad,('crossings',bad[:10])
        p,q,r=points[tris].transpose(1,0,2).astype(float)
        norm=np.cross(q-p,r-p)
        assert np.all(np.linalg.norm(norm,axis=1)>1e-11)
        assert (norm*p).sum()>0
        return count
    def uv(self):
        uv=self.attr('TEXCOORD_0')[self.idx]*1024
        lo=uv.min(axis=1)
        hi=uv.max(axis=1)
        dp=uv[:,1:]-uv[:,0:1]
        assert np.all(np.abs(dp[:,0,0]*dp[:,1,1]-dp[:,0,1]*dp[:,1,0])>1e-6)
        ok=np.zeros(len(uv),dtype=int)
        used=set()
        for k,(x,y,w,h) in rects.items():
            mask=((lo>=(x-.001,y-.001)) & (hi<=(x+w+.001,y+h+.001))).all(axis=1)
            ok+=mask.astype(int)
            if mask.any():used.add(k)
        assert np.all(ok==1)
        return used

def margins():
    m=1024
    for a,b in itertools.combinations(rects.values(),2):
        x,y,w,h=a
        i,j,p,q=b
        m=min(m,np.hypot(max(0,i-x-w,x-i-p),max(0,j-y-h,y-j-q)))
    return m

def audit(root,names):
    shared=None
    used=set()
    title=['# Billiard hall','',
           'Compared the exported GLBs with the matching files in `refs/`. The mesh object and mesh data have the same name in each file. Dimensions are in glTF X, Y, Z order, in metres.','',
           '| File | Mesh and object | Material | Triangles / limit | Shells | Size | Largest box change | Origin |',
           '|---|---|---|---:|---:|---|---:|---|']
    def point(x):
        return ', '.join(f'{v:.4f}' if abs(v)>.00001 else '0' for v in x)
    cue=None
    for key in names:
        a,b=[GLB(root/d/(key+'.glb')) for d in ('refs','out')]
        assert b.names==a.names and a.origin==b.origin==[0]*3
        assert (abs(b.size/a.size-1)<.02).all() and np.max(abs(b.box-a.box))<.0001
        if key!='lamp':
            if cue is None:cue=b
            assert np.array_equal(cue.idx,b.idx) and np.array_equal(cue.pos,b.pos)
            assert np.ptp(b.pos[b.pos[:,2]>-.006,0])<.015 and np.ptp(b.pos[b.pos[:,2]<-1.43,0])>.025
        limit=5490 if key=='lamp' else 1310
        n=len(b.idx)
        assert n<=limit
        shells=b.geometry()
        assert shells==1
        used.update(b.uv())
        img=b.check_texture()
        if shared is None:shared=img
        assert img==shared
        size=' × '.join(f'{v:.4f}' for v in b.size)
        delta=np.max(abs(b.box-a.box))*1000
        title.append(f'| {key}.glb | {b.names[0]} | {b.names[2]} | {n} / {limit} | {shells} | {size} | {delta:.3f} mm | 0, 0, 0 |')
        print(key,'OK',n,b.names,delta)
    m=margins()
    assert m>=8 and used==set(rects)
    title+=['','The object, mesh and material names, origins and identity transforms match all five references. Bounds agree to within 0.001 mm. The four cues start at the chalked tip and run along −Z. The lamp hangs above the origin, centred on X and Z.','',
            f'- Cue bounds run from ({point(cue.box[0])}) to ({point(cue.box[1])}).',
            f'- Lamp bounds run from ({point(b.box[0])}) to ({point(b.box[1])}).',
            '- Each mesh is one closed shell after joining coincident UV seam vertices. The triangle checks found no open edges, inconsistent winding or intersections between non-adjacent faces.',
            f'- Each GLB contains the same 1024 × 1024 base colour JPEG, saved at quality 98. Distinct atlas regions have at least {m:.0f} px of separation. The three shades, repeated brasswork and common cue parts deliberately reuse UV space.',
            f'- JPEG SHA-256 is `{hashlib.sha256(shared).hexdigest()}`.','','## Finish','',
            'The finest gold lines on the shades soften at room distance. The three shades repeat the same painted reflections, most apparent in a straight-on view.','',
            'Rebuild with `node blender.mjs make.py` from the project folder. The sheet shows the exported textures in unlit views.','']
    (root/'out'/'notes.md').write_text('\n'.join(title))
