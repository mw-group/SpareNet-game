"""Baked cord controls. Four existing prop markers unroll a bight on the road.
The junction with the stationary length is a full ring, weighted only to root.
Fitting runs on the blended skin itself, so the centreline distances include LBS.
"""
from gesture import *
sticks=['gripR','gripL','back','belt','root']
guide=np.array([
 [-178,372,212],[-142.4,357.6,173.6],[-106.8,343.2,135.2],[-70.2,306.8,89.8],[-32.6,289.4,20.4],[0,300,20],
 [0,370,20],[0,392,31],[0,414,31],[0,440,20],
 [0,468,20],[-1,492,27],[-16,518,27],[-55,520,20],
 [-128,483,20],[-241,457,20],[-306,469,20],[-346,512,20],[-357,551,20],
 [-333,586,20],[-282,603,20],[-194,601,20],[-100,581,20],[-40,570,20],[-15,582,20],[0,600,20]],float)
radius=np.array([16]*5+[22.6,22.6,35,35,22.6,22.6,30,30,22.6]+[20]*10+[22.6]*2)
N=len(guide)
weights=np.zeros((N,5))
for i,(j,t) in enumerate([(0,0),(0,.06),(0,.14),(0,.30),(0,.68),(1,0),
    (1,.08),(1,.12),(1,.18),(1,.24),(1,.41),(1,.53),(1,.66),(1,.79),
    (1,.96),(2,.07),(2,.17),(2,.31),(2,.5),(2,.69),(2,.84),(2,.98),(3,.18),(3,.56),(3,.82),(3,1)]):
    weights[i,j:j+2]=[1-t,t]
seg=np.linalg.norm(np.diff(guide,axis=0),axis=1)
length=np.r_[0,np.cumsum(seg)]
# Define the joint-neutral form at a partial lift. Each pivot is located
# on the cord to avoid the pinching of long virtual levers at tight bends.
fold=np.array([lean(-26),pitch(-36),lean(42),lean(-42),I])
piv=guide[[5,5,18,18,25]]
origin=np.array([v(70,457,790),v(70,457,790),v(-238,594,321),v(-238,594,321),guide[-1]])
scalev=np.array([scale]*4+[1.])
def skew(p):
    x,y,z=np.moveaxis(p,-1,0)
    a=np.zeros_like(x)
    return np.stack((a,-z,y,z,a,-x,-y,x,a),-1).reshape((*p.shape,3))
def rotate(p):
    r=np.maximum(1.e-10,np.linalg.norm(p,axis=-1))[:,None,None]
    k=skew(p)/r
    return I+np.sin(r)*k+(1-np.cos(r))*(k@k)
def bindpts(desired):
    a=fold*scalev[:,None,None]
    b=piv-(a@origin[...,None])[...,0]
    return np.linalg.solve((weights@a.reshape(5,9)).reshape(-1,3,3),(desired-weights@b)[:,:,None])[...,0]
rest=bindpts(guide)
def calc(r,t):
    levers=scalev[None,:,None]*(rest[:,None,:]-origin)
    arms=np.einsum('jkl,ijl->ijk',r,levers)
    pts=(weights[...,None]*(arms+t)).sum(1)
    return pts,arms
def goals(frame,t):
    left=frame['gripL'][0].copy()
    right=frame['gripR'][0].copy()
    a=smooth((left[2]-20)/185)
    h=smooth((left[2]-20)/930)
    lift=sat((left[2]-20)/930)
    left[0]-=a*(18-13*h)
    left[1]+=a*(16+17*h)
    eye=smooth((left[2]-668)/260)
    # The payout passes around the hook of her left thumb and forward.
    targets=guide.copy()
    d=length[:6]/length[5]
    for j,u in enumerate(d):
        targets[j]=mix(right,left,u)+mix(guide[j]-mix(guide[0],guide[5],u),v(0,-6,-14*(1-eye))*sin(pi*u),a)
    # Guide the slack out along the road, then back under her measuring hand.
    C=curve(lift,[(0,-43,518,20),(.125,22,583,133),(.31,86,752,178),(.55,128,805,338),(.74,174,781,484),(1,191,636,748)])
    D=curve(lift,[(0,-357,551,20),(.15,-321,542,20),(.34,-268,646,43),(.58,-185,794,142),(.8,-83,799,241),(1,40,698,408)])
    for i,j,x,y in [(5,13,left,C),(13,18,C,D),(18,25,D,guide[-1])]:
        for k in range(i+1,j+1):
            u=(length[k]-length[i])/(length[j]-length[i])
            e=guide[k]-mix(guide[i],guide[j],u)
            bulge=[v(28,32,-11),v(0,13,-22),v(-23,-45,-23)][[5,13,18].index(i)]
            targets[k]=mix(x,y,u)+mix(e,bulge*sin(pi*u),h)
    return targets
