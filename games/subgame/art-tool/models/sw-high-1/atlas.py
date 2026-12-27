"""Trim layout in top-left pixel coordinates. All colour comes from the five paintings.
Bake contact bands, polished zones and the cylindrical unwrap into the trims."""
import bpy, numpy as np
from pathlib import Path
A=np.zeros((1024,1024,3),np.float32)
clips={}
def load(n):
    im=bpy.data.images.load(str(Path('paint/'+n+'.png').resolve()))
    im.colorspace_settings.name='Non-Color'
    p=np.empty(im.size[0]*im.size[1]*4,np.float32)
    im.pixels.foreach_get(p)
    return p.reshape(im.size[1],im.size[0],4)[::-1,:,:3]*255
def sample(im,u,v):
    x=np.clip(u,0,im.shape[1]-1.001)
    y=np.clip(v,0,im.shape[0]-1.001)
    i,j=x.astype(int),y.astype(int)
    f=(x-i)[...,None];g=(y-j)[...,None]
    return ((1-f)*im[j,i]+f*im[j,i+1])*(1-g)+((1-f)*im[j+1,i]+f*im[j+1,i+1])*g
def grade(p,mid,c=1,warm=.75):
    y=p.mean(-1,keepdims=True)
    return (y-y.mean())*c+mid+warm*(p-y)
def mix(p,q,w):
    return p+(q-p)*np.clip(w,0,1)[...,None]
def put(name,x,y,w,h,fn):
    # Two subpixel samples on each axis before reduction. Extend border colours for mipmaps.
    w-=8;h-=8
    v,u=np.mgrid[0:h*2,0:w*2].astype('f')
    arr=fn((u+.5)/(w*2),(v+.5)/(h*2))
    arr=arr.reshape(h,2,w,2,3).mean((1,3))
    A[y:y+h+8,x:x+w+8]=np.pad(arr,((4,4),(4,4),(0,0)),mode='edge')
    clips[name]=(x+4.5,y+4.5,w-1,h-1)
def save():
    im=bpy.data.images.new('set',width=1024,height=1024,alpha=False)
    col=np.ones((1024,1024,4),np.float32)
    col[:,:,:3]=np.clip(A[::-1],(29,27,25),(249,246,243))/255
    im.pixels.foreach_set(col.ravel())
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(col.ravel())
    sc=bpy.context.scene
    sc.view_settings.view_transform='Raw'
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=97
    im.save_render(str(Path('paint/set.jpg').resolve()),scene=sc)
