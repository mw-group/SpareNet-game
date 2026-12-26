"""Continuity pass for the IK plane. Cost is sampled round the elbow circle,
then the whole arc is solved together. Angles are never wrapped independently."""
from field import *
def squares(a):return np.einsum('...i,...i->...',a,a)
def obstacles(f):
    m=[];rad=[]
    def put(a,r):m.append(a);rad.append(r)
    R=f.rot('chest')
    for d in [-.06,.06]:
        put(f.pos('chest')+R@v(d,0,.04),.119)
        put(f.pos('chest')+R@v(d,0,.117),.104)
    put(f.pos('neck'),.067)
    for z in (0,.079,.127):put(f.pos('head')+f.rot('head')@v(0,.012,z),.094)
    for x in [-.045,.045]:
        for d in [0,.09,.17]:put(f.pos('spine')+f.rot('spine')@v(x,0,d),.103)
    for x in [-.055,.055]:
        put(f.pos('hips')+f.rot('hips')@v(x,0,.015),.124)
    for k in 'RL':
        for j in np.linspace(0,1,7):
            put(mix(f.pos('leg'+k),f.pos('shin'+k),j),.1-j*.04)
            put(mix(f.pos('shin'+k),f.pos('foot'+k),j),.061)
    return np.array(m),np.array(rad)
def prep(n,k,t,f,G,B,L,aim,a,pole,offset,fix):
    # Candidate planes on the IK circle, relative to the artist's keyed pole
    theta=np.arange(72)[:,None]*np.pi/36
    line=unit(aim-a);u=unit(pole-line*(line@pole));z=np.cross(line,u)
    U=np.cos(theta)*u+np.sin(theta)*z
    N=np.cos(theta)*z-np.sin(theta)*u
    d=norm(aim-a);l=.315
    q=(l*l+d*d-offset@offset)/(2*d)
    E=a+line*q+U*sqrt(max(0,l*l-q*q))
    r1=(E-a)/l
    lower=(aim-E)/norm(offset)
    W=E+.267*(lower*fix[0,0]+np.cross(N,lower)*fix[1,0]+N*fix[2,0])
    basis=np.stack((r1,np.cross(N,r1),N),axis=2)
    rot=(f.rot('chest').T@basis).reshape(len(E),9)
    cost=(1-np.cos(theta[:,0]))*1.2
    cost+=np.maximum(0,(.055-E[:,2])/.008)**2
    # Keep humerus and lower arm off the ribs, face and thighs
    P=np.stack([mix(a,E,w) for w in [.32,.52,.75,1]]+[mix(E,W,w) for w in [.24,.49,.76,.94,1]],axis=1)
    radii=np.array([.058,.056,.05,.042,.047,.045,.036,.033,.032])
    m,r=obstacles(f)
    dist=np.sqrt(squares(P[:,:,None,:]-m))
    errors=np.maximum(0,radii[None,:,None]+r-dist)
    cost+=(errors.max((1,2))/(.014 if n=='great' else .024))**2*1.8
    # Capsule enclosing the shaft. Different sections for the quillons and blade.
    local=(P-G)@B;ax=local[:,:,1]
    def protect(q,dmin,dmax,rad,weight=1):
        err=np.maximum(0,radii+rad-np.sqrt(q+np.maximum(0,np.maximum(dmin-ax,ax-dmax))**2))
        return weight*(err.max(1)/.009)**2
    cross=local[:,:,0]**2+local[:,:,2]**2
    if n=='great':
        cost+=protect(cross,-.36,.045,.023,1.2)
        cost+=protect(local[:,:,0]**2+np.maximum(0,np.abs(local[:,:,2])-.121)**2,.049,.094,.02,2)
        cost+=protect(local[:,:,0]**2+np.maximum(0,np.abs(local[:,:,2])-.066)**2,.094,1.50,.012,2)
    else:
        cost+=protect(cross,-.25 if n=='maul' else -.6,1.07,.027)
    other=L if k=='R' else G
    cost+=(np.maximum(0,radii+.06-np.sqrt(squares(P-other))).max(1)/.013)**2
    if n=='great' and k=='L' and t<4:
        cost+=smooth(t/.8)*smooth((3.3-t)/1.05)*(np.maximum(0,E[:,1]-aim[1]+.145)/.019)**2
    if t==0 or t>=18.599:cost[1:]=1e8
    return rot,cost,U
def solve(seq,times):
    rot,cost,U=map(np.array,zip(*seq))
    back=[];path=cost[0]
    for r1,r2,c in zip(rot,rot[1:],cost[1:]):
        dif=np.maximum(0,3-r1@r2.T)
        penalty=7*dif+120*np.maximum(0,dif-.088)**2
        table=path[:,None]+penalty
        back.append(table.argmin(0));path=table.min(0)+c
    js=[path.argmin()]
    for u in reversed(back):js.append(u[js[-1]])
    guide=U[np.arange(len(times)),js[::-1]]
    # circular low pass on the chosen poles
    poles=[]
    for t,p in zip(times,guide):
        w=np.exp(-.5*((times-t)/.275)**2)
        poles.append(unit(mix(p,w@guide/w.sum(),smooth(min(t,18.6-t)/.8))))
    return np.array(poles)
