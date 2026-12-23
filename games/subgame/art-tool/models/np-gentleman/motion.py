"""World-space, two-link leg solve. All rotations in radians, all distances in metres."""
from math import cos,sin,sqrt,pi,radians
import numpy as np
from numpy.linalg import norm
from form import P,W
clips=dict(stand=120,walk=36,turn=90,bow=75)
bones={}
def bone(name,parent,base,end):
    bones[name]=(parent,np.array(base),np.array(end))
bone('hips',None,(0,0,.954),(0,.008,1.066))
bone('spine','hips',(0,.008,1.066),(0,.004,1.249))
bone('chest','spine',(0,.004,1.249),(0,-.019,1.495))
bone('neck','chest',(0,-.019,1.495),(0,-.036,1.601))
bone('head','neck',(0,-.036,1.601),(0,-.044,1.792))
for s,suffix in ((1,'.L'),(-1,'.R')):
    top=(.205*s,.004,1.411)
    elbow=(.278,-.017,1.186) if s==1 else (-.253,.016,1.156)
    hand=(.174,-.236,1.137) if s==1 else (-.251,-.028,.899)
    tip=(.086,-.262,1.138) if s==1 else (-.25,-.042,.768)
    hip=(s*.079,.0,.954)
    knee=(s*.079,0,.498)
    ankle=(s*.079,0,.082)
    bone('clavicle'+suffix,'chest',(s*.048,-.002,1.447),top)
    bone('arm'+suffix,'clavicle'+suffix,top,elbow)
    bone('forearm'+suffix,'arm'+suffix,elbow,hand)
    bone('hand'+suffix,'forearm'+suffix,hand,tip)
    bone('thigh'+suffix,'hips',hip,knee)
    bone('shin'+suffix,'thigh'+suffix,knee,ankle)
    bone('foot'+suffix,'shin'+suffix,ankle,(s*.106,-.153,.028))
    bone("hem"+suffix,"hips",(s*.108,0,.96),(s*.108,.01,.45))
def R(a=0,b=0,c=0):
    return np.array([[cos(c),-sin(c),0],[sin(c),cos(c),0],[0,0,1]])@np.array([[cos(b),0,sin(b)],[0,1,0],[-sin(b),0,cos(b)]])@np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
def pivot(a,b,r):
    m=np.eye(4)
    m[:3,:3]=r;m[:3,3]=b-r@a
    return m
def move(mat,p):return mat[:3,:3]@p+mat[:3,3]
def swung(aim):
    z=-aim/norm(aim)
    y=np.cross(z,[1,0,0]);y/=norm(y)
    return np.stack((np.cross(y,z),y,z),axis=1)
def ease(t):
    t=min(1,max(t,0));return t*t*t*(t*(t*6-15)+10)
def matrices(clip,frame):
    t=frame/clips[clip];phase=t*2*pi
    walk=clip=='walk'
    breath=(1-cos(phase))*.5 if clip=='stand' else 0.
    stride=cos(phase) if walk else 0.
    passing=sin(phase) if walk else 0.
    turn=ease((t-.08)/.795) if clip=='turn' else 0
    bend=ease((t-.02)/.424)-ease((t-.539)/.451) if clip=='bow' else 0.
    nod=ease(t/.36)-ease((t-.505)/.433) if clip=='bow' else 0.
    root=bones['hips'][1];M={}
    sway=passing*.019
    drop=.042-.031*(passing**2) if walk else 0.
    M['hips']=pivot(root,root+[sway,.009*bend,-drop],R(.120*bend,.019*passing,-.079*stride))
    def hinge(name,r,translate=(0.,0.,0.)):
        parent,base,_=bones[name]
        M[name]=pivot(base,base+translate,r) if parent==None else M[parent]@pivot(base,base+translate,r)
    hinge('spine',R(.113*bend-.006*breath,-.025*passing,.066*stride))
    hinge('chest',R(.04*bend+.01*breath,.0,.065*stride),(0,-.002*breath,.005*breath))
    hinge('neck',R(.076*nod-.007*breath,.0,-.019*stride-radians(13)*turn))
    hinge('head',R(.141*nod+.003*breath+.04*sin(turn*pi),-.014*turn,-radians(57)*turn-.019*stride))
    for side,s in (('.L',1),('.R',-1)):
        hinge('clavicle'+side,R())
        hinge('arm'+side,R(-.201*stride-.21*bend,.012*bend+.031*passing**2+.017*stride**2,0) if s<0 else R())
        hinge('forearm'+side,R(-.033*passing-.039*bend) if s<0 else R())
        hinge('hand'+side,R(.048*stride-.029*passing) if s<0 else R())
        if not walk and not bend:
            for key in ('thigh','shin','foot'):M[key+side]=np.eye(4)
            continue
        # Ground contact spans precisely half a 1.20 second gait cycle.
        f=(t+(.5 if s<0 else 0))%1
        swing=max(0,f*2-1)
        y=-.24+.96*f-.96*(swing*swing*(3-2*swing))
        lift=.061*sin(pi*swing)**2
        angle=.205*sin(2*pi*swing)*sin(pi*swing)
        if not walk:y=lift=angle=0.
        hip=bones['thigh'+side][1];knee=bones['shin'+side][1];foot=bones['foot'+side][1]
        toe=foot+np.array([0.,y,lift])
        h=move(M['hips'],hip)
        a=norm(hip-knee);b=norm(foot-knee)
        tip=toe-h
        axis=tip/norm(tip);down=(a*a-b*b+tip@tip)/(2*norm(tip))
        pole=np.array([s*.04,-1.,0.]);pole-=axis*(axis@pole)
        k=h+axis*down+pole/norm(pole)*sqrt(max(0,a*a-down**2))
        M['thigh'+side]=pivot(hip,h,swung(k-h))
        M['shin'+side]=pivot(knee,k,swung(toe-k))
        M['foot'+side]=pivot(foot,toe,R(angle))
    for side,s in (('.L',1),('.R',-1)):
        hip=bones['thigh'+side][1];knee=bones['shin'+side][1]
        p=move(M['thigh'+side],knee)
        lift=max(0,-p[1]-.055)
        offset=np.array([sway*.82,.705*p[1],-drop+.163*lift])
        r=R(-.31*lift,passing*.012,-.021*stride)
        M['hem'+side]=pivot(knee,knee+offset,r)
    return M
weights=np.array([[w.get(key,0) for key in bones] for w in W])
assert all(abs(v-1)<1e-6 for v in weights.sum(axis=1))
def pose(clip,frame):
    m=matrices(clip,frame)
    transforms=np.einsum('ij,jkl->ikl',weights,np.stack([m[key] for key in bones]))
    return np.einsum('ijk,ik->ij',transforms[:,:3,:3],np.array(P))+transforms[:,:3,3]
if __name__=='__main__':
    from check import crosses
    for clip,n in clips.items():
        for frame in range(0,n+1,3 if clip=='walk' else 15):
            pos=pose(clip,frame)
            print(clip,frame,np.min(pos[:,2]),end=' ');crosses(pos)
