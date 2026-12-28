"""Rebuild everything with node blender.mjs make.py
Optional views: refs, study all, court, detail, distance, sheet.
The reference run performs only inspection and rendering.
"""
import bpy,sys,os,math,struct,json
import numpy as np
from mathutils import Vector,Matrix
from math import radians,pi
from pathlib import Path
base = Path(__file__).resolve().parent
os.chdir(base)
sys.path.insert(0,str(base))
for folder in ('tmp','out'):Path(folder).mkdir(exist_ok=True)
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
assets=['ball','crab','star','bench','net','mesh','post','parasol','parasol2']
limits=dict(zip(assets,[860,550,220,270,1140,940,340,320,320]))
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def loadraw(path):
    data=Path(path).read_bytes()
    k=20+struct.unpack_from('<I',data,12)[0]
    j=json.loads(data[20:k])
    def acc(index):
        a=j['accessors'][index]
        v=j['bufferViews'][a['bufferView']]
        n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        return np.frombuffer(data,dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],offset=k+8+v.get('byteOffset',0)+a.get('byteOffset',0),count=n*a['count']).reshape(-1,n)
    return j,acc,data[k+8:]
def inspect():
    for name in assets:
        j,acc,_=loadraw('refs/'+name+'.glb')
        for m in j['meshes']:
            a=m['primitives'][0]['attributes']
            vs=acc(a['POSITION'])[:,[0,2,1]]*[1,-1,1]
            colors=(np.clip(acc(a['COLOR_0']),0,1)**(1/2.2)*255).round().astype(int)
            print(name,vs.min(0),vs.max(0))
            for c in np.unique(colors,axis=0)[:25]:
                pts=vs[(colors==c).all(1)]
                print('#%02x%02x%02x'%tuple(c),len(pts),pts.min(0).round(3),pts.max(0).round(3))
def sRGB(s):
    a=np.array(list(bytes.fromhex(s)))/255.
    return tuple(np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4))+(1.,)
