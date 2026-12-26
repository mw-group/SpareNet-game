"""UV drafting and pigment library. Coordinates on all plates run left-right, top-bottom."""
import bpy,numpy as np,os,math,random
from math import sin,cos,pi,sqrt
from collections import defaultdict
def V(*a):return np.array(a,float)
X,Y,Z=np.eye(3)
O=V(0,0,0)
def unit(a):return a/max(1e-9,np.linalg.norm(a))
def blend(a,b,t):return a*(1-t)+b*t
def sat(x):return np.clip(x,0,1)
def tone(c):return np.stack([c*1.018+1,c*1.003+.5,c*.971],axis=-1)
def gray(rgb):return rgb @ V(.31,.56,.13)
images={}
def pigment(k,x,y):
    if k not in images:
        im=bpy.data.images.load(os.path.abspath(k+'.png'))
        im.colorspace_settings.name='Non-Color'
        w,h=im.size
        arr=np.empty(w*h*4,np.float32);im.pixels.foreach_get(arr)
        images[k]=arr.reshape(h,w,4)[::-1,:,:3]*255
        bpy.data.images.remove(im)
    a=images[k]; h,w=a.shape[:2]
    x=np.clip(x,0,w-1.01);y=np.clip(y,0,h-1.01)
    i=x.astype(int);j=y.astype(int)
    f=(x-i)[...,None];g=(y-j)[...,None]
    return blend(blend(a[j,i],a[j,i+1],f),blend(a[j+1,i],a[j+1,i+1],f),g)
def noise(u,v,k=0):
    i=np.floor(u);j=np.floor(v);x=u-i;y=v-j
    def h(a,b):return (np.sin(a*81.17+b*42.74+k*91.22)*7831.12)%1-.5
    return blend(blend(h(i,j),h(i+1,j),x),blend(h(i,j+1),h(i+1,j+1),x),y)
def dry(d,t,w=.012):
    a=noise(t*19,d*33,1); b=noise(t*67,d*230,5); c=noise(t*110,d*720,3)
    return sat((w*(.90+a*2+b*1.7+c*1.3)-abs(d))*450+.4)*sat(1.26+a*.8+c*2)
def rim(c,d,t,w=.012,power=1):return blend(c,241+8*noise(d,t*37),dry(d,t,w)*power)
def wood(u,v,light=1):
    return gray(pigment('linen',8+u*1230,868+v*383))*light
def lining(u,v):return 5+wood(u,v,.23)*(1-.6*v)
def beam(u,v):
    c=gray(pigment('linen',u*1248,866+v*90))*(.97-.6*v)
    return rim(c,v,u,.105,.85)
def shadow(u,v):return 6+wood(u,v,.13)
def floorpaint(u,v):
    a=wood(u,(v*3)%1,.57)
    return a*(.71+.3*np.sin(u*pi)*np.sin(v*pi))+6
class Plate:
    all=[]
    def __init__(self,w,h,fn):
        self.w=w; self.h=h; self.paint=fn;self.all.append(self)
    def uv(self,u,v):
        assert -.0001<=u<=1.0001 and -.0001<=v<=1.0001,(u,v,self.paint)
        return ((self.x+.5+u*(self.W-1))/1024,1-(self.y+.5+v*(self.H-1))/1024)
    @staticmethod
    def pack(scale):
        # free rectangles, short-side fit. Four texels of extension on each side.
        rr=[(0,0,1024,1024)]
        for a in sorted(Plate.all,key=lambda x:-(max(x.w,x.h)+.5*min(x.w,x.h))):
            a.W=max(4,round(a.w*scale));a.H=max(4,round(a.h*scale))
            w=a.W+8;h=a.H+8
            pick=min(((min(W-w,H-h),max(W-w,H-h),x,y) for x,y,W,H in rr if W>=w and H>=h),default=None)
            if not pick:return False
            _,_,x,y=pick;a.x=x+4;a.y=y+4
            nxt=[];remain=[]
            for i,j,W,H in rr:
                if i>=x+w or j>=y+h or i+W<=x or j+H<=y:
                    remain.append((i,j,W,H));continue
                if i<=x-12:nxt.append((i,j,x-i,H))
                if i+W>=x+w+12:nxt.append((x+w,j,i+W-x-w,H))
                if j<=y-12:nxt.append((i,j,W,y-j))
                if j+H>=y+h+12:nxt.append((i,y+h,W,j+H-y-h))
            for r in sorted(set(nxt),key=lambda r:-r[2]*r[3]):
                i,j,W,H=r
                if not any(l<=i and k<=j and i+W<=l+s and j+H<=k+t for l,k,s,t in remain):
                    remain.append(r)
            rr=remain
        return True
    @staticmethod
    def bake():
        sc=1.2
        while not Plate.pack(sc):sc-=.012
        print('atlas',len(Plate.all),'scale',sc,'occupancy',sum(p.W*p.H for p in Plate.all)/1024**2)
        rgb=np.ones((1024,1024,4),dtype='f');rgb[:,:,:3]=.05
        for a in Plate.all:
            w,h=a.W,a.H
            v,u=np.mgrid[0:h*3,0:w*3]
            pix=a.paint(sat((u/3-.3333)/(w-1)),sat((v/3-.3333)/(h-1)))
            if pix.ndim==2:pix=tone(pix)
            pix=pix.reshape(h,3,w,3,3).mean(axis=(1,3))
            rgb[a.y-4:a.y+h+4,a.x-4:a.x+w+4,:3]=np.pad(np.clip(pix/255,0,1),((4,4),(4,4),(0,0)),mode='edge')
        im=bpy.data.images.new('Quilt',1024,1024,alpha=False)
        im.pixels.foreach_set(rgb[::-1].ravel());im.update()
        scene=bpy.context.scene
        scene.view_settings.view_transform='Standard'
        scene.render.image_settings.file_format='JPEG'
        scene.render.image_settings.quality=98
        im.save_render(os.path.abspath('tmp/quilt.jpg'),scene=scene)
        bpy.data.images.remove(im)
        im=bpy.data.images.load(os.path.abspath('tmp/quilt.jpg'))
        im.pack()
        return im

