from mathutils import Vector
import math,os,bpy,numpy as np
import rig,atlas
def camera(obj,quality):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=quality
    sc.cycles.max_bounces=0
    sc.cycles.use_denoising=False;sc.cycles.device='CPU'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    sc.render.dither_intensity=.55
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
    import sheet
    sheet.emission(obj)
    return cam
def expose(w,h,scale=1):
    sc=bpy.context.scene
    sc.render.resolution_x=w*scale;sc.render.resolution_y=h*scale
    sc.render.filepath=os.path.abspath('tmp/view.png')
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(sc.render.filepath,check_existing=False)
    px=np.empty(4*w*h*scale**2,dtype='f')
    im.pixels.foreach_get(px);bpy.data.images.remove(im)
    raw=px.reshape(h*scale,w*scale,4)[::-1].copy()
    raw[:,:,:3]*=raw[:,:,3:]
    return raw.reshape(h,scale,w,scale,4).mean((1,3))
def view(cam,obj,arm,a,w,h,ppm,e=.025,face=False,act=None,n=1,dist=0,scale=1):
    rig.action(arm,act,n)
    a=math.radians(a)
    ray=Vector((math.sin(a),-math.cos(a),e)).normalized()
    rot=(-ray).to_track_quat('-Z','Y')
    inv=rot.inverted()
    verts=np.array([(inv@v.co)[:] for v in obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices])
    cen=(verts.max(0)+verts.min(0))/2
    if face:cen=np.array(inv@Vector((0,-.05,.987)))
    if ppm is None:ppm=min((w-12)/np.ptp(verts[:,0]),(h-15)/np.ptp(verts[:,1]))
    if dist:
        cam.data.type='PERSP';cam.data.angle=2*math.atan(.5*max(w,h)/ppm/dist)
    else:cam.data.type='ORTHO';cam.data.ortho_scale=max(w,h)/ppm
    cam.location=rot@Vector(cen)+ray*(dist or 4)
    cam.rotation_euler=rot.to_euler()
    return expose(w,h,scale),verts,cen,ppm
def proof(obj,arm):
    cam=camera(obj,4)
    def row(lst,name):
        p=np.concatenate([v[0] for v in lst],1)
        pic=p[:,:,:3]+[.957,.928,.873]*(1-p[:,:,3:])
        atlas.savepic(pic[::-1],'tmp/'+name+'.png')
    row([view(cam,obj,arm,a,437,737,582,e=.055) for a in [0,90,180,-37]],'all')
    row([view(cam,obj,arm,a,490,519,1200,e=0,face=True,dist=1.7) for a in [0,45,90,-90]],'heads')
    row([view(cam,obj,arm,a,495,490,1130,e=e,face=True,dist=1.7) for a,e in [(180,.12),(-133,.42),(0,2.8),(-32,.55)]],'hair')
    row([view(cam,obj,arm,a,554,542,1190,e=e,face=True,dist=1.7) for a,e in [(-45,0),(-65,.035),(26,.36)]],'fringe')
    row([view(cam,obj,arm,a,335,504,None,.058,False,act,n) for a,act,n in [(0,'idle',20),(-34,'talk',6),(35,'talk',42),(-26,'wave',6),(15,'wave',20)]],'action')

