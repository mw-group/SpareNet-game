"""Pose measurements and player-camera proofs for the overhead throw."""
import numpy as np
import choreo as ch
from choreo import bones, side, sides, v, norm, rx, rz, X, Y, Z, unit, rot, centre, pivot
from checks import grip, tree, angle

def target(f):return (grip(f,1)+grip(f,-1))*.5

# Camera is fixed relative to the root throughout each row. Project from
# Blender (0,+distance,1.80) toward the sternum, with +Z up.
CENTER=v(0,0,.81)
def camera(distance=5.):
    pitch=np.degrees(np.arctan2(1.8-CENTER[2],distance))
    return pitch, np.hypot(distance,1.8-CENTER[2])

def ball_at(film,t):
    # A 20-cm diameter proxy for the game object. Nothing added to the rig.
    if t<9:return v(0,-.523,.1)
    f=film.pose('throw',min(t,18.6))
    pt=target(f)
    pt[2]=max(.10,pt[2])
    if t>18.6:
        dt=(t-18.6)/30
        pt+=v(0,(5-pt[1])/.28*dt,1.70*dt-4.905*dt*dt)
    return pt

def ball(board,pt,x,y,sc,yaw,pitch,dist):
    from plate import emission
    # Simple grey faceted sphere, prelit for this proof only.
    if not hasattr(board,'gray'):
        board.gray=[emission((a,a,a)) for a in (57,75,90,112,134,155,181)]
    R=rx(pitch)@rz(yaw)
    p=[];f=[]
    for i,a in enumerate(np.linspace(-np.pi/2,np.pi/2,13)):
        for j,h in enumerate(np.arange(24)*np.pi/12):
            p.append(v(np.cos(a)*np.cos(h),np.cos(a)*np.sin(h),np.sin(a)))
            if i:
                k=i*24+j;m=i*24+(j+1)%24
                f.append((k-24,m-24,m,k))
    p=np.array(p)
    r=(pt-CENTER)@R.T+.10*p
    if dist:r[:,[0,2]]/=1+r[:,1,None]/dist
    sphere=board.obj(r*sc+v(x,0,-y),f,board.gray[0]).data
    for mat in board.gray[1:]:sphere.materials.append(mat)
    shade=np.round(3+3*p[np.array(f)].mean(1)@unit(v(-.57,-.44,.72))).astype('i')
    sphere.polygons.foreach_set("material_index",shade)

def figure(board,film,t,x,y,sc,yaw=180,distance=5,show_ball=True):
    if distance:pitch,dist=camera(distance)
    else:pitch=0;dist=None
    f=film.pose('throw',t)
    board.figure(x,y,sc,yaw,pitch,f,focus=CENTER,distance=dist)
    if show_ball:ball(board,ball_at(film,t),x,y,sc,yaw,pitch,dist)
def review(film,skins):
    from layout import clear,ink,cream,paper,Board,emission
    clear()
    board=Board(skins,film.texture(),2000,1630)
    mat=board.mat
    for j,(yaw,d,times) in enumerate([
        (180,5,[6,9,11.4,13.5,16.5,17.7,18.6,21]),
        (-90,0,[9,9.5,10,10.5,11,11.4,13.5,16.5]),
        (-90,0,[17,17.7,18.3,18.6,19.,19.6,20.5,22]),
        (0,0,[9,10.25,11,11.4,13.5,17.5,18.6,19.8])]):
        board.block(0,j*328,2000,328,[cream,paper,(186,192,180),paper][j])
        for i,t in enumerate(times):
            figure(board,film,t,i*250+125,j*328+156,176,yaw,d,t<=21)
            board.text(i*250+125,j*328+316,'%g'%t,13,ink)
    board.block(0,1312,2000,318,cream)
    for i,(y,d) in enumerate([(180,3),(180,5),(180,7),(-90,0),(0,0),(-130,0),(58,0),(-54,0)]):
        board.mat=emission(0) if i<4 else mat
        figure(board,film,13.5,125+i*250,1470,179,y,d,i>=4)
    board.render('tmp/review.png')
    clear()

TIMES=(.38,.45,.55,.62)
def measure(film,sec):
    f=film.pose("throw",30*sec)
    grips=[grip(f,s)[2] for s in (1,-1)]
    wrists=[f.H["hand"+k][2] for k in "LR"]
    top=f.skin(ch.pack)[:,2].max()
    return (*grips,*wrists,top)

def rear_strip(board,film,top):
    from layout import dark,ink,cream,sage,paper,terra
    txt,b=board.text,board.block
    b(0,top,1600,44,ink)
    txt(29,top+22,"THROW      /      REAR VIEW",19,cream,'LEFT',1.23)
    txt(1571,top+22,"5 M BEHIND      /      CAMERA HEIGHT   1.80 M      /      BALL DIAMETER   0.20 M",15,cream,'RIGHT',1.22)
    b(0,top+44,1600,290,(167,179,168))
    b(0,top+334,1600,44,paper)
    b(0,top+378,1600,62,cream)
    at=(.2,.3,.38,.45,.55,.59,.62,.7)
    steps=('BEND','PICKUP','HOLD','HOLD','HOLD','DIP','RELEASE','FLIGHT')
    for j,t in enumerate(at):
        x=100+197*j
        figure(board,film,t*30,x,top+191,158)
        txt(x,top+356,'%.2f S    /    %s'%(t,steps[j]),15,ink,spacing=1.14)
    b(398,top+330,586,4,ink,1600)
    b(1187,top+330,190,4,terra,1600)
    for j,sec in enumerate(TIMES):
        l,r,wl,wr,z=measure(film,sec)
        x=400*j
        if j:b(x,top+389,1.6,40,sage,1600)
        txt(x+26,top+409,'%.2f S'%sec,19,(156,63,34),'LEFT',1.18)
        for offset,name,height in [(150,'GRIP',(l+r)/2),(240,'WRIST',min(wl,wr)),(333,'BUNDLE',z)]:
            txt(x+offset,top+397,name,12,ink,spacing=1.28)
            txt(x+offset,top+419,'%.3f M'%height,16,ink,spacing=1.08)

