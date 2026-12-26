"""Workbench contact print. Assemble deformed triangles in camera space once."""
import bpy
from motions import *
W=1600
def basis(az,el=0):
    a=radians(az);e=radians(el)
    return np.array([[cos(a),sin(a),0],[sin(a)*sin(e),-cos(a)*sin(e),-cos(e)],[sin(a)*cos(e),-cos(a)*cos(e),sin(e)]])
def printsheet(path):
    r=Reader(path)
    s=bpy.context.scene
    for obj in s.objects:obj.hide_render=True
    verts=[[],[]]
    def put(vs,mat,x,y,w,h,scale=None,center=None,base=None):
        ps=[v@mat.T for v in vs]
        u=np.vstack(ps)
        a,b=u.min(0),u.max(0)
        if scale is None:scale=min((w-16)/(b[0]-a[0]),(h-16)/(b[1]-a[1]))
        if center is None:center=(a[0]+b[0])*.5
        l=x+w/2-center*scale
        k=y+h/2-(a[1]+b[1])*scale/2 if base is None else y+base
        for stream,points in zip(verts[-len(ps):],ps):
            live=points*scale+[l,k,0]
            assert (live[:,:2].min(0)>[x-2,y-2]).all() and (live[:,:2].max(0)<[x+w+2,y+h+2]).all(),(x,y,a,b,scale)
            stream.append(live)
        return list(map(float,(l,k,scale)))
    m=Reader('refs/sw-rule.glb')
    put([m.arr(0)],np.array([[0,1,0],[1,0,0],[0,0,-1]]),965,34,599,63)
    guard=r.skin(r.pose('rule-light1',0))
    for x,w,a,e in [(48,270,180,0),(318,510,90,0),(828,276,0,0),(1104,448,27,10)]:
        put(guard,basis(a,e),x,147,w,309,153,base=273 if e==0 else 266)
    panels=[]
    y=496
    for name,(ts,ch) in r.clips.items():
        n=name[5:]
        d,a,b,dist,start,end,contact=info[n]
        samples=np.linspace(0,d,12)
        f=r.pose(name,contact)
        actors=[r.skin(r.pose(name,t)) for t in samples]
        side=basis(90);plan=basis(90,90)
        h={'light2':182,'fall-hit':158}.get(n,130)
        top=y+66
        panel=dict(name=name,y=y,top=top,h=h,grid=[],plan=[],times=samples.tolist())
        panel['feature']=put(r.skin(f),side,56,top+26,432,2*h-51)
        panel['point']=(side@point(f))[:2].tolist()
        for key,R in [('grid',side),('plan',plan)]:
            proj=np.vstack([np.vstack(v)@R.T for v in actors])
            lo,hi=proj.min(0),proj.max(0)
            center=.5*(lo[0]+hi[0])
            widest=max(np.ptp((np.vstack(v)@R.T)[:,0]) for v in actors)
            sc=min(156/widest,(h-28)/(hi[1]-lo[1]))
            for i,vtx in enumerate(actors):
                if key=='grid':
                    # Match scale across samples, centre moving bounds in each cell.
                    place=put(vtx,R,520+172*(i%6),top+h*(i//6),172,h,sc,None,h-20)
                else:
                    place=put(vtx,R,48+125.33*i,top+2*h+20,125.33,60,min(113/widest,50/(hi[1]-lo[1])),None,None)
                panel[key].append(place)
        panels.append(panel)
        y=top+2*h+94
    H=y+75
    json.dump(dict(width=W,height=H,panels=panels),open('tmp/layout.json','w'))
    for stack,m,mat in zip(verts,r.meshes,r.g['materials']):
        material=bpy.data.materials[mat['name']]
        nodes=material.node_tree.nodes
        nodes.active=next(n for n in nodes if n.type=='TEX_IMAGE')
        # Convert 1 layout pixel to one centimetre of stage space.
        vs=(np.vstack(stack)-[W*.5,H*.5,0])*[.01,-.01,.01]
        F=np.concatenate([m['F']+j*len(m['P']) for j in range(len(stack))])
        U=np.tile(m['U']*np.array([1,-1])+np.array([0,1]),(len(stack),1))
        mesh=bpy.data.meshes.new('contact')
        mesh.from_pydata(vs.tolist(),[],F.tolist())
        mesh.uv_layers.new().data.foreach_set('uv',U[F].astype('f').ravel())
        mesh.materials.append(material)
        ob=bpy.data.objects.new('sheet',mesh);s.collection.objects.link(ob)
    cam=bpy.data.cameras.new('plate')
    co=bpy.data.objects.new('plate',cam);s.collection.objects.link(co)
    s.camera=co;cam.type='ORTHO';cam.ortho_scale=H*.01;co.location=(0,0,20)
    s.render.engine='BLENDER_WORKBENCH'
    s.display.shading.light='FLAT'
    s.display.shading.color_type='TEXTURE'
    s.display.shading.show_specular_highlight=False
    s.display.shading.show_shadows=False
    s.display.shading.show_cavity=False
    s.display.shading.show_object_outline=False
    s.render.film_transparent=True
    s.display.render_aa='8'
    s.view_settings.view_transform='Standard'
    s.render.resolution_percentage=100
    s.render.resolution_x=W*2;s.render.resolution_y=H*2
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
    s.render.filepath=os.path.abspath('tmp/plate.png')
    bpy.ops.render.render(write_still=True)
