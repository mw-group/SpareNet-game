import bpy,math,os
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from form import *
def setact(sc,arm,a,f):
    if a:
        arm.data.pose_position='POSE'
        action=bpy.data.actions[a]
        arm.animation_data.use_nla=False
        arm.animation_data.action=None
        for b in arm.pose.bones:b.matrix_basis=Matrix.Identity(4)
        arm.animation_data.action=action
        arm.animation_data.action_slot=action.slots[0]
        sc.frame_set(f)
    else:arm.data.pose_position='REST'
    bpy.context.view_layer.update()
def check(arm,sc):
    # Inspect all original sample times using the same linear blend rule as glTF.
    arm.animation_data_create()
    weights={b.name:A([d.get(b.name,0) for d in W]) for b in arm.data.bones}
    mats={b.name:b.matrix_local.inverted() for b in arm.data.bones}
    pts=np.column_stack([A(V),np.ones(len(V))])
    g=A([f for k,f,u in F])
    def areas(p):
        t=p[g]
        return np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)
    def edg(p):return np.linalg.norm(p[g[:,1]]-p[g[:,0]],axis=1)
    rest=areas(pts[:,:3])
    ze=edg(pts[:,:3])
    def desc(i):
        t,f,u=F[i]
        return (i,charts[t][0],tuple(np.round(u.mean(0),1).tolist()))
    for act in bpy.data.actions:
        a=act.name;n=int(act.frame_range.y)
        times=list(range(int(act.frame_range.x),n+1))
        extrema=[];colls=[];worst=Counter()
        for frame in times:
            setact(sc,arm,a,frame)
            p=sum((pts@A(b.matrix@mats[b.name])[:3].T)*weights[b.name][:,None] for b in arm.pose.bones)
            ratio=areas(p)/rest
            e=edg(p)/ze
            i,j=ratio.argmin(),ratio.argmax()
            extrema.append((float(ratio[i]),float(ratio[j]),float(e.min()),float(e.max()),frame,int(i),int(j)))
            tree=BVHTree.FromPolygons(p,g[shell[0]],all_triangles=True)
            cx=[(shell[0][i],shell[0][j]) for i,j in tree.overlap(tree) if i<j and not set(g[shell[0][i]])&set(g[shell[0][j]])]
            colls.append(len(cx))
            for i,j in cx:
                worst[i]+=1;worst[j]+=1
        print(a, 'area min/max,edge min/max',np.round(np.min(extrema,axis=0)[:4],2),np.round(np.max(extrema,axis=0)[:4],2), 'min',desc(min(extrema)[5]),'max',desc(max(extrema,key=lambda v:v[1])[6]))
        print('intersect count',min(colls),max(colls),[desc(i) for i,count in worst.most_common(5)])
    setact(sc,arm,None,0)
def study(sc,arm,objs,setupcam,render):
    setupcam(1920,1140,19.2)
    arm.animation_data_create()
    for o in objs:o.hide_render=True
    for i,(a,f,az) in enumerate([('fall',1,33),('fall',5,120),('fall',11,-51),('fall',15,12),('fall',23,35),('fall',29,-114),('fall',35,30),('fall',49,-54),('lean',1,-26),('cheer',17,13),('stunt',11,-47),('wait',13,40)]):
        setact(sc,arm,a,f)
        dep=bpy.context.evaluated_depsgraph_get()
        ob=objs[0].evaluated_get(dep)
        m=bpy.data.meshes.new_from_object(ob,depsgraph=dep)
        new=bpy.data.objects.new('pose',m);sc.collection.objects.link(new)
        mm=Matrix.Rotation(math.radians(22),4,'X')@Matrix.Rotation(math.radians(az),4,'Z')
        pts=np.array([mm@v.co for v in m.vertices][:1076])
        low=pts.min(0);high=pts.max(0);c=(low+high)/2;size=high-low
        k=min(4.65/size[0],3.64/size[2])
        new.matrix_world=Matrix.Translation((-7.2+i%4*4.8,0,3.8-i//4*3.8))@Matrix.Scale(k,4)@Matrix.Translation(-Vector(c))@mm
    render('tmp/study.png')
def relax(arm,sc):
    # Distribute bend strain over adjacent loops. The original bones, their transform
    # samples, the rest surface and the contact vertices all stay fixed.
    arm.animation_data_create()
    bones=list(arm.pose.bones);bind=[b.bone.matrix_local.inverted() for b in bones]
    matrices=[]
    for act,times in [('air',[1]),('cheer',[1,17]),('lean',[1,15,31]),('stunt',[5,11,19]),('wait',[1,17,51]),('fall',[1,7,11,19,25,33,49])]:
        for f in times:
            setact(sc,arm,act,f)
            matrices.append([np.array(b.matrix@inv)[:3] for b,inv in zip(bones,bind)])
    setact(sc,arm,None,0)
    bm=np.asarray(matrices)
    pair=[list(w.keys())[:2] for w in W]
    bi={b.name:i for i,b in enumerate(bones)}
    active=np.array([len(p)==2 and .001<W[i][p[0]]<.999 for i,p in enumerate(pair)])
    g=np.array([[bi[l[0]],bi[l[-1]]] for l in pair])
    w0=np.array([W[i][p[-1]] if active[i] else (0 if len(p)==1 else W[i][p[-1]]) for i,p in enumerate(pair)])
    P=np.array(V)
    pts=np.column_stack((P,np.ones(len(P))))
    lo=np.einsum('pkij,kj->pki',bm[:,g[:,0]],pts)
    hi=np.einsum('pkij,kj->pki',bm[:,g[:,1]],pts)
    grad=hi-lo
    w=w0.copy()
    # Springs along the three edges and three medians of every deforming triangle.
    tris=np.asarray([F[k][1] for k in shell[0]])
    tris=tris[active[tris].any(1)]
    one=np.concatenate([np.roll(tris,i,1) for i in range(3)])
    a,b,c=one.T
    indices=np.concatenate((one,one))
    factors=np.tile(np.array([[1,-1,0],[1,-.5,-.5]]),(1,len(one),1)).reshape(-1,3)
    rest=np.linalg.norm(np.sum(P[indices]*factors[:,:,None],1),axis=1)
    f=factors/np.maximum(rest[:,None],.026)
    dg=[grad[:,ii]*fac[None,:,None] for ii,fac in zip(indices.T,f.T)]
    smooth=4.0
    for step in range(28):
        q=lo+grad*w[None,:,None]
        d=sum(q[:,ii]*fac[None,:,None] for ii,fac in zip(indices.T,f.T))
        r=np.sqrt(np.sum(d*d,2)+1e-6)
        err=r-(rest/np.maximum(rest,.026))[None]
        wt=1+np.where(err<-.32,(-err-.32)*6,0)
        num=smooth*(w-w0)
        den=np.full(len(V),smooth)
        for i,k in enumerate(indices.T):
            jac=np.sum(dg[i]*d,2)/r
            num+=np.bincount(k,(jac*err*wt).sum(0)/len(bm),minlength=len(V))
            den+=np.bincount(k,((jac**2+.08*np.sum(dg[i]**2,2))*wt).sum(0)/len(bm),minlength=len(V))
        w= np.where(active,np.clip(w-.43*num/den,np.maximum(.02,w0-.25),np.minimum(.98,w0+.25)),w0)
    for k in np.flatnonzero(active):W[k]=weight(*pair[k],float(w[k]))
