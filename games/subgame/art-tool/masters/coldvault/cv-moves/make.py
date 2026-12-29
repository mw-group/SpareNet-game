"""node blender.mjs make.py
Build and render in Blender 5.1. The only inputs are the two unmodified GLBs.
Optional modes after -- include export, verify, render, portrait, plates, test, gait, actions, falls, layers, wrist, scan.
"""
import bpy,sys,os,math,json
from pathlib import Path
D=Path.cwd()
sys.path.insert(0,str(D))
from mathutils import Vector as V, Quaternion as Q, Matrix as M
from math import pi,cos,sin,sqrt,radians as rad,atan2
from glbio import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[a for a in args if a!='--']
mode=args[0] if args else 'all'
(D/'tmp').mkdir(exist_ok=True)
(D/'out').mkdir(exist_ok=True)
src='refs/cv-cop-1.glb'
out='out/cv-moves.glb'
j,binary=read(src)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
for f in [src,'refs/w-rifle-carbine.glb']:
    bpy.ops.import_scene.gltf(filepath=str(D/f),bone_heuristic='BLENDER')
arm=bpy.data.objects['Armature']
arm.animation_data_clear()
body=bpy.data.objects['body']
rifle=bpy.data.objects['w-rifle-carbine']
bs=arm.data.bones
names=[n['name'] for n in j['nodes'][:-1]]
parent={n:bs[n].parent.name if bs[n].parent else None for n in names}
r={n:bs[n].head_local.copy() for n in names}
bind={n:bs[n].matrix_local.to_quaternion() for n in names}
side={1:'.L',-1:'.R'}
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
F=-Y
I=Q()
tau=pi*2
def rx(a):return Q(X,rad(a))
def ry(a):return Q(Y,rad(a))
def rz(a):return Q(Z,rad(a))
def rot(pitch=0,yaw=0,bank=0):return rz(yaw)@rx(pitch)@ry(bank)
def clip(a):return max(0,min(1,a))
def smooth(t):
    t=clip(t);return t*t*(3-2*t)
def ease(a,b,t):return smooth((t-a)/(b-a))
def mix(a,b,k):return a+(b-a)*k
def curve(t,*keys):
    # component-wise monotone Hermite. Tangents vanish at the end beats and at reversals.
    if t<=keys[0][0]:return keys[0][1:]
    if t>=keys[-1][0]:return keys[-1][1:]
    i=next(i for i in range(len(keys)-1) if keys[i+1][0]>=t)
    a,b=keys[i:i+2];d=b[0]-a[0];u=(t-a[0])/d
    def slope(i,c):
        if i==0 or i+1==len(keys):return 0
        l,m,h=keys[i-1:i+2]
        v=(h[c]-m[c])/(h[0]-m[0]);w=(m[c]-l[c])/(m[0]-l[0])
        return 2*w*v/(w+v) if v*w>0 else 0
    return tuple(mix(a[c],b[c],smooth(u))+d*u*(1-u)*((1-u)*slope(i,c)-u*slope(i+1,c)) for c in range(1,len(a)))
def swing(a,b):return a.rotation_difference(b)
def tf(v,q):return M.LocRotScale(v,q,None)
def pt(x,f,h):return V((x,-f,h))
def same(q,other):
    if q.dot(other)<0:q.negate()
    return q
def aim_axis(q,base,goal,guide,up,amount):
    # compensate twist around long axis of a segment without changing the solved joint
    a=goal.normalized()
    u=q@guide;u-=a*u.dot(a)
    w=up-a*up.dot(a)
    if u.length<.00001 or w.length<.00001:return q
    angle=atan2(a.dot(u.cross(w)),u.dot(w))
    return Q(a,angle*amount)@q
