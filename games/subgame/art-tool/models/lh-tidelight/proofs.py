import bpy,sculpt as sc,math,pose,mesh,numpy as np
from mathutils import Matrix,Vector
def skin(d,b):
    weights=np.array([[w.get(d['nodes'][j]['name'],0) for j in d['skins'][0]['joints']] for w in sc.W])
    def sample(act,t):
        mat=np.array(list(pose.pose(d,b,next(a for a in d['animations'] if a['name']==act),t).values()))
        return np.einsum('ijk,ik->ij',(weights@mat.reshape(len(mat),16)).reshape(-1,4,4),np.c_[np.array(sc.P)*.001,np.ones(len(sc.P))])[:,:3]
    return sample
def posed(obs,groups,P):
    out=[]
    for o in obs:
        idx=list(dict.fromkeys(i for key,t,l,u in groups if key==o.name for i in l))
        me=o.data.copy()
        me.vertices.foreach_set('co',np.asarray(P[idx],np.float32).ravel())
        me.update()
        ob=bpy.data.objects.new('posed',me)
        bpy.context.scene.collection.objects.link(ob)
        out.append(ob)
    return out
def turn(groups,obs,path,render):
    d,b=pose.readfile(path('refs/kid.glb'));fn=skin(d,b)
    for a,t in [('stand',0),('caught',0),('run',.23),('cheer',.31),('jump',0),('fly',0),('stumble',.42),('slide',0)]:
        P=fn(a,t)
        print(a,np.round(P.min(0),2),np.round(P.max(0),2))
        mesh.diagnose(groups,P*1000)
        O=posed(obs,groups,P)
        center=(P.min(0)+P.max(0))*.5
        scale=2.26*4
        render('tmp/'+a,O,[(0,0),(-90,0),(180,14),(-37,7)],1620,500,scale,(0,center[1],center[2]))
        for o in O:bpy.data.objects.remove(o,do_unlink=True)
