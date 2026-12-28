"""Rebuild with node blender.mjs make.py. Paths are relative to this script."""
import os,sys,json,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT);sys.path.insert(0,str(ROOT))
import bpy, numpy as np
import form,pigment,tests
from gltf import File
from pose import held,unit,rotate
from math import pi,sin,cos,radians
tmp=ROOT/'tmp';out=ROOT/'out'
tmp.mkdir(exist_ok=True);out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.view_settings.view_transform='Standard'
sc.view_settings.look='None'
sc.render.image_settings.file_format='JPEG'
sc.render.image_settings.quality=100
sc.render.image_settings.color_mode='RGB'
def link(data):
    ob=bpy.data.objects.new(data.name,data)
    sc.collection.objects.link(ob)
    return ob
def painted():
    pixels=pigment.paint()
    im=bpy.data.images.new('hidden',512,512,alpha=False,float_buffer=False)
    im.filepath_raw=str(tmp/'hidden.jpg')
    im.file_format='JPEG'
    rgba=np.ones((512,512,4),'f')
    rgba[:,:,:3]=pixels[::-1]/255.
    im.pixels.foreach_set(rgba.ravel())
    im.update()
    im.save(quality=100)
    bpy.data.images.remove(im)
    return bpy.data.images.load(str(tmp/'hidden.jpg'))
def surface(name,col=None,im=None):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    nd=mat.node_tree.nodes;nd.clear()
    outp=nd.new('ShaderNodeOutputMaterial')
    outp.location=(300,0)
    em=nd.new('ShaderNodeEmission')
    connect=mat.node_tree.links.new
    connect(em.outputs[0],outp.inputs[0])
    if im:
        tex=nd.new('ShaderNodeTexImage')
        tex.image=im;tex.location=(-360,0)
        connect(tex.outputs[0],em.inputs[0])
    else:
        em.inputs[0].default_value=(*np.float_power(np.maximum((np.array(col)/255+.055)/1.055,0),2.4)*np.array([v>0 for v in col]),1)
    return mat
def obj(name,p,f,tex,mat):
    me=bpy.data.meshes.new(name)
    me.from_pydata(p.tolist(),[],f.tolist())
    if tex is not None:
        uv=me.uv_layers.new(name='UVMap')
        uvs=tex.astype('f').reshape(-1,2).copy()
        uvs[:,1]=1-uvs[:,1]
        uv.data.foreach_set('uv',uvs.ravel())
    me.materials.append(mat)
    me.update()
    return link(me)
