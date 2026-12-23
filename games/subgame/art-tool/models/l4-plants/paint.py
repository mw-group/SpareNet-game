"""Colour bake. RGB values in this module are artist's sRGB swatches, 0..255."""
import bpy
import numpy as np
from math import tau
from shapes import RECT
from pathlib import Path
root=Path(__file__).resolve().parent

def bitmap(path):
    im=bpy.data.images.load(str(path), check_existing=False)
    im.colorspace_settings.name='Non-Color'
    a=np.empty(len(im.pixels),dtype=np.float32)
    im.pixels.foreach_get(a)
    rgb=a.reshape(im.size[1],im.size[0],4)[::-1,:,:3].copy()*255
    bpy.data.images.remove(im)
    return rgb

def write(a,path,jpg=False):
    h,w,c=a.shape
    im=bpy.data.images.new('Paint',width=w,height=h,alpha=(c==4),float_buffer=False)
    im.colorspace_settings.name='Non-Color'
    if c==3: a=np.concatenate([a,255*np.ones((h,w,1))],axis=2)
    im.pixels.foreach_set((np.clip(a[::-1],0,255)/255).astype('f').ravel())
    im.update()
    im.file_format='JPEG' if jpg else 'PNG'
    im.filepath_raw=str(path)
    im.save(quality=98)
    bpy.data.images.remove(im)

def lookup(a,u,v):
    h,w=a.shape[:2]
    x=np.clip(u*w-.5,0,w-1.001); y=np.clip(v*h-.5,0,h-1.001)
    i=x.astype('i'); j=y.astype('i')
    return mix(mix(a[j,i],a[j,i+1],x-i),mix(a[j+1,i],a[j+1,i+1],x-i),y-j)

def q(x):
    return np.asarray(x)[...,None]
def mix(a,b,t):
    return a*(1-q(t))+b*q(t)
def ramp(v,a,b):
    s=np.clip((v-a)/(b-a),0.,1.)
    return s*s*(3-2*s)
def bell(v,c,w):
    return np.exp(-((v-c)/w)**2)
def noise(x,y,seed=0):
    # Smooth, repeatable fields for brush ridges and pigment pooling.
    rnd=np.random.default_rng(seed).uniform(-1,1,(256,256))
    a=np.floor(x).astype('i'); b=np.floor(y).astype('i')
    u=ramp(x-a,0,1); v=ramp(y-b,0,1)
    return ((1-v)*((1-u)*rnd[b%256,a%256]+u*rnd[b%256,(a+1)%256])+
                  v*((1-u)*rnd[(b+1)%256,a%256]+u*rnd[(b+1)%256,(a+1)%256]))
def put(atlas,tag,fn,pad=5,aa=3):
    x,y,X,Y=RECT[tag]; w=X-x;h=Y-y
    # Supersample directly in each chart's pixel grid. Include the bleed.
    s,t=np.meshgrid(((np.arange((w+pad*2)*aa)+.5)/aa-pad)/w,((np.arange((h+pad*2)*aa)+.5)/aa-pad)/h)
    c=fn(s,t)
    atlas[y-pad:Y+pad,x-pad:X+pad]=c.reshape(h+pad*2,aa,w+pad*2,aa,3).mean(axis=(1,3))

def wood(s,t):
    t=np.clip(t,0,1)
    # Gently bowed grain, split and lifted along one edge.
    a=tau*s; lit=.5+.5*np.cos(a-2.15)
    x=s+.012*np.sin(t*10+np.sin(a*3)*1.6)+.004*np.cos(18*t+a*5)
    f=noise(x*256,t*28,1)
    grain=noise(x*64,t*6,13)
    coarse=noise(s*16,t*3,5)
    sweep=np.cos(12*tau*x+grain)
    stain=grain*15+coarse*13+sweep*8+f*6
    groove=ramp(sweep,-.72,-1)*ramp(noise(x*32,t*6),-.87,.48)
    edge=bell(np.sin(12*tau*x+grain),-.64,.21)*ramp(sweep,0,-.9)
    bark=mix([81,42,43],[172,85,41],lit)+q(stain+edge*23-groove*31)
    bark=mix([55,32,38],bark,ramp(t,.025,.58))
    bark=mix([33,28,37],bark,ramp(t,0,.18))
    frost=ramp(t,.708+.028*np.sin(a*5)+.013*coarse,.72+.027*np.sin(a*5)+.013*coarse)
    snow=mix([173,184,213],[241,245,250],ramp(t,.68,.755))
    return mix(bark,snow,frost)

