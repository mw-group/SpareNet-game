"""Independent validation of shipping GLB buffers. Run with python3 audit.py."""
import json,struct,os,math
from collections import Counter,defaultdict
from layout import charts

def read(path):
    with open(path,'rb') as f:
        data=f.read()
    magic,version,total,n,tag=struct.unpack_from('<4s4I',data)
    assert (magic,version,total,tag)==(b'glTF',2,len(data),0x4e4f534a)
    doc=json.loads(data[20:20+n])
    chunk=data[28+n:]
    def raw(index):
        v=doc['bufferViews'][index]; start=v.get('byteOffset',0)
        return chunk[start:start+v['byteLength']]
    def get(index):
        ac=doc['accessors'][index]
        fmt='<'+str({'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[ac['type']])+{5126:'f',5125:'I',5123:'H',5121:'B'}[ac['componentType']]
        return list(struct.iter_unpack(fmt,raw(ac['bufferView'])))
    return doc,get,raw

def measures(doc,fetch):
    points=[v for m in doc['meshes'] for v in fetch(m['primitives'][0]['attributes']['POSITION'])]
    return tuple(max(c)-min(c) for c in zip(*points))
def clips(doc,fetch):
    return {anim['name']:(anim['channels'],[(s['interpolation'],fetch(s['input']),fetch(s['output'])) for s in anim['samplers']]) for anim in doc['animations']}
def sub(a,b):
    return tuple(x-y for x,y in zip(a,b))
def cross3(a,b):
    return (a[1]*b[2]-b[1]*a[2],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def check(view):
    doc,fetch,raw=read('out/'+('vm' if view else 'w')+'-shotgun-pump.glb')
    dims=measures(doc,fetch)
    print('Dimensions in glTF axes',dims)
    assert len(doc['images'])==3 and len(doc['materials'])==1
    assert 'extensionsUsed' not in doc and 'cameras' not in doc
    images=[raw(im['bufferView']) for im in doc['images']]
    for b in images:
        k=b.index(b'\xff\xc0')
        assert struct.unpack_from('>HH',b,k+5)==(4096,4096)
        k=b.index(b'\xff\xdb')
        assert b[k+5:k+11]==bytes([2,1,1,1,1,1])
    if view:
        ref,orig,_=read('refs/arms-police.glb')
        assert doc['nodes'][:49]==ref['nodes'][:49]
        assert fetch(doc['skins'][0]['inverseBindMatrices'])==orig(ref['skins'][0]['inverseBindMatrices'])
        print('Action sample counts', {a['name']:len(fetch(a['samplers'][0]['input'])) for a in doc['animations']})
        assert len(doc['animations'])==12
    else:
        assert len(doc['meshes'])==len(doc['nodes'])==1 and 'skins' not in doc and 'animations' not in doc
    path='tmp/base'+('' if view else 'W')+'.glb'
    if os.path.exists(path):
        old,base,_=read(path)
        assert all(abs(x/y-1)<.05 for x,y in zip(dims,measures(old,base)))
        if view:
            assert doc['nodes']==old['nodes']
            assert clips(doc,fetch)==clips(old,base)
            print('All bind nodes and animation samples match previous GLB exactly')
    for key,(x,y,w,h) in charts.items():
        assert min(x,y,4096-x-w,4096-y-h)>=16
        for key2,(a1,b1,c1,d1) in charts.items():
            if key!=key2:assert max(x-a1-c1,y-b1-d1,a1-x-w,b1-y-h)>=20
    winding={}
    tri=0
    for mesh in doc['meshes']:
        p=mesh['primitives'][0]
        fields=p['attributes']
        assert set(fields)=={'POSITION','NORMAL','TANGENT','TEXCOORD_0'}|({'JOINTS_0','WEIGHTS_0'} if view else set())
        v,n,t,uv=[fetch(fields[k]) for k in ('POSITION','NORMAL','TANGENT','TEXCOORD_0')]
        for norm,tan in zip(n,t):
            assert abs(math.hypot(*norm)-1)<.001 and abs(math.hypot(*tan[:3])-1)<.001
            assert abs(sum(i*j for i,j in zip(norm,tan)))<.001 and abs(tan[3])==1
        indices=[i for i, in fetch(p['indices'])]
        tri+=len(indices)//3
        edges=Counter()
        facts=defaultdict(list)
        for k in range(0,len(indices),3):
            ix=indices[k:k+3];a,b,c=[v[i] for i in ix]
            for x,y in ((a,b),(b,c),(c,a)):edges[(x,y)]+=1
            area=math.hypot(*cross3(sub(b,a),sub(c,a)))/2
            assert area>1.e-13
            s,u,w=[uv[i] for i in ix]
            z=(u[0]-s[0])*(w[1]-s[1])-(w[0]-s[0])*(u[1]-s[1])
            assert abs(z)>1.e-12
            points=[(u*4096,v*4096) for u,v in (s,u,w)]
            chart=next(key for key,(x,y,dx,dy) in charts.items() if all(x-.01<=u<=x+dx+.01 and y-.01<=v<=y+dy+.01 for u,v in points))
            assert winding.setdefault(chart,z>0)==(z>0)
            if view:
                y0=sum(q[1] for q in (s,u,w))*4096/3
                x0=sum(q[0] for q in (s,u,w))*4096/3
                if y0<1817:key='receiver' if x0>2336 else 'stock'
                elif y0<2930:key='pump' if x0<1424 else 'barrel' if y0<2438 else 'tube'
                else:key='trim'
                facts[key].append((area,abs(z)/2))
        assert all(count==edges[b,a]==1 for (a,b),count in edges.items())
        for key,vals in facts.items():
            if key!='trim':
                sr,uvr=map(sum,zip(*vals));print(key,'average px/cm',round(40.96*math.sqrt(uvr/sr),1))
    print(len(doc['meshes']),'meshes',tri,'triangles, manifold')
    assert tri<=(27500 if view else 7000)
    return images
if __name__=='__main__':
    assert check(True)==check(False)
    print('Shared JPEG streams passed')
