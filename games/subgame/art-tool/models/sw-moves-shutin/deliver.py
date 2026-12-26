"""Bake the IK poses into the *existing* joint bases. The prefix of the
binary blob, including inverse bind matrices, is copied without re-encoding."""
from actions import *
from mathutils import Matrix
from bake import writeglb
from copy import deepcopy
file='out/sw-moves-shutin.glb'
def times(name):
    L=DUR[name]
    extra={'notice':[2.6],'gulp':[10.5,28.5,31.5,34.5,39.6,69],'slam':[7.5,15.6,18.6,23.4,40.5],'tip':[31.5,40.5,42.6],'fall':[19.5,22.5],'whirl':[10.5,20.4,22.5],'killed':[31.5]}
    ts=set([*np.arange(0,L+.01,.5),*extra.get(name,[]),.06,L-.06])
    if name in HITS:
        a,b=HITS[name]
        ts.update(np.arange(int(a)-4,int(b)+3,.25))
    if name=='gulp':
        ts.update([flash, 36.18, 36.225, 36.275,*np.arange(34.625,39.6,.25),*np.arange(69.25,74,.5)])
    if name=='gulp-hold':ts.update(np.arange(21.25,33,.5))
    if name=='tip':
        ts.update(np.arange(30.25,34,.5))
        ts.update(np.arange(44.25,51,.5))
    if name=='open':ts.update([6.35,7.65])
    if name=='whirl':ts.add(31.25)
    return sorted(ts)
def bake():
    g=deepcopy(ref)
    g['animations']=[]
    buf=bytearray(data[:g['bufferViews'][14]['byteOffset']])
    g['bufferViews']=g['bufferViews'][:14]
    g['accessors']=g['accessors'][:13]
    def access_new(b,kind):
        arr=np.asarray(b,dtype='<f4')
        assert np.isfinite(arr).all()
        mask=dict(type=kind,bufferView=len(g['bufferViews']),count=len(arr),componentType=5126)
        if kind=='SCALAR':mask.update(min=[float(arr.min())],max=[float(arr.max())])
        i=len(g['accessors'])
        g['accessors'].append(mask)
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=arr.nbytes))
        buf.extend(arr.tobytes())
        return i
    bases={n:C@bind[j,:3,:3] for j,n in enumerate(names)}
    for n,M in bases.items():
        u,_,v=np.linalg.svd(M)
        bases[n]=u@v
    for name,L in DUR.items():
        clip=dict(channels=[],samplers=[],name=name)
        g['animations'].append(clip)
        ts=times(name)
        timeid=access_new(np.asarray(ts)/30,'SCALAR')
        def channel(n,path,arr):
            clip['channels'].append(dict(target=dict(node=ids[n],path=path),sampler=len(clip['samplers'])))
            clip['samplers'].append(dict(input=timeid,output=access_new(arr,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        frames=[act(name,t) for t in ts]
        # Exact motion graph joins. The first and last intervals are flat
        # for clips which run out to rest.
        frames[1]=frames[0];frames[-2]=frames[-1]
        joins={}
        if name not in ('gulp-hold','rise','killed'):joins[0]=joins[1]=original('wait' if name=='notice' else 'idle')
        if name not in ('gulp-hold','open','killed','die'):joins[len(ts)-1]=joins[len(ts)-2]=original('idle')
        for n in names:
            parent=bones[n][0]
            moves=n in ('root','hips','case','legL','legR','spine')
            socket=name in ('gulp','gulp-hold') and n in ('armL','armR')
            moves=moves or socket
            resize=n in ('legL','legR')
            loc=[];rotations=[];scales=[]
            node=ref['nodes'][ids[n]]
            for i,f in enumerate(frames):
                p,M=f.d[n]
                o,A=f.d[parent] if parent else (O,I)
                invA=(bases[parent].T@A.T)/(A[:,0]@A[:,0]) if parent else C.T
                B=invA@M@bases[n]
                s=np.linalg.norm(B[:,0])
                q=Matrix(B/s).to_quaternion()
                val=np.array([q.x,q.y,q.z,q.w])
                xyz=invA@(p-o)
                if socket and name=='gulp' and (ts[i]<=flash or ts[i]>=74):
                    xyz=node['translation']
                scale=np.full(3,s)
                if i in joins or n=='root':
                    src=joins.get(i,{}).get(ids[n],{})
                    val=src.get('rotation',node.get('rotation',(0.,0.,0.,1.)))
                    xyz=src.get('translation',node.get('translation',(0,0,0)))
                    scale=src.get('scale',(1,1,1))
                val=np.asarray(val)
                if rotations and val@rotations[-1]<0:val=-val
                rotations.append(val);loc.append(xyz);scales.append(scale)
            channel(n,'rotation',rotations)
            if moves:channel(n,'translation',loc)
            if resize:channel(n,'scale',scales)
        print('baked',name,len(frames),'keys per track')
    writeglb(g,buf,file)
class Movie:
    def __init__(self):
        self.g,self.b=load(file)
        self.clips={a['name']:a for a in self.g['animations']}
        assert list(self.clips)==list(DUR)
        assert all(self.g[k]==ref[k] for k in ref if k not in ['buffers','animations','accessors','bufferViews'])
        assert self.g['bufferViews'][:14]==ref['bufferViews'][:14] and self.g['accessors'][:13]==ref['accessors'][:13]
        i=ref['bufferViews'][14]['byteOffset']
        assert self.b[:i]==data[:i]
    def __call__(self,n,t):return decode(channels(self.clips[n],t,self.g,self.b))
def reopen():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(file))
    assert set(bpy.data.actions.keys())==set(DUR)
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    assert set(arm.data.bones.keys())==set(names)
    for ac in bpy.data.actions:
        print('read back',ac.name,ac.frame_range[:])
        assert abs(ac.frame_range[1]-DUR[ac.name])<.001
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/animation.blend'))
