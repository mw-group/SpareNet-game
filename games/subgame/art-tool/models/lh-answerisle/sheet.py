# Compose a comparison board from emission renders of the re-imported GLB.
import bpy
import numpy as np
from pathlib import Path
from mathutils import Vector
def board(s,setup,look,action,body,root):
    setup()
    s.cycles.samples=6
    W,H=1600,1110
    yy,xx=np.mgrid[0:H,0:W]
    out=np.ones((H,W,4),'f')
    canvas=out[:,:,:3]
    top=yy>=424
    def layer(a):return a[:,:,None]
    canvas[:]=np.where(layer(top),[251,245,229],[225,239,228])
    canvas[:]+=layer(np.where(top,(yy-650)/480,(yy-250)/425))*[3,5,11]
    canvas[:]+=layer(np.random.default_rng(32).normal(0,.6,top.shape))
    canvas[:]/=255
    def render(w,h,name):
        # Every rendered pixel is an emission sample. Use a 2x film for fine ink and edge coverage.
        s.render.resolution_x=2*w;s.render.resolution_y=2*h
        s.render.filepath=str(root/f'tmp/board-{name}.png')
        bpy.ops.render.render(write_still=True)
        img=bpy.data.images.load(s.render.filepath,check_existing=False)
        raw=np.zeros(4*w*h*4,'f')
        img.pixels.foreach_get(raw)
        rgba=raw.reshape(h*2,w*2,4)
        rgba[:,:,:3]*=rgba[:,:,3:]
        result=rgba.reshape(h,2,w,2,4).mean((1,3))
        bpy.data.images.remove(img)
        return result
    def place(img,ox,oy):
        H,W=img.shape[:2]
        patch=canvas[oy:oy+H,ox:ox+W]
        patch[:]=img[:,:,:3]+patch*(1-img[:,:,3:])
    def tile(w,h,cx,by,az,el,scale,motion=None,number=0):
        if motion:action(motion,number)
        look(az,el,width=scale)
        # center subject in view at a constant scale per row
        b=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        co=np.array([v.co for v in b.data.vertices])
        rot=np.array(s.camera.rotation_euler.to_matrix())
        local=co@rot
        low=local.min(0);high=local.max(0)
        mid=(low+high)*.5
        mid[1]=low[1]+scale/2-19*scale/h
        look(az,el,tuple(rot@mid),scale)
        pic=render(w,h,motion or str(az))
        nz=np.argwhere(pic[:,:,3]>.1)
        print('panel',motion or az,nz.min(0),nz.max(0))
        x0=int(cx)-w//2
        X=xx[by:by+h,x0:x0+w]-cx;Y=yy[by:by+h,x0:x0+w]-by-19
        foot=local[local[:,1]<low[1]+.12,0].mean()-mid[0]
        offset=foot*h/scale
        blur=120 if motion==None else 69
        feet=(X-offset)/blur
        shadow=.14*np.exp(-feet**2-(Y/(blur*.088))**2)+.08*np.exp(-feet**2*2.9-(Y/(blur*.045))**2)
        shadow*=np.clip((w/2-np.abs(X))/26,0,1)
        canvas[by:by+h,x0:x0+w]*=1-layer(shadow)*[.65,.87,.98]
        place(pic,x0,by)
    for j,(az,el) in enumerate([(0,0),(90,0),(180,0),(-36,6)]):
        tile(400,650,204+j*397,444,az,el,1.81)
    poses=[('walk',5,-135,28),('wave',17,6,4),('fish',32,55,5),('pick',7,42,5),('sit',26,-32,8),('cheer',11,19,-2)]
    for j,(name,f,az,el) in enumerate(poses):
        tile(260,361,137+j*265,48,az,el,2.01,name,f)
    body.hide_render=True
    look(0,0,(0,0,0),16)
    for j,(name,*_) in enumerate(poses):
        bpy.ops.object.text_add(location=((137+j*265-800)/100,0,0),rotation=(np.pi/2,0,0))
        label=bpy.context.object
        label.data.body=name.upper()
        label.data.size=.234
        label.data.space_character=1.26
        label.data.align_x='CENTER'
        label.data.align_y='CENTER'
    text=render(1600,42,'lettering')
    text[:,:,:3]=np.array([.22,.345,.313])*text[:,:,3:]
    place(text,0,16)
    img=bpy.data.images.new('Turnaround',width=W,height=H,alpha=False)
    img.pixels.foreach_set(np.clip(out,0,1).ravel())
    img.file_format='PNG'
    img.filepath_raw=str(root/'out/sheet.png')
    img.save()
