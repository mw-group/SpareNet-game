import numpy as np,glob,json,struct,hashlib,io
from PIL import Image
from pathlib import Path
import forms
def load(name,folder='out'):
    b=Path(folder+'/m5-'+name+'.glb').read_bytes()
    assert struct.unpack_from('<4sII',b)==(b'glTF',2,len(b))
    n=struct.unpack_from('<I',b,12)[0]; j=json.loads(b[20:20+n])
    def view(i):
        v=j['bufferViews'][i];x=28+n+v.get('byteOffset',0)
        return b[x:x+v['byteLength']]
    def get(i):
        a=j['accessors'][i]; d={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]; c=int(a['type'][-1]) if a['type']!='SCALAR' else 1
        return np.frombuffer(view(a['bufferView']),d,count=a['count']*c,offset=a.get('byteOffset',0)).reshape(-1,c)
    p=j['meshes'][0]['primitives'][0];att=p['attributes']
    points=get(att['POSITION'])[:,[0,2,1]]*[1,-1,1]
    if folder=='refs':return points
    assert len(j['meshes'])==len(j['materials'])==len(j['nodes'])==len(j['images'])==len(j['textures'])==1
    assert j['nodes']==[{'name':'hard','mesh':0}] and j['meshes'][0]['name']=='hard' and j['materials'][0]['name']=='set'
    assert set(att)=={'NORMAL','TEXCOORD_0','POSITION'} and 'targets' not in p
    assert np.allclose(np.linalg.norm(get(att['NORMAL']),axis=1),1,atol=.0002)
    uv=get(att['TEXCOORD_0'])*1024
    assert (uv>=0).all() and (uv<=1024).all()
    idx=get(p['indices']).reshape(-1,3)
    im=view(j['images'][0]['bufferView'])
    assert Image.open(io.BytesIO(im)).size==(1024,1024) and im[0:2]==b'\xff\xd8'
    return points,uv,idx,hashlib.sha256(im).hexdigest()
def run():
    imgs=set()
    boxes=json.load(open('tmp/regions.json'))
    for name,limit in forms.limits.items():
        p,u,ix,h=load(name)
        imgs.add(h)
        ref=load(name.replace('-far',''),'refs')
        dims=np.ptp(p,axis=0)/np.ptp(ref,axis=0)-1
        print(name,len(ix),'of',limit,'dim%',(dims*100).round(2))
        assert abs(dims).max()<=.05 and len(ix)<=limit
        a=p[ix];v=u[ix]
        xyz=a[:,1:]-a[:,:1];st=v[:,1:]-v[:,:1]
        area=np.linalg.norm(np.cross(xyz[:,0],xyz[:,1]),axis=1)
        pixels=abs(np.linalg.det(st))
        density=np.sqrt(pixels/np.maximum(area,1e-14))
        assert area.min()>1e-9
        low=density<69.999
        if not name.endswith("-far"):assert not low.any(),(name,density.min())
        names=[]
        for k in np.where(low)[0]:
            cx,cy=v[k].mean(0)
            n=next((n for n,(x,y,w,h) in boxes.items() if x<=cx<=x+w and y<=cy<=y+h),'?')
            names.append(n)
        print(' lowest %4.1f deficient %.2fm²'%(density.min(),area[low].sum()/2),forms.Counter(names))
    assert len(imgs)==1
    assert Image.open('out/sheet.png').width==1600
    for name in ['shelf-far','heap-b-far']:
        p,u,ix,h=load(name)
        vertices,inv=np.unique(p,axis=0,return_inverse=True)
        tri=inv.reshape(-1)[ix]
        edges=forms.Counter((int(i),int(j)) for a,b,c in tri for i,j in ((a,b),(b,c),(c,a)))
        assert all(n==1 and edges[j,i]==1 for (i,j),n in edges.items())
        assert len(vertices)-len(edges)//2+len(tri)==2

    print('shared JPEG SHA256',imgs.pop())
if __name__=='__main__':run()
