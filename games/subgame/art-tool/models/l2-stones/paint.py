"""Baker for the shared colour trims. All colour arithmetic here is in display values."""
import bpy,os
import numpy as np
from stone import slots
def read(path):
    im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    im.colorspace_settings.name='Non-Color'
    buf=np.empty(im.size[0]*im.size[1]*4,'f')
    im.pixels.foreach_get(buf)
    a=buf.reshape(im.size[1],im.size[0],4)[::-1,:,:3]*255
    bpy.data.images.remove(im)
    return a
def save(a,name,jpeg=False):
    scene=bpy.context.scene
    scene.view_settings.view_transform='Standard'
    s=scene.render.image_settings
    s.file_format='JPEG' if jpeg else 'PNG'
    s.quality=97;s.color_mode='RGB';s.color_depth='8'
    h,w=a.shape[:2]
    im=bpy.data.images.new('pigments',width=w,height=h,alpha=False,float_buffer=True)
    a=np.clip(a[::-1]/255,0,1)
    rgba=np.ones((h,w,4),np.float32)
    rgba[:,:,:3]=np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
    im.pixels.foreach_set(rgba.ravel())
    im.update();im.save_render(os.path.abspath(name),scene=scene)
    bpy.data.images.remove(im)
def down(a):
    return a.reshape(len(a)//2,2,a.shape[1]//2,2,-1).mean((1,3))
def sample(src,x,y):
    x=np.clip(x,0,src.shape[1]-1.001);y=np.clip(y,0,src.shape[0]-1.001)
    i=x.astype(int);j=y.astype(int)
    dx=(x-i)[...,None];dy=(y-j)[...,None]
    return (src[j,i]*(1-dx)+src[j,i+1]*dx)*(1-dy)+(src[j+1,i]*(1-dx)+src[j+1,i+1]*dx)*dy
def ramp(u,pts):
    return np.interp(u,*zip(*pts))[...,None]
def atlas():
    m,s,g,t=[read(f+'.png') for f in ('masonry','slate','moor','trim')]
    a=np.zeros((1024,1024,3),np.float32)+[81,66,77]
    def place(k,src=None,box=None,mul=1.,paint=None):
        l,b,r,d=slots[k]
        w=r-l-10;h=d-b-10
        if src is not None:
            x,y,x2,y2=box or (0,0,src.shape[1],src.shape[0])
            u,v=np.meshgrid((np.arange(w)+.5)/w,(np.arange(h)+.5)/h)
            C=sum(sample(src,x+(x2-x)*(u+du/w)-.5,y+(y2-y)*(v+dv/h)-.5) for du in [-.32,0,.32] for dv in [-.32,0,.32])/9
            C*=mul
            if paint:C=paint(C,u,v)
        else:C=mul
        a[b:d,l:r]=np.pad(C,((5,5),(5,5),(0,0)),mode='edge')
    cool=[.91,1.045,1.125]
    place('slate',s,mul=cool,paint=lambda c,u,v:c*ramp(v,[(0,1.15),(.04,1.07),(.35,1),(.78,.88),(.93,.7),(1,.61)]))
    place('flute',s,(860,50,160,1510),[.91,.98,1.03],lambda c,u,v:c*ramp(u,[(0,.41),(.055,.48),(.18,.71),(.25,.91),(.273,1.03),(.37,.90),(.62,.84),(.735,1.07),(.8,1.15),(.83,.92),(.95,.62),(1,.42)])*ramp(v,[(0,1.34),(.04,1.22),(.25,1),(.8,.9),(1,.68)]))
    place('wall',m,mul=[.94,1.06,1.12],paint=lambda c,u,v:c*ramp(v,[(0,.68),(.055,.86),(.24,1.01),(.65,1),(.9,.98),(1,.72)]))
    place('lip',t,(0,529,1536,719),[.91,1.08,1.15])
    def cap(c,u,v):
        rock=sample(s,100+u*862,57+v*351)*[1.1,1.21,1.28]
        d=((u*5)%1)
        f=ramp(d,[(0,.15),(.08,.62),(.3,.76),(.842,.68),(1,.05)])
        return (rock*f+c*(1-f))*ramp(d,[(0,.55),(.049,1.03),(.8,.99),(.954,.95),(1,.62)])
    place('paving',t,(0,531,1536,664),[1.12,1.25,1.23],cap)
    place('honey',t,(0,2,1536,189),[1,1.025,1.1])
    place('cobbles',g,(1,0,625,584),[.98,1.01,1.07],lambda c,u,v:c*ramp(u,[(0,.51),(.12,.87),(.41,1.06),(.76,1),(.96,.76),(1,.54)]))
    place('chips',g,(630,1,1253,625),[.92,1.07,1.16],lambda c,u,v:c*ramp(v,[(0,1.17),(.17,1.07),(.48,1),(.8,.83),(1,.68)]))
    def heather(c,u,v):
        # An irregular fringe where the heather grows into the scree.
        b=sample(g,632+u*609,6+v*610)*[.87,.98,1.08]
        w=np.sin(11*u+17*v)*.033+.025*np.cos(25*u-29*v)
        d=((u-.535)**2/.156+(v-.54)**2/.166)**.5+w
        alpha=np.clip((1.004-d)*5.45,0,1)[...,None]
        return (c*alpha+b*(1-alpha))*ramp(v,[(0,1.1),(.43,.98),(.8,.62),(1,.51)])
    place('foot',g,(629,813,973,1253),[.99,.94,1.14],heather)
    place('rib',t,(2,192,932,506),[.986,1.055,1.085])
    place('soffit',m,(924,96,466,810),[.7,.69,.81],lambda c,u,v:c*ramp(u,[(0,1.04),(.08,.87),(.4,.57),(.74,.62),(.96,.86),(1,.98)]))
    place('sods',g,(0,628,623,1254),[.92,.97,1.08],lambda c,u,v:c*ramp(v,[(0,1.06),(.41,1),(.8,.89),(1,.63)]))
    place('heath',g,(705,631,1130,836),[.88,.96,1],lambda c,u,v:c*ramp(v,[(0,1.13),(.4,1.08),(.79,1),(1,.86)]))
    def quoin(c,u,v):
        j=(4*v).astype(int)
        x=np.take([435,608,969,343],j)+u*np.take([293,414,345,342],j)
        y=np.take([0,338,457,702],j)+(4*v-j)*np.take([113,132,122,123],j)
        C=sample(m,x,y)
        return C*[.91,1.03,1.1]*ramp(u,[(0,.42),(.062,.84),(.18,1.09),(.66,.95),(.91,.77),(1,.37)])*ramp((4*v)%1,[(0,.63),(.12,1),(.74,1),(1,.62)])
    place('lid',t,(309,517,616,696),paint=quoin)
    return a
