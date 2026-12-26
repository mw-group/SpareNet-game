"""Bake the unlit albedo by mapping the painted elevations to surface charts."""
import numpy as np
import os
def fragments(p,w,h):
    # pixel centres to barycentric
    p=p[:,:2]-.5
    x0,y0=np.maximum(0,np.ceil(p.min(0))).astype(int)
    x1,y1=np.minimum((w-1,h-1),np.floor(p.max(0))).astype(int)
    if x0>x1 or y0>y1:return None
    (a,b),(c,d)=p[1:]-p[0]
    det=a*d-b*c
    if abs(det)<1e-6:return None
    X=np.arange(x0,x1+1)[None,:]-p[0,0];Y=np.arange(y0,y1+1)[:,None]-p[0,1]
    t=(d*X-c*Y)/det;v=(a*Y-b*X)/det
    i,j=np.where((t>=-1e-7)&(v>=-1e-7)&(t+v<=1.0000001))
    if not len(i):return None
    return i+y0,j+x0,np.stack([(1-t-v)[i,j],t[i,j],v[i,j]],1)
def sat(x):return np.clip(x,0,1)
def mix(a,b,t):return a+(b-a)*t
def sample(tex,x,y):
    x=np.clip(x,0,tex.shape[1]-1.001);y=np.clip(y,0,tex.shape[0]-1.001)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(tex[j,i],tex[j,i+1],x-i),mix(tex[j+1,i],tex[j+1,i+1],x-i),y-j)
def source(n):
    if 'bpy' in __import__('sys').modules:
        import bpy
        t=bpy.data.images.load(os.path.abspath(n+'.png'))
        t.colorspace_settings.name='Non-Color'
        p=np.empty(t.size[0]*t.size[1]*4,np.float32)
        t.pixels.foreach_get(p)
        return p.reshape(t.size[1],t.size[0],4)[::-1,:,:3].mean(2)*255
    from PIL import Image
    return np.asarray(Image.open(n+'.png').convert('L')).astype(float)
