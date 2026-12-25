import bpy,math,os,numpy as np
from mathutils import Vector
from rig import action
import paint
def setup(body):
    sc=bpy.context.scene
    cam=bpy.data.objects.new('Viewfinder',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.render_aa='8'
    sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_cavity=False;sh.show_specular_highlight=False
    sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.render.resolution_percentage=100
    return cam
def expose(w,h):
    sc=bpy.context.scene
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=os.path.abspath('tmp/view.png')
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(sc.render.filepath,check_existing=False)
    buf=np.empty(w*h*4,'f')
    im.pixels.foreach_get(buf);bpy.data.images.remove(im)
    return buf.reshape(h,w,4)[::-1]
def snap(cam,arm,w,h,angle,center,extent,act=None,f=1,el=0,dist=0):
    action(arm,act,f)
    a=math.radians(angle)
    ray=Vector((math.sin(a),-math.cos(a),el)).normalized()
    cam.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
    cam.location=Vector(center)+ray*(dist or 5)
    cam.data.type='PERSP' if dist else 'ORTHO'
    if dist:cam.data.angle=2*math.atan(extent/(2*dist))
    else:cam.data.ortho_scale=extent
    return expose(w,h)
def strip(shots,name):
    p=np.concatenate(shots,axis=1)
    paint.save(255*(p[:,:,:3]*p[:,:,3:]+np.array([.976,.943,.876])*(1-p[:,:,3:])),'tmp/'+name+'.png')
def proof(body,arm):
    cam=setup(body)
    strip([snap(cam,arm,500,540,k,(0,-.09,1.534),.85,dist=1.7) for k in (0,45,-90)],'heads')
    strip([snap(cam,arm,464,668,k,(0,0,.98),2.05,el=.045) for k in (0,-90,180,-38)],'turn')
    strip([snap(cam,arm,390,565,k,(0,0,.98),2.14,act,f,.08) for k,act,f in [(0,'idle',1),(-40,'talk',12),(30,'talk',48),(0,'wave',7)]],'motion')
def scalecheck(body,arm,im):
    cam=setup(body)
    lo=im.copy()
    lo.scale(512,512)
    node=next(n for n in body.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    node.image=lo
    shots=[]
    for a,t in [(0,2),(-45,2),(144,4),(-25,20)]:
        shots.append(snap(cam,arm,421,684,a,(0,-.02,.97),t*1.17,'idle',1,.06,t))
    strip(shots,'distances')
    strip([snap(cam,arm,430,468,k,(0,-.1,1.543),.83,dist=1.7) for k in (0,-45,-90,45)],'small')
    node.image=im
    for n,poses in enumerate([
        [('idle',22,-16),('talk',5,-22),('talk',12,-48),('talk',21,-7),('talk',45,15),('talk',51,43)],
        [('wave',2,15),('wave',7,-20),('wave',13,-40),('wave',21,-14),('wave',24,17),('wave',25,-52)]]):
        strip([snap(cam,arm,270,392,k,(0,0,.98),2.14,act,f,.092) for act,f,k in poses],f'poses{n}')
def profile_only(body):
    # Hide only the oar for the orthographic profile.
    import bmesh
    copy=body.copy()
    copy.data=body.data.copy()
    bpy.context.scene.collection.objects.link(copy)
    root=body.vertex_groups['root'].index
    ids=[v.index for v in copy.data.vertices if any(t.group==root and t.weight==1 for t in v.groups)]
    bm=bmesh.new();bm.from_mesh(copy.data);bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.verts[i] for i in ids],context='VERTS')
    bm.to_mesh(copy.data);bm.free();copy.data.update()
    return copy