def evergreen(tex,n,s,t):
    t=np.clip(t,0,1)
    crown=n==3
    # Top ring tapers into the wind, narrowing the cylindrical unwrap.
    if crown:
        m=np.interp(t,[.0,.10,.26,.59],[.25,.25,.12,0.])
        s=(s-m)/(1-2*m)
    a=s*tau
    sunshine=.5+.5*np.cos(a-2.22)
    u=s+[.131,-.244,.335,-.05][n]+.010*np.sin(a*3+n)+.008*np.sin(a*2-1.24*t+n)
    # Match corresponding arches at the two ends of the painted frieze.
    if n==0: u=(u*2)%1
    if n==1: u=(-u*2)%1
    if n==2: u=(u*2)%1
    if n==3: u=(-u)%1
    y=np.interp(t,[0,.47,.84,1] if not crown else [0,.59,.87,1],
                   [-.28,.400,.892,1.41] if not crown else [-.95,.407,.95,1.42])
    y=y+.032*np.cos(a*4+n*1.92)+.033*np.sin(a*7+n)*np.sin(t*5.4)
    tile=2012*u+58
    c=lookup(tex,tile/2172,y)
    c=mix(c,lookup(tex,(tile+2012)/2172,y),ramp(u,.023,0)*.5)
    c=mix(c,lookup(tex,(tile-2012)/2172,y),ramp(u,.977,1)*.5)
    amt=ramp(c[:,:,0],142,172)
    # Cool reflected light in the foliage, keep moss tips in the sun.
    green=c*np.array([.82,.96,1.09])+[-2,3,9]
    green+=(green-[59,88,87])*.18
    green=green*q(.76+.32*sunshine)
    # Split the sprays into groups of short angled bristles.
    sway=np.sin(tile*.019+n)*1.5
    hairs=noise(tile*.117+sway*t*12,16*t,8)
    shine=bell(green[:,:,1],115,31)
    green+=q(shine*(20*hairs+12*noise(tile*.049,t*14,n)))*[1,.89,.68]
    green=mix(green,[20,39,50],ramp(t,.765 if not crown else .81,.918)*.96)
    green=mix(green,[24,32,42] if n==0 else [29,54,66],ramp(t,.921,1))
    # Ivory at the shoulder, cool periwinkle turning into the shadow.
    snow=mix(c,[252,243,229],ramp(y,.105,-.015))
    snow+=q(1-sunshine)*[-47,-30,3]+[-5,2,14]
    snow+=q(ramp(y,.34,.69))*[-6,5,9]
    var=noise(64*s,t*17,13+n)
    speckle=3.1*noise(256*s,t*63,n)+3.7*var
    speckle+=noise(143*s+np.sin(a*5)*t*13,t*24,n)*3.8
    snow+=q(speckle*ramp(t,.12,.515) if crown else speckle)
    if not crown:
        arch=t+.033*np.sin(a*7+1+n)+.027*np.cos(a*4+n)+.014*var
        # In the tuck beneath each layer a few sprays fall across the following cap.
        k=[25,21,14][n]
        leaf=(s*k+.3*np.sin(a*5)+.16*np.cos(a*8)+.08*t)%1-.50
        tuft=.049+.035*np.sin(a*7+1+n)+.024*np.cos(a*4+n)
        tip=tuft+.046*np.sqrt(np.maximum(0,1-4*leaf**2))
        ao=ramp(arch,.445-.042*sunshine,-.002)
        snow=mix(snow,[116,129,180],ao*.92)
        snow=mix(snow,[55,65,105],ramp(t-tip,.115,-.032)*.70)
        hang=lookup(tex,(tile%2172)/2172,np.clip(.786+.145*(t+.099-tip)/.13,.78,.985))
        hang=(hang*[.71,.75,.83]+[4,4,9])*q(.85+.15*sunshine)
        hang=mix([29,54,66],hang,ramp(t,0,.075))
        hang+=q(6*bell(leaf,0,.24)*bell(t-tip,-.023,.07))
        snow=mix(snow,hang,ramp(t-tip,.006,-.007))
        snow=mix(snow,[29,54,66],ramp(t,.036,.001))
    else:
        # Lavender reflected colour under the hook.
        side=ramp(np.sin(a),-.47,-.93)
        snow=mix(snow,[147,150,185],side*bell(t,.24,.20)*.89)
        # The underside of the wind-curled crown shows a crescent of needles.
        fold=t+.024*np.sin(a*5)+.009*var
        hood=ramp(side,.11,.55)*ramp(fold,.392,.284)*ramp(t,.103,.166)
        frond=lookup(tex,(tile%2172)/2172,.76+.18*ramp(t,.118,.376))
        snow=mix(snow,frond*[.69,.8,.91]+[1,3,11],hood*.24)
        snow=mix(snow,[221,220,231],ramp(t,.084,.008))
        snow+=q(1.6*var*ramp(t,.09,.26))
    return mix(green,snow,amt)

