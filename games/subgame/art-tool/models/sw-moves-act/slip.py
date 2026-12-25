from act import *
def contacts(n,ts,fs,b,eps=.015):
    result=[]
    for k,s in sides.items():
        verts=np.where((b['P'][:,2]<.031)&(b['P'][:,0]*s>0))[0]
        p=np.array([points(b,f)[verts]+travel(n,t)*Y for t,f in zip(ts,fs)])
        for i in range(len(ts)-1):
            mask=(p[i,:,2]<eps)&(p[i+1,:,2]<eps)
            if mask.any():
                err=np.linalg.norm(p[i+1,mask,:2]-p[i,mask,:2],axis=-1)
                result.append((1000*max(err),ts[i],ts[i+1],k))
    return sorted(result,reverse=True)
if __name__=='__main__':
    from drape import *
    np.set_printoptions(legacy='1.25')
    add_cloth()
    for n in duration:
        ts,fs=sample(n);steps0=[i for i,t in enumerate(ts) if round(t)==t or i==len(ts)-1]
        print(n)
        for ks in [steps0,range(len(ts))]:
            m=contacts(n,ts[list(ks)],[fs[i] for i in ks],mesh)
            print([tuple([round(a,1),b,c,k]) for a,b,c,k in m if a>12][:10])
