"""Unlit, supersampled glTF proofing. Renders final buffers and the reference skin.
Run with normal Python after export for the comparison sheet.
"""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from rig import GLB
import io,sys
from math import sin,cos,radians

def part(name,v,uv,tri,texture):return (name,v,uv,tri,texture)
def gltfparts(g):
    tex=np.asarray(Image.open(io.BytesIO(g.texture())).convert('RGB'),np.float32)
    return [part(*p,tex) for p in g.parts()]
def local():
    from forms import patterns
    sets=[]
    for ms in patterns():
        tex=np.asarray(Image.open('tmp/'+ms[0].name+'.jpg'),np.float32)
        parts=[]
        for m in ms:
            ids=np.array([t[0] for t in m.tri]).ravel()
            v=np.array(m.xyz)[ids]*.001
            uv=np.vstack([t[1] for t in m.tri])/512
            parts.append(part(m.name,v,uv,np.arange(len(ids)).reshape(-1,3),tex))
        sets.append(parts)
    return sets
def exported():
    return [gltfparts(GLB('out/sw-'+name+'.glb')) for name in ('mold','slab')]
def hero_with(g,parts,clip='guard',t=.63):
    M=g.pose(clip,t).M
    origin=M['gripL'][:3,3]
    basis=M['foreL'][:3,:3]
    T=np.array([-basis[:,1],basis[:,0],basis[:,2]])
    return gltfparts(g)+[(name,v@T+origin,uv,tri,tex) for name,v,uv,tri,tex in parts]
def view(yaw,tilt):
    a,b=radians(yaw),radians(tilt)
    return np.array([[cos(a),0,-sin(a)],[sin(a)*sin(b),-cos(b),cos(a)*sin(b)],[sin(a)*cos(b),sin(b),cos(a)*cos(b)]]).T

def draw(canvas,parts,box,ppm,yaw=0,tilt=0,center=None,ss=2,fit=False):
    x0,y0,w,h=box
    W=w*ss; H=h*ss
    zbuf=np.full((H,W),-10.,np.float32)
    rgb=np.zeros((H,W,4),np.uint8)
    proj=view(yaw,tilt)
    pos=np.concatenate([v for name,v,*_ in parts])
    if center is None:
        q=pos@proj
        target=(q.max(0)+q.min(0))*.5
        if fit:ppm=min(ppm,(w-6)/np.ptp(q[:,0]),(h-6)/np.ptp(q[:,1]))
    else:target=np.array(center)@proj
    for name,v,uv,tri,tex in parts:
        q=v@proj-target
        q[:,:2]=q[:,:2]*(ss*ppm)+[W*.5,H*.5]
        abc=q[tri.astype(int)]
        lows=np.maximum(np.floor(abc[:,:,:2].min(1)).astype(int),0)
        highs=np.minimum(np.ceil(abc[:,:,:2].max(1)).astype(int),(W,H))
        th,tw=tex.shape[:2]
        texel=uv.astype(float)*[tw,th]-.5
        for k,(a,b,c) in enumerate(abc):
            xmin,ymin=lows[k]
            xmax,ymax=highs[k]
            if xmax<=xmin or ymax<=ymin:continue
            i,j,l=b-a
            m,n,r=c-a
            det=i*n-j*m
            if abs(det)<1.e-8:continue
            if det>0 and name not in ['shield','part-head','part-body','part-hands','part-legs','sword']:continue
            X=np.arange(xmin,xmax)[None,:]+(.5-a[0])
            Y=np.arange(ymin,ymax)[:,None]+(.5-a[1])
            f=(X*n-Y*m)/det
            g=(Y*i-X*j)/det
            zz=a[2]+f*l+g*r
            yy,xx=np.nonzero((f>=-1e-7)&(g>=-1e-7)&(f+g<=1.0000001)&(zz>zbuf[ymin:ymax,xmin:xmax]))
            if not len(xx):continue
            d,e,h2=texel[tri[k]]
            px,py=d[:,None]+(e-d)[:,None]*f[yy,xx]+(h2-d)[:,None]*g[yy,xx]
            dep=zz[yy,xx]
            yy+=ymin;xx+=xmin
            zbuf[yy,xx]=dep
            px=px.clip(0,tw-1.001);py=py.clip(0,th-1.001)
            tx,ty=px.astype(int),py.astype(int)
            dx=(px-tx)[:,None];dy=(py-ty)[:,None]
            c0=tex[ty,tx]*(1-dx)+tex[ty,tx+1]*dx
            c1=tex[ty+1,tx]*(1-dx)+tex[ty+1,tx+1]*dx
            rgb[yy,xx,:3]=(c0+(c1-c0)*dy+.5).astype('uint8')
            rgb[yy,xx,3]=255
    tile=Image.fromarray(rgb)
    if ss>1:tile=tile.resize((w,h),Image.Resampling.LANCZOS)
    canvas.paste(tile,(x0,y0),tile.getchannel('A'))

def angles(sets):
    im=Image.new('RGB',(1800,1470),'#898782')
    dr=ImageDraw.Draw(im)
    for i,parts in enumerate(sets):
        y=i*735
        scale=(644,482)[i]
        for j,(yaw,angle) in enumerate([(0,0),(38,18),(91,0),(137,18),(180,0)]):
            w=[420,380,200,380,420][j]
            x=[0,420,800,1000,1380][j]
            draw(im,parts[:1],(x,y,w,420),scale,yaw,angle,ss=2)
        for j,(yaw,angle) in enumerate([(-38,-8),(-90,8),(-130,-16),(12,36),(0,0),(180,0)]):
            x=300*j
            dr.rectangle((x,y+420,x+299,y+734),['#191816','#191816','#191816','#e6e2da','#e6e2da','#e6e2da'][j])
            draw(im,parts,(x,y+420,300,315),scale*.725,yaw,angle,ss=2)
    im.save('tmp/angles.png')
def hands(sets):
    g=GLB('refs/sw-hero.glb')
    im=Image.new('RGB',(1600,990),'#a8a49e')
    for i,parts in enumerate(sets):
        for j,(clip,t,yaw,tilt) in enumerate([('guard',.64,-14,5),('ready',.3,52,-5),('guard',.6,83,6),('guard',.62,141,6),('parry',.62,21,7)]):
            model=hero_with(g,parts[:1],clip,t)
            draw(im,model,(j*320,i*495,320,495),248,yaw,tilt,ss=2)
    im.save('tmp/hands.png')

if __name__=='__main__':
    sets=local() if 'local' in sys.argv else exported()
    if 'sheet' in sys.argv:
        from sheet import sheet
        sheet(sets)
    if 'angles' in sys.argv:angles(sets)
    if 'hands' in sys.argv:hands(sets)
