"""Read back exported files from disk, check topology, UVs, image and triangle limits."""
from models import spec
from pathlib import Path
from collections import Counter
import numpy as np,struct,json,sys
jpeg=Path('tmp/Linden.jpg').read_bytes()
def test(k):
    data=Path('out/np-'+k+'.glb').read_bytes()
    magic,version,n,hl,tag=struct.unpack('<4sIIII',data[:20])
    assert magic==b'glTF' and version==2 and len(data)==n
    gl=json.loads(data[20:20+hl]);buf=data[28+hl:]
    def by(i):
        d=gl['bufferViews'][i]
        return buf[d['byteOffset']:d['byteOffset']+d['byteLength']]
    assert by(0)==jpeg and len(gl['images'])==1
    def get(i):
        a=gl['accessors'][i]
        return np.frombuffer(by(a['bufferView']),dtype=np.uint16 if a['componentType']==5123 else 'f').reshape(a['count'],-1)
    expected={'np-'+k}|set({'clock':['hour','minute'],'lamp':['shade'],'phone':['receiver']}.get(k,[]))
    assert {node['name'] for node in gl['nodes']}==expected
    assert {me['name'] for me in gl['meshes']}==expected
    assert 'cameras' not in gl and 'animations' not in gl and 'skins' not in gl
    assert set(gl["extensionsUsed"])=={"KHR_materials_unlit"}
    assert len(gl['materials'])==1 and 'KHR_materials_unlit' in gl['materials'][0]['extensions']
    v=[];c=[];norm=[]
    for node in gl['nodes']:
        assert not any(a in node for a in ('scale','rotation','matrix'))
        for p in gl['meshes'][node['mesh']]['primitives']:
            a=p['attributes']
            assert set(a)==set(['POSITION','NORMAL','TEXCOORD_0'])
            f=get(p['indices']).reshape(-1,3)
            t=get(a['POSITION']).astype('d')+node.get('translation',[0,0,0])
            if node['name'] in ('hour','minute'):
                assert abs(t[t[:,1].argmax(),0])<.009 and t[:,1].max()>node['translation'][1]+.09
            v.extend(t[f][:,:,[0,2,1]]*[1,-1,1])
            c.extend(get(a['TEXCOORD_0'])[f]);norm.extend(get(a['NORMAL'])[f])
    v=np.array(v);c=np.array(c)
    lo=v.min((0,1));hi=v.max((0,1))
    assert np.allclose(hi-lo,spec[k][:3],atol=.00001) and len(v)<=spec[k][3]
    if k=='keys': assert abs(hi[1])<1e-6 and abs(hi[2]+lo[2])<1e-6
    else: assert abs(lo[2])<1e-6 and np.linalg.norm((hi+lo)[:2])<1e-5
    assert c.min()>0 and c.max()<1 and np.allclose(np.linalg.norm(norm,axis=2),1,atol=.001)
    area=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=-1)
    uv=np.abs(np.linalg.det(c[:,1:]-c[:,0:1]))
    # Check proper segment/triangle crossings without counting intentional shared edges.
    L=v.min(1);H=v.max(1)
    g=np.all((L[:,None,:]<=H[None,:,:])&(H[:,None,:]>=L[None,:,:]),axis=2)
    i,j=np.where(g)
    a,b,d=v[j].transpose(1,0,2)
    e=b-a;f=d-a
    coll=set()
    for o in range(3):
        r=v[i,o];h=v[i,(o+1)%3]-r
        p=np.cross(h,f);det=(e*p).sum(1)
        inv=np.where(abs(det)>1e-11,1/np.where(det==0,1,det),0)
        s=r-a;u=inv*(s*p).sum(1);q=np.cross(s,e);w=inv*(h*q).sum(1);t=inv*(f*q).sum(1)
        hit=(t>.0001)&(t<.9999)&(u>.0001)&(w>.0001)&(u+w<.9999)
        coll.update(tuple(sorted((a,b))) for a,b in zip(i[hit].tolist(),j[hit].tolist()))
    print('%-8s %3d tris, %d crossing pairs, %d zero area, %d collapsed UV'%(k,len(v),len(coll),sum(area<1e-10),sum(uv<1e-10)))
    if len(sys.argv)>1:
        print('sample pairs',sorted(coll)[:30])
        for p,q in sorted(coll)[:5]:print(p,q,v[p].mean(0).round(4),v[q].mean(0).round(4))
        if sum(uv<1e-10)>0: print('uv',v[uv<1e-10][:5].round(4))
    assert not coll and min(area)>1e-10 and min(uv)>1e-10, k
    return v
if __name__=='__main__':
    for k in sys.argv[1:] or list(spec):
        if Path('out/np-'+k+'.glb').exists():test(k)
