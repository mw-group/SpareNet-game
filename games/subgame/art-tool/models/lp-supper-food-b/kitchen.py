"""The galley. The control cages, UV layouts and paint recipes are all in metres."""
from math import *
import numpy as np
import bpy
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from forms import sculpt
from paint import brush
A=np.array
def unit(a):
    return a/np.maximum(1.e-12,np.linalg.norm(a,axis=-1,keepdims=True))
def area(f):
    return np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0])
def circ(n):return np.arange(n)*2*pi/n
# Each chart stores the actual face corners. Only the exported UV seams split vertices.
class Chart:
    def __init__(self,obj,w,h):
        self.obj=obj;self.wh=A((w,h));self.ids=[];self.uv=[]
        obj.charts.append(self)
    def face(self,ids,uv):
        for j in range(1,len(ids)-1):
            self.ids.append(len(self.obj.f))
            self.obj.f.append([ids[0],ids[j],ids[j+1]])
            self.uv.append([uv[0],uv[j],uv[j+1]])
    def strip(self,rings,closed=False,ys=None):
        n=len(rings[0]);ys=np.linspace(0,1,len(rings)+int(closed)) if ys is None else ys
        for k in range(len(rings)-1+int(closed)):
            a,b=rings[k],rings[(k+1)%len(rings)]
            for i in range(n):
                j=(i+1)%n;x=i/n;xx=(i+1)/n
                self.face([a[i],a[j],b[j],b[i]],[(x,ys[k]),(xx,ys[k]),(xx,ys[k+1]),(x,ys[k+1])])
    def disc(self,rows,center,top,rads=None):
        # outside in. Ease circles slightly towards squares to use more of each corner.
        n=len(rows[0]);a=circ(n);xy=np.c_[np.cos(a),np.sin(a)]
        xy=xy*.5/(.36+.64*np.max(abs(xy),axis=1,keepdims=True))
        if not top:xy[:,0]*=-1
        if rads is None:rads=np.linspace(1,0,len(rows)+1)
        for k,ring in enumerate(rows):
            for i in range(n):
                j=(i+1)%n
                if not top:i,j=j,i
                ids=[ring[i],ring[j]];uv=[.5+rads[k]*xy[i],.5+rads[k]*xy[j]]
                if k==len(rows)-1:
                    ids.append(center);uv.append([.5,.5])
                else:
                    ids.extend([rows[k+1][j],rows[k+1][i]])
                    uv.extend([.5+rads[k+1]*xy[j],.5+rads[k+1]*xy[i]])
                self.face(ids,uv)