def emission(name,color=None,im=None,attr=None):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    tree=mat.node_tree
    tree.nodes.clear()
    e=tree.nodes.new('ShaderNodeEmission')
    tree.links.new(e.outputs[0],tree.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    if color:
        e.inputs[0].default_value=sRGB(color)
    elif im:
        tex=tree.nodes.new('ShaderNodeTexImage')
        tex.image=im
        tree.links.new(tex.outputs[0],e.inputs[0])
    else:
        col=tree.nodes.new('ShaderNodeVertexColor')
        col.layer_name=attr
        tree.links.new(col.outputs[0],e.inputs[0])
    return mat
def render(folder,layout,w,h,out,samples=3):
    reset()
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=samples
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.world=bpy.data.worlds.new('Porcelain')
    sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs['Color'].default_value=sRGB('edf3eb')
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_x,sc.render.resolution_y=w,h
    sc.render.resolution_percentage=100
    cam_data=bpy.data.cameras.new('press')
    cam_data.type='ORTHO'
    cam_data.ortho_scale=max(w,h)
    cam_data.clip_end=1e4
    cam=sc.camera=bpy.data.objects.new('camera',cam_data)
    sc.collection.objects.link(cam)
    cam.location=(w/2,-h/2,3500)
    catalog={}
    subset=assets if folder=="refs" else [n for n in assets if (base/folder/(n+".glb")).exists()]
    for name in subset:
        bpy.ops.object.select_all(action='DESELECT')
        bpy.ops.import_scene.gltf(filepath=str(base/folder/(name+'.glb')))
        catalog[name]=list(bpy.context.selected_objects)
        for ob in catalog[name]:
            ob.hide_render=True
            data=ob.data
            old=data.materials[0]
            if folder=='refs': mat=emission('ref',attr=data.color_attributes[0].name)
            else: mat=emission('paint',im=next(n.image for n in old.node_tree.nodes if n.type=='TEX_IMAGE'))
            data.materials[0]=mat
    def label(t,x,y,size,c='30595d',align='CENTER',weight=0,spacing=1):
        txt=bpy.data.curves.new('caption','FONT')
        txt.body=t
        txt.offset=weight
        txt.space_character=spacing
        txt.align_x=align
        txt.align_y='CENTER'
        txt.size=size
        txt.materials.append(emission('ink',color=c))
        ob=bpy.data.objects.new('text',txt)
        ob.location=(x,-y,1000)
        sc.collection.objects.link(ob)
    def place(name,cx,cy,width,height,az,el,scale=None,offset=(0,0,0),other=None):
        rot=Matrix.Rotation(radians(el-90),4,'X')@Matrix.Rotation(radians(-az),4,'Z')
        obs=catalog[name]+(catalog[other] if other else [])
        pts=np.array([list(rot@ob.matrix_world@v.co) for ob in obs for v in ob.data.vertices])
        sz=np.ptp(pts,axis=0)
        centre=Vector((pts.max(0)+pts.min(0))*.5)
        s=scale or min(width/sz[0],height/sz[1])
        for ob in obs:
            cp=ob.copy()
            sc.collection.objects.link(cp)
            cp.hide_render=False
            cp.matrix_world=Matrix.Translation((cx,-cy,0))@Matrix.Scale(float(s),4)@Matrix.Translation(Vector(offset)-centre)@rot@ob.matrix_world
    layout(place,label,sc)
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.filepath=str(base/out)
    bpy.ops.render.render(write_still=True)
def reference(place,label,sc):
    for i,n in enumerate(assets):
        for j,(a,e) in enumerate([(0,7),(48,26),(90,3),(205,18)]):
            if n in ('net','mesh'): a=[8,70,90,251][j]
            if n=='star': e=[28,75,8,46][j]
            place(n,210+j*386,130+248*i,358,189,a,e)
        label(n,160,26+248*i,28)
if 'refs' in args:
    inspect()
    render('refs',reference,1560,2232,'tmp/reference.png')
def study(names,out='tmp/study.png'):
    def layout(place,label,sc):
        for i,name in enumerate(names):
            for j,(az,el) in enumerate([(0,4),(44,23),(90,0),(176,14),(250,32)]):
                if name=='crab':az+=180
                if name=='star':el=[19,73,4,40,-30][j]
                if name in ['net','mesh']:az=[90,60,-80,20,255][j]
                if name=='parasol' and j==4:el=-21
                place(name,190+j*380,183+360*i,356,317,az,el)
    render('out',layout,1900,360*len(names),out,5)
def build():
    import paint,sculpt
    reset()
    paint.atlas()
    texture=Path('tmp/tide.jpg').read_bytes()
    print(len(texture),texture[:16])
    complete=[]
    for n in assets:
        print('building',n)
        s=getattr(sculpt,n)()
        obj,mat=('soft','wax') if n=='crab' else ('hard','all_shine' if n=='ball' else 'solid')
        parts=[(s,obj,obj,mat)] if n!='post' else [(s[0],obj,obj,mat),(s[1],'hard-light','hard.001','lit_shine')]
        sculpt.export(n,parts,texture)
        complete.append(n)
    if 'study' in args:study(complete if 'all' in args else complete[-3:])
if 'refs' not in args:build()
def court(place,label,sc):
    place('net',838,244,1580,451,90,3,other='mesh')
    place('net',845,694,1520,406,250,17)
    place('mesh',842,1020,1510,245,70,1)
    for i,a in enumerate([0,47,90,194,267]):
        place('post',176+330*i,1400,311,560,a,11)
    place('net',558,1910,967,480,79,0,scale=400,offset=(4.1,-.66,0),other='mesh')
    place('post',1350,1880,600,557,18,-8,scale=436,offset=(-.13,-1.52,0))
if 'court' in args:render('out',court,1680,2200,'tmp/court.png',7)
if 'refs' not in args:
    from check import report
    report(assets,limits,loadraw,'check' not in args)
def closeup(place,label,sc):
    for i,(az,el) in enumerate([(180,9),(152,22),(12,24),(230,0)]):
        place('crab',(i%2)*800+400,(i//2)*450+229,733,410,az,el)
    place('ball',263,1170,497,490,4,22)
    place('star',800,1150,482,411,238,49)
    place('parasol2',1334,1170,493,484,-27,26)
if 'detail' in args:render('out',closeup,1600,1450,'tmp/detail.png',10)
def plate(sc,w,h,art):
    # Physical backdrop in the print scene. Never exported with the models.
    img=bpy.data.images.new('Backdrop',w,h,alpha=False)
    rgba=np.empty((h,w,4),np.float32)
    rgba[:,:,:3]=np.clip(art[::-1]/255.,0,1)
    rgba[:,:,3]=1.
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    me=bpy.data.meshes.new('print')
    me.from_pydata([(0,-h,-1400),(w,-h,-1400),(w,0,-1400),(0,0,-1400)],[],[(0,1,2,3)])
    layer=me.uv_layers.new()
    for i,p in enumerate([(0,0),(1,0),(1,1),(0,1)]):layer.data[i].uv=p
    me.materials.append(emission('paper',im=img))
    ob=bpy.data.objects.new('print',me)
    sc.collection.objects.link(ob)
def sheet(place,label,sc):
    from paint import mix,col,sunset,dot
    W,H=1600,2220
    art=np.empty((H,W,3),np.float32)
    art[:]=col('fbf8ee')
    for a,b,c,d in [(0,519,'fffbf2','fbf6eb'),(519,1005,'eaf6f0','d5eee9'),(1005,1615,'fffaf1','f9f3e8'),(1615,H,'d2eae7','edf6ef')]:
        art[a:b]=mix(c,d,np.linspace(0,1,b-a)[:,None])
    def line(x,y,x2,y2,c='c9dcd4'):
        art[y:y2,x:x2]=col(c)
    def shade(cx,cy,rx,ry,a=.18,theta=0):
        y,x=np.ogrid[-2*ry:2*ry,-2*rx:2*rx]
        x0=max(0,cx-2*rx);y0=max(0,cy-2*ry);x1=min(cx+rx*2,W);y1=min(cy+ry*2,H)
        x=x[:,x0-cx+2*rx:x1-cx+2*rx]
        y=y[y0-cy+2*ry:y1-cy+2*ry]
        patch=art[y0:y1,x0:x1]
        patch[:]=mix(patch,'225c64',a*dot(x,y-x*theta,rx,ry))
    ink='164858'
    sea='287572'
    y,x=np.mgrid[:96,:96].astype(np.float32)
    art[18:114,45:141]=sunset(art[18:114,45:141],(x-48)/43,(53-y)/43,.015)
    label('LOW TIDE',162,66,56,ink,'LEFT',.72,1.07)
    label('BEACH VOLLEYBALL',1540,67,27,sea,'RIGHT',.15,1.21)
    line(59,120,1541,122)
    line(779,155,781,482,'e8dfd2')
    line(799,555,801,970,'c5e2db')
    line(1018,1044,1020,1576,'e8dfd2')
    line(59,1295,984,1297,'e8dfd2')
    def name(title,x,y):
        label(title,x,y,36,ink,'CENTER',.265,1.035)
    # The two ball views include both the white cap and the seam flowing through the equator.
    for x,az,el in [(228,0,9),(559,151,34)]:
        place('ball',x,298,280,280,az,el)
        shade(x,437,109,11,.22)
    name('ball',389,476)
    for x,az,el in [(985,173,8),(1361,29,19)]:
        place('crab',x,304,354,289,az,el)
        shade(x,383+10*(az==29),128,19,.17)
    name('crab',1175,476)
    for i in range(2):
        n='parasol2' if i else 'parasol'
        for j,(az,el) in enumerate([(-14,14),(211,32)]):
            x=219+361*j+800*i
            place(n,x,742,361,362,az,el)
            shade(x,862+26*j,115,24,.13,.0 if j==0 else .16)
            shade(x+(101 if j==0 else -129),846-9*j,23,5,.2)
        name(n,400+i*800,958)
    for i,(az,el) in enumerate([(-12,14),(205,26)]):
        x=274+471*i
        place('bench',x,1138,429,199,az,el)
        shade(x,1188,135,26,.11,[-.05,.16][i])
        for dx in [-128,128]:shade(x+dx,int(1183+dx*[-.056,.205][i]),35,7,.18)
    name('bench',509,1251)
    for i,(az,el) in enumerate([(62,62),(235,30)]):
        x=274+477*i
        place('star',x,1432,342,204,az,el)
        shade(x,1490-i*12,115,38,.085)
    name('star',509,1567)
    for i,(az,el) in enumerate([(17,7),(208,16)]):
        x=1170+269*i
        place('post',x,1290,215,478,az,el)
        shade(x+(-40 if not i else 38),1526,49,8,.22)
    name('post',1311,1567)
    for i,(az,el) in enumerate([(90,4),(249,13)]):
        x=411+778*i
        place('net',x,1778,717,265,az,el)
        place('mesh',x,2079,706,153,az,el*.64)
    name('net',800,1945)
    name('mesh',800,2173)
    line(59,1983,1541,1985,'c3ded8')
    plate(sc,W,H,art)
def distance(place,label,sc):
    from paint import mix
    # Compare against a 60 degree horizontal field at 960 px width.
    art=mix('9cdbde','eaf7eb',np.linspace(0,1,1060)[:,None])
    art=np.tile(art,(1,1300,1))
    for start,d in [(0,8),(450,15),(770,80)]:
        scale=960/(d*2*math.tan(pi/6))
        y=start+333 if d==8 else start+248
        art[y:450 if d==8 else (770 if d==15 else 1060)]=[252,220,161]
        label(str(d)+' m',70,start+44,25)
        place('net',650,y-1.31*scale,0,0,86,0,scale,other='mesh')
        x=650+5.68*scale
        if d!=8:place('post',x,y-1.86*scale,0,0,180,0,scale)
        place('crab',650,y-.168*scale,0,0,175,5,scale)
        place('star',650-1.07*scale,y-.035*scale,0,0,53,14,scale)
        if d!=8:
            place('parasol',650-8*scale,y-1.31*scale,0,0,26,2,scale)
            place('bench',650+8.5*scale,y-.29*scale,0,0,18,4,scale)
            place('ball',650-2.9*scale,y-1.016*scale,0,0,35,15,scale)
    plate(sc,1300,1060,art)
if 'distance' in args:render('out',distance,1300,1060,'tmp/distance.png',18)
if not args or 'sheet' in args:render('out',sheet,1600,2220,'out/sheet.png',20)
