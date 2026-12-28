import os, math, bpy, numpy as np
from math import pi
from mathutils import Matrix,Vector
def setup(sc,arm,body):
    # Poses for review come from the delivered file
    arm.animation_data.action=None
    for t in arm.animation_data.nla_tracks:t.mute=True
    body.hide_render=True
    mat=body.data.materials[0]
    mat.node_tree.nodes.active=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
def pose(sc,arm,body,name,frame):
    arm.data.pose_position='POSE' if name else 'REST'
    arm.animation_data.action=bpy.data.actions[name] if name else None
    sc.frame_set(frame)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    mod=body.evaluated_get(dg)
    me=bpy.data.meshes.new_from_object(mod,depsgraph=dg)
    ob=bpy.data.objects.new('view',me)
    sc.collection.objects.link(ob)
    return ob
def layout(sc,arm,body,shots,w,h,cam,path,fac=1):
    cam.location=(0,-15,0)
    cam.rotation_euler=(pi/2,0,0)
    cam.data.ortho_scale= max(w,h)/200
    sc.render.resolution_x=w*fac
    sc.render.resolution_y=h*fac
    rects=[]
    for name,f,rot,pitch,x,y,W,H in shots:
        o=pose(sc,arm,body,name,f)
        R=Matrix.Rotation(pitch,4,'X')@Matrix.Rotation(rot,4,'Z')
        xyz=np.array([R@v.co for v in o.data.vertices])
        xx,yy,zz=xyz.T
        s=min(W/np.ptp(xx),H/np.ptp(zz))
        tx=(x-w/2)-(max(xx)+min(xx))*s/2
        tz=(h/2-y)-(max(zz)+min(zz))*s/2
        o.matrix_world=Matrix.Translation((tx/200,0,tz/200))@Matrix.Scale(s/200,4)@R
        rects.append((x,y,np.ptp(xx)*s,np.ptp(zz)*s))
    sc.render.filepath=os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
    return rects
