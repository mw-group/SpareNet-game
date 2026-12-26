"""Pose controls in metres, frame clock 30 Hz. Analytic two-link IK with a knee pole per sheaf."""
from household import *
from mathutils import Matrix,Vector,Quaternion
import math
I=np.eye(3)
def turn(axis,d):
    return np.array(Matrix.Rotation(math.radians(float(d)),3,axis))
def rx(d):return turn('X',d)
def ry(d):return turn('Y',d)
def rz(d):return turn('Z',d)
def arc(a,b):
    return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())
def sm(x):
    x=max(0,min(1,x));return x*x*(3-2*x)
def keys(t,pairs):
    for j,(u,a) in enumerate(pairs):
        if t<u:
            if not j:return a
            v,b=pairs[j-1]
            return blend(b,a,sm((t-v)/(u-v)))
    return pairs[-1][1]
beats=[15,33,51,69,87,105]
def knock(t):
    return sum(amp*keys(t-start,[(-3,0),(-1,-.13),(0,1),(2,.55),(5,-.26),(8,.08),(12,0)]) for start,amp in zip(beats,[.94,.81,1,.92,.87,1.13]))
lengths={'count':180,'idle':120,'walk':48}
def phase(n):return 6 if n in ('legF1','legM2','legB1') else 30
def walkfoot(n,t):
    H,K,A,s=feet[n];u=(t+phase(n))%48
    d=(u-24)/24
    # Ground speed is exact, including the tangent where a caster releases.
    y=(u-12)*1.9/30
    lift=angle=x=0
    if u>24:
        y-=3.04*sm(d)
        lift=keys(u,[(24,0),(30,.217),(35,.319),(40,.258),(46,.043),(48,0)])
        angle=keys(u,[(24,0),(29,13),(34,18),(42,-9),(46,-3),(48,0)])
        x=lift*{'F':-.67,'M':.045,'B':-.35}[n[3]]
    dx={'F':-.22,'M':.008,'B':-.042}[n[3]]
    return A+V(s*(dx+x),y,lift),rx(angle)
class Pose:
    def __init__(self):
        self.d={'root':(O,I)};self.reach={};self.scales={}
    def set(self,n,offset=O,delta=I):
        p,h,_=bones[n]
        v,r=self.d[p]
        self.d[n]=(v+r@(h-bones[p][1]+offset),r@delta)
    def leg(self,n,ankle,rot,pole,fold=0):
        # Set the ankle in the ground frame. Bend the knee in a plane defined by the pole.
        H,K,A,s=feet[n]
        a,b,c=(n+j for j in 'abc')
        self.set(a)
        h=self.d[a][0]
        line=unit(ankle-h)
        l1=np.linalg.norm(K-H);l2=np.linalg.norm(A-K)
        d=np.linalg.norm(ankle-h)
        self.reach[n]=max(0,d-l1-l2)
        u=min(l1+l2-.0001,max(d,abs(l1-l2)+.0002))
        q=(l1**2-l2**2+u**2)/(2*u)
        knee=h+line*q+unit(pole-line*np.dot(line,pole))*sqrt(max(0,l1*l1-q*q))
        if fold:
            # compress the bundles and lay their knees out along the edge of the apron
            out=V(s*.52,.035 if n[3]=='F' else .13,.038)
            knee=blend(knee,h+out,fold)
        if fold:
            h=h+Z*.224*fold
            knee=knee+.18*fold*Z
        self.d[a]=(h,arc(K-H,knee-h))
        self.d[b]=(knee,arc(A-K,ankle-knee))
        self.d[c]=(ankle,rot)
