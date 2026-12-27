from check import *
def intersections(c):
    # Moller-Trumbore, proper crossings of triangle interiors
    a,b,d=np.moveaxis(c,1,0)
    e,f=b-a,d-a
    tests=[]
    for r in range(3):
        x=c[:,r]
        h=c[:,(r+1)%3]-x
        p=np.cross(h[:,None],f)
        det=(e*p).sum(-1)
        inv=np.divide(1,det,out=np.zeros_like(det),where=abs(det)>1.e-10)
        s=x[:,None]-a
        u=(p*s).sum(-1)*inv
        q=np.cross(s,e)
        v=(h[:,None]*q).sum(-1)*inv
        t=(f*q).sum(-1)*inv
        ep=.00001
        tests.extend(np.stack(np.where((t>ep)&(t<1-ep)&(u>ep)&(v>ep)&(u+v<1-ep)),axis=-1).tolist())
    return tests
if __name__=='__main__':
    for path in sorted(Path('out').glob('*.glb')):
        c,u=load(path)
        hits=intersections(c)
        if hits:
            print(path,len(hits),hits[:8])
            for i,j in hits[:2]:print(c[i].round(3),c[j].round(3))

