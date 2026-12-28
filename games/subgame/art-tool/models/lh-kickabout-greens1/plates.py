import bpy
import numpy as np
from math import radians,sin,cos
from mathutils import Vector
# Supersampled Workbench plates of the re-import, in flat texture mode.
def sheet(snap,pose,center,rig,body,page):
    sc=bpy.context.scene
    sc.display.render_aa='16'
    st=sc.display.shading
    st.light='FLAT'
    st.color_type='TEXTURE'
    st.show_backface_culling=True
    st.show_specular_highlight=False
    rig.data.pose_position='REST'
    y,x=np.mgrid[:1152,:1600]
    lum=1-.038*((x-800)/800)**2-.032*((y-745)/500)**2
    bg=np.where((y>383)[...,None],np.array([248,246,234]),np.array([220,235,222]))
    plate=(bg*lum[...,None]/255).astype('f')
    plate[383]=np.array([.73,.8,.73])
    def add(tile,xc,baseline,shadow=True):
        # fit from visible bounds, preserving scale
        h,w=tile.shape[:2]
        a=tile[:,:,3]
        tile[:,:,:3]*=a[...,None]
        yy,xx=np.where(a>.02)
        if not yy.size:return
        top,bot=yy.max()+1,yy.min()
        left,right=xx.min(),xx.max()+1
        tile=tile[bot:top,left:right]
        h,w=tile.shape[:2]
        tile=np.pad(tile,((0,h%2),(0,w%2),(0,0)))
        tile=tile.reshape(tile.shape[0]//2,2,tile.shape[1]//2,2,4).mean((1,3))
        h,w=tile.shape[:2]
        print('plate',xc,baseline,w,h)
        if shadow:
            span=1 if baseline>380 else .53
            dx=(x-xc)/span;dy=(y-baseline)/span
            strength=.107*np.exp(-((dx/159)**2+(dy/17)**2))+.073*np.exp(-((dx/76)**2+(dy/9)**2))
            if baseline>380:
                columns=np.where(tile[:9,:,3].max(0)>.5)[0]
                if columns.size:
                    for idx in np.array_split(columns,2):
                        strength+=.185*np.exp(-(((dx-idx.mean()+w/2)/47)**2+(dy/5.9)**2))
            plate[:]*=(1-strength[...,None])
        start=xc-w//2
        assert start>=0 and start+w<=1600 and baseline+h<=1152
        dst=plate[baseline:baseline+h,start:start+w]
        dst[:]=tile[:,:,:3]+dst*(1-tile[:,:,3:])
    for xc,az,el in [(218,0,1),(615,90,1),(995,180,1),(1382,-38,5)]:
        add(snap(az,el,990,1520,1.80,(0,0,.786)),xc,434)
    poses=[('run',3,-18,8),('pass',3,27,11),('kick',5,-54,6),('slide',9,-36,8),('sprint',11,45,9),('cheer',15,14,7)]
    for i,(name,k,az,el) in enumerate(poses):
        m=pose(name,k)
        at=center(m)
        add(snap(az,el,724,748,2.02,at),round(140+264*i),67)
    # Label row, rendered separately with the built-in studio font
    body.hide_render=True
    st.color_type='SINGLE';st.single_color=(.073,.124,.108)
    label=bpy.data.curves.new('keys','FONT')
    ob=bpy.data.objects.new('keys',label)
    sc.collection.objects.link(ob)
    ob.rotation_euler.x=radians(90)
    label.align_x='CENTER';label.align_y='CENTER';label.size=.168;label.space_character=1.20
    for i,(name,*_) in enumerate(poses):
        label.body=name.upper()
        add(snap(0,0,380,118,1.16,(0,0,0)),round(140+264*i),28,False)
    body.hide_render=False
    ob.hide_render=True
    st.color_type='TEXTURE'
    page('out/sheet',np.dstack((plate,np.ones(plate.shape[:2],dtype='f'))))
