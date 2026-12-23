"""An unlit studio contact sheet and separate transition proof in Workbench."""
import bpy,numpy as np,os
from math import *
from mathutils import Vector,Matrix
from palette import load_image

class Board:
    def __init__(self,w,h,obs):
        self.w=w;self.h=h;self.obs=obs;self.stage=[];self.shadows=[]
        for ob in obs.values():ob.hide_render=True
        self.scene=s=bpy.context.scene
        s.render.engine='BLENDER_WORKBENCH'
        sh=s.display.shading
        sh.light='FLAT';sh.color_type='TEXTURE'
        sh.show_object_outline=False;sh.show_shadows=False;sh.show_cavity=False;sh.show_specular_highlight=False
        sh.background_type='WORLD'
        s.world.color=(.99,.937,.82)
        s.display.render_aa='16'
        s.render.resolution_percentage=100
        s.render.resolution_x=w;s.render.resolution_y=h
        s.render.image_settings.file_format='PNG'
        s.render.image_settings.color_mode='RGB'
        s.render.dither_intensity=0.
        camdata=bpy.data.cameras.new('flat')
        cam=self.put(camdata)
        cam.location=(w/2,-h/2,1900);camdata.clip_end=4100;camdata.type='ORTHO'
        camdata.ortho_scale=max(w,h)
        s.camera=cam
        self.navy=self.solid('navy',(.023,.092,.138))
        self.teal=self.solid('teal',(.039,.21,.197))
        self.rust=self.solid('rust',(.50,.123,.056))
        self.line=self.solid('sand',(.65,.48,.30))
    def solid(self,name,c):
        m=bpy.data.materials.new(name)
        m.diffuse_color=(*c,1.)
        return m
    def put(self,data):
        o=bpy.data.objects.new('proof',data)
        self.scene.collection.objects.link(o);self.stage.append(o)
        return o
    def label(self,x,y,msg,size,color,align='LEFT',spacing=1):
        t=bpy.data.curves.new('caption','FONT');t.body=msg;t.size=size
        t.align_x=align;t.space_character=spacing;t.resolution_u=8
        t.materials.append(color)
        o=self.put(t);o.location=(x,-y,600)
    def bar(self,x,y,w,h,c):
        me=bpy.data.meshes.new('line')
        me.from_pydata([(x,-y,700),(x+w,-y,700),(x+w,-y-h,700),(x,-y-h,700)],[],[(0,3,2,1)])
        me.materials.append(c);self.put(me)
    def model(self,name,x,y,w,h,az,el,size=None):
        ob=self.obs[name];vs=np.array([v.co[:] for v in ob.data.vertices])
        mat=Matrix.Rotation(radians(el-90),4,'X')@Matrix.Rotation(radians(-az),4,'Z')
        xy=vs@np.array(mat)[:3,:3].T
        dw,dh,_=np.ptp(xy,axis=0)
        r=size if size else min(w/dw,h/dh)
        ctr=(xy.max(0)+xy.min(0))/2
        pos=Vector((x,-y,0))
        cp=self.put(ob.data)
        cp.matrix_world=Matrix.Translation(pos-Vector(ctr)*r)@Matrix.Scale(r,4)@mat
        self.shadows.append((x,y+r*dh*.5,dw*r*.48,max(4,dh*r*.025)))
    def render(self,fn,soft=False):
        scene=self.scene
        scene.render.filepath=os.path.abspath(fn)
        bpy.ops.render.render(write_still=True)
        for o in self.stage:bpy.data.objects.remove(o,do_unlink=True)
        if soft:
            rgb=load_image(fn)
            bg=rgb[0,0].copy()
            bgmask=(np.max(np.abs(rgb-bg),axis=2)<3)
            for x,y,rx,ry in self.shadows:
                x0,x1=max(0,int(x-rx*1.5)),min(self.w,int(x+rx*1.5))
                y0,y1=max(0,int(y-3*ry)),min(self.h,int(y+3*ry))
                cut=rgb[y0:y1,x0:x1]
                v,u=np.ogrid[y0:y1,x0:x1]
                f=np.exp(-((u-x)/rx)**4-((v-y)/ry)**2)
                mask=bgmask[y0:y1,x0:x1]*f
                cut-=mask[...,None]*[30,35,29]
            im=bpy.data.images.new('board',width=self.w,height=self.h,alpha=False)
            im.colorspace_settings.name='Non-Color'
            im.pixels.foreach_set(np.concatenate([rgb[::-1]/255,np.ones((self.h,self.w,1),dtype='f')],axis=2).ravel())
            im.update()
            scene.view_settings.view_transform='Raw'
            im.save_render(os.path.abspath(fn),scene=scene)
            scene.view_settings.view_transform='Standard'
