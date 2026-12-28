"""Unlit display with a temporary ground plane at z=0. All the shadow
colour is on the presentation ground, separate from the exported files."""
import bpy
from assets import *
from review import material,setup,place,displaymesh,textured,render
from math import sin,cos,pi

def label(body,x,y,size,ink):
    t=bpy.data.curves.new(body,'FONT')
    t.body=body
    t.size=size/100
    t.space_character=1.09
    t.align_x='CENTER'
    t.align_y='CENTER'
    t.materials.append(ink)
    ob=bpy.data.objects.new(body,t)
    ob.location=(x/100,-y/100,9)
    bpy.context.collection.objects.link(ob)

class Display:
    def __init__(self,w,h,bands,samples):
        self.scene=setup(w,h,samples)
        self.w=w;self.h=h
        self.texture=textured()
        self.ink=material('ink',rgb=(48,83,73))
        self.bg=bpy.data.images.new('ground',w,h,float_buffer=True)
        self.paper=material('Paper',self.bg)
        self.rgb=np.zeros((h,w,3),dtype=np.float32)
        for top,end,start,finish in bands:
            grad=np.linspace(np.array(start),np.array(finish),end-top)
            self.rgb[top:end,:,:]=grad[:,None,:]
        self.board([(-1,1,-8),(w/100+1,1,-8),(w/100+1,-h/100-1,-8),(-1,-h/100-1,-8)])
    def board(self,coords):
        plane=bpy.data.meshes.new('Ground')
        plane.from_pydata(coords,[],[[0,1,2,3]])
        plane.materials.append(self.paper)
        uv=plane.uv_layers.new()
        for loop,(x,y,z) in zip(uv.data,coords):
            loop.uv=(x*100/self.w,1+y*100/self.h)
        ob=bpy.data.objects.new('Table',plane)
        bpy.context.collection.objects.link(ob)
    def exhibit(self,name,x,y,w,h,az,el,scale=None):
        g=GLB(name,'out')
        mesh=displaymesh(g,self.texture)
        sc,cen,rot=place(mesh,g.v,x,y,w,h,az,el,scale=scale)
        # Each local horizontal patch uses screen-space UVs so it blends
        # seamlessly with the backdrop, hiding only the planted root ends.
        def screen(coords):
            return (np.array([x,-y,0.])+(np.asarray(coords)@rot.T-cen)*sc)
        # Cover the full projection of any buried triangles.
        ext=np.maximum(0,-g.lo[2])*np.abs(rot[2,:2])/rot[2,2]+.008
        X,Y=g.lo[:2]-ext
        A,B=g.hi[:2]+ext
        z=-.001
        corners=screen([(X,Y,z),(A,Y,z),(A,B,z),(X,B,z)])
        self.board((corners/100).tolist())
        ax,ay,az0=rot[0]
        sel=rot[2,2]
        for ids in components(g.v,g.tri):
            p=g.v[ids]
            span=np.ptp(p,0)
            base=p[p[:,2]<p[:,2].min()+.015]
            c=(base.max(0)+base.min(0))*.5
            if span[2]<.06:c=(p.max(0)+p.min(0))*.5
            if p[:,2].min()<-.0001:
                # centre on the stem as it breaks the surface
                section=g.tri[np.isin(g.tri[:,0],ids)]
                start=g.v[section]
                end=start[:,[1,2,0]]
                take=(start[:,:,2]<0)&(end[:,:,2]>=0)
                if take.any():
                    s0=start[take];s1=end[take]
                    cuts=s0-s0[:,2:3]*(s1-s0)/(s1[:,2:3]-s0[:,2:3])
                    c=(cuts.max(0)+cuts.min(0))*.5
            c[2]=0
            C=screen(c)
            r=(span[0]+span[1])*.5
            if name=='reed':r=.14
            if name=='posy3':r=.129
            if name.startswith('tuft') and len(ids)>100:r=.35
            if name.startswith('edge'):r*=.91
            R=int(sc*r*1.43+6)
            x0=max(0,int(C[0]-R));x1=min(self.w,int(C[0]+R))
            y0=max(0,int(-C[1]-R));y1=min(self.h,int(-C[1]+R))
            j,i=np.mgrid[y0:y1,x0:x1]
            dx=(i-C[0])/sc
            dy=(-j-C[1])/sc/sel
            X=dx*ax-dy*ay;Y=dx*ay+dy*ax
            if name.startswith('bed'):
                d=(abs(X/.67)**10+abs(Y/.67)**10)**.10
                fall=np.maximum(0,d-.969)
                shade=.21*np.exp(-(fall/.067)**2)+.075*np.exp(-(fall/.145)**2)
            else:
                rad=r*.52
                if name=='posy2' and span[2]<.08:
                    xx=p[:,:2]-c[:2]
                    eig=np.linalg.eigh(xx.T@xx)[1]
                    d=((X*eig[0,1]+Y*eig[1,1])/(span.max()*.50))**2+((X*eig[0,0]+Y*eig[1,0])/(span.max()*.279))**2
                    shade=.29*np.exp(-1.32*d)
                else:
                    d=(X/rad)**2+(Y/rad)**2
                    shade=.195*np.exp(-6.5*d)+.075*np.exp(-.76*d)+.10*np.exp(-18*d)
                    shade+=.056*np.exp(-((X/rad-.52)**2+(Y/rad-.2)**2)*1.06)
            bc=self.rgb[y0:y1,x0:x1,:]
            bc[:]=bc*(1-shade[:,:,None]*np.array([.92,.984,1.14]))
    def finish(self,file):
        rng=np.random.default_rng(115)
        self.rgb[:]+=rng.normal(0,.79,size=(self.h,self.w,1))
        c=np.ones((self.h,self.w,4),np.float32)
        c[:,:,:3]=linear(self.rgb[::-1,:,:].clip(0,255))
        self.bg.pixels.foreach_set(c.ravel());self.bg.update()
        render(self.scene,file)

