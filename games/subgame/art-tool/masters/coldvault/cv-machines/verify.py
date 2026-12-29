"""Independent GLB decoder. python3 verify.py uses only the standard library."""
import struct, json, math, hashlib, ast
from pathlib import Path
from collections import defaultdict
tiles=ast.literal_eval(Path('enamel.py').read_text().split('tiles=')[1].split('pad=')[0])
def read(f):
    data=f.read_bytes()
    h,ver,len0,jlen,jtype=struct.unpack_from('<4sIIII',data)
    assert len0==len(data) and h==b'glTF' and jtype==0x4e4f534a
    doc=json.loads(data[20:20+jlen])
    blob=memoryview(data)[28+jlen:]
    def buf(i):
        v=doc['bufferViews'][i]
        j=v.get('byteOffset',0)
        return blob[j:j+v['byteLength']]
    def acc(i):
        return list(struct.iter_unpack('<'+{'VEC3':'3f','VEC4':'4f','VEC2':'2f','SCALAR':'H'}[doc['accessors'][i]['type']],buf(doc['accessors'][i]['bufferView'])))
    return doc,buf,acc
def area(a,b,c):
    e=[y-x for x,y in zip(a,b)]
    f=[y-x for x,y in zip(a,c)]
    if len(a)==2:return .5*abs(e[0]*f[1]-f[0]*e[1])
    return .5*math.sqrt(sum((e[i]*f[i-1]-f[i]*e[i-1])**2 for i in range(3)))
def size(doc):
    d=[doc['accessors'][x['primitives'][0]['attributes']['POSITION']] for x in doc['meshes']]
    return [min(x['min'][i] for x in d) for i in range(3)],[max(x['max'][i] for x in d) for i in range(3)]
bits=None
for file in sorted(Path('out').glob('*.glb')):
    doc,buf,acc=read(file)
    old,_,_=read(Path('out-low')/file.name)
    for k in ['nodes','scenes','animations','skins']:
        assert doc.get(k)==old.get(k)
    for a,b in zip(size(doc),size(old)):
        for i in range(3):
            assert abs(a[i]-b[i])<.05*(size(old)[1][i]-size(old)[0][i])
    same=[]
    assert len(doc['images'])==3
    for item in doc['images']:
        d=bytes(buf(item['bufferView']))
        assert item['mimeType']=='image/jpeg' and d[:2]==b'\xff\xd8'
        assert d[d.index(b'NeoGeo')+9]==95
        assert struct.unpack_from('>HH',d,d.index(b'\xff\xc0')+5)==(4096,4096)
        same.append(hashlib.sha256(d).hexdigest())
    if bits==None:bits=same
    assert same==bits
    stats=defaultdict(list)
    total=small=0;minimum=1.e5;count=0
    for mesh in doc['meshes']:
        p=mesh['primitives'][0]
        assert 'extensions' not in p and set(p['attributes'])=={'POSITION','TEXCOORD_0','NORMAL','TANGENT'}
        pos,uv,nrm,tg=[acc(p['attributes'][k]) for k in ['POSITION','TEXCOORD_0','NORMAL','TANGENT']]
        assert all(abs(sum(x*y for x,y in zip(a,b)))<.001 and abs(b[3])==1 for a,b in zip(nrm,tg))
        tri=[k[0] for k in acc(p['indices'])]
        count+=len(tri)//3
        for i in range(0,len(tri),3):
            face=tri[i:i+3]
            sa=area(*(pos[k] for k in face));du=area(*(uv[k] for k in face))
            total+=sa
            d=math.sqrt(du/sa)*40.96
            minimum=min(d,minimum)
            if d>=12:continue
            small+=sa
            u,v=[sum(uv[k][j]*4096 for k in face)/3 for j in range(2)]
            mat=next(t for t,(x,y,w,h) in tiles.items() if x<u<x+w and y<v<y+h)
            stats[mat].append((sa,d,face))
    print(file.stem,count,'triangles, min %.3f px/cm'%minimum)
    assert small==0,(file.name,stats.keys(),small)
print('Atlas hashes',bits)
