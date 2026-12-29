"""Read-only GLB round-trip test and screen audit. Pure numpy and Pillow."""
import json,struct
from pathlib import Path
from io import BytesIO
from PIL import Image,ImageDraw
import numpy as np
def mat(t,q):
    x,y,z,w=q
    v=np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),t[0]],
           [2*(x*y+w*z),1-2*(z*z+x*x),2*(y*z-w*x),t[1]],
           [2*(x*z-w*y),2*(y*z+w*x),1-2*(y*y+x*x),t[2]],[0,0,0,1]])
    return v
def check(name):
    src=Path('out/'+name+'.glb').read_bytes()
    tag,ver,size,n,j=struct.unpack_from('<4s4I',src)
    assert size==len(src) and ver==2 and tag==b'glTF' and j==0x4e4f534a
    model=json.loads(src[20:20+n])
    blob=src[28+n:]
    assert len(blob)==model['buffers'][0]['byteLength']
    def raw(i):
        a=model['bufferViews'][i]
        return blob[a['byteOffset']:a['byteOffset']+a['byteLength']]
    def array(i):
        a=model['accessors'][i]
        out=np.frombuffer(raw(a['bufferView']),dtype={5126:'f',5123:'H',5121:'B'}[a['componentType']]).reshape(a['count'],-1)
        assert np.isfinite(out).all()
        return out
    assert len(model['images'])==3 and len(model['materials'])==1
    mat0=model['materials'][0]
    assert mat0['normalTexture']['index']==1 and mat0['occlusionTexture']['index']==mat0['pbrMetallicRoughness']['metallicRoughnessTexture']['index']==2
    tex=tuple(raw(i['bufferView']) for i in model['images'])
    for bits in tex:
        im=Image.open(BytesIO(bits))
        assert im.format=='JPEG' and im.size==(4096,4096)
    meshdata=[];total=0;shells=0;maxwt=0;problem=0
    for obj in model['meshes']:
        p=obj['primitives'][0]
        if name.startswith('vm'):assert obj['name'].startswith('gun-')
        a={k:array(i) for k,i in p['attributes'].items()}
        assert 'COLOR_0' not in a and np.abs(np.linalg.norm(a['NORMAL'],axis=1)-1).max()<.0001
        assert np.max(np.abs(np.linalg.norm(a['TANGENT'][:,:3],axis=1)-1))<.0001,obj['name']
        assert set(np.unique(a['TANGENT'][:,3])).issubset({-1.,1.})
        assert np.abs((a['TANGENT'][:,:3]*a['NORMAL']).sum(1)).max()<.0001
        pos=a['POSITION']
        idx=array(p['indices']).reshape(-1,3)
        assert np.isfinite(pos).all() and idx.max()<len(pos)
        if 'JOINTS_0' in a:
            assert a['WEIGHTS_0'].shape[1]<=4
            assert np.max(np.abs(a['WEIGHTS_0'].sum(1)-1))<1e-5
            assert a['JOINTS_0'].max()<len(model['skins'][0]['joints'])
            maxwt=max(maxwt,int((a['WEIGHTS_0']!=0).sum(axis=1).max()))
        uv=a['TEXCOORD_0'][idx]
        assert uv.min()>=0 and uv.max()<=1
        d1=uv[:,1]-uv[:,0];d2=uv[:,2]-uv[:,0]
        assert np.abs(d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]).min()>0,obj['name']
        # UV seams split GPU vertices. Reconnect by position per object.
        points,inv=np.unique(pos,axis=0,return_inverse=True)
        ids=inv.flatten()[idx];adj=[set() for pt in points]
        for t in ids:
            for v in t:adj[v].update(t)
        edges=np.concatenate([ids[:,[0,1]],ids[:,[1,2]],ids[:,[2,0]]])
        assert np.all(np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2),obj['name']
        todo=set(range(len(points)))
        while todo:
            stack=[todo.pop()];group=set(stack)
            while stack:
                for v in adj[stack.pop()]:
                    if v in todo:group.add(v);todo.remove(v);stack.append(v)
            shell=points[ids[np.isin(ids[:,0],list(group))]].astype(float)
            volume=(np.cross(shell[:,1],shell[:,2])*shell[:,0]).sum()/6
            assert volume>0,(obj['name'],volume)
            shells+=1
        ds=pos[idx[:,1:]]-pos[idx[:,0:1]]
        assert np.linalg.norm(np.cross(ds[:,0],ds[:,1]),axis=1).min()>1e-12
        meshdata.append((a,idx));total+=len(idx)
    legacy=Path('out-low/'+name+'.glb')
    if legacy.exists():
        old=legacy.read_bytes()
        nb=struct.unpack_from('<I',old,12)[0]
        doc=json.loads(old[20:20+nb])
        def previous(idx):
            ac=doc['accessors'][idx]
            view=doc['bufferViews'][ac['bufferView']]
            offset=28+nb+view['byteOffset']
            return np.frombuffer(old[offset:offset+view['byteLength']],dtype='f').reshape(ac['count'],-1)
        assert [x['name'] for x in model['meshes']]==[x['name'] for x in doc['meshes']]
        oldPos=np.vstack([previous(m['primitives'][0]['attributes']['POSITION']) for m in doc['meshes']])
        newPos=np.vstack([a['POSITION'] for a,idx in meshdata])
        ratio=np.ptp(newPos,0)/np.ptp(oldPos,0)
        print(name,'size relative to original',ratio)
        assert np.max(abs(ratio-1))<.05
        if doc.get('skins'):
            assert model['nodes'][:49]==doc['nodes'][:49]
            assert np.array_equal(array(model['skins'][0]['inverseBindMatrices']),previous(doc['skins'][0]['inverseBindMatrices']))
            for a,b in zip(model.get('animations',[]),doc.get('animations',[])):
                assert a['name']==b['name'] and a['channels']==b['channels']
                for x,y in zip(a['samplers'],b['samplers']):
                    for k in ('input','output'):assert np.array_equal(array(x[k]),previous(y[k])),a['name']
    print(name,total,'triangles',shells,'connected shells',maxwt,'max weights')
    if name.startswith('w-'):
        assert len(meshdata)==1 and 'skins' not in model and total<=7000
        print('World extents',np.ptp(pos,axis=0))
        return tex
    assert total<=(32500 if name.startswith('vm-') else 26000)
    bones=[model['nodes'][i] for i in model['skins'][0]['joints']]
    assert len(bones)==49
    ib=array(model['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    motions={}
    if name.startswith('arms'):assert not model.get('animations')
    else:
        parents={c:i for i,n in enumerate(bones) for c in n.get('children',[])}
        endpoints={}
        for anim in model['animations']:
            chans={};times=None
            for ch in anim['channels']:
                sampler=anim['samplers'][ch['sampler']]
                times=array(sampler['input']).ravel()
                chans[ch['target']['node'],ch['target']['path']]=array(sampler['output'])
            assert abs(np.diff(times)*30-1).max()<1e-4
            frames=[]
            for k,_ in enumerate(times):
                glob=[]
                for i,b in enumerate(bones):
                    t=chans[i,'translation'][k];q=chans[i,'rotation'][k]
                    assert abs(q@q-1)<1e-5
                    g=mat(t,q)
                    if i in parents:g=glob[parents[i]]@g
                    glob.append(g)
                frames.append(np.stack(glob)@ib)
            for index in (0,-1):
                endpoints[anim['name'],index]=np.hstack([chans[j,path][index] for j in range(len(bones))
                                                         for path in ('translation','rotation')])
            motions[anim['name']]=frames
        assert len(motions)==11
        assert np.max(np.abs(motions['idle'][0]-np.eye(4)))<1e-5
        # Compare every local joint sample at the actual clip boundaries.
        # Other actions still begin and end in hip idle.
        hip=endpoints['idle',0]
        aimed=endpoints['aim-idle',0]
        low=endpoints['draw',0]
        for (name,index),sample in endpoints.items():
            if (name,index) in [('draw',0),('away',-1)]:ref=low
            elif name in ('aim-idle','aim-fire') or (name,index)==('aim-in',-1):ref=aimed
            else:ref=hip
            if name.startswith('aim') or name in ('draw','away'):
                assert np.array_equal(sample,ref),(name,index)
            else:assert np.allclose(sample,ref,atol=1e-6,rtol=0),(name,index)
        # Both sights should stay along the camera axis through the idle loop.
        for part in ('gun-aperture','gun-foresight'):
            j=next(i for i,m in enumerate(model['meshes']) if m['name']==part)
            p=meshdata[j][0]['POSITION']
            frames=np.array(motions['aim-idle'])[:,meshdata[j][0]['JOINTS_0'][0,0]]
            xyz=p@frames[:,:3,:3].transpose(0,2,1)+frames[:,None,:3,3]
            mid=(xyz[:,:,0].min(1)+xyz[:,:,0].max(1))*.5
            # Highest vertex of the 11 mm radius ring and tip of the centre post.
            if part=='gun-aperture':height=xyz[:,:,1].max(1)-.011
            else:height=np.where(np.abs(xyz[:,:,0])<.003,xyz[:,:,1],-1).max(1)
            assert np.max(np.abs([mid[0],height[0]]))<1e-5,part
            assert np.max(np.abs([mid,height]))<.0005,part
        # Check the hand against the moving handle, independent of the gun's
        # movement in the view. Joint pivots are in metres.
        ids={b['name']:j for j,b in enumerate(bones)}
        stroke=np.stack(motions['reload-empty'][62:69])@np.linalg.inv(ib)
        def joint(name):return stroke[:,ids[name]]
        def point(name):return joint(name)[:,:3,3]
        travel=(np.linalg.inv(joint('gun'))@joint('lever'))[:,:3,3]
        assert abs(np.linalg.norm(travel[-1]-travel[0])-.064)<1e-5
        tip=np.linalg.inv(joint('lever'))@joint('index3.L')
        assert np.max(np.abs(tip-tip[0]))<1e-5
        fore=point('hand.L')-point('fore.L')
        palm=point('middle1.L')-point('hand.L')
        cos=(fore*palm).sum(1)/(np.linalg.norm(fore,axis=1)*np.linalg.norm(palm,axis=1))
        assert cos.min()>np.cos(np.radians(25))
        print('Transitions match. Charging wrist bend %.1f–%.1f degrees.'%
              tuple(np.degrees(np.arccos([cos.max(),cos.min()]))))
    return tex,bones,ib,meshdata,motions
def screen(mesh,motions):
    allp=[];idx=[];groups=[];wts=[];caps=[]
    for attrib,tris in mesh:
        p=attrib['POSITION']
        base=sum(map(len,allp))
        if np.min(p[:,2])<0:
            caps.extend([i+base for i in np.where(p[:,2]<.005)[0]])
        idx.append(tris.astype(int)+base);allp.append(p)
        groups.append(attrib['JOINTS_0']);wts.append(attrib['WEIGHTS_0'])
    ids=np.vstack(groups);wt=np.vstack(wts)
    p=np.vstack(allp)
    tris=np.vstack(idx)
    size=(320,180)
    ful=90/np.tan(np.radians(32.5))
    assert len(caps)>0
    for name,frames in motions.items():
        frac=[]
        for i,frame in enumerate(frames):
            xyz=np.zeros_like(p)
            for j in range(4):
                m=frame[ids[:,j]]
                xyz+=(np.einsum('ijk,ik->ij',m[:,:3,:3],p)+m[:,:3,3])*wt[:,j:j+1]
            if (name,i) in [('draw',0),('away',len(frames)-1)]:
                # All vertices strictly below the bottom frustum plane,
                # including the sleeves and any geometry behind the camera.
                high=(xyz[:,1]+np.tan(np.radians(32.5))*xyz[:,2]).max()
                assert high<0,(name,i,high)
            uv=np.array((160,90))-ful*xyz[:,:2]/np.maximum(.003,xyz[:,2:])
            assert not (((uv[caps]>0)&(uv[caps]<size)).all(1)).any()
            pts=uv[tris]; sel=((pts.max(1)>=0)&(pts.min(1)<size)).all(1)
            im=Image.new('L',size)
            draw=ImageDraw.Draw(im)
            for coords in pts[sel].reshape(-1,6).tolist():draw.polygon(coords,fill=1)
            frac.append(np.mean(np.asarray(im)))
        if name=='draw':assert frac[0]==0 and frac[-1]>0
        if name=='away':assert frac[0]>0 and frac[-1]==0
        assert max(frac)<1/3
        print('%11s %3d frames, peak coverage %5.2f%% at %d'%(name,len(frames),100*max(frac),np.argmax(frac)))
if __name__=='__main__':
    gun,bones,bind,vm,actions=check('vm-rifle-carbine')
    assert check('w-rifle-carbine')==gun
    a,b,c,cop,_=check('arms-police')
    d,e,f,rob,_=check('arms-robber')
    assert b==bones==e and np.array_equal(bind,c) and np.array_equal(bind,f) and a==d
    screen(vm+cop,actions)
    screen(vm+rob,actions)