def paint(m,boards=None,scale=2):
    A=source('concept');B=source('head');D=source('wood')
    size=scale*1024
    out=np.full((size,size),-1,dtype='f')
    rnd=np.random.default_rng(102)
    noise=rnd.normal(size=(700,640))
    def dab(x,y):return sample(noise,x%638,y%698)
    for mesh in [m,boards]:
        if mesh is None:continue
        groups={}
        for uv,st,g in zip(mesh.uv,mesh.st,mesh.panel):
            r=fragments(uv*scale,size,size)
            if r is None:continue
            i,j,w=r
            groups.setdefault(g,[]).append((i,j,w@st))
        for (name,side),pack in groups.items():
            i,j,data=(np.concatenate(a) for a in zip(*pack))
            if mesh is boards:
                x,y,shade=data.T
                val=sample(D,x,y)*shade
                out[i,j]=val;continue
            x,y,xb,yb,rim,along,shade,finger,t,depth=data.T
            head=name=='face'; hand=name.startswith('hand')
            tex=B if head else A
            p=sample(tex,x,y);q=sample(tex,xb,yb)
            v=mix(.5*(p+q),q if side else p,sat(depth/16))
            if name.startswith('leg'):
                v=mix(v,49+8*dab(x*.06,y*.08),sat((v-110)/36)*sat(((729 if name=='legL' else 692)-y)/12))
            if name.startswith('sleeve'):
                v=mix(v,68+9*dab(x*.09,y*.04),sat((v-136)/39)*sat((255-y)/12))
            # Run the torn shirt down onto the trouser folds at the long corner.
            if name=='legL':
                soil=sample(A,386+8*np.sin(y*.05) if not side else 1145+8*np.sin(y*.05),y)
                hem=sat((y-586)/13)*sat((685-y)/12)*sat((x-391)/14)
                v=mix(v,soil*.87,hem*sat((v-82)/67))
            if hand:
                # ghost-white hands, dark hollows at the joint creases
                v=mix(v,(v-180)*1.48+190,sat((y-460)/65))
                f=abs(finger)
                v+=sat(t-1)*(15-48*f*f)
                v-=sat(t-1)*23*np.exp(-((t-2.67-.14*f)/.35)**2)
                v+=sat(t-1)*9*dab(x/7+y/18,y/6)
                v+=sat(t-1)*4*dab(x/2,y/3)
                v-=sat(t-1)*(14+28*f+6*dab(x/4,y/9))*np.exp(-((t-3.38+.16*f)/.44)**2)
                v+=sat(t-1)*(18*np.exp(-((t-3)/.21)**2)-20*np.exp(-((t-3.22)/.10)**2))
                if side:
                    v-=sat(1-f*1.2)*(47*np.exp(-((t-3.04)/.054)**2)+33*np.exp(-((t-3.91)/.048)**2))
                else:
                    # A hard, flaring squared nail and a chalk edge
                    grain=dab(x/2.5+finger*6,y/37)
                    line=np.minimum((t-4.03)*1.28,.85-.14*(5-t)-f)+grain*.043
                    line=np.minimum(line,(t-4.06)*1.29-.47*f**4)
                    v=mix(v,59+55*f+grain*18,sat((line+.12)*19)*sat((5.01-t)*25))
                    v=mix(v,155+74*(t-4)+31*sat(1-abs(finger+.4)*5)-32*f+17*grain,sat(25*line))
                    v=mix(v,244+9*grain-26*f*f,sat(33*(t-4.85+.048*grain)))
                    v-=sat((t-4.43)*3)*sat((grain-1.16)*2)*35
                    v-=sat((t-4.25)*11)*sat((5-t)*9)*sat((.071-abs(finger-.275+.16*(t-4)))*17)*34
            elif head:
                v=(v-100)*1.13+103
                if not side:
                    eye=np.minimum(abs(x-351),abs(x-560))
                    radius=np.sqrt(eye**2+(y-305)**2)
                    v=mix(v,31,sat((11-radius)/4))
                    v+=155*sat((6-np.hypot(np.minimum(abs(x-347),abs(x-556)),y-301))/1.5)
            else:
                v=(v-78)*1.14+67
                v-=7*sat((123-v)/43)
            v+=shade
            # Short skips of the edge-loaded brush. Width is measured across the roll.
            tooth=dab(along*.26,rim*.47+20)
            blot=dab(along*.043,2+rim*.105)
            br=dab(along*.019,45+rim*.052)
            band=15+2.4*blot+1.8*tooth+3.5*br
            cover=sat((band-rim)*.29)*sat((.65+br*.60+blot*.28+tooth*.13)*1.75)
            cover*=sat(1.25-rim/41)
            if head:cover*=sat((553-y)/38)
            # Keep the grazing brush off the centre of the narrow profile.
            cover*=sat((depth+.8*rim)/11+.11+.14*blot)
            skip=dab(along*.035+12*side,6+14*side)
            cover*=sat(.87+skip*1.12+.13*tooth)
            if head:
                cover*=.88
                cover=np.maximum(cover,sat((221-y)*.12)*sat(.8+br*.72))
            if name.startswith('sleeve'):
                # Continue the tendons over the UV cut at the wrist.
                xx=119-30*finger
                yy=473-9*finger-25*(1-t)
                wrist=sample(A,1529-xx if side else xx,yy)
                wrist=mix(wrist,(wrist-180)*1.48+190,sat((yy-460)/65))
                v=mix(v,wrist,sat((t-.26)*1.55))
            if name=='smock' and not side:
                cover=np.maximum(cover,sat((156-y)/32)*sat((abs(x-347)-51)/15)*sat((11-rim)/9)*sat(.89+br))
            if name=='smock':
                cover*=sat((149-y)/27)+sat((y-150)/43)
            if name.startswith('sleeve'):
                cover*=sat(.73+.82*dab(along*.051,14))
            if head:
                cover*=sat(.86+.67*dab(along*.041,13))
                cover=np.maximum(cover,sat((9-rim)/7)*sat((437-y)/55)*.50)
            v=mix(v,241+8*tooth,cover*sat(1.25-depth*.023))
            out[i,j]=np.clip(v,8,254)
    occ=np.mean(out[:size//2]>=0)
    print('character atlas coverage %.1f%%'%(occ*100))
    for step in range(6*scale):
        mask=out<0
        ii,jj=np.where(mask)
        for y,x in ((0,1),(1,0),(-1,0),(0,-1)):
            ni=(ii+y)%size;nj=(jj+x)%size
            keep=~mask[ni,nj]
            out[ii[keep],jj[keep]]=out[ni[keep],nj[keep]]
    out[out<0]=38
    return out.reshape(1024,scale,1024,scale).mean((1,3))
if __name__=='__main__':
    from carve import *
    from PIL import Image
    m=build().finalize();a=paint(m,globals().get('planks',lambda:None)(),2)
    Image.fromarray(a.astype('uint8')).save('tmp/atlas.jpg',quality=97)
