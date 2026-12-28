"""Run with node blender.mjs make.py. Append -- views to make additional
review renders in tmp and round-trip each GLB through the Blender importer.
Use -- refs to render only the source meshes and their vertex tints.
"""
import sys,os
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
import bpy, numpy as np, json,struct
from math import radians, sin, cos, pi
names='bush bush2 tea fern cactus dry boulder boulder2 rock crag pillar pillar2'.split()
limits=dict(zip(names,[120,200,80,120,170,110,150,150,150,180,280,280]))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def glb(path):
    with open(path,'rb') as f:
        f.seek(12); n,tag=struct.unpack('<I4s',f.read(8))
        d=json.loads(f.read(n));f.read(8);b=f.read()
    def view(i):
        v=d['bufferViews'][i]; j=v.get('byteOffset',0)
        return b[j:j+v['byteLength']]
    def accessor(i):
        a=d['accessors'][i]
        buf=np.frombuffer(view(a['bufferView']),{5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape((a['count'],-1))
        return buf / np.iinfo(buf.dtype).max if a.get('normalized') else buf
    p=d['meshes'][0]['primitives'][0]
    att={k:accessor(i) for k,i in p['attributes'].items()}
    att['tri']=accessor(p['indices']).reshape((-1,3))
    att['v']=att['POSITION'][:,[0,2,1]]*[1,-1,1]
    return att,d,view
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def emission(color):
    mat=bpy.data.materials.new('flat')
    mat.use_nodes=True
    nt=mat.node_tree;nt.nodes.clear()
    e=nt.nodes.new('ShaderNodeEmission');nt.links.new(e.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    if isinstance(color,str):
        c=nt.nodes.new('ShaderNodeVertexColor');c.layer_name=color;nt.links.new(c.outputs[0],e.inputs[0])
    elif isinstance(color,bpy.types.Image):
        c=nt.nodes.new('ShaderNodeTexImage');c.image=color;nt.links.new(c.outputs[0],e.inputs[0])
    else:e.inputs[0].default_value=(*color,1.)
    return mat
def renderset(w,h,bg=(.78,.83,.89),s=3):
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=s;sc.cycles.use_denoising=False;sc.cycles.max_bounces=0
    sc.render.resolution_percentage=100; sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.view_settings.view_transform='Standard'
    world=bpy.data.worlds.new('paper');sc.world=world;world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(*bg,1)
    cam=bpy.data.objects.new('ortho',bpy.data.cameras.new('ortho'));sc.collection.objects.link(cam);sc.camera=cam
    cam.location=(0,0,22);cam.data.type='ORTHO';cam.data.ortho_scale=16
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    return sc
def add(name,v,f,mat,uv=None,col=None):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);me.materials.append(mat)
    if uv is not None:
        me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.asarray(uv,'f').flatten())
    if col is not None:
        me.color_attributes.new(name='tint',type='FLOAT_COLOR',domain='POINT').data.foreach_set('color',np.column_stack([col[:,:3],np.ones(len(v))]).astype('f').flatten())
    return o
def viewpts(v,az,el):
    a,b=radians(az),radians(el)
    return v@np.array([(cos(a),sin(a),0),(-sin(a)*sin(b),cos(a)*sin(b),cos(b)),(sin(a)*cos(b),-cos(a)*cos(b),sin(b))]).T
def center(v):return v-(v.max(0)+v.min(0))*.5
def preview(folder,file,angles=[(0,10),(63,21),(190,17)],w=1600,h=1550):
    clear();sc=renderset(w,h)
    ref=folder=='refs'
    mat=emission('tint' if ref else bpy.data.images.load(str(ROOT/'tmp/atlas.jpg')))
    tile=16/3;row=h*16/w/4
    for i,name in enumerate(names):
        d=glb(f'{folder}/{name}.glb')[0]
        v=d['v'];T=d['tri']
        pts=[center(viewpts(v,*a)) for a in angles]
        unit=tile/len(angles)
        scale=min(min((unit-.12)/np.ptp(k[:,0]),(row-.14)/np.ptp(k[:,1])) for k in pts)
        for j,k in enumerate(pts):
            k=k*scale+[-8+(i%3)*tile+unit*(.5+j),row*(1.5-i//3),0]
            add(name,k,T,mat,col=d['COLOR_0'] if ref else None,uv=None if ref else d['TEXCOORD_0'][T]*[1,-1]+[0,1])
    sc.render.filepath=str(ROOT/file)
    bpy.ops.render.render(write_still=True)
def bake():
    import forms,paint,pack
    clear()
    models={k:forms.build(k) for k in names}
    A=paint.paint(models)
    sc=bpy.context.scene;sc.view_settings.view_transform='Standard'
    im=bpy.data.images.new('Windbend',width=1024,height=1024,alpha=False,float_buffer=True)
    rgba=np.ones((1024,1024,4),'f')
    rgba[:,:,:3]=np.where(A<=.04045,A/12.92,((A+.055)/1.055)**2.4)
    im.pixels.foreach_set(rgba.ravel());im.update()
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=98;sc.render.image_settings.color_mode='RGB'
    sc.render.dither_intensity=.22
    im.save_render(str(ROOT/'tmp/atlas.jpg'),scene=sc)
    jpeg=Path('tmp/atlas.jpg').read_bytes()
    mat=emission(im)
    for k,m in models.items():
        ref=glb('refs/'+k+'.glb')[0]
        m.fit(ref['v'])
        o=add(k,m.p,m.t,mat,uv=paint.texcoords(m,k))
        assert not o.data.validate()
        pack.export('out/'+k+'.glb',o.data,jpeg)
        print(k,len(o.data.polygons))
def reimport():
    for name in names:
        clear()
        output=ROOT/'out'/(name+'.glb')
        assert bpy.ops.import_scene.gltf(filepath=str(output))=={'FINISHED'}
        ob,=bpy.context.scene.objects
        assert ob.name=='hard' and ob.data.name=='hard'
        assert ob.matrix_world.is_identity
        material,=ob.data.materials
        assert material.name=='solid' and material.use_nodes
        tex,=[n.image for n in material.node_tree.nodes if n.type=='TEX_IMAGE']
        assert tuple(tex.size)==(1024,1024)
        assert len(ob.data.uv_layers)==1 and not ob.data.color_attributes
        a=glb(output)[0]
        assert len(ob.data.polygons)==len(a['tri'])
        v=np.array([v.co[:] for v in ob.data.vertices])
        assert np.allclose(v.min(0),a['v'].min(0)) and np.allclose(v.max(0),a['v'].max(0))
        print('Reimport OK',name)

if __name__=='__main__':
    Path('out').mkdir(exist_ok=True);Path('tmp').mkdir(exist_ok=True)
    if 'refs' in args:preview('refs','tmp/references.png')
    else:
        if 'preview' not in args:bake()
        import audit
        audit.main(glb,names,limits)
        preview('out','tmp/study.png',[(0,9),(142,22)],w=1800,h=1610)
        if "views" in args:
            preview("out","tmp/sides.png",[(-90,4),(90,6),(180,7)],w=1920,h=1500)
            preview("out","tmp/turn.png",[(-32,23),(38,16),(207,12)],w=1920,h=1500)
        import display
        display.sheet()
        if 'views' in args:
            display.distance()
            reimport()
