"""Bake the painted source plates and the shared sculpted snow into one RGB atlas.
All rectangles include their own 5 texel bleed on every side.
"""
import bpy, numpy as np
import os
tiles={}
atlas=np.zeros((1024,1024,3),np.float32)
def source(filename):
    im=bpy.data.images.load(os.path.abspath(filename+'.png'))
    im.colorspace_settings.name='Non-Color'
    a=np.empty(len(im.pixels),np.float32)
    im.pixels.foreach_get(a)
    a=a.reshape((im.size[1],im.size[0],4))[::-1,:,:3].copy()*255
    bpy.data.images.remove(im)
    return a
C=source('concept')
P=source('panels')
E=source('extras')
def tex(im,x,y):
    x=np.clip(x,0,im.shape[1]-1.001)
    y=np.clip(y,0,im.shape[0]-1.001)
    i=x.astype(int);j=y.astype(int)
    u=(x-i)[...,None];v=(y-j)[...,None]
    return (im[j,i]*(1-u)+im[j,i+1]*u)*(1-v)+(im[j+1,i]*(1-u)+im[j+1,i+1]*u)*v
def mix(a,b,t):
    t=np.clip(t,0,1)[...,None]
    return a*(1-t)+b*t
def uv(name,u,v):
    x,y,w,h=tiles[name]
    return ((x+5.5+u*(w-11))/1024,1-(y+5.5+v*(h-11))/1024)
def start(name,rect,aa=3):
    tiles[name]=rect
    x,y,w,h=rect
    w-=10;h-=10
    return np.meshgrid(*[((np.arange(n*aa)+.5)/aa-.5)/(n-1) for n in (w,h)])
def put(name,data):
    x,y,w,h=tiles[name]
    a=data.shape[0]//(h-10)
    d=data.reshape(h-10,a,w-10,a,3).mean((1,3))
    atlas[y:y+h,x:x+w]=np.pad(d,((5,5),(5,5),(0,0)),mode='edge')
def panel(name,rect,img,src,grade=(1,1,1),shadow=0):
    u,v=start(name,rect)
    x,y,r,b=src
    rgb=tex(img,x+(r-x)*u,y+(b-y)*v)
    shade=1-shadow*np.exp(-v*6)-shadow*.26*u
    put(name, rgb*grade*shade[...,None]+(1-shade[...,None])*[26,15,46])
def spark(u,v,s=1):
    # four point embroidery of snow crystals
    rng=np.random.default_rng(33)
    z=u*0
    for i in range(39):
        x,y=rng.random(2)
        dx=np.abs((u-x)*s);dy=np.abs(v-y)
        z+=np.maximum(0,1-3500*dx*dy-47*(dx+dy))**1.3
    return z
def snowbase(u,v):
    return tex(E,4+np.clip(u,0,1)*617,5+np.clip(v,0,1)*615)