def pose(name,t):
    f=Pose()
    period=lengths.get(name,120);t=t%period
    w=2*pi/period
    draw=name in ('reach','down','inside')
    fallen=name=='fallen'
    body=V(0,0,0);tilt=I;after=0;pitch=0;roll=0
    def breath(t):
        return keys(t%120,[(0,0),(14,-.37),(36,.62),(52,1),(68,.82),(93,-.59),(101,-.48),(120,0)])
    if name=='idle':
        body=V(.022*sin(w*t),0,.052*breath(t))
        tilt=ry(.41*sin(w*t+.24))@rx(.28*breath(t-2))
        after=breath(t-4);pitch=.32*breath(t-2);roll=sin(w*(t-7))
    elif name=='count':
        body=V(0,0,-.899+.022*knock(t)+keys(t,[(0,0),(9,.004),(100,.004),(119,.015),(132,.013),(151,-.031),(168,-.024),(180,0)]))
        tilt=rx(.29*knock(t-1))
        after=knock(t-4);pitch=.29*knock(t-2);roll=knock(t-7)
    elif name=='walk':
        body=V(.036*sin(w*t),0,-.046+.024*sin(2*w*t-.38))
        tilt=ry(.33*sin(w*t-.53))@rx(.18*sin(2*w*t))
        after=.78*sin(2*w*(t-4));pitch=.24*sin(2*w*(t-2));roll=sin(w*(t-6))
    elif name in ('left','right','front','down'):
        if name in ('front','down'):
            tilt=rx(20)
            body[2]=-.15 if name=='front' else -1.30+.089*cos(pi/9)+2.491*sin(pi/9)
        else:
            tilt=ry(20 if name=='left' else -20)
            body[2]=-.046
    elif name=='rear':
        tilt=rx(-34);body[2]=1.57*sin(math.radians(34))-.06
    elif name=='stamp':
        tilt=ry(5)@rx(-5);body[2]=.09
    elif fallen:body[2]=-.934
    f.set('house',body,tilt)
    for k,d in [('F',1),('B',-1),('L',1),('R',-1)]:
        a=(90 if fallen else pitch)*d
        f.set('wall'+k,delta=rx(a) if k in 'FB' else ry(a))
    for k,s in [('L',1),('R',-1)]:
        f.set('roof'+k,V(0,7.41,-3.856) if fallen else Z*.008*after,rx(s*(-33 if fallen else -.46*after)))
    f.set('pipe',delta=ry(roll*1.66))
    f.set('door',delta=rz(-110 if draw else 0)@ry(-14 if name=='down' else 0))
    for k,delay in [('L',0),('R',.45)]:
        # The profile is withdrawn into the dark behind the amber screen for the return.
        u=(t/period-delay)%1
        passage=sm(u/.12)*sm((.432-u)/.121)
        f.set('curtain'+k,V(.858*sm(u/.432)*(1-sm((u-.5)/.285)),.097*sm((u-.435)/.063)*sm((.866-u)/.064),.012*sin(10*pi*u)))
        f.scales['curtain'+k]=(.96+2.22*passage,1,1)
    f.set('hands')
    for i in range(4):
        angle= (-1 if i%2==0 else 1)*(7 if i<2 else 2)
        pitchhand=[-10,-15,9,0][i]
        f.set('hand'+str(i+1),V(0,-1.385+[.06,0,.24,.39][i],0) if name in ('reach','down') else O,delta=rz(angle)@rx(pitchhand) if name in ('reach','down') else I)
    if name=='count':
        # The second hand faces the supper table. Central knuckles touch down on the beat.
        angle=7+sum(keys(t-at,[(-8,0),(-4,-5.5),(0,4.889),(2,1),(5,-1.5),(9,0)]) for at in beats)
        angle+=keys(t,[(0,0),(115,0),(121,-5),(128,-5),(152,2),(180,0)])
        # Shoulder is carried around to the far side of the tabletop. The wrist leads.
        elbow=bones['hand2'][1]
        pivot=elbow+V(-1.544,.996,0)
        f.set('hands',pivot+rz(84)@(bones['hands'][1]-elbow)-bones['hands'][1],rz(84))
        f.set('hand2',delta=rx(angle))
    for n,(H,K,A,s) in feet.items():
        pole=K-H;rot=I;ankle=A;fold=0
        if name=='walk':
            ankle,rot=walkfoot(n,t)
            pole=pole+Y*.052*sin(w*(t+phase(n)-2))
        if name=='idle' and n=='legF2':
            q=keys(t,[(0,0),(47,0),(54,-.018),(67,.163),(76,.127),(93,.127),(107,0),(120,0)])
            ankle=A+V(.27*q,-q,keys(t,[(0,0),(52,0),(60,.121),(67,.06),(72,0),(93,0),(99,.059),(109,0),(120,0)]))
            rot=rx(keys(t,[(0,0),(52,0),(62,8),(67,-4),(72,0),(93,0),(99,6),(109,0),(120,0)]))
        if name in ('count','fallen'):
            # Tucked under the base. Feet are carried inboard below the binding.
            ankle=V(H[0]-.253*s,H[1]+(.32 if n[3]=='F' else -.23),.157)
            fold=1
        elif name=='rear' and n[3]!='B':
            ankle=body+1.3*Z+tilt@(A-1.3*Z-.31*Y+.28*Z);rot=tilt@rx(12)
        elif name=='stamp' and n=='legF1':
            ankle=A+V(-.58,-.86,1.37);pole=-Y-.46*X;rot=rx(17)
        elif name in ('left','right','front','down','stamp'):
            h=body+Z*1.3+tilt@(H-Z*1.3)
            fold=sm((.87-h[2])/.65)
            ankle=V(A[0]-.66*s*fold,A[1]+.348*fold,max(.157,h[2]-1.15))
        if name=='walk':
            # In the recovery phase turn the knee pole away from the belly
            pole=blend(pole,V(.98*s,[-.61,.43,.45]['FMB'.index(n[3])],.03),.67)
        f.leg(n,ankle,rot,pole,fold)
    return f
