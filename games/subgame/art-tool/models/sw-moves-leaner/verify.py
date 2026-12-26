"""Measure the actual emitted animation, including between-key interpolation."""
from stage import *
from player import Model
m=Model('out/sw-moves-leaner.glb')
ref=Model()
def speed(p,t):
    vel=30*np.linalg.norm(np.diff(p,axis=0),axis=-1)/np.diff(t)
    j=int(vel.argmax());return vel[j],(t[j]+t[j+1])/60
plants={
 'notice':[('R',0,4),('R',10,24),('L',0,11),('L',17,24)],
 'lean':[('R',0,2),('L',0,7),('L',16.5,31.5),('R',8,36)]+[('LR'[j%2],38+7*j,min(43+7*j,86)) for j in range(7)]+[('R',87,92),('R',98,129),('L',92,129)],
 'slump':[('R',0,6),('L',11,14),('R',24,60),('L',24,64),('R',74,84),('L',75,84)],
 'press':[('R',0,14),('L',0,20),('R',22,38),('L',28,51),('R',44,51)],
 'turn':[('R',0,20),('L',0,16.5),('R',25,39),('L',21,33),('R',46,54),('L',39,54)],
 'hurt':[('R',0,13.5),('L',0,13.5)],
 'open':[('R',0,6),('L',0,8),('R',18,66),('L',18,66)],
 'killed':[('R',0,48),('L',0,48)],
 'rise':[('R',0,9),('L',0,4),('R',19,30),('L',12,30)],
 'die':[('R',0,7),('L',0,7),('R',15,78),('L',17,78)]
}
def shell_count():
    _,ix=np.unique(m.pos,axis=0,return_inverse=True)
    ix=ix.ravel()
    adj=[set() for i in range(int(ix.max())+1)]
    for tri in ix[m.F]:
        for k in tri:adj[k].update(tri)
    todo=set(range(len(adj)));total=0
    while todo:
        queue=[todo.pop()];total+=1
        while queue:
            new=adj[queue.pop()] & todo
            todo.difference_update(new);queue.extend(new)
    return total

def check():
    for k in ('skins','nodes','images','meshes','materials','textures','samplers','scenes'):assert m.g[k]==doc[k]
    b=Path('out/sw-moves-leaner.glb').read_bytes()
    jlen=struct.unpack_from('<I',b,12)[0]
    end=doc['bufferViews'][8]['byteOffset']
    assert b[28+jlen:28+jlen+end]==buf[:end]
    assert list(m.A)==list(lengths)
    assert m.g['accessors'][:7]==doc['accessors'][:7]
    assert m.g['bufferViews'][:8]==doc['bufferViews'][:8]
    print(len(m.F),'triangles',shell_count(),'connected shell(s)')
    Q=ref.pose('idle',0)
    results={}
    mask={k:(weights[:,names.index('foot'+k)]+weights[:,names.index('toe'+k)]>.9999) for k in sides}
    # The forward portion of the polished cap, and the finger group.
    shoulder=np.isin(J[:,0],[10,11])&(P[:,2]>1.32)&(P[:,1]>.065)
    fingers=J[:,0]==23
    for name,n in lengths.items():
        tr=m.A[name];times=m.T[name]
        assert times[0]==0 and times[-1]==n and np.diff(times).max()<=1 and len(tr)==26
        assert np.allclose(tr[2,'rotation'],doc['nodes'][2]['rotation'],atol=1e-6)
        assert np.max(abs(m.pose(name,0)-(m.pose(*joins[name]) if name in joins else Q)))<.00001
        if name not in ('open','killed','die'):assert np.max(abs(m.pose(name,n)-Q))<.00001
        if name in ('notice','lean','turn','press','hurt'):
            ends=np.array([m.pose(name,t) for t in [0,.5,n-.5,n]])
            assert np.max(np.ptp(ends,axis=0))<.000001
        for (index,kind),values in tr.items():
            if kind=='rotation':
                assert np.allclose(np.linalg.norm(values,axis=1),1,atol=1e-6)
                assert np.all((values[1:]*values[:-1]).sum(1)>0)
        ts=np.unique(np.r_[times,np.arange(0,n,.25)])
        loc=[];bends=[];floor=1
        planes=[]
        # Use the nearest authored bend plane as a sign reference during interpolation.
        for time in times:
            f=get_pose(name,time)
            guides=[]
            for k in sides:
                for u,w,e in [('leg','shin','foot'),('arm','fore','hand')]:
                    A,B,C=[f.a(x+k) for x in (u,w,e)]
                    guides.append(unit(np.cross(B-A,C-B)))
            planes.append(guides)
        reverse=0
        vv={k:[] for k in sides}
        for t in ts:
            q=m.pose(name,t)*[-1,-1,1]
            floor=min(floor,q[:,2].min())
            q[:,1]+=travel(name,t)
            def joint(n):return m.M[names.index(n)+2][:3,3]
            guide=iter(planes[np.argmin(abs(times-t))])
            def bend(k,chain):
                nonlocal reverse
                a,b,c=[joint(x+k) for x in chain]
                if np.cross(b-a,c-b)@(gltf@next(guide))<=0:reverse+=1
                return np.degrees(np.arccos(np.clip(unit(b-a)@unit(c-b),-1,1)))
            bends.extend([[bend(k,('leg','shin','foot')),bend(k,('arm','fore','hand'))] for k in sides])
            loc.append(q[fingers if name=='turn' else shoulder].mean(0))
            for k in sides:vv[k].append(q[mask[k]])
        slips=[]
        for k,a,b in plants[name]:
            pts=np.array(vv[k])[(ts>=a)&(ts<=b)]
            drift=np.linalg.norm(pts-pts[:1],axis=2)
            slips.append(float(drift.max()*1000))
            if slips[-1]>10:print(k,a,b,slips[-1])
        bends=np.array(bends)
        v,t=speed(np.array(loc),ts)
        whole=np.isin(ts,np.arange(0,n+1,1))
        v1,t1=speed(np.array(loc)[whole],ts[whole])
        assert floor>-.015 and max(slips)<20 and reverse==0,(name,reverse)
        results[name]=dict(samples=len(ts),reverse=reverse,floor=float(floor*1000),slip=max(slips),min=bends.min(0).tolist(),max=bends.max(0).tolist(),peak=[float(t),float(v)],whole=[float(t1),float(v1)])
        print(name,'floor/slip',round(float(floor*1000),2),round(max(slips),2),'flexion',bends.min(0).round(2),bends.max(0).round(2),'peak',round(t,4),round(v,2),'frame',round(t1,4),round(v1,2),flush=True)
    Path('tmp/results.json').write_text(json.dumps(results))
    return results
if __name__=='__main__':check()