def export(ob):
    """Serialize Blender's active mesh directly, preserving the original
       high-quality JPEG and the single unlit base-colour slot."""
    me=ob.data
    me.polygons.foreach_set("use_smooth",np.ones(len(me.polygons),dtype=bool))
    me.set_sharp_from_angle(angle=radians(67))
    me.update()
    me.calc_loop_triangles()
    assert len(me.loop_triangles)==len(me.polygons)
    assert not me.validate(verbose=True)
    uv=me.uv_layers[0].data
    split={};idx=[]
    for loop in me.loops:
        x,y,z=me.vertices[loop.vertex_index].co
        a,b,c=me.corner_normals[loop.index].vector
        u,v=uv[loop.index].uv
        key=(x,z,-y,a,c,-b,u,1-v)
        idx.append(split.setdefault(key,len(split)))
    stream=np.array(list(split),'<f4')
    data=bytearray();views=[];acc=[]
    def add(raw,target=None):
        view={'buffer':0,'byteOffset':len(data),'byteLength':len(raw)}
        if target:view['target']=target
        views.append(view)
        data.extend(raw)
        data.extend(b'\x00'*(-len(data)%4))
        return len(views)-1
    for arr,kind in [(stream[:,:3],'VEC3'),(stream[:,3:6],'VEC3'),(stream[:,6:],'VEC2'),(np.array(idx,'<u2'),'SCALAR')]:
        index=kind=='SCALAR'
        attr=dict(bufferView=add(arr.tobytes(),34963 if index else 34962),type=kind,componentType=5123 if index else 5126,count=len(arr))
        if not acc:attr.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
        acc.append(attr)
    jpeg=Path(bpy.path.abspath(me.materials[0].node_tree.nodes.get('Image Texture').image.filepath)).read_bytes()
    assert jpeg[:2]==b'\xff\xd8'
    pic=add(jpeg)
    d=dict(asset=dict(version='2.0',generator='Blender '+bpy.app.version_string+' / Washi'),extensionsUsed=['KHR_materials_unlit'],
      scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name=ob.name)],meshes=[dict(name=me.name,primitives=[dict(attributes={'POSITION':0,'NORMAL':1,'TEXCOORD_0':2},indices=3,material=0)])],
      materials=[dict(name=me.materials[0].name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),extensions={'KHR_materials_unlit':{}})],
      images=[dict(name='hidden',bufferView=pic,mimeType='image/jpeg')],textures=[dict(source=0)],
      buffers=[dict(byteLength=len(data))],bufferViews=views,accessors=acc)
    meta=json.dumps(d,separators=(',',':')).encode()
    meta+=b' '*(-len(meta)%4)
    (out/'sw-hidden.glb').write_bytes(struct.pack('<4s4I',b'glTF',2,len(data)+len(meta)+28,len(meta),0x4e4f534a)+meta+struct.pack('<II',len(data),0x004e4942)+data)
    print('Exported',len(idx)//3,'triangles |',len(stream),'split vertices |',len(jpeg),'byte JPEG',flush=True)

model=form.build()
tests.validate(model)
# form uses (profile, height, relief) -> Blender (relief, profile, height)
ob=obj('great',model.pts[:,[2,0,1]]*.001,model.tris,model.uv/512,surface('Washi_hidden',im=painted()))
export(ob)
tests.verify_export()
bpy.data.objects.remove(ob,do_unlink=True)
# Everything on the sheet, including the copy under test, is now read from a GLB.
files=[File(p) for p in ['out/sw-hidden.glb','refs/sw-greatrule.glb','refs/sw-minutehand.glb','refs/sw-hero.glb']]
mats=[]
for name,glb in zip(['Tongue','Rule','Hand','Hero'],files):
    dest=tmp/(name+'.jpg');dest.write_bytes(glb.texture())
    mats.append(surface(name,im=bpy.data.images.load(str(dest))))
swords=[list(g.meshes()) for g in files[:3]]
hero=files[3]
poses=[]
for v in range(6):
    hp,sword=held(hero,v)
    poses.append((list(hero.meshes(hp)),sword))
    if v in (0,5):
        tests.check_pose(model,*poses[-1])
sc.render.engine='CYCLES'
sc.cycles.device='CPU'
sc.cycles.use_denoising=False
sc.cycles.max_bounces=0
sc.cycles.use_adaptive_sampling=False
sc.cycles.use_light_tree=False
sc.render.film_transparent=False
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.resolution_percentage=100
sc.render.dither_intensity=0
sc.render.pixel_aspect_x=1;sc.render.pixel_aspect_y=1
sc.cycles.pixel_filter_type='BOX'
camera=link(bpy.data.cameras.new('Proof'))
camera.data.type='ORTHO';camera.location=(0,0,12);camera.data.clip_end=40
sc.camera=camera
paper=(229,225,216);coal=(14,13,14);dark=(37,35,34);mid=(132,130,125);ivory=(237,234,224)
mcache={}
def shade(c):
    if c not in mcache:mcache[c]=surface('flat',c)
    return mcache[c]
def begin(w,h):
    global W,H
    for o in list(sc.objects):
        if o!=camera:bpy.data.objects.remove(o,do_unlink=True)
    W,H=w,h
    sc.render.resolution_x=w;sc.render.resolution_y=h
    camera.data.ortho_scale=max(w,h)/500.
def render(path,samples=5):
    print('Rendering',path,flush=True)
    sc.cycles.samples=samples
    sc.render.filepath=str(ROOT/path)
    bpy.ops.render.render(write_still=True)
def rect(x,y,x1,y1,color,depth=-5):
    P=np.array([[x,y],[x,y1],[x1,y1],[x1,y]])
    pos=(P-[W/2,H/2])*[1/500,-1/500]
    obj('Ground',np.c_[pos,np.full(4,depth)],np.array([[0,1,2,3]]),None,shade(color))
def text(s,x,y,sz,c,align='LEFT',track=1.12):
    f=bpy.data.curves.new('Legend','FONT')
    f.body=s; f.size=sz/500
    f.align_x=align;f.align_y='CENTER'
    f.space_character=track
    f.materials.append(shade(c))
    o=link(f);o.location=((x-W*.5)/500,(H*.5-y)/500,3.5)
def angle(az,el=0,roll=0):
    # azimuth 0 looks straight at the edge and 90 at the left face
    a,b=radians(az),radians(el)
    front=np.array([sin(a)*cos(b),sin(b),cos(a)*cos(b)])
    right=unit(np.cross([0,1,0],front))
    up=np.cross(front,right)
    return rotate([0,0,1],radians(roll))@np.stack([right,up,front])
def place(items,basis,x,y,scale,pivot=None,baseline=False):
    allp=np.vstack([p for group,mat in items for p,f,t in group])@basis.T
    low,high=allp.min(0),allp.max(0)
    center=(low+high)/2 if pivot is None else basis@pivot
    if baseline:center[1]=low[1]
    shift=np.array([x-W*.5,H*.5-y,0])-center*scale
    for group,mat in items:
        for p,faces,t in group:
            coords=((p@basis.T)*scale+shift)/500
            obj('Model',coords,faces,t[faces],mat)
    return np.array([x+(low[0]-center[0])*scale,y-(high[1]-center[1])*scale,x+(high[0]-center[0])*scale,y-(low[1]-center[1])*scale])
def weapon(which,x,y,scale,az=90,roll=0,el=0,pivot=None,solid=False):
    return place([(swords[which],shade((0,0,0)) if solid else mats[which])],angle(az,el,roll),x,y,scale,pivot)
def show(v,x,y,scale,az=-55,el=4,baseline=False,which=0):
    body,hand=poses[v]
    sw=[(p@hand[:3,:3].T+hand[:3,3],f,t) for p,f,t in swords[which]]
    return place([(body,mats[3]),(sw,mats[which])],angle(az,el),x,y,scale,baseline=baseline)
def proof():
    begin(1840,1760)
    for i,a in enumerate([0,45,90,135,180,225,270,315]):
        x=i*230
        c=[(0,0,0),mid,paper][i%3]
        rect(x,0,x+230,1140,c)
        weapon(0,x+115,554,518,a)
        text(str(a),x+115,1105,24,ivory if i%3==0 else dark,'CENTER')
    rect(0,1140,1840,H,(170,166,157))
    for x,y,az,pivot,scale in [(300,1295,90,.129,2250),(920,1295,248,.104,2230),(1530,1295,105,-.35,2230),(310,1602,225,-.35,2370),(925,1602,140,.15,2300),(1528,1602,270,1.432,2400)]:
        # Limit the full-length model to the detail window in an orthographic pass.
        cropped(0,x,y,scale,az,-90,pivot,585,254)
    render('tmp/turn.png',5)
    begin(1900,1710);rect(0,0,W,H,(174,170,161))
    for n in range(12):
        v=n%6
        a=[-65,-63,-44,-76,-59,-49,64,57,38,55,45,41][n]
        x=(n%3)*633+316;y=285+570*(n//3)
        show(v,x,y,196 if v!=2 else 185,a,5)
        text(str(v)+'   /   '+str(a),x-290,y-248,20,dark)
    render('tmp/stance.png',6)
    begin(1650,980)
    for i,(a,az) in enumerate([(0,-69),(0,56),(5,-65),(5,54)]):
        body,hand=poses[a]
        sw=[(p@hand[:3,:3].T+hand[:3,3],f,t) for p,f,t in swords[0]]
        x,y=i%2*825+412,i//2*490+245
        # Diagnostic close-up around the grip
        rect(x-412,y-245,x+413,y+245,paper)
        midpt=hand[:3,3]-.12*hand[:3,1]
        for group,mat in [(body,mats[3]),(sw,mats[0])]:
            for p,f,t in group:
                a=(p-midpt)@angle(az,13).T*880
                mask=(abs(a[f][:,:,:2])<[396,239]).all(axis=(1,2))
                if np.any(mask):
                    obj('check', (a+[x-W*.5,H*.5-y,0])/500,f[mask],t[f[mask]],mat)
    render('tmp/hold.png',6)
def cropped(which,x,y,scale,az,roll,along,w,h):
    # mask only the corners beyond the panel. Shift rows in depth.
    R=angle(az,0,roll)
    pt=np.array([0,along,-form.bend(along*1000)/1000 if along>.09 else 0])
    for P,F,T in swords[which]:
        p=(P-pt)@R.T*scale
        polys=[];verts=[];uv=[]
        for face in F:
            sub=np.c_[p[face],T[face]]
            for axis,limit in [(0,w/2),(1,h/2)]:
                for direction in [1,-1]:
                    if len(sub)==0:break
                    ls=[]
                    for j,b in enumerate(sub):
                        a=sub[j-1]
                        da=a[axis]*direction-limit;db=b[axis]*direction-limit
                        if (da>0)!=(db>0):ls.append(a+(b-a)*da/(da-db))
                        if db<=0:ls.append(b)
                    sub=np.array(ls)
            for i in range(2,len(sub)):
                tri=sub[[0,i-1,i]]
                polys.append([len(verts)+j for j in range(3)])
                verts.extend(tri[:,:3]);uv.append(tri[:,3:])
        obj('Close', (np.array(verts)+[x-W*.5,H*.5-y,0])/500,np.array(polys),np.array(uv),mats[which])
def sheet():
    begin(1600,1890)
    rect(0,0,W,77,dark)
    text('TONGUE OF THE FIRST SCALE',43,39,38,ivory,track=1.18)
    text('sw-hidden     /     1.88 m',1556,39,24,paper,'RIGHT')
    for y,az,roll,c,fg,s in [(77,90,-86,paper,dark,'OBVERSE'),(305,270,-94,(0,0,0),ivory,'REVERSE')]:
        rect(0,y,W,y+228,c)
        weapon(0,800,y+115,740,az,roll)
        text(s,45,y+27,17,fg,track=1.29)
    rect(0,533,W,1190,(145,141,135))
    s=264
    print('Hero bounds',show(0,357,1125,s,-70,4,True))
    text('sw-hero     /     TWO-HANDED GRIP',355,1154,20,dark,'CENTER')
    for i,(x,label) in enumerate([(833,'sw-hidden'),(1110,'sw-greatrule'),(1406,'sw-minutehand')]):
        for k,a in [(-1,90),(1,270)]:weapon(i,x+k*54,830,s,a)
        text(label,x,1154,22,dark,'CENTER')
    for i,c in enumerate([(0,0,0),mid,paper]):
        x=i*400
        rect(x,1190,x+400,1550,c)
        show(5,x+200,1370,139,-61,4)
    rect(1200,1190,W,1550,(193,189,181))
    for i in range(3):weapon(i,1285+i*113,1370,145,90,solid=True)
    rect(0,1550,1600,1890,(198,194,184))
    cropped(0,800,1720,1930,77,-87,-.100,1600,340)
    text('DETAIL     /     THE PIVOT',45,1588,19,dark)
    render('out/sheet.png',22)
proof()
sheet()
import notes
notes.write(model)
