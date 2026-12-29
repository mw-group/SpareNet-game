from forge import *
from enamel import png
def linear(x):
    a=x/255
    return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def swatch(c):
    m=bpy.data.materials.new('paint');m.use_nodes=True
    tree=m.node_tree;e=tree.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value=(*linear(np.array(c)),1)
    tree.links.new(e.outputs[0],tree.nodes.get('Material Output').inputs[0]);return m
class Gallery:
    def __init__(self,w,h,proof=False):
        self.w=w;self.h=h;self.spawn=[];self.shadows=[]
        self.bg=np.full((h,w,3),[57,65,66] if proof else [31,37,39],np.uint8)
        self.white=swatch((233,230,213));self.gold=swatch((232,161,61))
        for group in assets.values():
            for o in group:o.hide_render=True
    def place(self,name,az,el,x,y,w,h,scale=None,shadow=False,base=False):
        mat=Matrix.Rotation(math.radians(el),4,'X')@Matrix.Rotation(math.radians(az),4,'Z')
        obs=assets[name]
        a=np.array([mat@(v.co+o.location) for o in obs for v in o.data.vertices])
        low=a.min(0);high=a.max(0)
        extent=high-low
        s=min(w/extent[0],h/extent[2])
        if scale:s=scale
        t=V((x-self.w/2,0,self.h/2-y))-V((low+high)*.5)*s
        for ob in obs:
            o=bpy.data.objects.new('Exhibit',ob.data)
            o.matrix_world=Matrix.Translation(t)@mat@Matrix.Scale(s,4)@Matrix.Translation(ob.location)
            if base:
                for slot in o.material_slots:
                    key=slot.material.name.split('.')[0]
                    slot.link='OBJECT'
                    slot.material=next(flat[i] for i,m in mats.items() if key==m.name)
            self.add(o)
        if shadow:self.shadows.append((x,y+s*extent[2]*.493,s*extent[0]*.45,max(4.,s*extent[2]*.028)))
        return s
    def add(self,o):
        bpy.context.collection.objects.link(o);self.spawn.append(o)
    def label(self,text,x,y,size=24,gold=False,tracking=1.08):
        f=bpy.data.curves.new('Label','FONT')
        f.body=text;f.size=size;f.space_character=tracking;f.materials.append(self.gold if gold else self.white)
        o=bpy.data.objects.new('Label',f);o.rotation_euler.x=pi/2;o.location=(x-self.w/2,-2200,self.h/2-y)
        o.visible_shadow=False;self.add(o)
    def finish(self,file,samples=3,aa=1,lit=False):
        scene=bpy.context.scene
        ca=bpy.data.cameras.new('Orthographic');ca.type='ORTHO';ca.ortho_scale=max(self.h,self.w);ca.clip_end=20000
        cam=bpy.data.objects.new('Preview',ca);cam.rotation_euler.x=pi/2;cam.location=(0,-5000,0)
        self.add(cam);scene.camera=cam
        scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=samples
        scene.cycles.use_denoising=lit;scene.cycles.denoiser='OPENIMAGEDENOISE';scene.cycles.max_bounces=0;scene.cycles.transparent_max_bounces=10
        scene.render.film_transparent=True;scene.cycles.use_adaptive_sampling=False
        scene.render.resolution_percentage=100;scene.render.resolution_x=self.w*aa;scene.render.resolution_y=self.h*aa
        scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
        scene.render.filepath=os.path.abspath('tmp/render.png')
        scene.view_settings.view_transform='Standard';scene.render.dither_intensity=0
        bpy.ops.render.render(write_still=True)
        img=bpy.data.images.load(scene.render.filepath,check_existing=False)
        buf=np.empty(self.h*aa*self.w*aa*4,np.float32);img.pixels.foreach_get(buf)
        img_data=buf.reshape(self.h*aa,self.w*aa,4)[::-1]
        out=np.empty_like(self.bg)
        for x,y,w,h in self.shadows:
            l=max(0,int(x-1.9*w));r=min(self.w,int(x+1.9*w));b=max(0,int(y-h*3));t=min(self.h,int(y+h*3))
            gy,gx=np.mgrid[b:t,l:r]
            d=((gx-x)/w)**2+((gy-y)/h)**2
            self.bg[b:t,l:r]=(1-.42*np.exp(-1.9*d))[:,:,None]*self.bg[b:t,l:r]
        for l in range(0,self.h,160):
            b=img_data[l*aa:(l+160)*aa].copy()
            # Blender returns straight alpha for PNG-file images.
            b[:,:,:3]=linear(b[:,:,:3]*255)*b[:,:,3:]
            if aa>1:b=b.reshape(-1,aa,self.w,aa,4).mean((1,3))
            rgb=b[:,:,:3]+(1-b[:,:,3:])*linear(self.bg[l:l+160].astype(np.float32))
            out[l:l+160]=np.clip(255*np.where(rgb<=.0031308,12.92*rgb,1.055*np.power(rgb,1/2.4)-.055)+.5,0,255).astype(np.uint8)
        png(file,out);bpy.data.images.remove(img)
        for o in self.spawn:bpy.data.objects.remove(o,do_unlink=True)