class Form:
    all={}
    def __init__(self,name):
        self.name=name;self.all[name]=self;self.p=[];self.w=[];self.f=[];self.uv=[];self.mat=[];self.lookup={}
    def point(self,p,b,share=False):
        key=tuple(round(float(q),5) for q in p)
        if share and key in self.lookup:return self.lookup[key]
        i=len(self.p);self.p.append(np.array(p));self.w.append({b:1} if type(b)==str else b)
        self.lookup[key]=i
        return i
    def face(self,idx,plate,uv,shine=0):
        ids=[];coords=[]
        for i,t in enumerate(idx):
            if t not in ids:ids.append(t);coords.append(uv[i])
        if len(ids)<3:return
        self.f.append(ids);self.uv.append((plate,coords));self.mat.append(shine)
    def span(self,a,b,pl,v0,v1,us=None,loop=True):
        n=len(a)
        if us is None:us=np.linspace(0,1,n+int(loop))
        for i in range(len(us)-1):
            j=(i+1)%n
            self.face([a[i],a[j],b[j],b[i]],pl,[(us[i],v0),(us[i+1],v0),(us[i+1],v1),(us[i],v1)])
    def patch(self,rows,pl,tx=None,skip=None,shine=0):
        for j in range(len(rows)-1):
            for i in range(len(rows[0])-1):
                if skip and skip(i,j):continue
                corners=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
                self.face([rows[y][x] for y,x in corners],pl,[(x/(len(rows[0])-1),y/(len(rows)-1)) if tx is None else tx[y][x] for y,x in corners],shine)
    def rim(self,a,b,pl,loop=True):
        seq=a+[a[0]] if loop else a
        t=np.r_[0,np.cumsum([np.linalg.norm(self.p[i]-self.p[j]) for i,j in zip(seq,seq[1:])])]
        self.span(a,b,pl,0,1,t/t[-1],loop)
    def cap(self,row,pl,uv=None):
        t=np.arange(len(row))*2*pi/len(row)
        self.face(row,pl,uv if uv is not None else list(zip(.5+.49*np.cos(t),.5+.49*np.sin(t))))
    def tris(self):return sum(len(f)-2 for f in self.f)
    def mesh(self,mats):
        import bmesh
        me=bpy.data.meshes.new(self.name);me.from_pydata(self.p,[],self.f);me.update()
        ob=bpy.data.objects.new(self.name,me);bpy.context.collection.objects.link(ob)
        for m in mats[:1+max(self.mat)]:me.materials.append(m)
        uv=me.uv_layers.new(name='Pigment')
        for f,(plate,coords),m in zip(me.polygons,self.uv,self.mat):
            f.material_index=m
            for i,(u,v) in zip(f.loop_indices,coords):uv.data[i].uv=plate.uv(u,v)
        for i,w in enumerate(self.w):
            for n,t in w.items():
                if t>0:(ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)).add([i],float(t),'REPLACE')
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
        for f in bm.faces:f.smooth=True
        bm.normal_update()
        for e in bm.edges:e.smooth=e.is_manifold and e.calc_face_angle(0)<.95
        bm.to_mesh(me);bm.free();me.update()
        return ob
def perimeter(rows):
    return rows[0][:-1]+[r[-1] for r in rows[:-1]]+rows[-1][:0:-1]+[r[0] for r in rows[:0:-1]]
def lathe(m,b,profile,n,pl,cap=True,phase=0):
    rows=[]
    for i,(pt,x,y,t) in enumerate(profile):
        row=[m.point(pt+x*cos(2*pi*j/n+phase)+y*sin(2*pi*j/n+phase),b if not callable(b) else b(i)) for j in range(n)]
        if rows:m.span(rows[-1],row,pl,profile[i-1][3],t)
        rows.append(row)
    if cap:
        for i in [0,-1]:m.cap(rows[i],Plate(11,11,shadow))
    return rows
