import numpy as np,math
from form import V,F,charts
def pack(scale,method=0):
    boxes=[(0,0,1024,1024)]
    out={}
    def score(n):
        w,h=charts[n];return [max(w,h),w*h,w+h,max(w,h)+min(w,h)*.5][method]
    for n in sorted(charts,key=score,reverse=True):
        w,h=[int(round(r*scale))+11 for r in charts[n]]
        options=[]
        for x,y,a,b in boxes:
            for a1,b1,r in [(w,h,False),(h,w,True)]:
                if a1<=a and b1<=b:options.append((min(a-a1,b-b1),max(a-a1,b-b1),x,y,a1,b1,r))
        if not options:return None
        _,_,x,y,w,h,r=min(options)
        out[n]=(x,y,w,h,r)
        new=[]
        for u,v,a,b in boxes:
            if x>=u+a or y>=v+b or x+w<=u or y+h<=v:new.append((u,v,a,b));continue
            for rect in [(u,v,x-u,b),(u,v,a,y-v),(x+w,v,u+a-x-w,b),(u,y+h,a,v+b-y-h)]:
                if min(rect[2:])>0:new.append(rect)
        boxes=[]
        for i,(u,v,a,b) in enumerate(new):
            if not any(U<=u and V<=v and U+A>=u+a and V+B>=v+b and (j<i or A>a or B>b) for j,(U,V,A,B) in enumerate(new)):boxes.append((u,v,a,b))
    return out
def findpack():
    for size in range(100,70,-1):
        for k in [0,3,1,2]:
            res=pack(size/100,k)
            if res:
                print('Atlas scale',size,'method',k);return res
def ambient(tris,normal):
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    bvh=BVHTree.FromPolygons(V,[t[2] for t in tris],all_triangles=True)
    count=256
    z=(np.arange(count)+.5)*2/count-1
    a=np.arange(count)*2.3999632
    r=np.sqrt(1-z*z)
    dirs=np.column_stack([r*np.cos(a),r*np.sin(a),z])
    vs=[Vector(x) for x in dirs]
    def calc(p,n):
        dot=dirs@n
        ao=0
        org=Vector(p+2*n)
        for k in np.flatnonzero(dot>0):
            q=bvh.ray_cast(org,vs[k],310)[3]
            if q is not None:ao+=dot[k]*(1-q/310)**1.8
        return min(1,ao*4/count)
    return np.array([calc(p,n) for p,n in zip(V,normal)])
def raster(tris,normals,S=2):
    import bpy
    from paint import paint
    rects=findpack()
    ao=ambient(tris,normals)
    atlas=np.zeros((1024,1024,3),np.float32)
    uvs=[None for t in tris]
    allp=np.column_stack((V,normals,ao))
    total=0
    for ch,(x0,y0,w,h,rot) in rects.items():
        g=np.zeros((S*h,S*w,7),np.float32)
        t=np.zeros(g.shape[:2],np.int32)-1
        uvfield=np.zeros((S*h,S*w,2),np.float32)
        tags=[]
        for i,(name,tag,ix,local) in enumerate(tris):
            if ch!=name:continue
            uv=(local[:,::-1] if rot else local)*[w-11,h-11]+5.5
            uvs[i]=(uv+[x0,y0])/1024.
            a,b,c=uv*S
            mi,mj=np.floor(np.min(uv*S,axis=0)).astype(int)
            ma,mb=np.ceil(np.max(uv*S,axis=0)).astype(int)
            yy,xx=np.mgrid[mj:mb,mi:ma]
            r,q=np.linalg.inv(np.array([b-a,c-a]).T)@np.array([xx.ravel()-a[0]+.5,yy.ravel()-a[1]+.5])
            good=(r>=-1e-6)&(q>=-1e-6)&(r+q<=1.000001)
            u,v=xx.ravel()[good],yy.ravel()[good]
            if tag not in tags:tags.append(tag)
            t[v,u]=tags.index(tag)
            bary=np.column_stack([1-r-q,r,q])[good]
            g[v,u]=bary@allp[ix]
            uvfield[v,u]=bary@local
        filled=t>=0
        total+=np.sum(filled)
        col=np.zeros((*t.shape,3),np.float32)
        for j,tag in enumerate(tags):
            mask=t==j
            if not mask.any():continue
            val=g[mask]
            n=val[:,3:6];n/=np.linalg.norm(n,axis=1)[:,None]+1e-8
            col[mask]=paint(ch,tag,*val[:,:3].T,*n.T,val[:,-1],*uvfield[mask].T)
        # Dilation is bounded by each chart's own packing rectangle.
        for i in range(S*7):
            if filled.all():break
            nxt=filled.copy()
            for a,b in [(0,1),(0,-1),(1,0),(-1,0),(1,1),(-1,-1),(1,-1),(-1,1)]:
                src=(slice(max(0,a),t.shape[0]+min(a,0)),slice(max(0,b),t.shape[1]+min(b,0)))
                dst=(slice(max(0,-a),t.shape[0]-max(a,0)),slice(max(0,-b),t.shape[1]-max(b,0)))
                ok=filled[src]&~nxt[dst]
                col[dst][ok]=col[src][ok]
                nxt[dst]|=ok
            filled=nxt
        atlas[y0:y0+h,x0:x0+w]=np.clip(col,0,255).reshape(h,S,w,S,3).mean((1,3))
    print('Chart coverage',total/(1024*S)**2)
    atlas[atlas.sum(2)==0]=[82,104,119]
    # Blender encodes from linear scene values through the standard sRGB transform.
    im=bpy.data.images.new('Blotter',width=1024,height=1024,float_buffer=True)
    pix=np.ones((1024,1024,4),np.float32)
    raw=np.clip(atlas/255,0,1)
    pix[:,:,:3]=np.where(raw<.04045,raw/12.92,((raw+.055)/1.055)**2.4)
    im.pixels.foreach_set(pix.ravel())
    sc=bpy.context.scene
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=100
    sc.render.dither_intensity=.35
    import os
    im.save_render(os.path.abspath('tmp/enamel.jpg'),scene=sc)
    sc.render.image_settings.file_format='PNG'
    return uvs
