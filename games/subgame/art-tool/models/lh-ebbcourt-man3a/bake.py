import bpy,numpy as np,os
from math import pi
import form
def unit(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def surfaces(mesh,used):
    T=np.array([t.vertices[:] for t in mesh.polygons],int)
    P=np.array([v.co for v in mesh.vertices],'f')*1000
    E=P[T]
    area=np.linalg.norm(np.cross(E[:,1]-E[:,0],E[:,2]-E[:,0]),axis=1)*.5
    weight=np.bincount(T.ravel(),weights=np.repeat(area/3,3)).astype('f')
    N=unit(np.array([v.normal for v in mesh.vertices],'f'))
    adj=tuple(np.array(list(zip(*[e.vertices[:] for e in mesh.edges]))))
    def smooth(A):
        t=np.zeros_like(A)
        for e in [adj,adj[::-1]]:np.add.at(t,e[0],A[e[1]])
        shape=(-1,)+(1,)*(A.ndim-1)
        return t/np.bincount(np.hstack(adj)).reshape(shape)
    blend=np.where((P[:,2]>1400)&(P[:,2]<1595),.5,.26)[:,None]
    N=unit(N*(1-blend)+smooth(N)*blend)
    # bent light, diffuse occlusion estimated from the character's own surface
    occ=np.zeros(len(P))
    for i in range(0,len(P),100):
        D=P[None,:,:]-P[i:i+100,None,:]
        dist=np.sum(D*D,-1)+16
        ob=np.maximum(0,-np.sum(D*N[None],-1))
        nd=np.maximum(0,np.sum(D*N[i:i+100,None,:],-1)+.8)
        occ[i:i+100]=(ob*nd*weight/(np.pi*dist*(dist+.45*weight))*np.exp(-dist/27000)).sum(-1)
    occ=np.arctan(occ*1.75)*.64
    occ=occ*.7+smooth(occ)*.3
    attrib=np.column_stack((P,N,occ,np.array(form.D)[used]))[T]
    for i,tag in enumerate(form.tags):
        if tag.startswith('curl'):
            idx=int(tag[4:])
            attrib[i,:,7:]=[form.lockD[idx,used[j]] for j in T[i]]
    return attrib.astype('f')
def sample(U,res):
    from collections import defaultdict
    raster=defaultdict(list)
    dupes=0
    m=np.zeros((res,res),bool)
    for j,(a,b,c) in enumerate(U.reshape(-1,3,2)*res-.5):
        lo=np.ceil(np.minimum(np.minimum(a,b),c)).astype(int).clip(0,res-1)
        hi=np.floor(np.maximum(np.maximum(a,b),c)).astype(int).clip(0,res-1)
        y,x=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
        d=b-a;e=c-a
        det=d[0]*e[1]-d[1]*e[0]
        v=((x-a[0])*e[1]-(y-a[1])*e[0])/det
        w=((y-a[1])*d[0]-(x-a[0])*d[1])/det
        ok=(v>=0)&(w>=0)&(v+w<1)
        if not np.any(ok):continue
        r=(y[ok],x[ok])
        dupes+=m[r].sum()
        m[r]=True
        raster[form.tags[j]].append((j,r,np.stack([1-v[ok]-w[ok],v[ok],w[ok]],1).astype('f')))
    print('samples:',res,'occupied',m.mean(),'overlap',dupes)
    assert dupes==0
    return raster,m
def bake(mesh,used,UV,ss):
    import paint
    res=1024*ss
    A=surfaces(mesh,used)
    R,M=sample(UV,res)
    tex=np.zeros((res,res,3),'f')
    for tag,stamps in R.items():
        r=np.concatenate([s[1] for s in stamps],1)
        points=np.concatenate([w@A[i] for i,_,w in stamps],0)
        for k in range(0,len(points),75000):
            c=paint.colour(tag,points[k:k+75000])
            tex[tuple(r[:,k:k+75000])]=c
    for _ in range(ss*7):
        for a,b in [(1,0),(0,1),(-1,0),(0,-1)]:
            t=np.roll(M,(a,b),(0,1))&~M
            i,j=np.where(t)
            tex[i,j]=tex[i-a,j-b] if (a+b)>0 else tex[(i-a)%res,(j-b)%res]
            M[t]=True
    C=tex.reshape(1024,ss,1024,ss,3).mean((1,3)).clip(0,255)/255
    rgba=np.ones((1024,1024,4),'f');rgba[:,:,:3]=C
    img=bpy.data.images.new('Ebb',1024,1024,alpha=False,float_buffer=False)
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.filepath_raw=os.path.abspath('tmp/wax.jpg')
    img.file_format='JPEG'
    img.save(quality=98)
    return bpy.data.images.load(img.filepath_raw)
