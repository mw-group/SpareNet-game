"""Run after publishing. All tests below read the final binary accessor data."""
from inspectpose import *
from collections import defaultdict
def glbcheck(m,original,names):
    assert list(m.clips)==list(names)
    assert len(m.names)==len(bones)==60
    assert len(m.f)<= (8000 if 'talk3' in names else 1200)
    g=m.g
    assert g['extensionsUsed']==['KHR_materials_unlit']
    for attr in ('nodes','skins','materials','meshes','images','textures','scene','scenes'):
        assert g[attr]==original.g[attr]
    original.clear()
    for i in range(len(original.g['bufferViews'])):
        if len(names)==7 and i<=6:continue
        assert m.view(i)==original.view(i)
    for n,clip in m.clips.items():
        assert {(c['target']['node'],c['target']['path']) for c in clip['channels']}=={(j,p) for j in g['skins'][0]['joints'] for p in ['translation','rotation']}
        for c in clip['channels']:
            chan=clip['samplers'][c['sampler']]
            assert chan['interpolation']=='LINEAR'
            times=m.acc(chan['input']).ravel()
            assert np.allclose(times,np.arange(round(durations[n]*30)+1)/30,atol=1.e-6)
            s=m.acc(chan['output'])
            assert np.isfinite(s).all() and len(s)==len(times)
            if c['target']['path']=='rotation':
                assert np.allclose(np.linalg.norm(s,axis=1),1,atol=.00001)
                assert (s[1:]*s[:-1]).sum(1).min()>.96
            if c['target']['node']==m.ids['root']:
                assert np.array_equal(s,np.broadcast_to(s[0],s.shape))
                if c['target']['path']=='translation':assert (s==0).all()
def components(m):
    out={}
    for n in set(x[0] for x in m.parts):
        graph=defaultdict(set)
        for name,tex,f in m.parts:
            if n!=name:continue
            for a,b,c in m.weld[f].tolist():
                graph[a].update([b,c]);graph[b].update([a,c]);graph[c].update([a,b])
        shells=0
        while graph:
            shells+=1;pending=[next(iter(graph))]
            while pending:pending.extend(graph.pop(pending.pop(),[]))
        out[n]=shells
    return out
def angle(A,B,C1):
    u=B-A;v=C1-B
    return np.degrees(np.arccos(np.clip(np.sum(u*v,1)/(np.linalg.norm(u,axis=1)*np.linalg.norm(v,axis=1)),-1,1)))
def bend(A,B,C):
    # Vector from the projected joint on the endpoint chord to the true pivot.
    line=C-A;mid=B-A
    return mid-line*((line*mid).sum(1)/(line*line).sum(1))[:,None]
def audit(m,far=False):
    res={}
    print('components',components(m))
    toes=[];soles=[]
    for k in sides:
        legids=np.where(m.labels=='foot'+k)[0]
        toes.append(legids[m.p[legids,2].argmin()])
        soles.append(legids)
    samples={n:m.solve(n) for n in m.clips}
    for n,data in samples.items():
        if n in once:
            a,b={'up':('idle','look'),'farewell':('look','idle'),'cord':('idle','idle')}.get(n,('look','look'))
            assert np.allclose(data[0],samples[a][0]) and np.allclose(data[-1],samples[b][0])
        else:assert np.array_equal(data[0],data[-1])
        def at(k,x=None):
            D=data[:,m.names.index(k)]
            return D[:,:,:3]@(bones[k][1] if x is None else x)+D[:,:,3]
        elbow=[];knee=[];wrist=[];grip=[];forward=[];below=[]
        for k,s in sides.items():
            forward.extend(-bend(at('leg'+k),at('shin'+k),at('foot'+k))[:,1])
            below.extend(-bend(at('arm'+k),at('fore'+k),at('hand'+k))[:,2])
            elbow.extend(angle(at('arm'+k),at('fore'+k),at('hand'+k)))
            knee.extend(angle(at('leg'+k),at('shin'+k),at('foot'+k)))
            wrist.extend(angle(at('fore'+k),at('hand'+k),at('hand'+k,bones['hand'+k][2])))
            i=np.arange(len(data))/30
            off=np.zeros_like(i,bool)
            if k=='R' and n in ['talk2','talk3']:
                a,b=(.6,6.5) if n=='talk2' else (6.2,8.2)
                off=(i>a)&(i<b)
            grip.extend(np.linalg.norm(at('hand'+k)-at('lamp',v(102*s,-303.8,1163)),axis=1)[~off])
        assert min(forward)>0 and min(below)>0
        check=Check(m);pos0=m.deform(data[0]);diff=0.;contact=0.
        speed=0.;seam=0.
        if n not in once:
            va=m.deform(data[1])-pos0;vb=pos0-m.deform(data[-2])
            speed=max(np.linalg.norm(va-vb,axis=1))
            seam=np.linalg.norm(m.deform(data[0])-m.deform(data[-1]),axis=1).max()
        for i,d in enumerate(data):
            p=m.deform(d)
            check.add(p,i/30)
            for foot in soles:
                if n.startswith('ground'):
                    diff=max(diff,np.linalg.norm(p[foot]-pos0[foot],axis=1).max())
                    contact=max(contact,abs(p[foot,2].min()))
                else:diff=max(diff,np.linalg.norm(p[toes],axis=1).max())
        check.data.pop('lamp-lamp',None)  # bail and lantern are an immutable rigid unit
        check.report(('far-' if far else '')+n)
        def bounds(a):return np.round([min(a),max(a)],4).tolist()
        res[n]=dict(count=len(data),floor=round(float(min(check.ext)),6),slip=round(float(diff),6),contact=round(float(contact),6),
                    elbow=bounds(elbow),knee=bounds(knee),knee_forward=float(min(forward)),elbow_drop=float(min(below)),wrist=bounds(wrist),grip=round(float(max(grip)),6),speed=round(float(speed),6),seam=float(seam),pairs={k:len(l) for k,l in check.data.items()})
        print(res[n],flush=True)
    return dict(triangles=len(m.f),shells=components(m),images=[list(im.shape[:2][::-1]) for im in m.images],clips=res)
def run():
    near=Model('out/sw-moves-guide.glb');far=Model('out/sw-guide-far.glb')
    glbcheck(near,Skin('refs/sw-guide.glb'),durations)
    glbcheck(far,Skin('refs/sw-guide-far.glb'),farset)
    for n in farset:assert np.array_equal(near.solve(n),far.solve(n))
    res=[audit(near),audit(far,True)]
    json.dump(res,open('tmp/audit.json','w'),indent=2)
    return res
if __name__=='__main__':run()
