"""Diffuse bake in sRGB. Parameter-space fabric designs, form light, AO and portrait projection."""
import bpy,numpy as np,os,math
from mathutils import Vector
from numpy import cos,sin,pi,exp,sqrt,abs,maximum as mx,minimum as mn,arctan2 as atan
def cl(a):
    return np.clip(a,0,1)
def sm(x):
    t=cl(x);return t*t*(3-2*t)
def step(a,b,x):
    return sm((x-a)/(b-a))
def gauss(x):return exp(-x*x)
def mix(a,b,u):
    u=np.asarray(u)[...,None]
    return np.asarray(a)*(1-u)+np.asarray(b)*u
def light(a,f):
    return a*np.asarray(f)[...,None]
def ramp(u,pal):
    x=cl(u)*(len(pal)-1);idx=np.minimum(x.astype(int),len(pal)-2)
    pal=np.array(pal)
    return mix(pal[idx],pal[idx+1],x-idx)
def normal(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-8)
def src(name):
    im=bpy.data.images.load(os.path.abspath(name))
    raw=np.empty(im.size[0]*im.size[1]*4,np.float32)
    im.pixels.foreach_get(raw)
    raw=raw.reshape(im.size[1],im.size[0],4)[::-1,:,:3]
    return 255*raw
def sample(im,x,y):
    x=np.clip(x,0,im.shape[1]-1.01);y=np.clip(y,0,im.shape[0]-1.01)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(im[j,i],im[j,i+1],x-i),mix(im[j+1,i],im[j+1,i+1],x-i),y-j)
