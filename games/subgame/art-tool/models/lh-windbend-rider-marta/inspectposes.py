from pose import *
import form as fm
fm.rider()
def skin(name,fr):
 mat=pose(name,fr)
 return np.array([sum(w*(mat[b]@np.r_[p,1000])[:3] for b,w in ws.items()) for p,ws in zip(fm.verts,fm.weights)])
if __name__=='__main__':
 for name,fr in [('stunt',12),('fall',35),('lean',31)]:
    m=pose(name,fr)
    print(name,fr)
    print('angles')
    for a,b in [('hips','thighR'),('thighR','shinR'),('armR','foreR'),('spine','head')]:
        print(a,b, np.degrees(np.arccos(np.clip((np.trace((m[a].T@m[b])[:3,:3])-1)/2,-1,1))))
    p=skin(name,fr)
    if name=='stunt':
        for j in range(13):
            i=322+8*j
            print(j,p[i:i+8].round().astype(int).T)
    if name=='lean':
        for j in range(7,13):
            i=12*j
            print(j,p[i:i+12].round().astype(int).T)
