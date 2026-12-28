"""Build with node blender.mjs make.py. No additional packages are needed.
Other passes include refs (render old assets), forms (check cages),
views (turnarounds and distance), check (report), and sheet (layout).
"""
import os,sys,bpy,numpy as np, math,json,struct
from mathutils import Vector, Matrix
from pathlib import Path
from math import pi,cos,sin,sqrt
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
order='leek-raw leek-cut tomato-raw tomato-cut potato-raw potato-cut potato-boiled potato-fried noodle-raw noodle-boiled rice-raw rice-boiled'.split()
limits=dict(zip(order,[550,580,550,480,400,480,400,510,400,910,400,550]))
def readglb(path):
    b=Path(path).read_bytes()
    n=struct.unpack_from('<I',b,12)[0]
    g=json.loads(b[20:20+n]); buf=b[28+n:]
    def acc(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
        t={5123:'<u2',5125:'<u4',5126:'<f4',5121:'u1'}[a['componentType']]
        ar=np.frombuffer(buf,t,count=a['count']*dict(VEC3=3,VEC2=2,SCALAR=1)[a['type']],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
        return ar/np.iinfo(ar.dtype).max if a.get('normalized') else ar
    p=g['meshes'][0]['primitives'][0]
    attr={k:acc(v) for k,v in p['attributes'].items()}
    pos=attr['POSITION'][:,[0,2,1]]*[1,-1,1]
    return g,pos,acc(p['indices']).reshape(-1,3),attr,buf
refs={n:readglb('refs/'+n+'.glb') for n in order}
def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global sc
    sc=bpy.context.scene
def flatmat(name,img=None,rgb=None):
    m=bpy.data.materials.new(name);m.use_nodes=True
    t=m.node_tree;t.nodes.clear()
    e=t.nodes.new('ShaderNodeEmission')
    t.links.new(e.outputs[0],t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    if img:
        c=t.nodes.new('ShaderNodeTexImage');c.image=img
    elif rgb:
        e.inputs[0].default_value=(*rgb,1);return m
    else:
        c=t.nodes.new('ShaderNodeVertexColor');c.layer_name='paint'
    t.links.new(c.outputs[0],e.inputs[0]);return m
def newobj(name,pos,f,m):
    me=bpy.data.meshes.new(name);me.from_pydata(pos.tolist(),[],f.tolist());me.update()
    ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob);me.materials.append(m)
    return ob
def view(a,b):
    return Matrix.Rotation(math.radians(b)-pi/2,4,'X') @ Matrix.Rotation(math.radians(-a),4,'Z')
def render(path,w,h,scale,samples=4,trans=False):
    cam=bpy.data.cameras.new('Preview');cam.type='ORTHO';cam.ortho_scale=scale
    sc.camera=ob=bpy.data.objects.new('Lens',cam);sc.collection.objects.link(ob);ob.location=(0,0,15)
    sc.world=bpy.data.worlds.new('Ice');sc.world.color=(.53,.68,.7)
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=samples
    sc.cycles.max_bounces=0;sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=False
    sc.render.resolution_percentage=100;sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.view_settings.view_transform='Standard';sc.render.film_transparent=trans
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.render.filepath=str(root/path)
    bpy.ops.render.render(write_still=True)
def preview(data,views,path,cols=4,cw=330,ch=208,sz=1,samples=4,img=None):
    clean()
    mat=flatmat("unlit",bpy.data.images.load(str(root/img)) if img else None)
    rows=(len(data)+cols-1)//cols
    for i,(key,(_,p,f,attr,_)) in enumerate(data.items()):
        ob=newobj(key,p,f,mat);me=ob.data
        if not img:
            col=me.color_attributes.new(name="paint",type='FLOAT_COLOR',domain='POINT')
            col.data.foreach_set('color',np.c_[attr['COLOR_0'],np.ones(len(p))].astype('f').ravel())
        else:
            uv=me.uv_layers.new();uv.data.foreach_set('uv',(attr['TEXCOORD_0'][f.ravel()]*[1,-1]+[0,1]).astype('f').ravel())
        for j,(az,el) in enumerate(views):
            if j:
                ob=ob.copy();sc.collection.objects.link(ob)
            r=view(az,el)
            pp=p@np.array(r)[:3,:3].T
            mid=(pp.min(0)+pp.max(0))/2
            ob.matrix_world=Matrix.Translation(((i%cols+.5-cols/2)*cw,(len(views)*rows/2-.5-i//cols*len(views)-j)*ch,0)) @ Matrix.Scale(sz,4) @ Matrix.Translation(-Vector(mid)) @ r
    w=cw*cols;h=rows*len(views)*ch
    # scale layout pixels to fit camera clipping
    for o in sc.objects:o.matrix_world=Matrix.Scale(.005,4)@o.matrix_world
    render(path,w,h,max(w,h)*.005,samples)
if 'refs' in args:
    preview(refs,[(10,43),(170,18)],'old.png',sz=427)
elif "sheet" in args:
    from layout import sheet
    sheet(sys.modules[__name__],{k:readglb("out/"+k+".glb") for k in order})
elif "verify" in args:
    from verify import verify
    verify(sys.modules[__name__],{k:readglb("out/"+k+".glb") for k in order})
elif "check" in args:
    from audit import check
    check(sys.modules[__name__],{k:readglb("out/"+k+".glb") for k in order})
elif "views" in args:
    from views import inspect
    inspect(sys.modules[__name__])
else:
    from kitchen import build
    build(sys.modules[__name__])
