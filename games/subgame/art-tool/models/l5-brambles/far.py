# Makes only out/m5-tree-far.glb, after make.py. Lay it at tmp/lod/make.py of the set's build folder (its paths count from there). paper.py comes after it.
"""Rebuild just the accepted set's far tree from the near mesh and atlas.
Use node blender.mjs tmp/lod/make.py to generate the candidate and proofs.
Add deliver to write the candidate into out/ as well.
"""
import os,sys,struct,json,time
from pathlib import Path
base=Path(__file__).resolve().parent
root=base.parent.parent
os.chdir(root)
sys.dont_write_bytecode=True
sys.path[:0]=[str(base),str(root)]
import bpy,bmesh
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
from check import *
t0=time.monotonic()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def emit():
    mat=bpy.data.materials.new('set')
    mat.use_nodes=True
    t=mat.node_tree
    t.nodes.clear()
    tex=t.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(atlas_path))
    e=t.nodes.new('ShaderNodeEmission')
    dest=t.nodes.new('ShaderNodeOutputMaterial')
    t.links.new(tex.outputs[0],e.inputs[0])
    t.links.new(e.outputs[0],dest.inputs[0])
    return mat
atlas_path=root/'tmp/set.jpg'
if not atlas_path.exists():
    atlas_path=base/'set.jpg'
    atlas_path.write_bytes(jpeg(near,glb(near)[2]))
material=emit()
def mesh(v,f,u):
    data=bpy.data.meshes.new('hard')
    data.from_pydata(v.tolist(),[],f.tolist(),shade_flat=False)
    data.uv_layers.new().data.foreach_set('uv',(u*[1,-1]+[0,1]).astype('f').ravel())
    data.update()
    assert not data.validate(verbose=True)
    data.materials.append(material)
    return data
def build(v,f,u,name):
    data=mesh(v,f,u)
    b=BVHTree.FromPolygons(v,f,all_triangles=True)
    hits=[(i,j) for i,j in b.overlap(b) if i<j and not set(f[i])&set(f[j])]
    assert not hits, hits
    # Preserve the set's glTF layout, material, atlas and coordinate conventions.
    doc=glb(near)[2]
    doc['materials'][0]['doubleSided']=True
    atlas=jpeg(near,doc)
    assert atlas==atlas_path.read_bytes()
    points={}
    ids=[]
    for i,loop in enumerate(data.loops):
        p=data.vertices[loop.vertex_index]
        x,y,z=p.co; X,Y,Z=p.normal
        a,b=data.uv_layers.active.data[i].uv
        vertex=(x,z,-y,X,Z,-Y,a,1-b)
        ids.append(points.setdefault(vertex,len(points)))
    vertices=np.array(list(points),'<f4')
    pos=vertices[:,:3]
    chunks=[pos,vertices[:,3:6],vertices[:,6:8],np.array(ids,'<u2')]
    buf=bytearray()
    for acc,block in zip(doc['accessors'],chunks):
        acc['count']=len(block)
    for view,block in zip(doc['bufferViews'],[a.tobytes() for a in chunks]+[atlas]):
        view.update(byteOffset=len(buf),byteLength=len(block))
        buf.extend(block);buf.extend(bytes(-len(buf)%4))
    doc['accessors'][0].update(min=pos.min(0).tolist(),max=pos.max(0).tolist())
    doc['buffers'][0]['byteLength']=len(buf)
    header=json.dumps(doc,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    output=here/(name+'.glb')
    output.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(buf),len(header),b'JSON')+header+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    return output
def read(path):
    v,f,g,uv=glb(path)
    data=mesh(v,f,uv[f])
    bm=bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_no=(0,0,1),plane_co=(0,0,0),dist=.000001,clear_inner=True)
    bm.to_mesh(data)
    bm.free()
    return data
def link(data):
    ob=bpy.data.objects.new('proof',data)
    scene.collection.objects.link(ob)
    return ob
