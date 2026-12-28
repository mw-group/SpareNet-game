"""Texture bake. Per-triangle rest positions and brush coordinates feed
a set of pigment layers. The eyes, brows, cheeks and mouth use a camera
projection from the painted turnaround. All lighting goes in the JPEG."""
import bpy, numpy as np, math,os
from numpy import sin,cos,sqrt,exp,maximum as mx,minimum as mn,pi
import form
def sat(x):return np.clip(x,0,1)
def sm(a,b,x):
    t=sat((x-a)/(b-a));return t*t*(3-2*t)
def mix(a,b,t):
    t=np.asarray(t)[:,None]
    return a*(1-t)+b*t
def ink(x,p):
    return np.asarray(x)[:,None]*p
def g(x):return exp(-np.square(x))
def sample(A,x,y):
    u=np.floor(x).astype(int);v=np.floor(y).astype(int)
    a=(x-u)[:,None];b=(y-v)[:,None]
    return (A[v,u]*(1-a)+A[v,u+1]*a)*(1-b)+(A[v+1,u]*(1-a)+A[v+1,u+1]*a)*b
noise=np.random.default_rng(88).uniform(-1,1,(512,512,1)).astype('f')
def jitter(x,y):
    return sample(noise,x%510,y%510)[:,0]
def bristle(x,h):
    a=x*.89+h*.46;b=h*.89-x*.46
    return jitter(a/12,b/5)*.66+jitter(a/4,b/2)*.47+jitter(x/24,h/26)*.44
def lin(srgb):
    return np.where(srgb<.04045,srgb/12.92,np.power((srgb+.055)/1.055,2.4))
