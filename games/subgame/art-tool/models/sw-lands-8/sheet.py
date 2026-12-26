"""Small CPU rasterizer. The only inputs are the two decoded glTFs."""
from io import BytesIO
from math import radians,cos,sin
import numpy as np
from PIL import Image, ImageDraw, ImageFont

def unit(x):
    return x/np.linalg.norm(x)

def mips(data):
    # Colour texture mip levels are averaged in linear light.
    a=np.asarray(Image.open(BytesIO(data)).convert('RGB'),dtype=np.float32)/255
    levels=[np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)]
    while len(levels[-1])>1:
        t=levels[-1].reshape(len(levels[-1])//2,2,-1,2,3)
        levels.append(t.mean((1,3)))
    return levels

def sample(texture,uv,level):
    def bilinear(k):
        a=texture[k]
        px=uv*len(a)-.5
        i=np.floor(px).astype(int)
        s,t=(px-i).T[:,:,None]
        x,y=i.T%len(a)
        z,w=(i.T+1)%len(a)
        return (1-t)*(a[y,x]*(1-s)+a[y,z]*s)+t*(a[w,x]*(1-s)+a[w,z]*s)
    level=np.clip(level,0,len(texture)-1.01)
    k=int(level)
    u=level-k
    c=bilinear(k)
    if u>0: c=c*(1-u)+bilinear(k+1)*u
    return np.clip(np.where(c<.0031308,c*12.92,1.055*c**(1/2.4)-.055)*255+.5,0,255).astype('uint8')

def view(model,tex,size,az,el,*,range_m=None,zoom=1.,ss=3):
    p,uv,_,_=model
    w,h=np.array(size)*ss
    a,e=radians(az),radians(el)
    direction=np.array([cos(a),0,sin(a)])
    right=np.array([sin(a),0,-cos(a)])
    back=direction*cos(e)+np.array([0,sin(e),0])
    above=np.cross(back,right)
    basis=np.array([right,-above,-back]).T
    if range_m is None:
        center=(p.min((0,1))+p.max((0,1)))/2
        dist=1.55 if el!=90 else 500
        eye=center+dist*back
        v=(p-eye)@basis
        q=v[:,:,:2]/v[:,:,2:]
        f=zoom*min(np.array([w,h])/np.ptp(q,axis=(0,1)))
        shift=np.array([w,h])*.5-(q.max((0,1))+q.min((0,1)))*.5*f
    else:
        eye=direction*range_m+[0,2.4,0]
        f=ss*1410
        target=np.array([-.12,.065,.072])
        vc=(target-eye)@basis
        shift=np.array([w,h])*.5-vc[:2]*f/vc[2]
    def project(x):
        z=(np.asarray(x)-eye)@basis
        return z[...,:2]/z[...,2:]*f+shift,z[...,2]
    canvas=Image.new('RGB',(int(w),int(h)),'#b9b4a8')
    dr=ImageDraw.Draw(canvas)
    def joint(p,q,col,width):
        xy,depth=project([p,q])
        if depth.min()>.001:
            dr.line([tuple(x) for x in xy],fill=col,width=width)
    # Reference floor only. No shadows or lights on any model.
    for j in range(-24,25):
        x=j*.19+.052
        for i in range(-23,24):
            z=i*.24
            p0=(x,0,z)
            p1=(x,0,z+.24)
            pos,dep=project([p0,p1])
            if dep.min()<=0 or (pos.max(0)<-10).any() or (pos.min(0)>[w+10,h+10]).any():
                continue
            sw=max(1,round(f/dep.mean()*.00145))
            joint(p0,p1,'#999387',sw)
            joint((x+.0017,0,z),(x+.0017,0,z+.24),'#c6c0b4',max(1,sw//2))
        for z in np.arange(-5,5,1.33)+((j*7+1)%11)*.119:
            joint((x,0,z),(x+.19,0,z),'#a59f94',max(1,round(ss*.65)))
    buf=np.array(canvas)
    zbuf=np.full((h,w),-1.,np.float32)
    pos,depth=project(p)
    for tri,d,t in zip(pos,depth,uv):
        mat=np.array([tri[1]-tri[0],tri[2]-tri[0]])
        det=np.linalg.det(mat)
        if det>=-1e-8: continue
        x1,y1=np.maximum(np.floor(tri.min(0)).astype(int),0)
        x2,y2=np.minimum(np.ceil(tri.max(0)).astype(int),[w,h])
        if min(x2-x1,y2-y1)<1: continue
        y,x=np.mgrid[y1:y2,x1:x2]
        inv=np.linalg.inv(mat)
        dx,dy=x+.5-tri[0,0],y+.5-tri[0,1]
        b=dx*inv[0,0]+dy*inv[1,0]
        c=dx*inv[0,1]+dy*inv[1,1]
        a=1-b-c
        z=a/d[0]+b/d[1]+c/d[2]
        use=(a>=-1e-8)&(b>=-1e-8)&(c>=-1e-8)&(z>zbuf[y1:y2,x1:x2])
        if not np.any(use): continue
        x,y=x[use],y[use]
        zbuf[y,x]=z[use]
        coord=np.stack([a[use],b[use],c[use]],1)@(t/d[:,None])/z[use,None]
        deriv=inv@(t[1:]-t[:1])*len(tex[0])
        lod=np.log2(max(1e-4,np.sqrt(np.abs(np.linalg.det(deriv)))*ss*.82))
        buf[y,x]=sample(tex,coord,lod)
    return Image.fromarray(buf).resize(size,Image.Resampling.LANCZOS)

def make_sheet(new,old):
    atlas=mips(new[3])
    paper='#f1ede3'
    ink='#292621'
    muted='#6d675b'
    page=Image.new('RGB',(1600,1470),paper)
    draw=ImageDraw.Draw(page)
    def label(x,y,txt,size=19,fill=ink,spacing=0,align=False):
        f=ImageFont.load_default(size*3)
        width=int(f.getlength(txt)+len(txt)*spacing*3+20)
        layer=Image.new('L',(width,size*5))
        d=ImageDraw.Draw(layer)
        u=3
        for c in txt:
            d.text((u,0),c,font=f,fill=255)
            u+=f.getlength(c)+spacing*3
        layer=layer.crop(layer.getbbox())
        layer=layer.resize(tuple(round(v/3) for v in layer.size),Image.Resampling.LANCZOS)
        if align: x-=layer.width
        page.paste(fill,(x,y,x+layer.width,y+layer.height),layer)
    def pic(x,y,m,size,*args,**kwargs):
        page.paste(view(m,atlas,size,*args,**kwargs),(x,y))
    label(43,31,"THE KEEPERS' ROOM",16,muted,3)
    label(40,59,"sw-keepsakes",48,ink,-1)
    label(1560,76,"Lost round things",25,ink,0,True)
    pic(40,132,new,(949,643),-24,41,zoom=.84)
    pic(1001,132,new,(559,315),90,90,zoom=.88)
    pic(1001,459,new,(559,316),142,61,zoom=.86)
    label(60,151,'01    CLOSE',14,ink,1.4)
    label(1021,151,'02    PLAN',14,ink,1.4)
    label(1021,478,'03    REVERSE',14,ink,1.4)
    label(40,812,'First version',24)
    label(806,812,'Replacement',24)
    label(1560,817,'2.4 m eye height    /    unlit',18,muted,0,True)
    for j,dist in enumerate((3,7)):
        el=np.degrees(np.arctan2(2.4,dist))
        for i,m in enumerate([old,new]):
            x=40+766*i
            y=857+j*275
            pic(x,y,m,(754,263),-36,el,range_m=dist)
            label(x+20,y+19,str(dist)+' m',20)
    draw.line((40,1423,1560,1423),fill='#b7b0a2')
    label(40,1436,'Bowl   /   Yarn   /   Reel   /   Button   /   Marble   /   Pencil',16,muted)
    label(1560,1436,f'{len(new[0])} triangles     /     1 material     /     traces.jpg',16,muted,0,True)
    page.save('out/sheet.png')
