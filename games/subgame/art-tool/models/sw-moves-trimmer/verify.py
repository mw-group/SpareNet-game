"""Independent GLB traversal. The input is baked local quaternion + translation channels."""
from actions import *
from collections import defaultdict
import hashlib

def interpolated(q,t,u):
    i=np.clip(np.searchsorted(t,u)-1,0,len(t)-2)
    a,b=q[i],q[i+1]
    f=np.clip((u-t[i])/(t[i+1]-t[i]),0.,1.)[:,None]
    if a.shape[1]==3:return mix(a,b,f)
    dot=(a*b).sum(1,keepdims=True)
    assert np.min(dot)>0
    ang=np.arccos(np.clip(dot,0,1-1e-15))
    w=(a*np.sin(ang*(1-f))+b*np.sin(ang*f))/np.sin(ang)
    x,y,z,w=(w/np.linalg.norm(w,axis=1,keepdims=True)).T
    return np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],
                     [2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],
                     [2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]]).transpose(2,0,1)
def angle(x,y):
    return np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',x,y)/np.linalg.norm(x,axis=1)/np.linalg.norm(y,axis=1),-1,1)))
def contacts(n,s):
    track=acts[n].feet['R' if s>0 else 'L']
    intervals=[]
    for j,(t,vv) in enumerate(zip(track.time,track.v)):
        end=track.time[j+1] if j+1<len(track.time) else acts[n].N
        if n=='die':end=min(end,45)
        if end<=t:continue
        other=track.v[min(j+1,len(track.v)-1)]
        if vv[2] not in [71,80.5,163] or vv[2]!=other[2]:continue
        if intervals and intervals[-1][1]==t:intervals[-1][1]=end
        else:intervals.append([t,end])
    return intervals
