import bpy, numpy as np
from mathutils import Matrix,Vector
from math import pi
def plane(image,W,H):
    # Flat backdrop for the orthographic workbench camera
    px=bpy.data.images.new('Court backdrop',width=W,height=H,alpha=False)
    grid=np.ones((H,W,4),'f')
    grid[:,:,:3]=image[::-1].clip(0,255)/255
    px.pixels.foreach_set(grid.ravel());px.update()
    m=bpy.data.meshes.new('Backdrop')
    m.from_pydata([(-W/2,470,-H/2),(W/2,470,-H/2),(W/2,470,H/2),(-W/2,470,H/2)],[],[(0,1,2,3)])
    uv=m.uv_layers.new()
    uv.data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],'f'))
    ma=bpy.data.materials.new('Paper');ma.use_nodes=True
    nt=ma.node_tree
    t=nt.nodes.new('ShaderNodeTexImage');t.image=px;nt.nodes.active=t
    m.materials.append(ma)
    ob=bpy.data.objects.new('Backdrop',m);bpy.context.scene.collection.objects.link(ob)
    return ob
def sheet(root,scene,obj,arm,setup,face,action,photo,small=False):
    obj.hide_render=True
    W,H=(1440,520) if small else (1600,1340)
    cam=setup();face(cam,(0,0,0),0)
    cam.data.ortho_scale=W;cam.location.y=-1800
    cam.data.clip_start=1;cam.data.clip_end=5000
    scene.render.resolution_x=W;scene.render.resolution_y=H
    scene.render.resolution_percentage=100
    scene.display.render_aa='32'
    y,x=np.ogrid[:H,:W]
    def gaussian(x0,y0,rx,ry):
        return np.exp(-((x-x0)/rx)**2-((y-y0)/ry)**2)
    field=gaussian(810,620,1040,620)
    C=np.where((y<905)[:,:,None],np.array([238,242,237]),np.array([197,229,225]))+field[:,:,None]*np.array([10,6,2])
    C+=(gaussian(720,1160,850,245)*(y>904))[:,:,None]*np.array([10,4,3])
    if small:C=np.zeros((H,W,3))+np.array([158,214,216])+y[:,:,None]/H*np.array([82,15,-25])
    collection=[]
    def insert(act,f,yaw,tilt,cx,base,h,w,drop=0,scale=None):
        nonlocal C
        if act:action(act,f)
        else:arm.data.pose_position='REST';bpy.context.view_layer.update()
        m=photo();o=bpy.data.objects.new('study',m)
        scene.collection.objects.link(o)
        R=Matrix.Rotation(-tilt,4,'X')@Matrix.Rotation(-yaw,4,'Z')
        p=np.array([R@v.co for v in m.vertices])
        if not scale:scale=min(h/np.ptp(p[:,2]),w/np.ptp(p[:,0]))
        centre=(p[:,0].max()+p[:,0].min())/2
        loc=Vector((cx-W/2-centre*scale,0,H/2-base-p[:,2].min()*scale))
        o.matrix_world=Matrix.Translation(loc)@Matrix.Scale(scale,4)@R
        collection.append(o)
        ww=np.ptp(p[:,0])*scale
        print(act,f,'height',round(np.ptp(p[:,2])*scale,1),'width',round(ww,1))
        shadow=gaussian(cx,base+drop,ww*.42+25,10 if act else 13)*(.13 if drop<9 else .085)
        if not drop:
            for side in (-1,1):
                cloud=p[(p[:,2]<p[:,2].min()+.036)&(np.array([v.co.x for v in m.vertices])*side>0)]
                if len(cloud)<3:continue
                shadow+=gaussian(cx+(np.mean(cloud[:,0])-centre)*scale,base,np.ptp(cloud[:,0])*scale*.64+4,5 if not act else 3)*.115
        C-=shadow[:,:,None]*np.array([158,126,110])
    if small:
        for i,(d,f,a) in enumerate([(3,'idle',-.2),(5,'ready',pi),(6,'run',pi-.28),(7,'block',pi),(8,'idle',pi)]):
            insert(f,9,a,.07,i*275+173,477,0,0,scale=700/d)
    else:
        for cx,a in [(225,0),(591,pi/2),(961,pi),(1363,.71)]:
            insert(None,0,a,.022,cx,854,810,374)
        insert('ready',8,-.46,.04,121,1294,313,196)
        insert('dive',10,1.24,.055,402,1248,170,350,44)
        insert('run',12,-.93,.04,723,1282,323,244,11)
        insert('block',9,.55,.025,980,1288,350,204,6)
        insert('spike',11,-.24,.025,1219,1261,324,213,33)
        insert('cheer',9,.29,.03,1467,1282,336,230,12)
    collection.append(plane(C,W,H))
    scene.render.filepath=root+('/tmp/distance.png' if small else '/out/sheet.png')
    bpy.ops.render.render(write_still=True)
    for o in collection+[cam]:bpy.data.objects.remove(o,do_unlink=True)
