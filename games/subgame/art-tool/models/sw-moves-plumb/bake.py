try:from mathutils import Matrix,Quaternion
except ImportError:pass
from flight import *
human=GL('refs/sw-moves-sword')
weapon=GL('refs/sw-plumb')
reference=GL('refs/sw-body')
ready=reference.local('ready',0)
hrest=human.world()
hpar={j:i for i,n in enumerate(human.nodes) for j in n.get('children',[])}
cloth=['cape1','cape2','skirtF','skirtB']
for name in cloth:
    i=human.ids[name]
    q=hrest[i]
    p=q[:3,3]@C
    bone(name,human.nodes[hpar[i]]['name'],p,p+C@q[:3,1]*dict(cape1=.371214,cape2=.430465,skirtF=.430465,skirtB=.431045)[name],X)
def humans(f):
    w=hrest.copy()
    for n,(p,r) in f.d.items():
        i=human.ids[n]
        w[i,:3,3]=C@p
        w[i,:3,:3]=C@r@C@hrest[i,:3,:3]
    return w
def lineworld(p,d,show,prev=None):
    w=np.tile(np.eye(4),(len(weapon.nodes),1,1))
    up=X if prev is None else prev
    for j,axis in enumerate([*np.diff(p,axis=0),d]):
        y=unit(axis) if norm(axis)>1e-8 else d
        if abs(y@up)>.999:up=Y if abs(y[1])<.95 else Z
        z=unit(np.cross(up,y));x=np.cross(y,z)
        if j==0:first=x
        up=x
        w[2+j]=mat(C@np.stack([x,y,z],axis=1),C@p[j],show)
    return w,first

def times(n):
    dur,hit,stop,_,begin,end=clips[n]
    marks=[dur,hit,stop,begin,end,catches[n],.66,(hit+stop)/2,.43,.53,.531,.396,.05]
    # 30 Hz timeline, subframes for IK interpolation and the moving tether.
    density=3 if n not in ['heavy','roll-hit'] else 4
    ts=np.r_[np.arange(0,dur,1/(30*density)),marks]
    if n=='light3':ts=np.r_[ts,np.arange(.18,.5,1/180)]
    if n=='roll-hit':ts=np.r_[ts,np.arange(.245,.409,1/240)]
    if n=='run-hit':ts=np.r_[ts,np.arange(.1,.45,1/180)]
    if n=='heavy':ts=np.r_[ts,np.arange(.68,1.181,1/240)]
    if n=='light2':ts=np.r_[ts,np.arange(.31,.66,1/180)]
    return np.unique(np.round(ts[ts<=dur],7))

def cloth_motion(n,ts,fs):
    # Advance the heavy hems with delayed motion of the anchor in game space.
    # The two cape links respond separately at two and four frames.
    for i,(t,f) in enumerate(zip(ts,fs)):
        fade=smooth((ts[-1]-t)/.15)
        if n not in ['run-hit','roll-hit','fall-hit']:fade*=smooth(t/.13)
        if n in ['light1','light2']:fade*=smooth(abs(t-.66)/.105)
        def drift(name,delay):
            j=max(0,ts.searchsorted(t-delay))
            return fs[j].pos(name)-f.pos(name)-Y*(advance(n,t)-advance(n,ts[j]))
        hips=f.rot('hips');chest=f.rot('chest')
        fy=unit(chest@Y* v(1,1,0));hy=unit(hips@Y*v(1,1,0))
        a=degrees(atan2(fy[0],fy[1]));b=degrees(atan2(hy[0],hy[1]))
        def hang(name,turn,tip,bank):
            r=yaw(turn)@pitch(tip)@lean(bank)
            f.attached(name,r)
        def lag(name,turn,sec):
            return yaw(-turn)@drift(name,sec)
        c=lag('chest',a,.071);c2=lag('chest',a,.129);h=lag('hips',b,.096)
        slope=degrees(atan2(-chest[2,1],chest[2,2]))
        hipPitch=degrees(atan2(-hips[2,1],hips[2,2]))
        sweep=(24 if n=='heavy' else 0)*smooth((t-.65)/.19)*smooth((1.36-t)/.22)
        backlean=max(0,slope*.95)+fade*(max(0,-c[1]*57)+min(14,abs(c[2])*33)+5+sweep*.5)
        hang('cape1',a,backlean,-c[0]*34*fade)
        hang('cape2',a,max(0,slope*.34+fade*(6-c2[1]*68+abs(c2[2])*16+sweep)),-c2[0]*57*fade)
        knee=[]
        for k in sides:
            d=yaw(-b)@(f.pos('shin'+k)-f.pos('leg'+k))
            knee.append((degrees(atan2(d[1],-d[2])),d[0]+.093*sides[k]))
        front=max(max(0,ang)*(.9-.55*smooth((abs(x)-.06)/.22)) for ang,x in knee)
        rear=max(max(0,-ang)*.69 for ang,x in knee)
        tail=fade*max(0,-h[1]*44+abs(h[2])*28+sweep)
        def between(x,y,u,v):return smooth((t-x)/(y-x))*smooth((v-t)/(v-u))
        lift=22*between(.427,.506,.654,.72) if n=='light3' else 0.
        if n in ['kill','backstab']:lift=17*between(.443,.543,.765,.88)
        side=38*between(.098,.176,.26,.354) if n=='run-hit' else 0
        hang('skirtF',b,-max(hipPitch*.1,front-6+lift+fade*(5+max(0,h[1]*37))),-h[0]*25*fade+side)
        hang('skirtB',b,max(hipPitch*1.04+5,rear)+tail,-h[0]*31*fade)
        f.cloth=[a,b,fade]