def colour_base():
    a=np.zeros((512,512,3),'f')+[218,226,242]
    leaf=bitmap(root/'boughs.jpg')
    for n in range(4):
        put(a,'skirt'+str(n),lambda s,t:evergreen(leaf,n,s,t))
    put(a,'trunk',wood)
    return a

def far_bake(atlas,tree,lod):
    # Cast horizontal rays into the detailed fir, from the local azimuth
    # and actual height of every sample on the replacement shell.
    x,y,X,Y=RECT['lod']
    pf=np.asarray(lod.p); pn=np.asarray(tree.p)
    def bake(s,t):
        s=np.clip(s,0,1); height=np.zeros_like(t); azimuth=s*tau
        # Interpolate vertical position by triangle, angle continuously
        # across the seam. Replace exposed gaps with the closest needles.
        for f,uv in zip(lod.f,lod.uv):
            a,b,c=(np.array(uv)-[x,y])/[X-x,Y-y]
            inv=np.linalg.inv(np.column_stack([b-a,c-a]))
            col,row=s-a[0],t-a[1]
            wb=inv[0,0]*col+inv[0,1]*row
            wc=inv[1,0]*col+inv[1,1]*row
            wa=1-wb-wc
            inside=(np.minimum(np.minimum(wa,wb),wc)>=-1e-7)
            z=pf[list(f),2]
            height[inside]=(wa*z[0]+wb*z[1]+wc*z[2])[inside]
        coat=t<=.794
        height=np.where(coat,np.maximum(height,.863),np.minimum(height,.78))
        height=np.clip(height,-.398,5.74)
        shiftx=np.interp(height,[0,2.2,3.4,4.7,5.74],[0,-.05,.02,-.03,.06])
        shifty=np.interp(height,[0,2.2,3.4,4.7,5.74],[0,.04,.0,-.05,.015])
        dx,dy=-np.sin(azimuth),np.cos(azimuth)
        img=mix([57,35,32],[34,62,65],ramp(.94-t,.1,.15))
        rad=np.full_like(t,-1.)
        for ids,uv,tag in zip(tree.f,tree.uv,tree.islands):
            a,b,c=pn[list(ids)]
            top=max(a[2],b[2],c[2]); bot=min(a[2],b[2],c[2])
            ok=(height>=bot)&(height<=top)&(coat==(tag!='trunk'))
            if not ok.any():continue
            i,j=np.where(ok)
            edge1=b-a;edge2=c-a
            n=np.cross(edge1,edge2)
            ox,oy,oz=shiftx[i,j]-a[0],shifty[i,j]-a[1],height[i,j]-a[2]
            vx=dx[i,j];vy=dy[i,j]
            dist=-(ox*n[0]+oy*n[1]+oz*n[2])/(n[0]*vx+n[1]*vy+1e-12)
            mat=np.linalg.pinv(np.stack((edge1,edge2),axis=1))
            px,py=ox+dist*vx,oy+dist*vy
            u=mat[0,0]*px+mat[0,1]*py+mat[0,2]*oz
            v=mat[1,0]*px+mat[1,1]*py+mat[1,2]*oz
            good=(u>-.00001)&(v>-.00001)&(u+v<1.00001)&(dist>=0)&(dist>rad[i,j])
            i,j=i[good],j[good]
            if i.size==0: continue
            uv=np.asarray(uv)/512
            coord=uv[0]+q(u[good])*(uv[1]-uv[0])+q(v[good])*(uv[2]-uv[0])
            img[i,j]=lookup(atlas,coord[:,0],coord[:,1])
            rad[i,j]=dist[good]
        img=mix(img,[26,50,58],ramp(t,.756,.799)*ramp(t,.844,.82))
        img=mix(img,[239,244,250],ramp(t,.925,.93))
        img=mix(img,[235,234,242],ramp(t,.19,.078))
        return img
    put(atlas,'lod',bake,aa=3)

