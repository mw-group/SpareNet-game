"""Run with node blender.mjs make.py in this directory.
One build, all the poses and game files. The source scans are concept.png and dew-study.png.
"""
import sys,os,math,struct,json,pickle,shutil,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root);sys.path.insert(0,str(root))
import bpy
import numpy as np
from mathutils import Matrix
from form import pieces
from math import pi,radians,sin,cos
from pathlib import Path
out=Path('out');out.mkdir(exist_ok=True)
work=Path('tmp');work.mkdir(exist_ok=True)
py='/opt/homebrew/bin/python3' if Path('/opt/homebrew/bin/python3').exists() else shutil.which('python3')
def external(*args):
    subprocess.run([py,*args],check=True,cwd=root)
external('paint.py')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=1
def ink_material(label,path):
    mat=bpy.data.materials.new(label)
    if bpy.app.version < (5,0,0):mat.use_nodes=True
    nodes=mat.node_tree.nodes; links=mat.node_tree.links
    nodes.clear()
    im=nodes.new('ShaderNodeTexImage')
    im.image=bpy.data.images.load(str(root/path),check_existing=True)
    light=nodes.new('ShaderNodeEmission')
    links.new(im.outputs['Color'],light.inputs['Color'])
    output=light.outputs[0]
    if str(path).endswith('png'):
        empty=nodes.new('ShaderNodeBsdfTransparent')
        mix=nodes.new('ShaderNodeMixShader')
        test=nodes.new('ShaderNodeMath');test.operation='GREATER_THAN';test.inputs[1].default_value=.5
        links.new(im.outputs['Alpha'],test.inputs[0])
        links.new(test.outputs[0],mix.inputs[0]);links.new(empty.outputs[0],mix.inputs[1]);links.new(output,mix.inputs[2])
        output=mix.outputs[0]
    dest=nodes.new('ShaderNodeOutputMaterial')
    links.new(output,dest.inputs['Surface'])
    return mat
def build(label,p,faces,uv,mat,flat=False):
    me=bpy.data.meshes.new(label)
    me.from_pydata(p,[],faces,shade_flat=flat)
    me.update()
    assert not me.validate(verbose=True),label
    tex=me.uv_layers.new(name='Wash')
    tex.data.foreach_set('uv',np.asarray(uv,dtype=np.float32).ravel())
    me.materials.append(mat)
    me.calc_loop_triangles()
    return me
def ext(key):
    return '.png' if key=='sw-flask-cord' else '.jpg'
def props(key,skins):
    mat=ink_material({'sw-flask':'Dew','sw-flask-cord':'Tow','sw-flask-salt':'Halite'}[key],work/(key+ext(key)))
    group=[]
    for s in skins:
        v=(np.array(s.xyz)-s.origin)/1000
        uv=[(x/512,1-y/512) for q in s.uv for x,y in q]
        me=build(s.name,v.tolist(),s.faces,uv,mat,False)
        ob=bpy.data.objects.new(s.name,me)
        sc.collection.objects.link(ob)
        ob.location=np.array(s.origin)/1000
        group.append(ob)
    return group