def render_paint(tag,p,uv):
    x,d,z=p.T
    t,a=uv.T
    r=abs(x)
    if tag=='head':
        h=z-456
        # Blue-black velvet with a cool reflection from the pond
        tone=.58*(h/170)+.45+.12*sm(591,771,d)-.10*x/184
        c=mix([29,20,40],[87,83,134],sat(tone))
        c+=ink(g((d-684)/64)*g((h-99)/64),[15,13,21])
        c+=ink(g((h+125)/54)*g((d-667)/56),[9,5,10])
        c+=ink(g((r-175)/25)*g((h-18)/91),[10,6,14])
        c-=ink(sm(661,562,d-36*h/-160),[26,23,34])
        c+=ink(bristle(x+d,h),[4,4,5])
        # Paint projection restricted to the front hemisphere
        s=379.5+x*.916
        v=395.2-h*.908
        radius=sqrt(((s-373+(.06*(395-v)))/162)**2+((v-395)/148)**2)
        mask=sm(.982,.852,radius)*sm(662,740,d)
        art=sample(concept,s,v)
        c=mix(c,art,mask)
        c-=ink(g((r-48)/23)*g((d-663)/19)*sm(562,601,z),[27,26,36])
        return c
    if tag=='feeler':
        b=a*2*pi-.785
        light=.46+.27*sin(b)-.34*cos(b)
        c=mix([28,18,42],[83,79,130],sat(light))
        c+=ink(sm(.55,.75,t)*g((t-.79)/.14),[12,11,20])
        c-=ink(sm(.89,1,t)+sm(.11,0,t),[12,10,14])
        c+=ink(g((sin(b-.24)-.64)/.24)*sm(.2,-.6,cos(b))*g((t-.76)/.075),[54,51,69])
        c+=ink(g((cos(b+.15)-.54)/.24)*g((t-.55)/.31),[7,6,12])
        c+=ink(g((t-.78)/.055)*g((cos(b)+.67)/.35)*sm(.04,.44,sin(b)),[43,40,55])
        c+=ink(g((t-.825)/.023)*g((cos(b)+.58)/.34)*sm(.04,.44,sin(b)),[54,54,55])
        c+=ink(g((t-.8)/.03)*g((cos(b)+.87)/.19)*sm(-.18,.24,sin(b)),[26,25,37])
        c+=ink(g((t-.945)/.035)*sm(.16,-.78,sin(b)),[12,8,11])
        c+=ink(bristle(t*316,cos(b)*26),[5,5,7])
        mask=t<.066
        c[mask]=mix(render_paint("head",p[mask],uv[mask]),c[mask],sm(.01,.062,t[mask]))
        return c
    if tag=='shell':
        X=x/274;D=(d-360)/290;H=(z-398)/249
        size=sqrt(X*X+D*D+H*H)
        X/=size;D/=size;H/=size
        A=abs(X)
        # Dome: warm, high overhead lighting, reflected red at the foot of each wing
        l=.46+.46*H-.13*X-.1*D
        pat=bristle(x-.55*d,z-.39*d)
        l+=.019*pat
        c=mix([116,12,29],[224,38,44],sm(-.34,.58,l))
        c=mix(c,[255,80,54],sm(.48,1.04,l))
        c+=ink(g((l-.85)/.18),[5,-4,-7])
        c+=ink(pat,[5,3,3])
        # Paired specular pools with broken brush edges
        fleck=jitter((r+d*.7)/24,(z-d*.5)/8)+.47*pat
        shine=g((A-.65)/.32)*g((D+.46)/.34)*g((H-.66)/.37)
        crest=g((A-.71)/.31)*g((D-.42)/.32)*g((H-.63)/.37)
        sheen=mx(shine,crest*.81)*(.94-.11*X)
        c+=ink(sheen*(1+fleck*.17),[52,56,36])
        c+=ink(sm(.79,1.05,sheen+.04*fleck),[46,40,25])
        gleam=g((A-.602)/.17)*g((D+.53)/.108)*g((H-.61)/.123)
        c+=ink(gleam*(1+.21*fleck),[55,57,42])
        c+=ink(sm(.68,.82,gleam+.04*fleck),[29,38,30])
        # Satin spot pigment laid down over each curved wing
        dots=np.zeros_like(x)
        for cx,cd,ch,rad in [(.405,-.898,-.176,.229),(.759,-.608,.233,.24),(.484,-.154,.861,.221)]:
            m=sqrt((A-cx)**2+(D-cd)**2+(H-ch)**2)
            dots=mx(dots,sm(rad+.005,rad-.005,m+pat*.002))
        spot=mix([32,17,38],[62,56,94],sat(l))
        spot+=ink(sheen,[24,25,36])
        spot+=ink(pat,[3,3,4])
        c=mix(c,spot,dots)
        # Elytra parting line, one lifted bevel and a narrow cast shadow
        rim=244+.00038*(d-78)**2+210*sm(240,456,d)-121*sm(463,596,d)
        rim=mx(rim,532-.0076*(d-457)**2-.00000043*(d-448)**4)
        edge=z-rim
        c-=ink(g((r-2)/13),[45,17,17])
        c+=ink(g((r-10)/3.9),[25,15,7])
        c=mix(c,[60,12,28],sm(5.3,2.1,r))
        c+=ink(g((edge-15)/5.7),[69,31,19])
        c+=ink(g((edge-6)/3),[16,4,2])
        c-=ink(g(edge/6),[73,21,25])
        # Cherry-red belly beneath the cut edge
        belly=mix([65,9,29],[184,39,45],sat(.63+.62*H+.25*D-.10*X+.02*pat))
        belly+=ink(g((H+.62)/.29),[18,5,5])
        belly-=ink(g((edge+2)/21),[56,17,15])
        belly+=ink(pat,[5,3,4])
        belly+=ink(g((H+.51)/.26)*sm(.03,.76,D),[36,11,4])
        belly-=ink(g((H+.886)/.19),[23,10,11])
        belly+=ink(g((H+.968)/.045),[17,8,9])
        c=mix(belly,c,sm(-2,1,edge))
        # Nape escutcheon
        mark=sm(-4,3,(d-412)-r*1.24)*sm(511,562,z)
        c=mix(c,spot+ink(g((d-490)/42),[9,9,14]),mark)
        nape=d-412-r*1.24
        c+=ink(g((nape+14)/8)*sm(511,562,z),[18,12,7])
        c-=ink(g((nape+1)/5)*sm(511,562,z),[27,18,14])
        # Dark reflected colour under chin, forearms and around the neck
        q=sqrt(((d-446)/62)**2+((z-456)/63)**2)
        c=mix(c,[45,26,52],sm(1.31,.68,q)*sm(178,227,r))
        c-=ink(g((q-.91)/.39)*sm(180,223,r),[18,9,12])
        dist=sqrt(x*x+((z-444)*1.11)**2)
        c-=ink(g((dist-161)/36)*sm(475,571,d+36*H),[54,20,16])*(1-mark*.72)[:,None]
        c-=ink(g((r-25)/132)*g((d-608)/57)*g((z-276)/54),[29,8,9])
        # Narrow rolled rim by the scutellum, dark contact at the neck
        c+=ink(g((t-2.494)/.036)*(1-mark)*sm(381,503,z),[33,18,11])
        c-=ink(sm(2.47,2.665,t),[33,16,17])
        return c
    if tag=='arm':
        # Layered scallops on the curled fist, three fingers and a returning thumb.
        angle=a*2*pi
        h=cos(angle);s=sin(angle)
        c=mix([31,21,42],[91,84,137],sat(.44+.4*h+.19*s))
        c+=ink(g((t-.241)/.098),[18,17,26])
        c-=ink(sm(.125,.02,t)+sm(.31,.41,t),[24,21,34])
        c+=ink(g((t-.19)/.052)*g((h-.67)/.42),[11,10,15])
        c+=ink(bristle(t*317,(s+h)*36),[5,4,6])
        q=(t-.241)/.153
        for j in [0,1]:
            wave=a-(.164+.121*j+.031*q+.018*q*q)
            amp=g(abs(q-.17)**2/.83)
            c-=ink(g(wave/.036)*amp,[31,30,46])
            c-=ink(g(wave/.012)*amp,[24,19,22])
            c+=ink(g((wave-.045)/.025)*amp,[19,18,24])
            c+=ink(g((wave-.067)/.018)*g((q-.33)/.27),[31,28,36])
        roll=(a-.442+.085*q)
        c-=ink(g(roll/.034)*g(q/.82),[29,24,39])
        c+=ink(g((a-.373+.07*q)/.048)*g(q/.57),[30,26,45])
        thumb=(a-.733+.095*q+.071*q*q)
        c-=ink(g(thumb/.035)*g(q/.88),[35,32,47])
        c+=ink(g((thumb-.057)/.059)*g(q/.59),[29,28,38])
        c+=ink(g((thumb-.057)/.019)*g((q-.19)/.32),[16,14,23])
        c-=ink(g((a-.587+.041*q)/.024)*g((q-.47)/.55),[17,15,24])
        # Warm hardwood with a pair of painted bindings
        shaft=mix([88,39,31],[222,142,64],sat(.5+.41*h+.12*s))
        grain=sin(angle*13+t*12+sin(angle*4+t*29)*.6)+.6*sin(23*angle+t*23+sin(7*angle-t*13))
        shaft+=ink(grain,[9,8,4])
        shaft-=ink(g((sin(angle*4+t*4+.12*sin(angle+t*19))-.9)/.126),[16,12,8])
        shaft+=ink(g((sin(angle-.39))/.23)*sm(0,.3,h),[29,26,13])
        for start,end in [(.449,.48),(.925,.957)]:
            band=sm(start-.002,start+.002,t)*sm(end+.002,end-.002,t)
            shaft-=ink(g((t-start)/.006)+g((t-end)/.006),[59,41,22])
            bind=mix([113,53,21],[255,199,93],sat(.52+.51*h+.07*s))
            bind+=ink(g((t-start-.007)/.004),[37,41,23])
            shaft=mix(shaft,bind,band)
        shaft-=ink(sm(.457,.407,t),[61,48,27])
        c=mix(c,shaft,sm(.397,.402,t))
        mask=t<.061
        c[mask]=mix(render_paint("shell",p[mask],uv[mask]),c[mask],sm(.01,.05,t[mask]))
        return c
    # Leaf laminate. The two sides have independent paintings for the
    # characteristic light filtering through the raised central rib.
    lit=tag=='upper'
    f=abs(a)
    pat=bristle(t*510,a*110)
    intensity=.25+.50*sin(pi*t)**.8+.18*a+.06*pat
    if not lit:intensity-=.22
    c=mix([23,85,40],[139,203,39],sat(intensity))
    c+=ink(g((t-.63)/.32)*g((a-.36)/.56),[32,24,4])
    c-=ink(sm(.78,.965,f),[24,19,2])
    c+=ink(g((f-.935)/.037)*sm(0,.32,t),[60,53,21])
    blade=sm(.99,.86,f)*sm(.04,.18,f)
    for root in [.135,.336,.546]:
        v=t-root-f*(.074+.12*root)-.128*f**2
        c-=ink(g((v-.019)/.026)*blade,[38,41,6])
        c+=ink(g(v/.014)*blade,[62,45,15])
        c+=ink(g((v+.067)/.067)*blade,[17,12,1])
    stripe=.125-.085*t
    c-=ink(g((a+stripe*.83)/.101),[53,48,4])
    mid=mix([91,137,28],[224,237,64],sat(.58+.47*a/stripe+.21*t))
    mid+=ink(g((a/stripe-.24)/.21),[23,24,12])
    mid-=ink(sm(.23,.01,t),[35,33,2])
    c=mix(c,mid,sm(1.28,.82,f/stripe))
    c+=ink(sm(.82,1,t),[30,19,8])
    if not lit:c*=np.array([.9,.92,.92])
    return c
