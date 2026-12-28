"""Read actual glTF buffers, audit the exported data and write the handoff."""
from pathlib import Path
from collections import Counter
from PIL import Image
import numpy as np
import struct,json,hashlib,io
from layout import cells
limits={'crate':1840,'crateGo':1860,'fence':2020,'fenceGo':2070,'ice':1760,'iceGo':1810,'wall':3960,'arch':5510}
class GLB:
    def __init__(self,path):
        self.path=path
        b=path.read_bytes()
        assert b[:4]==b'glTF' and len(b)==struct.unpack_from('<I',b,8)[0]
        n=struct.unpack_from('<I',b,12)[0]
        g=self.g=json.loads(b[20:20+n])
        self.d=b[28+n:]
        self.items=[]
        self.spec=[]
        for ob in g['nodes']:
            assert not {'scale','translation','rotation','matrix','children'}.intersection(ob)
            m=g['meshes'][ob['mesh']]
            for p in m['primitives']:
                assert p.get('mode',4)==4
                mat=g['materials'][p['material']]
                self.spec.append((ob['name'],m['name'],mat['name']))
                a=p['attributes']
                self.items.append((self.read(a['POSITION']).astype(float),self.read(p['indices']).reshape(-1,3),a))
        self.spec.sort()
        v=np.vstack([p[0] for p in self.items])
        self.bounds=np.array([v.min(0),v.max(0)])
    def read(self,a):
        r=self.g['accessors'][a]
        v=self.g['bufferViews'][r['bufferView']]
        n={'VEC3':3,'SCALAR':1,'VEC2':2}[r['type']]
        return np.frombuffer(self.d,dtype={5123:'<u2',5126:'<f',5125:'<u4',5121:'B'}[r['componentType']],offset=v.get('byteOffset',0)+r.get('byteOffset',0),count=r['count']*n).reshape(r['count'],n)
    def texture(self):
        g=self.g
        assert len(g['images'])==len(g['textures'])==1
        assert not set(g).intersection({'cameras','skins','animations','extensionsRequired'})
        for mat in g['materials']:
            idx=mat['pbrMetallicRoughness']['baseColorTexture']['index']
            assert g['textures'][idx]['source']==0
        img=g['images'][0]
        assert img['mimeType']=='image/jpeg'
        v=g['bufferViews'][img['bufferView']]
        jpeg=self.d[v['byteOffset']:v['byteOffset']+v['byteLength']]
        assert Image.open(io.BytesIO(jpeg)).size==(1024,1024)
        return jpeg

def shells(F):
    group={}
    for a,b,c in F:
        q=set([a,b,c])
        for i in [a,b,c]:
            if i in group:q.update(group[i])
        for k in q:group[k]=q
    return len({id(v) for v in group.values()})
def dist(p,q):
    return np.linalg.norm(p-q,axis=-1)
def dot(p,q):
    return np.einsum('...i,...i->...',p,q)
def vertex_face(a,b,c,p):
    ab=b-a;ac=c-a;ap=p-a
    n=np.cross(ab,ac)
    s=dot(np.cross(ap,ac),n)
    t=dot(np.cross(ab,ap),n)
    d=dot(n,n)
    return np.where((s>=0)&(t>=0)&(s+t<=d),abs(dot(n,ap))/np.sqrt(d),np.inf)
def edges(a,b,c,d):
    u=b-a;v=d-c;w=a-c
    D=dot(u,u);E=dot(u,v);F=dot(v,v);G=dot(u,w);J=dot(v,w)
    s=np.clip((E*J-F*G)/np.maximum(1.e-24,D*F-E*E),0,1)
    t=np.clip((E*s+J)/F,0,1)
    s=np.clip((E*t-G)/D,0,1)
    return dist(a+u*s[:,None],c+v*t[:,None])
def close_pairs(P,F):
    tri=P[F]
    lo,hi=tri.min(1),tri.max(1)
    order=np.argsort(lo[:,0])
    masks=[]
    for k,i in enumerate(order):
        end=np.searchsorted(lo[order,0],hi[i,0]+.005)
        j=order[k+1:end]
        j=j[np.all((lo[j,1:]<hi[i,1:]+.005)&(hi[j,1:]>lo[i,1:]-.005),axis=1)]
        mask=~np.any(F[i,None,:,None]==F[j,None,:],axis=(1,2))
        masks.extend((i,idx) for idx in j[mask])
    if not masks:return 0
    a,b=np.array(masks).T
    A,B=tri[a],tri[b]
    d=np.full(len(a),np.inf)
    for X,Y in [(A,B),(B,A)]:
        for i in range(3):
            d=np.minimum(d,vertex_face(X[:,0],X[:,1],X[:,2],Y[:,i]))
    for i in range(3):
        for j in range(3):
            d=np.minimum(d,edges(A[:,i],A[:,i-1],B[:,j],B[:,j-1]))
    normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    normals/=np.linalg.norm(normals,axis=1)[:,None]
    cos=dot(normals[a],normals[b])
    bad=np.where((d<.0049999)&(cos>0))[0]
    for i in bad[:3]:
        print('CLOSE',d[i].round(5),cos[i].round(2),A[i].round(4).tolist(),B[i].round(4).tolist())
    return len(bad)
