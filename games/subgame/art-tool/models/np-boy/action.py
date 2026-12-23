# Armature definition in the same drawing units as the loft.
joints={};parent={};end={}
def bone(name,a,b,pr=None):
    joints[name]=Vector(xyz(*a))
    end[name]=Vector(xyz(*b))
    parent[name]=pr
bone('hips',(0,2,478),(0,0,407))
bone('spine',(0,0,407),(0,4,312),'hips')
bone('chest',(0,4,312),(0,1,199),'spine')
bone('neck',(0,1,199),(0,-4,150),'chest')
bone('head',(0,-4,150),(0,-10,45),'neck')
sides=((1,'.L'),(-1,'.R'))
for s,su in sides:
    bone('shoulder'+su,(s*24,2,229),(s*96,4,247),'chest')
    bone('upper_arm'+su,(s*96,4,247),(s*126,9,382),'shoulder'+su)
    bone('forearm'+su,(s*126,9,382),(s*130,-20,504),'upper_arm'+su)
    bone('hand'+su,(s*130,-20,504),(s*126,-25,574),'forearm'+su)
    bone('thigh'+su,(s*49,2,478),(s*53,-5,688),'hips')
    bone('shin'+su,(s*53,-5,688),(s*57,0,917),'thigh'+su)
    bone('foot'+su,(s*57,0,917),(s*66,-91,964),'shin'+su)
rig=bpy.data.objects.new('Guest',bpy.data.armatures.new('Guest'))
scene.collection.objects.link(rig);obj.select_set(False)
bpy.context.view_layer.objects.active=rig;rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for name,p in joints.items():
    b=rig.data.edit_bones.new(name)
    b.head=p;b.tail=end[name]
    if parent[name]:b.parent=rig.data.edit_bones[parent[name]]
bpy.ops.object.mode_set(mode='OBJECT')
obj.parent=rig
modif=obj.modifiers.new('Skin','ARMATURE');modif.object=rig
names=list(joints)
vg={b:obj.vertex_groups.new(name=b) for b in names}
def smooth(x,a,b):
    r=soft((x-a)/(b-a));return r*r*(3-2*r)
def influence(i):
    x,y,h=P[i]
    z=groups[i];tag=tags[i]
    s='.L' if x>0 else '.R'
    def wt(a,b,t):return {a:1-t,b:t}
    if z=='head':
        if i in head[-1]:return wt('neck','head',.58)
        return {'head':1}
    if z.startswith('arm'):
        if h<330:
            w=smooth(h,205,307)
            w=.36+.64*w
            return wt('shoulder'+s,'upper_arm'+s,w)
        if h<440:
            return wt('upper_arm'+s,'forearm'+s,smooth(h,342,418))
        return wt('forearm'+s,'hand'+s,smooth(h,474,529))
    if z.startswith('leg'):
        if h<639:return wt('hips','thigh'+s,smooth(h,428,563))
        if h<799:return wt('thigh'+s,'shin'+s,smooth(h,645,730))
        return wt('shin'+s,'foot'+s,smooth(h,869,926))
    if tag=='body0':return wt('neck','head',.08)
    if tag=='body1':return wt('chest','neck',.54)
    if h<313:
        w=smooth(abs(x),42,98)*smooth(h,313,240)
        a=w*.20*smooth(h,208,261)
        return {'chest':1-w,'shoulder'+s:w-a,'upper_arm'+s:a}
    if h<370:return wt('chest','spine',smooth(h,306,376))
    if h<435:return wt('spine','hips',smooth(h,368,434))
    # The inseam belongs to the pelvis and to both thighs.
    w=smooth(h,432,561)*(.52+.48*smooth(abs(x),3,47))
    l=smooth(x,-27,27)
    return {'hips':1-w,'thigh.L':w*l,'thigh.R':w*(1-l)}
weights=[]
for i in range(len(P)):
    w={k:float(v) for k,v in influence(i).items() if v>.0001}
    norm=sum(w.values());w={k:v/norm for k,v in w.items()}
    weights.append(w)
    for k,v in w.items():vg[k].add([i],v,'REPLACE')