def contact():
    d=Display(1600,2140,[(0,592,[255,250,238],[247,239,213]),
                         (592,1154,[233,246,237],[219,234,216]),
                         (1154,1540,[255,249,231],[244,233,201]),
                         (1540,2140,[230,242,232],[212,229,217])],16)
    for i,n in enumerate(names):
        x=206+396*(i%4)
        if i<4:
            a=[23,-27,-16,21][i]
            b=[141,127,-152,-140][i]
            d.exhibit(n,x,185,351,295,a,[49,47,49,35][i])
            d.exhibit(n,x,437,257,165,b,[26,28,20,21][i])
            y=548
        elif i<8:
            d.exhibit(n,x,763,332,268,-16,31)
            d.exhibit(n,x,992,238,170,142,31)
            y=1110
        elif i<12:
            d.exhibit(n,x,1265,343,167,19,22)
            d.exhibit(n,x,1407,271,125,155,34)
            y=1498
        elif i<14:
            x=277+536*(i-12)
            d.exhibit(n,x,1731,450,319,19,49)
            d.exhibit(n,x,1988,299,162,-146,23)
            y=2094
        else:
            x=1343
            d.exhibit(n,x-108,1806,263,445,20,21)
            d.exhibit(n,x+129,1876,178,309,-158,32)
            y=2094
        label(n,x,y,32,d.ink)
    d.finish('out/sheet.png')

def distance():
    d=Display(1520,1230,[(0,1230,[180,205,124],[152,185,108])],8)
    for i,n in enumerate(names):
        x=150+304*(i%5)
        for j,m in enumerate((6,12)):
            sc=1080/(2*m*np.tan(np.radians(47)/2))
            d.exhibit(n,x,133+(i//5)*404+195*j,0,0,-12,40,scale=sc)
    d.finish('tmp/game.png')
