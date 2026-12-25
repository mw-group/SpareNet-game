"""Wind, inertia and gravity of four unsurfaced garment bones, in the control frame."""
from act import *
cloth={'cape1':('chest',(0,-.13,1.42),(0,-.16,1.05)),'cape2':('cape1',(0,-.16,1.05),(0,-.18,.62)),
       'skirtF':('hips',(0,.11,.98),(0,.13,.55)),'skirtB':('hips',(0,-.12,.98),(0,-.15,.55))}
def add_cloth():
    for name,(p,a,b) in cloth.items():bone(name,p,v(*a),v(*b))
def times(n):
    e=lengths[n]
    d=.25 if n in steps or n in ('hurt-big','rise','bounce','parry') else .5
    detail={'roll-light':[.42,1.72,13.36,15.18],'roll':[.63,2.65,13.69,16.85],'roll-heavy':[1.2,4.25,18.48,20.25],
            'backstep':[.56,1.42,7.65,9,9.8],'hurt':[1.15,4.9,8.1,12.9],'hurt-big':[1.25,6.5,6.9,11.75,16.3,19.45,20.3,24.6],
            'down':[2,3.4,3.6,3.8,4.25,11.75,12.25],'drink':[18.6],'guard-hit':[.65,2.25],'guard-broken':[3.25,3.75,4.25,4.75,5.25,5.75,6.25,6.75,7.25,7.75,8.25,8.75,9.25,9.75,10.25,10.75,11.25,11.75,12.25],'rise':[10.6,15.8],'bounce':[2.55,3.1]}
    if n in steps:
        close={'roll-heavy':[(3.75,8.5),(16,19.5)],'roll-light':[(5,9),(13,15.6)],
               'roll':[(4,8),(12,14.5)],'backstep':[(6.75,9.5)]}
        for l,h in [(0,2.5)]+close[n]:detail[n].extend(np.arange(l+.125,h,.25))
    return np.unique(np.round(np.r_[np.arange(0,e,d),detail.get(n,[]),e],5))
mesh=reference.meshes[0]
faces=mesh['F']
edges=np.unique(np.sort(np.r_[faces[:,[0,1]],faces[:,[1,2]],faces[:,[0,2]]],1),axis=0)
# Restrict the collision section to torso and legs.
edges=edges[np.all((abs(mesh['P'][:,0])<.185)[edges],axis=1)]
def limit(xyz,origin,R,direction,length):
    # The cross section on the plane of swing sets the grazing angle.
    q=(xyz-origin)@R
    m=q[:,0][edges]
    x,y=edges[(m[:,0]>=0)!=(m[:,1]>=0)].T
    w=q[x,0]/(q[x,0]-q[y,0])
    cut=mix(q[x],q[y],w[:,None])
    sides=direction*cut[:,1]
    drop=-cut[:,2]
    radius=np.hypot(sides,drop)
    mask=(radius<length+.076)&(sides>-.014)&(drop>.024)
    return np.max(np.degrees(np.arctan2(sides[mask]+.011,drop[mask])),initial=-20.)
def sample(n):
    ts=times(n)
    fs=[pose(n,t) for t in ts]
    skin=[points(mesh,f) for f in fs]
    drifts=[]
    for garment,(parent,a,b) in cloth.items():
        iscape=garment.startswith('cape')
        front=garment=='skirtF'
        d=1 if front else -1
        carrier='chest' if iscape else 'hips'
        delay={'cape1':2.5,'cape2':4,'skirtF':2,'skirtB':3}[garment]
        L=norm(v(*b)-v(*a));theta=degrees(atan2(abs(b[1]-a[1]),a[2]-b[2]))
        anchor=[];desired=[];clearance=[]
        for i,(f,t) in enumerate(zip(fs,ts)):
            f.attached(garment)
            w=f.pos(garment);anchor.append(w)
            j=ts.searchsorted(max(t-delay,0))
            lag=fs[j]
            R=f.rot(carrier)
            velocity=f.pos(carrier)-lag.pos(carrier)+(travel(n,t)-travel(n,ts[j]))*Y
            # Fade only the inertial part for a clean hand-off between actions.
            blend=smooth((ts[-1]-t)/min(5,ts[-1]*.32))*smooth(t/1.2)
            drag=R.T@velocity*blend
            grav=R.T@-Z
            behind=R.T@lag.rot(carrier)@-Z
            a0=12 if iscape else (14 if front else 10)
            phi=a0+32*d*grav[1]+blend*17*d*behind[1]-d*(68 if iscape else 51)*drag[1]
            if garment=='cape2':phi+=6*blend+14*d*grav[1]-17*d*drag[1]
            if front:
                # Rest the front panel against the leading knee, even when splayed.
                angles=[(R.T@(lag.pos('shin'+k)-lag.pos('leg'+k)))[1] for k in sides]
                phi+=24*max(0,max(angles))*(blend if i else 0)
            if garment=='cape2':phi=max(-2,phi)
            else:phi=max(3,phi)
            desired.append(min(82,phi))
            clearance.append(limit(skin[i],w,R,d,L))
        # Ease into contact ahead of a hard constraint instead of snapping at it.
        tc=np.abs(ts[:,None]-ts[None,:])
        weights=np.exp(-(tc/1.08)**2)
        avg=weights@np.array(desired)/weights.sum(1)
        required=np.max(np.array(clearance)-tc*22,axis=1)
        swing=np.maximum(required,avg)
        for i,(f,t) in enumerate(zip(fs,ts)):
            env=smooth(t/2)*smooth((ts[-1]-t)/2)
            phi=mix(max(clearance[i],desired[i]),swing[i],env)
            if i not in (0,len(fs)-1):phi=max(required[i],phi)
            f.d[garment]=(anchor[i],f.rot(carrier)@pitch(-d*(phi-theta)))
    return ts,fs
if __name__=='__main__':
    add_cloth()
    for n in duration:
        ts,fs=sample(n)
        print(n,*max((*maxturn(f,fs[ts.searchsorted(t+1-1e-5)]),t) for t,f in zip(ts,fs) if t+1<=ts[-1]))