def preview(sc,arm,body,cam):
    setup(sc,arm,body)
    shots=[]
    for i,(name,f,ang) in enumerate([('catch',3,-.45),('cheer',17,-.3),('diveL',15,-.15),('diveR',17,0),('draw',3,0),('fall',15,-.85),('hold',8,-.6),('idle',20,.7),('kick',7,-.6),('pass',7,.65),('ready',15,0),('run',5,-.43),('sad',35,0),('slide',10,-.64),('sprint',5,.95),('step',9,.62),('throw',8,-.48),('kick',9,.65),('sprint',9,-1),('cheer',23,.54)]):
        shots.append((name,f,ang,.25,(i%5+.5)*360,(i//5+.5)*440,345,420))
    layout(sc,arm,body,shots,1800,1760,cam,'tmp/moves.png')
def check(sc,arm,body,cam):
    setup(sc,arm,body)
    shots=[]
    for i,(name,f,ang) in enumerate([('kick',5,-.18),('kick',5,-1.32),('kick',5,1.35),('sprint',9,.45),('slide',15,-1.4),('slide',15,1.1),('fall',21,.53),('fall',21,-1.4),('diveL',23,-.34),('diveR',23,.2),('sad',89,.36),('hold',31,1.07)]):
        shots.append((name,f,ang,.21,(i%4+.5)*460,(i//4+.5)*485,440,460))
    layout(sc,arm,body,shots,1840,1455,cam,'tmp/check.png')
def label(sc,text,x,y,W,H):
    data=bpy.data.curves.new('caption','FONT')
    data.body=text.upper()
    data.align_x='CENTER'
    data.align_y='CENTER'
    data.size=.137
    data.space_character=1.27
    o=bpy.data.objects.new('title',data)
    sc.collection.objects.link(o)
    m=bpy.data.materials.new('ink')
    m.diffuse_color=(.057,.105,.134,1)
    o.data.materials.append(m)
    o.location=((x-W/2)/200,0,(H/2-y)/200)
    o.rotation_euler.x=pi/2
def finish(sc,path,rects,factor,names=None,final=True):
    import paint
    im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    w,h=im.size
    data=np.empty(w*h*4,dtype='f')
    im.pixels.foreach_get(data)
    layer=data.reshape(h, w, 4)[::-1].copy()
    W=w//factor;H=h//factor
    y,x=np.ogrid[:H,:W]
    # studio ground and shadows belong only to the presentation sheet
    if final:
        bg=np.empty((H,W,3),'f')
        bg[:767,:,:]=[241,240,231]
        bg[767:,:,:]=[209,224,223]
        bg+=((np.exp(-((x-780)/920)**2-((y-333)/420)**2)-.31)*12)[:,:,None]
        bg[767]+=np.array([-.0,-2.,-2.])
        bg[768:]+=((y[768:]-767)/44.)[:,:,None]
        bg[:767]-=np.exp(-((y[:767]-767)/79)**2)[:,:,None]*6
    else:
        bg=np.ones((H,W,3),'f')*np.array([132,182,112])
    for i,(u,v,bw,bh) in enumerate(rects):
        if i<4 and final:
            width=[202,162,202,176][i]
            off=[0,-7,0,18][i]
            yb=v+bh/2
            shadow=np.exp(-((x-u-off)/(width*.76))**2-((y-yb)/20)**2)*.126
            for dx in [[-42,42],[-15],[-42,42],[-22,44]][i]:
                shadow+=.285*np.exp(-((x-u-off-dx)/(width*.257))**2-((y-yb)/7)**2)
        else:
            yb=v+bh/2
            width=bw*.44
            shadow=np.exp(-((x-u)/(width+6))**2-((y-yb)/10)**2)*.14
            shadow+=np.exp(-((x-u)/(.6*width+6))**2-((y-yb)/4)**2)*.094
        bg*=1-shadow[...,None]*np.array([.9,.96,1.0])
    alpha=layer[:,:,3:]
    fg=layer[:,:,:3]
    if final:
        # raster lettering from the same Workbench pass
        fg[int(1096*factor):]=np.array([.265,.343,.365])
    layer=(alpha*fg*255).reshape(H,factor,W,factor,3).mean((1,3))
    a=alpha.reshape(H,factor,W,factor,1).mean((1,3))
    final_img=layer+bg*(1-a)
    # gentle reduction sharpening
    low=sum(np.roll(final_img,d,(0,1)) for d in [(0,1),(1,0),(0,-1),(-1,0)])*.25
    final_img=final_img+.15*(final_img-low)
    dst=paint.save(final_img,'sheet' if final else 'game')
    if final:os.replace(dst,'out/sheet.png')
def sheet(sc,arm,body,cam):
    setup(sc,arm,body)
    W=1600;H=1152
    shots=[(None,1,r,0,x,379,480,682) for x,r in zip([249,597,939,1376],[0,pi/2,pi,-.745])]
    bottom=[('run',13,.6),('pass',5,.45),('kick',5,-.65),('slide',9,.82),('sprint',3,-1.05),('cheer',17,-.29)]
    for i,(name,f,rot) in enumerate(bottom):
        x=(i+.5)*W/6
        shots.append((name,f,rot,.32,x,944,247,289))
        label(sc,name,x,1113,W,H)
    r=layout(sc,arm,body,shots,W,H,cam,'tmp/wb.png',2)
    finish(sc,'tmp/wb.png',r,2,bottom)
def game(sc,arm,body,cam):
    setup(sc,arm,body)
    shots=[]
    for i,(name,f) in enumerate([('run',5),('catch',3),('sprint',7),('kick',7),('cheer',15),('ready',9),('step',7),('pass',9)]):
        # 1080p vertical field of view 49 degrees at 8 through 15 metres
        size=1080*1.67/(2*(8+i)*math.tan(math.radians(24.5)))
        shots.append((name,f,i*.785,.68,108+i*196,160,size,size))
    r=layout(sc,arm,body,shots,1600,320,cam,'tmp/distance.png',2)
    finish(sc,'tmp/distance.png',r,2,final=False)
def pick(sc,arm,body,cam):
    setup(sc,arm,body)
    shots=[]
    for i,(name,angles) in enumerate([('run',[.4,-.55,-.64,.4,.57,-.8,.7,.88]),('pass',[.4,-.4,.7,.7,-.75,.38,-.3,-.6]),('kick',[.24,.61,-.45,-.66,.7,.44,-.5,.41]),('slide',[-.36,-.62,.7,-.86,.85,-.38,-.77,-.14]),('sprint',[.63,-.76,.54,-.81,.60,-.91,.84,-.52])]):
        for j,r in enumerate(angles):
            f=[[1,3,5,7,9,11,13,15],[3,4,5,6,6,7,8,9],[4,5,5,6,7,8,9,10],[5,7,9,10,11,12,13,15],[1,3,5,6,7,8,9,11]][i][j]
            shots.append((name,f,r,.32,112+225*j,135+270*i,221,262))
    layout(sc,arm,body,shots,1800,1350,cam,'tmp/pick.png')
def closeup(sc,arm,body,cam):
    setup(sc,arm,body)
    cam.location=(0,-15,0)
    cam.rotation_euler=(pi/2,0,0)
    cam.data.ortho_scale=1.72
    sc.render.resolution_x=1950
    sc.render.resolution_y=805
    for x,ang,tilt in [(-.6,.05,0),(-.013,-1.46,0),(.58,-.58,.38)]:
        o=pose(sc,arm,body,None,1)
        o.matrix_world=Matrix.Translation((x,0,.035))@Matrix.Rotation(tilt,4,'X')@Matrix.Rotation(ang,4,'Z')@Matrix.Translation((0,0,-1.406))
    sc.render.filepath=os.path.abspath('tmp/close.png')
    bpy.ops.render.render(write_still=True)
