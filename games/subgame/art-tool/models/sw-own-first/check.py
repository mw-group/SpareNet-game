"""Read the finished GLB, including subframe interpolation, independently of bpy."""
from choreo import *
import io
from PIL import Image
from collections import defaultdict
def bend(f,joint,distal):
    a=f.rot(joint)@rest[joint][1]
    b=f.rot(distal)@rest[distal][1][:,0]
    return degrees(atan2(-a[:,1]@b,a[:,0]@b))
def angle_between(A,B):
    return np.degrees(np.arccos(np.clip((np.einsum('...ij,...ij->...',A,B)-1)/2,-1,1)))
def prop(f,i):return f.pos('gripR')+direction(f)*[.5,1.42,.34][i]
def rotset(f):return np.stack([f.rot(p).T@f.rot(n) if p else f.rot(n) for n,(p,*_) in bones.items()])
def verify(a,i,details=True):
    name,d=list(clips.items())[i];ts,data=a.clips[name]
    assert abs(ts[-1]-d)<1e-6 and all((a.ids[n],'rotation') in data for n in bones)
    weapon=Asset('refs/sw-'+weapons[i]+'.glb').meshes[0];mesh=a.meshes[0]
    tt=np.unique(np.round(np.r_[ts,np.arange(0,d,1/240)],7))
    fs=[a.pose(name,t) for t in tt];rot=np.stack([rotset(f) for f in fs])
    err=[norm(f.pos('gripR')-.24*direction(f)-f.pos('gripL')) for f in fs]
    u=np.arange(0,len(tt),1);idx=np.where(tt<=d-1/30+1e-7)[0]
    endidx=np.searchsorted(tt,tt[idx]+1/30-1e-7)
    turns=angle_between(rot[idx],rot[endidx])
    hits=[(.46,.58),(.92,1.04),(.32,.46)][i]
    normal=turns[(tt[idx]+1/30<hits[0])|(tt[idx]>hits[1])]
    assert max(norm(f.pos('root')) for f in fs)<1e-7
    if details:
        for j,n in enumerate(bones):
            if max(turns[:,j])>43:print(n,'%.1f @ %.4f normal %.1f'%(max(turns[:,j]),tt[idx[turns[:,j].argmax()]],max(normal[:,j])))
    bodyz=np.array([skin(mesh,f)[:,2].min() for f in fs])
    weaponz=np.array([mount(weapon,f)[:,2].min() if i!=2 or t<.42 or t>=.86 else 99 for f,t in zip(fs,tt)])
    bends=[[bend(f,n+k,m+k) for f in fs for k in sides] for n,m in [('leg','shin'),('arm','fore')]]
    ref=great if i==1 else start
    edgemax=max(norm(f.pos(n)-ref.pos(n)) for n in bones for f in [fs[0],fs[-1]])
    holdlist=[[(.14,.24)],[(.44,.60),(1.12,1.36)],[(.18,.32)]][i]
    held=max(norm(f.rot(n)-a0.rot(n))+norm(f.pos(n)-a0.pos(n)) for b,e in holdlist for a0 in [a.pose(name,b)] for f,t in zip(fs,tt) if b<=t<=e for n in bones)
    slips=[]
    plant=[sample(i,t).plant for t in tt]
    for k in sides:
        isplanted=False
        for t,f,planting in zip(tt,fs,plant):
            if not planting[k]:
                isplanted=False;continue
            # Local forefoot contact patch relative to the ankle.
            p=f.pos('foot'+k)+f.rot('foot'+k)@v(0,.189,-.08)+Y*travel(i,t)
            if not isplanted:anchor=p;isplanted=True
            slips.append((norm(p-anchor),t,k))
    slip=max(slips)
    print(name,'contact drift',slip,'floor body',min(bodyz),tt[bodyz.argmin()],'weapon',min(weaponz),tt[weaponz.argmin()],'bend',[(min(b),max(b)) for b in bends])
    print('grasp',max(err) if i==1 else 'n/a','edges mm',edgemax*1000,'hold',held)
    p=np.array([prop(f,i) for f in fs]);spd=np.linalg.norm(np.diff(p,axis=0),axis=1)/np.diff(tt)
    print('max tip speed',spd.max(),tt[spd.argmax()])
    return locals()
if __name__=='__main__':
 a=Asset('out/sw-own-first.glb')
 for i in range(3):verify(a,i)
