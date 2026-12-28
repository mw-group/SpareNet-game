import bpy,os,json,math
from mathutils import Vector,Matrix
from layout import width,height,layout
def render():
    # Reload final binary models, explicitly connect only the albedo to emission.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES';sc.cycles.device='CPU'
    sc.cycles.samples=3;sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.render.film_transparent=True
    sc.render.resolution_x=width*2;sc.render.resolution_y=height*2
    sc.render.resolution_percentage=100
    cam=bpy.data.cameras.new("Elevations");cam.type='ORTHO';cam.ortho_scale=width
    cam.clip_end=5000;ob=bpy.data.objects.new('Views',cam);ob.location=(0,0,2400);sc.collection.objects.link(ob);sc.camera=ob
    data={}
    for tag,L,R,T,G,views in layout:
        bpy.ops.object.select_all(action='DESELECT')
        bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/p-'+tag+'.glb'))
        obs=[o for o in bpy.context.selected_objects if o.type=='MESH']
        for o in obs:
            mat=o.data.materials[0]
            tree=mat.node_tree
            tex=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
            shader=tree.nodes.new('ShaderNodeEmission')
            tree.links.new(tex.outputs[0],shader.inputs[0])
            tree.links.new(shader.outputs[0],next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL').inputs['Surface'])
        half=(R-L)*.5
        prepared=[];sizes=[]
        for j,(a,e) in enumerate(views):
            mat=Matrix.Rotation(math.radians(e-90),4,'X')@Matrix.Rotation(-math.radians(a),4,'Z')
            pts=[mat@v.co for o in obs for v in o.data.vertices]
            xs=[p.x for p in pts];ys=[p.y for p in pts]
            w=max(xs)-min(xs);h=max(ys)-min(ys)
            s=min((half-13)/w,(G-T)/h)
            prepared.append((mat,(min(xs)+max(xs))*.5,min(ys),w,h))
            sizes.append(s)
        data[tag]=[]
        for j,(mat,mid,base,w,h) in enumerate(prepared):
            x=L+(j+.5)*half
            s=min(sizes[j],min(sizes)*1.086)
            y=G-((G-T)-h*s)*.11
            m=Matrix.Translation((x-.5*width-s*mid,height*.5-y-s*base,0))@Matrix.Scale(s,4)@mat
            for o in obs:
                r=o if j else o.copy()
                if not j:sc.collection.objects.link(r)
                r.matrix_world=m
            data[tag].append((x,y,w*s,h*s))
    json.dump(data,open('tmp/positions.json','w'))
    sc.render.filepath=os.path.abspath('tmp/turns.png')
    bpy.ops.render.render(write_still=True)