def proofs(names,file,size=400):
    g=Gallery(4*size,len(names)*size,True)
    for i,name in enumerate(names):
        for j,(az,el) in enumerate(((0,0),(180,0),(-90,0),(-33,19))):
            g.place(name,az,el,size*(.5+j),size*(.5+i),size*.94,size*.94)
    g.finish(file,8)

def studio(g):
    sc=bpy.context.scene
    w=bpy.data.worlds.new('Cool skylight')
    w.use_nodes=True;sc.world=w
    n=w.node_tree.nodes
    n['Background'].inputs[0].default_value=(.42,.49,.58,1)
    n['Background'].inputs[1].default_value=.83
    def softbox(direction,tint,power,angle):
        sun=bpy.data.lights.new('Softbox','SUN')
        sun.color=tint;sun.energy=power;sun.angle=math.radians(angle)
        o=bpy.data.objects.new('Softbox',sun)
        o.rotation_euler=V(direction).to_track_quat('Z','Y').to_euler()
        g.add(o)
    softbox((-.68,-.87,1.1),(1,.833,.646),3.02,42)
    softbox((.91,-.85,.22),(.68,.84,1),1.08,52)
    softbox((.5,.48,1.07),(1,.88,.71),2.45,37)

def sheet(file='out/sheet.png',samples=16,test=False):
    layout=[
        ('vault-door',667,(-16,6),(148,10),(0,0)),
        ('safe-cage',623,(-16,8),(143,12),(0,0)),
        ('door-steel',538,(10,3),(-148,9),(0,0)),
        ('door-double',555,(-10,3),(147,8),(0,0)),
        ('shutter',516,(12,5),(-145,14),(0,0)),
        ('stairs',607,(-41,26),(126,14),(-53,18)),
        ('rail',393,(-8,8),(145,16),(0,0)),
        ('ladder',541,(9,4),(-134,13),(-6,1)),
        ('window',465,(-10,6),(149,13),(0,0)),
        ('tube-lamp',307,(-14,-46),(154,38),(-8,-58)),
        ('lamp-cage',481,(-21,7),(121,16),(0,0)),
        ('camera',493,(-31,-6),(127,9),(-50,-4)),
        ('siren',452,(-7,10),(138,32),(0,0))]
    if test:layout=[layout[i] for i in (0,1,3,11,12)]
    g=Gallery(1600,sum(h for _,h,*_ in layout))
    studio(g);top=0
    for col,(name,h,a,b,c) in enumerate(layout,1):
        g.label('%02d'%col,26,top+34,23,True)
        g.label(name,78,top+35,29,False,1.045)
        g.bg[top+15:top+38,59:61]=(94,103,101)
        g.label('%s TRI'%format(report[name][0],','),335,top+34,19,False,1.09)
        g.label('PBR    /    TWO VIEWS',902,top+34,18,True,1.08)
        g.label('BASE COLOUR',1308,top+34,18,False,1.13)
        for j,((left,right),(az,el)) in enumerate(zip([(0,596),(596,1140),(1143,1600)],(a,b,c))):
            gy,gx=np.mgrid[0:h-52,left:right]
            v=gy/(h-52);u=((gx-(868 if j<2 else 1380))/(865 if j<2 else 261))
            tone=.65+.24*np.sin(v*pi*.96)+.046*np.cos(u*pi)+.089*v
            tone+=np.random.default_rng(57*col+j).normal(0,.003,tone.shape)
            g.bg[top+52:top+h,left:right]=(tone[:,:,None]*np.array([137,143,141] if j<2 else [110,118,117])).astype('B')
            grounded=name in ['vault-door','safe-cage','door-steel','door-double','rail','ladder','siren']
            g.place(name,az,el,(left+right)*.5,top+h*.5+23,right-left-48,h-111,shadow=grounded,base=j==2)
        top+=h
    g.finish(file,samples,lit=True)
