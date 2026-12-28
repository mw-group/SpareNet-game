import bpy, numpy as np
from mathutils import Matrix,Vector
import math
def setpose(sc,rig,name,f):
    rig.data.pose_position='POSE'
    a=rig.animation_data
    a.use_nla=False
    a.action=None
    for p in rig.pose.bones:p.matrix_basis=Matrix.Identity(4)
    a.action=bpy.data.actions[name]
    a.action_slot=a.action.slots[0]
    sc.frame_set(int(f),subframe=f%1)
    bpy.context.view_layer.update()
def bounds(obs,c,a,b):
    dep=bpy.context.evaluated_depsgraph_get()
    d=Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)))
    m=(-d).to_track_quat('-Z','Y').to_matrix()
    ps=[]
    for ob in obs:
        o=ob.evaluated_get(dep)
        co=np.empty(len(o.data.vertices)*3,'f')
        o.data.vertices.foreach_get('co',co)
        ps.append(co.reshape(-1,3))
    a=np.vstack(ps)@np.array(m)
    low=a.min(0);high=a.max(0)
    return m@Vector(.5*(low+high)),high-low
def fit(view,obs,a,b,w,h,fn,extra=1.09):
    ctr,dim=bounds(obs,None,math.radians(a),math.radians(b))
    sz=max(dim[0]/w,dim[1]/h)*max(w,h)*extra
    return view(a,b,w,h,sz,ctr,fn)
def proof(sc,rig,view,obs,png):
    pics=[]
    for name,ang,el in [('wait',46,9),('lean',139,16),('air',-77,0),('stunt',80,7),('fall',118,35),('cheer',-20,7)]:
        a=bpy.data.actions[name]
        row=[]
        for j,f in enumerate(np.linspace(*a.frame_range,4)):
            setpose(sc,rig,name,f)
            row.append(fit(view,obs,ang,el,420,301,name+str(j)))
        pics.append(np.hstack(row))
    png(np.vstack(pics[::-1]),'tmp/poses.png')
def race(sc,rig,c,view,png):
    c.data.type='PERSP'
    c.data.lens=35
    pictures=[]
    for i,(angle,dist) in enumerate([(180,3),(158,4),(183,5)]):
        setpose(sc,rig,'lean',[3,23,8][i])
        pictures.append(view(angle,14,490,370,dist,(0,-.05,1.00),'race'+str(i)))
    png(np.hstack(pictures),'tmp/race.png')
    c.data.type='ORTHO'