def readout(bvh=None,step=.125):
    target=Path('out/sw-moves-trimmer.glb')
    doc,data=read(target)
    assert all(g[k]==doc[k] for k in g if k not in ('animations','buffers','bufferViews','accessors'))
    cut=doc['bufferViews'][8]['byteOffset']
    assert doc['bufferViews'][:8]==g['bufferViews'][:8] and doc['accessors'][:7]==g['accessors'][:7]
    assert buf[:cut]==data[:cut]
    def ar(i):
        a=doc['accessors'][i];w=doc['bufferViews'][a['bufferView']]
        return np.frombuffer(data,{5126:'f',5121:'u1',5123:'<u2'}[a['componentType']],count=w['byteLength']//{5126:4,5121:1,5123:2}[a['componentType']],offset=w.get('byteOffset',0)).reshape(a['count'],-1)
    p,ind,ix=np.unique(ar(0)@S,axis=0,return_index=True,return_inverse=True)
    # Use the same welded ordering as the Blender BVH.
    P=np.column_stack((p,np.ones(len(p))))
    J=np.array([names.index(g['nodes'][j]['name']) for j in skin['joints']])[ar(3)[ind]]
    W=ar(4)[ind]
    assert list(acts)==[an['name'] for an in doc['animations']]
    proof={};connect={}
    bindInv={g['nodes'][j]['name']:b.reshape(4,4).T for j,b in zip(skin['joints'],ar(6))}
    for an in doc['animations']:
        n=an['name'];act=acts[n]
        def get(ch):
            a=an['samplers'][ch['sampler']]
            assert a['interpolation']=='LINEAR'
            v=ar(a['output']).astype(float)
            t=ar(a['input']).ravel().astype(float)*30
            assert t[0]==0 and abs(t[-1]-act.N)<.0001
            assert np.diff(t).min()>0
            return t,v
        keys={(g['nodes'][ch['target']['node']]['name'],ch['target']['path']):get(ch) for ch in an['channels']}
        assert keys.keys()==first.keys()
        ts=np.unique(np.round(np.r_[np.arange(0,act.N+1e-6,step),keys['root','rotation'][0]],4))
        world={}; matrices=[];peak=0
        for bone,(parent,_,_) in bones.items():
            t,r=keys[bone,'rotation']
            assert np.abs(np.linalg.norm(r,axis=1)-1).max()<.000001
            if bone=='root':assert np.all(r==first['root','rotation'])
            if act.begin==idle:assert np.allclose(r[0],first[bone,'rotation']) or np.allclose(-r[0],first[bone,'rotation'])
            if act.end==idle:assert np.allclose(r[-1],first[bone,'rotation']) or np.allclose(-r[-1],first[bone,'rotation'])
            assert np.array_equal(r[0],r[1]) and np.array_equal(r[-1],r[-2])
            m=np.tile(np.eye(4),(len(ts),1,1))
            m[:,:3,:3]=interpolated(r,t,ts)
            m[:,:3,3]=interpolated(*keys[bone,'translation'][::-1],ts) if bone=='hips' else doc['nodes'][ids[bone]].get('translation',(0,0,0))
            if parent:m=world[parent]@m
            world[bone]=m
            matrices.append(m@bindInv[bone])
        M=np.stack(matrices,axis=1)
        D=M[:,:,:3,:].copy()
        D[:,:,:3,:3]=S@M[:,:,:3,:3]@S
        D[:,:,:3,3]=M[:,:,:3,3]@S
        connect[n]=D[[0,-1]];travel=np.array([act.dist(t) for t in ts])
        def loc(b):return world[b][:,:3,3]@S
        def tip(b):return loc(b)+D[:,names.index(b),:,:3]@delta(b)
        hits=defaultdict(list)
        floor=1000;worst=None;slip=0;peak=0;flex=[[],[]]
        if n in ('notice','clip','clip2','snip'):
            at=abs(ts-{'notice':0,'clip':8,'clip2':7,'snip':9}[n]).argmin()
            width=float(np.ptp(np.einsum('ni,nijk,nk->nj',W,D[at][J],P)[:,0]))
        sampleRow={};turns=[]
        for k,s in sides.items():
            hip=loc('leg'+k);knee=loc('shin'+k);ank=loc('foot'+k)
            flex[0].extend(angle(knee-hip,ank-knee))
            sh=loc('arm'+k);el=loc('fore'+k);wr=loc('cut'+k)
            flex[1].extend(angle(el-sh,wr-el))
            for a,b in [(knee-hip,ank-knee),(el-sh,wr-el)]:
                normals=np.cross(a,b)
                turns.append(float(max(angle(normals[1:],normals[:-1]))))
            support=P[(np.abs(P[:,2])<.00001)&(P[:,0]*s>0)]
            assert len(support)
            sole=D[:,names.index('foot'+k)]@support.T
            sole[:,1]+=travel[:,None]
            for a,b in contacts(n,s):
                ii=(ts>=a-.0001)&(ts<=b+.0001)
                slip=max(slip,np.linalg.norm(np.ptp(sole[ii],axis=0),axis=0).max()*1e3)
            for q in ['cut','edge']:
                pos=tip(q+k);position=pos.copy()
                position[:,1]+=travel
                vel=np.linalg.norm(np.diff(position,axis=0),axis=1)*30/np.diff(ts)
                tmax=vel.argmax()
                if act.travel and (n!='snip' or s>0):
                    print(q+k,round(float(vel[tmax]),2),round(float(ts[tmax]+ts[tmax+1])/60,5),flush=True)
                    if max(vel)>peak:
                        peak=max(vel);peakAt=(ts[tmax]+ts[tmax+1])/60;winner=q+k
            if n in ('clip','snip','clip2'):
                for t in {'clip':[21],'snip':[21,22.55],'clip2':[16.1]}[n]:
                    q=(tip('cut'+k)+tip('edge'+k))*.5
                    sampleRow[k+str(t)]=q[abs(ts-t).argmin()].round(4).tolist()
        for i,mat in enumerate(D):
            pts=np.einsum('ni,nijk,nk->nj',W,mat[J],P)
            low=pts[:,2].min()*1000
            if low<floor:
                floor=low;worst=(float(ts[i]),names[J[pts[:,2].argmin(),0]])
            if bvh:
                for pair in bvh(pts):hits[pair].append(ts[i])
            if n=='clip' and abs(ts[i]-23.4)<1e-6:connect['link']=mat.copy()
        print(n,'slip',round(float(slip),3),'floor',round(float(floor),3),worst,'flex',[(round(min(x),1),round(max(x),1)) for x in flex],sampleRow,flush=True)
        for l,tt in hits.items():
            print(*l,', '.join('%.3f-%.3f'%(a[0],a[-1]) for a in np.split(tt,np.flatnonzero(np.diff(tt)>step+.01)+1)),flush=True)
        proof[n]=dict(samples=len(ts),slip=float(slip),low=float(floor),worst=worst,hits=sum(map(len,hits.values())),
                      knee=[float(min(flex[0])),float(max(flex[0]))],elbow=[float(min(flex[1])),float(max(flex[1]))],pos=sampleRow)
        print('max bend plane step',max(turns))
        proof[n]['bendStep']=max(turns)
        if peak:proof[n].update(width=width,speed=float(peak),at=float(peakAt),winner=winner)
    for n in ['notice','clip','snip','tidy','hurt']:
        assert np.max(abs(connect[n][0]-connect[n][1]))<1e-6
    for a,b in [('link','clip2'),('open','killed'),('killed','rise')]:
        e=np.max(abs((connect[a] if a=='link' else connect[a][-1])-connect[b][0]))
        print(a,b,e)
        assert e<.00001
    if not bvh:Path('tmp/angles.json').write_text(json.dumps({k:d['bendStep'] for k,d in proof.items()}))
    if bvh:Path('tmp/audit.json').write_text(json.dumps([hashlib.sha256(target.read_bytes()).hexdigest(),proof],indent=2))
if __name__=='__main__':readout()
