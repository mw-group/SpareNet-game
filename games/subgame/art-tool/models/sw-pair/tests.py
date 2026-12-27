from check import *
def report(p,n,poses,inc=1):
    print(p.name,n,'reach err (mm)', {k:round(float(max(f.errors.get(k,0) for f in poses))*1000,2) for k in poses[0].errors})
    for k in sides:
        ng='grip'+k
        if n.startswith('hang') or n=='looks':print(k,'grip drift',round(1000*max(float(norm(f.pos(ng)[:2])) for f in poses),2))
    M=np.array([[f.rot(n) for n in bones] for f in poses])
    angles=np.degrees(np.arccos(np.clip((np.sum(M[:-1]*M[1:],axis=(2,3))-1)*.5,-1,1)))
    i,j=np.unravel_index(np.argmax(angles),angles.shape)
    print(' max delta',int(i)*inc,list(bones)[j],round(float(angles[i,j]/inc),1))
if __name__=='__main__':
 for p in [Figure(True),Figure(False)]:
    for n in lengths:
        if n=='held':continue
        poses=[pose(p,n,t) for t in range(0,lengths[n]+1,3)]
        report(p,n,poses,3)
