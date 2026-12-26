"""Independent checks on the delivery files. Run with python3 assess.py."""
import numpy as np,json,struct,hashlib,math
from pathlib import Path
from PIL import Image, ImageDraw
from stone import metric
def read(name):
    data=Path('out/'+name+'.glb').read_bytes()
    jl,=struct.unpack_from('<I',data,12)
    g=json.loads(data[20:20+jl])
    binary=data[28+jl:]
    def view(i):
        v=g['bufferViews'][i]
        return binary[v.get('byteOffset',0):][:v['byteLength']]
    def array(i):
        a=g['accessors'][i]
        c={5123:'u2',5125:'u4',5126:'f'}[a['componentType']]
        return np.frombuffer(view(a['bufferView']),c,offset=a.get('byteOffset',0)).reshape(a['count'],-1)
    p=g['meshes'][0]['primitives'][0]
    assert len(g["nodes"])==len(g["meshes"])==len(g["materials"])==len(g['images'])==1
    assert g['materials'][0]['name']=='set' and g['meshes'][0]['name']=='hard'
    assert not any(x in g for x in ['animations','cameras','skins'])
    assert not set(g['nodes'][0]).intersection({'translation','rotation','scale','matrix'})
    assert set(p['attributes'])=={'NORMAL','POSITION','TEXCOORD_0'}
    tex=view(g['images'][0]['bufferView'])
    assert Path('refs/gate.jpg').read_bytes()==tex
    print(name,'JPEG sha256',hashlib.sha256(tex).hexdigest())
    idx=array(p['indices']).reshape(-1,3)
    v=array(p['attributes']['POSITION'])[idx].astype('d')
    uv=array(p['attributes']['TEXCOORD_0'])[idx].astype('d')*1024
    m=np.array([metric(a,b) for a,b in zip(v,uv)])
    density=np.sqrt(m.prod(1))
    print(len(v),'tri','bounds (X,up,projection)',v.min((0,1)),v.max((0,1)),
          'pixels/m %.1f-%.1f'%(density.min(),density.max()),'stretch %.3f'%(m[:,0]/m[:,1]).max())
    return v
def overlap(A,B,n=110):
    def project(a,e):
        sa,ca=math.sin(math.radians(a)),math.cos(math.radians(a))
        se,ce=math.sin(math.radians(e)),math.cos(math.radians(e))
        rot=np.array([[ca,-se*sa],[0,ce],[-sa,-se*ca]])*n
        def mask(t):
            x=Image.new('1',(n*10,n*28))
            d=ImageDraw.Draw(x)
            for tri in t@rot+np.array([n*5,n*14]):
                d.polygon(tri.ravel().tolist(),fill=1)
            return np.array(x)
        a,b=mask(A),mask(B)
        return (a&b).sum()/(a|b).sum()
    for e in (0,10,-10,30,60,90):
        data=[(a,project(a,e)) for a in sorted(set(range(0,180,10))|{85,88,89,91,92,95})]
        print(e,'min',min(data,key=lambda a:a[1]),'   ', ' '.join(str(int(round(i[1]*100))) for i in data))
if __name__=='__main__':
    for name in ['sw-buttress','sw-buttress-high','sw-breach']:
        a=read(name);b=read(name+'-far')
        overlap(a,b)
