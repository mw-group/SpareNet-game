import bpy,os,numpy as np
from math import *
from mathutils import Vector
import paint,rig
def camera(body,aa='8'):
    global sc,cam
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH';sc.display.render_aa=aa
    sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_cavity=False;sh.show_specular_highlight=False
    sc.render.film_transparent=True;sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.render.resolution_percentage=100
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
def shot(w,h,a=0,el=0,mid=(0,0,1.365),width=.57,dist=1.7):
    sc.render.resolution_x=w;sc.render.resolution_y=h
    ray=Vector((sin(radians(a)),-cos(radians(a)),el)).normalized()
    cam.location=Vector(mid)+ray*(dist or 4)
    cam.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
    cam.data.type='PERSP' if dist else 'ORTHO'
    size=width*max(1,h/w)
    if dist:cam.data.lens=36*dist/size
    else:cam.data.ortho_scale=size
    sc.render.filepath=os.path.abspath('tmp/exposure.png')
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(sc.render.filepath,check_existing=False)
    pixels=np.empty(4*w*h,dtype='f');im.pixels.foreach_get(pixels);bpy.data.images.remove(im)
    frame=pixels.reshape(h,w,4)[::-1].copy()
    return frame
def preview(o,arm):
    camera(o)
    row=[shot(494,490,a) for a in (0,45,90)]
    row2=[shot(494,490,a,.09,width=.69) for a in (-36,-84,180)]
    im=np.vstack((np.hstack(row),np.hstack(row2)))
    paint.save(im[:,:,:3]*255*im[:,:,3:]+[247,237,219]*(1-im[:,:,3:]),'tmp/faces.png')
def full(o,arm):
    lines=[]
    for angles,name,num in [([0,90,180,-39],None,1),([0,90,15,0],['idle','idle','talk','wave'],[20,20,8,8])]:
        row=[]
        for k,a in enumerate(angles):
            rig.action(arm,name[k] if name else None,num[k] if name else 1)
            row.append(shot(396,593,a,.055,(0,0,.835),1.18,0))
        lines.append(np.hstack(row))
    im=np.vstack(lines)
    paint.save(im[:,:,:3]*255*im[:,:,3:]+[247,237,219]*(1-im[:,:,3:]),'tmp/full.png')
    rig.action(arm,None,1)
def close(o,arm):
    rig.action(arm,None,1)
    im=np.hstack([shot(460,760,a,.024,(0,0,.863),.644,0) for a in (-48,0,-101)])
    paint.save(im[:,:,:3]*255*im[:,:,3:]+[247,237,219]*(1-im[:,:,3:]),'tmp/close.png')
def detail(o,arm):
    rig.action(arm,None,1)
    rows=[np.hstack([shot(368,410,a,.10,(-.432,-.037,.64),.263,0) for a in [-12,-72,-154,22]])]
    for action,frame in [('talk',7),('wave',22)]:
        rig.action(arm,action,frame)
        pt=arm.pose.bones['handL']
        m=pt.head.lerp(pt.tail,.5)
        rows.append(np.hstack([shot(368,410,a,.1,m,.39,0) for a in [0,-59,-140,47]]))
    im=np.vstack(rows)
    paint.save(im[:,:,:3]*255*im[:,:,3:]+[247,237,219]*(1-im[:,:,3:]),'tmp/hands.png')
    rig.action(arm,None,1)