def shade(tag,data):
    p=data[:,:3];x,y,z=p.T;ax=abs(x)
    nx,ny,nz=normal(data[:,3:6]).T
    ao=data[:,6];u,t=data[:,7:9].T
    # sunny top light, cool bounce under planes; a second broad fill behind
    key=cl(-.31*nx+.66*abs(ny)+.69*nz)
    form=.41+.34*nz+.239*abs(ny)-.066*nx+.16*key**4-.85*ao
    skinpal=[(126,49,56),(184,83,56),(223,120,73),(246,154,95),(255,191,127),(255,220,164)]
    skin=lambda q:ramp(q,skinpal)
    red=lambda q:ramp(q,[(105,22,43),(182,38,40),(231,54,40),(255,87,51),(255,138,83)])
    white=lambda q:ramp(q,[(135,62,46),(205,126,81),(245,189,132),(255,225,178),(255,248,215)])
    plum=lambda q:ramp(q,[(48,11,37),(85,16,44),(121,24,53),(157,42,69),(196,75,90)])
    copper=lambda q:ramp(q,[(76,18,23),(121,34,22),(166,46,15),(206,62,14),(240,91,18),(255,135,37),(255,179,73),(255,216,128)])
    grain=sin(x*2.9+z*.26)*sin(y*.42-z*2.6)*.011
    def hair(a,q,h):
        f=a*2*pi
        strands=.033*cos(f*3+sin(f*2+h*.012))+.022*cos(f*6+h*.02)+.011*sin(f*16+sin(f+h*.06))
        wide=.101*sin(f)-.138*cl(-cos(f-.8))**6+.028*sin(f*2)
        # Hot edge on the crest of each broad lock, with finer combed ridges
        wide+=.046*cl(cos(f-1.65))**8-.033*cl(cos(f*2+.28*cos(h*.14)))**8
        strands+=.019*cos(f*5+.31*sin(f+h*.04))
        return copper(q+wide+strands+.15*gauss((h+4*sin(f*1.9)-46)/15))
    def scalp():
        a=atan(x,z-1612)
        f=12*a/(2*pi)+.24*sin(y*.018)+.21*sin(a*3)+.16*cos(x*.025)
        q=.255+.46*step(1390,1750,z)+.135*nz-.56*ao-.065*nx
        q-=.18*step(-75,-125,y)*step(1715,1644,z)+.11*step(-30,-120,y)*gauss((x-35)/34)
        return hair(f,q,158-y)
    if tag in ('head','crown'):
        # swept back hair radiates from the knot
        a=atan(x,z-1612);d=sqrt(x*x+(z-1612)**2)
        flow=9*a/(2*pi)+.36*sin(y*.019)+.19*sin(a*3)
        h=scalp()
        if tag=='crown':return h
        # curved hairline, a pointed sideburn sitting just ahead of the ear
        hline=1644-.0021*x*x-74*sm((ax-105)/37)-27*gauss((ax-144)/6)-14*gauss((x-27)/21)
        hline=mix(hline[:,None],(1384+68*sm((-y+70)/129))[:,None],sm((y+50)/85))[:,0]
        under=step(-2,2,z-hline)
        under*=1-step(50,6,abs(y+22))*step(53,23,abs(z-1479))*step(100,130,ax)
        base=.09+.84*form-.13*gauss((z-hline)/20)-.04*gauss((z-1378)/28)
        soft=.36+.23*step(1350,1450,z)+.055*cl(-ny)-.2*ao-.05*nx
        c=skin(base+(soft-base)*.72*step(1488,1398,z))
        c=mix(c,[255,120,87],.38*gauss((z-1473)/44)*step(0,-104,y))
        # project the eye and mouth painting on the corresponding sculpt planes
        px=638+x*2.79;py=1102-(z-1352)*2.91
        tex=sample(portrait,px,py)
        limit=np.interp(z,[1352,1379,1409,1440,1460,1495,1520,1554,1568,1596,1619,1632,1660],[0,51,84,103,115,120,124,124,114,87,58,38,0])
        mask=step(-45,-102,y)*step(limit,limit-24,ax)*step(1653,1628,z)
        # preserve lashes, eyebrows and smile corners
        mask=mx(mask,step(42,23,abs(z-1536))*step(126,119,ax)*step(-59,-78,y))
        mask=mx(mask,step(22,10,abs(z-1591))*step(106,93,ax)*step(-60,-98,y))
        mask=mx(mask,step(29,18,abs(z-1430))*step(81,69,ax)*step(-67,-98,y))
        mask*=step(1353,1371,z)
        mask*=1-step(1596,1620,z)*step(60,108,ax)
        mask*=1-step(1604,1647,z)*step(30,68,ax)
        tex=light(tex,1.015-.21*ao-.16*gauss((hline-z)/14)-.025*nx-.04*step(90,130,ax))

        mask*=step(1350,1389,z)
        c=mix(c,tex,mask)
        c=mix(c,skin(.25+.17*form-.23*ao-.058*step(1384,1355,z)),step(3.2,.05,t))
        c=light(c,1-.055*gauss((z-1371)/20)*step(-130,12,y))
        return mix(c,h,under)
    if tag=='tail' or tag.startswith('lock'):
        is_tail=tag=='tail';ang=(u/(12 if is_tail else 10))*2*pi
        if is_tail:
            a=6*ang/(2*pi)+.31*sin(t*.57)+.15*sin(ang*2+.5*t)
            q=.48+.21*nz-.54*ao+.085*abs(ny)-.1*nx+.09*gauss((t-11)/1.8)-.14*gauss((t-5)/1.6)
            q+=.07*cos(ang*3+.3*t)-.042*gauss((t-16)/2)
            q+=.058*gauss((t-6.6+.46*cos(ang*3))/1.1)
            q-=.085*cl(cos(4*ang+.44*t))**6
            c=hair(a,q,(t-6)*15)
            c=mix(scalp(),c,step(.01,1.10,t))
            b=white(form+.12-.07*cos(t*5)-.12*gauss((t-3)/.35))
            c=mix(c,b,step(1.1,1.22,t)*step(3.88,3.72,t))
        else:
            a=4*ang/(2*pi)+.16*sin(t*.74+.8)+.11*cos(ang*3+t*.3)
            q=.50+.22*nz-.39*ao-.095*ny-.056*nx+.10*gauss((t-9.5)/1.2)
            q+=.054*cos(ang*4-.12*t)-.09*gauss((t-1.8)/1.8)
            c=hair(a,q,t*13-20)
            c=mix(scalp(),c,step(.01,2.25,t))
        return c
    if tag.startswith('ear'):
        c=skin(.08+.87*form-.21*sm((t-2.45)/1.2)+.09*gauss((t-2)/.65))
        a=atan(x,z-1612)
        h=hair(9*a/(2*pi)+.36*sin(y*.019)+.19*sin(a*3),.28+.47*step(1380,1740,z)+.20*nz-.42*ao-.06*nx,135-y)
        hairline=mx(step(-2,26,y),step(1505,1519,z))
        rim=skin(.44+.06*abs(ny)-.045*nx-.32*ao)
        return mix(mix(rim,scalp(),hairline),c,step(0,.95,t))
    if tag=='neck':return skin(.25+.17*form-.23*ao-.058*step(1384,1355,z))
    def shorts(q,dist,vert):
        # stitched fly and hems
        return plum(q-.15*gauss(dist/4)+.085*gauss((dist-6)/3.2)+grain)
    if tag=='body':
        q=form-.11*gauss((z-837)/26)+.04*gauss((z-780)/44)
        # creases drawn across thighs from pockets and the fly
        for d,taper in [(z-712-.28*ax,gauss((ax-65)/56)),(z-778+.20*ax,gauss((ax-97)/76))]:
            q+=.15*(gauss((d-9)/14)-gauss((d+6)/12))*taper*step(-30,-110,y)*step(692,734,z)
        q+=.08*gauss((z-763+.22*ax)/16)*step(42,102,y)*step(33,100,ax)
        fly=abs(x-mx(0,19-19*gauss((z-752)/18))*step(-56,-100,y)*step(737,770,z))
        dung=shorts(q-.03*gauss(ax/6),mn(fly,ax),z)
        # outseam running to waistband; side pockets
        dist=abs(y-2)
        dung=light(dung,1-.28*gauss((dist-10)/3)+.13*gauss((dist-14)/3))
        dung=mix(dung,white(q-.025),step(8,6,dist))
        pocket=abs(y)-(44+(z-775)*.49)
        dung=light(dung,1+(.14*gauss((pocket-5)/3)-.35*gauss(pocket/4))*step(755,801,z)*step(0,-34,y))
        # tailored waist folds
        f=0
        for centre,width,weight in [(978-abs(x+24)*.22,14,.16),(955-abs(x-51)*.27,12,.18),(930-abs(x+38)*.15,10,.11)]:
            d=z-centre
            f+=weight*(gauss((d-3)/width)-.85*gauss((d+10)/width))*step(10,113,ax)
        q=form+f-.14*gauss((z-1028)/24)+grain
        q+=.10*gauss((z-1138)/42)*step(-35,-123,y)
        shirt=red(q)
        # ribs, waist, bound armholes, neck edge
        rib=mn(t-12.69,14.55-t)*25
        waist=(6.92-t)*23
        collar=(t-19.96)*15
        border=81+(.0026*mx(0,1272-z)**2)+.5*mx(0,z-1268)
        border+=.44*mx(0,1168-z)
        edge=border-ax
        edge=mx(edge,(1109-z)*1.75)
        edge=mn(edge,(1318-z)*1.5)
        edge=mx(edge,(1075-z)*.95)
        trim=mn(14-edge,edge)
        shirt=mix(shirt,skin(form),step(1,-1,edge))
        m=mx(mx(rib,waist),mx(collar,trim))
        ribbed=.052*sin((u*17)*pi)*step(.4,5,m)
        binding=white(form+.055+ribbed+.10*gauss((m-3)/2)-.085*gauss(m/2)+grain)
        shirt=light(shirt,1-.16*gauss((m+2)/5))
        shirt=mix(shirt,binding,step(-1.3,1.3,m))
        neck=skin(form-.15*gauss((z-1343)/39))
        neck=mix(neck,skin(.25+.17*form-.23*ao-.058*step(1384,1355,z)),step(22.1,23,t))
        shirt=mix(shirt,neck,step(21.67,21.83,t))
        # sunset reflected in two waves
        h=z-1198
        sun=mn(21-sqrt(x*x+(h-8)**2),h-8+4*sin(x*.1))
        lines=mx(2.9-abs(h+2+5*sin(x*.10)),2.4-abs(h+12+5*sin(x*.10)))
        logo=mx(sun,mn(lines,27-ax))
        shirt=mix(shirt,white(form+.05),step(-1,1,logo)*step(67,89,y))
        shirt=mix(shirt,skin(form),step(15.45,16,t)*step(124,140,ax)*step(19,18,t))
        return mix(dung,shirt,step(3.2,3.31,t))
    if tag.startswith('leg'):
        # shorts graphic centered on the actual outseam
        a=((u-5+7)%14-7)*44
        a=a*step(.01,1.0,t)+(y-2)*step(1.0,.01,t)
        out=abs(a)
        hem=(4.53-t)*13
        depth=(z-519)
        q=form-.024*step(0,1.3,t)+.045*gauss((depth-12)/17)-.17*gauss((t-4.45)/.22)+.09*gauss((t-4.22)/.16)+grain
        for j in [625,661]:
            d=z-j-.20*ax
            q+=.14*(gauss((d-7)/13)-gauss((d+6)/11))*gauss((ax-70)/48)*step(.0,.85,t)
        short=plum(q)
        # two breakers, with contrasting cream braid at the side
        b=out/181
        wave=depth-32-29*sin(b*2*pi+.4)+11*b
        foam=mx(10*(1-b*b)-abs(wave),6*(1.1-b)-abs(wave-23+7*sin(b*7)))
        shape=mn(foam,182-out)
        if tag=='legR':
            dx=abs(((u-5+7)%14-7)*44)-145;dz=z-621
            th=atan(dx,dz)+.18
            ang=abs((th+pi/8)%(pi/4)-pi/8)
            r=59/(cos(ang)+1.81*sin(ang))
            shape=mx(shape,r-sqrt(dx*dx+dz*dz))
            for gx,gz,sc in [(56,31,12),(-52,49,8)]:
                shape=mx(shape,sc-abs(dx-gx)*1.37-abs(dz-gz))
        ink=ramp(q,[(138,47,52),(240,107,67),(255,174,103)])
        short=mix(short,ink,step(-1,1,shape))
        short=light(short,1-.27*gauss((out-10)/3)+.16*gauss((out-14)/3))
        short=mix(short,white(q-.025),step(8,6,out))
        sew=gauss((hem-16)/1.2)*cl(.5+sin(u*31.416))
        short=light(short,1-.25*gauss((hem-12)/2.3)+.12*gauss((hem-15)/2.5)+.15*sew)
        # exposed leg
        q=form-.23*gauss((z-496)/33)+.07*gauss((z-425)/21)*step(0,-50,y)
        q-=.034*gauss((z-394)/14)+.06*gauss((z-111)/14)
        c=skin(q)
        c=mix(c,[209,105,63],.30*gauss((z-407)/23)*step(0,-34,y))
        # toe divisions and painted nails on the foot
        dx=ax-130+.145*y
        toen=0;crease=0
        for i,xc in enumerate([-31,-6,14,31,46]):
            yp=y+[150,154,149,139,120][i]
            w=[13.8,11,9.5,8.5,7][i]
            toe=dx-xc-.28*yp*(i-1)*.4
            crease+=gauss((toe-w)/3.3)*step(39,3,yp)
            c=light(c,1+.082*gauss((toe+1)/(w*.69))*gauss((yp-6)/26))
            toen+=step(1.25,.7,((toe+1)/(.66*w))**2+(yp/10)**2)
        c=mix(c,[133,54,37],cl(.6*crease*step(3,15,z)*step(56,29,z)))
        c=light(c,1+.065*gauss((z-21)/9)*step(-88,-166,y)-.045*gauss((z-7)/6))
        c=light(c,1+.06*gauss((z-91)/13)*gauss((y+11)/20)*abs(nx)-.04*gauss((z-73)/13)*gauss((y+14)/27)*abs(nx))
        c=mix(c,[255,205,155],cl(toen)*step(13,28,z)*.66)
        c=mix(c,skin(form-.12),step(16,9,z))
        return mix(short,c,step(5.63,5.79,t))
    if tag.startswith('sole'):return skin(form-.12)
    if tag.startswith('arm'):
        # ribbed sports tape
        q=form-.035*step(1210,1180,z)-.06*gauss((z-974)/33)-.11*gauss((z-724)/12)-.12*gauss((z-800)/13)+.035*gauss((z-886)/28)
        q+=.058*gauss((z-1207)/65)*step(170,248,ax)
        q-=.09*gauss((z-1150)/36)*step(180,262,ax)
        q+=.40*cl(.61-q)*step(1060,1180,z)*step(0,1,t)
        q-=.035*step(1120,1230,z)*step(0,1,t)
        shoulder=.55+.23*nz+.085*abs(ny)-.045*nx-.45*ao+.03*gauss((z-1190)/45)
        q=q*step(.0,.8,t)+form*step(.8,0,t)
        c=skin(q+(shoulder-q)*step(0,1.5,t)*step(4.5,2.0,t)*.77)
        bands=mn(t-10.70,14.36-t)
        terry=.055*sin(u*25.13)+.025*sin(t*49+u*49)
        b=white(form-.045+terry-.2*gauss((bands-1.26)/.115)+.09*gauss((bands-.87)/.24))
        return mix(c,b,step(-.05,.05,bands))
    if tag.startswith('digit'):
        c=skin(form-.035)
        # tapered little nails and knuckle creases
        th=u/(8 if tag[-1]=='4' else 6)*2*pi
        end=5 if tag[-1]=='4' else 3
        nail=step(1.45,.5,((t-end+.38)/.36)**2+((sin(th)-1)/.24)**2)
        return mix(c,skin(form+.16),nail*.64)
    raise ValueError(tag)
