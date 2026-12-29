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
    def place(self,name,az,el,x,y,w,h,scale=None,shadow=False):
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
            self.add(o)
        if shadow:self.shadows.append((x,y+s*extent[2]*.493,s*extent[0]*.45,max(4.,s*extent[2]*.028)))
        return s
    def add(self,o):
        bpy.context.collection.objects.link(o);self.spawn.append(o)
    def label(self,text,x,y,size=24,gold=False,tracking=1.08):
        f=bpy.data.curves.new('Label','FONT')
        f.body=text;f.size=size;f.space_character=tracking;f.materials.append(self.gold if gold else self.white)
        o=bpy.data.objects.new('Label',f);o.rotation_euler.x=pi/2;o.location=(x-self.w/2,-2200,self.h/2-y)
        self.add(o)
    def finish(self,file,samples=3,aa=1):
        scene=bpy.context.scene
        ca=bpy.data.cameras.new('Orthographic');ca.type='ORTHO';ca.ortho_scale=max(self.h,self.w);ca.clip_end=20000
        cam=bpy.data.objects.new('Preview',ca);cam.rotation_euler.x=pi/2;cam.location=(0,-5000,0)
        self.add(cam);scene.camera=cam
        scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=samples
        scene.cycles.use_denoising=False;scene.cycles.max_bounces=0;scene.cycles.transparent_max_bounces=10
        scene.render.film_transparent=True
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
    g.finish(file,3)

def sheet(file='out/sheet.png',samples=8):
    layout=[
        (840,[(1600,'vault-door',(-13,5),(153,11))]),
        (554,[(875,'safe-cage',(-14,7),(144,12)),(725,'door-steel',(6,2),(-145,8))]),
        (507,[(764,'door-double',(-7,2),(151,9)),(836,'shutter',(12,5),(-146,12))]),
        (565,[(1140,'stairs',(-43,27),(119,9)),(460,'ladder',(5,1),(136,10))]),
        (375,[(763,'window',(-15,6),(146,11)),(837,'rail',(12,6),(-149,15))]),
        (418,[(938,'tube-lamp',(-12,-44),(155,-16)),(662,'lamp-cage',(0,2),(122,10))]),
        (415,[(899,'camera',(-32,-6),(120,11)),(701,'siren',(-10,8),(142,29))])]
    g=Gallery(1600,sum(h for h,_ in layout)+10)
    col=0;top=0
    for h,row in layout:
        x=0
        for w,name,a,b in row:
            col+=1
            # Desaturated drafting board with a low warm bounce, behind the unlit renders.
            Y,X=np.mgrid[0:h-54,0:w-10]
            shade=.73+.21*np.sin(Y/(h-54)*pi*.97)+.07*np.cos((X/(w-10)-.48)*pi*1.6)+.053*(Y/(h-54))
            shade+=np.random.default_rng(col).normal(0,.003,Y.shape)
            g.bg[top+54:top+h,x+5:x+w-5]=(shade[:,:,None]*np.array([124,130,125])).astype(np.uint8)
            g.label('%02d'%col,x+24,top+35,23,True)
            g.label(name,x+74,top+36,28,False,1.06)
            g.bg[top+16:top+38,x+58:x+59]=(92,98,92)
            n=report[name][0]
            g.label('%d TRI'%n,x+w-133,top+34,17,False,1.13)
            if name=='tube-lamp':
                g.place(name,*a,x+w*.48,top+175,w*.9,172)
                g.place(name,*b,x+w*.54,top+335,w*.88,112)
            else:
                for i,(az,el) in enumerate((a,b)):
                    g.place(name,az,el,x+w*(.25+.5*i),top+h*.5+25,w*.455,h-111,shadow=name not in ('window','camera','lamp-cage','shutter','stairs'))
            x+=w
        top+=h
    g.finish(file,samples)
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
    """Re-read final triangles, transforms, names and UVs. The same unlit preview
    shaders are bound to the embedded atlas, already checked byte for byte."""
    for items in assets.values():
        for ob in items:bpy.data.objects.remove(ob,do_unlink=True)
    assets.clear()
    for name in limits:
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
