from sculpt import *
from rig import ik,rest
import math,struct,json,os
from mathutils import Matrix
import bpy
from mathutils.bvhtree import BVHTree
BOWL='belt'
twist=-105;turnRate=.28;outset=36
recoil=0;spread=29;raiseBy=24
LENGTHS={'stay':180,'talk':120,'give':72,'flinch':36}
def transform(p=O,R=I):
    a=np.eye(4);a[:3,:3]=R;a[:3,3]=p;return a
def blendrot(A,B,t):
    # Preserve the exact input matrices on holds shared by multiple clips.
    if t==0:return A
    if t==1:return B
    a=Matrix(A).to_quaternion();b=Matrix(B).to_quaternion()
    return np.array(a.slerp(b,float(t)).to_matrix())
def loadref():
    b=open('refs/sw-hero.glb','rb').read();l=struct.unpack_from('<I',b,12)[0]
    g=json.loads(b[20:20+l])
    indices=g['skins'][0]['joints']
    nodes={g['nodes'][i]['name']:g['nodes'][i] for i in indices}
    parents={'root':None}
    for n,node in nodes.items():
        for i in node.get('children',[]):parents[g['nodes'][i]['name']]=n
    a=g['accessors'][g['skins'][0]['inverseBindMatrices']]
    view=g['bufferViews'][a['bufferView']]
    ib=np.frombuffer(b,dtype='<f4',offset=28+l+view.get('byteOffset',0)+a.get('byteOffset',0),count=len(nodes)*16).reshape(-1,4,4).transpose(0,2,1).astype(float)
    return nodes,parents,ib,indices
nodes,parents,ib,indices=loadref()
joint=list(nodes)
conv=np.array([[-1,0,0],[0,0,1],[0,1,0]])
base=np.linalg.inv(ib)
restP={n:conv.T@b[:3,3]*1000 for n,b in zip(joint,base)}
# Each frame is a set of world space attachment frames (joint origin, rotation
# from the hero). Skinning is precompensated for the sculptor's fitting pose.
def frame(name='talk',t=0,fit=False,verbose=False):
    f={'root':(O,I)}
    def put(n,p,R):f[n]=(p,R)
    def attach(n,R=None):
        par=parents[n];a,b=f[par]
        put(n,a+scale*b@(restP[n]-restP[par]),b if R is None else R)
    # hips and legs never depend on upper body targets
    put('hips',H,I)
    for k,s in sides.items():
        put('leg'+k,H+v(s*86,0,0),pitch(-63))
        put('shin'+k,v(s*75.68,5,86),pitch(83))
        put('foot'+k,v(s*76.56,-377,55),pitch(110))
        put('toe'+k,v(s*76,-504,53),pitch(111))
    put('skirtF',H+v(0,122,50),pitch(-39))
    put('skirtB',H+v(0,-95,159),pitch(6))
    c,look,roll,extension,step,openup,pick,flinch,bowl=controls(name,t)
    if fit:c=look=roll=extension=0
    spine=pitch(c*.86)@lean(roll*.46)
    chest=pitch(c)@lean(roll)
    neck=blendrot(chest,look,.48) if not fit else I
    if fit:look=I
    bendWeight=max(0,(c-15)/42)
    put('spine',H+Z*125+v(0,56,63)*bendWeight,spine)
    attach('chest',chest);attach('neck',neck)
    lift=max(0,(neck[:,2]-look[:,2])@neck[:,1])
    put('head',f['neck'][0]+neck@v(0,43,85.4+lift*78),look)
    attach('back')
    for k,s in sides.items():
        sh,U,F,G,J=['shoulder'+k,'arm'+k,'fore'+k,'hand'+k,'fingers'+k]
        A,D,T,N=armBasis(s)
        Ra=axes(D,T)
        def armrot(n,B):return B@axes(rest[n][1][:,0],Y).T
        reach=extension-recoil*flinch*(s>0)
        attach(sh,chest@yaw(-s*reach))
        shoulder=f[sh][0]+f[sh][1]@v(s*147.12,0,27.28)
        if fit:
            elbow=shoulder+D*277
            wrist=shoulder+D*512
            elbowFrame=foreFrame=handFrame=Ra
            bend=0
        else:
            wrist,handFrame,bend=handcontrol(k,s,name,t,step,openup,pick,flinch,bowl)
            pole=v(.96*s,-1,-.64)
            shoulder+=v(0,-16,raiseBy)*flinch*(s>0)+X*s*(outset*smooth((c-10)/35)+6+flinch*spread)
            elbow,goal,r1,r2=ik(shoulder,wrist,pole,277,235,147)
            elbowFrame=axes(r1[:,0],unit(-.28*r1[:,1]+np.cross(X,r1[:,0])))
            # distribute elevation through the shoulder without turning the armhole inside out
            reachMix=smooth((r1[:,0]@chest[:,2]+.8)/1.32)
            elbowFrame=elbowFrame@pitch(-s*twist*reachMix)
            scapula=blendrot(f[sh][1],armrot(U,elbowFrame),turnRate*reachMix)
            pivot=shoulder-scapula@v(s*147.12,0,27.28)
            put(sh,pivot,scapula)
            foreFrame=axes(r2[:,0],unit(np.cross(elbowFrame[:,2],r2[:,0])+.25*(-r2[:,1])+.67*handFrame[:,1]))
            # Carry supination through the two forearm rings to preserve the wrist.
            wristGuide=axes(r2[:,0],handFrame[:,1])
            foreFrame=blendrot(foreFrame,wristGuide,(.36+.42*reachMix)*smooth((r1[:,0]@r2[:,0]+.04)/.64))
            err=np.linalg.norm(goal-wrist)
            if verbose and (err>1 or t==0):print(name,t,k,'reach',round(err,2),np.round(np.array([shoulder,elbow,wrist]),1).tolist())
        put(U,shoulder,armrot(U,elbowFrame))
        put(F,elbow,armrot(F,foreFrame))
        put(G,wrist,armrot(G,handFrame))
        put(J,wrist+handFrame[:,0]*81,armrot(J,handFrame@np.array([[cos(bend),0,s*sin(bend)],[0,1,0],[-s*sin(bend),0,cos(bend)]])))
        attach('grip'+k)
    # One moving dish. The belt joint sits under the stationary pelvis and
    # interpolates a straight path even when the hands twist quickly.
    put(BOWL,restP[BOWL] if fit else restP[BOWL]+bowl-B0,I)
    # apron corner, folded at the belt and carried to the rim
    pt,rot=cloth(name,t,step,bowl)
    for n in ['cape1','cape2']:
        delta=scale*pitch(-85)@(restP[n]-v(0,-230,1070))
        put(n,delta if fit else pt+rot@delta,pitch(-85) if fit else rot@pitch(-85))
    return f