def main():
    panel('hut',(0,0,454,282),C,(67,139,523,423))
    # Follow the stave contour on the back, staying inside the wood silhouette
    # of the source painting, and infill the gap above the arch with end grain.
    u,v=start('rear',(454,0,253,176))
    t=(u-.5)*2
    span=np.interp(v,[0,.36,.57,.71,.87,1],[139,195,207,213,206,191])
    x=1272+t*span
    y=148+245*v
    c=tex(C,x,y)
    arch=166+74*(1-np.exp(-4.4*t*t))
    repl=tex(P,650+u*563,7+np.mod(7+v*304,73))
    c=mix(c,repl,(arch+8-y)/6.)
    shade=.53*np.exp(-np.maximum(y-arch-5,0)*.045)+.16*t*t
    c=mix(c*[.94,.91,1.04],np.array([57.,18.,29.]),shade)
    put('rear',c)
    panel('side',(707,0,317,282),P,(640,8,1242,618),(.95,.87,.97),.49)
    panel('rail',(454,176,253,106),E,(5,632,620,1042),(.99,.95,1))
    u,v=start('tower',(0,282,310,364))
    c=tex(P,8+611*u,7+613*v)
    cast=(.36*np.exp(-v*13)+.40*np.exp(-np.maximum(v-.435,0)*10)*(v>.427)+.14*(2*u-1)**4)
    put('tower',mix(c,np.array([49,12,35]),cast))
    panel('wine',(310,282,222,222),P,(11,636,619,1246),(1,.98,1),.22)
    panel('red',(310,504,95,72),P,(12,8,153,275),(.9,.78,.94),.26)
    u,v=start('gable',(310,576,95,70))
    c=tex(P,8+u*611,8+8*v)
    shadow=.34+.14*(2*u-1)**4+.26*(1-v)-.25*(2*u-1)**2
    top=np.clip(.427-(1.46+.37*((np.exp(-4.8*(2*u-1)**2)-np.exp(-4.8))*1.16+.085*(1-(2*u-1)**2)))*.228,0,1)
    base=mix(tex(P,8+611*u,7+613*top),[49,12,35],.36*np.exp(-13*top)+.14*(2*u-1)**4)
    put('gable',mix(mix(c,[49,12,35],shadow),base,v**2))

    panel('heart',(0,646,320,98),P,(643,652,1237,823),(1,1,1),.11)
    panel('oak',(320,646,252,76),P,(644,1046,1237,1225))
    panel('shade',(320,722,252,54),P,(647,1059,1237,1222),(.66,.53,.69),.32)
    panel('stones',(0,744,240,68),E,(2,1054,623,1248),(.93,.87,1),.22)
    panel('brass',(240,744,80,68),E,(896,639,981,667),(1,1.14,1.16))
    panel('rim',(320,776,252,36),E,(4,633,620,694))
    for i,n in enumerate(['tulip','leaf','post','blue']):
        panel(n,(64*i,812,64,212),E,[(631,12,782,611),(792,9,933,616),(945,11,1089,618),(1102,11,1247,613)][i],(1,1,1),.18)

    # A mapped envelope around the snow cross-section. Lower edge is in lilac bounce light.
    u,v=start('icing',(572,646,264,96))
    a=snowbase(u,v*.75+.12)
    t=v+.04*np.sin(13*u+v*3)+.022*np.sin(31*u)
    c=mix(a+[3,5,5],np.array([159,144,196])+(a-220)*.5,(t-.27)*1.42)
    c=mix(c,np.array([99,75,127]),(t-.86)*3.8)
    put('icing',c+spark(u,v,1.7)[...,None]*68)
    u,v=start('collar',(572,742,264,70))
    t=v-.11*np.sin(6.283*u*3+.9)-.055*np.sin(6.283*u*7)
    a=snowbase(u,v)
    c=mix(a,[164,148,206],(t-.15)*1.5)
    c=mix(c,[116,87,141],np.abs(t-.44)*-.9+.25)
    put('collar',c)
    # Cloth gores. Each stripe has a raised welt, scallop piping, and a woven running stitch.
    for i,n in enumerate(['sun','cream']):
        u,v=start(n,(256+i*96,812,96,212))
        a=tex(E,952+u*130,16+v*590)
        glow=np.exp(-((u-.36)*2.9)**2)
        c=[np.array([227.,133.,21.]),np.array([248.,209.,154.])][i]+(a-a.mean((0,1)))*.31
        c+=glow[...,None]*[22,23,16]+np.sin(v*3.43)[...,None]*[6,14,19]
        c+=np.exp(-((v-.72)/.03)**2)[...,None]*[24,29,24]
        shade=.42*np.exp(-(1-v)*22)+.18*np.exp(-np.minimum(u,1-u)*27)+.21*np.exp(-v*9)+.12*np.exp(-((v-.78)/.06)**2)
        c=mix(c,[130,43,28],shade)
        c=mix(c,[[255,228,140],[193,95,35]][i],.8*(np.abs(v-.94)<.007))
        c=mix(c,[255,241,176],.85*((np.abs(v-.9)<.007)&(np.sin(45*u)>.08)))
        put(n,c)
    # cylindrical projection for teapot & cups
    for i,n in enumerate(['copper','mug']):
        u,v=start(n,(448,812+i*106,128,106))
        if i==0:
            r=np.interp(v,[0,.11,.18,.31,.8,1],[19,20,75,95,127,94])
            yy=np.interp(v,[0,.11,.18,.31,.8,1],[688,712,730,759,868,911])
            c=tex(E,939+np.sin((u-.5)*2.74)*r,yy)
        else:
            c=tex(E,923+np.sin((u-.5)*2.73)*112,992+215*v)
        put(n,c*(1-.31*(2*u-1)**6)[...,None])
    u,v=start('drift',(576,812,136,86))
    c=snowbase(u,v)
    d=np.minimum(v,1-v)
    shadow=.3+.39*np.sin(6*u+5*v)**2
    for a in (.085,.5,.915):
        shadow+=.58*np.exp(-((u-a-.014)/.048)**2-((v-.5)/.4)**2)
    put('drift',mix(c,[146,124,181],np.clip(shadow-.49,0,.83)))
    panel('cocoa',(576,898,76,68),E,(814,936,1040,990))
    panel('foam',(652,898,60,68),E,(853,944,914,968))
    panel('copper2',(576,966,82,58),E,(850,793,904,904))
    u,v=start('steam',(658,966,54,58))
    c=snowbase(u,v)
    put('steam',mix(c,[189,162,202],.79*(1-np.sin(u*np.pi)**2)))
    # Path with irregular painted morsels of snow on both edges and warm seams across the planks.
    u,v=start('path',(712,812,312,212))
    f=8*u
    c=tex(P,650+577*v,1048+(f%1)*175)
    c=mix(c,[71,25,33],.51*(np.minimum(f%1,1-f%1)<.027))
    t=np.minimum(v,1-v)
    snow=snowbase(u,v)
    amount=.09+.04*np.sin(14*u+7*v)+.032*np.cos(32*u-8*v)+.015*np.sin(u*48+v*31)
    c=mix(c,[72,28,41],.51*np.exp(-t*7)+.3*np.exp(-np.abs(t-amount)*38))
    c=mix(c,mix(snow,[180,153,193],.84*np.exp(-np.abs(t-amount)*33)),(amount-t)*260)
    put('path',c)
