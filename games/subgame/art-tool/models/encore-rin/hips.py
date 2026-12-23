# Weight the front of the hip as a fan across the pelvis, testing gradients
# against both the symmetric and one-leg flexion before keeping a solution.
from mathutils.bvhtree import BVHTree
def hipfit():
    patch=[f for f in F if all(670<V[i][2]<1174 for i in f)]
    vs=sorted(set(i for f in patch for i in f));inv={old:i for i,old in enumerate(vs)}
    faces=[tuple(inv[i] for i in f) for f in patch]
    mats=[]
    xyz=np.array([V[i] for i in vs])
    names=['hips','thighL','thighR','spine','shinL','shinR']
    original=np.array([[W[i].get(b,0) for b in names] for i in vs])
    for test in ('squat','tuck','kick'):
        pose(test);guide=[]
        for b in names:
            delta=np.array(rig.pose.bones[b].matrix@arm.bones[b].matrix_local.inverted())
            guide.append(xyz@delta[:3,:3].T+delta[:3,3]*1000)
        mats.append(np.stack(guide,axis=1))
    x,y,z=xyz.T
    best=10000;solution=original
    for width in [54,78,100,126]:
        for ramp in [392,438,360,492]:
            for level in [953,930,975]:
                p=np.clip(.5+x/(2*width),0,1)
                p=p*p*(3-2*p)
                tt=np.clip(.5-(z-level)/ramp,0,1)
                al=np.clip((-y-22)/52,0,1)*np.clip((z-755)/77,0,1)*np.clip((1146-z)/58,0,1)
                target=original.copy()
                target[:,0]=1.-tt;target[:,1]=tt*p;target[:,2]=tt*(1-p)
                target[:,3:]=0
                target[:,3]=(1-tt)*original[:,3];target[:,0]-=target[:,3]
                weights=original+(target-original)*al[:,None]
                weights[weights<.0001]=0
                weights/=weights.sum(1)[:,None]
                total=0
                for geom in mats:
                    points=np.einsum('ij,ijk->ik',weights,geom)
                    tree=BVHTree.FromPolygons(points,faces)
                    total+=sum(i<j and set(faces[i]).isdisjoint(faces[j]) for i,j in tree.overlap(tree))
                    if total>=best:break
                if total<best:
                    best=total;solution=weights;params=(width,ramp,level)
                if not best:break
            if not best:break
        if not best:break
    print('hip fan',params,best)
    # Deal with the shared gusset separately. Apply matching falloff on the
    # two sides, preserving the symmetry of the binding.
    def contacts(weights):
        clashed=[]
        for geom in mats:
            points=np.einsum('ij,ijk->ik',weights,geom)
            tree=BVHTree.FromPolygons(points,faces)
            clashed.extend((i,j) for i,j in tree.overlap(tree) if i<j and set(faces[i]).isdisjoint(faces[j]))
        return clashed
    pairs=contacts(solution)
    for passid in range(6):
        if not pairs:break
        region=sorted(set(k for ij in pairs for ijk in ij for k in faces[ijk]))
        print('gusset',len(pairs),np.round(xyz[region]).tolist())
        winner=None;lowest=best
        for k in sorted(region,key=lambda p:abs(x[p])):
            for radius in [36,59,18,88]:
                field=np.exp(-((abs(x)-abs(x[k]))**2+(y-y[k])**2+(z-z[k])**2)/(radius**2))
                field[(abs(z-950)>138)|(field<.025)]=0
                for change in [.026,-.026,.058,-.058,.11,-.11,.18,-.18]:
                    ww=solution.copy()
                    # trade influence between the leg and pelvis
                    r=ww[:,1]+ww[:,2]
                    frac=np.clip(.5+x/72,0,1)
                    frac[r>0]=ww[r>0,1]/r[r>0]
                    dt=np.minimum(np.maximum(field*change,-r),ww[:,0])
                    ww[:,0]-=dt;ww[:,1]+=dt*frac;ww[:,2]+=dt*(1.-frac)
                    ww[ww<.0001]=0
                    ww/=ww.sum(1)[:,None]
                    if np.max((ww>0).sum(1))>4:continue
                    val=len(contacts(ww))
                    if val<lowest:lowest=val;winner=ww
                    if not val:break
                if not lowest:break
            if not lowest:break
        if winner is None:break
        solution=winner;best=lowest;pairs=contacts(solution)
    print('after gusset adjustment',best)
    for j,i in enumerate(vs):
        if np.max(abs(solution[j]-original[j]))<1e-5:continue
        for name in W[i]:groups[name].remove([i])
        W[i]={k:v for k,v in zip(names,solution[j]) if v>0}
        assert len(W[i])<=4
        for k,f in W[i].items():groups[k].add([i],f,'REPLACE')
hipfit()