def check(g):
    blocks=[]
    for V,T,a in g.items:
        assert set(a)=={'POSITION','NORMAL','TEXCOORD_0'}
        N=g.read(a['NORMAL'])
        assert np.allclose(np.linalg.norm(N,axis=1),1,atol=.0001)
        uv=g.read(a['TEXCOORD_0'])*1024.
        boxes=np.array([(u+6,v+6,u+w-6,v+h-6) for u,v,w,h in cells.values()])
        mask=(uv[:,None,0]>=boxes[:,0])&(uv[:,None,0]<=boxes[:,2])&(uv[:,None,1]>=boxes[:,1])&(uv[:,None,1]<=boxes[:,3])
        assert np.all(mask.sum(1)==1)
        assert np.all(np.ptp(mask.argmax(1)[T],1)==0)
        A,B,C=uv[T].transpose(1,0,2)
        u=B-A;v=C-A
        area=abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])
        assert np.all(area>.0001)
        blocks.append(V[T])
    tri=np.vstack(blocks)
    P,I=np.unique(tri.reshape(-1,3),axis=0,return_inverse=True)
    F=I.reshape(-1,3)
    e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]])
    assert np.min(dist(P[e[:,0]],P[e[:,1]]))>=.01
    counts=Counter(map(tuple,e))
    assert all(v==1 and counts[j,i]==1 for (i,j),v in counts.items())
    a,b,c=tri.transpose(1,0,2)
    assert dot(a,np.cross(b,c)).sum()>0
    assert np.all(np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-7)
    n=close_pairs(P,F)
    cnt=[shells(V) for V in np.split(F,np.cumsum([len(t) for t in blocks])[:-1])]
    return len(F),shells(F),sum(cnt),n

def run():
    details=[]
    for name,limit in limits.items():
        a=GLB(Path('refs',name+'.glb'))
        b=GLB(Path('out',name+'.glb'))
        assert a.spec==b.spec,(a.spec,b.spec)
        assert b.texture()==Path('tmp/Solstice.jpg').read_bytes()
        tris,n,k,pairs=check(b)
        delta=(np.ptp(b.bounds,axis=0)/np.ptp(a.bounds,axis=0)-1)*100
        print(name,tris,n,k,pairs,delta.round(3))
        assert tris<=limit and n==1 and not pairs
        assert np.max(abs(delta))<=2
        # Approach-side tests are independent of the bounding box test.
        def part(g,key):
            return next(v for ob,(v,t,a) in zip(g.g['nodes'],g.items) if ob['name']==key)
        for g in [a,b]:
            if name=='wall':
                V=part(g,'hard')
                assert np.mean(V[V[:,1]>2.5,2]) < -2.9
            elif name in ['arch','crate','crateGo']:
                assert np.max(part(g,'hard-light')[:,2])<0
            else:
                V=part(g,'hard-light')
                assert V[:,1].max()>2.9
                if name.startswith('ice'):assert V[V[:,1]<2.2,2].mean()<-.29
        details.append((name,tris,n,k,pairs,delta,a.bounds,b.bounds))
    return details

def report(data):
    digest=hashlib.sha256(Path('tmp/Solstice.jpg').read_bytes()).hexdigest()
    lines=['# Snow festival obstacles', '',
           'All eight GLBs embed the same 1024 × 1024 JPEG as their only base colour texture. Repeated motifs reuse UVs. Each painted region has six pixels of edge bleed on each side, leaving 12 pixels between regions.',
           '',f'JPEG SHA-256 `{digest}`','',
           '| Model | Triangles / limit | Loose shells | Parts by material | Names and origin | Largest size change |',
           '|---|---:|---:|---:|---|---:|']
    for name,tris,n,k,pairs,delta,a,b in data:
        lines.append(f'| {name} | {tris} / {limits[name]} | {n} | {k} | Match | {max(abs(delta)):.3f}% |')
    lines+=['','Shells count connected surfaces after welding equal positions across object, UV and normal splits. The parts column counts connected patches before joining material boundaries. Each assembled model is closed with no loose fragments. The build checks intersections in Blender. The file check also searches disjoint triangles for same-facing surfaces closer than 5 mm.',
            '','## Reference comparison','',
            'The check reads both files in each pair. All mesh object, mesh data and material names match. The objects pair `soft` with `wax`, `hard` with `solid` and `hard-light` with `lit_shine`. The last pair uses mesh data `hard.001` and is absent from both walls.',
            '',
            'Every node has identity transforms at (0, 0, 0). The badges and stars face glTF −Z (Blender +Y), as in the originals. The wall runs along Z with its marker at the negative end. Dimensions below use glTF X, Y, Z in metres with Y up. The final column gives percentage changes in span.',
            '','| File | Reference min → max | Export min → max | ΔX / ΔY / ΔZ (%) |','|---|---|---|---|']
    def bound(box):
        return ' → '.join('(' + ', '.join(f'{v:.3f}' for v in p) + ')' for p in box)
    for name,tris,n,k,pairs,delta,a,b in data:
        lines.append(f'| {name} | {bound(a)} | {bound(b)} | ' + ' / '.join(f'{d:+.3f}' for d in delta)+' |')
    lines+=['','## Art review','',
            'The ice reflections still repeat across the six columns. At 40 m the crate’s small brass studs disappear, but the red bar and green disc remain distinct. The two crate backs match the unmarked backs of the originals.',
            '','Run `node blender.mjs make.py` to rebuild the atlas, all models, sheet and checks. The sheet uses emission renders of the reimported files. Its ground shadows are for presentation only.']
    Path('out/notes.md').write_text('\n'.join(lines)+'\n')
if __name__=='__main__':report(run())