main()
def save():
    # JPEG compression in Blender uses its standard view transform
    im=bpy.data.images.new('Winter dye',width=1024,height=1024,alpha=False,float_buffer=True)
    c=np.clip(atlas[::-1]/255,0,1)
    d=np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
    rgba=np.ones((1024,1024,4),np.float32)
    rgba[:,:,:3]=d
    im.pixels.foreach_set(rgba.ravel())
    scene=bpy.context.scene
    scene.view_settings.view_transform='Standard'
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.quality=98
    scene.render.image_settings.color_mode='RGB'
    im.save_render(os.path.abspath('fair.jpg'),scene=scene)
    bpy.data.images.remove(im)
    return bpy.data.images.load(os.path.abspath('fair.jpg'))
def cafe():
    tiles['under']=tiles['shade']
    # Shadow from the pots, mugs and uprights on the wooden countertop
    u,v=start('table',(836,646,188,166))
    t=(v*5)%1
    c=tex(P,654+u*558,1054+t*163)
    x=(u-.5)/.409
    y=(v-.5)/.508
    oc=.29*v+.04*u
    for a,b,r in [(-.502,-.415,.251),(.183,-.55,.144),(.565,-.334,.144)]+[(a,b,.135) for a in [-.945,.945] for b in [-.609,.609]]:
        d=((x-a-.38*r)**2+(y-b-.24*r)**2)/r**2
        oc+=.8*np.exp(-d*.67)
    put('table',mix(c,[57,18,34],oc))
    u,v=start('badge',(405,504,127,142))
    c=tex(P,844+u*192,650+v*174)
    put('badge',c)
cafe()
