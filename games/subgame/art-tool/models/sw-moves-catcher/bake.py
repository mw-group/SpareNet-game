"""Bake the control solution in the original node bases. Keep the entire model payload intact."""
from moves import *
import copy
from mathutils import Matrix, Quaternion
def times(name,d):
    t=list(range(d+1))
    if name=='catch':
        t.extend(np.arange(23,38,.125));t.extend([23.4,24.6,35.4])
    if name=='sweep':
        t.extend(np.arange(18,36,.125));t.extend([18.6,21.6,29.4])
    if name=='hurt':t.extend(np.arange(1,14,.5))
    if name=='killed':t.extend(np.arange(17,38,.5))
    if name=='listen':t.extend([.1,d-.1])
    return np.unique(np.array(t,float))
def qbasis(n):
    x,y,z,w=nodes[ids[n]].get('rotation',(0,0,0,1))
    return Quaternion((w,x,y,z))
def idle_keys():
    a=g['animations'][0];assert a['name']=='idle'
    return {(nodes[c['target']['node']]['name'],c['target']['path']):read(a['samplers'][c['sampler']]['output'])[0] for c in a['channels']}
def bake():
    G=copy.deepcopy(g)
    G['animations']=[]
    G['accessors']=G['accessors'][:7]
    G['bufferViews']=G['bufferViews'][:8]
    raw=bytearray(buf[:g['bufferViews'][8]['byteOffset']])
    def add(values,kind):
        data=np.array(values,dtype='<f4')
        raw.extend(b'\0'*(-len(raw)%4))
        G['bufferViews'].append(dict(buffer=0,byteOffset=len(raw),byteLength=data.nbytes))
        raw.extend(data.tobytes())
        a=dict(bufferView=len(G['bufferViews'])-1,componentType=5126,count=len(data),type=kind)
        if kind=='SCALAR':a.update(min=[float(data.min())],max=[float(data.max())])
        G['accessors'].append(a)
        return len(G['accessors'])-1
    idle0=idle_keys()
    for name,(fn,d) in clips.items():
        t=times(name,d)
        poses=[fn(u) for u in t]
        anim=dict(name=name,channels=[],samplers=[]);G['animations'].append(anim)
        timeline=add(t/30,'SCALAR')
        def channel(n,prop,data):
            if name not in ('crush','missed','killed','rise'):
                data[0]=idle0[n,prop]
            if name not in ('open','killed','die'):
                data[-1]=idle0[n,prop]
            if name=='listen':data[1]=data[-2]=idle0[n,prop]
            if prop=='rotation':
                for i in range(1,len(data)):
                    if np.dot(data[i],data[i-1])<0:data[i]=-np.array(data[i])
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=prop)))
            anim['samplers'].append(dict(input=timeline,output=add(data,'VEC4' if prop=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(parent,h,tail) in B.items():
            baseq=qbasis(n)
            vals=[]
            for p in poses:
                r=Rb[n].T@p.r.get(parent,I).T@p.r[n]@Rb[n]
                q=baseq@Matrix(r).to_quaternion()
                vals.append([q.x,q.y,q.z,q.w])
            if n=='root':vals=[idle0[n,'rotation']]*len(t)
            channel(n,'rotation',vals)
            if n=='hips':
                channel(n,'translation',[np.array(nodes[ids[n]]['translation'])+Rb[parent].T@(p.p[n]-h) for p in poses])
    G['buffers'][0]['byteLength']=len(raw)
    jsn=json.dumps(G,separators=(',',':')).encode()
    jsn+=b' '*(-len(jsn)%4);raw+=b'\0'*(-len(raw)%4)
    with open(output,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(jsn)+len(raw),len(jsn),b'JSON'))
        f.write(jsn);f.write(struct.pack('<I4s',len(raw),b'BIN\0'));f.write(raw)
    print('Wrote',output,len(raw))
def mat(q):
    x,y,z,w=q/np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
class Playback:
    def __init__(self,G,raw,a):
        self.table={}
        self.name=a['name']
        for c in a['channels']:
            s=a['samplers'][c['sampler']];tar=c['target']
            assert s['interpolation']=='LINEAR'
            t=read(s['input'],G,raw)[:,0].astype(float)*30
            if self.table:assert np.array_equal(t,self.t)
            self.t=t
            self.table[nodes[tar['node']]['name'],tar['path']]=read(s['output'],G,raw).astype(float)
        self.tr=self.table['hips','translation']
        self.q=np.stack([self.table[n,'rotation'] for n in B],axis=1)
        assert np.ptp(self.table['root','rotation'],axis=0).max()==0
        assert np.max(abs(np.linalg.norm(self.q,axis=-1)-1))<1e-5
        assert not nodes[ids['root']].get('translation')
        assert np.diff(self.t).min()>0 and self.t[0]==0
        assert np.diff(self.t).max()<1.00001 and abs(t[-1]-clips[self.name][1])<.00001
    def __call__(self,t):
        i=int(np.clip(np.searchsorted(self.t,t,side='right')-1,0,len(self.t)-2))
        u=np.clip((t-self.t[i])/(self.t[i+1]-self.t[i]),0,1)
        qa,qb=self.q[i:i+2]
        a=np.arccos(np.clip((qa*qb).sum(1),-1.,1.))
        small=(a<.001)
        denom=np.where(small,1,np.sin(a))
        q=qa*np.where(small,1-u,np.sin(a*(1-u))/denom)[:,None]+qb*np.where(small,u,np.sin(a*u)/denom)[:,None]
        out=Pose()
        R={None:C};loc={None:O}
        for j,(n,(parent,h,tail)) in enumerate(B.items()):
            tr=nodes[ids[n]].get('translation',O)
            if n=='hips':tr=mix(self.tr[i],self.tr[i+1],u)
            R[n]=R[parent]@mat(q[j])
            loc[n]=loc[parent]+R[parent]@tr
            out.r[n]=R[n]@Rb[n].T
            out.p[n]=loc[n]
        return out
def playback():
    G,raw=unpack(output)
    for key in g:
        if key not in ('animations','accessors','bufferViews','buffers'):assert g[key]==G[key]
    assert g['accessors'][:7]==G['accessors'][:7] and g['bufferViews'][:8]==G['bufferViews'][:8]
    end=g['bufferViews'][8]['byteOffset']
    assert raw[:end]==buf[:end]
    assert [a['name'] for a in G['animations']]==list(clips)
    return {a['name']:(Playback(G,raw,a),clips[a['name']][1]) for a in G['animations']}
def roundtrip():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(output))
    arm=bpy.data.objects['sw-catcher']
    body=bpy.data.objects['body']
    assert len(arm.data.bones)==32 and len(body.data.polygons)==2990
    assert len(bpy.data.actions)==len(clips)
    print('Blender round trip',[(a.name,a.frame_range[:]) for a in bpy.data.actions])
