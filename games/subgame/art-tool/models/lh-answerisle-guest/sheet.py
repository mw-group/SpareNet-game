"""Turnaround of the round-tripped GLB. Workbench Flat, with a paper ground under the cutouts."""
import bpy, os
from mathutils import Vector
from math import sin,cos,pi
import numpy as np
def sheet():
    scene=bpy.context.scene
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='FLAT'
    scene.display.shading.color_type='TEXTURE'
    scene.display.shading.show_specular_highlight=False
    scene.display.shading.show_object_outline=False
    scene.display.render_aa='16'
    scene.view_settings.view_transform='Standard'
    scene.render.film_transparent=True
    scene.render.image_settings.color_mode='RGBA'
    scene.render.image_settings.file_format='PNG'
    scene.render.resolution_percentage=100
    meshes=[o for o in scene.objects if o.type=='MESH']
    for obj in meshes:
        for mat in obj.data.materials:
            n=mat.node_tree.nodes
            n.active=next(t for t in n if t.type=='TEX_IMAGE')
    points=np.array([tuple(v.co) for o in meshes for v in o.data.vertices])
    bpy.ops.object.camera_add()
    cam=scene.camera=bpy.context.object
    def shot(w,h,n=2):
        scene.render.resolution_x=w*n;scene.render.resolution_y=h*n
        file=os.path.abspath('tmp/turn.png')
        scene.render.filepath=file
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(file,check_existing=False)
        arr=np.empty(w*h*4*n*n,'f')
        im.pixels.foreach_get(arr)
        bpy.data.images.remove(im)
        rgba=arr.reshape(h*n,w*n,4)[::-1].copy()
        rgba[:,:,:3]*=rgba[:,:,3:]
        return rgba.reshape(h,n,w,n,4).mean(axis=(1,3))
    def grid(w,h):
        y,x=np.indices((h,w),dtype='f')
        return x+.5-w*.5,h*.5-y-.5
    H,W=1774,1600
    canvas=np.empty((H,W,4),'f');canvas[:,:,3]=1
    paper=canvas[:,:,:3]
    y,x=np.indices((H,W),dtype='f')
    paper[:]=np.where((y<1040)[:,:,None],np.array([254,250,239])-np.array([0,4,11])*((1-np.cos(y*pi/520))*.5)[:,:,None]**2,
                       np.array([226,242,233])-np.array([4,5,7])*((y-1040)/734)[:,:,None])/255
    paper+=np.random.default_rng(54).normal(0,.002,(H,W,1))
    def render(cx,cy,w,h,az,el,span=0,dist=0,look=None,sky=False):
        a,e=az*pi/180,el*pi/180
        f=np.array([sin(a)*cos(e),-cos(a)*cos(e),sin(e)])
        right=np.array([cos(a),sin(a),0])
        up=np.cross(f,right)
        if look==None:
            look=np.array([0,-.25,1.76])
            for _ in range(4):
                local=points-look
                u=local@right;v=local@up
                if dist:
                    k=dist/(dist-local@f)
                    u*=k;v*=k
                look+=(u.min()+u.max())*.5*right+(v.min()+v.max())*.5*up
        if not span:span=max(np.ptp(u)*1.151,np.ptp(v)*w/h*1.239)
        perp=np.array(look)
        cam.location=Vector(perp+f*(dist or 30))
        cam.rotation_euler=(-Vector(f)).to_track_quat('-Z','Y').to_euler()
        if dist:
            cam.data.type='PERSP'
            cam.data.lens=36*dist/span
        else:
            cam.data.type='ORTHO'
            cam.data.ortho_scale=span
        pix=shot(w,h)
        target=paper[cy-h//2:cy+h//2,cx-w//2:cx+w//2]
        if not sky:
            def project(P):
                q=np.array(P)-perp
                return np.array([q@right,q@up])*max(w,h)/span*(dist/(dist-q@f) if dist else 1)
            X,Y=grid(w,h)
            def footprint(poly,depth=-.05):
                ps=[project([x,y,depth]) for x,y in poly]
                ds=np.full((h,w),1.e8,'f')
                for i,(a,b) in enumerate(ps):
                    dx,dy=ps[i-1]-ps[i];t=np.clip(((X-a)*dx+(Y-b)*dy)/(dx*dx+dy*dy),0,1)
                    ds=np.minimum(ds,(X-a-dx*t)**2+(Y-b-dy*t)**2)
                return ds
            ds=footprint([(-2.68,1.57),(-2.68,-1.57),(2.68,-1.57),(2.68,1.57)])
            dp=footprint([(-1.622,-1.57),(-1.622,-2.61),(1.622,-2.61),(1.622,-1.57)],.003)
            k=w/span/100
            shadow=np.maximum(.143*np.exp(-ds/(24*k)**2)+.26*np.exp(-ds/(6*k)**2),.135*np.exp(-dp/(15*k)**2)+.16*np.exp(-dp/(5*k)**2))
            shadow*=np.clip((h*.5-np.abs(Y))/18,0,1)*np.clip((w*.5-np.abs(X))/18,0,1)
            target*=1-shadow[:,:,None]*[.59,.82,.91]
        target[:]=target*(1-pix[:,:,3:])+pix[:,:,:3]
    render(430,262,860,508,0,3.5,7.82)
    render(1223,262,738,508,90,1.5,6.81)
    render(382,766,764,524,180,4.8,7.33)
    render(1177,780,840,520,-34,12.5,8.24)
    render(272,1223,536,362,34,26,dist=9)
    render(800,1223,528,362,-142,32,dist=9)
    render(1328,1223,536,362,-53,58,dist=9)
    render(276,1583,500,260,-1,1,2.16,2.5,(0,-1.55,1.045),True)
    render(800,1583,500,260,51,14,1.59,2.5,(1.74,-1.95,.815),True)
    render(1324,1583,500,260,-6,1,1.515,2.5,(.935,-2.524,1.383),True)
    for o in meshes:o.hide_render=True
    cam.data.type='ORTHO'
    cam.data.ortho_scale=500
    cam.location=(0,0,100)
    cam.rotation_euler=(0,0,0)
    bpy.ops.object.text_add()
    typ=bpy.context.object
    typ.data.align_x='CENTER';typ.data.align_y='CENTER'
    typ.data.size=24;typ.data.space_character=1.24
    for i,label in enumerate(['APPROACH','GARDEN','ROOFTOP','DOOR','FLOWER BOX','LANTERN']):
        typ.data.body=label
        a=shot(500,48,3)[:,:,3:]
        cx=[276,800,1324][i%3];cy=1410 if i<3 else 1740
        target=paper[cy-24:cy+24,cx-250:cx+250]
        target[:]=target*(1-a)+np.array([.224,.359,.317])*a
    out=bpy.data.images.new('Daylight',W,H)
    out.pixels.foreach_set(canvas[::-1].ravel())
    out.filepath_raw=os.path.abspath('out/sheet.png');out.file_format='PNG';out.save()
