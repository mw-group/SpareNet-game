"""Unlit bilinear proof of the skinned glTF, using perspective-correct UVs."""
from geo import *
from asset import output
from motion import lengths
from PIL import Image,ImageDraw,ImageFont
from math import sin,cos,radians
from io import BytesIO
from functools import lru_cache
src=File(output)
tex=np.asarray(Image.open(BytesIO(src.view(0))).convert('RGB'))
clips={a['name']:np.array([skin(m,t) for t in src.frames(i)]) for i,a in enumerate(src.g['animations'])}
@lru_cache(maxsize=50)
def font(size):return ImageFont.load_default(size)
def xyz(P,angle,elev,target=(0,-150,800),dist=None):
    a,b=radians(angle),radians(elev)
    mat=np.array([[cos(a),sin(a),0],[sin(a)*sin(b),-cos(a)*sin(b),-cos(b)],[sin(a)*cos(b),-cos(a)*cos(b),sin(b)]])
    return (P-np.array(target))@mat.T
def projection(P,angle,elev,target=(0,-150,800),dist=None):
    xyzs=xyz(P,angle,elev,target)
    w=1 if not dist else dist/(dist-xyzs[...,2])
    return np.concatenate([xyzs[...,:2]*np.expand_dims(w,-1),xyzs[...,2:],np.broadcast_to(np.expand_dims(w,-1),xyzs.shape[:-1]+(1,))],axis=-1)
def draw(v,w,h,cx,cy,scale,aa=2,black=False):
    t=v[F].copy()
    t[:,:,:2]=((t[:,:,:2]-[cx,cy])*scale+[w/2,h/2])*aa
    tri=np.ascontiguousarray(np.concatenate([t[:,:,:3],uv,t[:,:,3:]],axis=2),dtype='d')
    depth=np.full((h*aa,w*aa),-1e6)
    pixels=np.zeros((h*aa,w*aa,4),np.uint8)
    geo.raster(w*aa,h*aa,len(t),ptr(tri),ptr(tex),ptr(depth),ptr(pixels))
    if black:pixels[:,:,:3]=0
    return Image.fromarray(pixels).resize((w,h),Image.Resampling.LANCZOS)
def project(poses,angle,elev=0,dist=None):
    return projection(np.concatenate([poses,np.broadcast_to(s.p,(len(poses),*s.p.shape))],axis=1),angle,elev,dist=dist)
def sequence(poses,w,h,angle=0,elev=0,dist=None,aa=2,black=False,follow=False,fill=.962):
    projected=project(poses,angle,elev,dist)
    lo=projected[:,:,:2].min(1);hi=projected[:,:,:2].max(1)
    x,y=(lo.min(0)+hi.max(0))/2
    dx,dy=hi.max(0)-lo.min(0)
    if follow:dx=(hi-lo)[:,0].max()
    scale=fill*min(w/dx,h/dy)
    return [draw(p,w,h,(lo[i,0]+hi[i,0])/2 if follow else x,y,scale,aa,black) for i,p in enumerate(projected)]
@lru_cache(maxsize=10)
def even(name):
    i=list(lengths).index(name)
    f=np.linspace(0,lengths[name],12)
    a=np.floor(f).astype(int);b=np.ceil(f).astype(int);u=(f-a)[:,None]
    channels={}
    for k,v in src.channels(i).items():
        va=v[a].astype(float);vb=v[b].astype(float)
        if k[1]=='rotation':
            th=np.arccos(np.clip((va*vb).sum(1,keepdims=True),-1,1))
            f0=(1-u)*np.sinc((1-u)*th/np.pi);f1=u*np.sinc(u*th/np.pi)
            channels[k]=va*f0+vb*f1
        else:channels[k]=(1-u)*va+u*vb
    return np.array([skin(m,t) for t in src.frames(i,channels)])
def sample(name):return np.linspace(0,lengths[name],12).round().astype(int)
def paste(im,img,x,y):
    im.paste(img,(int(x),int(y)),img)
def proof(names,views,label,w=208,h=344):
    im=Image.new('RGB',(12*w,len(names)*len(views)*(h+22)),'#e2dfd6');d=ImageDraw.Draw(im)
    y=0
    for name in names:
        t=sample(name)
        for tag,args in views:
            d.rectangle((0,y,im.width,y+21),fill='#242a2e')
            for j,z in enumerate(sequence(even(name),w,h,*args,aa=2)):
                paste(im,z,j*w,y+22)
                d.text((j*w+6,y+4),('%s   /   %s    '%(name,tag) if j==0 else '')+'%03d'%t[j],fill='#fcf4df',font=font(14))
            y+=h+22
    im.save('tmp/'+label+'.jpg',quality=94,subsampling=0)
def detail(name,frames,tag,views,width=213,height=355,follow=False):
    im=Image.new('RGB',(len(frames)*width,(height+22)*len(views)),'#dfdbd2');d=ImageDraw.Draw(im)
    for k,args in enumerate(views):
        for j,z in enumerate(sequence(clips[name][frames],width,height,*args,aa=3,follow=follow)):
            x=j*width;y=k*(height+22)
            paste(im,z,x,y+22)
            d.text((x+8,y+3),name+'  %03d'%frames[j],fill='#2a3034',font=font(15))
    im.save('tmp/'+tag+'.jpg',quality=95)
def gallery():
    hero=(10,23,3730)
    for name in lengths:proof([name],[('FRONT',(0,0)),('SIDE',(90,0)),('HERO',hero)],name,237 if name!='die' else 310,385)
    proof(list(lengths),[('HERO',hero)],'film',145,228)
    detail('call',[0,12,24,36,45,46,47,48,56,65,78,96],'breath',[(0,1),(-90,0),hero],178,383)
    detail('die',[32,43,48,53,57,60,61,63,72],'fall',[(-15,7),(-50,35)],275,285)
    groups=[('notice',8),('call',0),('call',44),('call',48),('call',116),('choke',24),('hurt',5),('open',66),('killed',24),('die',23)]
    V=np.array([clips[n][t] for n,t in groups])
    im=Image.new('RGB',(2150,1250),'#f6f4ef')
    for i,pars in enumerate([(0,1),(90,0),hero]):
        for j,a in enumerate(sequence(V,215,405,*pars,aa=2,black=True,follow=True)):
            paste(im,a,j*215,420*i)
    im.save('tmp/black.png')
if __name__=='__main__':gallery()
