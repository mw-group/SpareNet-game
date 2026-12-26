import bpy,numpy as np,os
from motion import *
from mathutils.bvhtree import BVHTree
def near(V,F,T):
    tree=BVHTree.FromPolygons(V.tolist(),F.tolist(),all_triangles=True)
    crossing=[(i,j) for i,j in tree.overlap(tree) if i<j and set(F[i]).isdisjoint(F[j])]
    normal=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    n=np.zeros_like(V)
    adj=[set() for _ in V]
    for col in F.T:np.add.at(n,col,normal)
    for f in F:
        for i in f:adj[i].update(f)
    n/=np.maximum(1.e-10,np.linalg.norm(n,axis=1,keepdims=True))
    tight=[]
    for j,p in enumerate(V):
        if not adj[j]:continue
        for x,no,i,d in tree.find_nearest_range(p,6):
            if not adj[j].isdisjoint(F[i]) or n[j]@np.array(no)<.65:continue
            tight.append((str(T[i]),j,i,round(d,2)))
    shells=[]
    seen=set()
    for i,a in enumerate(adj):
        if not a or i in seen:continue
        group=[i];seen.add(i)
        for j in group:
            for k in adj[j]-seen:group.append(k);seen.add(k)
        shells.append(len(group))
    print('Shells',shells,'crossing',len(crossing),'near',len(tight),tight[:15])
    assert not crossing and not tight
def validate(skins,D):
    bindings=list(map(bind,skins))
    for (p,w),key in zip(bindings,D):
        F,tag,st,uv,N=D[key]
        xyz=np.c_[uv.reshape(-1,2)*1024,np.zeros(3*len(F))]
        tree=BVHTree.FromPolygons(xyz.tolist(),np.arange(3*len(F)).reshape(-1,3).tolist(),all_triangles=True)
        hits=[(i,j) for i,j in tree.overlap(tree) if i<j and set(F[i]).isdisjoint(F[j])]
        print(key,'UV overlaps',len(hits))
        assert not hits
        print('rest',key,p[:,:3].min(0),p[:,:3].max(0));near(p[:,:3],*D[key][:2])
        print('talk',key);near(skin((p,w),matrices(frame())),*D[key][:2])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-bowls.glb'))
    arm=bpy.data.objects['sw-human']
    print('import',[(a.name,a.frame_range[:]) for a in bpy.data.actions],len(arm.data.bones))
    assert len(arm.data.bones)==32
    for act in bpy.data.actions:
        arm.animation_data.action=act
        if len(act.slots):arm.animation_data.action_slot=act.slots[0]
        n=act.name.split('_')[0]
        if n not in LENGTHS:continue
        assert act.frame_range[1]==LENGTHS[n]
        for t in [0,LENGTHS[n]//2,LENGTHS[n]]:
            sc.frame_set(t)
            dg=bpy.context.evaluated_depsgraph_get()
            for key,b in zip(D,bindings):
                F,tag,st,uv,N=D[key]
                i=np.unique(np.c_[F.ravel(),uv.reshape(-1,2)],axis=0)[:,0].astype(int)
                target=skin(b,matrices(frame(n,t)))[i]*np.array([-.001,-.001,.001])
                ob=bpy.data.objects[key].evaluated_get(dg)
                x=np.array([ob.matrix_world@v.co for v in ob.data.vertices])
                print('deviation',n,t,key,round(np.max(abs(x-target))*1000,5),'mm')

def between_samples(skins,D):
    """Evaluate the actual GLB sampler output at the quarter points between its keys."""
    validate(skins,D)
    sc=bpy.context.scene
    arm=bpy.data.objects['sw-human']
    index=[]
    for k in D:
        F,tag,st,uv,N=D[k]
        ids=np.unique(np.c_[F.ravel(),uv.reshape(-1,2)],axis=0)[:,0].astype(int)
        back=np.zeros(len(N),int);back[ids]=np.arange(len(ids))
        index.append(back)
    for act in bpy.data.actions:
        arm.animation_data.action=act
        if len(act.slots):arm.animation_data.action_slot=act.slots[0]
        n=act.name;cross=[];legs=[];pot=[];moving_bowl=[]
        for t in np.arange(.25,LENGTHS[n],.25):
            if t==int(t):continue
            sc.frame_set(int(t),subframe=float(t%1))
            dg=bpy.context.evaluated_depsgraph_get()
            v=[]
            for obname,back in zip(D,index):
                ob=bpy.data.objects[obname].evaluated_get(dg)
                p=np.empty((len(ob.data.vertices),3),dtype='f')
                ob.data.vertices.foreach_get('co',p.ravel())
                v.append(p[back]*np.array([-1000,-1000,1000]))
            hits=contacts(v,D)
            if hits:cross.append((t,dict(hits)))
            F,T=D['body'][:2]
            legs.append(v[0][np.unique(F[np.char.startswith(T,'straw')|((T=='apron')&(D['body'][2][:,:,1].min(1)>=2))])])
            wt=weights(skins[1])
            pot.append(v[1][wt[:,0]>.5])
            bowl=v[1][wt[:,0]<.5].mean(0)
            moving_bowl.append(bowl)
        a=np.array(moving_bowl)
        print('Interframe',n,'seat and shins',np.ptp(legs,axis=0).max(),'fixed table',np.ptp(pot,axis=0).max(),'bowl travel',np.ptp(a,axis=0),'hits',len(cross),cross[:9])
        assert not cross and np.ptp(legs,axis=0).max()<5 and np.ptp(pot,axis=0).max()<.01
