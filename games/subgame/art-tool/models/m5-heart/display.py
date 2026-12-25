import bpy,os
from math import sin,cos,radians
from mathutils import Vector
import numpy as np
import rig

def png(arr,path):
    h,w=arr.shape[:2]
    im=bpy.data.images.new('page',width=w,height=h,alpha=False)
    data=np.ones((h,w,4),'f');data[:,:,:3]=np.clip(arr[::-1,:,:3],0,1)
    im.pixels.foreach_set(data.ravel());im.filepath_raw=os.path.abspath(path)
    im.file_format='PNG';im.save();bpy.data.images.remove(im)

class Studio:
    def __init__(self,arm,obs,proof=False):
        sc=bpy.context.scene;self.sc=sc;self.arm=arm;self.obs=[o for o in obs if o.parent==arm]
        self.obs.sort(key=lambda a:a.name)
        sc.render.engine='CYCLES'
        sc.cycles.samples=3 if proof else 6
        sc.cycles.max_bounces=0;sc.cycles.use_denoising=False;sc.cycles.device='CPU'
        sc.render.film_transparent=True
        sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
        sc.view_settings.view_transform='Standard'
        sc.render.resolution_percentage=100
        cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
        sc.collection.objects.link(cam);sc.camera=cam
        cam.data.type='ORTHO';self.cam=cam
        mat=self.obs[0].data.materials[0];tree=mat.node_tree
        src=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
        em=tree.nodes.new('ShaderNodeEmission')
        tree.links.new(src.outputs[0],em.inputs[0])
        tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
    def shot(self,w,h,scale=1):
        sc=self.sc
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
    def pose(self,act=None,frame=1,state=0,angle=0,e=.025):
        for i,o in enumerate(self.obs):o.hide_render=i!=0 and i!=state+1
        rig.action(self.arm,act,frame)
        a=radians(angle)
        self.ray=Vector((sin(a),-cos(a),e)).normalized()
        self.rot=(-self.ray).to_track_quat('-Z','Y')
        self.cam.rotation_euler=self.rot.to_euler()
        deps=bpy.context.evaluated_depsgraph_get()
        inv=self.rot.inverted()
        return np.array([(inv@v.co)[:] for ob in self.obs if not ob.hide_render for v in ob.evaluated_get(deps).data.vertices])
    def draw(self,w,h,mid,ppm,scale=1):
        self.cam.location=self.rot@Vector(mid)+self.ray*10
        self.cam.data.ortho_scale=max(w,h)/ppm
        return self.shot(w,h,scale)

def preview(arm,obs):
    studio=Studio(arm,obs,True)
    def view(w,h,a,e,act=None,fr=1,state=0,close=False):
        pts=studio.pose(act,fr,state,a,e)
        center=(pts.min(0)+pts.max(0))*.5
        if close:
            center=studio.rot.inverted()@Vector((0,-.4,3.25))
            ppm=w/1.57
        else:ppm=min((w-20)/np.ptp(pts[:,0]),(h-22)/np.ptp(pts[:,1]))
        q=studio.draw(w,h,center,ppm)
        return q[:,:,:3]+np.array([.964,.925,.856])*(1-q[:,:,3:])
    png(np.concatenate([view(750,864,0,.046),view(750,864,180,.046)],axis=1),'tmp/faces.png')
    png(np.vstack([np.hstack([view(460,534,a,e) for a,e in [(-42,.28),(87,.05),(-98,.06)]]),np.hstack([view(460,534,a,e,c,f,s) for a,e,c,f,s in [(62,.16,'rain',5,0),(-20,.32,'bow',30,2),(-21,.17,'end',79,3)]])]),'tmp/turns.png')
    png(np.hstack([view(384,384,0,.0,state=s,close=True) for s in range(4)]),'tmp/gold.png')

def ink(rgb):
    m=bpy.data.materials.new('paper ink');m.use_nodes=True
    tree=m.node_tree
    em=tree.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(*rgb,1)
    tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
    return m

def scale_figure():
    # Side-on human, measured in metres from the boot soles to the crown.
    outline=[(-.205,0),(-.198,.069),(-.165,.117),(-.168,.344),(-.151,.44),(-.156,.736),(-.168,.856),(-.142,.949),
        (-.18,1.147),(-.16,1.259),(-.12,1.305),(-.049,1.326),(-.054,1.379),(-.117,1.439),(-.122,1.512),(-.085,1.58),
        (-.027,1.60),(.048,1.596),(.098,1.55),(.109,1.472),(.136,1.43),(.105,1.423),(.087,1.376),(.045,1.359),
        (.044,1.317),(.118,1.277),(.149,1.195),(.138,1.035),(.172,.935),(.204,.806),(.213,.719),(.182,.678),
        (.16,.706),(.145,.797),(.116,.886),(.125,.748),(.138,.50),(.16,.416),(.151,.332),(.131,.103),(.154,.053),
        (.247,.033),(.247,0),(.05,0),(.05,.071),(.033,.312),(.039,.401),(-.009,.699),(-.052,.453),(-.076,.381),
        (-.109,.101),(-.104,.069),(-.02,.026),(-.02,0)]
    return np.array(outline)