def throw_checks(film):
    # Test the projected silhouette as well as the requested world heights.
    # A unit here is a metre on a plane through the origin of the shot,
    # perpendicular to the optical axis.
    def project(points,d):
        a,length=camera(d)
        p=(points-CENTER)@(rx(a)@rz(180)).T
        return p[:,[0,2]]/(1+p[:,1,None]/length)
    gaps=[];grips=[];wrists=[];knees=[];seen=[]
    for t in np.linspace(11.4,16.5,205):
        f=film.pose('throw',t)
        b=f.skin(ch.pack)
        g=np.array([grip(f,s) for s in sides])
        w=np.array([f.H['hand'+side(s)] for s in sides])
        gaps.append([g[:,2].min()-b[:,2].max(),w[:,2].min()-b[:,2].max()])
        seen.append([project(w,d)[:,1].min()-project(b,d)[:,1].max() for d in (3,5,7)])
        grips.append(g);wrists.append(w)
        for s in sides:
            hip,knee,foot=[f.H[name+side(s)] for name in ('leg','shin','foot')]
            knees.append(angle(knee-hip,foot-knee))
    gaps=np.min(gaps,0);seen=np.min(seen,0)
    jitter=max(norm(q) for q in np.ptp(grips,axis=0))
    offset=np.abs(np.mean(grips,axis=1)[:,0]).max()
    span=np.linalg.norm(np.diff(grips,axis=1),axis=2).max()
    assert min(gaps)>.30 and min(seen)>.30 and offset<.01 and jitter<.02
    assert max(knees)<7
    length_error=0;near=1
    B=ch.body;head=B.f[np.isin(B.tag,['face','scarf'])]
    arms=B.f[np.char.startswith(B.tag,'sleeve') | np.char.startswith(B.tag,'finger') | (B.tag=='tip')]
    hand_path=[]
    frames=np.linspace(0,45,1801)
    for t in frames:
        f=film.pose('throw',t)
        hand_path.append(target(f))
        for s in sides:
            for k in ('arm','fore'):
                n=k+side(s)
                length_error=max(length_error,abs(norm(f.R[n]@(bones[n][2]-bones[n][1]))/norm(bones[n][2]-bones[n][1])-1))
        if 9<=t<=24:
            b=B.skin(f)
            scarf=tree(b,head)
            assert not scarf.overlap(tree(b,arms)),('head/hand',t)
            if t<=18.6:near=min(near,scarf.find_nearest(ball_at(film,t))[3]-.10)
    vel=np.diff(hand_path,axis=0)*1200
    speeds=np.linalg.norm(vel,axis=1);i=speeds.argmax()
    peak=(frames[i]+.0125)/30
    release=vel[743:745].mean(0)
    print('minimum grip/wrist clearance',gaps,'projected',seen,'center error',offset,'span',span,'jitter',jitter)
    print('stretch error',length_error,'knee',max(knees),'ball-to-face min',near)
    print('peak',peak,speeds[i],'release velocity',release)
    assert length_error<.00001 and near>0 and abs(peak-.62)<.003 and release[1]>0
    return gaps,seen,jitter,offset,span,peak,speeds[i],release,max(knees),near

def passage(film):
    gaps,seen,jitter,offset,span,peak,speed,vector,knee,near=throw_checks(film)
    heights=[]
    for t in TIMES:
        l,r,wl,wr,top=measure(film,t)
        heights.append(f'| {t:.2f} | {l:.3f} | {r:.3f} | {wl:.3f} | {wr:.3f} | {top:.3f} | {min(wl,wr)-top:.3f} |')
    table='\n'.join(heights)
    return f"""## Throw seen from behind

The pickup ends at 0.30 s. Both heels rise as the load slides down the back. The inspection holds from 0.38 to 0.55 s. A quick dip sets up the backward release at 0.620 s. The game supplies the object and the 0.85–0.95 s hit.

Heights in metres above the floor come from the exported animation. Grip is the contact point near the fingers, wrist is the hand bone origin, and top is the highest deformed vertex of the entire bundle, including the utensils. The last column uses the lower wrist.

| Time (s) | Grip L | Grip R | Wrist L | Wrist R | Top | Wrist clearance |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{table}

Over 205 samples of the hold, minimum clearance was **{gaps[0]:.3f} m at the grips** and **{gaps[1]:.3f} m at the wrists**. The grip midpoint stayed within {max(1,int(np.ceil(1000*offset)))} mm of centre. The hands were at most {span:.3f} m apart at the grips and moved less than {int(np.ceil(1000*jitter))} mm each. Knee bend stayed under {np.ceil(knee):.0f}° with no arm stretch.

At 1.80 m eye height, the smaller projected wrist clearance measured {seen[0]:.3f}, {seen[1]:.3f} and {seen[2]:.3f} m from 3, 5 and 7 m behind, measured in the image plane through the aim point. The sheet uses a fixed camera 5 m back. The 0.20 m grey ball appears only in the proof. Its flight illustrates a 5 m throw to the middle of the hit window.

The grip midpoint peaked at {speed:.1f} m/s at {peak:.4f} s, sampled at 1,200 Hz. At release it moved {vector[1]:.1f} m/s back and {vector[2]:.1f} m/s up. During the lift and release the ball cleared the face and hood by at least {int(1000*near)} mm."""
