# smooth the saddles between forms and ease ring spacing
edges=np.array(list(ed))
src,dst=np.concatenate([edges,edges[:,::-1]]).T
def avg(X):
 Y=np.zeros_like(X);np.add.at(Y,src,X[dst])
 return Y/np.bincount(src)[:,None]
def relax(P,t,n=1):
 for j in range(n):P+=t[:,None]*(avg(P)-P)
def mark(tt):
 return np.array([any(t.startswith(k) for k in tt.split()) for t in tags])
mouth=mark('lip mouth tongue')
X,Y,Z=xyz.T*1000
flex=mark('torso paw foot saddle tail skull ear pom thumb')
f=np.select([mark('ear'),mark('paw')&(Z>380),mark('foot')&(Z>85),mark('torso')&(Z<290),mark('skull')&((Z>1100)|((Z>950)&(np.abs(X)>190))),mark('thumb'),mark('pom')],[.41,.54,.43,.5,.34,.26,.23],.16)
f[~flex]=0
relax(xyz,f,3)
relax(wt,.36*mark('paw foot torso saddle'),3)
def limit():
 J=np.argsort(-wt,axis=1)
 np.put_along_axis(wt,J[:,4:],0,axis=1)
 wt[:]/=wt.sum(1,keepdims=True)
limit()
stage('fit')
stage('legs')
stage('clearance')
stage('solve')
stage('last')
