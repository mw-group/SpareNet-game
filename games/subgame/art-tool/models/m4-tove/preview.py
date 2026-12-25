import bpy,os,math
import numpy as np
from mathutils import Vector
from rig import action
from sheet import emission
from paint import save_image
def setup(body,samples=3):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=samples
    sc.cycles.max_bounces=0
    sc.cycles.use_denoising=False
    sc.cycles.device='CPU'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
    emission(body)
    return cam
def shot(w,h,scale=1):
    sc=bpy.context.scene
    sc.render.resolution_x=w*scale;sc.render.resolution_y=h*scale
    sc.render.filepath=os.path.abspath('tmp/exposure.png')
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(sc.render.filepath,check_existing=False)
    pixels=np.empty(4*w*h*scale**2,dtype='f')
    im.pixels.foreach_get(pixels)
    bpy.data.images.remove(im)
    frame=pixels.reshape(h*scale,w*scale,4)[::-1].copy()
    frame[:,:,:3]*=frame[:,:,3:]
    return frame.reshape(h,scale,w,scale,4).mean((1,3))
def aim(cam,center,angle,up,distance,span,ortho=False):
    a=math.radians(angle)
    mid=Vector(center)
    cam.location=mid+Vector((math.sin(a),-math.cos(a),up)).normalized()*distance
    cam.rotation_euler=(mid-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO' if ortho else 'PERSP'
    if ortho:cam.data.ortho_scale=span
    else:cam.data.angle=2*math.atan(span/2/distance)
def inspect(o,arm,which):
    cam=setup(o,4)
    def render(w,h,a,e=.04,act=None,f=1,span=1.44,dist=6,cen=(0,0,.67)):
        action(arm,act,f)
        aim(cam,cen,a,e,dist,span,dist==6)
        p=shot(w,h)
        return p[:,:,:3]+(1-p[:,:,3:])*[.965,.926,.866]
    def row(name,r):
        save_image('tmp/'+name+'.png',np.concatenate(r,axis=1))
    if 'rest' in which:row('rest',[render(420,566,a) for a in [0,90,180,-36]])
    if 'face' in which:
        row('face',[render(600,510,a,.01,span=.876,dist=1.7,cen=(0,-.013,1.034)) for a in [0,45,-90]])
        row('turn',[render(600,510,a,.03,span=.876,dist=1.7,cen=(0,0,1.034)) for a in [-45,90,180]])
    if 'detail' in which:
        row('cheek',[render(505,540,a,0.,span=.275,dist=1.7,cen=(.144,-.111,.921)) for a in [12,55,93]])
        row('plait',[render(540,440,a,.04,span=.334,dist=1.7,cen=(.262,.09,.905)) for a in [3,110,192]])
        row('ball',[render(468,456,a,.14,span=.284,dist=1.7,cen=(-.215,.096,1.23)) for a in [0,-55,180]])
    if 'moves' in which:row('moves',[render(374,532,a,.06,act,f) for act,f,a in [('idle',22,0),('talk',9,-21),('talk',46,52),('wave',9,0),('wave',23,-40)]])

def walk(o,arm):
    im=next(n for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE').image
    im.scale(512,512)
    cam=setup(o,6)
    def render(angle,e,dist,act,fr,w,h,cen,span):
        action(arm,act,fr)
        aim(cam,cen,angle,e,dist,span)
        p=shot(w,h)
        return p[:,:,:3]+(1-p[:,:,3:])*[.85,.897,.92]
    frames=[render(a,.04,1.7,None,1,552,490,(0,-.02,1.028),.85) for a in [0,-45,90]]
    save_image('tmp/dialogue.png',np.concatenate(frames,1))
    frames=[render(a,e,d,ac,f,w,610,(0,0,h),d*.925) for a,e,d,ac,f,w,h in
            [(0,.045,2,'talk',57,390,.93),(-40,.06,2,'idle',17,352,.96),(-93,.06,2,'wave',7,320,.85),(166,.21,3.5,'idle',61,231,.75),(0,.18,20,'idle',16,122,.69),(150,.14,20,'wave',9,108,.69)]]
    save_image('tmp/distance.png',np.concatenate(frames,1))
def page(body,arm,proof=False):
    cam=setup(body,5 if proof else 12)
    scale=1 if proof else 2
    W,H=1600,1200
    paper=np.ones((H,W,3),dtype='f')
    j,i=np.ogrid[:H,:W]
    paper[:]=np.array([.982,.957,.911])-.041*np.exp(-((j-661)/146)**2)[:,:,None]*[.54,.89,1.12]
    paper[759:,:,:]=[.913,.929,.928]
    paper[758,:,:]=[.819,.798,.754]
    captions=[]
    def over(x,y,p):
        h,w=p.shape[:2];area=paper[y:y+h,x:x+w,:3]
        area[:]=area*(1-p[:,:,3:])+p[:,:,:3]
    def draw(x0,x1,y0,y1,ang,e,cap,act,fr,hero=False):
        action(arm,act,fr)
        aim(cam,(0,0,0),ang,e,6,1.4,True)
        rot=cam.rotation_euler.to_quaternion();inv=rot.inverted()
        deps=bpy.context.evaluated_depsgraph_get()
        pts=[v.co.copy() for v in body.evaluated_get(deps).data.vertices]
        p=np.array([(inv@v)[:] for v in pts])
        w=x1-x0;h=y1-y0
        ppm=min((w-8)/np.ptp(p[:,0]),483 if hero else 243)
        mid=(p.max(0)+p.min(0))*.5
        mid[1]=p.min(0)[1]+(h/2-13)/ppm
        print('view',ang,act,fr,round(ppm,1),round(h-np.ptp(p[:,1])*ppm-13))
        cam.data.ortho_scale=max(w,h)/ppm
        cam.location+=rot@Vector(mid)
        # contact shadows on the paper. The character is purely emissive.
        px=x0+w/2+(p[:,0]-mid[0])*ppm
        py=y0+h/2-(p[:,1]-mid[1])*ppm
        feet=np.array([v.z<.025 for v in pts])
        for sign in [-1,1]:
            f=feet&np.array([sign*v.x>0 for v in pts])
            l,r=px[f].min(),px[f].max()
            u=(l+r)/2
            v=py[f].max()-1.5
            for width,ht,amount in ((.84,13,.112),(.52,5,.23)):
                dy=ht if hero else ht*.65
                paper[:]-=amount*np.exp(-((i-u)/((r-l)*width))**2-((j-v)/dy)**2)[:,:,None]*[.67,.88,1.01]
        over(x0,y0,shot(w,h,scale))
        captions.append(((x0+x1)*.5,721 if hero else 1167,cap))
    draw(12,432,10,701,0,.031,'FRONT','idle',1,True)
    draw(432,759,10,701,90,.049,'SIDE','idle',1,True)
    draw(759,1178,10,701,180,.042,'BACK','idle',1,True)
    draw(1178,1592,10,701,-36,.085,'THREE QUARTERS','idle',1,True)
    action(arm,None,1)
    aim(cam,(.008,-.065,1.005),4,.02,1.7,.73)
    over(0,759,shot(427,441,scale))
    draw(430,640,781,1138,-12,.07,'IDLE','idle',71)
    draw(640,887,781,1138,-37,.063,'TALK  /  01','talk',8)
    draw(887,1141,781,1138,20,.07,'TALK  /  02','talk',41)
    draw(1141,1361,781,1138,-17,.062,'WAVE  /  01','wave',8)
    draw(1361,1598,781,1138,28,.086,'WAVE  /  02','wave',23)
    body.hide_render=True
    m=bpy.data.materials.new('Ink');m.use_nodes=True
    tree=m.node_tree
    em=tree.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(.107,.09,.08,1)
    tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
    for x,y,t in captions:
        f=bpy.data.curves.new('caption','FONT')
        f.body=t;f.align_x='CENTER';f.align_y='CENTER'
        f.size=17;f.space_character=1.32
        obj=bpy.data.objects.new('caption',f);bpy.context.scene.collection.objects.link(obj)
        obj.data.materials.append(m);obj.location=(x-W/2,H/2-y,0)
    cam.data.type='ORTHO'
    cam.location=(0,0,20);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=W
    over(0,0,shot(W,H,scale))
    save_image('tmp/proof.png' if proof else 'out/sheet.png',paper)
def select_pose(body,arm):
    cam=setup(body,3)
    rows=[]
    for act,fr,angles in [('talk',41,[-49,-25,-5,15,40,60]),('wave',8,[-48,-25,-6,17,31,49]),('wave',23,[-55,-29,-9,0,26,46])]:
        action(arm,act,fr)
        col=[]
        for a in angles:
            aim(cam,(0,0,.69),a,.08,6,1.45,True)
            p=shot(258,331)
            col.append(p[:,:,:3]+(1-p[:,:,3:])*[.91,.93,.92])
        rows.append(np.concatenate(col,1))
    save_image('tmp/choices.png',np.concatenate(rows))