def inspect(o,arm):
    camera(o,'16')
    tex=next(n for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    original=tex.image
    small=original.copy();small.scale(512,512);tex.image=small
    rig.action(arm,'idle',1)
    top=np.hstack([shot(468,411,a,.045,(0,-.04,1.371),.63,1.7) for a in (0,45,90)])
    bottom=np.hstack([shot(351,624,a,.05,(0,0,.87),d*.556,d) for a,d in [(0,2),(-40,2.6),(90,4),(0,20)]])
    im=np.vstack([top,bottom]);paint.save(im[:,:,:3]*255*im[:,:,3:]+[164,194,170]*(1-im[:,:,3:]),'tmp/distance.png')
    tex.image=original
    rig.action(arm,None,1)
    bpy.data.objects.remove(cam,do_unlink=True)
def sheet(o,arm,proof=False):
    from sheet import emission
    camera(o,'16')
    emission(o)
    sc.render.engine='CYCLES';sc.cycles.samples=6 if proof else 10
    sc.cycles.max_bounces=0;sc.cycles.use_denoising=False;sc.cycles.device='CPU'
    sc.render.dither_intensity=.34
    W,H=1600,1240
    ss=1 if proof else 2
    paper=np.ones((H,W,3),dtype='f')
    Y,X=np.ogrid[:H,:W]
    paper[:]=[250,244,232] - np.exp(-((Y-732)/188)**2)[:,:,None]*[7,12,16]
    paper[814:]=[230,235,229]-np.exp(-((Y[814:]-1157)/171)**2)[:,:,None]*[4,6,7]
    paper[813]=[181,177,157]
    paper[814:,423:424]=[199,204,190]
    captions=[]
    def drop(x,y,p):
        h,w=p.shape[:2]
        bg=paper[y:y+h,x:x+w]
        p[:,:,:3]*=p[:,:,3:]
        q=p.reshape(h//ss,ss,w//ss,ss,4).mean((1,3))
        bg=paper[y:y+h//ss,x:x+w//ss]
        bg[:]=bg*(1-q[:,:,3:])+q[:,:,:3]*255
    def pose(lt,rt,label,angle,el=.04,name=None,frame=1):
        rig.action(arm,name,frame)
        ray=Vector((sin(radians(angle)),-cos(radians(angle)),el)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        deps=bpy.context.evaluated_depsgraph_get()
        p=np.array([(rot.inverted()@v.co)[:] for v in o.evaluated_get(deps).data.vertices])
        top=829 if name else 12
        bottom=1175 if name else 756
        w=rt-lt;h=bottom-top
        cx=(lt+rt)/2
        dx,dy,dz=np.ptp(p,axis=0)
        center=(p.max(0)+p.min(0))/2
        ppm=min((w-9)/dx,(h-20)/dy) if name else 414
        center[1]=(h/2-24)/ppm
        contact=bottom-24
        if name:
            center[1]=p[:,1].min()+(h/2-11)/ppm
            contact=bottom-11
        xx=cx+(p[:,0]-center[0])*ppm
        yy=top+h/2-(p[:,1]-center[1])*ppm
        # soft grounding on warm matte stock
        def oval(x,y,sx,sy,opacity):
            paper[:]-=opacity*np.exp(-((X-x)/sx)**2-((Y-y)/sy)**2)[:,:,None]*[51,64,78]
        low=yy>yy.max()-.064*ppm
        oval(xx[low].mean(),contact,ppm*.29,ppm*.028,.41)
        for s in [-1,1]:
            fp=rot.inverted()@Vector((s*(.129 if name else .104),-.068,.0))
            x=cx+(fp.x-center[0])*ppm
            y=contact-ppm*fp.y
            oval(x,y,ppm*(.10+.052*abs(ray.x)),ppm*.014,.78)
        m=rot@Vector(center)
        drop(lt,top,shot(w*ss,h*ss,angle,el,m,w/ppm,0))
        captions.append((cx,1203 if name else 775,label,17))
    pose(3,439,'FRONT',0)
    pose(439,769,'SIDE',90)
    pose(769,1203,'BACK',180)
    pose(1203,1597,'THREE QUARTERS',-36,.09)
    pose(432,652,'IDLE',-10,.03,'idle',77)
    pose(653,887,'TALK   /   01',27,.065,'talk',8)
    pose(887,1119,'TALK   /   02',-41,.12,'talk',48)
    pose(1119,1357,'WAVE   /   01',-20,.16,'wave',8)
    pose(1357,1595,'WAVE   /   02',32,.10,'wave',24)
    rig.action(arm,None,1)
    drop(0,814,shot(423*ss,426*ss,-7,.043,(0,-.028,1.354),.51,1.7))
    o.hide_render=True
    m=bpy.data.materials.new('Caption');m.use_nodes=True
    tree=m.node_tree
    em=tree.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(.092,.088,.078,1)
    tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
    for x,y,t,size in captions:
        f=bpy.data.curves.new('caption','FONT')
        f.body=t;f.align_x='CENTER';f.align_y='CENTER';f.size=size;f.space_character=1.36
        obj=bpy.data.objects.new('caption',f);sc.collection.objects.link(obj)
        obj.data.materials.append(m);obj.location=(x-W/2,H/2-y,0)
    # type in the world XY plane
    cam.location=(0,0,20);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=W;cam.data.type='ORTHO'
    sc.render.resolution_x=W*ss;sc.render.resolution_y=H*ss
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(sc.render.filepath,check_existing=False)
    pix=np.empty(4*W*H*ss*ss,dtype='f');im.pixels.foreach_get(pix)
    drop(0,0,pix.reshape(H*ss,W*ss,4)[::-1].copy())
    paint.save(paper,'tmp/proof.png' if proof else 'out/sheet.png')
