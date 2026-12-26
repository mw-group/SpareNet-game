"""Build the closed prop from the shipped case. Run with node blender.mjs make.py."""
import json
import math
import os
from pathlib import Path
import runpy
import shutil
import struct
import subprocess
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Quaternion

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
for d in ('tmp', 'out'):
    Path(d).mkdir(exist_ok=True)
OPTIONS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
CHARTS = runpy.run_path('refs/layout.py')['charts']
SRC = Path('refs/sw-shutin.glb')
DST = Path('out/sw-wardrobe.glb')


class GLB:
    """Read native accessors without passing the shared JPEG through a codec."""
    def __init__(self, path):
        data = path.read_bytes()
        magic, version, size, size_json, kind = struct.unpack_from('<4sIII4s', data)
        assert (magic, version, size, kind) == (b'glTF', 2, len(data), b'JSON')
        self.doc = json.loads(data[20:20+size_json])
        self.buf = data[28+size_json:]
        self.meshes = {m['name']: m for m in self.doc['meshes']}
        image = self.doc['images'][0]
        view = self.doc['bufferViews'][image['bufferView']]
        offset = view.get('byteOffset', 0)
        self.jpg = self.buf[offset:offset+view['byteLength']]

    def get(self, i):
        a = self.doc['accessors'][i]
        view = self.doc['bufferViews'][a['bufferView']]
        k = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)[a['type']]
        typ = np.dtype({5121:'u1', 5123:'<u2', 5125:'<u4', 5126:'<f4'}[a['componentType']])
        stride = view.get('byteStride', k*typ.itemsize)
        return np.ndarray((a['count'], k), typ, self.buf,
                          view.get('byteOffset', 0) + a.get('byteOffset', 0),
                          (stride, typ.itemsize))

    def primitive(self, name):
        p, = self.meshes[name]['primitives']
        return ({n:self.get(i) for n,i in p['attributes'].items()},
                self.get(p['indices']).reshape(-1, 3))

    def pose(self, shut=False):
        # At t=0 no resampling is needed. For a shut leaf keep its original
        # hinge transform but omit its local rotation channel.
        g = self.doc
        clip = next(c for c in g['animations'] if c['name'] == 'wait')
        nodes = [dict(n) for n in g['nodes']]
        for channel in clip['channels']:
            target = channel['target']
            n = nodes[target['node']]
            if shut and n['name'] in ('doorL','doorR') and target['path'] == 'rotation':
                continue
            samp = clip['samplers'][channel['sampler']]
            assert self.get(samp['input'])[0,0] == 0
            n[target['path']] = self.get(samp['output'])[0]
        world = {}
        def visit(i, parent):
            n = nodes[i]
            x,y,z,w = n.get('rotation', (0,0,0,1))
            local = np.eye(4)
            local[:3,:3] = np.asarray(Quaternion((w,x,y,z)).normalized().to_matrix()) @ np.diag(n.get('scale',(1,1,1)))
            local[:3,3] = n.get('translation', (0,0,0))
            world[i] = parent @ local
            for child in n.get('children', []):
                visit(child, world[i])
        for i in g['scenes'][g.get('scene',0)]['nodes']:
            visit(i, np.eye(4))
        skin, = g['skins']
        bind = self.get(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        return np.stack([world[j] for j in skin['joints']]) @ bind

    def sample(self, name, skin=None):
        attrs, tri = self.primitive(name)
        xyz = attrs['POSITION'].astype(float)
        if skin is not None:
            m = np.einsum('ni,nijk->njk', attrs['WEIGHTS_0'], skin[attrs['JOINTS_0']])
            xyz = np.einsum('nij,nj->ni', m[:,:3,:3], xyz) + m[:,:3,3]
        # glTF +Z forward, +Y up -> Blender -Y forward, +Z up
        return xyz[:,[0,2,1]] * [1,-1,1], attrs['TEXCOORD_0'] * 1024., tri


def groups(tex, tri):
    by_face = []
    for coords in tex[tri]:
        matches = [n for n,(x,y,w,h) in CHARTS.items()
                   if (coords.min(0) >= [x-.001,y-.001]).all() and
                      (coords.max(0) <= [x+w+.001,y+h+.001]).all()]
        name, = matches
        by_face.append(name)
    return np.asarray(by_face)


def finish():
    # A texture node selected for flat Workbench display, same JPEG as in game.
    file = Path('tmp/ink.jpg')
    file.write_bytes(src.jpg)
    image = bpy.data.images.load(str(file.resolve()))
    image.name = src.doc['images'][0]['name']
    assert tuple(image.size) == (1024,1024)
    mat = bpy.data.materials.new(src.doc['materials'][0]['name'])
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = image
    nt.links.new(tex.outputs['Color'], nt.nodes.get('Principled BSDF').inputs['Base Color'])
    nt.nodes.active = tex
    return mat


def mesh_object(name, coords, tris, uvs):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(coords, [], tris)
    layer = mesh.uv_layers.new(name='Ink')
    for loop, (x,y) in zip(layer.data, np.reshape(uvs,(-1,2)), strict=True):
        loop.uv = (x/1024, 1-y/1024)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def close_case():
    # Traverse triangles by their original atlas rectangles. These distinguish
    # the inside of a leaf from its carved exterior, even on coincident edges.
    P,T,F = src.sample('case', src.pose(True))
    regions = groups(T,F)
    # The cabinet was made on a millimetre grid. Cancel sub-micron skinning
    # errors before welding UV and flat-normal splits from the reference GLB.
    Q = np.rint(P*1000).astype(int)
    rigid = F[~np.isin(regions, ('coatL','coatR','pullL','pullR'))]
    assert abs(P[rigid]*1000-Q[rigid]).max() < .002
    verts = {}
    faces, uv = [], []
    def add(points, pixels):
        faces.append(tuple(verts.setdefault(tuple(p), len(verts)) for p in points))
        uv.append(pixels)
    def piece(chart):
        return F[regions == chart]
    def positions(chart):
        return sorted(set(map(tuple, Q[piece(chart).ravel()])))
    def at(chart,u,v):
        x,y,w,h = CHARTS[chart]
        return (x+u*w, y+v*h)
    def meeting(p):
        x,y,z = p
        return (0 if abs(x)==7 else x, y, z)

    for region,f in zip(regions,F):
        if region in ('base','cornice','lid','board','sideL','sideR','under'):
            add(Q[f], T[f])
        elif region == 'reveal' and T[f,0].min() > CHARTS['reveal'][0]+170:
            add(Q[f], T[f])  # projecting lip along each flank
        elif region in ('doorL','doorR'):
            add([meeting(p) for p in Q[f]], T[f])

    # Keep just the two hinge-side edges of the leaves. Snap their rear edge
    # to the existing side jamb. Eliminate the turn-ins, inside pulls, backs,
    # overlap lip, garments and everything facing into the cavity.
    walls, panels = [], []
    for k,sgn in [('R',-1),('L',1)]:
        side = positions('side'+k)
        wall = sorted([p for p in side if p[1]==min(q[1] for q in side)])
        walls.append(wall)
        front = positions('door'+k)
        x,y = sgn*max(abs(p[0]) for p in front), min(p[1] for p in front)
        panel = sorted([p for p in front if p[0]==x and p[1]==y])
        panels.append(panel)
        for f in piece('rim'+k):
            if (Q[f,0]==x).all():
                add([tuple(p) if p[1]==y else wall[int(p[2] > 1000)] for p in Q[f]], T[f])

    # Zip the original short front reveals directly to the closed doors,
    # retaining the lip's two outside corners and the old UV strip.
    for i,name in enumerate(('base','cornice')):
        end = positions(name)
        ring = [p for p in end if p[2] == (max if i==0 else min)(a[2] for a in end)]
        a,b = [p for p in ring if p[1]==min(q[1] for q in ring)]
        left,right = panels[0][i],panels[1][i]
        centre = (0,*left[1:])
        pts = [a,b,walls[1][i],right,centre,left,walls[0][i]]
        us = [0,.49,.488,.469,.245,.021,.002]
        st = [at('reveal',u,.69*i+(.31 if j>=2 else 0)) for j,u in enumerate(us)]
        for tri in ((0,1,4),(0,4,5),(1,3,4),(0,5,6),(1,2,3)):
            add([pts[j] for j in tri], [st[j] for j in tri])

    # Collapse the hollow threshold to its exterior perimeter on the floor.
    foot = [p for p in positions('base') if p[2]==0]
    a,b,c,d = foot
    for tri in ((a,b,d),(d,c,a)):
        add(tri,[at('threshold',p[0]>0,p[1]>0) for p in tri])
    points = np.array(list(verts),dtype=float)
    # Keep even the shortest triangle altitude above 12 mm. Seat the top
    # corners of the leaves 2.8 mm lower (less than one door texel), and
    # give the board's 12 mm rear returns 0.25 mm for their diagonal cuts.
    points[points[:,2]==1971,2] -= 2.8
    points[points[:,1]==264,1] -= .25
    ob = mesh_object('wardrobe', points*.001, faces, uv)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert all(v.is_manifold for v in bm.verts)
    assert bm.calc_volume(signed=True)>0
    print('Closed',len(bm.verts),'vertices',len(bm.faces),'triangles')
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return ob


def publish(ob):
    # Export only Blender's static geometry and remap the embedded image
    # buffer view to a byte copy. No transcode or change of shader settings.
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    model = Path('tmp/static.glb')
    bpy.ops.export_scene.gltf(filepath=str(model.resolve()),export_format='GLB',
        use_selection=True, export_texcoords=True,export_normals=True,export_attributes=False,
        export_yup=True, export_animations=False, export_skins=False, export_morph=False,
        export_cameras=False, export_lights=False, export_image_format='AUTO')
    raw = GLB(model)
    g,r = raw.doc,src.doc
    image_view = g['images'][0]['bufferView']
    for key in ('materials','samplers','textures','extensionsUsed'):
        g[key] = r[key]
    g['images'] = [dict(r['images'][0],bufferView=image_view)]
    data = bytearray()
    for i,view in enumerate(g['bufferViews']):
        off = view.get('byteOffset',0)
        contents = src.jpg if i==image_view else raw.buf[off:off+view['byteLength']]
        data.extend(b'\0'*(-len(data)%4))
        view.update(byteOffset=len(data),byteLength=len(contents))
        data.extend(contents)
    g['buffers'] = [dict(byteLength=len(data))]
    header = json.dumps(g,separators=(',',':')).encode()
    header += b' '*(-len(header)%4)
    data.extend(b'\0'*(-len(data)%4))
    DST.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(data),len(header),b'JSON') +
                    header + struct.pack('<I4s',len(data),b'BIN\0') + data)
    return GLB(DST)