def render(models,angles,name,w=234,h=310,scale=51):
    width=w*len(angles);height=h*len(models)
    cam=link(bpy.data.cameras.new('Camera'))
    cam.data.type='ORTHO';cam.data.clip_end=4500
    cam.location=(width*.5,-height*.5,1700)
    cam.data.ortho_scale=max(width,height)
    scene.camera=cam
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU';scene.cycles.samples=5
    scene.cycles.use_denoising=False;scene.cycles.max_bounces=0
    scene.view_settings.view_transform='Standard'
    scene.world=bpy.data.worlds.new('paper')
    scene.world.use_nodes=True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.988,.914,.79,1)
    scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.film_transparent=False;scene.render.dither_intensity=.35
    scene.render.resolution_x=width;scene.render.resolution_y=height
    for i,m in enumerate(models):
        for j,(az,el) in enumerate(angles):
            a,e=np.deg2rad([az,el])
            right=np.array([cos(a),sin(a),0]);back=np.array([sin(a)*cos(e),-cos(a)*cos(e),sin(e)])
            R=np.array([right,np.cross(back,right),back])
            mat=np.eye(4)
            mat[:3,:3]=R*scale
            mat[:3,3]=np.array([(j+.5)*w,-(i+.5)*h,0])-mat[:3,:3]@[0,0,2.70]
            link(m).matrix_world=Matrix(mat)
    scene.render.filepath=str(base/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    for o in list(scene.objects):bpy.data.objects.remove(o,do_unlink=True)

def crown_faces(k,n):
    for i in range(n):
        a=k+i
        b=k+(i+1)%n
        yield [a,b,k+n]
        yield [b,a,k+n+1]

# Each rim undulates to keep the projected crown full between camera angles.
# Coordinates are in units of the corresponding near crown's half extents.
offsets=[
    [
        [0.54947002, 0.84787483, 0.78753696],
        [-0.49168464, 1.0, -0.54373599],
        [-1.09520902, -0.09674347, 0.43027497],
        [-0.85528243, -0.83913217, -0.52811552],
        [0.74053896, -1.04091687, 0.07586456],
        [1.11545885, 0.10430893, -0.63323955],
        [-0.09072829, -0.49803313, 1.0],
        [-0.07286876, 0.19540321, -1.0],
    ],
    [
        [1.0, 0.88220487, 0.27136124],
        [-0.5625488, 1.04327282, -0.57443463],
        [-1.0, -0.61565699, 0.02570774],
        [0.71484437, -1.10560124, 0.29218574],
        [-0.2609263, 0.24934993, 1.07],
        [0.33169314, -0.1633918, -1.07],
    ],
    [
        [-1.10414234, -0.01030198, 0.29461838],
        [0.35411163, -1.0, 0.53628646],
        [1.0, -0.65378094, -0.39068536],
        [0.93196108, 1.06984672, 0.12975858],
        [0.04300552, 0.19037032, 1.047],
        [-0.62750341, 0.45952895, -1.047],
    ],
]
# The trunk has three triangular sections. Each tapered strip sits between
# a trunk facet and a lower crown facet, with four coplanar corner points.
wood=[
    [-0.64069818, 0.15355459, -0.431],
    [-0.1247434, -0.33423317, -0.431],
    [0.2599632, 0.3919202, -0.431],
    [-0.13245817, -0.11538235, 0.76519619],
    [0.5465124, -0.27724652, 0.94879603],
    [0.2561576, 0.23578781, 1.30786334],
    [-0.193, 0.078, 3.80003816],
    [-0.228, -0.22, 3.94398161],
    [0.12, -0.112, 3.96819337],
    [-0.06859197, -0.01781991, 1.35306241],
    [-0.69592362, 0.27514397, 2.41316391],
    [-0.6169247, 0.23825148, 2.57816391],
    [-0.12251555, 0.0073624, 2.20707546],
    [0.19830381, -0.18487261, 2.19239552],
    [0.83807493, -0.31730523, 3.13107895],
    [0.893313, -0.32873951, 3.30607895],
    [0.00339459, -0.1445264, 2.90584175],
]
branches=[
    [20, 21, 24],
    [20, 24, 23],
    [21, 22, 24],
    [22, 25, 24],
    [22, 20, 25],
    [20, 23, 25],
    [23, 24, 27],
    [23, 27, 26],
    [24, 25, 27],
    [25, 28, 27],
    [25, 23, 26],
    [25, 26, 28],
    [29, 30, 31],
    [29, 31, 32],
    [33, 34, 35],
    [33, 35, 36],
]
# UVs are in JPEG pixels, measured from the top left. All lie inside farT.
# The offsets align the pigment on visible facets with the near tree.
texels=[
    [[965.00297, 20.6004], [971.51578, 39.12824], [990.21682, 17.64347]],
    [[971.39176, 39.98521], [957.67641, 22.04153], [956.01161, 46.135]],
    [[908.9627, 39.39175], [895.04054, 24.08394], [910.9802, 15.13]],
    [[959.71478, 25.35778], [976.30747, 39.50698], [962.80543, 46.135]],
    [[982.57303, 29.63098], [970.11575, 44.03526], [962.5976, 21.06821]],
    [[1014.14251, 39.97132], [1001.66189, 27.45297], [987.024, 46.135]],
    [[961.33328, 37.44822], [932.70057, 28.88814], [949.72629, 15.79057]],
    [[955.75524, 30.75633], [935.73081, 39.22948], [952.52742, 45.84948]],
    [[966.86271, 31.71451], [940.63625, 40.69434], [950.5942, 20.01161]],
    [[932.31162, 41.53429], [949.14219, 32.63915], [956.00821, 46.135]],
    [[936.87093, 42.02621], [925.51789, 22.77267], [958.50891, 19.89349]],
    [[947.23042, 22.94589], [931.22014, 41.37714], [957.56909, 46.135]],
    [[946.24465, 26.18109], [972.07426, 37.65501], [969.05744, 15.34689]],
    [[932.48065, 38.54408], [954.90992, 26.2505], [954.76424, 45.74709]],
    [[904.41703, 38.70325], [934.98059, 30.10011], [915.20317, 15.13]],
    [[932.04385, 30.55689], [905.57472, 39.08935], [929.70727, 46.135]],
    [[960.28743, 30.42606], [931.33786, 26.62856], [954.4388, 15.54417]],
    [[971.95093, 26.73074], [941.4979, 30.52671], [962.84328, 46.135]],
    [[981.18266, 28.92071], [953.58152, 29.15721], [964.69711, 20.08707]],
    [[944.23638, 28.60831], [983.10162, 28.33621], [966.34785, 46.135]],
    [[915.79685, 26.41741], [943.23905, 22.80121], [926.42146, 15.15914]],
    [[929.49891, 23.63858], [960.17102, 26.52881], [957.29912, 42.57386]],
    [[886.73835, 24.61084], [892.60326, 37.64451], [905.63062, 17.42996]],
    [[964.66382, 35.44485], [958.04008, 22.80385], [936.60905, 44.39493]],
    [[895.05504, 37.58648], [933.46468, 29.65543], [909.91916, 15.67758]],
    [[931.64645, 30.83218], [896.70392, 37.60015], [935.17854, 46.135]],
    [[913.5417, 30.51849], [966.85152, 28.07945], [941.0829, 16.94826]],
    [[961.8555, 27.73682], [927.71878, 29.99761], [952.35208, 46.135]],
    [[885.5, 70.5], [909.5, 70.5], [916.71257, 64.2282]],
    [[885.5, 70.5], [916.71257, 64.2282], [891.75284, 65.06274]],
    [[909.5, 70.5], [933.5, 70.5], [916.71257, 64.2282]],
    [[933.5, 70.5], [942.58951, 62.59608], [916.71257, 64.2282]],
    [[933.5, 70.5], [957.5, 70.5], [942.58951, 62.59608]],
    [[957.5, 70.5], [963.75284, 65.06274], [942.58951, 62.59608]],
    [[891.75284, 65.06274], [916.71257, 64.2282], [932.36922, 50.61372]],
    [[891.75284, 65.06274], [932.36922, 50.61372], [907.61679, 51.26801]],
    [[916.71257, 64.2282], [942.58951, 62.59608], [932.36922, 50.61372]],
    [[942.58951, 62.59608], [956.49578, 50.50367], [932.36922, 50.61372]],
    [[942.58951, 62.59608], [963.75284, 65.06274], [979.61679, 51.26801]],
    [[942.58951, 62.59608], [979.61679, 51.26801], [956.49578, 50.50367]],
    [[995.88234, 63.66946], [1010.12857, 56.29256], [1008.33456, 55.14437]],
    [[994.94883, 64.25824], [1006.28283, 53.85604], [996.06343, 57.00691]],
    [[1015.01349, 65.41869], [1000.65147, 55.27153], [999.41144, 53.37978]],
    [[1001.68429, 66.93068], [1014.85328, 53.65589], [997.99116, 58.4266]],
]
leaves=[c+np.array(d)*r for d,(c,r,_) in zip(offsets,crowns())]
v=np.vstack(leaves+[wood])
f=np.array([*crown_faces(0,6),*crown_faces(8,4),*crown_faces(14,4),*branches])
t=np.array(texels)/1024
assert v.shape==(37,3) and f.shape==(44,3) and t.shape==(44,3,2)
target=build(v,f,t,'candidate')
reloaded,indices,doc,uv=glb(target)
assert jpeg(target,doc)==jpeg(near,glb(near)[2])
assert np.max(abs(v[f]-reloaded[indices]))<1e-6
assert np.max(abs(t-uv[indices]))<1e-6
assert np.allclose(np.ptp(v,axis=0),np.ptp(glb(near)[0],axis=0))
models=[read(near),read(target)]
render(models,[(a,0) for a in range(0,360,45)],'compare',178,224,37)
render(models,[(9,10),(48,14),(114,-8),(167,11),(245,18),(303,20)],'angles',208,260,42)
if old.exists():models.insert(1,read(old))
scene.cycles.samples=12
render(models,[(a,-1) for a in range(0,360,45)],'distance',87,100,15.588457)
if 'deliver' in sys.argv:
    far.write_bytes(target.read_bytes())
    print('Delivered',far)
print('Elapsed',round(time.monotonic()-t0,2))
