from overlap import *
def test():
 for name,(ts,fs) in read().items():
    count={}
    for t,f in zip(ts,fs):
        P=m.pose(f)
        for b,k in ((1,'R'),(2,'L')):
            mask=limbs&(~((np.abs(mid[:,0])>.569)&(mid[:,0]*sides[k]>0)))
            i,j=intersect(P[tri[mask]],ms[b].pose(f)[ms[b].tri])
            for kk in np.unique(tags[mask][i]):
                count.setdefault(ms[b].name+'/'+kk,[]).append(t)
        a,b=ms[1:3]
        i,j=intersect(a.pose(f)[a.tri],b.pose(f)[b.tri])
        if len(i):count.setdefault('contact',[]).append(t)
    print(name,{k:[(float(z[0]),float(z[-1])) for z in np.split(a,np.where(np.diff(a)>.51)[0]+1)] for k,a in count.items()})
if __name__=='__main__':test()