def lengths(a,b,c):return (r[b]-r[a]).length,(r[c]-r[b]).length
class Pose:
    def __init__(self):
        self.p={};self.q={};self.contacts={}
        self.prop=None;self.err={}
    def set(self,n,q=None,v=None):
        par=parent[n]
        if par is None:
            self.q[n]=I;self.p[n]=r[n]
        else:
            if par not in self.p:self.set(par)
            self.q[n]=self.q[par] if q is None else q.normalized()
            self.p[n]=self.p[par]+self.q[par]@(r[n]-r[par]) if v is None else v
        return self.p[n]
    def solve(self,s,target,pole,orientation,arm=False,yaw=0):
        suf=side[s];base='arm' if arm else 'leg'
        a,b,c=[n+suf for n in (base+'1',base+'2','hand' if arm else 'foot')]
        start=self.set(a)
        ra,rb=lengths(a,b,c)
        vec=target-start
        d=max(abs(ra-rb)+.0001,min(ra+rb-.00025,vec.length))
        axis=vec.normalized()
        bend=(pole-axis*pole.dot(axis)).normalized()
        ax=(ra*ra-rb*rb+d*d)/(2*d)
        upper=axis*ax+bend*sqrt(max(0,ra*ra-ax*ax))
        lower=axis*d-upper
        self.err[a]=abs(d-vec.length)
        if arm:
            q0=self.q['chest2']
            u0=r[b]-r[a];v0=r[c]-r[b]
            q1=swing(q0@u0,upper)@q0
            q2=swing(q0@v0,lower)@q0
            guide=(u0.cross(v0)*s).normalized()
            normal=upper.cross(lower).normalized()*s
            q1=aim_axis(q1,u0,upper,guide,normal,.58)
            q2=aim_axis(q2,v0,lower,guide,normal,.58)
            # split pronation between the glove and distal forearm
            q2=aim_axis(q2,v0,lower,X,orientation@X,.42)
        else:
            q0=rz(yaw)
            q1=swing(q0@(r[b]-r[a]),upper)@q0
            q2=swing(q0@(r[c]-r[b]),lower)@q0
        self.set(a,q1);self.set(b,q2);self.set(c,orientation)
    def finish(self):
        for n in names:
            if n not in self.p:self.set(n)
        return self
    def locals(self):
        self.finish()
        return {n:bind[n].inverted()@self.q[parent[n]].inverted()@self.q[n]@bind[n] for n in names[1:]}
    def apply(self):
        for n,q in self.locals().items():arm.pose.bones[n].rotation_quaternion=q
        arm.pose.bones['hips'].location=bind['hips'].inverted()@(self.p['hips']-r['hips'])
        bpy.context.view_layer.update()
    def socket(self,s):
        n='hold'+side[s]
        return self.p[n], self.q[n]@bind[n]@rx(-90)
def trunk(p,h,pelvis=(0,0,0),coat=(6,0,0),look=(0,0,0),neck=None):
    p.set('hips',rot(*pelvis),h)
    for n,k in [('spine',.43),('chest',.78),('chest2',1)]:
        p.set(n,rot(*(mix(a,b,k) for a,b in zip(pelvis,coat))))
    p.set('neck',rot(*neck) if neck else p.q['chest2'].slerp(rot(*look),.59))
    p.set('head',rot(*look))
def ankle(s,x,f,h=0,angle=0,yaw=0,bank=0):
    # heel and toe pivots measured on the original boot outsole
    pin=V((s*.009,.065,-r['foot.L'].z)) if angle<0 else V((s*.026,-.197,-.148))
    q=rx(angle)@ry(bank)
    v=pt(x,f,h+r['foot.L'].z)+rz(yaw)@(pin-q@pin)
    if angle:
        v.z=h-float((soles[s]@np.array(q.to_matrix())[2]).min())
    return v,rz(yaw)@q
def legs(p,feet,angles):
    for s in side:
        y=angles[s];p.solve(s,feet[s][0],rz(y)@F,feet[s][1],False,y)
def base(p,t=0,low=0,breath=0,tilt=0,turn=0,wide=0,down=0,look=0,shift=0):
    w=sin(t*tau)*breath
    trunk(p,pt(.013+shift+.007*w,-.033-.111*low,.854-.244*low+.004*w-down),(3+7*low,-10,1+w),
          (8+22*low+tilt+1.1*w,-13+turn+1.4*w,-1-1.8*low+.55*w),(2+4*low+tilt*.18,look+.85*w,-1))
    feet={s:ankle(s,s*(.165+low*.033+wide),s*(.122+.014*low)-.018,0,0,8*s-7) for s in side}
    legs(p,feet,{1:9+low*10,-1:-20-9*low})
def fingers(p,s,curl=.45,index=None,thumb=None):
    hand=p.q['hand'+side[s]]
    for label,k in [('fingers',curl),('index',curl if index is None else index),('thumb',curl if thumb is None else thumb)]:
        for i in [1,2]:
            n=label+str(i)+side[s]
            if label=='thumb':q=rx(21*k)@ry(-s*(13 if i==1 else 30)*k)
            else:q=ry(s*k*(41 if i==1 else 94))
            p.set(n,hand@q)
def shoulder(p,s,lead=0,lift=0):
    p.set('clavicle'+side[s],p.q['chest2']@rz(-s*lead)@ry(-s*lift))
    return p.set('arm1'+side[s])
