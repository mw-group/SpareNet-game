from rig import *
from PIL import Image
import io
vm=Reader('out/vm-pistol-old.glb');w=Reader('out/w-pistol-old.glb')
assert vm.j['nodes'][:49]==nodes
assert vm.j['skins']==arms.j['skins'] and np.array_equal(vm.acc(0),arms.acc(0))
assert len(w.j['nodes'])==len(w.j['meshes'])==1 and 'skins' not in w.j
for k in range(3):
    a,b=[r.raw(r.j['images'][k]['bufferView']) for r in (vm,w)]
    assert a==b and Image.open(io.BytesIO(a)).size==(4096,4096)
print('Identical 4K images and matching skeleton verified')
def shelltest(r):
    count=0;ns=0
    for i,src in enumerate(r.j['meshes']):
        a=mesh(r,i);p=a['POSITION'];f=a['tris'];uv=a['TEXCOORD_0'];count+=len(f)
        if r==vm:
            assert np.all(a['WEIGHTS_0'].sum(1)==1) and src['name'].startswith('gun-')
        assert np.isfinite(p).all() and uv.min()>=0 and uv.max()<=1 and np.allclose(np.linalg.norm(a['NORMAL'],axis=1),1)
        xx,inds=np.unique(p,axis=0,return_inverse=True)
        f=inds.reshape(-1)[f];e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
        uniq,c=np.unique(np.sort(e,axis=1),axis=0,return_counts=True)
        assert np.all(c==2) and len(e)==len(np.unique(e,axis=0)) and not (e[:,0]==e[:,1]).any()
        adj=[[] for _ in xx]
        for u,v in e:adj[u].append(v)
        done=set()
        for k in range(len(xx)):
            if k in done:continue
            done.add(k);group=[k];ns+=1
            for j in group:
                for x in adj[j]:
                    if x not in done:done.add(x);group.append(x)
    print(count,'triangles,',ns,'closed shells')
    assert count<=(22500 if r==vm else 7000)
shelltest(vm);shelltest(w)
def decode(a):
    n=clips[a['name']];frames=np.tile(np.eye(4),(n+1,49,1,1))
    for ch in a['channels']:
        s=a['samplers'][ch['sampler']];idx=ch['target']['node'];v=vm.acc(s['output'])
        assert np.allclose(vm.acc(s['input']).ravel(),np.arange(n+1)/30)
        if v.shape[-1]==4:frames[:,idx,:3,:3]=np.array([rotation(q) for q in v])
        else:frames[:,idx,:3,3]=v*1000
    frames[:,0]=mat(R0.T)@frames[:,0]
    for i in range(1,49):frames[:,i]=frames[:,parents[i]]@frames[:,i]
    return frames
def on_screen(p):
    h=p[:,1]*math.tan(math.radians(32.5));return (h>0)&(np.abs(p[:,0])<h*16/9)&(np.abs(p[:,2])<h)
frames={a['name']:decode(a) for a in vm.j['animations']}
assert set(frames)==set(clips)
idle=frames['idle'][0];aim=frames['aim-idle'][0]
ar=[mesh(arms,i) for i in (0,1)]
gun=[mesh(vm,i) for i in range(len(vm.j['meshes']))]
def cap(i):
    a=ar[i];j0=2+i*18
    pos=(a['POSITION']@H-home[j0,:3,3])@home[j0,:3,:3]
    return (pos[:,1]<15)&(a['WEIGHTS_0']*(a['JOINTS_0']==j0)).sum(1).astype(bool)
for name,Fc in frames.items():
    start=aim if name in ('aim-idle','aim-fire') else idle
    end=aim if name.startswith('aim-') else idle
    if name!='draw':assert np.allclose(Fc[0],start,atol=.001),name+'start'
    if name!='away':assert np.allclose(Fc[-1],end,atol=.001),name+'end'
    for i,a in enumerate(ar):
        j=2+i*18
        p=a['POSITION'][cap(i)]@H
        m=Fc[:,j]@inv(home[j])
        assert not on_screen((p@m[:,:3,:3].transpose(0,2,1)+m[:,None,:3,3]).reshape(-1,3)).any()
    for i in [2,3,20,21]:
        print(i,round(float(np.linalg.norm(Fc[:,i,:3,3]-Fc[:,i+1,:3,3],axis=1).max()),1),end=' ')
    print(name)
    if name in ('draw','away'):
        for a in gun+ar:
            p=skin(a,Fc[0 if name=='draw' else -1])[0]
            if on_screen(p).any():print(name,'onscreen',on_screen(p).sum())
print('Markers', (inv(idle[38])@idle[47:])[:,:3,3].round(2))
def framing():
    # Project every keyed pose into the requested 16:9 view. Count covered pixels
    # on a reduced mask including both sleeves and the weapon.
    from PIL import ImageDraw
    def project(p):
        z=p[:,1]
        return np.stack([160+141.270*p[:,0]/np.maximum(1,z),90-141.270*p[:,2]/np.maximum(1,z)],1)
    maximum=(0,None,None)
    for clip,anim in frames.items():
        arr=[]
        for t,m in enumerate(anim):
            for j in (2,3,20,21):
                length=np.linalg.norm(m[j+1,:3,3]-m[j,:3,3])
                assert abs(length-np.linalg.norm(local[j+1,:3,3]))<.05
            view=Image.new('L',(320,180))
            for a in gun+ar:
                p=skin(a,m)[0];vis=on_screen(p)
                if not vis.any():continue
                if (clip=='draw' and t==0) or (clip=='away' and t==len(anim)-1):raise RuntimeError('Draw / stow endpoint visible')
                v=project(p[vis]);pts=np.unique(np.round(v).astype(int),axis=0)
                # Use the conservative hull of each visible component
                def turn(a,b,c):
                    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
                hull=[]
                for line in (pts.tolist(),pts[::-1].tolist()):
                    side=[]
                    for q in line:
                        while len(side)>1 and turn(side[-2],side[-1],q)<=0:side.pop()
                        side.append(tuple(q))
                    hull+=side[:-1]
                if len(hull)>2:ImageDraw.Draw(view).polygon(hull,1)
            area=int(np.asarray(view).sum())/57600.
            if area>maximum[0]:maximum=(area,clip,t)
            if np.asarray(view)[90,160]:arr.append(t)
        print(clip,'hulls at centre',arr[:5],len(arr))
    print('Maximum projected hull coverage',maximum)
if 'frames' in __import__('sys').argv:framing()
