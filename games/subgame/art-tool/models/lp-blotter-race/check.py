from glb import *
import collections,hashlib,io,math
from PIL import Image
from layout import table
from spacing import parallel_hits
def audit(n):
    pa='out/'+n+'.glb';pr='refs/'+n+'.glb'
    g,b=data(pa);gr,_=data(pr)
    assert g['nodes']==gr['nodes']
    def labels(g):
        return [(m['name'],[g['materials'][p['material']]['name'] for p in m['primitives']]) for m in g['meshes']]
    assert labels(g)==labels(gr)
    assert len(g['images'])==len(g['textures'])==1
    assert not any(a in g for a in ('animations','cameras','skins'))
    assert g['extensionsUsed']==['KHR_materials_unlit']
    im=g['bufferViews'][g['images'][0]['bufferView']]
    img=b[im['byteOffset']:im['byteOffset']+im['byteLength']]
    assert img==Path('tmp/atlas.jpg').read_bytes()
    jpeg=Image.open(io.BytesIO(img))
    assert jpeg.size==(1024,1024) and jpeg.format=='JPEG'
    tri=0;shells=0;boxes=[];diff=0
    pts=[];faces=[]
    for key,(v,f,uv) in read(pa).items():
        r=read(pr)[key][0]
        for k in range(3):
            for op in [min,max]:
                diff=max(diff,abs(op(r[:,k])-op(v[:,k])))
        assert diff<.00005
        boxes.append((v.min(0),v.max(0)))
        idx=next(t['mesh'] for t in g['nodes'] if t['name']==key)
        p=g['meshes'][idx]['primitives'][0]
        assert g['materials'][p['material']]['pbrMetallicRoughness']['baseColorTexture']['index']==0
        attrs=p['attributes']
        assert set(attrs)=={'NORMAL','POSITION','TEXCOORD_0'}
        no=attr(g,b,attrs['NORMAL'])
        assert np.all(np.abs(np.linalg.norm(no,axis=1)-1)<.0001)
        assert uv.min()>0 and uv.max()<1
        assert np.all(np.isfinite(v))
        faces.extend(f.astype(int)+len(pts))
        pts.extend(v)
        tri+=len(f)
        # Collapse the glTF splits along UV seams before counting connected components
        xyz,ix=np.unique(v,axis=0,return_inverse=True)
        ids=ix.reshape(-1)[f]
        edge=collections.Counter((int(a),int(b)) for face in ids for a,b in zip(face,np.roll(face,-1)))
        assert all(a!=b and w==edge[b,a]==1 for (a,b),w in edge.items())
        adj=[set() for _ in xyz]
        for i,j in edge:adj[i].add(j)
        todo=set(range(len(xyz)))
        while todo:
            part={todo.pop()};q=list(part)
            while q:
                nb=adj[q.pop()]-part
                q.extend(nb);part|=nb
            todo-=part
            shells+=1
            a1,b1,c1=xyz[ids[np.isin(ids[:,0],list(part))]].astype(float).transpose((1,0,2))
            vol=(np.cross(a1,b1)*c1).sum()/6
            assert vol>0,(n,key,vol)
        a,b2,c=v[f].astype(float).transpose((1,0,2))
        area=np.linalg.norm(np.cross(a-b2,c-b2),axis=-1)
        assert area.min()>1.e-7
        l=np.linalg.norm(v[f]-np.roll(v[f],1,axis=1),axis=2)
        assert l.min()>.01
        u=uv[f].astype(float)*1024
        q=u[:,1:]-u[:,0:1]
        uv_area=abs(q[:,0,0]*q[:,1,1]-q[:,1,0]*q[:,0,1])
        # Every face must stay in a single padded rectangle
        assigned=np.zeros(len(f),dtype=int)
        for x,y,w,h,t in table.values():
            if t:h,w=w,h
            assigned+=((u>=(x,y))&(u<=(x+w,y+h))).all(axis=(1,2))
        assert assigned.min()==assigned.max()==1
        print(n,key,len(f),'shell count',shells,'edge min',round(l.min(),4),'altitude min',round(min(area/l.max(1)),5),'nullUV',sum(uv_area<1.e-5),'bounds',diff)
        assert uv_area.min()>1.e-5 and (area/l.max(1)).min()>.01,n
    assert not parallel_hits(np.array(pts),np.array(faces)), n
    assert tri<=limits[n]
    return tri,shells,boxes,diff,labels(g)
if __name__=='__main__':
    for n in names:audit(n)