def page(body,arm):
    """Unlit turnaround + held frames rendered from the final GLB."""
    cam=setup(body)
    sc=bpy.context.scene
    sc.display.render_aa='16'
    W,H=1600,1170
    paper=np.zeros((H,W,3),'f')
    j,i=np.ogrid[:H,:W]
    paper[:]=[251,245,233]
    paper-=np.exp(-((j-624)/177)**2)[:,:,None]*[7,10,13]
    paper[718:]=[231,236,233]
    paper[717]=[196,194,178]
    captions=[]
    def over(x,y,p):
        h,w=p.shape[:2]
        area=paper[y:y+h,x:x+w]
        area[:]=area*(1-p[:,:,3:])+255*p[:,:,:3]
    def down(p):
        p[:,:,:3]*=p[:,:,3:]
        return p.reshape(p.shape[0]//2,2,p.shape[1]//2,2,4).mean((1,3))
    def portrait():
        # Frame the face just as it appears at conversation distance.
        p=down(snap(cam,arm,788,902,13,(0,-.106,1.513),.858,None,1,.016,1.7))
        over(0,719,p)
        paper[719:,394]=[203,205,198]
    def panel(left,right,label,deg,el,motion=None,f=1):
        action(arm,motion,f)
        ray=Vector((math.sin(math.radians(deg)),-math.cos(math.radians(deg)),el)).normalized()
        inv=(-ray).to_track_quat('-Z','Y').inverted()
        mat=inv.to_matrix()
        ob=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        v=np.array([v.co[:] for v in ob.data.vertices])
        pts=v@np.asarray(mat).T
        w=right-left;y0,y1=(735,1097) if motion else (11,662)
        h=y1-y0
        dx,dy,_=np.ptp(pts,axis=0)
        scale=min((w-(13 if motion else 8))/dx,(h-28)/dy,171 if motion else 314)
        xy=(pts.min(0)+pts.max(0))*.5
        xy[1]=pts[:,1].min()+(.5*h-14)/scale
        mid=inv.inverted()@Vector(xy)
        p=down(snap(cam,arm,w*2,h*2,deg,mid,max(w,h)/scale,motion,f,el))
        xx=left+w*.5+(pts[:,0]-xy[0])*scale
        yy=y0+h*.5-(pts[:,1]-xy[1])*scale
        for region in [(abs(v[:,0])<.32)&(v[:,2]<.035),(v[:,0]>.34)&(v[:,2]<.04)]:
            if not region.any():continue
            x=xx[region].mean();y=yy[region].max()-1
            spread=np.ptp(xx[region])*.64
            dh=5 if motion else 9
            amt=.13 if x==xx[(v[:,0]>.34)&(v[:,2]<.04)].mean() else .21
            paper[:]-=amt*255*np.exp(-((i-x)/spread)**2-((j-y)/dh)**2)[:,:,None]*[.71,.91,1.12]
        for sign in (1,-1):
            region=(v[:,0]*sign<.31)&(v[:,0]*sign>0)&(v[:,2]<.03)
            x=xx[region].mean();y=yy[region].max()-2
            paper[:]-=49*np.exp(-((i-x)/(scale*.122))**2-((j-y)/(4 if motion else 5.5))**2)[:,:,None]*[.8,1,1.1]
        over(left,y0,p)
        captions.append(((left+right)/2,1127 if motion else 684,label))
    panel(7,450,'FRONT',0,.041)
    side=profile_only(body)
    body.hide_render=True
    panel(450,739,'SIDE',-90,.055)
    body.hide_render=False
    bpy.data.objects.remove(side,do_unlink=True)
    panel(739,1182,'BACK',180,.039)
    panel(1182,1596,'THREE QUARTERS',-35,.084)
    portrait()
    panel(397,625,'IDLE',-10,.056,'idle',22)
    panel(625,849,'TALK  /  01',-33,.104,'talk',9)
    panel(849,1103,'TALK  /  02',26,.062,'talk',50)
    panel(1103,1337,'WAVE  /  01',-22,.14,'wave',7)
    panel(1337,1598,'WAVE  /  02',7,.05,'wave',23)
    body.hide_render=True
    sc.display.shading.color_type='SINGLE'
    sc.display.shading.single_color=(.105,.084,.075)
    for x,y,t in captions:
        font=bpy.data.curves.new('Label','FONT')
        font.body=t;font.align_x='CENTER';font.align_y='CENTER';font.size=17;font.space_character=1.32
        ob=bpy.data.objects.new('Caption',font)
        sc.collection.objects.link(ob)
        ob.location=(x-W/2,H/2-y,0)
    cam.location=(0,0,20);cam.rotation_euler=(0,0,0);cam.data.type='ORTHO';cam.data.ortho_scale=W
    over(0,0,down(expose(W*2,H*2)))
    paint.save(paper,'out/sheet.png')
