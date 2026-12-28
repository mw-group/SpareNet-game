"""Orthographic model sheet, sampled from a fresh Blender import of the deliverable."""
import bpy
import numpy as np
from math import sin,cos,pi,radians
from mathutils import Vector
from atlas import linear
from pose import action

def present(a,m,cam,scene,shot,save):
    scene.display.shading.color_type='TEXTURE'
    scene.display.render_aa='16'
    for mat in m.data.materials:
        ns=mat.node_tree.nodes
        ns.active=next(n for n in ns if n.type=='TEX_IMAGE')
    def view(az,el,w,h,zoom,c=(0,.015,.56)):
        render=shot(cam,az,el,c,zoom,w*2,h*2)
        return render.reshape(h,2,w,2,4).mean((1,3))
    def panel(w,h,row):
        y,x=np.mgrid[0:h,0:w]
        y=y/h;x=x/w
        if row==0:
            c=np.array([212,228,229])+np.exp(-((x-.48)*1.6)**2-((y-.47)*1.32)**2)[:,:,None]*[26,17,13]
            c+=y[:,:,None]*[6,4,2]
        else:
            c=np.array([186,210,213])+np.exp(-((x-.5)*1.6)**2-((y-.3)*1.2)**2)[:,:,None]*[22,18,15]
        return linear(c)
    def mount(bg,image,x,y,width,depth,bias=0):
        h,w=image.shape[:2]
        y0=y-h//2;x0=x-w//2
        dst=bg[y0:y0+h,x0:x0+w]
        alpha=image[:,:,3:4]
        nz=np.where(alpha[:,:,0]>.45)
        if len(nz[0]):
            bottom=np.max(nz[0])
            r,c=np.mgrid[:h,:w]
            shadow=np.exp(-((r-bottom+depth*.45)/depth)**2-((c-w*.5-bias)/width)**2)
            dst*=1-shadow[:,:,None]*[.26,.225,.21]
        dst[:]=image[:,:,:3]+dst*(1-alpha)
    def file(path,c):
        save(path,np.dstack([c,np.ones(c.shape[:2])]))
    top=panel(1600,594,0)
    for i,(az,el) in enumerate([(0,0),(90,0),(180,9),(-37,12)]):
        body=view(az,el,400,594,1.27,(0,.035,.56))
        mount(top,body,i*400+200,297,109,12,0)
    low=panel(1600,369,1)
    moments=[('chop',1,19,14),('scrub',8,-45,24),('hold',30,42,13),('haul',11,-125,22),('walk',4,-34,10),('glad',6,-12,13)]
    for i,(name,f,az,el) in enumerate(moments):
        action(a,name,f)
        body=view(az,el,266,366,1.48,(0,0,.58))
        mount(low,body,round((i+.5)*1600/6),183,64,8,0)
    file('out/sheet.png',np.vstack((top,low)))
    # 720 px game viewport, ~50 degree vertical FOV. Camera at 7.5 m.
    game=panel(820,220,1)
    for i,(name,f,az) in enumerate([('chop',3,-29),('walk',11,35),('haul',4,161),('glad',9,-34)]):
        action(a,name,f)
        body=view(az,36,204,220,2.136)
        mount(game,body,103+204*i,110,34,6)
    file('tmp/game.png',game)