def distant():
    # Eye-level perspective, 65 degree horizontal field of view on a 1600 px display
    g=Gallery(1600,2260,True)
    for i,(name,az) in enumerate([('vault-door',8),('door-double',-8),('safe-cage',-15),('stairs',-24)]):
        for j,dist in enumerate([8,20,40]):
            # perspective divide with camera origin at 1.65 m
            x=[397,1020,1400][j];y=300+540*i
            focal=1600/(2*math.tan(math.radians(32.5)))
            R=Matrix.Rotation(math.radians(az),4,'Z')
            for ob in assets[name]:
                me=ob.data.copy()
                for v in me.vertices:
                    p=R@(v.co+ob.location)
                    v.co=(x-800+p.x*focal/(p.y+dist),p.y,1130-y+(p.z-1.65)*focal/(p.y+dist))
                g.add(bpy.data.objects.new('Range check',me))
    g.finish('tmp/range.png',4)

def load_exports():
    """Re-read final triangles, transforms, names and UVs. The same mapped preview
    shaders are bound to the embedded atlas, already checked byte for byte."""
    for items in assets.values():
        for ob in items:bpy.data.objects.remove(ob,do_unlink=True)
    assets.clear()
    for name in limits:
        retained_mats=set(bpy.data.materials)
        retained_images=set(bpy.data.images)
        bpy.ops.object.select_all(action='DESELECT')
        bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/'+name+'.glb'))
        items=list(bpy.context.selected_objects)
        assert all(o.type=='MESH' and len(o.data.uv_layers)==1 for o in items)
        assert sum(len(o.data.loop_triangles) for o in items)==report[name][0]
        for o in items:
            for i,m in enumerate(o.data.materials):
                key=m.name.split('.')[0]
                o.data.materials[i]=next(m for m in mats.values() if m.name==key)
        assets[name]=items
        for m in set(bpy.data.materials)-retained_mats:
            bpy.data.materials.remove(m,do_unlink=True)
        for im in set(bpy.data.images)-retained_images:
            bpy.data.images.remove(im,do_unlink=True)

def closeups(lock_only=False):
    g=Gallery(1600,1600)
    studio(g)
    g.place('vault-door',-21,8,800,680,1440,1440,scale=1100)
    g.finish('tmp/lock.png',10,lit=True)
    if lock_only:return
    g=Gallery(1600,1120)
    studio(g)
    for j,(name,az,el) in enumerate((('camera',-23,-10),('siren',5,16),('lamp-cage',-46,4),('tube-lamp',-16,-65))):
        g.place(name,az,el,400+(j%2)*800,280+(j//2)*560,758,523)
    g.finish('tmp/fittings.png',10,lit=True)
