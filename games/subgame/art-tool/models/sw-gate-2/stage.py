"""Camera, unlit display stage and print layout. These objects never enter the GLBs."""
def stage():
    camera.type='PERSP';camera.lens=35.0;camera.sensor_width=36;camera.sensor_fit='HORIZONTAL'
    camera.clip_start=.01;camera.clip_end=300
    eye=Vector((.0,-12.55,1.7));aim=Vector((-.562,0,3.579))
    cam.matrix_world=T(eye)@(aim-eye).to_track_quat('-Z','Y').to_matrix().to_4x4()
    # The only value change on the props is depth fog.
    data=nodes.new('ShaderNodeCameraData')
    remap=nodes.new('ShaderNodeMapRange')
    remap.inputs[1].default_value=10;remap.inputs[2].default_value=20
    remap.inputs[3].default_value=0;remap.inputs[4].default_value=.206
    links.new(data.outputs['View Z Depth'],remap.inputs[0])
    wash=nodes.new('ShaderNodeMixRGB')
    wash.inputs[2].default_value=(.82,.76,.687,1)
    links.new(remap.outputs[0],wash.inputs[0]);links.new(tex.outputs[0],wash.inputs[1]);links.new(wash.outputs[0],emit.inputs[0])
    # Place the common edge at a measured frame station extending away from the player.
    base=T((-.912,4.49,5.98))@R(31,'Z')
    positions=[(0,base@T((x,0,0))) for x in (-2,2)]
    positions.append((1,base@T((5.2,-1.2,0))))
    positions.extend([(2,T((-1.33,.0,0))@R(19,'Z')),(3,T((1.242,-2.25,0))@R(16,'Z')),(4,T((-3.54,-1.61,0))@R(19,'Z'))])
    for i,M in positions:place(build(i,False),M)
    # Paper floor holdout masks the buried roots. The foot shadows are in the presentation only.
    def plane(name,points,shader):
        m=bpy.data.meshes.new(name);m.from_pydata(points,[],[list(range(len(points)))])
        matp=bpy.data.materials.new(name);matp.use_nodes=True
        n,l=matp.node_tree.nodes,matp.node_tree.links
        a=n.new('ShaderNode'+shader)
        l.new(a.outputs[0],n.get('Material Output').inputs[0]);m.materials.append(matp)
        place(m,Matrix.Identity(4))
        return n,l,a
    plane('paper',[(-40,-20,0),(40,-20,0),(40,40,0),(-40,40,0)],'Holdout')
    # A pale flat wall behind the balcony, dissolving into mist at its foot.
    n,l,a=plane('wall',[tuple(base@Vector((x,.06,z))) for x,z in [(-14,-5.98),(6.52,-5.98),(6.52,.084),(4,.084),(4,3.51),(-14,7.48)]],'Emission')
    q=n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs[0],q.inputs[0])
    ramp=n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=(.623,.59,.535,1)
    ramp.color_ramp.elements[1].color=(.266,.239,.227,1)
    ramp.color_ramp.elements.new(.44).color=(.356,.327,.308,1)
    l.new(q.outputs[2],ramp.inputs[0]);l.new(ramp.outputs[0],a.inputs[0])
    w,h=1600,1152
    mvp=cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=w,y=h)@cam.matrix_world.inverted()
    def project(p):
        world=mvp@Vector((*p,1))
        return [(1+world.x/world.w)*w/2,(1-world.y/world.w)*h/2]
    # Shadow footprints taken from the actual contact loops of each asset.
    shadows=[]
    for i,M in positions:
        if i<2:continue
        mesh=build(i,False)
        edges=[(p.vertices[0],p.vertices[1]) for p in mesh.edges]
        vs=[M@v.co for v in mesh.vertices]
        pockets=[]
        for a1,b1 in edges:
            A,B=vs[a1],vs[b1]
            if min(A.z,B.z)<=.015:
                group={a1,b1}
                for prior in list(pockets):
                    if prior & group:pockets.remove(prior);group.update(prior)
                pockets.append(group)
        for pocket in pockets:
            pts=[]
            for a1,b1 in edges:
                if a1 not in pocket:continue
                A,B=vs[a1],vs[b1]
                if A.z<.016 and A.z>-.01:pts.append(project(A.xy.to_3d()))
                if min(A.z,B.z)<0 and max(A.z,B.z)>0:pts.append(project(A.lerp(B,A.z/(A.z-B.z))))
            if pts:shadows.append(pts)
    json.dump(shadows,open('tmp/shadows.json','w'))
    scene.cycles.samples=5
    render('ensemble',w*2,h*2);clear()
    links.new(tex.outputs['Color'],emit.inputs[0])
    outside('layout.py','scene')
def plate():
    # Each study has its own orthographic camera angle. Both elevations use a common scale per pair.
    for j in range(2):
        lod=bool(j)
        for r,i in enumerate([2,0,1,4,3]):
            for col,(az,el) in enumerate([[(18,7),(-151,15)],[(21,-9),(-140,18)],[(-47,-6),(134,8)],[(17,13),(-152,19)],[(-17,13),(148,14)]][r]):
                tile(i,lod,400+800*col,288+580*r,738,532,az,el,True)
        scene.cycles.samples=4
        flat(1600,2900,'plate'+str(j),1 if j else 2)
if 'plate' in args or 'all' in args:plate()
if 'scene' in args or 'all' in args:stage()
if 'sheet' in args or 'all' in args:outside('layout.py','sheet')
