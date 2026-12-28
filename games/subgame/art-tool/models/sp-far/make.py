"""Hearthvale. Rebuild with node blender.mjs make.py, from the six RGB plates in paint/."""
import sys, os, math, random, struct, json
from pathlib import Path
from math import pi, sin, cos, radians, exp, sqrt
import bpy, numpy as np
from mathutils import Vector, Matrix, geometry
HERE=Path(__file__).resolve().parent
os.chdir(HERE)
OUT=HERE/'out'
TMP=HERE/'tmp'
for p in [OUT,TMP]: p.mkdir(exist_ok=True)
ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('Hearthvale',bpy.app.version,ARGS,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.view_settings.view_transform='Standard'
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.render.resolution_percentage=100
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=1
def tolin(x):
    a=np.clip(np.array(x,dtype=np.float32)/255,0,1)
    return np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
def srgb(x):
    return 255*np.where(x<.0031308,12.92*x,1.055*np.maximum(x,0)**(1/2.4)-.055)
def read(path,raw=True):
    im=bpy.data.images.load(str(path),check_existing=False)
    if raw: im.colorspace_settings.name='Non-Color'
    w,h=im.size
    a=np.empty(w*h*4,dtype=np.float32)
    im.pixels.foreach_get(a)
    a=a.reshape(h,w,4)[::-1].copy()
    bpy.data.images.remove(im)
    if raw:return a[:,:,:3]*255
    a[:,:,:3]=tolin(a[:,:,:3]*255)
    return a
def paint(name): return read(HERE/'paint'/(name+'.png'))
def save(rgb,path):
    h,w=rgb.shape[:2]
    pic=bpy.data.images.new('page',width=w,height=h,alpha=False,float_buffer=True)
    pixels=np.ones((h,w,4),np.float32)
    pixels[:,:,:3]=tolin(rgb[::-1,:,:3])
    pic.pixels.foreach_set(pixels.ravel())
    ss=sc.render.image_settings
    jpg=str(path).endswith('jpg')
    ss.file_format='JPEG' if jpg else 'PNG'
    ss.color_mode='RGB'
    ss.quality=98
    sc.render.dither_intensity=0
    pic.save_render(str(path),scene=sc)
    bpy.data.images.remove(pic)
    ss.file_format='PNG'
    ss.color_mode='RGBA'
def sat(x):return np.clip(x,0.,1.)
def smooth(x):return sat(x)**2*(3-2*sat(x))
def mix(a,b,t):
    return a+(np.asarray(b)-a)*np.asarray(t)[...,None]
def sample(pic,x,y):
    x=np.clip(x,0,pic.shape[1]-1.0001)
    y=np.clip(y,0,pic.shape[0]-1.0001)
    i=x.astype(int); j=y.astype(int)
    return mix(mix(pic[j,i],pic[j,i+1],x-i),mix(pic[j+1,i],pic[j+1,i+1],x-i),y-j)
def scale(pic,w,h):
    # Box-filtered, pixel-centred resampling in sRGB paint space
    sy=max(1,int(np.ceil(pic.shape[0]/h)))
    sx=max(1,int(np.ceil(pic.shape[1]/w)))
    xx=(np.arange(w*sx)+.5)*(pic.shape[1]/(w*sx))-.5
    yy=(np.arange(h*sy)+.5)*(pic.shape[0]/(h*sy))-.5
    return sample(pic,xx[None,:],yy[:,None]).reshape(h,sy,w,sx,3).mean((1,3))
def blur1(a,s):
    k=np.arange(-s*3,s*3+1)
    k=np.exp(-.5*(k/s)**2)
    return np.convolve(np.pad(a,3*s,mode='edge'),k/k.sum(),'valid')
N=1024
atlas=np.full((N,N,3),[243,207,202],np.float32)
rects={}
class Tile:
    def __init__(self,name,x,y,w,h,data,seam=False):
        self.xy=(x,y); self.wh=(w,h)
        for old in rects.values():
            ox,oy=old.xy;ow,oh=old.wh
            assert max(ox-x-w,x-ox-ow,oy-y-h,y-oy-oh)>=14
        rects[name]=self
        pad=7
        a=scale(data,w,h)
        if seam:
            # A few small glints on snowfields, baked at the target texel size.
            rng=np.random.default_rng(125 if name=='peaks' else 71)
            for _ in range(42):
                px=int(rng.integers(15,w-15));py=int(rng.integers(8,h-8))
                if a[py,px,0]<182:continue
                yy,xx=np.mgrid[-4:5,-4:5]
                r=rng.uniform(2.7,4.6)
                ray=np.sqrt(abs(xx)*1.45/r)+np.sqrt(abs(yy)/r)
                m=smooth((1.16-ray)*2.3)
                b=a[py-4:py+5,px-4:px+5]
                b[:]=mix(b,[255,248,210],m*rng.uniform(.61,.91))
            soft=sum(np.roll(a,offset,axis=axis) for offset in (-1,1) for axis in (0,1))*.25
            a[1:-1]=np.clip(a[1:-1]+.65*(a-soft)[1:-1],0,255)
            for i in range(4):
                mid=.5*(a[:,i]+a[:,-1-i])
                k=1-smooth(i/4.)
                a[:,i]=mix(a[:,i],mid,k)
                a[:,-1-i]=mix(a[:,-1-i],mid,k)
        a=np.pad(a,((pad,pad),(pad,pad),(0,0)),mode='edge')
        if seam:
            a[:,:pad]=a[:,-2*pad:-pad]
            a[:,-pad:]=a[:,pad:2*pad]
        atlas[y-pad:y+h+pad,x-pad:x+w+pad]=a
    def uv(self,u,v):
        x,y=self.xy;w,h=self.wh
        return ((x+.5+u*(w-1))/N,1-(y+.5+v*(h-1))/N)
    def __call__(self,coord): return self.uv(*coord)
class Skin:
    def __init__(self,name):
        self.name=name; self.v=[]; self.f=[]; self.uv=[]
    def vert(self,x,y,z):
        self.v.append((float(x),float(y),float(z)))
        return len(self.v)-1
    def tri(self,inds,uv):
        assert len(set(inds))==3
        self.f.append(tuple(inds)); self.uv.extend(uv)
    def patch(self,inds,uv,other=False):
        if other: inds=inds[1:]+inds[:1];uv=uv[1:]+uv[:1]
        for i in range(2,len(inds)):
            self.tri([inds[j] for j in (0,i-1,i)],[uv[j] for j in (0,i-1,i)])
    def construct(self,mat):
        print(self.name,len(self.f),'tri',len(self.v),'points')
        me=bpy.data.meshes.new(self.name)
        me.from_pydata(self.v,[],self.f)
        me.update()
        ob=bpy.data.objects.new(self.name,me)
        sc.collection.objects.link(ob)
        me.materials.append(mat)
        layer=me.uv_layers.new(name='Paint')
        layer.data.foreach_set('uv',np.asarray(self.uv,dtype=np.float32).ravel())
        for p in me.polygons: p.use_smooth=True
        me.update()
        return ob

def skyline(name):
    peaks=name=='peaks'
    radius,height=(160,45) if peaks else (80,14)
    src=paint('alps' if peaks else 'grove')
    mask=(src[:,:,0]>45)|(src[:,:,1]>70)|(src[:,:,2]>104)
    lo=np.argmax(mask,axis=0)
    hi=len(src)-1-np.argmax(mask[::-1],axis=0)
    print(name,src.shape,lo.min(),lo.max(),hi.min(),hi.max())
    w=len(lo); U=np.linspace(0,1,w)
    crest=blur1(hi-lo,6 if peaks else 11)
    edge=np.minimum(U,1-U)
    m=0.5*(crest[0]+crest[-1])
    crest=crest+(m-np.where(U<.5,crest[0],crest[-1]))*(1-smooth(edge/.053))
    crest=m+(crest-m)*smooth(edge/.025)
    crest=crest/crest.max()
    # A denser loop along the silhouette. Split at maxima of chord error.
    def profile(n,values):
        knots=[0,w-1]
        while len(knots)<n+1:
            choices=[]
            for a,b in zip(knots,knots[1:]):
                ix=np.arange(a+5,b-4)
                if not len(ix):continue
                t=(ix-a)/(b-a)
                error=np.abs(values[ix]-values[a]-(values[b]-values[a])*t)
                score=error+(.00000073 if peaks else .0000010)*(ix-a)*(b-ix)
                j=score.argmax()
                choices.append((score[j],ix[j]))
            knots.append(max(choices)[1]);knots.sort()
        return np.array(knots)
    mesh=Skin(name)
    layers=[]
    # The UV rows are a contour map. Reproject the paintings onto those
    # contours here, retaining resolution in the low passes of the range.
    for row,(count,t) in enumerate([(23,0),(33,.235),(43,.645),(73,1)]):
        raw=blur1(crest,[34,24,13,1][row])
        val=raw*t
        idx=profile(count,raw)
        if row==3:val[idx]=crest[idx]/max(crest[idx])
        val[-1]=val[0]
        layers.append((idx,val,t))
    # Sew together the two ends of the panorama in the neutral snow saddle
    x=np.arange(w)
    top=lo+3.
    depths=np.array([np.interp(x,idx,v[idx]) for idx,v,t in layers])
    vtex=np.array([0,.245,.643,1.])
    H=560 if peaks else 388
    v=np.linspace(1,0,H)[:,None]
    band=np.minimum(2,np.searchsorted(vtex[1:],v))
    t=(v-vtex[band])/(vtex[band+1]-vtex[band])
    heights=depths[band,x]*(1-t)+depths[band+1,x]*t
    # Only the last few strokes at the rim follow the local silhouette.
    # Keep the long lower swashes in a common projection.
    dist=heights*(hi-lo-3).max()
    rim=(hi-2-top)-depths[-1]*(hi-lo-3).max()
    y=np.maximum(top,(hi-2)-dist-rim*smooth((v-.81)/.19))
    # Spruce branches may expose tiny sky holes. Extend snow into them.
    col=np.arange(w)
    valid=(src[:,:,0]>65)|(src[:,:,1]>76)|(src[:,:,2]>109)
    nxt=np.where(valid,np.arange(len(src))[:,None],len(src)-1)
    nxt=np.minimum.accumulate(nxt[::-1],axis=0)[::-1]
    src=src[nxt,col]

    tex=sample(src,x[None,:],y)
    tex=mix(tex,tex[:,::-1],.5*(1-smooth(edge/.013))[None,:])
    # warm bounce at the contact line, atmospheric veil behind the treeline
    tex=mix(tex,[255,215,212],.055 if peaks else .018)
    tex=mix(tex,[253,211,209],.70*(1-smooth(v/.060)))
    tile=Tile(name,10,8 if peaks else 212,1004,190 if peaks else 148,tex,True)
    common={}
    for side in [-1,1]:
        rows=[]
        for j,(ids,values,t) in enumerate(layers):
            verts=[]
            for i in ids:
                u=U[i]; a=2*pi*u
                # banks tuck in at the tile edges, flare under the snow shelves
                arc=(u-.5)*pi*.5
                drift=.005*sin(4*a)+.003*sin(9*a)
                if side==-1:
                    d=[-.063-.050*crest[i]-.009*cos(5*a),-.042-.020*crest[i]+.005*sin(7*a),-.021-.009*crest[i]+.003*sin(6*a),0][j]
                else:d=[.046,.033+.002*cos(3*a),.016+.003*cos(7*a),0][j]
                r=radius*(1+d+drift*(.18+.82*t))
                if j==3 and i in common:k=common[i]
                else:
                    k=mesh.vert(r*sin(arc),r*cos(arc),-.1+(height+.10)*values[i])
                    if j==3:common[i]=k
                verts.append((u,k,tile.uv(u,1-vtex[j])))
            rows.append(verts)
        for low,high in zip(rows,rows[1:]):
            k=m=0
            while k<len(low)-1 or m<len(high)-1:
                A=low[k];B=high[m]
                if m==len(high)-1 or (k<len(low)-1 and low[k+1][0]-B[0]<high[m+1][0]-A[0]):
                    k+=1;C=low[k]
                else:
                    m+=1;C=high[m]
                tri=[A,C,B] if side==-1 else [B,C,A]
                mesh.tri([p[1] for p in tri],[p[2] for p in tri])
    return mesh

def main():
    skins=[skyline('peaks'),skyline('hills')]
    if 'land' not in ARGS:skins.append(hamlet())
    save(atlas,TMP/'Hearthvale.jpg')

    finish(skins)
    if len(skins)==3:notes(skins)

sys.path.insert(0,str(HERE))
exec((HERE/'detail.py').read_text())
exec((HERE/'village.py').read_text())
exec((HERE/'ground.py').read_text())
exec((HERE/'check.py').read_text())
exec((HERE/'deliver.py').read_text())
exec((HERE/'sheet.py').read_text())
exec((HERE/'finish.py').read_text())

if __name__=='__main__':main()