wrist_fit=1.08
def grip(p,s,pos,q,lead=16,lift=3,elbow=(.62,-.48,-1),curl=.88,index=None,socket=None):
    tag=side[s]
    shoulder(p,s,lead,lift)
    wrist=pos-q@(r['hold'+tag]-r['hand'+tag])
    p.solve(s,wrist,p.q['chest2']@pt(s*elbow[0],elbow[1],elbow[2]),q,True)
    socket_q=q
    if p.prop in ('rifle','knife','pistol') and wrist_fit:
        # Keep the palm on its authored socket. Share sharp wrist flexion
        # with the elbow by rotating the glove around that fixed contact.
        axis=q@(r['fingers1'+tag]-r['hand'+tag])
        lower=p.p['hand'+tag]-p.p['arm2'+tag]
        angle=axis.angle(lower)
        limit=41 if p.prop=='rifle' else 65
        correction=min(rad(24),max(0,(angle-rad(limit))*.55))*wrist_fit
        if correction>1e-5:
            q=I.slerp(swing(axis,lower),correction/angle)@q
            wrist=pos-q@(r['hold'+tag]-r['hand'+tag])
            p.solve(s,wrist,p.q['chest2']@pt(s*elbow[0],elbow[1],elbow[2]),q,True)
    fingers(p,s,curl,index)
    # glTF attachment basis: prop +Z forward, +Y up.
    p.set('hold'+tag,(socket if socket is not None else socket_q@rx(80))@rx(90)@bind['hold'+tag].inverted())
def loose(p,s,swingangle=0,flex=18,outward=0,curl=.37,lift=0):
    tag=side[s]
    shoulder(p,s,swingangle*.18,lift)
    a=rz(0)@ry(-s*(outward-6))@rx(-swingangle)
    b=ry(-s*(outward-19))@rx(-swingangle-flex+15)
    p.set('arm1'+tag,a);p.set('arm2'+tag,b)
    p.set('hand'+tag,ry(s*(1-outward))@rx(-swingangle-flex+11))
    fingers(p,s,curl)
def relax(p,*a):
    for s in side:loose(p,s,*a)
def gun(p,anchor,ori,weapon='rifle',support=None,handroll=0,reach=.205):
    # frame anchored to the upper thorax so gun, both hands and elbows follow lower layers
    pos=p.p['chest2']+anchor
    p.prop=weapon
    grip(p,-1,pos,ori@rz(-6)@rx(-77)@ry(-5),24,10,(.94,-.38,-1),.91,.46,ori)
    if support is None:
        if weapon=='rifle':
            lp=pos+ori@pt(.003,reach,.072)
            grip(p,1,lp,ori@ry(63+handroll)@rx(-83),36,9,(.28,-.45,-1),.74,.58)
        else:
            lp=pos+ori@pt(.032,-.016,-.014)
            grip(p,1,lp,ori@rz(-23)@ry(19)@rx(-72),32,9,(.48,-.42,-1),.79)
    else:support(pos,ori)
def weapon(p,family='rifle',recoil=0,sway=0):
    pistol=family=='pistol'
    anchor=pt(-.034 if pistol else -.058,(.567 if pistol else .336)-.045*recoil,(.243 if pistol else .193)+.023*recoil+.003*sway)
    ori=rot(-(13 if pistol else 4)*recoil+.4*sway,.55*sway,-2-3*recoil)
    gun(p,anchor,ori,family)
def lowgun(p,cycle=0,menu=0):
    k=sin(cycle*tau);u=cos(2*cycle*tau)
    if menu==1:anchor=pt(-.105+.004*k,.303,.018+.006*k);ori=rot(35+k,42-1.5*k,-12)
    elif menu==2:anchor=pt(-.119,.246,-.006+.006*k);ori=rot(-34+1.1*k,58+1.6*k,-16)
    else:anchor=pt(-.099+.021*k,.329+.012*u,.037+.018*u);ori=rot(30+3*u,32+5*k,-8+3*k)
    gun(p,anchor,ori,reach=.229)
for module in ['motion.py','falls.py','actions.py','package.py','studio.py']:
    exec(compile(Path(module).read_text(),module,'exec'))
if mode in ['all','render','verify','export','layers','plates','portrait','pilot']:
    exec(compile(Path('proofs.py').read_text(),'proofs.py','exec'))
if mode in ['all','render']:
    import subprocess
    subprocess.run(['python3','sheet.py'],cwd=str(D),check=True)
if mode in ['all','verify','export','importcheck']:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(D/out),bone_heuristic='BLENDER')
    assert len(bpy.data.actions)==len(spec)
    for a in bpy.data.actions:
        assert abs(a.frame_range[1]-a.frame_range[0]-spec[a.name][0])<.0001
    imported=bpy.data.objects['Armature'].data.bones
    assert len(imported)==len(names)
    for n in names:
        assert (imported[n].head_local-r[n]).length<1e-6
        assert abs(bind[n].dot(imported[n].matrix_local.to_quaternion()))>.999999
    print('Blender import verified',len(bpy.data.actions),'actions and',len(imported),'bones.')
    if mode!='importcheck':
        exec(compile(Path('reimport.py').read_text(),'reimport.py','exec'))
        from documentation import notes
        notes()