def occlusion(me,tree,model,high):
    n=160 if high else 48
    out=np.zeros(len(me.vertices))
    for i,(v,p) in enumerate(zip(me.vertices,model.verts)):
        normal=v.normal
        if normal.length<.5:continue
        start=Vector(p)+normal*1.8
        dx=normal.orthogonal().normalized();dy=normal.cross(dx)
        val=0.
        for j in range(n):
            a=j*2.39996323+i*.37;r=sqrt((j+.5)/n)
            d=dx*(math.cos(a)*r)+dy*(math.sin(a)*r)+normal*math.sqrt(1-r*r)
            dist=tree.ray_cast(start,d,198)[3]
            if dist is not None:val+=(1-dist/198)**2
        out[i]=val/n
    return out
def bake(e,me,tree,model):
    global portrait
    portrait=src('portrait.png')
    high='fast' not in e.args
    scale=2 if high else 1
    ao=occlusion(me,tree,model,high)
    N=1024*scale
    z=np.zeros((N,N,9),np.float32)
    ids=np.full((N,N),-1,np.int16)
    v=np.column_stack([model.verts,[a.normal[:] for a in me.vertices],ao])
    taglist=sorted(set(model.tags))
    for face,st,f,tag in zip(model.faces,model.uv,model.field,model.tags):
        coords=np.array(st)*scale-.5
        x0,y0=np.ceil(coords.min(axis=0)).astype(int);x1,y1=coords.max(axis=0).astype(int)
        a,b,c=coords
        y,x=np.mgrid[y0:y1+1,x0:x1+1];x=x-a[0];y=y-a[1]
        d=b-a;h=c-a
        det=d[0]*h[1]-h[0]*d[1]
        q=(x*h[1]-y*h[0])/det;r=(d[0]*y-d[1]*x)/det
        mask=(q>=-1e-5)&(r>=-1e-5)&(q+r<=1.00001)
        weights=np.column_stack([(1-q-r)[mask],q[mask],r[mask]])
        z[y0:y1+1,x0:x1+1][mask]=weights@np.column_stack([v[list(face)],f])
        ids[y0:y1+1,x0:x1+1][mask]=taglist.index(tag)
    rgb=np.zeros((N,N,3),np.float32)
    for i,tag in enumerate(taglist):
        mask=ids==i
        rgb[mask]=shade(tag,z[mask])
    known=ids>=0
    print('UV use',np.mean(known))
    for j in range(8*scale):
        nb=np.zeros_like(known)
        for a,b in [(1,0),(0,1),(-1,0),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)]:
            update=(~known)&np.roll(known,(a,b),(0,1))&(~nb)
            yi,xi=np.where(update);rgb[yi,xi]=rgb[(yi-a)%N,(xi-b)%N]
            nb|=update
        known|=nb
    rgb[~known]=[119,50,48]
    rgb=rgb.reshape(1024,scale,1024,scale,3).mean(axis=(1,3))
    rgb=cl(rgb[::-1]/255)
    # JPEG in the same sRGB space as the viewer
    out=np.ones((1024,1024,4),np.float32)
    out[:,:,:3]=np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    im=bpy.data.images.new('Baked',1024,1024,alpha=False,float_buffer=True)
    im.pixels.foreach_set(out.ravel());im.update()
    e.s.view_settings.view_transform='Standard'
    settings=e.s.render.image_settings
    settings.file_format='JPEG';settings.color_mode='RGB';settings.quality=99
    name=e.base+'/tmp/wax.jpg'
    im.save_render(name,scene=e.s)
    return bpy.data.images.load(name)
