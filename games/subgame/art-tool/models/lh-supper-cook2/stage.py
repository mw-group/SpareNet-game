import bpy
import numpy as np
from math import *
from mathutils import Matrix,Vector
from pathlib import Path
S=bpy.context.scene

def board(hero,look,mot,mode):
    poses=[]
    if mode=='study':
        W,H=2000,1320
        for row,(anim,frames) in enumerate([('glad',[1,5,9,12,15,18]),('walk',[1,3,5,7,9,11]),('chop',[1,3,5,7,9,11]),('hold',[1,1,1,1,1,1])]):
            for i,f in enumerate(frames):
                yaw=[0,35,105,170,-34,-80][i]
                poses.append((anim,f,yaw,9,166.67+i*333.33,165+row*330,244))
        target='tmp/poses'
    elif mode=='game':
        W,H=1280,600
        for i,anim in enumerate(['glad','chop','walk','hold','scrub','haul','idle','walk','hold','glad','scrub','haul']):
            poses.append((anim,[7,2,9,5,7,3,1,2,4,14,4,8][i],[23,-35,152,-15,28,77,-23,-144,36,12,-19,73][i],34,106.65+i%6*213.33,168+270*(i//6),183 if i<6 else 117))
        target='tmp/game'
    else:
        W,H=1600,970
        poses=[(None,0,0,2,200,297,462),(None,0,-90,2,600,297,462),(None,0,180,2,1000,297,462),(None,0,36,9,1400,297,462)]
        for i,(a,f,yaw,el) in enumerate([('chop',6,-21,25),('scrub',4,40,19),('hold',16,-35,7),('haul',6,134,20),('walk',11,33,9),('glad',14,11,13)]):
            poses.append((a,f,yaw,el,133.33+i*266.667,780,232))
        target='out/sheet'
    # Orthographic board of independently posed, unlit instances. Coordinates in output pixels.
    shadows=[]
    for name,f,yaw,el,sx,sy,size in poses:
        p=mot.pose(name,f) if name else mot.p.copy()
        p=p@np.array((Matrix.Rotation(radians(el),3,'X')@Matrix.Rotation(radians(yaw),3,'Z'))).T
        # camera looks along Y, so positive X rotation looks down
        size=min(size,(313 if mode=='study' else 251 if name else 363)/np.ptp(p[:,0]))
        p*=size
        p[:,0]+=sx-W*.5-(p[:,0].max()+p[:,0].min())/2
        p[:,2]+=H*.5-sy-(p[:,2].max()+p[:,2].min())/2
        copy=hero.data.copy()
        copy.vertices.foreach_set("co",(p/400).astype(np.float32).ravel())
        copy.update()
        inst=bpy.data.objects.new("Study",copy)
        S.collection.objects.link(inst)
        xx=W*.5+p[:,0];yy=H*.5-p[:,2]
        # soft oval contact on the floor
        shadows.append((np.mean(xx[yy>yy.max()-size*.035]),yy.max()-size*.009,size))
    py,px=np.mgrid[0:H,0:W].astype('f')
    sz=py/H
    bg=np.array([222,235,236])+sz[:,:,None]*[14,7,3] if mode=='sheet' else np.array([211,230,226])+sz[:,:,None]*[15,10,13]
    if mode=='sheet':bg-=np.where((py[:,:,None]>593),[28,18,15],0)
    for x,y,s in shadows:
        shade=np.exp(-((px-x)/(s*.215))**2-((py-y)/(s*.026))**2)*.11+np.exp(-((px-x)/(s*.37))**2-((py-y)/(s*.043))**2)*.052
        bg*=1.-shade[:,:,None]
    img=bpy.data.images.new('Stage',width=W,height=H,alpha=False,float_buffer=True)
    px=np.ones((H,W,4),np.float32)
    px[:,:,:3]=((np.clip(bg[::-1]/255,0,1)+.055)/1.055)**2.4
    img.pixels.foreach_set(px.ravel());img.update()
    card=bpy.data.meshes.new('Paper')
    card.from_pydata([(x*W/800,2,z*H/800) for x,z in [(-1,-1),(1,-1),(1,1),(-1,1)]],[],[(0,1,2,3)])
    uv=card.uv_layers.new()
    for i,p in enumerate(((0,0),(1,0),(1,1),(0,1))):uv.data[i].uv=p
    mat=hero.data.materials[0].copy()
    mat.node_tree.nodes.active.image=img
    card.materials.append(mat)
    S.collection.objects.link(bpy.data.objects.new("Paper",card))
    look((0,-10,0),(0,0,0),W/400,W,H)
    S.render.engine='BLENDER_WORKBENCH'
    S.display.shading.light='FLAT'
    S.display.shading.color_type='TEXTURE'
    S.display.shading.show_object_outline=False
    S.display.shading.show_cavity=False
    S.display.render_aa='32'
    S.render.filepath=str(Path(target+'.png').absolute())
    bpy.ops.render.render(write_still=True)
    for ob in list(S.objects):
        if ob.name.startswith(('Study','Paper')):bpy.data.objects.remove(ob,do_unlink=True)
