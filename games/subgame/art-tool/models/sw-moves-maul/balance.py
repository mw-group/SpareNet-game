"""Polish the keyed wrist bank. Dynamic programming on SO(2) with arm/haft clearance.
The pin constraint and the six keyed spatial channels remain on the same hand control."""
from motion import *
import motion
def nrm(x):return np.linalg.norm(x,axis=-1)
def un(x):return x/nrm(x)[...,None]
def dot(a,b):return (a*b).sum(-1)
def bias(w):
    return ((w+180)%360)-180
def solve(f,angles):
    g,a=f.input
    az,e,r=g[3:]
    b=yaw(az)@pitch(-e-f.adjust)
    D=b@Y
    rad=np.radians(angles)
    hint=np.sin(rad)[:,None]*b[:,0]+np.cos(rad)[:,None]*b[:,2]
    H=un(hint+.51*D)
    W=g[:3]-.092*H
    S=f.pos('armR')
    pole=a[:3]
    axis=un(W-S)
    reach=nrm(W-S)
    d=np.clip(reach,.164,.58158)
    B=S+d[:,None]*axis
    out=un(pole-axis*dot(axis,pole)[:,None])
    q=(.315**2-.267**2+d*d)/(2*d)
    E=S+axis*q[:,None]+np.sqrt(.315**2-q**2)[:,None]*out
    G=B+.092*H
    low=un(B-E)
    wrist=np.degrees(np.arccos(np.clip(dot(low,H),-1,1)))
    def margin(P):
        V=P-G
        return nrm(V-np.clip(dot(V,D),-.25,1)[:,None]*D)
    score=(wrist/52)**2+np.maximum(0,(wrist-62)/18)**2+(.25*bias(r-angles)/90)**2
    score+=np.maximum(0,reach-.582)**2*25
    for point,dist in [(E,.074),(mix(E,B,.25),.075),(mix(E,B,.5),.073),(mix(E,B,.75),.068),(B,.056),(S,.12),((S+E)/2,.086)]:
        score+=(np.maximum(0,dist-margin(point))/.009)**2
    return score
def solveclip(name):
    fn=getattr(motion,name.replace('-','_'))
    ts=np.unique(np.round(np.r_[np.arange(0,durations[name],1/30),durations[name]],6))
    fs=[fn(t) for t in ts];angles=np.arange(-180,180,3)
    c=np.array([solve(f,angles) for f in fs])
    start={'light2':-78,'heavy':-156}.get(name,24)
    end=-156 if name in ('heavy','run-hit') else 24
    if name not in ('run-hit','fall-hit','roll-hit'):c[0]+=bias(angles-start)**2*1e3
    c[-1]+=bias(angles-end)**2*1e3
    if name=='light1':c[32]+=bias(angles+78)**2*1e3
    change=bias(angles[:,None]-angles[None,:])
    dist=(change/14)**2+(change/34)**6
    order=[]
    for i in range(1,len(ts)):
        tmp=c[i-1][:,None]+dist*(1/30/(ts[i]-ts[i-1]))**2
        order.append(tmp.argmin(0));c[i]+=tmp.min(0)
    path=[c[-1].argmin()]
    for prev in order[::-1]:path.append(prev[path[-1]])
    roll=np.degrees(np.unwrap(np.radians(angles[path[::-1]])))
    roll[1:-1]=np.convolve(roll,[.2,.6,.2],'valid')
    if name=='light1':
        roll[32]=roll[32]+bias(-78-roll[32])
        ts[32]=1.06
    if name=='heavy':roll[12:19]=roll[14]

    return [ts.tolist(),roll.tolist()]
if __name__=='__main__':
    bankdata.clear()
    json.dump({name:solveclip(name) for name in durations},open('bank.json','w'))
