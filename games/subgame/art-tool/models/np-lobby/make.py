"""From this directory run node blender.mjs make.py"""
import os,sys,subprocess,struct,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
from models import *
import models, joints
models.pierce=joints.pierce
import bpy
from mathutils import Matrix,Vector
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
Path('out').mkdir(exist_ok=True)
Path('tmp').mkdir(exist_ok=True)
def py(*argv):
    subprocess.run(['/opt/homebrew/bin/python3',*argv],check=True,cwd=ROOT)
if 'quick' not in args or not Path('tmp/Linden.jpg').exists():py('paint.py')
uvmap=json.load(open('tmp/uv.json'))
tex=Path('tmp/Linden.jpg').read_bytes()
bpy.ops.wm.read_factory_settings(use_empty=True)
img=bpy.data.images.load(str(ROOT/'tmp/Linden.jpg'))
mat=bpy.data.materials.new('Linden')
mat.use_nodes=True
nodes=mat.node_tree.nodes
texnode=nodes.new('ShaderNodeTexImage');texnode.image=img
nodes.active=texnode
mat.node_tree.links.new(texnode.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
def build_mesh(m):
    me=bpy.data.meshes.new(m.name)
    me.from_pydata(m.v-m.pivot,[],m.faces)
    me.materials.append(mat)
    lay=me.uv_layers.new(name='Paint')
    for p,coords,t in zip(me.polygons,m.uv,m.tex):
        x,y,w,h=uvmap[t]
        for i,(u,v) in zip(p.loop_indices,coords):
            assert -.0001<=u<=1.0001 and -.0001<=v<=1.0001,(m.name,t,u,v)
            lay.data[i].uv=((x+u*w)/1024,1-(y+v*h)/1024)
        p.use_smooth=True
    me.update()
    me.set_sharp_from_angle(angle=1.02)
    me.calc_loop_triangles()
    m.mesh=me
# Single embedded sRGB JPEG is written verbatim. Export Blender's corner normals and
# actual loop triangulation, folding splits that share normal & UV into a single index.
def glb(key,group):
    gl={'asset':{'version':'2.0','generator':'Blender 5.1 / Linden'},'scene':0,'scenes':[{'nodes':list(range(len(group)))}],
        'nodes':[],'meshes':[],'materials':[{'name':'Linden','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0.0},'extensions':{'KHR_materials_unlit':{}}}],
        'extensionsUsed':['KHR_materials_unlit'],'textures':[{'source':0}],'images':[{'name':'Linden','mimeType':'image/jpeg','bufferView':0}],
        'accessors':[],'bufferViews':[]}
    blob=bytearray()
    def push(data):
        gl['bufferViews'].append({'buffer':0,'byteOffset':len(blob),'byteLength':len(data)})
        blob.extend(data);blob.extend(b'\x00'*(-len(data)%4))
        return len(gl['bufferViews'])-1
    def acc(data,dim,idx=False):
        a=np.asarray(data,dtype='<u2' if idx else '<f4').reshape(-1,dim)
        gl['accessors'].append({'bufferView':push(a.tobytes()),'componentType':5123 if idx else 5126,'type':'SCALAR' if idx else 'VEC'+str(dim),'count':len(a),'min':a.min(0).tolist(),'max':a.max(0).tolist()})
        return len(gl['accessors'])-1
    def yup(p):return (float(p[0]),float(p[2]),float(-p[1]))
    push(tex)
    for k,m in enumerate(group):
        mesh=m.mesh
        ind=[];pts=[];ns=[];ts=[];lookup={}
        for tri in mesh.loop_triangles:
            for i in tri.loops:
                p=yup(mesh.vertices[mesh.loops[i].vertex_index].co);n=yup(mesh.corner_normals[i].vector)
                u,v=mesh.uv_layers[0].data[i].uv
                token=p+n+(u,v)
                if token not in lookup:
                    lookup[token]=len(pts);pts.append(p);ns.append(n);ts.append((u,1-v))
                ind.append(lookup[token])
        node={'name':m.name,'mesh':k}
        if np.any(m.pivot):node['translation']=yup(m.pivot)
        gl['nodes'].append(node)
        gl['meshes'].append({'name':m.name,'primitives':[{'attributes':{'POSITION':acc(pts,3),'NORMAL':acc(ns,3),'TEXCOORD_0':acc(ts,2)},'indices':acc(ind,1,True),'material':0}]})
    gl['buffers']=[{'byteLength':len(blob)}]
    hd=json.dumps(gl,separators=(',',':')).encode()
    hd+=b' '*(-len(hd)%4)
    data=struct.pack('<4sIIII',b'glTF',2,len(hd)+len(blob)+28,len(hd),0x4E4F534A)+hd+struct.pack('<I4s',len(blob),b'BIN\0')+blob
    Path('out/np-'+key+'.glb').write_bytes(data)
def render(path,views,w,h,pad=36,limit=0):
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.shading.light='FLAT'
    sc.display.shading.color_type='TEXTURE'
    sc.display.shading.show_object_outline=False
    sc.display.shading.show_cavity=False
    sc.display.shading.show_shadows=False
    sc.display.shading.show_specular_highlight=False
    sc.display.shading.show_backface_culling=True
    sc.display.render_aa='16'
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.render.resolution_x=w*len(views[0]);sc.render.resolution_y=h*len(views)
    sc.render.resolution_percentage=100
    cam=bpy.data.cameras.new('proof');cam.type='ORTHO'
    cam.ortho_scale=max(sc.render.resolution_x,sc.render.resolution_y)/100
    ob=bpy.data.objects.new('proof',cam)
    sc.collection.objects.link(ob)
    ob.location=(sc.render.resolution_x/200,sc.render.resolution_y/200,50)
    sc.camera=ob
    for j,row in enumerate(views):
        for i,(key,angle,elev) in enumerate(row):
            a=angle*pi/180;e=elev*pi/180
            rot=np.array([[cos(a),sin(a),0],[-sin(a)*sin(e),cos(a)*sin(e),cos(e)],[sin(a)*cos(e),-cos(a)*cos(e),sin(e)]])
            verts=np.concatenate([m.v for m in parts[key]])@rot.T
            box=np.ptp(verts,axis=0);mid=(verts.max(0)+verts.min(0))/2
            scale=min((w-pad)/box[0],(h-pad)/box[1])
            if limit:scale=min(limit,scale)
            off=(np.array([w*(i+.5),h*(len(views)-j-.5),0])-scale*mid)
            for m in parts[key]:
                obj=bpy.data.objects.new(m.name,m.mesh)
                sc.collection.objects.link(obj)
                r=Matrix((rot*scale/100).tolist()).to_4x4()
                r.translation=Vector((off+rot@m.pivot*scale)/100)
                obj.matrix_world=r
    sc.render.filepath=str(ROOT/path)
    bpy.ops.render.render(write_still=True)
    for ob in list(sc.objects):bpy.data.objects.remove(ob,do_unlink=True)
def run():
    chair();chair(True)
    if 'props' in globals():props()
    finish()
    for key,group in parts.items():
        for m in group:build_mesh(m)
        glb(key,group)
    for k in range(0,len(parts),4):
        views=[[(key,a,b) for a,b in [(0,0),(33,21),(90,0),(155,16)]] for key in list(parts)[k:k+4]]
        render('tmp/check'+str(k)+'.png',views,460,350)
    if 'finale' in globals():finale()
def finale():
    pairs=[
      [('desk',22,14,-148,26),('keys',11,6,-133,18)],
      [('chair',24,12,-143,15),('sofa',20,15,-149,17)],
      [('clock',16,6,-138,13),('fire',21,11,-128,19)],
      [('lamp',-21,8,146,30),('table',19,26,-123,9)],
      [('plant',44,12,-162,23),('trunk',23,20,-128,28)],
      [('phone',22,35,-137,22),('radio',21,12,-145,23)],
      [('bell',-12,13,154,31),('book',26,45,-158,20)]]
    views=[[v for key,a,b,c,d in row for v in [(key,a,b),(key,c,d)]] for row in pairs]
    render('tmp/folio.png',views,758,530,48)
    render('tmp/distance.png', [[(k,a,9) for k,_,_,_,_ in row for a in [-90,0,180]] for row in pairs],300,220,15,88)
    json.dump(pairs,open('tmp/rows.json','w'))
    py('sheet.py')
    md=['# Lobby and lounge','',
        'Each GLB embeds the same 1024 × 1024 sRGB JPEG. The unlit material uses one base-colour map. Repeated surfaces share UV regions with 11 pixels between distinct atlas tiles.','',
        '| Asset | Triangles | Limit | Connected shells |','|---|---:|---:|---:|']
    total=0
    for k in spec:
        group=parts[k]
        tris=sum(len(m.mesh.loop_triangles) for m in group)
        count=sum(m.shells for m in group)
        assert tris<=spec[k][3]
        total+=tris
        md.append(f'| np-{k} | {tris} | {spec[k][3]} | {count} |')
    md.extend(['',f'{total:,} triangles across all 14 models. Shell counts use shared positions before UV and normal splits. The clock hands pivot at the dial centre, the shade at the stem fitting and the receiver at the grip. The rack origin is centred on its back.','',
      'The velvet and masonry lose some sharpness at arm’s length. The palm tips and the turn of the telephone cord are the most angular parts. The rear of the rack and fireplace is intentionally plain.',''])
    Path('out/notes.md').write_text('\n'.join(md))
    py('verify.py')
run()
