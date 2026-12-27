from draw import *
from form import *
def hidden(m):
    p=np.array(m.p)
    f=np.array(m.f)
    seen=np.zeros(len(f))
    for i in range(76):
        M=view(137.5*i,np.degrees(np.arcsin((i+.5)*2/76-1)))
        q=p@M*290;q-=q.min(0)
        W,H,_=(np.ceil(q.max(0))+1).astype(int)
        v,t,b,z=raster(q,f,W,H)
        seen+=np.bincount(t,minlength=len(f))
    ids=np.where(seen==0)[0]
    print('Fully enclosed candidates',len(ids),Counter(m.tags[j] for j in ids))
    print(ids.tolist())
    np.save('tmp/occ.npy',ids)
if __name__=='__main__':hidden(build())