class Sculpture:
    def __init__(self,key):
        self.key=key; self.v=[];self.extra=[];self.f=[];self.charts=[];self.parts=[]
    def vtx(self,p,s=0,x=0,y=0,local=None):
        self.extra.append([s,x,y,*(p if local is None else local)])
        self.v.append(p);return len(self.v)-1
    def loop(self,row,k,local=None):
        return [self.vtx(p,k,cos(t),sin(t),None if local is None else local[i]) for i,(p,t) in enumerate(zip(row,circ(len(row))))]
    def ring(self,poles,rows,bottom,top,mid=None,strip=None,rads=(None,None),ys=None,local=None,localp=None):
        rings=[self.loop(r,k,None if local is None else local[k]) for k,r in enumerate(rows)]
        centers=[self.vtx(poles[i],[-1,len(rows)][i],0,0,None if localp is None else localp[i]) for i in range(2)]
        if mid is None:lo=0;hi=len(rows)-1
        elif type(mid)==tuple:lo,hi=mid
        else:lo=hi=mid
        if strip:Chart(self,*strip).strip(rings[lo:hi+1],ys=ys)
        for i,size in enumerate([bottom,top]):
            Chart(self,size,size).disc([rings[lo::-1],rings[hi:]][i],centers[i],i,rads[i])
        return rings
    def part(self,what,idx=0):
        start=self.parts[-1][1] if self.parts else 0
        self.parts.append((start,len(self.f),what,idx))
    def chart(self,w,h):return Chart(self,w,h)
    def finish(self,ref):
        self.f=A(self.f,dtype=np.int32)
        self.v=A(self.v,dtype=float);self.extra=A(self.extra)
        self.scale=np.ptp(ref,axis=0)/np.ptp(self.v,axis=0)
        self.v=(self.v-self.v.min(0))*self.scale+ref.min(0)
        self.uv=np.zeros((len(self.f),3,2))
        self.normal=unit(area(self.v[self.f]))
        self.tree=BVHTree.FromPolygons(self.v.tolist(),self.f.tolist(),all_triangles=True)
        # assemble the welded cage in Blender and use Blender's angle-weighted smooth normals
        me=self.me=bpy.data.meshes.new(self.key)
        me.from_pydata(self.v.tolist(),[],self.f.tolist(),shade_flat=False);me.update()
        self.n=A([v.normal[:] for v in me.vertices])
        self.ob=bpy.data.objects.new(self.key,me);bpy.context.scene.collection.objects.link(self.ob)
        self.all=np.c_[self.extra,self.v,self.n]
    def check(self):
        e=self.f[:,[0,1,1,2,2,0]].reshape(-1,2)
        le=np.linalg.norm(self.v[e[:,0]]-self.v[e[:,1]],axis=1)
        edges=set(map(tuple,e))
        boundary=[i for i in edges if i[::-1] not in edges]
        conflicts=[(a,b) for a,b in self.tree.overlap(self.tree) if a<b and not (set(self.f[a])&set(self.f[b]))]
        print(self.key,len(self.f),'scale',self.scale.round(2),'min mm',round(le.min()*1000,2),'open',len(boundary),'intersections',len(conflicts),conflicts[:6],flush=True)
    def mapuv(self):
        uv=self.me.uv_layers.new(name='Galley');uv.data.foreach_set('uv',(self.uv.reshape(-1,2)*[1,-1]+[0,1]).astype('f').ravel())
        assert len({i for c in self.charts for i in c.ids})==len(self.f)
    def shade(self,N=4):
        # diffuse occlusion field sampled on a subdivided cage. Distances give soft contact shadows.
        lut=[(i,j) for i in range(N+1) for j in range(N+1-i)]
        samples=A([[(N-i-j)/N,i/N,j/N] for i,j in lut])
        pos=(samples@self.v[self.f]);sn=unit(samples@self.n[self.f])
        norm=unit(sn+.32*self.normal[:,None])
        m=64
        dirs=[]
        for j in range(m):
            z=1-(j+.5)*2/m; r=sqrt(1-z*z);d=Vector((cos(j*2.399963)*r,sin(j*2.399963)*r,z))
            dirs.append((d,(1+.52*z-.22*d.x-.16*d.y)*4/m))
        ray=self.tree.ray_cast
        def integral(p,n):
            s=0.
            for d,k in dirs:
                w=n.dot(d)
                if w>0:
                    h=ray(p,d,.205)[3]
                    if h is not None:s+=w*k*(1-h/.205)**1.65
            return s
        ps=(pos+.0016*self.normal[:,None]+.00065*sn).reshape(-1,3).tolist()
        self.ao=A([integral(Vector(p),Vector(n)) for p,n in zip(ps,norm.reshape(-1,3).tolist())]).reshape(len(self.f),len(lut))
        # Average the field along shared edges.
        keys=np.round(pos.reshape(-1,3)*1e5).astype('i')
        _,inv=np.unique(keys,axis=0,return_inverse=True)
        inv=inv.ravel()
        self.ao=(np.bincount(inv,weights=self.ao.ravel())/np.bincount(inv))[inv].reshape(self.ao.shape)
        self.grid=np.zeros((N+2,N+2),dtype=int)
        for k,ij in enumerate(lut):self.grid[ij]=k
        self.sub=N
    def occ(self,face,b):
        u,v=np.maximum(0,b[:,1:].T*self.sub)
        x=u.astype(int);y=v.astype(int);u-=x;v-=y
        d=(u+v>1)&(x+y<self.sub-1);s=1-2*d.astype(int)
        x+=d;y+=d;u=np.where(d,1-u,u);v=np.where(d,1-v,v)
        g=self.grid; a=self.ao
        return (1-u-v)*a[face,g[x,y]]+u*a[face,g[x+s,y]]+v*a[face,g[x,y+s]]
    def draw(self,atlas,ss):
        for l,h,what,idx in self.parts:
            # inverse rasterisation into the UV charts
            bx=[];by=[];bi=[];bw=[]
            for j in range(l,h):
                uv=self.uv[j]*1024*ss
                (x0,y0),(x1,y1)=np.floor(uv.min(0)).astype(int),np.ceil(uv.max(0)).astype(int)
                y,x=np.mgrid[y0:y1,x0:x1]
                u,v=np.linalg.inv((uv[1:]-uv[0]).T) @ np.stack((x.ravel()+.5-uv[0,0],y.ravel()+.5-uv[0,1]))
                ok=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001)
                bx.append(x.ravel()[ok]);by.append(y.ravel()[ok]);bi.extend([j]*ok.sum());bw.append(np.c_[1-u-v,u,v][ok])
            x,y,j,b=np.concatenate(bx),np.concatenate(by),np.array(bi),np.concatenate(bw)
            dtype=np.float32
            t=np.einsum('ij,ijk->ik',b,self.all[self.f[j]]).astype(dtype)
            if what=="nest":
                last=(j>=len(self.f)-10)
                row=self.all[self.f[j[last]],0]
                t[last,0]=np.sum(b[last]*np.where(row==0,90,row),axis=1)
            ns=unit(t[:,9:12])
            c=brush(what,idx,t[:,:6],t[:,6:9],ns,self.occ(j,b).astype(dtype))
            assert np.isfinite(c).all(),what
            atlas[y,x]=np.clip(c,1,255)
