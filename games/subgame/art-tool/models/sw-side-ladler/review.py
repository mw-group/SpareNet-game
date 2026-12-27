"""Registered proof views. The third camera is looking past the hero's head."""
from steps import *
from verify import Read
from proof import camera,Image,draw,ImageDraw

def project(p,view):
    if view!='hero':
        return p@camera(0 if view=='front' else 90,6 if view=='front' else 5)
    eye=v(-.48,4.65,3.45)
    axis=unit(eye-v(0,0,.91))
    right=unit(np.cross(axis,Z))
    up=unit(np.cross(right,axis))
    q=(p-eye)@np.array([right,-up,axis]).T
    return np.column_stack([-q[:,:2]*5/q[:,2,None],q[:,2]])
def reviews(folder, baked=False):
    g=Read('out/sw-side-ladler.glb' if baked else 'refs/sw-ladler.glb')
    P=[];T=[];uv=[];J=[];W=[]
    for p,t,j,w,u in g.meshes:
        T.extend(t[:,::-1]+len(P));P.extend(p[:,[0,2,1]]);uv.extend(u[t[:,::-1]]*1024);J.extend(j);W.extend(w)
    P=np.array(P);T=np.array(T);uv=np.array(uv);J=np.array(J);W=np.array(W)
    master=np.column_stack([P,np.ones(len(P))])
    skin=np.eye(len(g.names))[J]
    blend=np.einsum('ijk,ij->ik',skin,W)[:,[g.names.index(n) for n in bones]]
    def deform(f):
        return np.einsum('nij,nj->ni',(blend@f.palette().reshape(len(bones),12)).reshape(-1,3,4),master)
    cache={}
    for n,N in lengths.items():
        c=Walk(n)
        cache[n]=[]
        for t in np.arange(12)*N/12:
            if baked:
                m=g.pose(n,t);q=np.vstack([g.deform(m,i) for i in range(2)])
            else:q=deform(c.pose(t))
            cache[n].append(q)
    for view,dx,dy in [('front',182,235),('side',260,195),('hero',185,254)]:
        plate=Image.new('L',(dx*12,dy*4),178)
        for i,(name,poses) in enumerate(cache.items()):
            qs=[project(q,view) for q in poses]
            M=np.vstack(qs)
            low,hi=M[:,:2].min(0),M[:,:2].max(0);c=(hi+low)/2
            scale=.946*min(v(dx,dy)/(hi-low))
            for j,q in enumerate(qs):
                obj=draw(q[:,[0,2,1]]*[1,1,-1],T,uv,g.tex,0,0,(dx,dy),[180,169][i%2],1,scale,centre=c)
                plate.paste(obj,(j*dx,i*dy))
        plate.save(f'tmp/{folder}-{view}.png')
        print(view,flush=True)
if __name__=='__main__':reviews(sys.argv[1],len(sys.argv)>2)
