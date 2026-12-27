from read import read_model,rot
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'
s=sc.display.shading
s.light='FLAT'
s.color_type='TEXTURE'
s.show_shadows=False
s.show_cavity=False
s.show_specular_highlight=False
s.show_object_outline=False
sc.display.render_aa='8'
sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('ground')
w.color=(.754,.72,.649);sc.world=w
mat=bpy.data.materials.new('set')
mat.use_nodes=True
shader=mat.node_tree.nodes['Principled BSDF']
texnode=mat.node_tree.nodes.new('ShaderNodeTexImage')
mat.node_tree.links.new(texnode.outputs[0],shader.inputs['Base Color'])
names=list(forms.models.keys())
cam=bpy.data.cameras.new('proof')
co=bpy.data.objects.new('proof',cam);sc.collection.objects.link(co)
co.location=(0,0,30);cam.type='ORTHO'
sc.camera=co
ww=7
tot=len(names)
for j,name in enumerate(names):
    for k,(az,el) in enumerate([(0,3),(90,4),(180,6),(270,5),(37,25),(208,-24),(37,25)]):
        v,uv,f,jpg=read_model(name+('-far' if k==6 else ''))
        if not texnode.image:
            Path('tmp/read.jpg').write_bytes(jpg)
            texnode.image=bpy.data.images.load(str(root/'tmp/read.jpg'))
        v=v@rot(az,el)
        v-=(v.max(0)+v.min(0))*.5
        v*=.936/np.ptp(v[:,:2],axis=0).max()
        v+=np.array([k-(ww-1)/2,(tot-1)/2-j,0])
        me=bpy.data.meshes.new(name)
        me.from_pydata(v.tolist(),[],f.tolist())
        uvlay=me.uv_layers.new()
        for l in me.loops:
            u,t=uv[l.vertex_index];uvlay.data[l.index].uv=(u,1-t)
        me.materials.append(mat)
        ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob)
cam.ortho_scale=max(ww,tot)
sc.render.resolution_x=ww*249
sc.render.resolution_y=tot*249
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.filepath=str(root/'tmp/turn.png')
bpy.ops.render.render(write_still=True)