def pack(shapes):
    charts=[c for s in shapes for c in s.charts]
    def attempt(scale,method):
        rects=[(0,0,1024,1024)]
        dims=np.ceil(A([c.wh for c in charts])*scale).astype(int)+12
        order=np.argsort(-(dims.max(1)**(method)*np.prod(dims,1)**(1.-method)))
        for z in order:
            c=charts[z];w,h=map(int,dims[z]);possible=[]
            for x,y,b,d in rects:
                for W,H,rot in ((w,h,0),(h,w,1)):
                    if W<=b and H<=d:possible.append((min(b-W,d-H),max(b-W,d-H),y,x,W,H,rot))
            if not possible:return False
            _,_,y,x,w,h,rot=min(possible)
            c.pack=(x,y,w,h,rot)
            free=[]
            for l,t,u,v in rects:
                if x+w<=l or l+u<=x or y+h<=t or t+v<=y:free.append((l,t,u,v));continue
                if x>l:free.append((l,t,x-l,v))
                if y>t:free.append((l,t,u,y-t))
                if l+u>x+w:free.append((x+w,t,l+u-x-w,v))
                if t+v>y+h:free.append((l,y+h,u,t+v-y-h))
            rects=[r for r in free if not any(l<=r[0] and t<=r[1] and l+u>=r[0]+r[2] and t+v>=r[1]+r[3] and (l,t,u,v)!=r for l,t,u,v in free)]
        return True
    for k in range(45):
        s=sqrt(1024**2/sum(c.wh.prod() for c in charts))*(1-.01*k)
        if any(attempt(s,m) for m in (.7,0,1)):break
    else:raise ValueError()
    print(len(charts),'charts at',s,flush=True)
    for c in charts:
        x,y,w,h,rot=c.pack
        uv=A(c.uv)
        if rot:uv=uv[:,:,[1,0]]*[1,-1]+[0,1]
        c.obj.uv[c.ids]=(uv*[w-12,h-12]+[x+6,y+6])/1024
    for s in shapes:s.mapuv()
def dilate(arr):
    mask=arr[:,:,0]>0
    print('coverage',mask.mean())
    for _ in range(12):
        q=mask.copy()
        for dim in (0,1):
            for d in (-1,1):
                sel=np.roll(mask,d,axis=dim)&~q
                arr[sel]=np.roll(arr,d,axis=dim)[sel];q|=sel
        mask=q
    arr[~mask]=[213,159,87]
    return arr
def savejpg(rgb):
    im=bpy.data.images.new('Galley',width=1024,height=1024,alpha=False)
    rgba=np.ones((1024,1024,4),np.float32);rgba[:,:,:3]=rgb[::-1]/255.
    im.pixels.foreach_set(rgba.ravel());im.update()
    sc=bpy.context.scene;sc.view_settings.view_transform='Standard';opt=sc.render.image_settings
    opt.file_format='JPEG';opt.color_mode='RGB';opt.quality=98
    im.save_render(str(Path('galley.jpg').resolve()),scene=sc)
def build(main):
    main.clean()
    shapes=[]
    for name in main.order:
        model=Sculpture(name);sculpt(model)
        model.finish(main.refs[name][1]);model.check();shapes.append(model)
    if 'forms' in main.args:return
    pack(shapes)
    ss=1 if 'test' in main.args else 2
    atlas=np.zeros((1024*ss,1024*ss,3),np.float32)
    for s in shapes:
        print('baking',s.key,flush=True)
        s.shade(3 if ss==1 else 5)
        s.draw(atlas,ss)
    atlas=dilate(atlas)
    savejpg(atlas.reshape(1024,ss,1024,ss,3).mean((1,3)))
    from finish import deliver
    deliver(main,shapes)