def compose(obs,proof):
    b=Board(1600,2800,obs)
    b.label(41,71,'The Drowned Coast',63,b.navy)
    b.label(1557,64,'LAND  03      /      VILLAGE BUILDINGS        +        MECHANISMS',21,b.teal,'RIGHT',1.19)
    b.bar(42,95,1516,2,b.rust)
    def tag(x,y,num,id,title=''):
        b.label(x,y,num,23,b.rust)
        b.label(x+52,y,'m3-'+id,34,b.navy)
        if title:b.label(x+314,y,title,22,b.teal)
    for j,(name,title) in enumerate([('house-a','The fisherman’s cottage'),('house-b','The ferry family’s house')]):
        y=108+535*j
        tag(42,y+32,'0'+str(j+1),name,title)
        b.label(1110,y+32,'m3-'+name+'-far',28,b.teal)
        b.bar(1081,y+17,1,494,b.line)
        for i,az in enumerate([24,210]):
            b.model(name,283+522*i,y+281,498,454,az,8 if not i else 12)
            b.model(name+'-far',1205+240*i,y+282,226,249,az,8 if not i else 12)
        b.bar(42,y+526,1516,1,b.line)
    tag(42,1225,'03','seamark','The leaning bell tower')
    tag(765,1225,'04','gate','The old toll house')
    b.bar(724,1197,1,727,b.line)
    for i,az in enumerate([31,221]):
        b.model('seamark',186+336*i,1482,313,449,az,10 if not i else 15)
        b.model('seamark-far',287+187*i,1836,146,169,az,8)
        b.model('gate',951+412*i,1475,381,398,az-12,7 if not i else 11)
        b.model('gate-far',1030+239*i,1813,199,190,az-12,7)
    b.label(42,1773,'m3-seamark-far',23,b.teal)
    b.label(765,1773,'m3-gate-far',23,b.teal)
    b.bar(42,1944,1516,1,b.line)
    tag(42,1992,'05','room','The strong room')
    tag(1010,1992,'06','wheel','Shutter crank')
    b.bar(969,1961,1,398,b.line)
    for i,az in enumerate([7,215]):
        b.model('room',257+461*i,2176,430,325,az,6 if not i else 18)
        b.model('wheel',1132+287*i,2177,252,310,[18,223][i],9)
    b.bar(42,2376,1516,1,b.line)
    tag(42,2424,'07','shutter','The rolling door')
    tag(846,2424,'08','bell','The tide bell')
    b.bar(799,2396,1,363,b.line)
    for i,az in enumerate([20,213]):
        b.model('shutter',216+381*i,2595,318,295,az,7)
        b.model('bell',1011+375*i,2595,340,292,az,13 if not i else -25)
    b.bar(42,2764,1516,2,b.rust)
    b.render('out/sheet.png',True)
    b=Board(1000,710,obs)
    for i,name in enumerate(['house-a','house-b','seamark','gate']):
        for j,az in enumerate([13,147]):
            for k,t in enumerate(['','-far']):
                b.model(name+t,122+j*500+250*k,[102,264,456,636][i],185,160,az,3,11.6)
    b.render('tmp/switch.png')
    for name in obs:obs[name].hide_render=True
    proof([obs[n] for n in ['house-a','house-b','seamark','gate']], 'reverse', [(-90,0),(180,0),(-33,-13),(36,41)],415)
    for name in obs:obs[name].hide_render=True
    proof([obs[n] for n in ['room','wheel','shutter','bell']], 'reverse2', [(-90,0),(180,0),(-29,-19),(30,36)],360)