def quat(r):
    q=Matrix(r.tolist()).to_quaternion().normalized()
    return np.array([q.x,q.y,q.z,q.w])
def directions(p,d,x):
    # parallel transport around the chain avoids individual ring twists
    rots=[]
    for j,y in enumerate([*np.diff(p,axis=0),d]):
        y=unit(y)
        z=unit(np.cross(x,y));x=unit(np.cross(y,z))
        if j==0:nextX=x
        rots.append(C@np.stack([x,y,z],axis=1))
    return rots,nextX
def continuity(q):
    for i in range(1,len(q)):
        if q[i]@q[i-1]<0:q[i]*=-1
    return q
def encode(n,ts,fs):
    hdata={};ldata={}
    def fixed(gl,i,channel,fallback):
        return np.tile(gl.nodes[i].get(channel,fallback),(len(ts),1)).astype(float)
    # Compose rest rotations in the same frames as refs/publish.py.
    for i in human.j:
        name=human.nodes[i]['name']
        parent=bones[name][0]
        r0=hrest[i,:3,:3]
        if name=='root':
            q=fixed(human,i,'rotation',[0,0,0,1])
            hdata[i,'translation']=np.zeros((len(ts),3))
        else:
            rp=hrest[hpar[i],:3,:3]
            q=np.array([quat(rp.T@C@f.rot(parent).T@f.rot(name)@C@r0) for f in fs])
        if name=='hips':
            hdata[i,'translation']=np.array([rp.T@C@f.pos(name) for f in fs])
        if name not in cloth:
            for k in [0,-1]:
                if k==0 and n not in ('light1','heavy','kill','backstab'):continue
                q[k]=quat(ready[i][:3,:3])
                if name=='hips':hdata[i,'translation'][k]=ready[i][:3,3]
        hdata[i,'rotation']=continuity(q)
    paths=[flight(n,t,f) for t,f in zip(ts,fs)]
    ldata[1,'rotation']=fixed(weapon,1,'rotation',[0,0,0,1])
    ldata[1,'translation']=np.zeros((len(ts),3))
    ldata[2,'translation']=np.array([C@p[0] for p,d,s in paths])
    for i in range(2,13):
        ldata[i,'rotation']=fixed(weapon,i,'rotation',[0,0,0,1])
        ldata[i,'scale']=np.full((len(ts),3),.1)
        if i!=2:ldata[i,'translation']=np.zeros((len(ts),3))
    x=-X
    for j,(p,d,s) in enumerate(paths):
        if s<1e-7:continue
        if abs(x@unit(p[1]-p[0]))>.999:x=Z if abs(d[2])<.95 else Y
        rots,x=directions(p,d,x)
        prev=I
        for a,rot in enumerate(rots):
            i=a+2
            ldata[i,'rotation'][j]=quat(prev.T@rot)
            if i!=2:ldata[i,'translation'][j,1]=norm(p[a]-p[a-1])/s
            ldata[i,'scale'][j]=max(.1,s) if i==2 else .1+.9*smooth(s/.105)
            prev=rot
    # Stowed orientations have no silhouette. Ease them through the opening
    # and closing wrist motion so even an invisible cord never jumps a key.
    active=np.where([w[2]>=1e-7 for w in paths])[0]
    for i in range(2,13):
        q=ldata[i,'rotation']
        def quaternion(x):return Quaternion((x[3],*x[:3]))
        for edge,sign in [(active[0],-1),(active[-1],1)]:
            for j in range(edge+sign,-1 if sign==-1 else len(q),sign):
                if sign<0:
                    q[j]=q[edge]
                    continue
                if abs(ts[j]-ts[edge])>=.186:break
                alpha=smooth(abs(ts[j]-ts[edge])/.186)
                qr=quaternion(q[edge]).slerp(quaternion(q[j]),alpha)
                q[j]=[qr.x,qr.y,qr.z,qr.w]
        continuity(q)
    return hdata,ldata

