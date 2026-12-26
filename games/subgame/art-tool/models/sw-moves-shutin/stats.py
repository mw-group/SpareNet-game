from actions import *
def metrics(fn):
 for n,L in DUR.items():
    start={};bad={}
    slip={};angles={};minZ=[]
    for t in np.arange(0,L+.01,.5):
        f=fn(n,t)
        vals=[]
        for m in meshes:
            q=m.skin(f)
            i=q[:,2].argmin()
            vals.append((float(q[i,2]),names[m.main[i]],t))
        minZ.append(min(vals))
        if min(vals)[0]<-.012:bad[t]=min(vals)[1]
        for k in S:
            for limb in ('foot','hand','arm','fore','leg','shin'):
                j=limb+k
                R=f.d[j][1];R=R/np.linalg.norm(R[:,0])
                if t>0:
                    r=(np.trace(start[j].T@R)-1)*.5
                    angle=np.degrees(np.arccos(np.clip(r,-1,1)))
                    if angle>angles.get(j,(-1,0))[0]:angles[j]=angle,t
                start[j]=R
    print(n,'floor',tuple(round(float(x),4) if not isinstance(x,str) else x for x in min(minZ)),'spikes',' '.join('%s:%d/%g'%(k,l,t) for k,(l,t) in angles.items() if l>42))
    if bad:print(str([float(t) for t in bad])[:180])
if __name__=='__main__':metrics(act)
