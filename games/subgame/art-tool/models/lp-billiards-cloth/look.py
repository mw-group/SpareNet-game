from make import clear, camera, snap, get, unlit
import bpy
import numpy as np
from nap import save_rgb
from pathlib import Path
def render(scene,c,eye,aim,span,w,h,file='proof',lens=None):
    camera(scene,eye,span,w,h,aim,lens=lens)
    name='tmp/'+file+'.png'
    snap(scene,name)
    image=bpy.data.images.load(str(Path(name).resolve()),check_existing=False)
    pixels=np.empty(h*w*4,dtype='f')
    image.pixels.foreach_get(pixels)
    bpy.data.images.remove(image)
    pixels=pixels.reshape((h,w,4))[::-1]
    rgb=pixels[:,:,:3]
    return 255*rgb,pixels[:,:,3]
def box(canvas,xy,data,shadow=0):
    col,a=data
    x,y=xy
    h,w=a.shape
    target=canvas[y:y+h,x:x+w]
    if shadow:
        for scale,opacity,offset in [(1.12,.19,1.0),(.32,.38,.67)]:
            radius=shadow*scale
            # Tiny contact penumbra for the proofing page only.
            dx=np.fft.fftfreq(w)
            dy=np.fft.fftfreq(h)
            k=np.exp(-2*np.pi**2*radius**2*(dy[:,None]**2+dx**2))
            mask=np.fft.ifft2(np.fft.fft2(a)*k).real
            mask=np.roll(mask,int(shadow*offset),axis=0)
            target+=(np.array([59,31,28])-target)*(opacity*mask)[...,None]
    target+=(col-target)*a[...,None]
def viewstrip(c):
    scene=clear()
    ob=get('out',c)
    unlit(ob)
    scene.cycles.samples=8
    canvas=np.full((1230,1400,3),[244,236,219],'f')
    for x,y,w,h,eye,aim,span in [
        (0,0,1400,590,(-1.9,-4.5,2.25),(0,0,0),3.16),
        (0,590,700,370,(1.9,3.5,2.51),(0,0,0),3.2),
        (700,590,700,370,(.43,.62,.38),(1.24,.617,.001),.41),
        (0,960,700,135,(0,-3,.1),(0,0,0),2.91),
        (0,1095,700,135,(0,3,.1),(0,0,0),2.91),
        (700,960,380,135,(3,0,.098),(0,0,0),1.63),
        (700,1095,380,135,(-3,0,.098),(0,0,0),1.63),
        (1080,960,320,270,(-1.05,1.45,2.6),(0,0,0),3.36)]:
        data=render(scene,c,eye,aim,span,w,h)
        box(canvas,(x,y),data)
    save_rgb(str(Path(f'tmp/{c}-studies.png').resolve()),canvas[::-1])

def caption(c):
    scene=clear()
    scene.cycles.samples=12
    font=bpy.data.curves.new('Caption','FONT')
    font.align_x='LEFT'
    font.align_y='CENTER'
    font.space_character=1.09
    font.body='felt-'+c
    font.size=.42
    obj=bpy.data.objects.new('Label',font)
    scene.collection.objects.link(obj)
    m=bpy.data.materials.new('Ink')
    nt=m.node_tree
    sh=nt.nodes.new('ShaderNodeEmission')
    sh.inputs[0].default_value=(.043,.031,.02,1)
    nt.links.new(sh.outputs[0],nt.nodes.get('Material Output').inputs[0])
    obj.data.materials.append(m)
    return down(render(scene,c,(0,0,5),(1.4,0,0),3,900,180),3)

def down(data,n):
    col,a=data
    h,w=a.shape[0]//n,a.shape[1]//n
    def mean(f):
        return f.reshape(h,n,w,n,-1).mean(axis=(1,3))
    mask=mean(a)
    return mean(col*a[:,:,None])/np.maximum(1.e-8,mask),mask[:,:,0]

def sheet(colors):
    shades={'blue':[44,86,121],'green':[25,104,69],'wine':[132,25,48],'sand':[178,116,59]}
    H=534
    ys,xs=np.ogrid[:H*len(colors),:1600]
    light=np.exp(-((xs-860)/973)**2-((ys-1050)/2620)**2)
    canvas=np.array([236,225,206])+np.array([14.,18.,22.])*light[...,None]
    for i,c in enumerate(colors):
        y=H*i
        if i:
            canvas[y,56:1544]=[205,184,150]
        label=caption(c)
        scene=clear()
        scene.cycles.samples=7
        ob=get('out',c)
        unlit(ob)
        def proof(w,h,eye,span,aim=(0,0,0),n=2):
            return down(render(scene,c,eye,aim,span,w*n,h*n),n)
        hero=proof(986,H,(-1.55,-4,3.08),3.21)
        box(canvas,(6,y),hero,13)
        reverse=proof(604,236,(-1.45,4.25,1.88),3.15)
        box(canvas,(966,y+18),reverse,9)
        box(canvas,(99,y+35),label)
        yy,xx=np.mgrid[-19:20,-25:26]
        monogram=canvas[y+46:y+85,45:96]
        d=(np.abs(xx)+np.abs(yy)*1.29)
        for r,col in [(21,[168,120,59]),(17.9,[251,236,201]),(14,shades[c]),(6.6,[240,201,120])]:
            monogram+=(np.array(col)-monogram)*np.clip(r-d+.5,0,1)[...,None]
        # Close views use the same emission shader as the long views.
        ex=1000
        ey=y+268
        w,h=536,216
        if c in ('green','wine'):
            detail=proof(w,h,(0,-.218,.33),.343,(0,.621,.014))
        else:
            detail=proof(w,h,(-.232,-.232,.427),.357,(1.223,.588,.012))
        canvas[ey-3:ey+h+3,ex-3:ex+w+3]=[191,164,122]
        canvas[ey-2:ey+h+2,ex-2:ex+w+2]=[255,248,224]
        box(canvas,(ex,ey),detail)
    save_rgb(str(Path('out/sheet.png').resolve()),canvas[::-1])