def build():
    wo,st,ir,fi,bo=map(load,('wood','stone','iron','fibre','boards'))
    def door(u,v,front):
        xx=u*1254
        if not front: xx=np.where(u>.75,1253-xx,xx)
        p=sample(bo,xx,1+v*1003)
        g=p.mean(-1)
        w=(g-140)/255
        q=grade(p,126,1.11,.64)
        if front:
            polish=np.exp(-((u-.867)/.117)**2-((v-.197)/.118)**2)
            q=mix(q,230,polish*(.67+w)*np.clip((g-104)/45,0,1))
            q=mix(q,grade(p,131,1.32,.56),((xx>1143)&(v>.107)&(v<.297))|((xx>986)&(v>.18)&(v<.228)))
        return q
    put('leaf',0,0,272,412,lambda u,v:door(u,v,True))
    put('plain',272,0,272,412,lambda u,v:door(u,v,False))
    def rail(u,v):
        # Use the upper part alone for the coping and the lower part for either ashlar.
        t=.19
        block=sample(st,u*1252,2+(v-t)/(1-t)*692)
        cap=sample(st,3+1247*u,695+np.minimum(v/t*236,236))
        tooth=(block.mean(-1)-211)/3400
        p=grade(block,205,1.16,.56)
        p-=np.exp(-np.maximum(v-t+tooth,0)*24)[...,None]*42
        p-=np.exp(-np.maximum(1-v,0)*31)[...,None]*23
        q=grade(cap,208,1.34,.55) - (cap[v<t].mean()-cap.mean())*1.34
        q-=np.exp(-np.maximum(t-v,0)*46)[...,None]*48
        return np.where((v<t)[...,None],q,p)
    put('rail',544,0,480,264,rail)
    put('cap',544,264,480,68,lambda u,v:grade(sample(st,8+1236*u,698+231*v),223,1.1,.54))
    def sill(u,v):
        b=sample(wo,u*1252,745+170*v)
        s=grade(b,127,1.15,.63)
        worn=np.exp(-((u-.5)/.216)**2)
        return mix(s,grade(sample(wo,u*1252,382+186*v),211,1,.66),worn*(.91+(b.mean(-1)-120)/250))
    put('sill',544,332,480,80,sill)
    def drum(u,v):
        # Fourteen courses across the spindle, continuous spacing across the UV join.
        # Drum axis is V and U is arc length from the bottom.
        k=(v*14).astype(int)
        y=v*14-k
        cut=np.array([2,107,210,316,418])
        j=k%4
        yy=cut[j]+y*(cut[j+1]-cut[j])
        x=(u*3.0+.117*k)%1
        p=sample(fi,42+1150*x,yy)
        b=grade(p,177,1.12,.82)
        depth=np.exp(-np.minimum(v,1-v)*38)*48+np.maximum(0,np.cos(u*np.pi*2))*19
        return b-depth[...,None]-np.exp(-((v-.89)/.085)**2-((u-.25)/.046)**2)[...,None]*55
    put('drum',0,412,544,280,drum)
    def wicker(u,v):
        # Six willow uprights, wrapped four times. Include the bindings
        # and inset shadow so the far basket reuses the courses unchanged.
        t=(v-.282)/.718
        raw=sample(fi,43+585*u,422+np.clip(t,0,1)*405)
        body=grade(raw,158,1.08,.8)
        body-=(np.exp(-np.abs(t)*7)*32+np.exp((t-1)*9)*24)[...,None]
        rim=sample(fi,4+u*1022,106+105*np.clip((v% .153)/.127,0,1))
        braid=grade(rim,171,1.12,.75)
        gap=sample(ir,8+u*1134,879+40*v)
        braid=mix(braid,grade(gap,86,1,.58),((v>.095)&(v<.191)).astype('f'))
        return np.where((v<.282)[...,None],braid,body)
    put('weave',544,412,218,212,wicker)
    put('line',762,412,50,212,lambda u,v:grade(sample(fi,11+1197*v,106+105*u),131,1.24,.71))
    def back(u,v):
        p=door(v,u,False)
        for mid in (.192,.832):
            t=(u-mid)*2.5
            wood=grade(sample(wo,v*1252,1087+158*np.clip(t/.18+.5,0,1)),106,1.15,.72)
            p=np.where((abs(t)<.095)[...,None],wood,p)
        return p
    put('rear',812,412,212,280,lambda u,v:back(v,u))
    put('linen',544,624,268,68,lambda u,v:grade(sample(fi,u*1250,839+256*v),216,1.15,.6))
    def plate(u,v):
        p=grade(sample(ir,u*622+3,3+v*620),113,1.25,.81)
        r=((u-.5)**2+(v-.5)**2)
        return p-np.exp(-r*25)[...,None]*50
    put('plate',0,692,176,196,plate)
    def track(u,v):
        p=grade(sample(st,u*624+2,2+v*688),182,1.35,.6)
        b=sample(wo,8+1228*v,2+731*u)
        scar=grade(sample(st,10+1222*v,941+u*300),244,.7,.58)
        mask=np.exp(-((u-.5)/(.122+v*.274))**4)
        return mix(p,scar,mask*(.995+(b.mean(-1)-180)/170))
    put('track',176,692,176,196,track)
    def lid(u,v):
        p=sample(fi,45+1144*u,423+(v*2.5%1)*405)
        return grade(p,175,1.13,.83)-np.maximum(0,np.hypot(u-.5,v-.5)-.41)[...,None]*370
    put('lid',352,692,184,196,lid)
    def wheel(u,v):
        p=sample(bo,u*934,996*v)
        r=np.hypot(u-.5,v-.5)
        a=np.arctan2(v-.5,u-.5)
        wood=grade(p,122,1.17,.67)
        rim=grade(sample(wo,1252*(a/np.pi*2%1),745+170*np.clip((.5-r)*15,0,1)),106,1.1,.6)
        return mix(wood,rim,(r-.425)*520)-np.exp(-r*r*28)[...,None]*46
    put('flange',536,692,196,196,wheel)
    def beam(u,v,i):
        y=[741,913,1087][i]
        b=sample(wo,u*1252,y+164*v)
        grain=sample(bo,320+298*v,990*u)
        return grade(b*.61+grain*.39,[125,94,111][i],1.35,.64)
    for i in range(3):put(['beam','shade','oak'][i],732,692+66*i,292,[66,66,64][i],lambda u,v:beam(u,v,i))
    def strap(u,v,i):
        p=sample(ir,4+1245*u,[625,780,1094][i]+155*v)
        return grade(p,[100,96,141][i],1.28,.79)-((i==1)*np.maximum(v-.68,0)*128)[...,None]
    for i in range(3):put(['stud','iron','silver'][i],0,888+45*i,360,[45,45,46][i],lambda u,v:strap(u,v,i))
    put('brush',360,888,304,61,lambda u,v:grade(sample(bo,u*1252,999+v*252),155,1.07,.67))
    put('round',360,949,304,75,lambda u,v:grade(sample(ir,635+u*600,39+v*545),108,1.46,.66))
    put('rope',664,888,360,46,lambda u,v:grade(sample(fi,4+u*1240,106+105*v),174,1.2,.84))
    put('bare',664,934,360,90,lambda u,v:grade(sample(wo,2+1248*u,378+v*195),156,1.36,.68))
    save()
