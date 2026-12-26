"""Unlit review boards in Blender Workbench. One atlas per review pass."""
import bpy
from playback import *
def prepare():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='BLENDER_WORKBENCH'
    s.render.fps=30
    s.display.shading.light='FLAT'
    s.display.shading.color_type='TEXTURE'
    s.display.shading.show_shadows=False
    s.display.shading.show_cavity=False
    s.display.shading.show_specular_highlight=False
    s.display.render_aa='8'
    s.view_settings.view_transform='Standard'
    s.world=bpy.data.worlds.new('ground')
    s.world.color=(.75,.757,.73)
    s.render.film_transparent=False
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.file_format='PNG'
    bpy.ops.object.camera_add(location=(0,0,100))
    s.camera=bpy.context.object
    ca=s.camera.data
    ca.type='ORTHO';ca.clip_end=500
    open('tmp/ink.jpg','wb').write(imgbytes())
    tex=bpy.data.images.load(os.path.abspath('tmp/ink.jpg'))
    mats=[]
    for name in ['Vellum','Ink']:
        ma=bpy.data.materials.new(name)
        ma.use_nodes=True
        if name=='Vellum':
            node=ma.node_tree.nodes.new('ShaderNodeTexImage')
            node.image=tex;ma.node_tree.nodes.active=node
            ma.node_tree.links.new(node.outputs[0],ma.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
        else:ma.diffuse_color=(0,0,0,1)
        mats.append(ma)
    return s,mats
def proj(V,az=0,el=0,eye=None,focus=None):
    d=yaw(az)@pitch(-el)@-Y if eye is None else unit(eye-focus)
    r=unit(np.cross(Z,d))
    up=np.cross(d,r)
    U=(V-(O if focus is None else focus))@np.column_stack([r,up,d])
    if eye is not None:
        h=np.linalg.norm(eye-focus)
        U[:,:2]*=h/np.maximum(.25,h-U[:,2:])
    return U
def view(a,t,d):
    V=a.pts(t)
    if d=='hero':
        high=0 if a.big else 4.04*ramp(15,18,t)*ramp(52.5,48,t)
        return proj(V+Z*high,eye=v(0,-6 if a.big else -4.5,2.25),focus=v(0,-.32 if a.big else 0,2.13+high))
    return proj(V,*d)
class Board:
    def __init__(self,w,h):
        self.w=w;self.h=h
        self.s,self.mats=prepare()
        self.V=[];self.UV=[];self.F=[];self.A=[]
        self.n=0
    def add(self,m,V,x,y,scale,bw=False):
        self.V.append((V*scale+[x-self.w*.5,self.h*.5-y,0])*[.01,.01,.01])
        self.UV.append(m.UV)
        self.F.append(m.F+self.n);self.n+=len(V)
        self.A.append(np.full(len(m.F),int(bw),np.int32))
    def grid(self,a,ts,d,x,y,w,h,bw=False,margin=.94):
        vs=[view(a,t,d) for t in ts]
        u=np.concatenate(vs)
        top=u[:,1].max();base=u[:,1].min()
        wid=max(np.ptp(V[:,0]) for V in vs)
        scale=min(w/wid,h/(top-base))*margin
        for i,V in enumerate(vs):
            mid=(V[:,0].max()+V[:,0].min())/2
            self.add(a.m,V,x+w*(.5+i)-mid*scale,y+h/2+(top+base)/2*scale,scale,bw)
    def render(self,file,aa='8'):
        s=self.s
        me=bpy.data.meshes.new('Poses')
        V=np.concatenate(self.V);F=np.concatenate(self.F);uv=np.concatenate(self.UV)
        me.from_pydata(V.tolist(),[],F.tolist())
        layer=me.uv_layers.new()
        layer.data.foreach_set('uv',np.asarray(uv[F.ravel()],np.float32).ravel())
        for m in self.mats:me.materials.append(m)
        me.polygons.foreach_set('material_index',np.concatenate(self.A))
        ob=bpy.data.objects.new(me.name,me);s.collection.objects.link(ob)
        s.camera.data.ortho_scale=max(self.w,self.h)*.01
        s.render.resolution_x=self.w;s.render.resolution_y=self.h
        s.render.resolution_percentage=100
        s.display.render_aa=aa
        s.render.filepath=os.path.abspath(file+'.png')
        bpy.ops.render.render(write_still=True)
def study(acts,label):
    for a in acts:
        ts=([27.6,29.5,31.8,34,37,40.5] if a.big else [42,44,46.2,48,50,52.5])
        b=Board(1800,1240)
        for j,d in enumerate([(0,0),(90,0),'hero',(0,-12 if a.big else -62)]):
            b.grid(a,ts,d,0,310*j,300,310,j==3)
        b.render('tmp/'+label+a.name)

def details(acts,label):
    b=Board(1650,1220)
    for i,a in enumerate(acts):
        for j,d in enumerate(([(0,-5),(73,0),'hero'] if a.big else ['hero',(0,-74),(47,-37)])):
            V=view(a,a.peak,d)
            cx=(V[:,0].max()+V[:,0].min())*.5
            cy=(V[:,1].max()+V[:,1].min())*.5
            scale=min(550/np.ptp(V[:,0]),610/np.ptp(V[:,1]))*.95
            b.add(a.m,V,550*(j+.5)-cx*scale,610*(i+.5)+cy*scale,scale)
    b.render('tmp/'+label+'detail','16')

def even(a):
    # Equal subintervals shifted together to land on the new key each time.
    return a.peak+(np.arange(12)-(3 if a.big else 4))*a.last/12
def rushes(acts,label=''):
    for a in acts:
        b=Board(2160,2016)
        for j,d in enumerate([(0,0),(90,0),'hero']):
            vs=[view(a,t,d) for t in even(a)]
            u=np.concatenate(vs)
            top=u[:,1].max();base=u[:,1].min()
            w=max(np.ptp(V[:,0]) for V in vs)
            scale=min(360/w,336/(top-base))*.94
            for i,V in enumerate(vs):
                x=360*(.5+i%6);y=336*(2*j+i//6+.5)
                mid=(V[:,0].max()+V[:,0].min())/2
                b.add(a.m,V,x-mid*scale,y+(top+base)*.5*scale,scale)
        b.render('tmp/'+label+'strips-'+a.name)

def arc_check(acts):
    for a in acts:
        b=Board(1920,1100)
        ts=([27.6,28.6,29.6,30.6,31.8,32.8,33.8,34.8,35.8,36.8,37.8,38.8,39.8,40.8] if a.big else [42,42.8,43.6,44.4,45.2,46,46.8,47.6,48.4,49.2,50,50.8,51.6,52.5])
        for j,d in enumerate([(65,-5) if a.big else (22,-41),'hero']):
            for i in range(2):
                b.grid(a,ts[i*7:i*7+7],d,0,(j*2+i)*275,1920/7,275,j==1)
        b.render('tmp/arc-'+a.name)
