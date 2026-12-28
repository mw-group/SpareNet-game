import numpy as np
from math import pi,sin,cos,sqrt
from collections import defaultdict

def pack(rect,pad=10):
    # Maximal free rectangles, test several orderings to leave a full gutter at all mips of interest
    def fit(scale,sort,rule):
        free=[(0,0,1024,1024)]
        boxes={}
        def keep(a,b,c,d):
            if c-a>20 and d-b>20:spaces.append((a,b,c,d))
        for name in sorted(rect,key=lambda n:sort(*rect[n]),reverse=True):
            w,h=[round(d*scale)+pad for d in rect[name]]
            choices=[]
            for x,y,r,t in free:
                for ww,hh,rot in [(w,h,False),(h,w,True)]:
                    a=r-x-ww;b=t-y-hh
                    if a>=0 and b>=0:
                        choices.append((rule(a,b,x,y,ww,hh),x,y,ww,hh,rot))
            if not choices:return None
            _,x,y,w,h,rot=min(choices)
            boxes[name]=x+pad//2,y+pad//2,w-pad,h-pad,rot
            spaces=[]
            for a,b,c,d in free:
                if a>=x+w or b>=y+h or c<=x or d<=y:spaces.append((a,b,c,d))
                else:
                    keep(a,b,x,d);keep(a,b,c,y);keep(x+w,b,c,d);keep(a,y+h,c,d)
            free=[]
            for v in sorted(set(spaces)):
                a,b,c,d=v
                if not any(q<=b and r>=c and t>=d and (p,q,r,t)!=v and p<=a for p,q,r,t in spaces):free.append(v)
        return boxes
    for scale in np.arange(.966,.70,-.006):
        for rule in [lambda a,b,x,y,w,h:(min(a,b),max(a,b)),lambda a,b,x,y,w,h:(a*b+w*b+h*a,min(a,b)),lambda a,b,x,y,w,h:(y+h,x)]:
            for rank in [lambda w,h:w*h,lambda w,h:max(w,h),lambda w,h:w+h,lambda w,h:w*h**.65]:
                boxes=fit(scale,rank,rule)
                if boxes:
                    print('atlas',round(scale,3),round(sum(w*h for x,y,w,h,r in boxes.values())/1024**2,3))
                    return boxes
    raise ValueError('no fit')
def layout(data,info,charts,lut):
    uv=data.uv_layers.new(name='Galley')
    boxes=pack(charts)
    qs=[]
    for poly,(idx,uvs,label,kind) in zip(data.polygons,info):
        x,y,w,h,rot=boxes[label]
        pairs={lut[k]:v for k,v in zip(idx,uvs)}
        for i in poly.loop_indices:
            u,v=pairs[data.loops[i].vertex_index]
            qs.append((u,v))
            if rot:u,v=v,1-u
            uv.data[i].uv=((x+u*w)/1024,(y+v*h)/1024)
    return np.array(qs)
def ambient(data):
    import bmesh
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bm=bmesh.new()
    bm.from_mesh(data)
    tree=BVHTree.FromBMesh(bm)
    rays=[]
    for i in range(192):
        z=(i+.5)/96-1;r=sqrt(1-z*z)
        t=2.39996323*i
        rays.append(Vector((cos(t)*r,sin(t)*r,z)))
    ao=[]
    for v in data.vertices:
        n=v.normal
        pos=v.co+.002*n
        total=a=0
        for ray in rays:
            u=ray.dot(n)
            if u<=.05:continue
            u=(u+.2)*(.85+.28*ray.z)
            total+=u
            d=tree.ray_cast(pos,ray,.23)[-1]
            if d!=None:a+=u/(1+(d/.095)**1.5)
        ao.append(a/total)
    bm.free()
    return np.array(ao)
def tosrgb(c):
    return 255*np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,0)**(1/2.4)-.055)
def linear(c):
    f=np.minimum(1,np.maximum(0,c/255))
    return np.where(f<=.04045,f/12.92,((f+.055)/1.055)**2.4)
def bake(data,info,sc,lut,qs,ss):
    import bpy
    import paint
    im=bpy.data.images.load('' + __import__('os').path.abspath('concept.png'),check_existing=False)
    ref=np.empty(im.size[1]*im.size[0]*4,np.float32)
    im.pixels.foreach_get(ref)
    paint.art=255*ref.reshape(im.size[1],im.size[0],4)[::-1,:,:3].copy()
    bpy.data.images.remove(im)
    A=ambient(data)
    verts=np.array(sc.V)[list(lut)]
    norm=np.array([v.normal[:] for v in data.vertices])
    # Bake onto Blender's actual triangles, using the same positions as for skinning.
    uv=np.array([t.uv[:] for t in data.uv_layers.active.data])*1024*ss
    ix=np.array([l.vertex_index for l in data.loops])
    attrs=np.column_stack([verts[ix],norm[ix],A[ix],qs])
    sz=1024*ss
    atlas=np.zeros((sz*sz,4),'f')
    groups=defaultdict(list)
    for f in data.loop_triangles:
        groups[info[f.polygon_index][3]].append(f.loops[:])
    for kind,fs in groups.items():
        indices=[];samples=[]
        for tri in fs:
            pts=uv[list(tri)]
            (u,v),(q,r),(g,h)=pts
            i,j=np.maximum(np.floor(np.min(pts,0)),0).astype(int)
            a,b=np.minimum(np.ceil(np.max(pts,0)),sz).astype(int)
            y,x=np.mgrid[j:b,i:a]
            l=x+.5-u;m=y+.5-v
            det=((q-u)*(h-v)-(r-v)*(g-u))
            assert abs(det)>.0001
            w2=(l*(h-v)-m*(g-u))/det
            w3=(m*(q-u)-l*(r-v))/det
            w1=1-w2-w3
            keep=(w1>=-1e-7)&(w2>=-1e-7)&(w3>=-1e-7)
            indices.append((y[keep]*sz+x[keep]))
            samples.append(np.column_stack((w1[keep],w2[keep],w3[keep]))@attrs[list(tri)])
        indices=np.concatenate(indices)
        samples=np.concatenate(samples).astype('f')
        for i in range(0,len(indices),150000):
            j=indices[i:i+150000]
            atlas[j,:3]=np.clip(paint.render(kind,*samples[i:i+150000].T),0,255)
            atlas[j,3]=1
    print('covered',round(atlas[:,3].mean(),3))
    atlas=atlas.reshape(1024,ss,1024,ss,4).mean((1,3))
    occ=atlas[:,:,3]>0
    atlas[occ,:3]/=atlas[occ,3:4]
    atlas=atlas[:,:,:3].copy()
    for step in range(10):
        # Extrude colours across unused texels without carrying the opposite edge across the image
        l=occ.copy()
        for ax,d in [(0,1),(1,-1),(0,-1),(1,1)]:
            j,k=np.nonzero(np.roll(occ,d,axis=ax)&~l)
            atlas[j,k]=atlas[(j-d*(ax==0))%1024,(k-d*(ax==1))%1024]
            l[j,k]=True
        occ=l
    return atlas