print('Max influences',max(map(len,weights)),flush=True)
# Build analytic stances. Integrating the ankle height with respect to pitch
# rolls the fulcrum over the actual sole vertices, including heel and toe.
def X(a):return Quaternion((1,0,0),radians(a))
def Y(a):return Quaternion((0,1,0),radians(a))
def Z(a):return Quaternion((0,0,1),radians(a))
def blend(a,b,u):return a+(b-a)*u
shoe=np.array([tuple(Vector(xyz(*P[i]))-joints['foot.L']) for i,g in enumerate(groups) if g=='leg1' and P[i][2]>970])
angles=np.linspace(-.5,.75,2501)
height=-np.min(sn(angles[:,None])*shoe[:,1]+cs(angles[:,None])*shoe[:,2],axis=1)
rolling=-np.cumsum(height)*.0005+.00025*height
rolling-=rolling[1000]
def foot_path(s,phase):
    f=phase%36
    if f<=20:
        pitch=-13*(1-smooth(f,0,4))+19*smooth(f,14,20)
        swing=0;travel=(f-10)*.8/30
    else:
        a=(f-20)/16
        pitch=19+4*smooth(f,20,24)-36*smooth(f,24,35)
        swing=.026*sin(pi*a)**2
        travel=(f-10)*.8/30-.96*smooth(f,20,36)
    r=radians(pitch)
    cy=travel+.025+np.interp(r,angles,rolling)
    cz=swing+np.interp(r,angles,height)
    return Vector((s*57*S,cy,cz)),X(pitch)
def solve_leg(su,start,tip):
    a=joints['shin'+su]-joints['thigh'+su]
    b=joints['foot'+su]-joints['shin'+su]
    d=tip-start;L=d.length
    reach=(a.length**2-b.length**2+L**2)/(2*L)
    plane=d.normalized()
    forward=Vector((0,-1,0))
    bend=(forward-plane*forward.dot(plane)).normalized()
    knee=plane*reach+bend*sqrt(max(a.length**2-reach**2,0))
    assert L<a.length+b.length+1e-5,(L,a.length+b.length)
    return a.rotation_difference(knee),b.rotation_difference(d-knee)
def ease(t,a,b):
    t=soft((t-a)/(b-a));return t*t*t*(t*(6*t-15)+10)
