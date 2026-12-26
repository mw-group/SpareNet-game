"""Unlit orthographic film printer. Uses the actual embedded JPEG and GLB channels."""
from asset import *
from PIL import Image,ImageDraw,ImageFont
import io
from functools import lru_cache
@lru_cache(None)
def texture(a):return np.asarray(Image.open(io.BytesIO(a.jpg)).convert('RGB'))
def scan(img,zbuf,p,mesh,tex):
    H,W=img.shape[:2]
    tr=mesh['F']; T=p[tr]
    low=np.maximum(np.ceil(T[:,:,:2].min(1)).astype(int),0)
    size=np.minimum(np.floor(T[:,:,:2].max(1)).astype(int),[W-1,H-1])-low+1
    size=np.maximum(size,0)
    N=size[:,0]*size[:,1];tri=np.repeat(np.arange(len(tr)),N)
    offset=np.arange(len(tri))-(N.cumsum()-N)[tri]
    x=low[tri,0]+offset%size[tri,0];y=low[tri,1]+offset//size[tri,0]
    A,B,D=T.transpose(1,2,0)
    B=B-A;D=D-A
    det=B[0]*D[1]-B[1]*D[0]
    u=x-A[0,tri];w=y-A[1,tri]
    d=det[tri]+1e-12
    s=(u*D[1,tri]-w*D[0,tri])/d;t=(w*B[0,tri]-u*B[1,tri])/d
    ok=(s>=0)&(t>=0)&(t+s<=1)
    x,y,s,t,tri=[a[ok] for a in (x,y,s,t,tri)]
    z=A[2,tri]+s*B[2,tri]+t*D[2,tri]
    np.maximum.at(zbuf,(y,x),z)
    ok=z==zbuf[y,x]
    x,y,s,t,tri=[a[ok] for a in (x,y,s,t,tri)]
    U,V,Q=mesh['U'][tr].transpose(1,0,2)
    uv=(U[tri]+s[:,None]*(V-U)[tri]+t[:,None]*(Q-U)[tri])*tex.shape[1::-1]-.5
    ij=np.floor(uv).astype(int);a,b=(uv-ij).T
    i,j=ij.T;i=np.clip(i,0,tex.shape[1]-2);j=np.clip(j,0,tex.shape[0]-2)
    img[y,x]=mix(mix(tex[j,i],tex[j,i+1],a[:,None]),mix(tex[j+1,i],tex[j+1,i+1],a[:,None]),b[:,None])
def scene(a,n,t,weapon=None):
    f=a.pose(n,t)
    items=[(skin(m,f),m,texture(a)) for m in a.meshes]
    if weapon and (n!='casting-spike-heavy' or t<.42 or t>=.86):
        m=weapon.meshes[0];items.append((mount(m,f),m,texture(weapon)))
    return items
def view(items,az,el=6):
    cam=yaw(az)@pitch(-el)@Y
    x=unit(np.cross(Z,cam))
    R=np.array([x,np.cross(x,cam),cam]).T
    return [(p@R,m,tex) for p,m,tex in items]
def render(items,width,height,scale=None,bg=(216,223,225),aa=2,ground=10,shift=None):
    p=np.concatenate([a[0] for a in items]);lo=p.min(0);hi=p.max(0)
    if scale is None:scale=min((width-9)/(hi[0]-lo[0]),(height-12)/(hi[1]-lo[1]))
    mid=(hi[0]+lo[0])*.5 if shift is None else shift
    y0=height-ground-max(0,hi[1])*scale
    if y0+scale*lo[1]<2:y0=2-scale*lo[1]
    img=np.empty((height*aa,width*aa,3),'uint8');img[:]=bg
    z=np.full(img.shape[:2],-1e6)
    for p,m,tex in items:
        pts=p*[aa*scale,aa*scale,1]+[aa*(width*.5-mid*scale),aa*y0,0]
        scan(img,z,pts,m,tex)
    return Image.fromarray(img).resize((width,height),Image.Resampling.LANCZOS)
def refs():
    panel=Image.new('RGB',(1440,8*170),(216,223,225));draw=ImageDraw.Draw(panel)
    y=0
    for src in ('body','moves-sword','moves-great'):
        a=Asset('refs/sw-'+src+'.glb')
        weapon=Asset('refs/sw-minutehand.glb') if src=='moves-great' else None
        for n,(ts,_) in a.clips.items():
            if src!='body' and 'heavy' not in n:continue
            for j,t in enumerate(np.linspace(0,ts[-1],12)):
                panel.paste(render(view(scene(a,n,t,weapon),120 if n not in ('heavy','great-heavy') else 85),120,150,aa=1),(120*j,y+16))
            draw.text((10,y),src+'  /  '+n,fill='#20313c')
            y+=170
    panel.save('tmp/refs.png')

from choreo import clips,weapons
def actions(a,i,angles=(90,0,143),width=200,height=290,aa=2):
    n,d=list(clips.items())[i]
    weapon=Asset('refs/sw-'+weapons[i]+'.glb')
    bg=(214,222,224)
    im=Image.new('RGB',(width*12,len(angles)*height),bg)
    draw=ImageDraw.Draw(im)
    for j,t in enumerate(np.linspace(0,d,12)):
        items=scene(a,n,t,weapon)
        for k,az in enumerate(angles):
            vs=view(items,az,5 if az!=143 else 12)
            pic=render(vs,width,height-18,bg=bg,aa=aa)
            im.paste(pic,(j*width,k*height+16))
            draw.text((j*width+7,k*height+2),'%05.3f s'%t,fill='#415763',font=ImageFont.load_default(12))
    return im
def strips(a):
    for i in range(3):
        im=actions(a,i)
        im.save('tmp/action%d.png'%i)
        im.resize((1740,631),Image.Resampling.LANCZOS).save('tmp/small%d.png'%i)
if __name__=='__main__':strips(Asset('out/sw-own-first.glb'))
