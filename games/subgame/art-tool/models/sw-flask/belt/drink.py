# The clip 'drink' of hero.glb: hand to the left back of the hip, the bottle in the fingers at the chin, head back, home again. Same length, same moments. Only arm, hand, neck and head are new.
import sys; sys.path.insert(0,'.'); from g import *
SRC='../../../../soulwork/assets/models/hero.glb'; j,b=load(SRC); r=Rig(j,b).clip('drink'); LEN=1.1; F=33; X=lambda t:unit
np.set_printoptions(precision=3,suppress=True)
def smooth(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def env(t,a,b_,c,d): return smooth((t-a)/(b_-a))*(1-smooth((t-c)/(d-c)))
def quat(X_,Y,Z):
    m=np.stack([X_,Y,Z],1); w=np.sqrt(max(0,1+m[0,0]+m[1,1]+m[2,2]))/2
    q=np.array([np.copysign(np.sqrt(max(0,1+m[0,0]-m[1,1]-m[2,2]))/2,m[2,1]-m[1,2]),np.copysign(np.sqrt(max(0,1-m[0,0]+m[1,1]-m[2,2]))/2,m[0,2]-m[2,0]),np.copysign(np.sqrt(max(0,1-m[0,0]-m[1,1]+m[2,2]))/2,m[1,0]-m[0,1]),w]); return unit(q)
def hand(y,z): y=unit(y); z=np.asarray(z,float); z=unit(z-y*(z@y)); return quat(np.cross(y,z),y,z)
def local(p,name,q):
    up=r.n[r.up[r.id[name]]]['name']; p[name][1]=unit(qmul(qinv(r.world(p,up)[1]),q))
KINS={'great':('great',.3),'maul':('maul',.3),'pole':('pole',.3)} # whose walk, and which second of it
A=.105 # from the wrist to the middle of the bottle, along the hand
rest=Rig(j,b); rest.ch=[]; R0=rest.pose(0); LU=np.linalg.norm(R0['foreL'][0]); LF=np.linalg.norm(R0['handL'][0])
SK=R0; hipAt=np.array([.125,.905,-.178]) # the bottle's middle on the hip, standing as built
sw,sq=rest.world(R0,'skirtB'); HIP=rot(qinv(sq),hipAt-sw); HQ=qinv(sq)
def head(p,t):
    k=env(t,.42,.60,.80,.95)
    for nm,back,turn in (('neck',5,5),('head',13,9)):
        P,Q=r.world(p,nm); q=qmul(axis([1,0,0],-back*k),qmul(axis([0,1,0],turn*k),Q)) if 0 else None
        f=rot(r.world(p,'hips')[1],[1,0,0]); local(p,nm,qmul(axis(f,-back*k),qmul(axis([0,1,0],turn*k),Q)))
def shield(gp,gq):
    """A shield on the back of the forearm, as figure.ts writes it: hung turned by z and x, the plate in it by y."""
    q=qmul(qinv(gq),axis([0,1,0],-90)); m=np.stack([rot(q,e) for e in np.eye(3)],1) # = Rz Rx Ry
    rx=np.degrees(np.arcsin(np.clip(m[2,1],-1,1))); rz=np.degrees(np.arctan2(-m[0,1],m[1,1])); ry=np.degrees(np.arctan2(-m[2,0],m[2,2])); at=rot(qinv(gq),np.array([-.095,-.25,0])-gp)
    json.dump(gq.tolist(),open('gripq.json','w'))
    json.dump({'turn':[rx,ry,rz],'at':at.tolist()},open('away.json','w')); print('AWAY',open('away.json').read())
def goals(p):
    """Wrist and turn of the hand at the hip and at the mouth, in this pose."""
    S,Q=r.world(p,'skirtB'); c=S+rot(Q,HIP); up=rot(qmul(Q,HQ),[0,1,0]); y=unit([-.55,-.75,-.1]); H=(c-y*(A+.01),hand(y,up)) # knuckles down behind him, thumb up
    P,Q=r.world(p,'head'); m=P+rot(Q,[0,-.018,.112]); fwd=rot(Q,[0,0,1]); lf=rot(Q,[1,0,0]); u=rot(Q,[0,1,0])
    belly=unit(.62*lf+.52*np.array([0,1,0])+.62*np.array([fwd[0],0,fwd[2]])); c=m+belly*.088; y=np.array([-.12,1,-.12]); M=(c-unit(y-belly*(y@belly))*A,hand(y,-belly))
    return H,M,m,c
def bake(t):
    p=r.pose(t); O=r.world(p,'handL'); O=(O[0],O[1]); head(p,t); H,M,m,c=goals(p)
    S=r.world(p,'armL')[0]; out=(S+np.array([.24,-.20,.30]),hand([-.25,.75,.6],[-.3,.3,-.6])); side=(S+np.array([.30,-.40,.02]),hand([-.05,-.6,.7],[0,.8,.3]))
    keys=[(0,O),(.20,H),(.28,H),(.36,side),(.46,out),(.58,M),(.80,M),(.87,out),(.92,side),(.97,H),(1.0,H),(1.1,O)]
    T=[k[0] for k in keys]; k=min(np.searchsorted(T,t,side='right')-1,len(T)-2); u=(t-T[k])/(T[k+1]-T[k]); X=[q[1][0] for q in keys]
    def tan(i):
        if i==0 or i==len(T)-1: return np.zeros(3)
        if T[i] in(.20,.28,.58,.80,.97,1.0): return np.zeros(3)
        return (X[i+1]-X[i-1])/(T[i+1]-T[i-1])
    h=T[k+1]-T[k]; w=(2*u**3-3*u**2+1)*X[k]+(u**3-2*u**2+u)*h*tan(k)+(-2*u**3+3*u**2)*X[k+1]+(u**3-u**2)*h*tan(k+1); q=slerp(keys[k][1][1],keys[k+1][1][1],smooth(u))
    k0=smooth(t/.2) if t<.2 else smooth((1.1-t)/.1) if t>1.0 else 1.
    if t<=0 or t>=1.1: return r.pose(t),None,None,None
    d=w-S; L=np.linalg.norm(d); mx=(LU+LF)*.985
    if L>mx: w=S+d/L*mx; short=L-mx; d=w-S; L=mx
    else: short=0
    # the elbow keeps its old side at both ends, goes back at the hip and out and down at the mouth
    old=r.world(r.pose(t),'foreL')[0]-r.world(r.pose(t),'armL')[0]; mo=env(t,.30,.58,.80,.95); pole=(1-mo)*np.array([.45,.05,-.9])+mo*np.array([.45,-.55,.75]); pole=unit(old)*(1-k0)+unit(pole)*k0
    e=unit(d); n=unit(pole-e*(pole@e)); ca=(LU**2+L**2-LF**2)/(2*LU*L); E=S+e*LU*ca+n*LU*np.sqrt(max(0,1-ca*ca))
    for nm,to in (('armL',E),('foreL',w)):
        P,Q=r.world(p,nm); kid=r.world(p,'foreL' if nm=='armL' else 'handL')[0]; local(p,nm,qmul(between(kid-P,to-P),Q))
    # half of the turn of the hand along the forearm belongs to the forearm
    P,Q=r.world(p,'foreL'); ax=unit(w-P); hq=r.world(p,'handL')[1]; dq=qmul(q,qinv(hq)); tw=2*np.degrees(np.arctan2(dq[:3]@ax,dq[3])); tw=(tw+180)%360-180
    local(p,'foreL',qmul(axis(ax,tw*.5),Q)); local(p,'handL',q)
    return p,short,m,tw
if __name__=='__main__':
    ts=np.linspace(0,LEN,F+1); names=['chest','neck','head','armL','foreL','handL']; out={n:[] for n in names}
    for t in ts:
        p,s,m,tw=bake(t)
        for n in names:
            q=p[n][1]; 
            if out[n] and out[n][-1]@q<0: q=-q
            out[n].append(q)
        if m is not None: print(round(t,2),'short %.3f twist %.0f'%(s,tw),'wrist',r.world(p,'handL')[0],'mouth',m,'elbow',r.world(p,'foreL')[0])
    a=next(a for a in j['animations'] if a['name']=='drink'); 
    def add(arr,t):
        while len(b)%4: b.append(0)
        arr=arr.astype('<f4'); j['bufferViews'].append({'buffer':0,'byteOffset':len(b),'byteLength':arr.nbytes}); b.extend(arr.tobytes()); x={'bufferView':len(j['bufferViews'])-1,'componentType':5126,'count':len(arr),'type':t}
        if t=='SCALAR': x['min']=[float(arr.min())]; x['max']=[float(arr.max())]
        j['accessors'].append(x); return len(j['accessors'])-1
    T=add(ts,'SCALAR')
    for n in names:
        s={'input':T,'output':add(np.array(out[n]),'VEC4'),'interpolation':'LINEAR'}; c=next((c for c in a['channels'] if c['target']['node']==r.id[n] and c['target']['path']=='rotation'),None)
        a['samplers'].append(s)
        if c: c['sampler']=len(a['samplers'])-1
        else: a['channels'].append({'sampler':len(a['samplers'])-1,'target':{'node':r.id[n],'path':'rotation'}})
    # With a long weapon the arm of the sword puts it half a metre into the floor: there the right arm stays as it carries the thing in walking.
    import copy; two=add(np.array([0,LEN]),'SCALAR'); ARM=['shoulderR','armR','foreR','handR','gripR']; walk=Rig(j,b)
    for kin in KINS:
        j['animations']=[x for x in j['animations'] if x['name']!=kin+'-drink']; q=copy.deepcopy(a); q['name']=kin+'-drink'; walk.clip(KINS[kin][0]+'-walk'); pose=walk.pose(KINS[kin][1]); print(kin,[x[:2] for x in walk.ch if x[0] in('gripR','gripL') or x[1]!='rotation'])
        for n in ARM:
            q['samplers'].append({'input':two,'output':add(np.array([pose[n][1]]*2),'VEC4'),'interpolation':'LINEAR'}); c=next((c for c in q['channels'] if c['target']['node']==r.id[n] and c['target']['path']=='rotation'),None)
            if c: c['sampler']=len(q['samplers'])-1
            else: q['channels'].append({'sampler':len(q['samplers'])-1,'target':{'node':r.id[n],'path':'rotation'}})
        used=sorted({c['sampler'] for c in q['channels']}); q['samplers']=[q['samplers'][i] for i in used]
        for c in q['channels']: c['sampler']=used.index(c['sampler'])
        j['animations'].append(q)
    save('hero-drink.glb',j,b)
    # how the bottle sits: in the hand (from gripL) and on the hip (from skirtB)
    gp,gq=R0['gripL'][0],R0['gripL'][1]; c=np.array([0,A,0])-gp; at=rot(qinv(gq),c); turn=qmul(qinv(gq),quat(np.array([-1.,0,0]),np.array([0,0,1.]),np.array([0,1.,0]))); shield(gp,gq); json.dump({'hand':[at.tolist(),turn.tolist()],'hip':[HIP.tolist(),HQ.tolist()]},open('sits.json','w')); print(open('sits.json').read())