def bind(objects):
    arm=bpy.data.objects.new('sw-household',bpy.data.armatures.new('sw-household'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(p,a,b) in bones.items():
        j=arm.data.edit_bones.new(n)
        j.head=a;j.tail=b
        if p:j.parent=arm.data.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in objects:
        ob.parent=arm
        ob.modifiers.new('Household','ARMATURE').object=arm
    bpy.context.view_layer.update()
    return arm
def controls(arm,f):
    for n,(p,h,_) in bones.items():
        b=arm.pose.bones[n]
        if p is None:b.matrix_basis=Matrix.Identity(4);continue
        v,r=f.d[n];x,q=f.d[p]
        # pose relative to parent in Blender's local bone axes
        basis=np.array(b.bone.matrix_local.to_3x3())
        b.scale=f.scales.get(n,(1,1,1))
        b.location=basis.T@(q.T@(v-x)-(h-bones[p][1]))
        b.rotation_mode='QUATERNION'
        b.rotation_quaternion=Matrix(basis.T@q.T@r@basis).to_quaternion()
def bake(arm):
    arm.animation_data_create()
    for name,end in lengths.items():
        a=bpy.data.actions.new(name)
        a.use_fake_user=True;arm.animation_data.action=a
        prev={};err=0
        for t in range(end+1):
            f=pose(name,t)
            err=max(err,max(f.reach.values()))
            controls(arm,f)
            for b in arm.pose.bones:
                r=b.rotation_quaternion
                if b.name in prev and prev[b.name].dot(r)<0:b.rotation_quaternion=-r
                prev[b.name]=b.rotation_quaternion.copy()
                b.keyframe_insert('location',frame=t,group=b.name)
                if b.name.startswith('curtain'):b.keyframe_insert('scale',frame=t,group=b.name)
                b.keyframe_insert('rotation_quaternion',frame=t,group=b.name)
        for l in a.layers:
            for st in l.strips:
                for bag in st.channelbags:
                    for fc in bag.fcurves:
                        pts=fc.keyframe_points
                        # give both ends of each linear loop the same finite difference
                        x=pts[0].co[1];dx=(pts[1].co[1]-pts[-2].co[1])*.5
                        pts[1].co[1]=x+dx;pts[-2].co[1]=x-dx
                        for pt in pts:pt.interpolation='LINEAR'
        print('baked',name,len(prev),'max extension',err)
        arm.animation_data.action=None
    for b in arm.pose.bones:b.matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update()
def publish(arm,objects):
    for o in objects:o.hide_render=False
    scene=bpy.context.scene;scene.frame_set(0)
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/Household.blend'))
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('out/sw-household.glb'),export_format='GLB',export_image_format='JPEG',export_jpeg_quality=98,export_yup=True,export_attributes=False,export_normals=True,export_texcoords=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_optimize_animation_size=False,export_anim_slide_to_zero=True,export_rest_position_armature=True,export_skins=True)

def finish_file():
    """Unify duplicate sampler references and choose consistent signs on unit quaternions."""
    import struct,json
    path='out/sw-household.glb'
    glb=open(path,'rb').read()
    size=struct.unpack_from('<I',glb,12)[0]
    meta=json.loads(glb[20:20+size]);data=bytearray(glb[28+size:])
    assert len(meta['images'])==1 and meta['images'][0]['mimeType']=='image/jpeg'
    assert all(t==meta['textures'][0] for t in meta['textures'])
    meta['textures']=meta['textures'][:1]
    for mat in meta['materials']:mat['pbrMetallicRoughness']['baseColorTexture']['index']=0
    for act in meta['animations']:
        for channel in act['channels']:
            if channel['target']['path']!='rotation':continue
            output=act['samplers'][channel['sampler']]['output']
            a=meta['accessors'][output];v=meta['bufferViews'][a['bufferView']]
            keys=np.frombuffer(data,dtype='<f4',count=4*a['count'],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,4)
            for i in range(1,len(keys)):
                if keys[i]@keys[i-1]<0:keys[i]*=-1
    text=json.dumps(meta,separators=(',',':')).encode('utf8');text+=b' '*(-len(text)%4)
    with open(path,'wb') as f:f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(text)+len(data),len(text),b'JSON')+text+struct.pack('<I4s',len(data),b'BIN\0')+data)