def blur(a,sigma):
    # Gaussian filter in texel units.
    shape=q if a.ndim==3 else lambda x:x
    spectrum=np.fft.rfft2(a,axes=(0,1))
    fx=np.fft.rfftfreq(a.shape[1])
    fy=np.fft.fftfreq(a.shape[0])
    weights=np.exp(-2*np.pi**2*sigma**2*(fx[None,:]**2+fy[:,None]**2))
    return np.fft.irfft2(spectrum*shape(weights),s=a.shape[:2],axes=(0,1))

def relief(form,tag,s,t):
    # Orthographic height field of the actual sculpt, for the snow footing.
    x,y,X,Y=RECT[tag]
    surface=np.full(s.shape,-.12)
    for f,uv,name in zip(form.f,form.uv,form.islands):
        if name!=tag:continue
        a,b,c=(np.array(uv)-[x,y])/[X-x,Y-y]
        m=np.linalg.inv(np.column_stack([b-a,c-a]))
        u=m[0,0]*(s-a[0])+m[0,1]*(t-a[1])
        v=m[1,0]*(s-a[0])+m[1,1]*(t-a[1])
        z0,z1,z2=[form.p[k][2] for k in f]
        surface=np.where((u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001),z0+u*(z1-z0)+v*(z2-z0),surface)
    return surface