def study(name, sample):
    p,t,f = sample
    return mesh_object(name,p,f,t[f])


def views(export, quick):
    # Render the re-read final primitive and both fully skinned meshes from
    # the real first wait sample. None of the study objects are exported.
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.render_aa = '8'
    sh = scene.display.shading
    sh.light = 'FLAT'
    sh.color_type = 'TEXTURE'
    sh.show_cavity = sh.show_shadows = sh.show_specular_highlight = False
    scene.view_settings.view_transform = 'Standard'
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.resolution_percentage = 100
    cam = bpy.data.objects.new('Proof',bpy.data.cameras.new('Proof'))
    scene.collection.objects.link(cam)
    cam.rotation_euler = (math.pi/2,0,0)
    cam.data.sensor_fit = 'HORIZONTAL'
    scene.camera = cam
    prop = study('Export',export.sample('wardrobe'))
    pair = [study(n,src.sample(n,src.pose())) for n in ('case','body')]
    copies = []
    for index in [-2,-1,1,2]:
        c = prop.copy()
        scene.collection.objects.link(c)
        c.location.x = index*1.36
        copies.append(c)
    def shot(name,objects,width,height,scale=288,yaw=0,el=0,z=1.05,distance=None):
        for o in scene.objects:
            if o.type=='MESH':
                o.hide_render = o not in objects
        mult = 1 if quick else 3
        scene.render.resolution_x = int(width*mult)
        scene.render.resolution_y = int(height*mult)
        cam.data.type = 'PERSP' if distance else 'ORTHO'
        cam.data.ortho_scale = width/scale
        if distance:
            cam.data.lens = cam.data.sensor_width*distance*scale/width
        elev,angle = map(math.radians,(el,yaw))
        cam.rotation_euler = (math.pi/2-elev,0,angle)
        cam.location = (0,0,z)
        cam.location += cam.rotation_euler.to_matrix().col[2]*(distance or 5)
        scene.render.filepath = str(Path('tmp',name+'.png').resolve())
        bpy.ops.render.render(write_still=True)
    for n,yaw,el in [('front',0,0),('left',-90,0),('right',90,0),('back',180,0),('angle',33,9)]:
        shot(n,[prop],440,728,scale=302,yaw=yaw,el=el)
    shot('row',copies+pair,1600,600,scale=216,distance=8)
    # Matched camera pairs for registration. Include just the case mesh in
    # the reference silhouettes. The row above includes the person as well.
    shot('ref_front',pair[:1],440,728,scale=302)
    shot('ref_right',pair[:1],440,728,scale=302,yaw=90)
    shot('plan',[prop],720,456,scale=588,el=90)
    shot('ref_plan',pair[:1],720,456,scale=588,el=90)
    if quick:
        shot('compare',pair,440,728,scale=302)
        shot('wait_side',pair,440,728,scale=302,yaw=90)
        shot('close',[prop],832,620,scale=769,distance=1.5,z=1.13)
        shot('other',[prop],510,750,scale=306,yaw=-38,el=-8)
        shot('far',copies+pair,680,256,scale=94,distance=12)


def reimport():
    # Check the deliverable independently with Blender's own glTF reader.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(DST.resolve()),merge_vertices=True)
    obj, = bpy.context.scene.objects
    assert obj.name == obj.data.name == 'wardrobe'
    assert len(obj.data.polygons)==144 and len(obj.data.uv_layers)==1
    assert obj.data.materials[0].name == src.doc['materials'][0]['name']
    assert not bpy.data.armatures and not bpy.data.actions
    assert np.allclose(obj.matrix_world,np.eye(4))
    assert np.allclose(obj.dimensions, [1.1,.6,2.1])
    print('Imported',obj.name,len(obj.data.polygons),'triangles',obj.dimensions[:])


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    src = GLB(SRC)
    mat = finish()
    ob = close_case()
    export = publish(ob)
    runpy.run_path('verify.py')['verify'](src,export,groups)
    if 'mesh' not in OPTIONS:
        views(export,'quick' in OPTIONS)
        if 'quick' not in OPTIONS and 'renders' not in OPTIONS:
            subprocess.run([shutil.which('python3'), 'sheet.py'], check=True)
    reimport()
