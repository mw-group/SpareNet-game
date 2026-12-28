exec(Path('paint.py').read_text())
def savepic(rgb,path,jpeg=False):
    h,w=rgb.shape[:2]
    img=bpy.data.images.new('RGB',width=w,height=h,float_buffer=True)
    img.colorspace_settings.name='Non-Color'
    rgba=np.ones((h,w,4),np.float32)
    rgba[:,:,:3]=rgb[::-1]/255
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    fmt=scene.render.image_settings
    fmt.color_mode='RGB'
    fmt.file_format='JPEG' if jpeg else 'PNG'
    fmt.quality=100
    scene.view_settings.view_transform='Raw'
    scene.render.dither_intensity=0
    img.save_render(str(ROOT/path),scene=scene)
    bpy.data.images.remove(img)
    scene.view_settings.view_transform='Standard'
    fmt.file_format='PNG'
    fmt.color_mode='RGBA'
def makefinish():
    if 'fast' not in args:
        tex=texture(2)
        savepic(tex,'tmp/polish.jpg',True)
    img=bpy.data.images.load(str(ROOT/'tmp/polish.jpg'))
    img.name='Marquetry'
    mat=bpy.data.materials.new('frame_shine')
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    albedo=nodes.new('ShaderNodeTexImage')
    albedo.image=img
    nodes.active=albedo
    mat.node_tree.links.new(albedo.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
    obj.data.materials.append(mat)
    bpy.ops.export_scene.gltf(filepath=str(ROOT/'out/lh-billiards.glb'),export_format='GLB',use_selection=True,export_yup=True,export_image_format='AUTO',export_normals=True,export_tangents=False,export_texcoords=True,export_materials='EXPORT',export_animations=False,export_cameras=False,export_lights=False)
    exec(Path("inspect_glb.py").read_text(),globals())
    bpy.data.objects.remove(obj,do_unlink=True)
    exported=readmodel("out/lh-billiards")
    assert tuple(exported.data.materials[0].node_tree.nodes.get("Image Texture").image.size)==(1024,1024)
    allviews('made')
    readmodel('refs/felt-green')
    view('fit',(-2.2,-3.7,3.2),3.6,(1290,930))
    view('corner',(-1.4,-1.7,2),.65,(870,690),(-1.27,-.61,-.06))
    view('cue',(.43,-.80,.25),1,(1330,685),(-.44,-.73,-.046),34)
    view('play',(-1.82,-2.67,1.86),3.6,(1536,970),(0,0,-.26),35)
makefinish()
view('middle',(0,-.05,2),.45,(1040,695),(0,-.69,0))
view('rack',(.5,-1.41,.245),1,(1080,660),(.1,-.62,-.17),50)
view('post',(-.8,-.9,.05),.76,(890,910),(-1.25,-.61,-.453))
view('topGame',(0,0,6),3.22,(1450,870))
exec(Path('sheet.py').read_text())
Path('out/notes.md').write_text(f"""# Upstairs billiard table

- {len(tri):,} triangles in one continuous, closed shell. No loose parts.
- One 1024 × 1024 base colour JPEG, embedded at quality 100. The {len(islands)} UV islands have {gap:.0f} pixels of clearance.
- The frame measures 2.870 × 1.600 m. The rail tops are 44 mm above the cloth and the feet are 790 mm below it.

The large view includes the reference felt for fit. The GLB contains only `frame` with `frame_shine`.

The pocket stitching softens at very close range. I gave the rail grain more space in the atlas because it stays in view while aiming.
""")
