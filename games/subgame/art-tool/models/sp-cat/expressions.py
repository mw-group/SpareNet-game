"""Temporary poses for sheet and deformation tests. Never keyframed.
Offsets in 2 mm units, in the rest axes of the character. For tongue the
offset is applied before the jaw rotates. Positive X is character left."""
from mathutils import Quaternion
pose=rig.pose.bones
def move(name,offset,frame=None):
    pb=pose[name]
    pb.location=pb.bone.matrix_local.to_quaternion().inverted()@(Vector(offset)*.002)
    if frame:pb.keyframe_insert('location',frame=frame,group=name)
def rotate(name,axis,ang,frame=None):
    pb=pose[name];pb.rotation_mode='QUATERNION'
    q=pb.bone.matrix_local.to_quaternion()
    pb.rotation_quaternion=q.inverted()@Quaternion(axis,math.radians(ang))@q
    if frame:pb.keyframe_insert('rotation_quaternion',frame=frame,group=name)

def expression(name,t=1,mirror=1):
    # Jaw angle, left and right corners, left/right brow, lids, jaw drop.
    # Each corner tuple gives outward travel, forward travel and lift.
    rest=((0,0,0),)*2
    angle,corners,brows,blink,drop={
        'open': (0,rest,(0,0),(0,0),0),
        'blink': (0,rest,(-2.7,-2.7),(1,1),0),
        'grin': (10,((8,1,10),(9,1,12)),(3,6),(.22,.14),0),
        'pout': (0,((-4,-4,-33),(-4,-4,-25)),(6,7),(.06,.12),0),
        'scream': (21,((-13,1,-27),(-13,1,-18)),(9,11),(-.35,-.40),2),
        'tongue': (20,((3,1,1),(3,1,4)),(-1,6),(1,0),0),
    }[name]
    rotate('jaw',(1,0,0),angle*(min(1,2*t) if name=='tongue' else t))
    move('jaw',(0,0,-drop*t))
    for i,side in enumerate(('.L','.R')):
        x,y,z=corners[i]
        move('mouth'+side,((1-2*i)*x*t,-y*t,z*t))
        move('brow'+side,(0,0,brows[i]*t))
        move('lid'+side,(0,0,-29*blink[i]*t))
        tilt={'pout':24,'grin':-11,'scream':12}.get(name,0)
        rotate('brow'+side,(0,1,0),(1-2*i)*tilt*t)
    out=max(0,2*t-1) if name=='tongue' else 0
    # Lift the tip over the lower lip, then turn it to the side.
    turn=out**2
    motion=(32*mirror*turn,-62*out,26*out+10*sin(pi*out))
    if name in ('grin','scream'):motion=(0,2*t,-1.1*t)
    move('tongue',motion)
    rotate('tongue',(.87,0,.5*mirror),84*turn)
    pose['tongue'].scale=(1+.19*turn,1+.66*turn,1+.15*turn)
    bpy.context.view_layer.update()
