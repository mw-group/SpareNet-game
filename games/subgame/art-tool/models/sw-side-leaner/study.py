from glb import *
from steps import *
m=File(target)
b=File(ref);b.pose('idle',0)
for name,tr in m.A.items():
    print(name)
    for n in 'legL shinL footL legR shinR footR armL armR foreL foreR spine head'.split():
        Q=tr[m.idx[n],'rotation']
        angles=2*np.degrees(np.arccos(np.clip(np.sum(Q[1:]*Q[:-1],axis=1),-1,1)))
        print(n,round(angles.max(),2),np.argmax(angles),''.join('  ..--=+0o*#X'[min(12,round(a))] for a in angles))
    print('delta to idle')
    m.pose(name)
    print(' '.join(n+':'+str(round(1000*np.linalg.norm(m.bone(n)-b.bone(n)))) for n in m.names))
    for i in range(N):
        p=m.pose(name,i)
        def angle(k):
            x,y,z=[m.bone(n+k) for n in ('leg','shin','foot')]
            return np.degrees(np.arccos(unit(y-x)@unit(z-y)))
        print('%2d  %2d %2d   %3d  %3d   %3d  %3d   %3d  %3d   %3d  %3d'%(i,angle('L'),angle('R'),m.bone('footL')[0]*1000,m.bone('footR')[0]*1000,*[1000*p[m.sole(k),2].min() for k in 'LR'],m.bone('hips')[0]*1000,m.bone('head')[0]*1000,1000*m.bone('hips')[1],1000*m.bone('head')[1]))
