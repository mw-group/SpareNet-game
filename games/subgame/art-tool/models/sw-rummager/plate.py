import bpy,os
from form import *
from mathutils import Euler
def srgb(color):
    if type(color)==int:color=[color]*3
    return [((v/255+.055)/1.055)**2.4 if v>10 else v/3294.6 for v in color]+[1]
def emission(key,img=None):
    mat=bpy.data.materials.new(str(key));mat.use_nodes=True
    ns=mat.node_tree.nodes;ns.clear();link=mat.node_tree.links.new
    out=ns.new('ShaderNodeOutputMaterial');e=ns.new('ShaderNodeEmission')
    link(e.outputs[0],out.inputs[0])
    if img:
        tex=ns.new('ShaderNodeTexImage');tex.image=img;tex.interpolation='Linear'
        link(tex.outputs[0],e.inputs[0])
    else:e.inputs[0].default_value=srgb(key)
    return mat
class Board:
    def __init__(self,m,img,W,H):
        self.skins=m;self.mat=emission('ink',img);self.w=W;self.h=H
        self.scene=bpy.context.scene
        sc=self.scene
        for ob in list(sc.objects):ob.hide_render=True
        cam=bpy.data.cameras.new('Proof');cam.type='ORTHO';cam.ortho_scale=max(W,H)/100
        ob=bpy.data.objects.new('Proof',cam);sc.collection.objects.link(ob)
        ob.location=(W/200,-30,-H/200);ob.rotation_euler[0]=pi/2;sc.camera=ob
        sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=5
        sc.cycles.use_denoising=False;sc.cycles.max_bounces=0
        sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.resolution_percentage=100
        sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
        sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
        sc.render.filter_size=1.1
    def obj(self,p,f,mat,uv=None):
        me=bpy.data.meshes.new('Plate')
        me.from_pydata((np.array(p)*.01).tolist(),[],f);me.materials.append(mat)
        if uv is not None:
            u=me.uv_layers.new()
            u.data.foreach_set('uv',(uv/512).astype('f').ravel())
        ob=bpy.data.objects.new('Plate',me);self.scene.collection.objects.link(ob)
        return ob
    def block(self,x,y,w,h,c,d=1660):
        self.obj([(x,d,-y),(x+w,d,-y),(x+w,d,-y-h),(x,d,-y-h)],[(0,1,2,3)],emission(c))
    def text(self,x,y,words,size,c,align='CENTER',spacing=1.26):
        font=bpy.data.curves.new('Type','FONT');font.body=words;font.size=size*.01
        font.align_x=align;font.align_y='CENTER';font.space_character=spacing
        ob=bpy.data.objects.new('Type',font);self.scene.collection.objects.link(ob)
        ob.location=(x*.01,-18,-y*.01);ob.rotation_euler[0]=pi/2;font.materials.append(emission(c))
    def figure(self,x,y,scale,angle=0,pitch=0,pose=None,parts=(0,1),focus=None,box=None,distance=None,crop=None):
        R=np.asarray(Euler((radians(pitch),0,0)).to_matrix())@np.asarray(Euler((0,0,radians(angle))).to_matrix())
        pp=[]
        for i in parts:
            m=self.skins[i]
            p=m.p if pose is None else pose.skin(m)
            pp.append(p@R.T)
        pts=np.vstack(pp);lo=pts.min(0);hi=pts.max(0)
        if box:scale=min(scale,box[0]/(hi[0]-lo[0]),box[1]/(hi[2]-lo[2]))
        center=(lo+hi)*.5 if focus is None else np.array(focus)@R.T
        for i,p in zip(parts,pp):
            m=self.skins[i]
            xyz=(p-center)*scale
            if distance:xyz[:,[0,2]]/=1+(p-center)[:,1:2]/distance
            xyz+=v(x,0,-y)
            if crop is None:
                self.obj(xyz,m.f.tolist(),self.mat,m.uv)
            else:
                pts=[];uvs=[]
                for f,uv in zip(m.f,m.uv):
                    poly=list(np.column_stack([xyz[f],uv]))
                    for axis,d,s in [(0,crop[0],1),(0,crop[2],-1),(2,-crop[1],-1),(2,-crop[3],1)]:
                        if not poly:break
                        clipped=[]
                        for j,b in enumerate(poly):
                            a=poly[j-1]
                            da=(a[axis]-d)*s;db=(b[axis]-d)*s
                            if (da<0)!=(db<0):clipped.append(a+(b-a)*(da/(da-db)))
                            if db>=0:clipped.append(b)
                        poly=clipped
                    for j in range(1,len(poly)-1):
                        r=np.array([poly[0],poly[j],poly[j+1]])
                        pts.extend(r[:,:3]);uvs.append(r[:,3:])
                if pts:self.obj(pts,np.arange(len(pts)).reshape(-1,3).tolist(),self.mat,np.array(uvs))
    def render(self,path):
        self.scene.render.filepath=os.path.abspath(path)
        bpy.ops.render.render(write_still=True)
def study(m,img):
    B=Board(m,img,1800,1040)
    for j,c in enumerate([(191,185,176),19,(227,224,216),128]):
        B.block(450*j,0,450,520,c)
        B.figure(225+450*j,260,411,[0,-90,180,44][j],3,box=(423,490))
    B.block(0,520,1800,520,(152,147,140))
    B.figure(243,784,420,90,1,box=(440,485))
    B.figure(700,784,410,-147,8,box=(435,475))
    B.figure(1170,785,512,-28,2,parts=(0,2),box=(425,471))
    B.figure(1580,785,382,14,3,parts=(0,1,3),box=(408,480))
    B.render('tmp/turn.png')

