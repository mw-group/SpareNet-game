"""Bake albedo, cloth and fur detail, form light, and contact shading into a single UV atlas."""
import os, bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import pi,sqrt
import sculpt as sc

def visibility(M):
    tree=BVHTree.FromPolygons([v.co for v in M.vertices],[f.vertices[:] for f in M.loop_triangles],all_triangles=True)
    samples=232
    k=np.arange(samples)
    z=(k+.5)*2/samples-1
    rad=np.sqrt(1-z*z)
    dirs=[Vector(x) for x in zip(rad*np.cos(k*2.39996323),rad*np.sin(k*2.39996323),z)]
    ao=[]
    for v in M.vertices:
        n=v.normal.copy().normalized()
        p=v.co+n*.0013
        occ=0
        for d in dirs:
            f=d.dot(n)
            if f>0:
                dist=tree.ray_cast(p,d,.16)[-1]
                if dist!=None:occ+=f*(1-dist/.16)**1.8
        ao.append(min(1,occ*4/samples))
    return ao
def raster(M):
    # surface position, normal, and short range visibility, interpolated in UV space
    imap=np.full((1024,1024),-1,np.int32)
    values=np.zeros((1024,1024,7),np.float32)
    M.calc_loop_triangles()
    ao=visibility(M)
    uvs=np.array([e.uv[:] for e in M.uv_layers.active.data])*1024-.5
    vn=np.array([(*[k*1000 for k in v.co],*v.normal[:],ao[v.index]) for v in M.vertices])
    dup=0
    for i,f in enumerate(M.loop_triangles):
        uv=uvs[list(f.loops)]
        x,y=np.ceil(uv.min(0)).astype(int)
        X,Y=np.floor(uv.max(0)).astype(int)
        if x>X or y>Y:continue
        b,c=uv[1:]-uv[0]
        t,s=np.mgrid[y:Y+1,x:X+1]
        dx=s-uv[0,0];dy=t-uv[0,1]
        den=b[0]*c[1]-b[1]*c[0]
        u=(dx*c[1]-dy*c[0])/den
        v=(dy*b[0]-dx*b[1])/den
        mask=(u>=0)&(v>=0)&(u+v<=1)
        t,s=t[mask],s[mask]
        dup+=np.sum(imap[t,s]>=0)
        imap[t,s]=f.polygon_index
        values[t,s]=np.column_stack((1-u[mask]-v[mask],u[mask],v[mask]))@vn[list(f.vertices)]
    print("Double mapped pixels",dup, "atlas use",np.mean(imap>=0))
    return imap,values

def sat(x):return np.clip(x,0.,1.)
def sm(a,b,x):
    t=sat((x-a)/(b-a));return t*t*(3-2*t)
def sq(x):return np.exp(-x*x)
def col(a):return np.array(a,dtype=np.float32)
def e(x):return np.asarray(x)[...,None]
def mix(a,b,f):
    return a+(np.array(b)-a)*e(f)
def lookup(im,u,v):
    a=np.clip(u,0,im.shape[1]-1.01);b=np.clip(v,0,im.shape[0]-1.01)
    i=a.astype(int);j=b.astype(int)
    return mix(mix(im[j,i],im[j,i+1],a-i),mix(im[j+1,i],im[j+1,i+1],a-i),b-j)
rng=np.random.default_rng(76829)
grid=rng.normal(0,1,(517,517)).astype(np.float32)
def noise(u,v):
    u=u%515;v=v%515
    i=u.astype(int);j=v.astype(int)
    return ((1.-(u-i))*grid[j,i]+(u-i)*grid[j,i+1])*(1-(v-j))+((1.-(u-i))*grid[j+1,i]+(u-i)*grid[j+1,i+1])*(v-j)
def concept():
    pic=bpy.data.images.load(os.path.abspath('concept.png'))
    pic.colorspace_settings.name='Non-Color'
    im=np.empty(pic.size[0]*pic.size[1]*4,np.float32)
    pic.pixels.foreach_get(im)
    return im.reshape(pic.size[1],pic.size[0],4)[::-1,:,:3]*255

def bridge_fur(x,z):
    a=mix(col([254,242,221]),col([207,206,204]),sm(763,788,z))
    return a*e(1-.15*sq(x/26)*sq((z-728)/12))