def motion(clip,f,n):
    t=f/n
    move=Vector((0.,0.,0.))
    rot={b:Quaternion() for b in names}
    if clip=='walk':
        phase=f*2*pi/n
        q=cos(phase);w=sin(phase)
        rot['hips']=Z(-4.3*q)@Y(1.4*w)
        rot['spine']=Z(-1.8*q)@Y(-1.2*w)@X(2.)
        rot['chest']=Z(4.5*q)@Y(-1.7*w)@X(2.5)
        rot['neck']=Z(2*q)@Y(-.9*w)@X(1.1)
        rot['head']=Z(1.6*q)@Y(-.6*w)@X(1.2+.98*cos(2*phase-.8))
        move=Vector((.022*sin(phase-.1),-.003,0))
        targets={}
        drops=[]
        for s,su in sides:
            p,rot['foot'+su]=foot_path(s,f+(18 if s==-1 else 0))
            start=joints['hips']+move+rot['hips']@(joints['thigh'+su]-joints['hips'])
            targets[su]=p,start
            diff=start-p
            maxL=(end['thigh'+su]-joints['thigh'+su]).length+(end['shin'+su]-joints['shin'+su]).length
            drops.append(diff.z-sqrt((maxL-.004)**2-diff.x**2-diff.y**2))
        # Soft minimum between the natural pelvic arc and both reach constraints.
        want=.008+.030*cos(phase+.095)**2
        move.z=-math.log(sum(exp(z*260) for z in drops+[want]))/260
        for s,su in sides:
            p,start=targets[su]
            start.z+=move.z
            rot['thigh'+su],rot['shin'+su]=solve_leg(su,start,p)
            armwave=s*cos(phase-.20)
            rot['shoulder'+su]=Z(5.3*q)@Y(-1.5*w)@X(2)
            rot['upper_arm'+su]=Y(-s*1.8)@X(12*armwave+1.2)
            rot['forearm'+su]=Y(-s*2.2)@X(15*s*cos(phase-.36)-3.3)
            rot['hand'+su]=Y(-s)@X(14*s*cos(phase-.53)-2)
    elif clip=='turn':
        amt=ease(t,.077,.875)
        lead=sin(pi*amt)
        rot['neck']=Z(-31*amt)@X(2.0*lead)
        rot['head']=Z(-70*amt)@X(3.2*lead)@Y(-1.9*lead)
    elif clip=='stand':
        inhale=.5-.5*cos(2*pi*t)
        rot['spine']=X(-.50*inhale)
        rot['chest']=X(-1.18*inhale)
        rot['neck']=X(-.52*inhale)
        rot['head']=X(-.15*inhale)
        for s,su in sides:
            rot['shoulder'+su]=Y(-s*1.6*inhale)@X(-.8*inhale)
            rot['upper_arm'+su]=Y(-s*.39*inhale)@X(-.27*inhale)
            rot['forearm'+su]=X(-.5*inhale)
            rot['hand'+su]=X(-.2*inhale)
    elif clip=='bow':
        def curtsy(lag):return ease(t,.05+lag,.43+lag)-ease(t,.55+lag,.955+lag)
        bow=curtsy(0)
        rot['spine']=X(bow*16)
        rot['chest']=X(bow*23)
        rot['neck']=X(bow*27+3*curtsy(-.04))
        rot['head']=X(24*bow+13*curtsy(-.04))
        for s,su in sides:
            rot['shoulder'+su]=X(22*bow)
            rot['upper_arm'+su]=X(11*curtsy(.02))@Y(-1.9*bow*s)
            rot['forearm'+su]=X(5*curtsy(.03))@Y(-1.5*bow*s)
            rot['hand'+su]=X(4.2*curtsy(.04))
    return rot,move
duration={'stand':120,'walk':36,'turn':90,'bow':75}
# Convert absolute rotations to the local axes of Blender edit bones.
basis={b:rig.data.bones[b].matrix_local.to_quaternion() for b in names}
def channels(clip,f):
    R,delta=motion(clip,f,duration[clip])
    out={}
    for k in names:
        q=R[k] if parent[k] is None else R[parent[k]].inverted()@R[k]
        out[k]=basis[k].inverted()@q@basis[k]
        if out[k].w<0:out[k].negate()
    return out,basis['hips'].inverted()@delta
rig.animation_data_create()
actions={}
for clip,n in duration.items():
    ac=bpy.data.actions.new(clip)
    ac.use_fake_user=True
    actions[clip]=ac
    rig.animation_data.action=ac
    for frame in range(n+1):
        channels_q,loc=channels(clip,frame)
        for k in names:
            pb=rig.pose.bones[k]
            pb.rotation_mode='QUATERNION'
            pb.rotation_quaternion=channels_q[k]
            pb.keyframe_insert('rotation_quaternion',frame=frame,group=k)
        pb=rig.pose.bones['hips'];pb.location=loc
        pb.keyframe_insert('location',frame=frame,group='hips')
    for layer in ac.layers:
        for strip_anim in layer.strips:
            for bag in strip_anim.channelbags:
                for curve in bag.fcurves:
                    for key in curve.keyframe_points:key.interpolation='LINEAR'
def pose(clip,frame):
    rig.animation_data.action=actions[clip]
    rig.animation_data.action_slot=actions[clip].slots[0]
    scene.frame_set(int(frame),subframe=float(frame-int(frame)))
    bpy.context.view_layer.update()
def evaluated():
    dep=bpy.context.evaluated_depsgraph_get()
    return obj.evaluated_get(dep).data
if 'fast' not in args:
    for clip,n in duration.items():
        for fr in ([0,30,60] if clip=='stand' else range(0,n+1,3 if clip=='walk' else 10)):
            pose(clip,fr)
            pts=[p.co.copy() for p in evaluated().vertices]
            print(clip,fr,round(min(p.z for p in pts),5),end=' ')
            check_geom(pts)
pose('stand',0)
scene.frame_start=0;scene.frame_end=120
