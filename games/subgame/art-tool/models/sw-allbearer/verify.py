"""Read actual GLB channels, reconstruct skins, compare game playback with the IK controls."""
from motion import *
from PIL import Image
import struct,io,json
def quat(q):
    x,y,z,w=np.moveaxis(q,-1,0)
    return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],axis=-1).reshape(*q.shape[:-1],3,3)
def read(path='out/sw-allbearer.glb'):
    raw=open(path,'rb').read()
    l=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+l]);buf=raw[28+l:]
    def view(i):
        f=g['bufferViews'][i];j=f.get('byteOffset',0);return buf[j:j+f['byteLength']]
    def acc(i):
        f=g['accessors'][i]
        return np.frombuffer(view(f['bufferView']),{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[f['componentType']],offset=f.get('byteOffset',0)).reshape(f['count'],-1)
    return g,acc,view
def validate():
    g,acc,view=read()
    assert len(g['materials'])==len(g['images'])==len(g['textures'])==1
    image=Image.open(io.BytesIO(view(g['images'][0]['bufferView'])))
    col=np.array(image.convert('RGB'))
    print(image.format,image.size,'chroma',np.ptp(col,2).max())
    assert image.format=='JPEG' and image.size==(1024,1024) and np.ptp(col,2).max()==0
    nodes=g['nodes'];skin=g['skins'][0];ids=skin['joints'];names=[nodes[j]['name'] for j in ids]
    assert set(names)==set(bones)
    rest=acc(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    assert set(lengths)=={a['name'] for a in g['animations']}
    meshes={}
    for obj in g['meshes']:
        name=obj['name'];m=obj['primitives'][0];d=m['attributes'];assert set(d)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
        tris=acc(m['indices']).reshape(-1,3);P=acc(d['POSITION']);J=acc(d['JOINTS_0']);W=acc(d['WEIGHTS_0']);U=acc(d['TEXCOORD_0'])
        assert ((U>=0)&(U<=1)).all() and np.allclose(W.sum(1),1)
        bweights=np.zeros((len(P),len(ids)))
        for k in range(4):np.add.at(bweights,(np.arange(len(P)),J[:,k]),W[:,k])
        meshes[name]=(P,bweights)
        print(name,len(tris),'tris',len(P),'split verts',len(np.unique(P,axis=0)),'positions',P.min(0).round(3),P.max(0).round(3))
        assert len(tris)<={'body':4300,'hill':1900,'lump':60}[name]
        if name=='lump':assert (bweights[:,names.index('root')]==1).all()
    P,W=meshes['body']
    for anim in g['animations']:
        name=anim['name'];t=lengths[name]
        locs=np.broadcast_to(np.array([n.get('translation',[0,0,0]) for n in nodes]),(t+1,len(nodes),3)).copy()
        rot=np.broadcast_to(np.array([n.get('rotation',[0,0,0,1]) for n in nodes]),(t+1,len(nodes),4)).copy()
        seen=set()
        for chan in anim['channels']:
            i=chan['target']['node'];seen.add(i)
            s=anim['samplers'][chan['sampler']];assert s['interpolation']=='LINEAR'
            times=acc(s['input']).ravel()*30
            keep=abs(times-np.rint(times))<.00005
            assert np.allclose(times[keep],np.arange(t+1))
            vals=acc(s['output'])[keep]
            if chan['target']['path']=='rotation':rot[:,i]=vals
            else:locs[:,i]=vals
        assert seen==set(ids)
        world=np.tile(np.eye(4),(t+1,len(nodes),1,1))
        world[:,:,:3,:3]=quat(rot);world[:,:,:3,3]=locs
        def go(i):
            for j in nodes[i].get('children',[]):
                world[:,j]=world[:,i]@world[:,j];go(j)
        for i in g['scenes'][0]['nodes']:go(i)
        deform=world[:,ids]@rest
        assert np.max(abs(deform[:,names.index('root')]-np.eye(4)))<1e-5
        assert np.max(abs(deform[0]-deform[-1]))<1e-5
        # glTF Y up
        basis=rx(-90)
        ps=[pose(name,i) for i in range(t+1)]
        loc=np.stack([[basis@p.at(n) for n in names] for p in ps]);mat=np.stack([[basis@p.R(n)@basis.T for n in names] for p in ps])
        discrepancy=np.max(abs(world[:,ids][:,:,:3,3]-loc));dr=np.max(abs(deform[:,:,:3,:3]-mat))
        print(name,'max joint error',round(discrepancy,6),round(dr,6))
        assert discrepancy<.00002 and dr<.00002
        def points(P,W):
            return np.einsum('nvij,vj->nvi',np.einsum('njik,vj->nvik',deform[:,:,:3],W,optimize=True),np.column_stack((P,np.ones(len(P)))))
        posepts=points(P,W);hp=points(*meshes['hill'])
        print('  height',round(posepts[:,:,1].max(),3),round(hp[:,:,1].max(),3),'min ground',round(posepts[:,:,1].min(),4),'hill centre Z range',round(np.ptp(world[:,ids[names.index('hill')],1,3]),4))
        assert posepts[:,:,1].min()>-.005
        if name in ['crawls','treads3']:assert hp[:,:,1].max()<=2.4
        for k in ps[0].contact:
            mask=np.array([p.contact[k] for p in ps])
            if not mask.any():continue
            s=k[-1];b=[k] if k.startswith('foot') else [k,'fingers'+s,'fingers2'+s,'thumb'+s]
            verts=np.where(W[:,[names.index(i) for i in b]].sum(1)>.9999)[0]
            bottom=posepts[:,verts,1].min(1)
            active=mask[1:]&mask[:-1]
            ds=np.diff(posepts[:,verts],axis=0)[active]+Z*speeds.get(name,0)/30
            err=np.abs(ds).max()
            print(' ',k,'slip mm/frame',round(float(err)*1000,4),'contact Z',bottom[mask].round(4).max())
            assert err<.001
if __name__=='__main__':validate()