from acting import controls,cloth,handcontrol
def matrices(f):
    A=np.stack([transform(p,R*(1. if n in ('root',BOWL) else scale))@transform(-restP[n]) for n in joint for p,R in [f[n]]])
    # Fit the folded trousers to the hero's shin lengths. Keep the knee pivot
    # and apply the same similarity to the shoe and both lower-leg joints.
    for k in sides:
        pivot=restP['shin'+k]
        S=transform(pivot,I*1.17620)@transform(-pivot)
        for link in ('shin','foot','toe'):
            A[joint.index(link+k)] = A[joint.index(link+k)]@S
    return A
def weights(m):
    W=np.zeros((len(m.V),len(nodes)))
    for i,w in enumerate(m.W):
        for n,a in w.items():W[i,joint.index(n)]=a
    return W
def bind(m):
    W=weights(m)
    A=(W@matrices(frame(fit=True)).reshape(len(nodes),16)).reshape(-1,4,4)
    xyz=np.asarray(m.V)
    R=np.linalg.inv(A[:,:3,:3])
    P=(R@(xyz-A[:,:3,3])[:,:,None]).squeeze(-1)
    return np.c_[P,np.ones(len(P))],W
def skin(binding,M):
    P,W=binding
    return ((W@M.reshape(len(nodes),16)).reshape(-1,4,4)@P[:,:,None])[:,:3,0]
def contacts(verts,D,verbose=False):
    V,U=verts
    F,tag=D['body'][:2];G,other=D['table'][:2]
    a=BVHTree.FromPolygons(V.tolist(),F.tolist(),all_triangles=True)
    b=BVHTree.FromPolygons(U.tolist(),G.tolist(),all_triangles=True)
    from collections import Counter
    crossed=[(i,j) for i,j in a.overlap(a) if i<j and set(F[i]).isdisjoint(F[j])]
    hits=a.overlap(b)
    otherHits=[(i,j) for i,j in b.overlap(b) if i<j and set(G[i]).isdisjoint(G[j])]
    label=lambda a,b:'/'.join(sorted([a,b]))
    counts=Counter(label(tag[i],tag[j]) for i,j in crossed)
    counts.update(label(tag[i],other[j]) for i,j in hits)
    counts.update(label(other[i],other[j]) for i,j in otherHits)
    if verbose:
        for pair in set(label(tag[i],tag[j]) for i,j in crossed):
            entries=[(i,j) for i,j in crossed if label(tag[i],tag[j])==pair]
            pts=np.array([V[F[[i,j]]].mean(axis=(0,1)) for i,j in entries])
            i,j=entries[0]
            print(pair,np.round(pts.mean(0)).tolist(),D['body'][2][[i,j]].mean(axis=1).round(1).tolist())
        print('crossings',counts)
        for i,j in crossed[:3]:print(i,j,V[F[[i,j]]].mean(axis=1).round().tolist())
    return counts
def publish(skins,D,stage):
    bindings=[bind(s) for s in skins]
    print('rest');contacts([p[:,:3] for p,w in bindings],D,True)
    def evaluate(n,t,verbose=False):
        M=matrices(frame(n,t,False,verbose))
        return [skin(b,M) for b in bindings]
    p=evaluate('talk',0,True)
    contacts(p,D,True)
    if stage in ("all","check","scan"):
        for name,length in LENGTHS.items():
            errors=[]
            for t in range(length+1):
                p=evaluate(name,t,True)
                hits=contacts(p,D)
                if hits:errors.append((t,dict(hits)))
            print(name,length+1,"samples. Crossings",len(errors),errors[:6])
    if stage=='scan':return
    if stage in ('glb','render','all'):
        from publish import glb
        glb(skins,D,bindings)
        if stage=='glb':return
    import proof
    proof.render(D,evaluate,stage)