class Package:
    # Copy only the accepted bind, mesh and skin blocks. No reference clips,
    # orphaned accessors, held proxy or sword data are carried into the file.
    def __init__(self,gl,atlas):
        from copy import deepcopy
        self.gl=gl;self.buf=bytearray()
        g=self.g={k:deepcopy(v) for k,v in gl.g.items() if k not in ['nodes','animations','accessors','bufferViews','meshes','buffers']}
        g.update(accessors=[],bufferViews=[],animations=[],buffers=[{}],nodes=[],meshes=[])
        g['asset']['generator']='Blender 5.1 / plumb motion bake'
        g['images']=[dict(name='field',mimeType='image/jpeg',bufferView=self.view(atlas))]
        self.ids={}
        for i,node in enumerate(gl.nodes):
            if node['name'] in ['held','sword']:continue
            nn=deepcopy(node);self.ids[i]=len(g['nodes']);g['nodes'].append(nn)
            if 'mesh' in nn:
                nn['mesh']=len(g['meshes'])
                m=deepcopy(gl.g['meshes'][node['mesh']])
                for p in m['primitives']:
                    p['indices']=self.copy_access(p['indices'])
                    for key,j in p['attributes'].items():
                        if gl is weapon and key=='TEXCOORD_0':
                            uv=gl.arr(j)
                            if node['name']=='line':uv=np.c_[uv[:,0]*400,(uv[:,1]*512-380)*64/132]/1024
                            else:uv=np.c_[528+uv[:,0]*272,192+uv[:,1]*512*160/380]/1024
                            p['attributes'][key]=self.add(uv,'VEC2',34962)
                        else:p['attributes'][key]=self.copy_access(j)
                g['meshes'].append(m)
        def remap(ids):return [self.ids[i] for i in ids if i in self.ids]
        for node in g['nodes']:
            if 'children' in node:node['children']=remap(node['children'])
        for scene in g['scenes']:scene['nodes']=remap(scene['nodes'])
        for skin in g['skins']:
            skin['joints']=remap(skin['joints'])
            if 'skeleton' in skin:skin['skeleton']=self.ids[skin['skeleton']]
            skin['inverseBindMatrices']=self.copy_access(skin['inverseBindMatrices'])
    def view(self,block,target=None):
        self.buf.extend(b'\x00'*(-len(self.buf)%4))
        v=dict(buffer=0,byteOffset=len(self.buf),byteLength=len(block))
        if target:v['target']=target
        self.g['bufferViews'].append(v);self.buf.extend(block)
        return len(self.g['bufferViews'])-1
    def copy_access(self,j):
        spec=dict(self.gl.g['accessors'][j]);k=spec['bufferView']
        spec['bufferView']=self.view(self.gl.view(k),self.gl.g['bufferViews'][k].get('target'))
        self.g['accessors'].append(spec)
        return len(self.g['accessors'])-1
    def add(self,a,kind,target=None):
        d=np.asarray(a,dtype='<f4')
        spec=dict(bufferView=self.view(d.tobytes(),target),type=kind,count=len(d),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(d.min())],max=[float(d.max())])
        self.g['accessors'].append(spec)
        return len(self.g['accessors'])-1
    def clip(self,n,ts,data):
        a=dict(name='plumb-'+n,channels=[],samplers=[])
        self.g['animations'].append(a)
        src=self.add(ts,'SCALAR')
        for (i,path),vec in data.items():
            a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=self.ids[i],path=path)))
            a['samplers'].append(dict(input=src,output=self.add(vec,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
    def write(self,path):
        g=self.g;buf=self.buf
        g['buffers'][0]['byteLength']=len(buf)
        s=json.dumps(g,separators=(',',':'),allow_nan=False).encode('utf8')
        s+=b' '*(-len(s)%4);buf+=b'\x00'*(-len(buf)%4)
        with open(path+'.glb','wb') as fp:
            fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
