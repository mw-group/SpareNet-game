"""Bake shared trims from the four original ink paintings. Work in sRGB byte values."""
import bpy
import numpy as np
from pathlib import Path
from math import pi
def read(name):
    im=bpy.data.images.load(str(Path('art',name+'.png').resolve()))
    im.colorspace_settings.name='Non-Color'
    w,h=im.size
    px=np.empty(w*h*4,dtype='f')
    im.pixels.foreach_get(px)
    bpy.data.images.remove(im)
    return 255*px.reshape(h,w,4)[::-1,:,:3]
def sat(t):return np.clip(t,0,1)
def sm(t):
    t=sat(t)
    return t*t*(3-2*t)
def mix(a,b,t):
    t=np.asarray(t)[...,None]
    return a*(1-t)+b*t
def grid(w,h):
    y,x=np.mgrid[0:h,0:w]
    return (x+.5)/w,(y+.5)/h
def sample(a,u,v):
    h,w=a.shape[:2]
    x=sat(u)*(w-1.01)
    y=sat(v)*(h-1.01)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(a[j,i],a[j,i+1],x-i),mix(a[j+1,i],a[j+1,i+1],x-i),y-j)
def tone(rgb,source,base,contrast=1.0,chroma=.3):
    g=rgb[...,1:2]
    return np.array(base)+(g-source)*np.asarray(contrast)[...,None]+(rgb-g)*chroma
