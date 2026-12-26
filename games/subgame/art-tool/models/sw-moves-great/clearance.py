"""Sweep cloth bones against the final skinned triangles. Propagate clearance
back through the preceding frames so contact has no one-frame jumps."""
from drape import *
def tree(f):
    triangles=skin(body,f)[body['F']]
    a=triangles[:,0];b=triangles[:,1]-a;c=triangles[:,2]-a
    normal=np.cross(b,c)
    def ray(p,dir):
        # one query for a whole fan of rotated test segments
        z=p-a
        plane=(normal*z).sum(1)
        dirs=dir.reshape(-1,3)
        hits=[]
        for d in dirs:
            den=normal@d
            valid=np.flatnonzero((plane*den<=0)&(np.abs(plane)<=abs(den))&(abs(den)>1e-12))
            if len(valid):
                r=z[valid]-(plane[valid]/den[valid])[:,None]*d
                dot=lambda x,y:(x*y).sum(1)
                B=b[valid];C=c[valid]
                bb=dot(B,B);cc=dot(C,C);bc=dot(B,C);pb=dot(r,B);pc=dot(r,C)
                u=pb*cc-pc*bc;v=pc*bb-pb*bc
                hit=np.any((u>=0)&(v>=0)&(u+v<=bb*cc-bc*bc))
            else:hit=False
            hits.append(hit)
        return np.array(hits)
    return ray
def spread(ts,angles,w=.083):
    a=np.asarray(angles)
    return np.max(a[None,:]*np.exp(-((ts[:,None]-ts[None,:])/w)**2),axis=1)
def clear(n,ts,fs):
    if n in names[9:19]:return
    trees=[None]*len(ts)
    def query(i,p,d):
        if trees[i] is None:trees[i]=tree(fs[i])
        return trees[i](p,d)
    for k in cloths:
        sign=-1 if k=='skirtF' else 1
        d=bones[k][2]-bones[k][1]
        for trial in range(2):
            angles=np.zeros(len(fs))
            for i,f in enumerate(fs):
                if k=='cape2':f.attached(k,f.rot(k))
                A=f.pos(k);R=f.rot(k)
                def touches(a):
                    u=R@pitch(a*sign)@d
                    return (A+u)[2]<-.002 or query(i,A,u)[0]
                if touches(0):
                    angles[i]=next((j for j in range(3,78,3) if not touches(j) and not touches(j+3)),0)
            if not angles.any():break
            a=spread(ts,angles,.089 if trial==0 else .05)
            for i,(t,f) in enumerate(zip(ts,fs)):
                blend=1.
                if n not in ('run-hit','fall-hit','roll-hit'):blend*=smooth(t/.103)
                blend*=smooth((dur[n]-t)/.128)
                if n in ('light1','light2'):blend*=smooth(abs(t-(1.08 if n=='light1' else 1.1))/.095)
                if n=='heavy':blend*=smooth((abs(t-.52)-.08)/.075)
                f.d[k]=f.pos(k),f.rot(k)@pitch(sign*a[i]*blend)
            print('cloth sweep',n,k,round(float(max(a))),flush=True)
    # audit the posed controls again after spreading
    bad={}
    for i,f in enumerate(fs):
        for k in cloths:
            if query(i,f.pos(k),f.rot(k)@(bones[k][2]-bones[k][1]))[0]:bad.setdefault(k,[]).append(round(float(ts[i]),3))
    if bad:print('unresolved',n,bad)
if __name__=='__main__':
    from bake import poses
    for n in sys.argv[1:]:poses(n)
