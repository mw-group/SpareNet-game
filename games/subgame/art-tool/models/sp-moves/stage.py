import math, os
from mathutils import Matrix, Vector, Quaternion
import numpy as np
import bpy
from glb import File,append_actions,sample,deform,contact_allowance
from math import radians,cos,sin,pi
D=radians
def rx(a):return Matrix.Rotation(D(a),3,'X')
def ry(a):return Matrix.Rotation(D(a),3,'Y')
def rz(a):return Matrix.Rotation(D(a),3,'Z')
def R(p=0,l=0,y=0):return rz(y)@rx(p)@ry(l)
def V(x=0,f=0,z=0):return Vector((x,-f,z))
def T(p):return Matrix.Translation(p)
def aim(v,w):return v.rotation_difference(w).to_matrix()
def mix(a,b,t):return a+(b-a)*t
def sat(a):return min(1,max(0,a))
def side(s):return '.L' if s==1 else '.R'
def pad(a,n):return tuple(a)+(0,)*(n-len(a))

class Studio:
 def __init__(self,a,rig):
    self.a=a;self.rig=rig
    self.rot=rx(90).to_4x4()
    self.rest={b:rig.data.bones[b].matrix_local.copy() for b in a.bones}
    self.inv={b:m.inverted() for b,m in self.rest.items()}
    self.head={b:m.translation for b,m in self.rest.items()}
    self.bind={b:self.rot@Matrix(m) for b,m in zip(a.bones,a.rest)}
    self.p=np.c_[a.pos[:,0],-a.pos[:,2],a.pos[:,1],np.ones(len(a.pos))]
    self.w=np.zeros((len(a.pos),len(a.bones)))
    for k,b in enumerate(a.bones):self.w[:,k]=a.weights(b)
    self.w/=self.w.sum(1)[:,None]
    self.wpos=(self.w[:,:,None]*self.p[:,None,:]).reshape(len(a.pos),-1)
    self.clips={};self.metrics={}
    self.pawweights={s:(self.w[:,[a.bones.index(b+side(s)) for b in ("arm2","hand","thumb","fingers")]]).sum(1) for s in (1,-1)}
 def solve(self,p):
    # Absolute deltas from the imported Blender armature's bind space.
    h=self.head; a=self.a
    m={'root':Matrix.Identity(4)}
    def put(b,pos,r,scale=1):
        m[b]=T(pos)@r.to_4x4()@Matrix.Scale(scale,4)@T(-h[b])
    def local(b,r,offset=V(),scale=1):
        up=m[a.parents[b]]
        m[b]=up@T(h[b]+offset)@r.to_4x4()@Matrix.Scale(scale,4)@T(-h[b])
    def joint(b):return m[a.parents[b]]@h[b]
    H=R(*p.hip)
    put('hips',h['hips']+V(*p.shift),H)
    C=R(*p.body); N=R(*p.look)
    S=H.to_quaternion().slerp(C.to_quaternion(),.60).to_matrix()
    put('spine',joint('spine')+V(*p.belly),S)
    put('chest',joint('chest')+S@V(0,0,p.stretch),C)
    neck=C.to_quaternion().slerp(N.to_quaternion(),.42).to_matrix()
    put('neck',joint('neck'),neck)
    put('head',joint('head')+neck@V(0,0,p.nod),N)
    # Jaw hinge, lower lip glide, diagonal lip motion.
    gape,lip,smirk=pad(p.jaw,3)
    local('jaw',rx(17.4*gape)@ry(-smirk*6),V(.008*smirk,-.007*gape+.005*lip,-.005*gape))
    # Muzzle controls use millimetres in the plane of the face. Cancel
    # the lopsided resting smile, then build each expression from scratch.
    height,width,slope,skew,purse=pad(p.muzzle,5)
    tx,tf,tz,tp,ty,tr=pad(p.tongue,6)
    local('tongue',R(tp,tr,ty),V(tx,tf,tz)*.001)
    for s in (1,-1):
        u=side(s)
        local('mouth'+u,ry(s*slope),V(s*width,purse-.32*width,height+s*(skew-9.8))*.001)
        blink,brow,angle=pad(p.eye[s],3)
        local('lid'+u,rx(0),V(0,.001*blink,-.058*blink))
        local('brow'+u,ry(-s*angle),V(0,-.004*brow,.021*brow-.004*blink))
        droop,flick,tip=pad(p.ear[s],3)
        local('ear1'+u,rx(flick)@ry(s*droop))
        local('ear2'+u,ry(s*tip)@rx(flick*.4))
        # Row the upper arm and forearm on separate arcs. Positive opening
        # moves the kneeside paw out to the side. Protract the clavicle to reach.
        up,spread,low,widen,twist,curl,reach,lift,wrist,extend=pad(p.arm[s],10)
        O=rz(-s*reach)@ry(-s*lift)
        local('shoulder'+u,O)
        for j,(k,n,pitch,out,roll) in enumerate([('arm1','arm2',up,spread,twist*.28),('arm2','hand',low,widen,twist*.8),('hand','fingers',low+wrist,widen,twist)]):
            v=h[n+u]-h[k+u]
            orient=rx(-pitch)@ry(-s*out)@rz(s*roll)@aim(v,V(0,0,-1))
            pos=joint(k+u)
            if j==0:pos+=C@V(-s*.014*abs(reach)/30,0,0)
            else:pos+=prev*extend
            put(k+u,pos,C@orient)
            prev=C@orient@v
        local('fingers'+u,ry(s*curl))
        local('thumb'+u,rx(-curl*.48)@rz(-s*.45*curl))
        if s==-1:
            local('hold.R',rx(0))
            if p.ball is not None:
                m["hold.R"].translation+=V(*p.ball)-m["hold.R"]@h["hold.R"]
        # Feet use a world target. A bend control sculpts the high knee
        # without transmitting a large hinge angle to the broad belly weights.
        x,f,z,pitch,yaw,lean,bend=pad(p.foot[s],7)
        fr=R(pitch,lean,yaw)
        ankle=h['foot'+u]+V(s*x,f,z)
        top=joint('leg1'+u); delta=ankle-top
        turn=aim(V(0,0,-1),delta+V(0,0,-.044))
        swing=turn.to_quaternion().slerp(Quaternion(),.36).to_matrix()
        if self.name in ('walk','run','carry-run'):
            # Dampen the parent swing at ground contact. This keeps the
            # interpolated sole from cutting down through the floor.
            w=.09+.88*sat(z/.18)
            swing=Quaternion().slerp(swing.to_quaternion(),w).to_matrix()
        knee=top+delta*.54+V(s*.006,.017+bend,.002)
        tuck=0
        if self.name in ('aim','throw','sad-2','idle','dizzy'):
            # Arc the kneecap outward on a bent-leg kick, preserving the
            # soft fold behind the thigh and the thickness of the ankle.
            tuck=sat((z-.04)/.18)*sat((f+.03)/.17)
            pole=V(s*.012,.016,.046)*tuck
            top+=pole*.7
            knee+=pole*1.6
        put('leg1'+u,top,rz(yaw*.32)@swing@rx(3+bend*310-tuck*40))
        put('leg2'+u,knee,rz(yaw*.55)@swing@rx(-4-bend*300+40*tuck))
        put('foot'+u,ankle,fr)
        local('toe'+u,rx(0))
    # Nudge the reach down the arm chain for the two contact gestures.
    def reach_to(u,delta):
        for b,weight in [('arm1',.16),('arm2',.58),('hand',1),('fingers',1),('thumb',1),('hold',1)]:
            if b+u in m:m[b+u].translation+=delta*weight
    if self.name=='idle':
        for u in ['.L','.R']:reach_to(u,C@V(0,.043,0))
    if getattr(p,'scoop',0):
        for u in ['.L','.R']:
            reach_to(u,C@V(0,.039*p.scoop,0)+V(0,.144*max(0,p.scoop-1),0))
    if getattr(p,'wipe',0):
        tip=m['fingers.R']@h['fingers.R']
        nose=m['head']@V(.116*p.swipe-.067,.39,.825)
        reach_to('.R',(nose-tip)*p.wipe)
    y,l,x,y2,l2,x2,t3,y3=pad(p.tail,8)
    # Tail tip motion travels down the three links.
    for b,r in [('tail1',R(x,l,y)),('tail2',R(x2,l2,y2)),('tail3',R(0,t3,y3))]:
        local(b,r)
    rot=R(*p.turn)
    center=V(0,0,p.center)
    G=T(center+V(0,getattr(p,"advance",0),0))@rot.to_4x4()@T(-center)
    for b in a.bones[1:]:m[b]=G@m[b]
    # Project actual skinned vertices onto the floor. The correction follows
    # the contact point through nose dives, take-off and the forward roll.
    heights=self.wpos@np.array([m[b][2][:] for b in a.bones]).ravel()
    if self.name in ("knead","sad"):
        for s,weight in self.pawweights.items():
            need=max(0, (-heights[weight>.7]/weight[weight>.7]).max())
            if need:
                for b in ["arm2","hand","thumb","fingers"]+(["hold"] if s<0 else []):m[b+side(s)][2][3]+=need
                heights+=need*weight
    floor=heights.min()
    dz=max(0,-floor) if p.air is None else p.air-floor
    for b in a.bones[1:]:m[b][2][3]+=dz
    p.fix=dz
    return m
 def bake(self,name,seq,loop):
    a=self.a
    self.name=name
    ds=[self.solve(p) for p in seq]
    fixes=[round(p.fix,3) for p in seq]
    print(name,'floor corrections',max(fixes),min(fixes),[i for i,f in enumerate(fixes) if f>.008][:18])
    if name=="throw-big":
        # Return socket to its neutral transform over the free follow-through.
        q=ds[24]["hand.R"].inverted()@ds[24]["hold.R"]
        offset=q.translation
        for i in range(25,31):
            ds[i]["hold.R"]=ds[i]["hand.R"]@T(offset*(.5+.5*cos(pi*(i-24)/6)))
    if loop:ds[-1]=ds[0]
    vals=np.empty((len(ds),len(a.bones),10))
    # Bake each take into a real Blender action and export from its basis
    # transforms while retaining the source's exact inverse bind matrices.
    rig=self.rig
    action=bpy.data.actions.new(name=name)
    action.use_fake_user=True
    slot=action.slots.new(id_type='OBJECT',name=rig.name)
    bag=action.layers.new('Acting').strips.new(type='KEYFRAME').channelbag(slot,ensure=True)
    for k,b in enumerate(a.bones):
        parent=a.parents[b]
        keys=[]
        for i,m in enumerate(ds):
            d=m[parent].inverted()@m[b] if parent else m[b]
            basis=self.inv[b]@d@self.rest[b]
            tr,q,sc=basis.decompose()
            if keys and q.dot(last)<0:q.negate()
            last=q
            keys.append([*tr,*q,*sc])
            local=self.bind[parent].inverted()@d@self.bind[b] if parent else self.rot.inverted()@self.bind[b]
            tr,q,sc=local.decompose()
            vals[i,k]=[*tr,q.x,q.y,q.z,q.w,1,1,1]
        keys=np.array(keys)
        for attr,offset,default in [('location',0,[0]*3),('rotation_quaternion',3,[1,0,0,0]),('scale',7,[1]*3)]:
            if np.max(np.abs(keys[:,offset:offset+len(default)]-default))<.000001:continue
            for j in range(len(default)):
                fc=bag.fcurves.new(rig.pose.bones[b].path_from_id(attr),index=j)
                fc.keyframe_points.add(len(ds))
                fc.keyframe_points.foreach_set('co',np.c_[np.arange(len(ds)),keys[:,j+offset]].astype('f').ravel())
                for key in fc.keyframe_points:key.interpolation='LINEAR'
                fc.update()
    # Keep identical held poses together. Take up any tiny interpolation
    # clearance on the moving sample before a landing, leaving the hold flat.
    end=len(vals)-1
    while not loop and end>1 and np.array_equal(vals[end-1],vals[end]):end-=1
    correction=np.pad(contact_allowance(a,vals[:end+1],loop),(0,len(vals)-1-end),mode='edge')
    # Apply the fractional-frame contact refinement to the Blender take
    # and its corresponding glTF local translations.
    vals[:,a.bones.index("hips"),1]+=correction
    z_axis=self.inv["hips"].to_3x3()@V(0,0,1)
    for fc in bag.fcurves:
        if fc.data_path==rig.pose.bones["hips"].path_from_id("location"):
            for key,up in zip(fc.keyframe_points,correction):
                key.co.y+=up*z_axis[fc.array_index]
            fc.update()
    self.clips[name]=vals,loop
