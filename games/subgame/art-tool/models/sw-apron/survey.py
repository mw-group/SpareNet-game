from engine import *
p,f=flask()
print('flask bounds',p.min(0),p.max(0))
for z in range(850,1060,20):
 q=p[abs(p[:,2]-z)<10]
 if len(q):print(z,q.min(0).round(),q.max(0).round())
for m in [old[1],old[2]]:
 P=m['p'];s=-1
 d=(P-home['armR'])@[-.76604,0,-.64279]
 u=(P-home['armR'])@[-.64279,0,.76604]
 for j in np.where((P[:,0]<-250)&(np.arange(len(P))< (494 if m is old[1] else 272)))[0]:
    if m is old[1] and j<352:continue
    if m is old[2] and 27<=j<=155:continue
    print(j,round(d[j]),round(u[j]),round(P[j,1]), *(m['uv'][j].round().astype(int)))
names,t,D=motions()
print(len(t))
A=np.linalg.inv(D[:,1,None])@D
ang=np.degrees(np.arctan2(A[:,:,2,1],A[:,:,2,2]))
for i in range(len(t)):
 if names[i] in ('run','roll','heavy','sit-down','climb','die','ready','jog','guard','great-heavy','down','maul-heavy'):
    print(names[i],round(t[i],1),*[round(ang[i,allbones.index(k)]) for k in ['legL','legR','shinL','shinR','skirtF','skirtB','cape1','cape2']])
for k in ['skirtF','skirtB']:
 M=np.linalg.inv(D[:,allbones.index(k),None])@D
 m=old[3];P=transform(M,m['p'],weights(m))
 for z in (300,420,525,630,775,830,890,930,980):
    y=np.where(abs(P[:,:,2]-z)<55,P[:,:,1]*(1 if k=='skirtB' else -1),-999).max(1)
    print(k,z,np.percentile(y,[50,75,95,99,100]).round(),[(names[i],round(t[i]),round(y[i])) for i in np.argsort(-y)[:5]])