def preview(m,img):
    from motion import hard_poses,demos
    B=Board(m,img,1900,1200)
    B.block(0,0,1900,1200,(183,178,168))
    for j,p in enumerate(hard_poses(m)):
        B.figure(252+j*485,229,360,[-66,-16,82][j],10,p,box=(460,428))
    B.figure(1660,214,365,164,8,parts=(0,2))
    for i,r in enumerate(demos()):
        for j,p in enumerate(r):
            B.figure(95+190*j,575+242*i,184,[9,34,61][i],4,p,box=(186,229))
    B.render('tmp/poses.png')

def finished(m,play):
    from motion import hard_poses
    with open('tmp/proof.jpg','wb') as fp:fp.write(play.img)
    img=bpy.data.images.load(os.path.abspath('tmp/proof.jpg'),check_existing=False)
    W=1600;H=2310
    ink=(36,34,33);faint=(191,185,174);milk=(238,235,226);clay=(197,192,183)
    B=Board(m,img,W,H);b=B.block;txt=B.text;fig=B.figure
    B.scene.cycles.samples=18
    b(0,0,W,74,ink)
    txt(33,37,'THE RUMMAGER',36,milk,'LEFT',1.22)
    txt(1567,38,f'THE DROPFIELDS     /     1.15 M     /     {play.faces:,} TRIANGLES'.replace(',', ' '),16,faint,'RIGHT',1.33)
    b(0,74,W,510,(207,202,193))
    for x,angle,w,cap in [(191,0,370,'FRONT'),(600,-90,432,'PROFILE'),(1000,180,365,'BACK'),(1394,35,396,'THREE QUARTER')]:
        fig(x,314,389,angle,1.7,box=(w,452))
        txt(x,559,cap,15,ink,spacing=1.5)
    for left,right,c,fg in [(0,533,8,clay),(533,1067,(126,124,121),milk),(1067,W,(242,239,232),ink)]:
        b(left,584,right-left,313,c)
        for x,d in [(left+168,3),(left+410,10)]:
            fig(x,725,642/d,distance=d)
            txt(x,874,str(d)+' M',15,fg,spacing=1.42)
    b(0,897,W,347,(177,172,164))
    for j,(x,cap,p) in enumerate(zip([263,800,1337],['OVER THE HEAD','SEATED','ON THE BUNDLE'],hard_poses(m))):
        fig(x,1054,367,[-62,-23,76][j],[6,10,7][j],p,box=(483,281))
        txt(x,1219,cap,15,ink,spacing=1.39)
    b(0,1244,506,301,ink)
    b(506,1244,344,301,(137,133,127))
    b(850,1244,325,301,(115,111,105))
    b(1175,1244,425,301,(70,68,65))
    fig(253,1398,1040,-9,4,parts=(0,1),focus=(0,-.381,.618),crop=(0,1244,506,1545))
    fig(678,1380,289,164,4,parts=(0,2),box=(313,240))
    fig(1013,1380,195,-150,4,parts=(0,1,3),box=(298,245))
    txt(678,1521,'AFTER THE BURST',14,milk,spacing=1.32)
    txt(1013,1521,'WITH LEAD',14,milk,spacing=1.32)
    fig(1387,1395,710,165,6,parts=(1,),focus=(.003,.465,.716),crop=(1175,1244,1600,1545))
    rows=[
        ('idle',[0,8,11,17,23,32,41,45,52,60],10,'2.40 S      /      72 FRAMES'),
        ('rummage',[0,3,7,15,21,28,34,39,43,50],28,'2.00 S      /      RELEASE  1.30 S'),
        ('walk',np.arange(10)*1.86,67,'0.62 S      /      3.5 M/S')]
    for j,(name,at,angle,detail) in enumerate(rows):
        y=1545+255*j
        b(0,y,W,41,ink);b(0,y+41,W,214,[(204,199,190),(188,182,173),(203,197,187)][j])
        txt(29,y+20.5,name.upper(),18,milk,'LEFT',1.39)
        txt(1571,y+20.5,detail+'      /      30 FPS',14,faint,'RIGHT',1.33)
        for i,t in enumerate(at):
            x=80+i*160
            fig(x,y+144,161,angle,3,play.pose(name,t),box=(154,189))
            if name=='rummage' and t==39:b(x-21,y+246,42,3,ink)
    B.render('out/sheet.png')

def paint_test(m,img):
    """Unlit inspection at print scale, including the back of the empty coat."""
    B=Board(m,img,1800,1450)
    for j,a in enumerate([0,-29,56,-90]):
        x=j*450
        B.block(x,0,450,380,(168,162,154))
        B.figure(x+225,190,1490,a,3,parts=(0,1),focus=(0,-.377,.62),crop=(x,0,x+450,380))
    for j,(a,c) in enumerate([(0,13),(-90,189),(145,100)]):
        x=j*600
        B.block(x,380,600,690,c)
        B.figure(x+300,725,841,a,3,parts=(0,),box=(575,654))
    for j,(a,c) in enumerate([(0,205),(38,8),(88,124),(180,230),(214,13),(331,190)]):
        x=j*300
        B.block(x,1070,300,380,c)
        B.figure(x+150,1260,290,a,2,box=(297,355))
    B.render('tmp/paint.png')