def shade(tag,data,art):
    x,y,z,nx,ny,nz,ao=data.T
    mag=np.maximum(.01,np.sqrt(nx*nx+ny*ny+nz*nz));nx=nx/mag;ny=ny/mag;nz=nz/mag
    ax=np.abs(x)
    u=x+.31*y;v=z+.55*y
    grain=noise(u*.65,v*.65)*3+noise(u*.18,v*.22)*2+noise(x*.072,y*.065+z*.05)*1.65
    light=nz*.82-ny*.27-nx*.28
    f=.883+.259*light-.086*np.minimum(0,nz)**2
    bounce=sm(-.1,-.9,nz)
    dark=1-.87*ao
    edge=1-abs(ny)
    if tag in ('head','body','foot','hand','arm','tail'):
        # blue pearl grey, warm indirect light under planes
        seed=(x+.011*y+.12*z+noise(x*.025,z*.036)*1.4)*(.6+.1*np.sin(z*.02))
        q=np.arctan2(x,-y)*175 if tag in ('head','body') else x+.31*y
        fur=noise((q+2*np.sin(v*.06+q*.03))*.67,z*.069)*5+noise(q*.23,v*.06)*3.3
        base=col([155,169,195])
        if tag=='head':base=col([173,184,205])
        a=base*e(f)+col([17,6,4])*e(bounce)+e(fur+grain*.63)
        if tag=='head':
            a+=e(5*sq((z-773)/130))
            a-=e(30*sm(766,571,z))
        if tag in ('arm','body','foot','tail'):
            # shared lighting at transitions between the chest, feet and tail
            a*=e(1-.185*sq((z-489)/44))
            a*=e(1-.13*sm(119,83,z))
            a*=e(1-.11*sm(106,162,ax)*sq((z-396)/68)*sm(259,190,ax))
            a*=e(1-.15*sq((ax-122)/42)*sq((z-429)/55)*sm(-60,-126,y)*(x>0))
        if tag=='foot':
            a-=e(23*sm(92,5,z))
            a+=e(21*sq((z-43)/20)-11*sq((z-78)/12))
            # pad creases follow splayed toes
            k=(ax-112+np.maximum(-y-85,0)*.045)/(80-(z-31)*.17)
            crease=np.minimum(abs(abs(k)-.55),abs(k))
            a-=e(62*sq(crease/.076)*sm(-69,-135,y)*sm(78,41,z))
            a+=e(14*sq((crease-.24)/.14)*sm(-76,-125,y))
        if tag in ('hand','arm'):
            a-=e(38*sm(330,138,z))
            a+=e(7*sq((z-306)/65)+10*sq((ax-273+(z-322)*.29)/35)*sm(-39,-90,y))
            a*=e(1+(-.026+.108*light)*sm(178,239,ax))
            a+=e(16*sq((z-385)/45)*sq((ax-279)/33))
            a*=e(1-.17*sq((ax-298)/65)*sq((z-185)/23)*sm(-118,-60,y))
        if tag=='tail':
            a-=e(24*sm(246,370,y)+14*sq((y-237)/35))
            a+=e(13*sq((ax-72)/27)*sm(250,290,y))
        # dapple pattern, not mirrored at the rear
        spot=np.zeros_like(x)
        if tag=='head':
            for ang,h,w,rx in [(1.29,841,48,44),(1.33,730,25,24),(-1.3,832,46,42),(-1.31,724,27,25),
                    (-1.89,759,31,33),(1.95,749,33,32),(2.47,828,42,44),(-2.51,810,40,44),
                    (2.83,736,25,24),(-2.61,678,26,24),(2.22,680,21,22)]:
                lng=np.arctan2(x,-y)
                d=np.hypot((lng-ang)*248/w,(z-h)/rx)
                spot=np.maximum(spot,sm(1.08,.93,d+fur*.003))
        elif tag=='body':
            for px,h,r in [(-133,388,26),(-1,442,30),(129,407,22),(-147,242,26),(152,250,37),(128,182,15)]:
                d=np.hypot((x-px)/r*1.2,(z-h)/r)
                spot=np.maximum(spot,sm(1.1,.91,d)*sm(34,90,y))
            a+=e(sm(-98,-157,y)*sq(x/142)*29*sm(120,164,z))
        elif tag=='arm':
            d=np.hypot((y+32)/34,(z-419)/43)
            spot=np.maximum(spot,sm(1.07,.91,d)*sm(210,240,ax))
        a=mix(a,a*col([.57,.62,.72])-col([4,3,3]),spot)
        if tag=='head':
            # Reproject the illustration through a curved frontal window.
            sx=299+x/1.267-2*sm(752,814,z)
            sy=342-(z-753)/1.215-np.maximum(0,z-798)*.205
            pic=lookup(art,sx,sy)
            # falloff before crossing the painted hair tuft or hat
            top=sm(900,880,z)
            top*=1-sm(835,861,z)*sm(105,56,abs(x-14))
            mask=sm(-64,-137,y)*sm(580,622,z)*top
            mask*=sm(248,203,ax+60*sm(758,841,z))
            mask*=1-sm(218,231,ax)*sm(700,726,z)
            # around the nose, extend the warm muzzle behind the projection
            cut=sm(1.34,1.02,np.hypot((z-753)/29,x/(46*np.maximum(.52,1+(z-753)*.012))))
            pic=mix(pic,bridge_fur(x,z),cut)
            pic+=e(3*sm(90,170,pic[:,0]))
            # lift cool values to match the sides
            pic+=e(sm(70,143,pic[:,2])*sm(13,-4,pic[:,0]-pic[:,2]))*col([0,5,6])
            a=mix(a,pic,mask)
            a-=e(14*sq(x/88)*sq((z-715)/18))
            dark=1-ao*(.88-.56*mask)
            # painted contact under brim and scarf and shadow behind the forelock
            hh=(data[:,:3]-np.array(sc.O))@np.array(sc.N)
            dark*=1-.29*sq((hh+3)/24)-.18*sq((z-563)/24)
            dark*=1-.17*sq((x-42)/56)*sq((z-892+.4*(x-39))/38)*sm(-55,-165,y)
        if tag=='body':
            # thin red tapes and rear bow
            q=np.arctan2(x,y)
            h=334+12*np.sin(q)**2+5*sm(90,-100,y)
            dy=z-h
            dx=ax-(81+(z-341)*.063)
            dbelt=abs(dy)-14
            dstrap=np.maximum(abs(dx)-13,337-z)
            d=np.minimum(dbelt,dstrap)
            a*=e(1-.27*sq((d+3)/9)-.1*sq((d+5)/18))
            strap=col([208,51,68])*e(f+sm(0,-10,d)*.13)+e(grain+8*sm(9,-11,dy))
            strap+=e(19*sq((d+3)/1.7)-32*sm(-5,1,d))
            a=mix(a,strap,sm(1.2,-1,d))
            # front panel and embroidery
            sx=297.5+x/1.213
            sy=954-z/1.223
            sx=np.where((sy<701)&(x>121),297.5-ax/1.213,sx)
            sx=np.where((sy<652)&(x>29),297.5-ax/1.213,sx)
            pic=lookup(art,sx,sy)
            hit=(pic[:,0]-pic[:,1])
            red=sm(18,68,hit)
            red=np.maximum(red,sm(136,102,ax)*sm(655,684,sy)*sm(804,778,sy))
            mask=red*sm(-34,-77,y)*sm(843,835,sy)*sm(598,602,sy)
            mask=np.maximum(mask,sm(653,662,sy)*sm(792,777,sy)*sm(132,118,ax)*sm(-55,-120,y))
            mask*=sm(599,604,sy)
            mask*=sm(191,174,ax)
            mask*=sm(148,134,ax+sm(360,428,z)*26)+sm(359,346,z)*sm(134,147,ax)
            a*=e(1-.21*sm(138,155,z)*sm(175,153,z)*sm(-56,-145,y))
            # pocket against the panel
            a=mix(a,pic,mask)
            a*=e(1-.36*sq((z-494)/29)*sm(175,102,ax))
            # rear bow
            pic=lookup(art,1251-x/1.23,701-(z-331)/1.22)
            mask=sm(20,69,pic[:,0]-pic[:,1])*sm(120,102,ax)*sm(242,260,z)*sm(388,365,z)*sm(95,151,y)
            a*=e(1-.38*sq(x/88)*sq((z-311)/36))
            a=mix(a,pic,mask)
            
            # apron rolloff
            a*=e(1-.11*sm(104,192,ax)*sm(-40,-128,y))
            a*=e(1-.16*sq((z-145)/26)*sm(-80,-143,y))
            
            
            
        return a*e(dark)
    if tag=='nose':
        # Soft triangular edge, nostrils and a painted satin glint
        t=(z-753)/26.
        d=np.hypot(t,x/(42*np.maximum(.5,1+.39*t)))
        edge=sm(1.2,.96,d)*sm(-280,-292,y)
        darkfur=bridge_fur(x,z)*e(1-.07*sq(x/28)*sq((y+293)/9))
        a=col([40,42,59])*e(.94+.19*light+.19*t)+e(19*sq((z-763)/10))
        a-=e(8*sq((z-740)/13)+3*sq(x/8))
        a+=e(40*sq((x+9)/23)*sq((z-764)/4.)*sm(-298,-307,y))
        a+=e(9*sq((x+18)/12)*sq((z-760)/5)*sm(-298,-307,y))
        a=mix(a,col([12,10,20]),sm(1.12,.65,np.hypot((ax-22)/8,(z-745-.78*(ax-22))/5.2))*sm(-293,-308,y))
        return mix(darkfur,a,edge)*e(1-.32*ao)
    if tag=='lock':
        # flowing highlights along the sweep
        k=z+.52*x-.0009*x*x-.07*y
        t=noise(k*.63,x*.067)+.7*noise(k*.36,x*.13)
        a=col([85,101,136])*e(f+.18*light)+e(8*t+grain*.55)
        a+=e(21*sq((k-925)/5)+9*sq((k-939)/3)+16*sq((k-972)/6)-15*sq((k-946)/5))
        a-=e(12*sm(14,118,x))
        return a*e(dark)
    red=col([224,53,70])
    a=red*e(f)+e(grain)
    if tag in ('hat','pom','band'):
        local=data[:,:3]-np.array(sc.O)
        h=local@np.array(sc.N)
        l=local@np.array(sc.A)
        m=local@np.array(sc.B)
        ang=np.arctan2(l,-m)
        rad=np.hypot(l,m)
        if tag=='band':
            a=red*e(.72+.13*light+.35*sq((h-21)/13))+e(grain)
            a+=e(16*sq((h-12)/1.6)+12*sq((h-31)/1.8)-23*sq((h-36)/5))
            a+=e(45*sm(.07,.6,np.cos(ang*94))*sq((h-16)/1.36))
        if tag=='hat':
            # painted pleat valleys with soft reflected warm light
            wave=np.cos(8*ang+.25+h*.012)
            fold=sm(.56,-1,wave)
            shade=(.916+.162*light-.068*fold-.081*fold**8-.12*sm(76,33,h))
            shade+=.03*sq((h-91)/21)
            a=col([255,249,237])*e(shade)+e(grain*.73)
            a-=col([0,8,14])*e(sm(118,56,h))
            a-=e(9*sq((rad-51)/17))
        if tag=='pom':
            # tufted yarn
            p=np.arctan2(m,l)*np.maximum(rad,14)
            fluff=noise(p*.105,h*.135)+noise(l*.23,m*.26)*.4
            a=red*e(f+.21*light)+e(20*fluff+grain*1.35+3)
    if tag=='collar':
        q=np.arctan2(x,-y)
        d=z-532-4*np.sin(q-.6)+4*np.cos(q+.57)
        a=red*e(.875+.18*light-.24*sq(d/7)+.115*sq((abs(d)-13)/6))+e(grain)
        a-=e(29*sm(15,33,abs(d))+47*sq((q-.48)/.33))
        a+=e(11*sq((d+12)/4)+10*sq((d-14)/6))
    if tag=='tie':
        t=x-.67*z+258
        a+=e(30*sq((t-7)/10)-31*sq((t+17)/5)+4-31*sm(-188,-149,y))
        a*=e(1-.27*sm(518,493,z))
    if tag=='ends':
        t=x+.73*(z-462)-150
        a+=e(11+21*sq((t+16)/8)-57*sq((t-6)/6)-72*sm(459,504,z))
    return a*e(dark)
