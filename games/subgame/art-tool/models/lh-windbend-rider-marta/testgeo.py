from build import *
from mathutils import Vector
# Report areas consistently obstructed by another face of the same mechanism.
def check():
    v=np.array(verts)
    f=np.array([a for a,*_ in faces])
    tri=v[f]
    raw=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    fn=raw/np.linalg.norm(raw,axis=1)[:,None]
    def group(f):
        b=next(iter(weights[f[0]]))
        return b if b in ('frame','fork') else 'Marta'
    groups=[group(i) for i in f]
    directions=[]
    samples=104
    for k in range(samples):
        a=2.399963*k;z=(k+.5)*2/samples-1;r=sqrt(1-z*z)
        directions.append(Vector((cos(a)*r,sin(a)*r,z)))
    hidden=[];near=[]
    for g in set(groups):
        ids=np.where(np.array(groups)==g)[0]
        tree=BVHTree.FromPolygons(v,f[ids],all_triangles=True)
        for i in ids:
            n=Vector(fn[i])
            clear=False;close=0
            for a in [tri[i].mean(0),*(tri[i]*.92+tri[i].mean(0)*.08)]:
                p=Vector(a)+n*.01
                for sign in (1,-1):
                    hit,nh,j,d=tree.ray_cast(p,n*sign,4.)
                    if hit and ids[j]!=i and n.dot(nh)>.7 and not set(f[i])&set(f[ids[j]]):close+=1
                if clear:continue
                for vec in directions:
                    if vec.dot(n)>.04 and tree.ray_cast(p,vec)[0] is None:
                        clear=True;break
            if not clear:hidden.append(i)
            if close:near.append((i,close))
    print('hidden',Counter(charts[faces[i][1]][0] for i in hidden))
    print('close',Counter(charts[faces[i][1]][0] for i,k in near))
    for i in hidden:
        if tri[i,0,0]>=0:print('hid',charts[faces[i][1]][0],i,faces[i][2].mean(0).round(1),tri[i].mean(0).round())
    for i,k in near:
        if tri[i,0,0]>=0:print('nr',charts[faces[i][1]][0],i,k,tri[i].mean(0).round())
def motioncheck(rig,s):
    p=np.array(verts)
    f=np.array([a for a,*_ in faces if not any(n in weights[a[0]] for n in ('fork','frame'))])
    names=np.array([charts[c][0] for a,c,*_ in faces[:len(f)]])
    bn=[b.name for b in rig.pose.bones]
    w=np.array([[row.get(k,0) for k in bn] for row in weights])
    base=np.hstack((p,np.ones((len(p),1))*1000))
    rig.data.pose_position='POSE'
    anim=rig.animation_data
    anim.use_nla=False
    for act in bpy.data.actions:
        anim.action=None
        from mathutils import Matrix
        for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
        anim.action=act;anim.action_slot=act.slots[0]
        counts=Counter()
        for fr in range(int(act.frame_range[0]),int(act.frame_range[1])+1,3):
            s.frame_set(fr);bpy.context.view_layer.update()
            m=np.array([rig.pose.bones[nm].matrix @ rig.data.bones[nm].matrix_local.inverted() for nm in bn])
            v=np.einsum('vi,ijk,vk->vj',w,m,base,optimize=True)[:,:3].copy()
            tree=BVHTree.FromPolygons(v,f,all_triangles=True)
            ct=Counter();ij=[]
            for i,j in tree.overlap(tree):
                if i>=j or set(f[i])&set(f[j]):continue
                ct[tuple(sorted([str(names[i]),str(names[j])]))]+=1
                ij.append((i,j))
            counts|=ct
            if act.name in ('stunt','lean','air','wait','cheer') and fr in (0,10,31):print(act.name,fr,ct,ij[:15])
        print('self',act.name,counts)