def bake():
    n=1024
    atlas=np.zeros((n,n,3),dtype='f')
    hit=np.zeros((n,n),int)
    chunks={}
    xyz=np.asarray(form.V)
    for index,(ids,uv,tag,da) in enumerate(zip(form.F,form.UV,form.regions,form.aux)):
        uv=np.array(uv)
        l,b=np.floor(uv.min(0)).astype(int);r,u=np.ceil(uv.max(0)).astype(int)
        y,x=np.mgrid[b:u,l:r]
        ab=np.linalg.inv(np.c_[uv,np.ones(3)])
        w=x[:,:,None]*ab[0]+y[:,:,None]*ab[1]+.500327*ab[0]+.500119*ab[1]+ab[2]
        inside=np.all(w>=0,axis=-1)
        x=x[inside];y=y[inside]
        hit[y,x]+=1
        samples=w[inside] @ np.column_stack([xyz[list(ids)],da])
        chunks.setdefault(tag,[]).append((x,y,samples))
    print('Rasterized UV:',np.sum(hit>0),'overdraw',np.sum(hit>1))
    assert hit.max()==1
    for tag,data in chunks.items():
        x,y,samples=[np.concatenate(chunk) for chunk in zip(*data)]
        atlas[y,x]=render_paint(tag,samples[:,:3].astype('f'),samples[:,3:].astype('f'))
    # Extend colour past each chart only into unclaimed pixels
    mask=hit>0
    for i in range(18):
        if mask.all():break
        tmp=np.zeros_like(atlas);den=np.zeros_like(hit)
        for axis,shift in [(0,-1),(1,1),(0,1),(1,-1)]:
            tmp+=np.roll(atlas,shift,axis)
            den+=np.roll(mask,shift,axis)
        fill=(den>0)&~mask
        atlas[fill]=tmp[fill]/den[fill,None];mask|=fill
    atlas[~mask]=[48,37,56]
    return sat(atlas/255)
def apply(mat,base,scene):
    global concept
    art=bpy.data.images.load(base+'/concept.png')
    raw=np.empty(art.size[0]*art.size[1]*4,'f')
    art.pixels.foreach_get(raw)
    concept=raw.reshape(art.size[1],art.size[0],4)[::-1,:,:3]*255
    color=bake()
    im=bpy.data.images.new('Carapace',1024,1024,alpha=False,float_buffer=True)
    tmp=np.ones((1024,1024,4),dtype='f');tmp[:,:,:3]=lin(color)
    im.pixels.foreach_set(tmp.ravel())
    scene.view_settings.view_transform='Standard'
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.quality=98
    scene.render.image_settings.color_mode='RGB'
    im.save_render(base+'/wax.jpg',scene=scene)
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    nt=mat.node_tree;nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf=nt.nodes.new('ShaderNodeBsdfPrincipled')
    tex=nt.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(base+'/wax.jpg')
    nt.links.new(tex.outputs['Color'],bsdf.inputs['Base Color'])
    nt.links.new(bsdf.outputs[0],out.inputs[0])
    nt.nodes.active=tex
