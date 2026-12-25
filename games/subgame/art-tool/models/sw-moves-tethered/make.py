"""Run with node blender.mjs make.py. Optional passes: tests, proof, sheet."""
import os,sys,time
sys.dont_write_bytecode=True
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
import bpy,verify
from mathutils import Matrix
from publish import pack,read
from choreography import *
src='refs/sw-tethered.glb'
out='out/sw-moves-tethered.glb'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
start=time.time()
def bake(names):
    # Retain the original glTF scene and binary span ending at the skin.
    # No re-export of texture, mesh, inverse bind matrices, or hierarchy.
    ref=verify.File(src);g,buf=read(src);bind=rest()
    first=min(s['input'] for a in g['animations'] for s in a['samplers'])
    vi=g['accessors'][first]['bufferView']
    del buf[g['bufferViews'][vi]['byteOffset']:]
    g['accessors']=g['accessors'][:first];g['bufferViews']=g['bufferViews'][:vi];g['animations']=[]
    def stream(a,kind):
        v=np.array(a,dtype='<f4')
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes))
        buf.extend(v.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(v.min())],max=[float(v.max())])
        g['accessors'].append(spec);return len(g['accessors'])-1
    swap=I[[0,2,1]]
    R={};ids=ref.names
    for n,(p,_,_) in bones.items():
        node=g['nodes'][ids[n]]
        R[n]=(R[p] if p else I)@verify.transform(node.get('rotation',(0,0,0,1)),O)[:3,:3]
    base={n:bind.mat(n).T@swap@R[n] for n in bones}
    for name in names:
        end=lengths[name]
        times=np.arange(end+1,dtype=float)
        sharp={'stonefall':(24,33),'ropewhirl':(0,28),'hurt':(0,9),'killed':(17,23),'die':(9,26),'open':(7,23)}
        if name in sharp:times=np.r_[times,np.arange(*sharp[name],.25)]
        if name=='stonefall':times=np.r_[times,18.6,33.6,40.5]
        if name=='ropewhirl':times=np.r_[times,23.4]
        if name=='killed':times=np.r_[times,31.5]
        times=np.unique(np.r_[times,.1,end-.1])
        frames=[animate(name,t) for t in times]
        anim=dict(name=name,channels=[],samplers=[]);g['animations'].append(anim)
        source=stream(times/30,'SCALAR')
        def channel(n,path,vs):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=source,output=stream(vs,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(parent,_,_) in bones.items():
            rotKeys=[];locKeys=[]
            for f in frames:
                pR=base[parent].T@f.mat(parent).T if parent else swap
                q=Matrix(pR@f.mat(n)@base[n]).to_quaternion()
                a=np.array([q.x,q.y,q.z,q.w])
                loc=pR@(f.pos(n)-(f.pos(parent) if parent else O))
                if f is idle or n=='root' or (n=='stone' and length(f.pos('stone')-rock0)<1.e-8):
                    ch=ref.clips['idle'][1]
                    a=ch[ids[n],'rotation'][0]
                    if (ids[n],'translation') in ch:loc=ch[ids[n],'translation'][0]
                if rotKeys and rotKeys[-1]@a<0:a=-a
                rotKeys.append(a);locKeys.append(loc)
            channel(n,'rotation',rotKeys)
            if n in ['hips','stone','root'] or n.startswith('cord'):channel(n,'translation',locKeys)
        print('baked',name,len(times),'samples')
    pack(g,buf,out)
class File(verify.File):
    def __init__(self):
        # verify.File assumes closed loops. Read the non-cyclic channels separately.
        self.g,self.buf=verify.read(out);g=self.g
        skin=g['skins'][0];self.nodes=g['nodes'];self.joints=skin['joints']
        self.parent={c:p for p,node in enumerate(self.nodes) for c in node.get('children',())}
        self.names={self.nodes[j]['name']:j for j in self.joints}
        self.inverse=self.a(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.meshes=[];self.clips={};self.uv=[]
        for m in g['meshes']:
            p=m['primitives'][0];a=p['attributes']
            P=self.a(a['POSITION']);weights=self.a(a['WEIGHTS_0']);joints=self.a(a['JOINTS_0'])
            F=self.a(p['indices']).reshape(-1,3)
            W=np.zeros((len(P),len(self.joints)))
            np.add.at(W,(np.arange(len(P))[:,None],joints),weights)
            pts,i,lookup=np.unique(P,axis=0,return_index=True,return_inverse=True)
            self.meshes.append((np.c_[pts,np.ones(len(pts))],W[i],lookup[F]))
            self.uv.append(self.a(a['TEXCOORD_0'])[F])
        for clip in g['animations']:
            anim={}
            for ch in clip['channels']:
                sm=clip['samplers'][ch['sampler']];target=ch['target']
                assert sm['interpolation']=='LINEAR'
                times=self.a(sm['input']).ravel().astype(float)*30
                anim[target['node'],target['path']]=self.a(sm['output'])
            assert set(t for t,k in anim)==set(self.joints)
            self.clips[clip['name']]=times,anim
    @lru_cache(None)
    def sample(self,n,t):
        ts,a=self.clips[n];i=np.argmin(abs(ts-t))
        if abs(ts[i]-t)<1e-4:return self.pose(n,i)[0]
        lo=np.searchsorted(ts,t)-1
        u=(t-ts[lo])/(ts[lo+1]-ts[lo])
        keys={}
        for key,vs in a.items():
            x,y=vs[lo:lo+2].astype(float)
            if key[1]=='rotation':
                angle=np.arccos(np.clip(x@y,0,1))
                q=unit(x*(1-u)+y*u) if angle<1e-4 else (sin((1-u)*angle)*x+sin(u*angle)*y)/sin(angle)
            else:q=mix(x,y,u)
            keys[key]=[q]
        self.clips['tmp']=None,keys
        pp=self.pose('tmp',0)[0];del self.clips['tmp'];return pp

if __name__=='__main__':
    os.makedirs('out',exist_ok=True);os.makedirs('tmp',exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=30
    names=list(lengths)
    if not ('reuse' in args):bake(names)
    gl=File()
    if 'tests' in args or not args:
        import audit
        audit.run(gl)
    if 'proof' in args or 'sheet' in args or not args:
        import boards
        boards.render(gl,sc,args)
    if 'reimport' in args or not args:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps=30
        bpy.ops.import_scene.gltf(filepath=os.path.abspath(out))
        obs=list(bpy.context.scene.objects)
        assert len([o for o in obs if o.type=='MESH' and o.find_armature()])==2
        arm=next(o for o in obs if o.type=='ARMATURE')
        assert set(arm.data.bones.keys())==set(bones)
        actions=list(bpy.data.actions)
        assert len(actions)==len(lengths)
        print('Blender round trip',[(a.name,a.frame_range[:]) for a in actions])
        assert all(any(a.name.startswith(n) and abs(a.frame_range[1]-end)<.001 for a in actions) for n,end in lengths.items())
    print('elapsed',time.time()-start)