def page(obj,arm,proof=False):
    w,h=1600,1120
    sc=bpy.context.scene
    cam=camera(obj,4 if proof else 12)
    scale=1 if proof else 2
    paper=np.ones((h,w,3),'f')
    j,i=np.ogrid[:h,:w]
    paper[:]=[.984,.959,.919]-.047*np.exp(-((j-649)/128)**2)[:,:,None]*[.48,.78,1.05]
    paper[706:]=[.899,.927,.904]
    paper[705]=[.8,.775,.72]
    captions=[]
    def over(x0,y0,img):
        block=paper[y0:y0+img.shape[0],x0:x0+img.shape[1]]
        block[:]=block*(1-img[:,:,3:])+img[:,:,:3]
    def draw(x,x1,y,y1,title,angle,e,ppm,act=None,n=1,face=False):
        W=x1-x;H=y1-y
        p,verts,cen,ppm=view(cam,obj,arm,angle,W,H,ppm,e,face,act,n,1.7 if face else 0,scale)
        if not face:
            xy=(verts-cen)[:,:2]*[ppm,-ppm]+[x+W/2,y+H/2]
            print('image bounds',title,xy.min(0).round(1),xy.max(0).round(1))
            assert xy[:,0].max()<x1-1 and xy[:,0].min()>x+1
            feet=xy[verts[:,1]<.066]
            k=ppm/510
            if not len(feet):feet=xy[xy[:,1]>xy[:,1].max()-18*k]
            xc=feet[:,0].mean()
            yc=feet[:,1].max()-2
            def shadow(a,b,spread,height,amt):
                region=paper[y:y1,:]
                xx=i[:,:]-a;yy=j[y:y1]-b
                region-=amt*np.exp(-(xx/spread)**2-(yy/height)**2)[:,:,None]*[.78,.92,1.07]
            shadow(xc,yc,153*k,11*k,.105)
            for side in [-1,1]:
                inv=cam.rotation_euler.to_quaternion().inverted()
                foot=np.array(inv@Vector((side*.107,-.046,0)))
                xx,yy=(foot-cen)[:2]*[ppm,-ppm]+[x+W/2,y+H/2]
                shadow(xx,yy+1,(36+23*math.sin(math.radians(angle))**2)*k,6*k,.2)
            captions.append(((x+x1)/2,672 if y<100 else 1084,title))
        over(x,y,p)
    draw(2,450,1,656,'FRONT',0,.049,515)
    draw(450,758,1,656,'SIDE',90,.042,515)
    draw(758,1203,1,656,'BACK',180,.066,515)
    draw(1203,1599,1,656,'THREE QUARTERS',-35,.125,515)
    paper[706:,:393]=[.814,.879,.85]
    draw(0,392,706,1120,'',-13,.042,910,face=True)
    for x,x1,angle,e,act,n,t in [
          (400,628,2,.07,'idle',24,'IDLE'),
          (628,876,-26,.095,'talk',4,'TALK  /  01'),
          (876,1112,30,.13,'talk',42,'TALK  /  02'),
          (1112,1341,-15,.07,'wave',6,'WAVE  /  01'),
          (1341,1597,23,.085,'wave',23,'WAVE  /  02')]:
        draw(x,x1,717,1056,t,angle,e,265,act,n)
    obj.hide_render=True
    mat=bpy.data.materials.new('Caption');mat.use_nodes=True
    nt=mat.node_tree;em=nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(.108,.086,.064,1)
    nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs[0])
    for x,y,t in captions:
        f=bpy.data.curves.new('caption','FONT')
        f.body=t;f.align_x='CENTER';f.align_y='CENTER'
        f.size=16;f.space_character=1.29
        o=bpy.data.objects.new('type',f);sc.collection.objects.link(o)
        o.data.materials.append(mat);o.location=(x-w/2,h/2-y,0)
    cam.location=(0,0,30);cam.rotation_euler=(0,0,0)
    cam.data.type='ORTHO';cam.data.ortho_scale=w
    over(0,0,expose(w,h,scale))
    atlas.savepic(paper[::-1].copy(),'tmp/page.png' if proof else 'out/sheet.png')

def smaller(obj,arm):
    cam=camera(obj,8)
    image=next(n for n in obj.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE').image
    image.scale(512,512)
    lst=[]
    for width,d,a,act,n in [(395,1.7,0,None,1),(395,1.7,45,None,1),(395,1.7,90,None,1),(324,2,-7,'talk',2),(140,6,25,'idle',30),(76,20,0,'idle',1)]:
        f=d<2
        pix,_,_,_=view(cam,obj,arm,a,width,519,987 if f else 699/d,.035,f,act,n,d)
        lst.append(pix)
    p=np.concatenate(lst,1)
    pic=p[:,:,:3]+[.772,.847,.781]*(1-p[:,:,3:])
    atlas.savepic(pic[::-1],'tmp/game.png')