def paint(M,quick=False):
    if quick:
        cache=np.load('tmp/surface.npz')
        imap=cache['faces'];values=cache['values']
    else:
        imap,values=raster(M)
        np.savez('tmp/surface.npz',faces=imap,values=values)
    art=concept()
    rgb=np.zeros((1024,1024,3),np.float32)
    tags=np.array(sc.ID+['bg'])[imap]
    for key in sorted(set(sc.ID)):
        mask=tags==key
        rgb[mask]=shade(key,values[mask],art)
    fill=imap>=0
    for _ in range(10):
        n=np.zeros_like(rgb);weight=np.zeros_like(fill,np.float32)
        for di,dj in ((1,0),(0,1),(-1,0),(0,-1)):
            n+=np.roll(rgb,(di,dj),(0,1))
            weight+=np.roll(fill,(di,dj),(0,1))
        grow=(weight>0)&~fill
        rgb[grow]=n[grow]/weight[grow,None]
        fill|=grow
    rgb[~fill]=[118,129,156]
    img=bpy.data.images.new("Baked",width=1024,height=1024,alpha=False,float_buffer=True)
    srgb=sat(rgb/255.)
    px=np.ones((1024,1024,4),np.float32)
    px[:,:,:3]=np.where(srgb>.04045,((srgb+.055)/1.055)**2.4,srgb/12.92)
    img.pixels.foreach_set(px.ravel())
    img.update()
    S=bpy.context.scene
    S.view_settings.view_transform='Standard'
    S.render.image_settings.file_format='JPEG'
    S.render.image_settings.color_mode='RGB'
    S.render.image_settings.quality=98
    S.render.dither_intensity=0
    filename=os.path.abspath('tmp/atlas.jpg')
    img.save_render(filename,scene=S)
    S.render.image_settings.file_format='PNG'
    return bpy.data.images.load(filename)
