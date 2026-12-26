# Pictures of the motions a January run brought, for the eyes: every clip in 12 even moments, upper row from the front, lower row from its left side.
#   /Applications/Blender.app/Contents/MacOS/Blender -b -P games/subgame/art-tool/january-look.py -- <name> [<file.glb> <clip,clip@weapon.glb,...>]
# No window, about a minute. Writes art-tool/build/january/<name>.png (four clips a picture, then <name>-2.png and so on).
import bpy, json, math, os, subprocess, sys
from mathutils import Matrix, Vector
here = os.path.dirname(os.path.abspath(__file__)); args = sys.argv[sys.argv.index('--') + 1:]; name = args[0]
file = args[1] if len(args) > 1 else f'{here}/build/codex-model/{name}/out/{name}.glb'
if len(args) > 2: clips = [[c.split('@')[0], None, (c.split('@') + [None])[1]] for c in args[2].split(',')]
else:
    node = next((p for p in ('/opt/homebrew/bin/node', '/usr/local/bin/node') if os.path.exists(p)), 'node')
    clips = json.loads(subprocess.check_output([node, f'{here}/january-check.mjs', '--clips', name]))
os.makedirs(f'{here}/build/january', exist_ok=True)
N = 12; UP = Matrix.Rotation(math.radians(-90), 4, 'X')
for page in range(0, len(clips), 4):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 60
    bpy.ops.import_scene.gltf(filepath=file); hide = list(sc.objects); arm = next(o for o in hide if o.type == 'ARMATURE')
    for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
    mine = clips[page:page + 4]; held = {c[2] for c in mine if c[2]}; tools = {}
    # The game's hero file also holds clothes that he does not wear all at once.
    body = [o for o in hide if o.type == 'MESH' and not o.name.startswith('Icosphere') and not ('part-legs' in {q.name for q in hide} and o.name.startswith(('robe', 'lead', 'feather', 'soaked', 'shield')))]; own = list(bpy.data.actions)
    for h in held:
        old = set(sc.objects); bpy.ops.import_scene.gltf(filepath=h); new = [o for o in sc.objects if o not in old]; hide += new
        bpy.context.view_layer.update(); tools[h] = [(o.data, o.matrix_world.copy()) for o in new if o.type == 'MESH' and not o.name.startswith('Icosphere')]
    # How much room one picture needs: the rest pose with a margin for arms and weapons.
    pts = [o.matrix_world @ Vector(c) for o in body for c in o.bound_box]; tall = max(p.z for p in pts) * 1.25 + 0.25; W = max(tall * (1.15 if held else 0.95), 1.6); H = tall + 0.1
    floor = bpy.data.materials.new('floor'); floor.diffuse_color = (.62, .61, .58, 1); row = 0
    for clip, long, tool in mine:
        a = next((a for a in own if a.name.split('.')[0].split('_')[0] == clip), None)
        if a is None: print('NO CLIP', clip); continue
        arm.animation_data.action = a
        if hasattr(arm.animation_data, 'action_slot') and a.slots: arm.animation_data.action_slot = a.slots[0]
        for i in range(N):
            for b in arm.pose.bones: b.matrix_basis = Matrix()
            f = a.frame_range[1] * i / N; sc.frame_set(int(f), subframe=f % 1); dg = bpy.context.evaluated_depsgraph_get(); av = arm.evaluated_get(dg)
            things = [(bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg), o.evaluated_get(dg).matrix_world.copy()) for o in body if not (tool and o.name.split('.')[0] == 'sword')]
            if tool: things += [(d, av.matrix_world @ av.pose.bones['gripR'].matrix @ UP @ m) for d, m in tools[tool]]
            for turn in (0, 1):
                at = Matrix.Translation((i * W, 0, -(row + turn) * H)) @ Matrix.Rotation(math.radians(-90 * turn), 4, 'Z')
                for d, m in things: c = bpy.data.objects.new('c', d); c.matrix_world = at @ m; sc.collection.objects.link(c)
                bpy.ops.mesh.primitive_cube_add(size=1, location=(i * W, 0, -(row + turn) * H - .03)); g = bpy.context.object; g.scale = (W * .94, .6, .06); g.data.materials.append(floor)
        row += 2
    if not row: continue
    for o in hide: o.hide_render = True
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = max(N * W, row * H); cam.clip_end = 200; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co)
    co.location = ((N - 1) * W / 2, -40, -(row - 1) * H / 2 + tall / 2 - .05); co.rotation_euler = (math.pi / 2, 0, 0); sc.camera = co
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'FLAT'; sh.color_type = 'TEXTURE'; sh.show_object_outline = False
    w = bpy.data.worlds.new('w'); w.color = (.8, .8, .78); sc.world = w; sh.background_type = 'WORLD'; sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x = 2400; sc.render.resolution_y = int(2400 * row * H / (N * W)); sc.render.filepath = f'{here}/build/january/{name}' + (f'-{page // 4 + 1}' if page else '') + '.png'
    bpy.ops.render.render(write_still=True); print('picture', sc.render.filepath, [c[0] for c in mine])
