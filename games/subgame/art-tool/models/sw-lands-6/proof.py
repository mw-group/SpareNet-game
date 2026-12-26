"""One emission render of reloaded GLB triangles, with the scale and terrain plates."""
import bpy
from math import *
from mathutils import Vector
from collections import defaultdict
from models import triangulate
width=1600
def rgb(s):
    def f(x):
        x=x/255
        return x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
    return tuple(f(int(s[i:i+2],16)) for i in [0,2,4])+(1,)
def material(name,file=None):
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    tree=mat.node_tree
    nodes=tree.nodes;nodes.clear()
    out=nodes.new('ShaderNodeOutputMaterial');flat=nodes.new('ShaderNodeEmission')
    if file:
        pix=nodes.new('ShaderNodeTexImage');pix.image=bpy.data.images.load(str(file))
        tree.links.new(pix.outputs[0],flat.inputs[0])
    else:flat.inputs[0].default_value=rgb(name)
    tree.links.new(flat.outputs[0],out.inputs[0])
    return mat
def build_mesh(name,batch,mat):
    verts=[];faces=[];U=[]
    for ps,uv in batch:
        faces.append(tuple(range(len(verts),len(verts)+len(ps))))
        verts+=ps;U+=uv
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    if U:
        layer=mesh.uv_layers.new()
        for li,t in enumerate(U):layer.data[li].uv=t
    mesh.materials.append(mat);mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