def fit(goal,r,t,loops=40):
    # Damped Gauss-Newton iterations on the four rigid frames. We constrain
    # arc lengths directly instead of scaling a cylinder between sockets.
    for step in range(loops):
        pt,a=calc(r,t)
        jac=(weights[:,:4,None,None]*np.concatenate((np.broadcast_to(I,(N,4,3,3)),-skew(a[:,:4])*.006),axis=-1)).transpose(0,2,1,3).reshape(N,3,24)
        delta=np.diff(pt,axis=0)
        size=np.linalg.norm(delta,axis=1)
        tg=delta/size[:,None]
        jlen=np.einsum('nk,nkj->nj',tg,np.diff(jac,axis=0))
        factor=np.full((N,3),.105)
        factor[0]=factor[5]=7
        factor[1]=.64
        factor[4]=.29
        factor[6]=.21
        low=pt[:,2]<radius*1.18
        factor[low,2]=1.
        factor[12:15]=.26
        base=goal.copy()
        base[low,2]=np.maximum(base[low,2],radius[low]*1.38)
        # Penalise tight kinks, allowing the bight to open gradually.
        wt=np.where(seg<46,5.,3.5)
        wt[4]=5.;wt[22:]=9.;wt[19]=4.;wt[12]=5.5
        wt*=np.minimum(1,(step+2)*.27)
        smoothness=.105
        J=np.vstack(((jac*factor[...,None]).reshape(-1,24),wt[:,None]*jlen,np.diff(jac,n=2,axis=0).reshape(-1,24)*smoothness,np.eye(24)*.137))
        res=np.r_[((base-pt)*factor).ravel(),(seg-size)*wt,np.diff(goal-pt,n=2,axis=0).ravel()*smoothness,np.zeros(24)]
        split=smooth((goal[5,2]-20)/66)*smooth((433-goal[5,2])/172)
        if split:
            # Faces of the bight slide past each other as it opens.
            lift=pt[13:16,2]-pt[23:20:-1,2]
            constraint=split*np.array([91,75,59])
            gain=1.23*(lift<constraint)
            J=np.vstack([J,gain[:,None]*(jac[13:16,2]-jac[23:20:-1,2])])
            res=np.r_[res,gain*(constraint-lift)]
        # Keep the section frames from rolling over one another.
        turn=np.zeros((4,6));turn[:,3:]=np.cross(r[:4].transpose(0,2,1),I).sum(1)*26
        J=np.vstack((J,np.eye(24)*np.tile([0.,0.,0.,.34,.34,.34],4)))
        res=np.r_[res,turn.ravel()*.34]
        q=np.linalg.solve(J.T@J,J.T@res).reshape(4,6)
        q*=min(.35,27/max(abs(q).max(),1e-5))
        t[:4]+=q[:,:3]
        r[:4]=rotate(q[:,3:]*.006)@r[:4]
    return r,t,calc(r,t)[0]
def build():
    r=fold.copy();t=piv.copy()
    keys={}
    for i in range(67):
        if i<=8 or i>=59:
            r=fold.copy();t=piv.copy()
            pts=guide.copy()
        else:
            target=goals(anim('pull',i),i)
            r,t,pts=fit(target,r,t)
        keys[i]=(r.copy(),t.copy(),pts)
    return keys
if __name__=='__main__':
 print(length.round().astype(int))
 keys=build()
 for i in range(8,60):
    r,t,p=keys[i]
    ratio=np.linalg.norm(np.diff(p,axis=0),axis=1)/seg
    s=np.linalg.svd((weights@r.reshape(5,9)).reshape(N,3,3),compute_uv=False)
    print(i,round(ratio.min(),2),round(ratio.max(),2),np.argmax(ratio), 'pinch',round(s.min(),2), 'floor',round(min(p[:,2]-radius*.866),1),p[[5,13,18,23]].round().astype(int).tolist())

def rig_cord():
    # The two grip markers and the spare back and belt sockets carry the rope,
    # leaving the four cloth markers and the skeleton at their original jobs.
    keys=build()
    for i,(r,t,pts) in keys.items():
        payout[i]={n:(t[j]+r[j]@(P0[n]-origin[j])*scale,r[j]) for j,n in enumerate(sticks[:-1])}
    initial.update(payout[0])

def lay(m):
    rig_cord()
    m.start=len(m.P)
    # Transport the transverse axes around the turn so that the lay follows
    # the bend. A flat on the road rather than a vertex at the bottom.
    tangents=np.diff(guide,axis=0)
    tangents/=np.linalg.norm(tangents,axis=1)[:,None]
    side=X
    for j,ctr in enumerate(guide):
        if j==0:d=tangents[0]
        elif j==N-1:d=Y
        else:d=unit(tangents[j-1]+tangents[j])
        if j==0:side=unit(Y-d*d[1])
        elif j<5:side=unit(side-d*(d@side))
        elif j>=5:side=unit(np.cross(d,Z))
        if j==5:side=unit(v(.82,-.57,0))
        up=unit(np.cross(side,d))
        if j==5:up=Z
        if j>=6:up=Z
        if j in (11,12):
            theta=.49 if j==11 else 1.13
            side=v(cos(theta),sin(theta),0)
        if j<5:
            # Blend out twist in the running part entering the pinch.
            q=unit(np.cross(side,d))
            turn=[0,0,-.13,-.26,-.38][j]
            side=side*cos(turn)+q*sin(turn)
            up=unit(np.cross(side,d))
        if 15<=j<=24:
            # Bias the bend sections halfway towards the extended lay.
            horizontal=[0,.13,.29,.47,.13,.08,.02,-.08,-.14,.12][j-15]
            vertical=[.06,.13,.14,.22,.35,.31,.28,.33,.48,.52][j-15]
            across=unit(np.cross(Z,side))
            side=unit(side+horizontal*across)
            up=Z+vertical*across
        ring=[]
        for k in range(6):
            a=k*pi/3+(pi*4/3 if j<5 else 0)
            r=radius[j] if j!=24 else 20.
            p=ctr+side*(cos(a)*r)+up*(sin(a)*r*(23.09401/22.6 if j>=5 else 1.))
            if j in (7,8,11,12):p[0]+=(r/22.6-1)*sin(ctr[1]*.07)*7
            ring.append(m.add(p,dict(zip(sticks,weights[j]))))
        if j:m.band(last,ring,length[j-1]/length[-1],length[j]/length[-1],'span')
        last=ring
    m.stop=len(m.P)