def page(arm,obs,proof=False):
    studio=Studio(arm,obs,proof)
    scale=1 if proof else 2
    W,H=1600,1624
    j,i=np.ogrid[:H,:W]
    paper=np.empty((H,W,3),'f')
    paper[:]=np.array([.988,.966,.927])-.042*np.exp(-((j-492)/154)**2)[:,:,None]*[.56,.88,1.17]
    paper[558:1253]=[.918,.925,.913]
    paper[557]=paper[1253]=[.789,.772,.742]
    captions=[]
    def over(x,y,p):
        h,w=p.shape[:2];area=paper[y:y+h,x:x+w]
        area[:]=area*(1-p[:,:,3:])+p[:,:,:3]
    def shadow(x,y,width,depth,density):
        ww=int(width*2.45);hh=int(depth*2.45)
        xmin=max(0,int(x-ww));xmax=min(W,int(x+ww))
        ymin=max(0,int(y-hh));ymax=min(H,int(y+hh))
        shadow=density*np.exp(-((i[:,xmin:xmax]-x)/width)**2-((j[ymin:ymax]-y)/depth)**2)
        paper[ymin:ymax,xmin:xmax]-=shadow[:,:,None]*[.75,.9,1]
    figs=[]
    for x0,x1,angle,e,txt in [(12,464,0,.021,'FRONT'),(464,702,90,.072,'SIDE'),(702,1158,180,.028,'BACK'),(1158,1590,-38,.185,'THREE QUARTERS')]:
        pts=studio.pose(angle=angle,e=e)
        center=(pts.min(0)+pts.max(0))*.5;w=x1-x0;h=500
        ppm=104.
        shadow((x1+x0)/2,497,(139 if angle!=90 else 69),11,.14)
        shadow((x1+x0)/2,495,(92 if angle!=90 else 36),6,.056)
        over(x0,6,studio.draw(w,h,center,ppm,scale))
        captions.append(((x0+x1)/2,529,txt,17))
    moves=[('idle',73,0,10,.21),('wind-rain',25,0,-29,.32),('rain',6,0,57,.18),('bow',26,0,-7,.37),
           ('open',34,1,5,.21),('hit',5,2,-31,.23),('up',17,2,25,.36),('end',52,3,-12,.32)]
    for k,(act,fr,state,angle,e) in enumerate(moves):
        x0=400*(k%4);y0=561+343*(k//4)
        pts=studio.pose(act,fr,state,angle,e)
        center=(pts.min(0)+pts.max(0))*.5
        w,h=322,302
        ppm=min((w-14)/np.ptp(pts[:,0]),(h-21)/np.ptp(pts[:,1]),68)
        floor=y0+h*.5+min(h*.5-4,ppm*(center[1]-min(0.,pts[:,1].min()))+3)
        xx=x0+22;cx=xx+w/2
        shadow(cx,floor,ppm*1.41,ppm*.09,.15)
        over(xx,y0,studio.draw(w,h,center,ppm,scale))
        gx=x0+363
        figs.append((gx,floor,ppm))
        shadow(gx,floor+1,.251*ppm,3.5,.23)
        captions.append((x0+200,y0+319,act.upper(),16))
    for k in range(4):
        studio.pose(state=k,angle=0,e=.018)
        mid=studio.rot.inverted()@Vector((0,-.4,3.25))
        # Match the crop between alternatives so cracks can be read in place.
        w=368;h=282
        x=k*400+16;y=1280
        over(x,y,studio.draw(w,h,mid,228,scale))
        captions.append((x+w/2,y+h+31,['WAX 0   /   WHOLE','WAX 1   /   CRACKED','WAX 2   /   BROKEN','WAX 3   /   OPEN'][k],16))
    for ob in obs:ob.hide_render=True
    sc=studio.sc;cam=studio.cam
    mat=ink((.113,.082,.075))
    for x,y,label,pt in captions:
        curve=bpy.data.curves.new('caption','FONT')
        curve.body=label;curve.align_x='CENTER';curve.align_y='CENTER';curve.size=pt
        curve.space_character=1.31
        o=bpy.data.objects.new('caption',curve);sc.collection.objects.link(o)
        o.data.materials.append(mat);o.location=(x-W/2,H/2-y,1)
    scale_mat=ink((.299,.303,.306))
    for x,y,ppm in figs:
        f=scale_figure()*ppm
        mesh=bpy.data.meshes.new('scale')
        mesh.from_pydata([(x-W/2-X,H/2-y+Y,.5) for X,Y in f],[],[list(range(len(f)))])
        o=bpy.data.objects.new('1.6 m',mesh);sc.collection.objects.link(o);mesh.materials.append(scale_mat)
    cam.location=(0,0,20);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=H
    over(0,0,studio.shot(W,H,scale))
    png(paper,'tmp/proof.png' if proof else 'out/sheet.png')

def distances(arm,obs):
    studio=Studio(arm,obs)
    tree=studio.obs[0].data.materials[0].node_tree
    src=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
    src.image.scale(512,512)
    row=[];cam=studio.cam;cam.data.type='PERSP'
    cam.data.angle=radians(55)
    for dist,a,e,wd in [(3,0,.23,488),(8,-19,.24,516),(14,145,.31,364),(25,6,.28,259)]:
        studio.pose('idle',44,0,a,e)
        mid=Vector((0,0,2.55 if dist>3 else 3.26))
        cam.location=mid+dist*studio.ray
        im=studio.shot(wd,520,2)
        row.append(im[:,:,:3]+np.array([.60,.66,.72])*(1-im[:,:,3:]))
    png(np.hstack(row),'tmp/game.png')