# Serialize the actual Blender loop triangles. Keep origins, JPEG bytes,
# unlit base colour and part IDs stable even across exporter versions.
def save_glb(key,group):
    binary=bytearray()
    gl={'asset':{'version':'2.0','generator':'Blender '+bpy.app.version_string+' | Dew'},
        'scene':0,'scenes':[{'nodes':list(range(len(group)))}],
        'nodes':[],'meshes':[],'bufferViews':[],'accessors':[],'extensionsUsed':['KHR_materials_unlit'],
        'materials':[{'name':group[0].data.materials[0].name,'doubleSided':True,
         'extensions':{'KHR_materials_unlit':{}},'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':1}}],
        'textures':[{'source':0,'sampler':0}],'samplers':[{'minFilter':9987,'magFilter':9729}]}
    def view(chunk,target=0):
        while len(binary)%4:binary.append(0)
        d={'buffer':0,'byteOffset':len(binary),'byteLength':len(chunk)}
        if target:d['target']=target
        gl['bufferViews'].append(d);binary.extend(chunk)
        return len(gl['bufferViews'])-1
    def acc(a,typ,pos=False):
        ind=typ=='SCALAR'
        x=np.array(a,'<u2' if ind else '<f4')
        d={'bufferView':view(x.tobytes(),34963 if ind else 34962),'componentType':5123 if ind else 5126,'count':len(x),'type':typ}
        if pos:d.update(min=x.min(0).tolist(),max=x.max(0).tolist())
        gl['accessors'].append(d)
        return len(gl['accessors'])-1
    def axes(p):return (p[0],p[2],-p[1])
    for i,ob in enumerate(group):
        me=ob.data; uv=me.uv_layers.active.data; label=me.name.split('.')[0]
        v=[];n=[];t=[];indices=[];cache={}
        for tri in me.loop_triangles:
            assert tri.area>1e-12,(ob.name,tri.index)
            for l in tri.loops:
                slot=me.loops[l].vertex_index
                vert=me.vertices[slot]
                u,r=uv[l].uv
                k=(slot,u,r)
                if k not in cache:
                    cache[k]=len(v)
                    v.append(axes(vert.co));n.append(axes(vert.normal));t.append((u,1-r))
                indices.append(cache[k])
        prim={'attributes':{'POSITION':acc(v,'VEC3',True),'NORMAL':acc(n,'VEC3'),'TEXCOORD_0':acc(t,'VEC2')},
              'indices':acc(indices,'SCALAR'),'material':0}
        gl['meshes'].append({'name':label,'primitives':[prim]})
        node={'mesh':i,'name':label}
        if ob.location.length>1e-8:node['translation']=axes(ob.location)
        gl['nodes'].append(node)
    gl['images']=[{'name':key,'bufferView':view((work/(key+ext(key))).read_bytes()),'mimeType':'image/png' if ext(key)=='.png' else 'image/jpeg'}]
    if ext(key)=='.png':gl['materials'][0].update(alphaMode='MASK',alphaCutoff=.5)
    gl['buffers']=[{'byteLength':len(binary)}]
    txt=json.dumps(gl,separators=(',',':')).encode()
    txt+=b' '*(-len(txt)%4); binary+=b'\0'*(-len(binary)%4)
    (out/(key+'.glb')).write_bytes(struct.pack('<4sII',b'glTF',2,28+len(binary)+len(txt))+struct.pack('<I4s',len(txt),b'JSON')+txt+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
    print('export',key,sum(len(ob.data.loop_triangles) for ob in group),'triangles')
models=[]
for key,skins in pieces().items():
    group=props(key,skins)
    save_glb(key,group)
    models.append([(ob.data,np.array(ob.location)) for ob in group])
    for ob in group:bpy.data.objects.remove(ob,do_unlink=True)

# Orthographic unlit proof. The atlas contains complete objects plus six
# hand crops of the posed reference meshes. Camera space is measured in px.
sc.render.engine='CYCLES'
sc.cycles.device='CPU'; sc.cycles.samples=14;sc.cycles.use_denoising=False
sc.cycles.max_bounces=1;sc.cycles.transparent_max_bounces=8
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
sc.render.image_settings.color_depth='8'
sc.view_settings.view_transform='Standard'
sc.render.resolution_percentage=100
sc.render.filepath=str(root/'tmp'/'proof.png')
W,H=2880,4280
sc.render.resolution_x=W; sc.render.resolution_y=H
cam=bpy.data.cameras.new('Plate');cam.type='ORTHO';cam.ortho_scale=H*.001
cam.clip_end=100;cam.clip_start=.01
camob=bpy.data.objects.new('Plate',cam);sc.collection.objects.link(camob)
camob.location=(0,0,20);sc.camera=camob
def camera_basis(az,el,tilt=0):
    a,e,t=np.radians([az,el,tilt])
    return np.array([[cos(t),-sin(t),0],[sin(t),cos(t),0],[0,0,1]])@np.array([[cos(a),sin(a),0],[-sin(a)*sin(e),cos(a)*sin(e),cos(e)],[sin(a)*cos(e),-cos(a)*cos(e),sin(e)]])
def attach(mesh,rot,off):
    inst=bpy.data.objects.new('Proof',mesh)
    sc.collection.objects.link(inst)
    M=np.eye(4);M[:3,:3]=rot*.001;M[:3,3]=off*.001
    inst.matrix_world=Matrix(M.tolist())
def rotz(d):
    a=radians(d)
    return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
def center(x,y):return np.array([x-W/2,H/2-y,0])
def place(which,R,C,howmany=4,amount=0):
    for me,p in models[which]:
        transform=np.identity(3)
        if me.name.startswith('knot') and int(me.name[4:])>howmany:continue
        if me.name=='salt' and not which:
            if not amount:continue
            transform[2,2]=amount
        attach(me,R@transform,C+R@p)
# Twelve matched elevations, including partial growth.
flasks=[(0,3,0,0),(45,8,4,.34),(90,0,10,1),(135,11,4,0),(180,2,10,1),(225,5,0,0),
        (270,0,4,.3),(315,8,10,1),(-39,8,4,0),(12,4,10,0),(0,0,4,.5),(180,-12,0,0)]
for i,(a,e,k,h) in enumerate(flasks):
    R=camera_basis(a,e)*5380
    place(0,R,center(240+(i%6)*480,470+(i//6)*940)-R@[0,0,.045],k,h)
for i,(a,e,t) in enumerate([(10,69,22),(101,43,-10),(184,63,-16),(45,-57,25),(145,62,14),(304,42,-12)]):
    R=camera_basis(a,e,t)
    pts=np.array([v.co[:] for v in models[1][0][0].vertices])@R.T
    scale=min(423/np.ptp(pts[:,0]),338/np.ptp(pts[:,1]))
    place(1,R*scale,center(240+i*480,2070)-scale*(pts.max(0)+pts.min(0))*.5)
for i,(a,e) in enumerate([(31,35),(80,18),(137,40),(205,33),(256,-34),(338,66)]):
    R=camera_basis(a,e)
    pts=np.array([v.co[:] for v in models[2][0][0].vertices])@R.T
    scale=min(415/np.ptp(pts[:,0]),365/np.ptp(pts[:,1]))
    place(2,R*scale,center(240+i*480,2460)-scale*(pts.max(0)+pts.min(0))*.5)

F=np.array([[1,0,0],[0,0,-1],[0,1,0]])
def actor(who):
    mats=[ink_material(who,work/(who+'0.jpeg'))]
    if who=='guide':mats.append(ink_material(who+'Hair',work/'guide1.png'))
    with open(work/(who+'.pkl'),'rb') as f:o=pickle.load(f)
    return [(x@F.T,tri.astype(int),np.column_stack([uv[:,0],1-uv[:,1]]),mats[m]) for name,x,tri,uv,m in o]
def figure(o,R,C,w,h):
    for x,tri,uv,mat in o:
        q=x@R.T
        # Clip only the print frame. Interpolate UVs where a sleeve or the
        # arm crosses it so a long triangle cannot bleed into the next shot.
        lo=np.min(q[tri,:2],axis=1);hi=np.max(q[tri,:2],axis=1)
        limit=np.array([w/2,h/2])
        inside=((lo>=-limit)&(hi<=limit)).all(axis=1)
        keep=((lo<=limit)&(hi>=-limit)).all(axis=1)
        if not keep.any():continue
        full=tri[inside].tolist()
        arr=np.column_stack([q,uv])
        extra=[]
        for tri0 in tri[keep&~inside]:
            poly=list(arr[tri0])
            for k in range(4):
                if not poly:break
                axis=k//2;sgn=(-1 if k%2 else 1)
                clipped=[]
                for pt,prev in zip(poly,poly[-1:]+poly[:-1]):
                    u=sgn*pt[axis]-limit[axis];v=sgn*prev[axis]-limit[axis]
                    if u*v<0:clipped.append((pt*v-prev*u)/(v-u))
                    if u<=0:clipped.append(pt)
                poly=clipped
            if len(poly)<3:continue
            base=len(arr)+len(extra);extra+=poly
            for k in range(2,len(poly)):full.append([base,base+k-1,base+k])
        if not full:continue
        if extra:arr=np.vstack([arr,extra])
        me=build('Study',arr[:,:3].tolist(),full,arr[full,3:],mat)
        attach(me,np.eye(3),C)
for j,who in enumerate(['hero','guide']):
    cast=actor(who)
    pos=([[.207,1.343,.375],[.216,1.3628,.365],[.217,1.3743,.364]] if not j else
         [[-.179,1.292,.573],[-.172,1.2582,.585],[-.177,1.268,.571]])
    for i in range(3):
        # Grip and palm positions are measured in the reference files' Y-up coordinates.
        item=F@pos[i]
        R=camera_basis(*([(83,8),(88,49),(87,34)] if j==0 else [(-65,14),(-64,56),(-73,34)])[i])
        R*=([3140,4530,4910] if j==0 else [3000,4390,4810])[i]
        frame=center(450+i*960,3080+j*790)
        delta= -113 if i==0 else -20
        # Keep the whole item and pose in the same camera space. The crop
        # is higher for the long neck. Only the print crop changes.
        focus=item-R[1]*delta/np.dot(R[1],R[1])
        figure([(p-focus,t,u,m) for p,t,u,m in cast],R,frame,884,743)
        orient=rotz([[85,76,89],[-56,112,-90]][j][i])
        if i==1:
            # Measured tangent of the receiving palm / curled hand.
            ax,ay=np.radians([( -2,-12),(2.5,-3.5)][j])
            Rx=np.array([[1,0,0],[0,cos(ax),-sin(ax)],[0,sin(ax),cos(ax)]])
            Ry=np.array([[cos(ay),0,sin(ay)],[0,1,0],[-sin(ay),0,cos(ay)]])
            orient=Ry@Rx@orient
        place(i,R@orient,frame+R@(item-focus),4 if j==0 else 0,0)
    # Reuse the exact hand poses at full figure scale.
    if j==0:hero_cast=cast
    else:guide_cast=cast
bpy.ops.render.render(write_still=True)
for ob in list(sc.objects):
    if ob!=camob:bpy.data.objects.remove(ob,do_unlink=True)
W,H=1680,960
cam.ortho_scale=W*.001
sc.render.resolution_x=W;sc.render.resolution_y=H
for j,(cast,focus,prop,angle) in enumerate([(hero_cast,[.02,.91,.04],[.207,1.343,.375],-34),(guide_cast,[-.04,.94,.1],[-.179,1.292,.573],-24)]):
    R=camera_basis(angle,8)*466
    c=center(420+840*j,475)
    figure([(x-F@focus,t,u,m) for x,t,u,m in cast],R,c,900,1030)
    place(0,R@rotz(-27),c+R@(F@prop-F@focus),4 if j==0 else 0,0)
sc.render.filepath=str(root/'tmp'/'figures.png')
bpy.ops.render.render(write_still=True)
# Extra contact strip for hand placement and background checks
for ob in list(sc.objects):
    if ob!=camob:bpy.data.objects.remove(ob,do_unlink=True)
W,H=2400,1650
cam.ortho_scale=W*.001
sc.render.resolution_x=W;sc.render.resolution_y=H
for j,(itm,pt) in enumerate([(0,[.207,1.343,.375]),(1,[.216,1.3628,.365]),(2,[.217,1.3743,.364])]):
    for i,a in enumerate([-92,-59,-9,35,88,123]):
        R=camera_basis(a,[12,45,33][j])*[2760,3620,4140][j]
        c=center(200+i*400,275+j*550)
        mid=F@pt+np.array([0,0,.045 if j==0 else 0])
        figure([(x-mid,t,u,m) for x,t,u,m in hero_cast],R,c,392,542)
        place(itm,R@rotz(a+9),c+R@(F@pt-mid),4)
sc.render.filepath=str(root/'tmp'/'fit.png')
bpy.ops.render.render(write_still=True)
external('sheet.py')
external('inspect_glb.py')