def make(assets,verified,root):
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.device='CPU';s.cycles.samples=12;s.cycles.max_bounces=0
    s.cycles.filter_width=1.18
    s.render.dither_intensity=0
    s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=False
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.resolution_percentage=100
    h=[395,338,426,344,412,345,325,243,243,322,254,296,298,260]
    H=sum(h)+872
    s.render.resolution_x=width;s.render.resolution_y=H
    cam=bpy.data.cameras.new('Sheet');cam.type='ORTHO';cam.ortho_scale=H;cam.clip_end=6000
    camera=bpy.data.objects.new('Sheet',cam);s.collection.objects.link(camera);camera.location=(800,-H/2,2500);s.camera=camera
    layers=defaultdict(list)
    mats={k:material(k,root/f) for k,f in [('models','tmp/proof.jpg'),('plain','refs/plain.jpg'),('boards','refs/shaft.jpg')]}
    def solid(k):
        if k not in mats:mats[k]=material(k)
        return mats[k]
    def rect(x,y,w,h,c,z=-876):
        layers[c].append(([(x,-y,z),(x+w,-y,z),(x+w,-y-h,z),(x,-y-h,z)],[]))
    def oval(x,y,w,h,c,z):
        layers[c].append(([(x+w*cos(i*tau/32),-y+h*sin(i*tau/32),z) for i in range(32)],[]))
    def text(label,x,y,size,col,align='LEFT',tracking=1.05):
        curve=bpy.data.curves.new('caption','FONT');curve.body=label;curve.size=size;curve.align_x=align
        curve.space_character=tracking
        obj=bpy.data.objects.new(label,curve);obj.location=(x,-y,780)
        curve.materials.append(solid(col));s.collection.objects.link(obj)
    charcoal='282624';cream='eae5da';muted='80796d'
    rect(-1,-1,1603,H+2,cream,-1000)
    rect(-1,-2,1603,83,charcoal)
    text('TRACES',33,54,46,cream,tracking=1.35)
    text('OBJECT STUDIES     /     01  —  14',1560,48,21,'d9d3c8','RIGHT',1.16)
    for i,(x,label) in enumerate([(31,'FRONT'),(440,'THREE QUARTER'),(821,'REVERSE'),(1204,'4 m     /     1.80 m FIGURE')]):
        text(label,x,117,17,'61594e',tracking=1.2)
    # Human silhouette drawn to 7.7 heads. Each point is in metres.
    half=[(-.01,1.8),(-.066,1.785),(-.094,1.738),(-.102,1.657),(-.076,1.603),(-.048,1.574),
        (-.058,1.539),(-.192,1.485),(-.225,1.449),(-.248,1.332),(-.253,1.179),(-.276,1.059),
        (-.27,.975),(-.293,.922),(-.283,.86),(-.251,.834),(-.226,.882),(-.235,.966),(-.198,1.075),
        (-.192,1.17),(-.154,1.298),(-.142,1.15),(-.168,.99),(-.175,.884),(-.154,.634),(-.15,.49),
        (-.175,.349),(-.146,.119),(-.153,.071),(-.203,.036),(-.201,0),(-.09,0),(-.083,.108),
        (-.083,.31),(-.058,.51),(-.039,.705),(-.004,.856)]
    human=half+[(.025-x+.03*(1-z) if z<1 else -x,z) for x,z in reversed(half)]
    humanfaces=list(triangulate(human,[]))
    def board(x,y,w,h,scale):
        step=scale*.255
        for j in range(ceil(h/step)):
            dy=y+j*step
            q=min(step,h-j*step)
            span=min(.752,w/(scale*1.7))
            a=.012+((.195*j)%.325)*(1-span/.76);b=a+span
            if j%2:a,b=b,a
            c=.128;d=.128-.122*q/step
            layers['boards'].append(([(x,-dy,-720),(x+w,-dy,-720),(x+w,-dy-q,-720),(x,-dy-q,-720)],[(a,c),(b,c),(b,d),(a,d)]))
    def earth(x,y,w,h,scale):
        W=w/(scale*2.2);D=h/(scale*2.2)
        layers['plain'].append(([(x,-y,-720),(x+w,-y,-720),(x+w,-y-h,-720),(x,-y-h,-720)],[(0,D),(W,D),(W,0),(0,0)]))
    def tile(name,cx,cy,w,h,azim,elev,field=False,range_check=False):
        faces=verified[name]
        tall=any(k in name for k in ('leaf','lowdoor','wardrobe'))
        ispath='path' in name
        az=radians(azim);el=radians(elev)
        def flat(p):
            x,y,z=p
            q=x*cos(az)+y*sin(az)
            r=-x*sin(az)+y*cos(az)
            return q,z*cos(el)+r*sin(el),z*sin(el)-r*cos(el)
        pts=[flat(p) for face in faces for p,t in face]
        left,bot,back=map(min,zip(*pts));right,top,front=map(max,zip(*pts))
        W,D=right-left,top-bot
        scale=min((w-18)/W,(h-16)/D)
        ox,oy=cx-(left+right)*scale/2,cy+(top+bot)*scale/2
        def project(p):
            x,y,z=flat(p)
            return ox+x*scale,-oy+y*scale,z*scale
        if field:
            # Eye at 1.8 m looking down a little; horizontal subject distance is four metres.
            f=min((w-16)/3.67,(h-10)/2.63)*4.1
            if ispath:f=min(f,(w-12)*4/5.3)
            scale=f/4
            humanx=2.46 if ispath else 1.4
            shift=.45 if not ispath else .28
            if not tall and not ispath:shift=.47;humanx=1.023
            a=atan2(.93,4)
            if 'feet' in name or 'keepsakes' in name:shift=.56
            def project(p):
                x,y,z=p
                d=(y+4)*cos(a)+(1.8-z)*sin(a)
                return cx+(x-shift)*f/d,-cy+((z-1.8)*cos(a)+(y+4)*sin(a))*f/d,(4-d)*scale
            for face in humanfaces:
                layers[charcoal].append(([project((x+humanx,0,z)) for x,z in face],[]))
            sx,sy,_=project((humanx,0,0))
            oval(sx,-sy,scale*.32,scale*.031,'171615' if 'feet' in name or 'keepsakes' in name else 'bcb5a7',-535)
        if range_check:
            f=540/tan(radians(24))
            scale=f/45
            def project(p):
                x,y,z=flat(p)
                return cx+x*f/(45-z),-cy+(y-1.8)*f/(45-z),z*scale
        if 'feet' in name or 'keepsakes' in name:
            if field:
                board(cx-w/2,cy+h*.18,w,h*.32,max(scale,w/2.1))
            else:
                board(cx-w/2,cy-h/2,w,h,max(scale,w/2.1))
        elif ispath or any(k in name for k in ('powder','doormat')):
            earth(cx-w/2,cy-h/2,w,h,max(scale,50))
        for face in faces:
            layers['models'].append(([project(p) for p,t in face],[t for p,t in face]))
        if not range_check and (tall or field and any(k in name for k in ('bricks','slivers'))):
            sx,sy,_=project((0,0,0))
            W=max(abs(p[0]) for face in faces for p,t in face)
            if not azim%180 or field:
                oval(sx,-sy-.8,min(scale*W*1.08,w*.47),max(2.3,min(10,scale*W*.076)),'cfc8b9',-536)
                oval(sx,-sy-.2,min(scale*W,w*.44),max(1.4,min(6,scale*W*.05)),'b9b1a3',-533)
    y=135
    for k,asset in enumerate(assets):
        name=asset.name
        rect(31,y,1538,1,'b4aea0')
        text('%02d'%(k+1),33,y+31,18,muted)
        text(name,83,y+32,26,charcoal)
        text(str(len(verified[name]))+' TRI',1567,y+29,16,muted,'RIGHT',1.14)
        ymid=y+(h[k]+30)/2
        elev=[3,3,2,2,3,3,56,65,65,71,30,27,54,32][k]
        for j,(cx,w) in enumerate([(220,380),(615,370),(994,350),(1385,360)]):
            angle=[0,45,180,0][j]
            if 'wardrobe' in name:angle=[0,45,158,0][j]
            tile(name,cx,ymid,w,h[k]-62,angle,elev if j!=1 else max(10,elev*.75),j==3)
        y+=h[k]
    text('GROUND STUDIES',31,y+35,21,charcoal,tracking=1.23)
    text('5  ×  4 m      /      ALTERNATING 180°',1567,y+35,17,muted,'RIGHT')
    earth(31,y+56,1538,141,75)
    for i in range(5):
        sgn=-1 if i%2 else 1
        for face in verified['sw-path-b' if i%2 else 'sw-path']:
            layers['models'].append(([(800+(x*sgn+4*(i-2))*75,-y-126+v*sgn*75,z*75) for (x,v,z),t in face],[t for p,t in face]))
    text('sw-feet     /     6 PAIRS',32,y+238,18,charcoal)
    text('SIDE VIEWS',831,y+238,17,muted)
    board(31,y+255,733,169,184)
    for i in range(6):
        for face in verified['sw-feet']:
            layers['models'].append(([(153+i%3*242+x*191,-y-300-(i//3)*81+v*191,z*191) for (x,v,z),t in face],[t for p,t in face]))
    for i,n in enumerate(['sw-lowdoor','sw-leaf-names','sw-wardrobe-open','sw-wardrobe-open']):
        tile(n,907+174*i,y+337,166,183,[90,-90,90,-90][i],2)
    y+=465
    rect(31,y,1538,1,'b4aea0')
    text('45 m     /     DETAIL SWITCH',31,y+42,20,charcoal,tracking=1.12)
    text('1080 px HIGH     /     48° VERTICAL FIELD OF VIEW',1567,y+42,17,muted,'RIGHT')
    for i,name in enumerate(['sw-lowdoor','sw-leaf-names','sw-wardrobe-open']):
        x=291+i*508
        text(name,x,y+96,21,charcoal,'CENTER')
        for j,angle in enumerate([0,45]):
            for k,end in enumerate(['','-far']):
                cx=x+(j-.5)*224+(k-.5)*98
                tile(name+end,cx,y+151,94,108,angle,0,range_check=True)
                text('FAR' if k else 'NEAR',cx,y+230,14,muted,'CENTER')
    for k,batch in layers.items():build_mesh(k,batch,solid(k))
    s.render.filepath=str(root/'out/sheet.png')
    bpy.ops.render.render(write_still=True)