def bake():
    grass,clay,root,stone=[read(n) for n in ['grass','clay','root','stone']]
    canvas=np.zeros((1024,1024,3),dtype='f')
    # Both strips are read from left to right, from the foot around the crown.
    # The vertical coordinates follow actual distances on either slope.
    for row,hh,crest,scale,wd,dz,off in [(0,160,80,147,.45,.35,.025),(160,144,72,193,.275,.32,.473)]:
        u,v=grid(1024,hh)
        a=(u*1024-12)/1000*2*pi-pi
        h=(.075+.925*((1+np.cos(a))*.5)**2.6)*dz
        d=(v*hh-crest)/scale
        g=sample(grass,u,off+v*.48)
        g=mix(g,sample(grass,(u*1.9)%1,v*.755+.1),.32)
        wet=sample(clay,u,v*.49+off)
        strand=(g[...,1]-166)/55
        stain=(wet[...,1]-158)/65
        irregular=.012*strand+.012*stain
        # Soft dark umber segmented line beneath the lifted edge.
        towards=np.sqrt((wd*.37)**2+h*h)
        away=np.sqrt((wd*.63)**2+h*h)
        dd=d-irregular
        crestwash=np.exp(-((dd+.02)/.106)**2)
        recess=np.minimum(towards*.50,.137)
        band=sm((dd-recess+.084)/.080)*sm((recess+.091-dd)/.085)
        width=sm((.65+.35*np.cos(a)+.22*np.sin(8*a-1.6)+.14*np.sin(15*a)+stain*.18)*1.2)
        ground=tone(wet,156,[155,143,132],.27,.08)
        pelt=tone(g,167,[150,139,125],1.31,.12)
        pelt+=crestwash[...,None]*(18+20*width[...,None])
        pelt=mix(pelt,tone(wet,156,[91,81,70],.43,.1)+9*strand[...,None],band*(.16+.81*width))
        cutback=sm((d-towards*.37)/(.60*towards))*.94
        outside=sm((-d/away-.31-.09*strand)/.67)
        pelt=mix(pelt,ground,np.maximum(cutback,outside))
        fade=sm((abs(a)-2.54)/.47)
        if row:fade=np.maximum(fade,sm((abs(a)-2.23)/.36)*.87)
        canvas[row:row+hh]=mix(pelt,ground,fade*.9)
    # Felted turf on the filled hollow
    u,v=grid(334,456)
    long=sample(grass,u*.64+.19,v)
    short=sample(grass,u*.51,v*.85+.05)
    wet=sample(clay,u,v)
    ground=tone(wet,156,[150,137,124],.48,.04)
    r=np.hypot((u-.49)*2.19,(v-.49)*2.14)
    r+=.09*(short[...,1]-168)/48+.035*(wet[...,1]-156)/48
    fur=tone(mix(long,short,.38),168,[146,134,120],.84,.19)
    fur+=np.asarray([41,42,42])*sm(1-r**1.65)[...,None]
    fur-=np.asarray([26,23,20])*np.exp(-((r-.81)/.12)**2)[...,None]
    canvas[304:760,:334]=mix(fur,ground,sm((r-.76)/.23))
    u,v=grid(202,476)
    bark=sample(root,u,v)
    bark=tone(bark,120,[117,99,85],.88,.1)
    bark=mix(bark, tone(bark,100,[85,75,66],.64,.1),sm((v-.78)/.21)*.72)
    canvas[304:780,334:536]=bark
    # Broken wash of grass over the tidemark. Retain broad dry facets.
    u,v=grid(488,246)
    rock=sample(stone,.795*u,v)
    rock=tone(rock,140,[136,126,116],1.09,.15)
    gr=sample(grass,u,v*.71)
    wet=sample(clay,u,v)
    edge=v+.056*(gr[...,1]-166)/42+.052*(wet[...,1]-153)/50+.04*np.cos(u*29)
    rock=mix(rock,tone(gr,166,[143,131,114],1.01,.12),sm((edge-.51)/.134)*sm((.84-v)/.151)*.8)
    rock-=sm((edge-.51)/.196)[...,None]*24
    canvas[304:550,536:]=rock
    u,v=grid(488,332)
    rock=sample(stone,.79*u,.06+.56*v)
    canvas[550:882,536:]=tone(rock,145,[165,154,143],.77,.09)
    u,v=grid(334,264)
    wet=sample(clay,u,v)
    canvas[760:,:334]=tone(wet,155,[135,119,105],.89,.12)-sm((v-.56)/.37)[...,None]*33
    # A curving wet seam in each clay collar.
    for x,y,wide,high,power in [(88,826,65,32,5.0),(245,839,46,43,2.0)]:
        u,v=grid(156,124)
        clayrim=sample(clay,u*.7+.23,v*.62+.11)
        R=(abs((u-.50)*156/wide)**power+abs((v-.5)*124/high)**power)**(1/power)
        R+=.063*(clayrim[...,1]-155)/40
        yt,xt=slice(y-62,y+62),slice(x-78,x+78)
        pat=tone(clayrim,156,[144,129,116],.63,.12)
        pat-=np.exp(-((R-.89)/.15)**2)[...,None]*53
        pat+=np.exp(-((R-1.16)/.14)**2)[...,None]*14
        canvas[yt,xt]=pat
    u,v=grid(202,244)
    lead=sample(stone,.815+u*.18,v)
    canvas[780:,334:536]=tone(lead,100,[107,100,93],1.27,.13)+np.interp(v,[0,.085,.14,.32,.46,.56,.7,.92,1],[18,39,22,13,6,39,-4,-24,-30])[...,None]
    # A trim for leaves and loose blades, with green confined to two tips.
    for j in range(3):
        x0,x1=[(536,754),(754,918),(918,1024)][j]
        u,v=grid(x1-x0,142)
        tip=sample(grass,.11+.21*j+.18*(1-v)+.086*u,.035+.54*u+.235*v)
        blade=tone(tip,166,[142,133,114],1.28,.15)
        blade+=(np.interp(v,[0,.12,.42,.85,1],[74,61,15,-46,-68])+10*np.cos(12*u))[...,None]
        if j:
            leaf=tone(tip,166,[136,148,101],.61,.08)
            leaf+=(11*np.cos(11*u)-40*v+15)[...,None]
            blade=mix(blade,leaf,sm((.44-v)/.24) if j==1 else .99)
        canvas[882:,x0:x1]=blade
    # JPEG export, Standard sRGB. Small roll-off of dark umber to avoid black.
    canvas=np.maximum([74,66,58],np.minimum(canvas,[238,228,215]))/255
    rgba=np.ones((1024,1024,4),dtype='f')
    rgba[:,:,:3]=np.where(canvas>.04045,((canvas+.055)/1.055)**2.4,canvas/12.92)[::-1]
    im=bpy.data.images.new('ink',1024,1024,alpha=False,float_buffer=True)
    im.pixels.foreach_set(rgba.ravel())
    im.update()
    scene=bpy.context.scene
    scene.view_settings.view_transform='Standard'
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.quality=97
    im.save_render(str(Path('tmp/set.jpg').resolve()),scene=scene)
    bpy.data.images.remove(im)
