import numpy as np
import bpy
from math import pi
from mathutils import Matrix
def arrange(obs,emission,render,quality):
    w,h=1600,1580
    vs=np.array([tuple(o.matrix_world@v.co) for o in obs for v in o.data.vertices])
    views=[]
    # Studio sweep with soft contact shadows projected onto the display ground only.
    v,u=np.mgrid[0:h,0:w].astype(np.float32)
    shade=.13*((u/w-.42)**2+(v/h-.34)**2)
    sky=np.array([.869,.889,.856],np.float32)[None,None,:]-shade[:,:,None]
    sky-=np.array([.116,.077,.055],np.float32)[None,None,:]*(1-v/h)[:,:,None]**2
    def add(x,y,width,azim,elev):
        mat=np.array((Matrix.Rotation((elev-90)*pi/180,4,'X')@Matrix.Rotation(azim*pi/180,4,'Z')).to_3x3())
        pts=vs@mat.T
        mid=(pts.min(0)+pts.max(0))*.5
        s=float(width/np.ptp(pts[:,0]))
        low=y+np.ptp(pts[:,1])*s*.5
        print('extent',x,2*y-low,low,s)
        views.append((x,y,s,azim,elev))
        xx=(u-x)/s+mid[0]
        yy=(y-v)/s+mid[1]
        def spot(a,b,wx,wy,f,slant=0):
            pos=mat@np.array([a,b,-1.355])
            dx=xx-pos[0]
            dy=yy-pos[1]-slant*dx
            alpha=f*np.exp(-((dx/wx)**2+(dy/wy)**2))
            sky[:]-=alpha[:,:,None]*np.array([1,.995,.94],np.float32)
        fall=max(.037,np.sin(elev*pi/180))
        spot(0,.15,2.68,.15+1.38*fall,.074)
        spot(0,.02,1.75,.082+1.06*fall,.13)
        spot(.16,-1.7,.415,.049+.3*fall,.202)
        for side in (-1,1):
            spot(.964*side,.097,.496,.063+.285*fall,.142)
            spot(.96*side,.095,.19,.021+.123*fall,.103)
    add(800,429,1460,-44,18)
    add(415,1041,708,-90,0)
    add(1189,1041,717,145,25)
    add(415,1408,708,0,0)
    add(1189,1408,717,180,0)
    img=bpy.data.images.new('sweep',w,h,alpha=False,float_buffer=True)
    field=np.ones((h,w,4),np.float32)
    field[:,:,:3]=sky[::-1]
    img.pixels.foreach_set(field.ravel())
    mat=bpy.data.materials.new('studio')
    emission(mat,img)
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,-2750))
    bg=bpy.context.object
    bg.scale=(w+3,h+3,1)
    bg.data.materials.append(mat)
    render(obs,'out/sheet',w,h,views,samples=quality)
