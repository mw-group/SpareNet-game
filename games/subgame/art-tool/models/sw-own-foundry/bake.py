from choreography import *
import copy
def evaluate(i,t):
    # Inertial cloth in a delayed body frame. Freeze the complete silhouette for the parry window.
    a,b=stops[i]
    if i!=3 and a<=t<=b:t=a
    f=actions[i](t)
    lag=.092
    if i!=3 and t<=a:lag*=smooth((a-t)/.155)
    u=max(0,t-lag)
    if i!=3 and t>b:u=max(b,u)
    past=actions[i](u)
    v0=f.h[:3]-past.h[:3]+Y*(dist(i,t)-dist(i,u))
    twist=.62*past.c[0]+.38*f.c[0]
    fl=bell(t,0,.18,ends[i]-.17,ends[i])
    p=f.c[1];q=f.h[4]
    air=np.clip(36*v0[1]-24*v0[2],-10,17)
    sway=np.clip(-v0[0]*62+(f.c[0]-past.c[0])*.29,-18,18)
    lower=max(10,p*.72+2,.56*past.c[1]+9+air)
    upper=max(14,p*1.04+6,10+past.c[1]*.54+air)
    front=max(37,43+max(0,.84*(.8-f.h[2])*100)-air*.46)+bell(t,.439,.513,.617,.713)*18*(i==3)
    hem=max(14,14+.62*q+air)
    for n,mat in [('cape1',yaw(twist)@pitch(upper)@lean(sway*.5)),('cape2',yaw(twist)@pitch(lower)@lean(sway)),('skirtF',yaw(f.h[3])@pitch(-front)@lean(.4*sway)),('skirtB',yaw(f.h[3])@pitch(hem)@lean(.52*sway))]:
        ref=f.a if t<.5*ends[i] else f.b
        f.attached(n,blend(ref.rot(n),mat,fl) if fl<1 else mat)
    return f
def times(i):
    contact=[[.78],[.08,.247,.928,1.022,1.203],[.65,.719,.838,.928,1.304,1.47,1.53,1.716,.96,1.2],[.289,.422,.521,.638,.865,1.007,1.014,1.186,.76,.78,.80,.84,.96]][i]
    # 30 fps base with half frames. Sample the fast contacts between frames
    # and bake the planted axe densely to remove FK interpolation creep.
    extra=np.arange(.60,.84,1/240) if i==3 else []
    dense=np.arange(hits[i][0]-.06,hits[i][1]+.025,1/120)
    return np.unique(np.round(np.r_[np.arange(0,ends[i],1/60),dense,extra,ends[i],stops[i],hits[i],([] if not steps[i] else steps[i][:2]),contact],7))
def clean():
    g=copy.deepcopy(base.g)
    g['accessors']=g['accessors'][:7];g['bufferViews']=g['bufferViews'][:8];g['animations']=[]
    buf=bytearray()
    for view in g['bufferViews']:
        pos=view['byteOffset']
        buf+=b'\0'*(-len(buf)%4)
        view['byteOffset']=len(buf)
        buf+=base.bin[pos:pos+view['byteLength']]
    return g,buf
def bake(callback=None):
    g,buf=clean()
    ids=base.ids
    def access(a,kind):
        val=np.asarray(a,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=val.nbytes))
        buf.extend(val.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(val),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(val.min())],max=[float(val.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    for i,n in enumerate(names):
        ts=times(i)
        anim=dict(name=n,channels=[],samplers=[])
        source=access(ts,'SCALAR')
        def channel(k,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[k],path=path)))
            anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        poses=[evaluate(i,float(t)) for t in ts]
        def endpoint(k,path,src):
            ready=sources[src]
            data=ready.clips[src+'-ready' if src else 'ready'][1]
            idx=ready.ids.get(k)
            if (idx,path) in data:return data[idx,path][0]
            return g['nodes'][ids[k]].get(path,[0,0,0,1] if path=='rotation' else [0,0,0])
        for k,(p,h,tail) in bones.items():
            node=g['nodes'][ids[k]]
            q0=np.array(node.get('rotation',[0,0,0,1]))
            r0=orient(q0)
            # Express the rig's pose delta in the accepted bone's local axes (refs/publish.py).
            B=C@base.base[k]
            R=np.array([q0 if not p else quat(r0@(B.T@f.rot(p).T@f.rot(k)@B)) for f in poses])
            R[0]=endpoint(k,'rotation',starts[i]);R[-1]=endpoint(k,'rotation',exits[i])
            for j in range(1,len(ts)):
                if R[j-1]@R[j]<0:R[j]*=-1
            channel(k,'rotation',R)
            if k=='hips':
                L=np.array([node['translation']+r0@B.T@(f.pos(k)-h) for f in poses])
                L[0]=endpoint(k,'translation',starts[i]);L[-1]=endpoint(k,'translation',exits[i])
                channel(k,'translation',L)
        g['animations'].append(anim)
        if callback:callback(i,ts,poses)
    pack(g,buf,'out/sw-own-foundry.glb')
if __name__=='__main__':bake()
