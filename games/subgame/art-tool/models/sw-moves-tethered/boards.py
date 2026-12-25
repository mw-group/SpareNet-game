"""Unlit proofing views projected from glTF samples. No edits to the asset."""
import bpy,os
from choreography import *
ivory=(244,237,218);ink=(30,33,40);pearl=(175,179,178);black=(0,0,0)
def col(c):return tuple(((i/255+.055)/1.055)**2.4 for i in c)+(1.,)
def init(gl,sc):
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading
    sh.light='FLAT';sh.color_type='TEXTURE';sh.show_cavity=False;sh.show_object_outline=False
    sh.show_specular_highlight=False
    sc.display.render_aa='8';sc.render.resolution_percentage=100
    sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
    sc.world=bpy.data.worlds.new('Ground');sc.world.color=col(pearl)[:3]
    cam=bpy.data.objects.new('Board',bpy.data.cameras.new('lens'))
    sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO'
    cam.data.clip_start=1;cam.data.clip_end=15000;cam.location=(0,0,7500)
    v=gl.g['bufferViews'][gl.g['images'][0]['bufferView']]
    path=os.path.abspath('tmp/ash.jpg')
    open(path,'wb').write(gl.buf[v['byteOffset']:v['byteOffset']+v['byteLength']])
    tex=bpy.data.materials.new('ash');tex.use_nodes=True
    im=tex.node_tree.nodes.new('ShaderNodeTexImage')
    im.image=bpy.data.images.load(path)
    tex.node_tree.nodes.active=im
    tex.node_tree.links.new(im.outputs[0],tex.node_tree.nodes.get('Principled BSDF').inputs[0])
    meshes=[]
    for uv,(P,W,F) in zip(gl.uv,gl.meshes):
        me=bpy.data.meshes.new('figure');me.from_pydata(P[:,:3].tolist(),[],F.tolist())
        me.uv_layers.new().data.foreach_set('uv',((uv*[1,-1])+[0,1]).astype('f').ravel())
        me.materials.append(tex);meshes.append(me)
    return meshes
class Board:
    def __init__(self,sc,meshes,w,h):
        self.sc=sc;self.meshes=meshes;self.w=w;self.h=h;self.mats={};self.items=[]
        sc.render.resolution_x=w;sc.render.resolution_y=h;sc.camera.data.ortho_scale=max(w,h)
    def add(self,me,x,y,z,c=None):
        if c is not None:
            if c not in self.mats:
                m=bpy.data.materials.new('ink');m.diffuse_color=col(c);self.mats[c]=m
            me.materials.clear();me.materials.append(self.mats[c])
        ob=bpy.data.objects.new('plate',me);self.sc.collection.objects.link(ob)
        ob.location=(x-self.w/2,self.h/2-y,z);self.items.append(ob)
    def box(self,x,y,w,h,c,z=-2400):
        me=bpy.data.meshes.new('field')
        me.from_pydata([(0,0,0),(w,0,0),(w,-h,0),(0,-h,0)],[],[(3,2,1,0)])
        self.add(me,x,y,z,c)
    def text(self,x,y,body,size=18,c=ivory,align='LEFT',spacing=1.1):
        font=bpy.data.curves.new('caption','FONT');font.body=body
        font.align_x=align;font.align_y='CENTER';font.size=size;font.space_character=spacing
        self.add(font,x,y,2700,c)
    def pose(self,points,x,y,scale,c=None,center=None):
        P=np.vstack(points)
        if center is None:center=(P.max(0)+P.min(0))*.5
        for m,p in zip(self.meshes,points):
            me=m.copy();co=(p-center)*scale
            me.vertices.foreach_set('co',co[:,[0,2,1]].astype('f').ravel());me.update()
            self.add(me,x,y,0,c)
    def save(self,path):
        self.sc.render.filepath=os.path.abspath(path)
        bpy.ops.render.render(write_still=True)
        for ob in self.items:
            me=ob.data;bpy.data.objects.remove(ob,do_unlink=True)
            if me.users==0:
                (bpy.data.meshes if isinstance(me,bpy.types.Mesh) else bpy.data.curves).remove(me)
def view(P,angle=0,high=0,d=0,eye=0):
    pp=[(p-eye*Z)@yaw(angle).T@pitch(high).T for p in P]
    if d:
        for p in pp:p[:,[0,2]]*=d/np.maximum(d-p[:,1:2],.25)
    return pp
def proof(gl,sc,meshes):
    for cut in range(0,len(gl.clips),2):
        entries=list(gl.clips)[cut:cut+2]
        b=Board(sc,meshes,12*212,3*318*len(entries))
        for ix,n in enumerate(entries):
            for r,cam in enumerate([(),(-90,),(0,18,4.1,2.72)]):
                top=(ix*3+r)*318; b.box(0,top,2544,318,[(154,157,157),(188,184,173),(137,151,161)][r])
                b.box(0,top,2544,28,ink,-2100);b.text(10,top+14,n.upper()+'    /    '+['FRONT','PROFILE','PLAYER'][r])
                for i,t in enumerate(np.linspace(0,lengths[n],12)):
                    pp=view(gl.sample(n,t),*cam)
                    P=np.vstack(pp);scale=min(196/np.ptp(P[:,0]),266/np.ptp(P[:,2]))
                    b.pose(pp,106+212*i,top+172,scale)
                    if i:b.text(201+212*i,top+14,f'{t/30:.2f}',15,ivory,'RIGHT')
        b.save(f'tmp/proof{cut//2}.png')
    b=Board(sc,meshes,2000,930);b.box(0,0,2000,930,ivory)
    for j,(n,t) in enumerate([('stonefall',19),('ropewhirl',10)]):
        for i,cam in enumerate([(),(40,),(-90,),(0,18,4.1,2.72)]):
            pp=view(gl.sample(n,t),*cam);P=np.vstack(pp)
            b.pose(pp,250+i*500,235+j*452,min(465/np.ptp(P[:,0]),410/np.ptp(P[:,2])),black)
    b.save('tmp/holds.png')
