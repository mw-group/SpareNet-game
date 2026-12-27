"""Choose UVs on the existing lead paintings. No image writes or color attributes.
Look for a broad wash which continues the values of the adjacent faces. Each
candidate is an isometric unfolding of one triangle, translated or mirrored."""
import numpy as np
def match(s,img):
    if not getattr(s,'wash',None):return
    rgba=np.empty(1024*1024*4,dtype='f')
    img.pixels.foreach_get(rgba)
    rgb=rgba.reshape(1024,1024,4)[::-1,:,:3]
    luminance=255*(rgb@np.array([.3,.58,.12]))

    # Sample a small footprint to approximate the reduced map used in-game.
    L=sum(np.roll(luminance,(i,j),(0,1)) for i in range(-1,2) for j in range(-1,2))/9
    R=np.array([(20,858,384,929),(20,940,382,1005),(420,925,737,1000),
                (775,651,1012,702),(777,722,1012,784),(777,806,1012,851),
                (779,946,1008,990),(81,307,178,383),(80,315,187,384)])
    rng=np.random.default_rng(531)
    n=21000
    variants={}
    edges={}
    from collections import defaultdict
    neighbors=defaultdict(list)
    bary=np.array([(a,b,4-a-b) for a in range(5) for b in range(5-a)],float)/4
    # Compare candidate patches along their shared edges to suppress changes
    # of tone across the dog's back. Sample the same texel span at both sides.
    line=np.linspace(.05,.95,8)
    def edge_samples(uv):
        x,y=(uv[:,:1,:]*(1-line)[None,:,None]+uv[:,1:,:]*line[None,:,None]).transpose(2,0,1)
        return (L[y.astype(int),x.astype(int)]*.68+luminance[y.astype(int),x.astype(int)]*.32)
    for key,values in s.wash.items():
        idx=[i for i,t in s.faces[key]]
        tone=np.array([values[i] for i in idx])
        a=np.asarray([s.v[i] for i in idx])
        p=a-a.mean(0)
        axis=np.cross(a[1]-a[0],a[2]-a[0])
        axis=axis/np.linalg.norm(axis)
        u=np.cross(axis,[0,0,1])
        if np.linalg.norm(u)<.05:u=np.cross(axis,[0,1,0])
        u/=np.linalg.norm(u)
        v=np.cross(u,axis)
        uv=p@np.array([u,-v]).T
        st=uv[:,0];f=uv[:,1]
        # Keep most strokes level while allowing a turned patch on steeper slopes.
        theta=rng.integers(0,4,n)*np.pi*.5
        theta[:n//3]=0
        size=rng.uniform(119,198,n)
        c=np.cos(theta)*size;d=np.sin(theta)*size
        x=(c[:,None]*st-d[:,None]*f)*rng.choice([-1.,1.],(n,1))
        y=d[:,None]*st+c[:,None]*f
        x0,y0,x1,y1=R[rng.integers(len(R),size=n)].T
        w=x1-x0-np.ptp(x,1);h=y1-y0-np.ptp(y,1)
        x+=(x0-x.min(1)+w*rng.random(n))[:,None]
        y+=(y0-y.min(1)+h*rng.random(n))[:,None]
        xx=x@bary.T;yy=y@bary.T
        cost=np.mean((L[yy.astype(int).clip(0,1023),xx.astype(int).clip(0,1023)]-(bary@tone)[None,:])**2,1)
        cost+=(size-175)**2*.0025
        cost+=(theta!=0)*15
        cost[(w<=0)|(h<=0)]=1e9
        choice=np.argpartition(cost,96)[:96]
        best=np.argmin(cost[choice])
        assert cost[choice[best]]<1e9
        maps=np.stack([x[choice].clip(0,1023),y[choice].clip(0,1023)],axis=2)
        variants[key]=[best,idx,maps,cost[choice]]
        for j in range(3):
            a,b=sorted((j,j-1),key=lambda k:idx[k])
            link=idx[a],idx[b]
            edge=edge_samples(maps[:,[a,b]])
            if link in edges:
                other,old=edges[link]
                neighbors[other].append((key,old,edge))
                neighbors[key].append((other,edge,old))
            else:edges[link]=key,edge
    for turn in range(7):
        for key in rng.permutation(list(variants)):
            i,idx,maps,total=variants[key]
            penalty=total*.32
            for other,a,b in neighbors[key]:
                penalty+=np.mean((a-b[variants[other][0]])**2,axis=1)
            variants[key][0]=np.argmin(penalty)
    for key,(i,idx,maps,_) in variants.items():
        s.faces[key]=list(zip(idx,maps[i]))
