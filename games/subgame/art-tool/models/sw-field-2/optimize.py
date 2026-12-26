from inspect_set import *
# Compare projected coverage at equal world scale, including both diagonals.
def optimize(name,formula,init,sigma,lower,upper):
    a=read(name)[0];p=read(name+'-far')[0]
    B=np.unique(p.reshape(-1,3),axis=0)
    ids=np.linalg.norm(p[:,:,None]-B,axis=-1).argmin(2)
    def draw(x):
        img=Image.new('1',(166,166))
        pen=ImageDraw.Draw(img)
        for t in x.reshape(-1,6).tolist():pen.polygon(t,1)
        return np.array(img)
    mats=[];masks=[];shifts=[]
    for az,el in [(0,0),(90,0),(45,0),(-45,0),(0,90),(28,15),(-28,15),(62,32),(-62,32),(135,0)]:
        m=matrix(az,el)[:,:2]
        q=a@m
        m=m*154/np.maximum(.01,np.ptp(q,axis=(0,1)))
        shift=83-(np.amax(a@m,axis=(0,1))+np.amin(a@m,axis=(0,1)))/2
        mats.append(m);shifts.append(shift)
        masks.append(draw(a@m+shift))
    def score(t,full=False):
        q=formula(B.copy(),t)
        if q is None:return 1.
        X=q@np.array(mats)+np.array(shifts)[:,None]
        sims=[]
        for A,x in zip(masks,X):
            c=draw(x[ids])
            sims.append(np.sum(A&c)/np.sum(A|c))
        if full:print(name,np.round(sims,2),t)
        return np.mean(np.square(1.-np.array(sims)))
    rng=np.random.default_rng(73)
    t=np.array(init);s=score(t,True)
    for k in range(720):
        x=np.clip(t+rng.normal(size=len(t))*sigma*(1.-.93*k/720)*(rng.random(len(t))<.52),lower,upper)
        f=score(x)
        if f<s:t=x;s=f
    score(t,True)
def line_t(q,t):
    x,y,w,h=t
    g=q[:,0]>.3;g&=q[:,0]<1.
    q[g,0]=x;q[g,1]=[y-w,y,y+w];q[g,2]=[0,h,0]
    return q
def mirror_t(q,t):
    low,bot,high,top,d,e,u,i,j,k=t
    outside=abs(q[:,1])>.01
    a=q[:,2]<.7
    xx=np.where(a,np.where(outside,.35,i),np.where(outside,u,j))
    q[:,0]=np.sign(q[:,0])*xx
    q[:,1]=np.where(outside,np.sign(q[:,1])*np.where(a,d,e),0)
    q[:,2]=np.where(a,np.where(outside,low,bot),np.where(outside,high,top))
    return q
def marks_t(q,t):
    a,b,c,d,e,h=t
    s=np.sign(q[:,0]);f=q[:,2]<.1
    q[f,1]=np.where(abs(q[f,0])>.9,a,b)
    m=(~f)&(q[:,1]>0)
    q[m,0]=s[m]*c;q[m,2]=d
    q[f,0]=s[f]*np.where(abs(q[f,0])>.9,e,h)
    return q
def tab(q,t):
    x,y,w,d,h=t
    f=q[:,2]<.1
    q[f,0]=np.sign(q[f,0])*x;q[f,1]=np.sign(q[f,1])*y
    f=abs(q[:,2]-.616)<.001
    for i in range(2):q[f,i]=np.sign(q[f,i])*np.where(abs(q[f,i])<(1.49+i*.3),[w,d][i],abs(q[f,i]))
    q[f,2]=h
    return q
optimize('line',line_t,[.368,-.093,.096,.167],[.055,.026,.02,.035],[.19,-.13,.062,.124],[.5,-.039,.126,.208])
optimize('mirror',mirror_t,[.107,.265,1.661,1.563,.074,.055,.35,.243,.243,0],[.02,.02,.02,.02,.015,.012,.01,.012,.012,0],[.06,.21,1.63,1.52,.056,.039,.33,.22,.22,0],[.15,.30,1.75,1.65,.19,.084,.35,.265,.27,0])
optimize('marks',marks_t,[.077,-.09,1,2.65,1,.78],[.05,.05,.05,.05,.025,.025],[-.12,-.12,.78,2.43,.93,.71],[.12,.12,1,2.65,1,.81])
optimize('table',tab,[1.374,1.705,1.207,1.49,.616],[.04,.05,.06,.06,.02],[1.23,1.49,.98,1.2,.545],[1.47,1.79,1.31,1.62,.655])