def render(gl,sc,args):
    meshes=init(gl,sc)
    if 'proof' in args:proof(gl,sc,meshes)
    if not args or 'sheet' in args:sheet(gl,sc,meshes)

def sheet(gl,sc,meshes):
    # Contact sheet set in metres for the top register. Each exposure below
    # gets its own crop so low and wide acts are still legible at 1600px.
    sc.display.render_aa='16'
    w=1600;top=1140;row=273;h=top+8*row+42
    b=Board(sc,meshes,w,h)
    stone=(150,158,161);ash=(174,176,173);sky=(107,122,134)
    gold=(224,174,99);line=(77,85,91)
    b.box(0,0,w,h,ink,-2600)
    b.text(32,42,'THE TETHERED ONE',46,ivory,spacing=1.06)
    b.text(1568,44,'MOTION STUDY      /      08 ACTIONS      /      30 FPS',18,gold,'RIGHT')
    b.box(0,83,w,620,stone)
    resting=gl.sample('stonefall',0.)
    def fit(pp,x,y,bw,bh,c=None,scale=None):
        P=np.vstack(pp)
        b.pose(pp,x,y,scale or min(bw/np.ptp(P[:,0]),bh/np.ptp(P[:,2])),c)
    for x,a,caption,bw in [(151,0,'FRONT',262),(458,-90,'PROFILE',338),(765,180,'BACK',246),(1065,33,'THREE QUARTER',308)]:
        pp=view(resting,a)
        fit(pp,x,379,bw,540,scale=182)
        b.text(x,675,caption,17,ink,'CENTER',1.27)
    b.box(1240,83,360,620,sky,-2200)
    b.text(1420,118,'IN GAME',17,ivory,'CENTER',1.3)
    for x,d in [(1366,3),(1530,10)]:
        pp=view(resting,0,0,d,1.5)
        scale=407/d
        P=np.vstack(pp);center=(P.max(0)+P.min(0))/2;center[2]=P[:,2].min()
        b.pose(pp,x,591,scale,center=center)
        b.text(x,627,str(d)+' M',16,ivory,'CENTER')
    # Hold and release. Front and profile on paper, in-game colours on slate.
    b.box(0,703,w,43,ink)
    b.text(26,725,'HELD WARNINGS',20,gold)
    b.text(1574,725,'CONTACT',20,gold,'RIGHT')
    b.box(0,746,932,394,ivory)
    b.box(932,746,668,394,sky)
    for i,(n,t,cap) in enumerate([('stonefall',19,'STONEFALL      0.50 - 0.80 S'),('ropewhirl',9,'ROPEWHIRL      0.20 - 0.40 S')]):
        pp=gl.sample(n,t)
        for j,angle in enumerate([0,-90]):
            fit(view(pp,angle),116+466*i+232*j,929,213,311,black)
        b.text(233+466*i,1111,cap,16,ink,'CENTER')
    b.box(465,773,1,340,(178,175,162),-2000)
    fit(view(gl.sample('stonefall',30),-79,5),1266,847,592,143)
    fit(view(gl.sample('ropewhirl',18.5),-85,13),1266,1015,600,164)
    b.text(1266,1111,'STONEFALL    1.00 S         /         ROPEWHIRL    0.62 S',16,ivory,'CENTER')
    cams=[(-23,14),(-9,20),(-16,4),(-8,25),(-8,26),(21,20),(15,0),(-18,5)]
    desc=['HIT   1.00 - 1.12 S      /      STEP   3.2 M','HIT   0.50 - 0.75 S','RECOIL','EXPOSED','THRUST   0.60 S      /      RELEASE   1.05 S','RECOVERY','RELEASE','ALERT']
    for ix,(name,end) in enumerate(lengths.items()):
        y=top+ix*row
        b.text(22,y+21,f'{ix+1:02}',17,gold)
        b.text(78,y+21,name,26,ivory)
        b.text(875,y+21,desc[ix],15,gold,'CENTER')
        b.text(1575,y+21,f'{end} F     /     {end/30:.2f} S',17,ivory,'RIGHT')
        b.box(0,y+41,w,row-41,(ash,stone)[ix%2])
        for i,t in enumerate(np.linspace(0,end,12)):
            pp=view(gl.sample(name,t),*cams[ix])
            x=(i+.5)*w/12
            if i:b.box(x-w/24,y+55,1,row-68,(146,151,151) if ix%2==0 else (126,136,142),-2200)
            fit(pp,x,y+146,123,192)
            b.text(x,y+256,f'{t/30:.2f}',14,ink,'CENTER')
    b.text(22,h-21,'12 EVEN SAMPLES PER ACTION     /     SECONDS     /     INDIVIDUAL FRAMING',15,ivory)
    b.text(1578,h-21,'3,196 TRIANGLES     /     1,024 PX     /     UNLIT',15,ivory,'RIGHT')
    b.save('out/sheet.png')
