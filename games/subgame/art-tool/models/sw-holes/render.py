"""Textured CPU rasterizer and contact sheet. All model data comes from disk."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from make import GLB, names, refs, out, base, cross
from math import radians, sin, cos, tan
import io

paper=(236,231,220)
ink=(49,45,40)
soft=(100,91,79)
rust=(145,65,44)
fog=np.array([232,228,216])
def unit(a):return a/np.linalg.norm(a)

def texture(data):
    rgb=np.asarray(Image.open(io.BytesIO(data)).convert('RGB'),dtype=np.float32)
    levels=[rgb]
    while len(rgb)>1:
        n=len(rgb)//2
        rgb=rgb.reshape(n,2,n,2,3).mean((1,3))
        levels.append(rgb)
    return levels

def sample(level,uv):
    x,y=(np.clip(uv*len(level)-.5,0,len(level)-1.0001)).T
    i,j=x.astype(np.int32),y.astype(np.int32)
    u,v=(x-i)[:,None],(y-j)[:,None]
    return ((1-v)*((1-u)*level[j,i]+u*level[j,i+1])
              +v*((1-u)*level[j+1,i]+u*level[j+1,i+1]))

def read(path):
    g=GLB(path.read_bytes())
    return g.p[g.t].astype(float),g.uv[g.t].astype(float),texture(g.image)

class Camera:
    def __init__(self,size,eye,aim,span=0,fov=44,aa=2):
        self.size=size
        self.w,self.h=w,h=np.array(size)*aa
        self.eye=np.array(eye)
        view=unit(np.subtract(aim,eye))
        side=unit(np.cross(view,[0,1,0]))
        self.basis=np.stack([side,np.cross(side,view),view],1)
        self.center=np.array([w,h])*.5
        self.scale=np.array([1,-1])*(h/span if span else .5*h/tan(radians(fov*.5)))
        self.ortho=bool(span)
        self.aa=aa
        self.rgb=np.full((h,w,3),paper,dtype=np.float32)
        self.depth=np.full((h,w),np.inf)

    def shapes(self,model,offset=(0,0,0),colour=None):
        xyz,uv,tex=model
        xyz=(xyz+np.subtract(offset,self.eye))@self.basis
        z=xyz[:,:,2]
        inv=np.ones_like(z) if self.ortho else 1/np.maximum(z,1e-5)
        xy=xyz[:,:,:2]*self.scale*inv[:,:,None]+self.center-.5
        low=xy.min(1); high=xy.max(1)
        ab,ac=(xy[:,1]-xy[:,0]),(xy[:,2]-xy[:,0])
        det=cross(ab,ac)
        visible=((low<[self.w,self.h]).all(1)&(high>=0).all(1)&
                 (z.min(1)>.01)&((det< -1e-8) if colour is None else (abs(det)>1.e-8)))
        for i in np.flatnonzero(visible):
            x0,y0=np.maximum(0,np.ceil(low[i])).astype(int)
            x1,y1=np.minimum([self.w,self.h],np.floor(high[i])+1).astype(int)
            if x0>=x1 or y0>=y1: continue
            x,y=xy[i,0]
            u0,u1=ac[i,1]/det[i],-ac[i,0]/det[i]
            v0,v1=-ab[i,1]/det[i],ab[i,0]/det[i]
            dx=np.arange(x0,x1)-x
            dy=np.arange(y0,y1)[:,None]-y
            u=dx*u0+dy*u1
            v=dx*v0+dy*v1
            iy,ix=np.nonzero((u>=-1.e-9)&(v>=-1.e-9)&(u+v<=1.000000001))
            if not len(ix):continue
            b,c=u[iy,ix],v[iy,ix]
            wt=np.stack([1-b-c,b,c],axis=1)*inv[i]
            d=wt.sum(1)
            zpix=wt@z[i] if self.ortho else 1/d
            iy+=y0;ix+=x0
            keep=zpix<self.depth[iy,ix]
            if not keep.any():continue
            iy,ix=iy[keep],ix[keep]
            self.depth[iy,ix]=zpix[keep]
            if colour is not None:
                self.rgb[iy,ix]=colour
                continue
            tc=(wt[keep]@uv[i])/d[keep,None]
            # Trilinear filtering at the output pixel footprint. Keep the
            # mip choice independent of multisampling along the silhouette.
            deriv=np.array([[-u0-v0,u0,v0],[-u1-v1,u1,v1]])*inv[i]
            duv=deriv@(uv[i]-np.mean(uv[i],0))/np.mean(inv[i])
            rho=np.linalg.norm(duv,axis=1).max()*len(tex[0])*self.aa
            lod=np.clip(np.log2(max(rho,1)),0,len(tex)-2)
            n=int(lod)
            rgb=sample(tex[n],tc)
            if lod>n:rgb+=(sample(tex[n+1],tc)-rgb)*(lod-n)
            self.rgb[iy,ix]=rgb

    def finish(self,contrast=1):
        a=self.rgb
        if contrast!=1:a=fog+(a-fog)*contrast
        return Image.fromarray(np.clip(a+.5,0,255).astype('uint8')).resize(self.size,Image.Resampling.LANCZOS)

def portrait(m,size=(298,580),angle=0,elev=0,span=2.08):
    a,b=map(radians,[angle,elev])
    aim=np.array([0,.9,-.16])
    cam=Camera(size,aim+5*np.array([sin(a)*cos(b),sin(b),cos(a)*cos(b)]),aim,span,aa=3)
    cam.shapes(m)
    return cam.finish()

def scene():
    return [read(out/(name+'.glb')) for name in names]+[read(refs/'sw-cliff.glb')]

def review():
    n,f,c=scene()
    result=Image.new('RGB',(6*300,600),paper)
    for j,(m,a,b) in enumerate([(n,0,0),(n,52,0),(n,-31,-36),(f,0,0),(f,-36,3),(n,180,0)]):
        result.paste(portrait(m,(300,600),a,b,2.12),(300*j,0))
    result.save(base/'tmp'/'study.png')


def witness():
    # Reuse the scale figure from the original presentation, in glTF axes.
    v=[]; f=[]
    def body(*rows):
        n=8
        first=len(v)
        for x,y,z,w,d in rows:
            for i in range(n):
                a=(2*np.pi)*i/n
                v.append((x+cos(a)*w,y+sin(a)*d,z))
            if len(v)-first>n:
                a=len(v)-2*n
                for i in range(n):
                    j=(i+1)%n
                    f.append((a+i,a+j,a+j+n,a+i+n))
        f.extend([tuple(range(first+n-1,first-1,-1)),tuple(range(len(v)-n,len(v)))])
    for k in [-1,1]:
        foot=k*.153+.016
        y=k*.054
        body((foot,y+.048,0,.068,.138),(foot,y+.052,.036,.072,.142),(foot,y+.044,.075,.066,.114),(foot,y,.126,.057,.073),
             (foot,y,.164,.064,.07),(foot,y,.18,.055,.065),(foot*.91,y,.315,.077,.09),(foot*.89,y,.379,.074,.091),
             (foot*.90,y,.437,.081,.091),(foot*.86,y,.461,.07,.07),(foot*.89,y+.02,.526,.069,.078),
             (foot*.95,y,.563,.079,.085),(k*.124,y,.71,.093,.102),(k*.083,0,.937,.118,.123))
        body((k*.24-.015,0,1.415,.067,.092),(k*.25-.015,-.005,1.362,.081,.105),
             (k*.286-.02,.016,1.193,.055,.073),(k*.289-.018,.014,1.157,.066,.075),
             (k*.313-.014,.037,1.068,.065,.064),(k*.328-.019,.092,.972,.041,.052),
             (k*.331-.019,.095,.941,.049,.054),(k*.341-.02,.105,.867,.043,.047),
             (k*.335-.02,.119,.821,.024,.033))
    body((-.017,-.01,.644,.273,.197),(.005,-.023,.781,.237,.187),(-.002,0,1.014,.165,.134),
         (0,0,1.059,.179,.148),(-.021,0,1.105,.168,.137),(-.029,0,1.335,.23,.16),
         (-.025,0,1.427,.24,.152),(-.022,.01,1.49,.14,.133),(-.02,.01,1.528,.082,.10))
    body((-.03,-.029,1.406,.173,.135),(-.03,-.048,1.5,.158,.168),(-.013,-.035,1.547,.136,.143),
         (-.008,.012,1.563,.108,.11),(-.004,.024,1.61,.082,.088),(.004,.02,1.635,.105,.12),
         (.003,.03,1.703,.105,.124),(.0,.02,1.765,.085,.098),(.012,.025,1.8,.048,.048))

    triangles=[[face[0],a,b] for face in f for a,b in zip(face[1:],face[2:])]
    x,y,z=np.array(v).T
    return np.column_stack([x*.95+y*.312-.975,z,.45+x*.312-y*.95])[triangles],None,None

def environment(cam,cliff,dist):
    for z in range(-1,8):
        for i in range(-2,2):
            cam.shapes(cliff,(i*4+2,z*4,-.19))
    # A plane and a small contact mark, used only for the scale comparison.
    foot=np.array([[-5,0,-.7],[5,0,-.7],[5,0,dist-1.6],[-5,0,dist-1.6]])
    if dist==3: foot[2:]=[[1.3,0,1.85],[-1.3,0,1.85]]
    uv=np.array([[460,880],[875,880],[875,455],[460,455]])/1024
    tri=[[0,2,1],[0,3,2]]
    cam.shapes((foot[tri],uv[tri],cliff[2]))
    t=np.linspace(0,2*np.pi,28)
    oval=np.stack([-.975+.34*np.cos(t),np.full_like(t,.001),.44+.19*np.sin(t)],axis=-1)
    cam.shapes((oval[[[0,j,j+1] for j in range(1,27)]],None,None),colour=(103,98,92))
    cam.shapes(witness(),colour=(44,41,40))

def compare(scene,size,dist,contrast,aa=2):
    near,far,cliff=scene
    close=dist==3
    eye=(-.4,1.16,2.973) if close else (-.04*dist,1.55,dist*np.sqrt(1-.04**2))
    aim=(-.315,2.455,0) if close else (-.25,5.04,0)
    cam=Camera(size,eye,aim,fov=107 if close else 43,aa=aa)
    environment(cam,cliff,dist)
    bg=cam.rgb.copy(),cam.depth.copy()
    panels=[]
    for m in [near] if close else [near,far]:
        cam.rgb[:],cam.depth[:]=bg
        for i in range(6):cam.shapes(m,(0,i*float(m[0][:,:,1].max()),0))
        panels.append(cam.finish(contrast))
    return panels

def publication():
    s=scene()
    n,f,cliff=s
    sheet=Image.new('RGB',(1600,2158),paper)
    draw=ImageDraw.Draw(sheet)
    def type_at(x,y,label,sz,color=ink,anchor='l',weight=0):
        draw.text((x,y),label,font=ImageFont.load_default(size=sz),fill=color,
                  anchor=anchor+'m',stroke_width=weight,stroke_fill=color)
    def rule(x,end,y):
        draw.line((x,y,end,y),fill=(174,164,146),width=1)
    type_at(40,63,'Cliff footholds',54,ink,weight=1)
    type_at(1560,52,'Six modules   /   10.80 m climb',23,ink,'r')
    type_at(1560,84,'sw-cliff    /    1.80 m figure    /    43° vertical field of view',17,soft,'r')
    for i,(dist,contrast) in enumerate([(15,.75),(30,.6),(50,.45)]):
        x=40+i*515
        rule(x,x+489,124)
        type_at(x,162,str(dist)+' m',34,ink,weight=1)
        type_at(x+490,165,f'{contrast:.0%} contrast in mist',21,rust,'r')
        for j,img in enumerate(compare(s,(240,988),dist,contrast,aa=3)):
            sheet.paste(img,(x+250*j,199))
            type_at(x+120+250*j,1216,names[j],21,ink,'m')
    for x,end,title,right in [(40,780,names[0],'110 triangles'),(805,1295,names[1],'44 triangles'),(1320,1560,'3 m','Clear air')]:
        rule(x,end,1272)
        type_at(x,1312,title,29,ink,weight=1)
        type_at(end,1314,right,18,soft,'r')
    studies=[(40,n,0,0,'Front'),(290,n,73,0,'Right side'),(540,n,-28,-35,'From below'),
             (805,f,0,0,'Front'),(1055,f,-43,6,'Three-quarter')]
    for x,m,a,b,lab in studies:
        sheet.paste(portrait(m,(240,480),a,b,2.13 if b else 2.0),(x,1350))
        type_at(x+120,1848,lab,18,soft,'m')
    sheet.paste(compare(s,(240,480),3,1,aa=3)[0],(1320,1350))
    type_at(1440,1848,'sw-holes',18,soft,'m')
    for j,(eye,center,title) in enumerate([
                ((-.265,1.365,.6),(-.165,1.112,.075),'Recessed tread'),
                ((.05,.562,.595),(.169,.662,.075),'Lower lip')]):
        x=40+j*765
        cam=Camera((755,196),eye,center,fov=28,aa=3)
        for col in [-2,2]:
            cam.shapes(cliff,(col,0,-.19))
        cam.shapes(n)
        sheet.paste(cam.finish(),(x,1890))
        type_at(x,2112,title,19,ink)
        type_at(x+755,2112,'0.5 m',18,soft,'r')
    sheet.save(out/'sheet.png')

if __name__=='__main__':publication()
