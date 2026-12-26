import form,numpy as np
def sculpt(m,F,ix):
    p=np.array(m.v)[ix]
    P=(p*[1,1,-1]+[0,0,922])*(1.80/(922-p[:,2].min()))
    N=np.zeros_like(P)
    a,b,c=P[F].transpose(1,0,2)
    n=np.cross(b-a,c-a);n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-12)
    for i in range(3):
        v=P[F[:,i]];w=P[F[:,i-1]]-v;u=P[F[:,i-2]]-v
        angle=np.arctan2(np.linalg.norm(np.cross(w,u),axis=-1),(w*u).sum(1))
        np.add.at(N,F[:,i],n*angle[:,None])
    return P,N/np.linalg.norm(N,axis=-1)[:,None]
def recover():
    d=dict(np.load('tmp/unwrap.npz'))
    m=form.build()
    d['P'],d['N']=sculpt(m,d['F'],d['ix'])
    np.savez('tmp/body.npz',**d)
if __name__=='__main__':recover()

def publish_cache():
    from PIL import Image
    import paint,deliver
    from pathlib import Path
    recover()
    m=form.build()
    d=dict(np.load('tmp/body.npz'))
    rgb=paint.bake(m,**d)
    im=Image.fromarray(rgb[::-1].round().astype('uint8'))
    im.save('tmp/ash.jpg',quality=98,subsampling=0)
    deliver.save(m,d,Path('tmp/ash.jpg').read_bytes())
