"""Workbench flat proofs batched by row. Evaluate the actual glTF skin, including scale."""
import os,sys,subprocess,bpy,numpy as np
from ledger import *
from mathutils import Vector
from math import sin,cos,radians
def camera(angle,lift):
    a=radians(angle);u=radians(lift)
    return np.array([[cos(a),sin(a),0],[sin(a)*cos(u),-cos(a)*cos(u),sin(u)],[-sin(a)*sin(u),cos(a)*sin(u),cos(u)]])
def prove():
    p=Player()
    scene=bpy.context.scene
    scene.view_settings.view_transform='Standard'
    scene.render.engine='BLENDER_WORKBENCH'
    sh=scene.display.shading
    sh.color_type='TEXTURE';sh.light='FLAT';sh.show_specular_highlight=False
    sh.show_shadows=False;sh.show_cavity=False
    scene.display.render_aa='8'
    scene.render.film_transparent=True
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.resolution_percentage=100
    cam=scene.camera=bpy.data.objects.new('Proof',bpy.data.cameras.new('Lens'))
    scene.collection.objects.link(cam)
    cam.data.type='ORTHO';cam.rotation_euler=(radians(90),0,0)
    mat=bpy.data.materials.new('Indian ink')
    mat.use_nodes=True
    node=mat.node_tree.nodes.new('ShaderNodeTexImage')
    open('tmp/atlas.jpg','wb').write(blob(p.g,p.b,p.g['images'][0]['bufferView']))
    node.image=bpy.data.images.load(os.path.abspath('tmp/atlas.jpg'))
    mat.node_tree.links.new(node.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    mat.node_tree.nodes.active=node
    def source(act,ts):
        ms,_=p.evaluate(act,np.array(ts))
        pts=[];tris=[];uv=[];offset=0
        for k,(_,f,t,_,_) in p.ob.items():
            if visible(k,act):
                pts.append(p.skin(ms,k));tris.append(f+offset);uv.append(t);offset+=len(t)
        return np.concatenate(pts,axis=1),np.vstack(tris),np.vstack(uv)
    def render(name,nx,ny,sz,tiles,scale=1):
        pts=[];uv=[];faces=[];count=0
        for x,y,xyz,f,tc in tiles:
            pts.append((xyz+[x+.5,0,ny-y-.5])*scale)
            faces.append(f+count);uv.append(tc);count+=len(xyz)
        P=np.vstack(pts);F=np.vstack(faces);UV=np.vstack(uv)
        mesh=bpy.data.meshes.new('Proof')
        mesh.vertices.add(len(P));mesh.vertices.foreach_set('co',P.astype('f').ravel())
        mesh.loops.add(F.size);mesh.loops.foreach_set('vertex_index',F.astype('i').ravel())
        mesh.polygons.add(len(F));mesh.polygons.foreach_set('loop_start',np.arange(len(F),dtype='i')*3)
        mesh.update()
        uv=mesh.uv_layers.new();UV[:,1]=1-UV[:,1]
        uv.data.foreach_set('uv',UV[F].astype('f').ravel())
        mesh.materials.append(mat)
        obj=bpy.data.objects.new('Strip',mesh)
        scene.collection.objects.link(obj)
        cam.location=(nx*.5*scale,-30,ny*.5*scale);cam.data.ortho_scale=nx*scale
        scene.render.resolution_x=nx*sz;scene.render.resolution_y=ny*sz
        scene.render.filepath=os.path.abspath('tmp/'+name+'.png')
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(mesh)
    def tile(x,y,pts,f,uv,angle,lift,center,span,dist=0,still=False):
        q=(pts-center)@camera(angle,lift).T
        if dist:q[:,:3]*=dist/(dist-q[:,1,None])
        q=q*[1,-1,1]/span
        if still:
            q[:,(0,2)]-=(q[:,(0,2)].min(0)+q[:,(0,2)].max(0))*.5
            q/=max(1,np.max(abs(q[:,(0,2)]))/.466)
        return (x,y,q,f,uv)
    def special():
        tiles=[]
        for i,(act,(a,b)) in enumerate(warn.items()):
            P,F,UV=source(act,[(a+b)/2])
            for j,(az,el) in enumerate([(0,0),(30,2),(90,0)]):
                tiles.append(tile(i,j,P[0],F,UV,az,el,[0,0,3.59],10.12,still=True))
        render('warnings',5,3,440,tiles)
        tiles=[];P,F,UV=source('notice',[60])
        for i,(az,el,span,dist) in enumerate([(0,0,7.19,0),(90,0,7.19,0),(180,0,7.19,0),(-36,10,8.67,0),(17,-7,9.12,12.4)]):
            tiles.append(tile(i,0,P[0],F,UV,az,el,[0,0,3.17],span,dist))
        render('turn',5,1,760,tiles)
        tiles=[]
        for i,(act,t,az,el,span,center) in enumerate([
            ('open',78,-9,3,7.7,[0,-.3,2.9]),('grab',30,8,0,7.9,[0,-.35,2.76]),
            ('grab',42,30,3,8.85,[0,-.74,2.71]),('grab-hold',15,36,3,8.85,[0,-.59,2.64]),
            ('kick',18,-10,0,8.3,[.57,0,3.27]),('lurch',24,50,0,9,[0,.4,3.38]),
            ('sit',26,22,0,8.59,[0,0,3.75]),('sit',54,25,4,9,[0,0,2.66]),
            ('catch',11,-43,13,9,[0,0,3.6]),('collapse',48,32,18,16,[0,2.9,2.5]),
            ('collapse',65,31,32,17.6,[0,2.7,1]),('collapse',114,13,67,20,[0,3.1,.29])]):
            P,F,UV=source(act,[t]);tiles.append(tile(i%4,i//4,P[0],F,UV,az,el,center,span,still=True))
        render('study',4,3,496,tiles)
        tiles=[]
        for i,(act,t,az,el,span,center) in enumerate([
             ('lurch',44,50,3,8.6,[0,-.32,2.86]),('kick',31,-12,1,9.28,[-.55,0,2.88]),
             ('kick2',28,13,2,9.28,[.55,0,2.9]),('grab',42,68,8,8.95,[0,-.91,2.84]),
             ('sit',50,14,4,9.26,[0,0,3.03]),
             ('open',78,11,1,8.25,[0,-.23,2.92]),('collapse',41,40,9,12.2,[0,1.15,3.06]),
             ('collapse',55,33,31,16.5,[0,3,1.86]),('collapse',63,36,43,18.3,[0,3,1.1]),
             ('collapse',114,14,59,18.3,[0,3,.11])]):
            P,F,UV=source(act,[t])
            tiles.append(tile(i%5,i//5,P[0],F,UV,az,el,center,span,still=True))
        render('impacts',5,2,640,tiles)
    special()
    if 'close' in sys.argv:return
    meta={}
    for act,end in duration.items():
        P,F,UV=source(act,np.linspace(0,end,12))
        tiles=[];meta[act]=[]
        alternate={'grab':(65,5),'grab-hold':(63,6),'lurch':(59,6),'sit':(13,3),
                   'collapse':(17,45),'open':(36,4),'rise':(36,4),'catch':(21,9),
                   'limp1':(38,1),'limp2':(61,2),'killed':(41,5)}.get(act,(12,0))
        for j,(az,el) in enumerate([(0,0),(90,0),(24,24),alternate]):
            center=np.array([0.,0.,3.14])
            c=camera(az,el)
            # Find one common gate for each view, keeping planted feet registered.
            Q=(P-center)@c.T
            low=Q.min(axis=(0,1));high=Q.max(axis=(0,1))
            if j==2:
                observer=(np.array([[0,-4.99,z] for z in (0,1.8)])-center)@c.T
                low=np.minimum(low,observer.min(0)-.12);high=np.maximum(high,observer.max(0)+.12)
            span=max((high-low)[[0,2]])*1.075
            center+=c.T@((low+high)*.5)
            hero=(np.array([[0,-4.99,z] for z in (0,1.8)])-center)@c.T/span
            meta[act].append([span,center.tolist(),hero.tolist()])
            for i in range(12):tiles.append(tile(i,j,P[i],F,UV,az,el,center,span))
        render(act,12,4,360,tiles)
    json.dump(meta,open('tmp/gates.json','w'))

