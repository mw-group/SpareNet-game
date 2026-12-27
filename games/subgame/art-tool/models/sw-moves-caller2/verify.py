"""Independent glTF measurements in millimetres, including reverse playback."""
from pathlib import Path
import sys, json, io
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path('refs').absolute()))
import numpy as np
from PIL import Image
from asset import File,OUT,SOURCE,M,Q
import fast,near

def connected(p,faces):
    links=[set() for _ in p]
    for tri in faces:
        for x in tri:links[x].update(tri)
    seen=set()
    count=0
    for i in range(len(p)):
        if i in seen:continue
        count+=1
        stack=[i]
        while stack:
            k=stack.pop()
            if k not in seen:
                seen.add(k);stack.extend(links[k])
    return count

def inspect():
    a=File()
    ref=File(SOURCE)
    assert list(a.data.keys())==['idle','turn']
    for k in ref.g:
        if k not in {'animations','accessors','buffers','bufferViews'}:assert a.g[k]==ref.g[k],k
    for k,num in (('bufferViews',14),('accessors',13)):
        assert a.g[k][:num]==ref.g[k][:num]
    for k in range(14):assert a.view(k)==ref.view(k)
    tex=Image.open(io.BytesIO(a.view(0)))
    assert tex.size==(512,512) and tex.format=='JPEG'
    shells=[connected(x,f) for x,_,_,f,*rest in a.compact]
    count=sum(len(obj[3]) for obj in a.compact)
    assert shells==[1,2] and count==2194
    details=json.loads(Path('tmp/bvh.json').read_text())
    result={}
    for name,T in M.clips.items():
        stats=details[name]
        assert not stats['hits']
        trans=rot=scale=0.
        for key,target in ref.data['idle'].items():
            v=a.keys[name,key].astype(float)
            stamps=a.times[name,key]
            assert np.array_equal(target[0],v[0]) and np.array_equal(target[0],v[-1])
            if key[0]=='root':assert np.all(v==v[0])
            assert np.array_equal(v[[1,-2]],target[[1,-2]])
            assert stamps[1]==1 or np.array_equal(v[[1,-2]],v[[0,0]])
            if key[1]=='rotation':
                assert np.max(abs(np.linalg.norm(v,axis=1)-1))<1e-6
                assert ((v[1:]*v[:-1]).sum(1)>0).all()
                def log(q,r):
                    r=M.unit(r);q=M.unit(q)
                    d=r-q*(r@q)
                    length=np.linalg.norm(d)
                    if length<1e-12:return np.zeros(4)
                    return d*2*np.arctan2(length,r@q)/length
                rot=max(rot,np.degrees(np.linalg.norm(log(v[0],v[1])/stamps[1]+log(v[0],v[-2])/(T-stamps[-2])))*30)
            else:
                delta=30*np.linalg.norm((v[1]-v[0])/stamps[1]-(v[-1]-v[-2])/(T-stamps[-2]))
                if key[1]=='translation':trans=max(trans,delta*1000)
                else:scale=max(scale,delta)
        if name=='turn':
            carrier=a.data[name]['sw-caller','rotation']
            assert (carrier[:,:2]==0).all() and np.array_equal(carrier[[0,1,-2,-1]],np.tile([0,0,0,1],(4,1)))
        samples=[a.play(name,i) for i in range(T+1)]
        pos=np.array([world[:,:3,3]@Q*1000 for world,d in samples])
        assert not pos[:,a.ids['root']].any()
        def at(n):return pos[:,a.ids[n]]
        points=np.stack([p[0][0] for w,p in samples])
        floor=min(m[0][:,2].min() for w,p in samples for m in p)
        min_body=points[:,:,2].min()
        assert floor>=-15
        hits=sum(len(fast.check(data)) for _,data in samples)
        assert hits==0,(name,hits)
        bounds=[]
        for limb in [('leg','shin','foot'),('arm','fore','hand')]:
            angles=[]
            for k in 'LR':
                l,m,r=[at(n+k) for n in limb]
                x=m-l;y=r-m
                normal=np.cross(x,y)
                assert np.min(normal@normal[0])>0.
                dot=(x*y).sum(1)
                angles.extend(np.degrees(np.arctan2(np.linalg.norm(normal,axis=1),dot)))
            bounds.append(f'{min(angles):.1f}–{max(angles):.1f}°')
        lifts=[];slip=[]
        for k in 'LR':
            xyz,w,*_=a.compact[0]
            sole=(w[:,a.ids['foot'+k]-1]>.99)&(xyz[:,1]<.001)
            assert sole.sum()==11
            heights=points[:,sole,2].mean(1)
            lifts.append((heights.max(),heights.argmax()))
            # Each full plant includes the splice. At reverse play the engine
            # goes -2 deg/frame, so elapsed frame numbers run backwards.
            def shoe(t):
                if int(t)==t:p=points[int(t)%T]
                else:p=a.play(name,t%T)[1][0][0]
                return p[sole]@M.rz(-2*t)
            if name=='turn':
                limits=(18,37) if k=='L' else (-1,18)
                plant=np.array([shoe(t) for t in np.arange(limits[0],limits[1]+.01,.25)])
            else:plant=points[:,sole]
            assert abs(plant[:,:,2]).max()<.25
            slip.append(max(np.linalg.norm(plant-plant[i],axis=2).max() for i in (0,-1)))
        assert max(slip)<20
        stats.update(floor=floor,min_body=min_body,slip=slip,bounds=bounds,lifts=lifts,t=trans,r=rot,s=scale)
        if name=='idle':
            sh=[at('arm'+k)[:,2]-at('arm'+k)[0,2] for k in 'LR']
            stats['breaths']=[(left.max(),right.max(),(left+right).argmax()+start) for start in (0,60) for left,right in [[s[start:start+60] for s in sh]]]
            x=at('head')[:,0]-at('head')[0,0]
            stats['sway']=(x.min(),x.argmin(),x.max(),x.argmax())
            gap=[near.distance(samples[i][1],['handL'],['bell']) for i in range(76,81)]
            stats['gap']=min(gap),max(gap)
        else:
            def delta(n,t):
                i=a.ids[n]
                return Q.T@(samples[t][0][i]@a.inv[i-1])[:3,:3]@Q
            def yaw(n,t):
                r=delta(n,t)
                return np.degrees(np.arctan2(r[1,0],r[0,0]))
            lead=np.array([[yaw(n,t)-yaw(n,0) for n in ('neck3','horn','chest')] for t in range(8,29)])
            stats['yaw']=lead.mean(0)
            tip=np.degrees(2*np.arcsin(carrier[:,2]))
            stats['tip']=abs(tip.min()),tip.argmin(),tip.max(),tip.argmax()
            stats['swing']=[np.argmax([np.degrees(np.arctan2(r[2,1],r[2,2])) for r in [delta('bell',i) for i in range(start,start+18)]])+start for start in (0,18)]
        print(name,stats,flush=True)
        result[name]=stats
    return result

if __name__=='__main__':inspect()