def powder(s,t,form,tag):
    small=tag=='boot'
    surf=relief(form,tag,s,t)
    # Gradients of a smoothed positive relief describe the broad planes.
    height=.082 if small else .55
    h=blur(np.maximum(0,surf)/height,11 if small else 15)
    gy,gx=np.gradient(h)
    x=s; y=t
    if not small:
        # Wind-cut grooves and a second, smaller pillow at the foot.
        line=.655+.058*np.sin(10*x+1.4)-.28*(x-.49)**2+.013*np.cos(31*x+.3)
        end=.23+.074*np.sin(x*11)+.29*x
        mask=bell(x,.532,.204)
        other=bell(x,.777,.177)
        ridge=bell(y,line,.078)*mask
        hollow=bell(y,line+.077,.057)*mask
        back=bell(y,end,.118)*other
        wave=x*.63-y*.147+.121*np.sin(5*x-2.21)
        coarse=noise(17*x,11*y,37)
        brush=noise(35*x,48*(y-line)+1.78*coarse,27)
        raised=.27*ridge-.39*hollow+.25*back-.23*bell(y,end-.102,.073)*other
        raised+=.108*bell(y,.445+.11*np.sin(10*wave),.052)*bell(x,.31,.23)
        key=-40*gx+12*gy
        key+=.6*raised+.058*coarse+.038*brush
        value=.91*key+.30*h+.49
        lip=.695+.047*np.cos(12*x+.33)-1.8*(x-.43)**2+.005*brush+.01*coarse
        edge=bell(x,.45,.278)
        # Late light over the cornice, turning to a fine lilac shadow.
        shade=y-lip
        value+=edge*(.305*bell(shade,-.062,.117)-.54*bell(shade,.035,.034))
        value-=.30*bell(y,.36+.22*x+.033*np.cos(12*x),.059)*bell(x,.759,.101)
        # The smaller overlapping tongue runs out to the left.
        apron=.817+.043*np.cos(x*19)-2.19*(x-.319)**2+.004*brush
        value+=.31*bell(y,apron,.048)*bell(x,.347,.13)
        value-=.48*bell(y,.226+.15*(x-.35)+.034*np.sin(14*x),.033)*bell(x,.529,.226)
        value-=.18*bell(y,.397+.041*np.sin(x*17)-.17*x,.037)*bell(x,.337,.15)
        value-=.19*bell(y,.49,.16)*bell(x,.241,.06)
    else:
        dx=(x-.51)*2; dy=(y-.48)*2
        radius=np.sqrt(dx**2+dy**2)
        coarse=noise(9*x,11*y,37)
        brush=noise(26*x,34*y,27)
        value=-21*gx+11*gy+.721-.653*bell(radius,0,.467)
        value+=.29*bell(radius,.529,.116)*(.84+.27*coarse)
        value+=.14*np.cos(5*np.arctan2(dx,dy)+.4)*h
        value+=.045*coarse+.015*brush
    light=mix([138,151,196],[218,228,244],ramp(value,-.22,.64))
    light=mix(light,[255,248,234],ramp(value,.52,1.04))
    light+=q(4.5*brush+noise(93*x,57*y,39)*3.2+1.7*coarse)
    if small:
        for ids,tag2,uv in zip(form.f,form.islands,form.uv):
            if not tag2.startswith('reed') or min(uv[0][1],uv[1][1])<RECT[tag2][3]:continue
            a,b=(np.array(form.p[i])[:2] for i in ids[:2])
            u=.666*(x-.5)-a[0]
            v=.308-.65*y-a[1]
            t0=np.clip((u*(b-a)[0]+v*(b-a)[1])/np.sum((b-a)**2),0,1)
            d=np.sqrt((u-t0*(b-a)[0])**2+(v-t0*(b-a)[1])**2)
            light=mix(light,[94,74,95],.66*bell(d,0,.014)+.23*bell(d,0,.039))
    # Frost blue bounce near the level of the terrain.
    apron=mix([241,245,250],[221,231,242],ramp(t,.24,.79))
    return mix(apron,light,ramp(surf/height,-.026,.26))

def reed(s,t,n):
    # Sunlit edge, long centre fold and a few darker flyaway striations.
    x=np.clip(s,0,1)
    y=np.clip(t,0,1)
    bend=(x-.5)*(.74+.26*y)+.5+.086*np.sin(y*6.3+2*n)
    n1=noise(bend*19,3*t,n)
    n2=noise(bend*7,3*t,n+3)
    line=.37+.08*np.sin(3.72*y+n)
    stripe=bell(bend,line,.051)
    shade=.39+.175*np.cos(5.5*bend-1.3)+.15*stripe
    shade-=.167*bell(bend,line+.098,.084)
    shade+=.17*bell(x,.053,.064)-.111*bell(x,.963,.082)
    shade+=n1*.043+n2*.05+.40*(1-y)-.40*ramp(y,.679,1)
    c=mix([[109,56,42],[98,48,30],[135,75,36]][n],[223,144,56],ramp(shade,-.1,.61))
    c=mix(c,[[255,223,144],[255,205,108],[255,230,169]][n],ramp(shade,.52,.945))
    c+=q(n1*3.4+2*n2)
    return mix(c,[105,65,55],ramp(y,.89,1)*.71)

def ground(atlas,drift,tuft):
    put(atlas,'drift',lambda s,t:powder(s,t,drift,'drift'))
    put(atlas,'boot',lambda s,t:powder(s,t,tuft,'boot'))
    for i,n in enumerate([1,0,0,1,2,2]):
        put(atlas,'reed'+str(i),lambda s,t:reed(s,t,n))

def finish(atlas):
    # Recover brush edges at mip zero without a bright halo at the snow line.
    lo=blur(atlas,1.18)
    hp=atlas-lo
    return atlas+12*np.tanh(hp*.072)
