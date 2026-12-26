"""Re-sample only the distance costume. Keep the accepted low-res head,
hands, skin and foot geometry. Indices below run around the original UV loops.
"""
from skin import *
def tailoring(near,far,jpeg):
    assert near.names==far.names
    uv=far.uv*1024;src=near.uv*1024
    old=far.parts[0][2];F=old.copy()
    t=uv[old];u=t[:,:,0];h=t[:,:,1]
    silk=((h>=965)&(u>680)).all(1)
    hem=((h>954)&(u<670)).all(1)
    cuffs=((h>=626)&(h<=678)&(u>330)&(u<510)).all(1)
    keep=~(silk|hem|cuffs)
    faces=list(F[keep])
    n0=far.g['accessors'][0]['count']
    n1=near.g['accessors'][0]['count']
    additions=[]
    def copy(id):
        additions.append(id)
        return n0+len(additions)-1
    def row(tex,height,low,high,cond=True):
        ids=np.flatnonzero((abs(tex[:,1]-height)<.15)&(tex[:,0]>=low-.02)&(tex[:,0]<=high+.02)&cond)
        return ids[tex[ids,0].argsort()]
    def band(a,b,flip=False):
        i=j=0
        while i<len(a)-1 or j<len(b)-1:
            if (i+.5)/(len(a)-1)<(j+.5)/(len(b)-1):
                f=[a[i],b[j],a[i+1]];i+=1
            else:
                f=[a[i],b[j],b[j+1]];j+=1
            faces.append(f[::-1] if flip else f)
    lampP=near.skin(pose('lamp'))
    lowP=near.skin(pose('stand'))
    def important(ids,num):
        # Insert points in order of greatest chord error in air OR standing.
        B=np.stack([lampP[ids],lowP[ids]])
        n=B.shape[1]
        chosen=[0,n-1]
        while len(chosen)<num:
            loss=np.zeros(n)
            for l,r in zip(chosen,chosen[1:]):
                path=B[:,l:r+1]
                f=np.linspace(0,1,len(path[0])).reshape(1,-1,*([1]*(path.ndim-2)))
                diff=path-mix(B[:,l:l+1],B[:,r:r+1],f)
                loss[l:r+1]=np.linalg.norm(diff,axis=-1).transpose(1,0,*range(2,diff.ndim-1)).reshape(r-l+1,-1).max(1)
            chosen.append(int(loss.argmax()));chosen.sort()
        return ids[chosen]
    # The long streamers need both edges sampled at matching locations.
    for side in 'AB':
        ids=np.array([row(src,y,687,1012,(np.arange(len(src))<n1)&(np.arange(len(src))<n1-62 if side=='A' else np.arange(len(src))>=n1-62)) for y in (966,1006)]).T
        assert ids.shape==(31,2)
        edges=np.array([[copy(i) for i in r] for r in important(ids,20)])
        band(*edges.T)
    last=row(uv,956.28,10,662)
    assert len(last)==17
    for y,size in [(990.47,21),(1014,38)]:
        ids=row(src,y,10,662,np.arange(len(src))<n1)
        new=[copy(i) for i in important(ids,size)]
        band(last,new);last=new
    # Place the additional weft through the hanging curl of each cuff.
    for k in 'LR':
        mask=np.zeros(len(uv),bool)
        a=old[cuffs]
        mask[a[(far.p[a,0].mean(1)>0)==(k=='L')].ravel()]=True
        last=row(uv,626,332,506,mask)
        edge=row(uv,677,332,506,mask)
        assert len(last)==len(edge)==7
        for y,size in [(651.06,9),(662.19,8),(671.28,5)]:
            inds=row(src,y,332,506,(np.arange(len(src))<n1)&((near.p[:,0]>0)==(k=='L')))
            # Bottom of the bell is at the wrap of the UVs.
            assert len(inds)==21,(k,y,inds)
            nxt=[copy(i) for i in inds[([0,1,2,4,7,10,13,16,19,20] if size==9 else [0,2,3,6,10,14,16,19,20] if size==8 else [0,3,7,13,17,20])]]
            band(last,nxt,k=='L');last=nxt
        band(last,edge,k=='L')
    # Compact, including unused old contour vertices and the old JPEG.
    inds,f=np.unique(np.array(faces),return_inverse=True)
    updated={}
    for i in range(5):
        a=np.vstack((far.acc(i),near.acc(i)[additions]))[inds]
        if i==0:far.g['accessors'][i].update(min=a.min(0).tolist(),max=a.max(0).tolist())
        far.g['accessors'][i].update(count=len(a))
        updated[i]=a.tobytes()
    updated[5]=f.astype('<u2').tobytes()
    updated[6]=jpeg
    far.g['accessors'][5].update(count=f.size)
    assert len(faces)-len(old)+len(far.f)==1200,(len(faces),len(old))
    contents=[updated[i] if i in updated else far.view(i).tobytes() for i in range(len(far.g['bufferViews']))]
    far.b=bytearray()
    for i,b in enumerate(contents):far.append(b,i)
