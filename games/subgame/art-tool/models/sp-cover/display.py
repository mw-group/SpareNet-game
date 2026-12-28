import bpy,sys,os
from shape import *
from mathutils import Vector
from math import tan
s=bpy.context.scene
def surface(name,tex=None,color=None):
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    n=mat.node_tree.nodes;links=mat.node_tree.links;n.clear()
    out=n.new('ShaderNodeOutputMaterial')
    emit=n.new('ShaderNodeEmission')
    if tex:
        image=n.new('ShaderNodeTexImage');image.image=tex
        links.new(image.outputs[0],emit.inputs[0])
    else:emit.inputs[0].default_value=(*color,1.)
    links.new(emit.outputs[0],out.inputs['Surface'])
    return mat

def obj(name,mesh):
    ob=bpy.data.objects.new(name,mesh)
    s.collection.objects.link(ob)
    return ob

def geometry(m,mat):
    mesh=bpy.data.meshes.new(m.name)
    mesh.from_pydata(m.v,[],m.f)
    mesh.update()
    mesh.uv_layers.new().data.foreach_set('uv',m.uv.astype('f').ravel())
    mesh.materials.append(mat)
    mesh.polygons.foreach_set('use_smooth',np.ones(len(m.f),dtype=bool))
    return mesh

def blur(v,r):
    for j in range(3):
        for axis in (0,1):
            v=v.swapaxes(0,axis)
            w=np.pad(v,((r+1,r),(0,0)),mode='edge').cumsum(axis=0,dtype=float)
            v=((w[2*r+1:]-w[:-2*r-1])/(r*2+1)).swapaxes(0,axis)
    return v

def show(tex):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    mat=surface('Marigold',tex)
    shapes={m.name:geometry(m,mat) for m in models.values()}
    s.render.engine='CYCLES';s.cycles.device='CPU'
    s.cycles.max_bounces=0;s.cycles.use_denoising=False;s.cycles.samples=3
    s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.view_settings.view_transform='Standard'
    cam=bpy.data.cameras.new('Print')
    cam.type='ORTHO';cam.clip_end=160;s.camera=obj('Print',cam)
    ink=surface('type',color=(.095,.06,.172))
    def shoot(path,rows,W,H,tilt=16,labels=False):
        cw=4.;cwpx=W/len(rows[0]);scale=4*len(rows[0])
        t=tilt*pi/180
        s.camera.rotation_euler=(pi/2-t,0,0)
        s.camera.location=(0,-62*cos(t),62*sin(t))
        cam.ortho_scale=scale*max(1,H/W)
        s.render.resolution_x=W;s.render.resolution_y=H
        created=[]
        def put(name,data):
            ob=obj(name,data);created.append(ob);return ob
        bg=np.zeros((H,W),float)
        for l,row in enumerate(rows):
            for i,(name,deg,frac) in enumerate(row):
                m=models[name]
                a=deg*pi/180
                rot=np.array([[cos(a),sin(a),0],[-sin(a),cos(a),0],[0,0,1.]])
                p=m.v@rot
                proj=p[:,1]*sin(t)+np.maximum(0,p[:,2])*cos(t)
                size=cw*frac/max(np.ptp(p[:,0]),np.ptp(proj)*cwpx/(H/len(rows)*(.802 if labels else .92)))
                X=(i+.5)*cw-scale/2-size*(p[:,0].min()+p[:,0].max())/2
                Y=((.5-(l+(.414 if labels else .5))/len(rows))*H*scale/W-size*(proj.min()+proj.max())/2)/sin(t)
                ob=put(name,shapes[name])
                ob.location=(X,Y,0);ob.scale=(size,)*3;ob.rotation_euler.z=a
                pts=p[np.array(m.f)]
                for A,B in [(1,0),(.5,.5),(.5,0),(.25,.25)]:
                    u,v,h=(pts[:,0]*A+pts[:,1]*B+pts[:,2]*(1-A-B)).T
                    xx=((X+(u+.26*h)*size)*W/scale+W/2).astype(int)
                    yy=(sin(t)*(Y+(v+.14*h)*size)*W/scale+H/2).astype(int)
                    rad=int(cwpx*.031)+1
                    for d in range(-int(rad*.4),int(rad*.4)+1):
                        for f in range(-rad,rad+1):
                            np.maximum.at(bg,((yy+d).clip(0,H-1),(xx+f).clip(0,W-1)),np.exp(-4*np.maximum(0,h)))
                if labels and i%2==0:
                    curve=bpy.data.curves.new(name,'FONT');curve.body=name;curve.size=.308
                    curve.align_x='CENTER';curve.align_y='CENTER';curve.space_character=1.045;curve.offset=.003
                    label=put('caption',curve);label.data.materials.append(ink)
                    label.location=((i+1)*cw-scale/2,((.5-(l+.901)/len(rows))*H*scale/W)/sin(t)-.27/tan(t),.27)
                    label.rotation_euler.x=pi/2-t
        shade=blur(bg,max(2,int(cwpx*.012)))*.47+blur(bg,max(4,int(cwpx*.045)))*.38
        arr=np.ones((H,W,4),np.float32)
        arr[:,:,:3]=np.array([.48,.464,.687])+np.linspace(.055,-.035,H)[:,None,None]
        arr[:,:,:3]*=(1-shade[:,:,None]*np.array([.87,.91,.66]))
        arr[:,:,:3]+=.035*np.cos(2*pi*(np.arange(H)[:,None,None]/H*len(rows)-.5))
        if labels:
            arr[H//len(rows)::H//len(rows),:,:3]*=.8
            arr[:,W//2:W//2+1,:3]*=.8
        img=bpy.data.images.new('Lavender',W,H,alpha=False,float_buffer=True)
        img.pixels.foreach_set(arr.ravel())
        ground=bpy.data.meshes.new('Ground')
        d=scale*.501;h=d*H/W/sin(t)
        ground.from_pydata([(-d,-h,0),(d,-h,0),(d,h,0),(-d,h,0)],[],[(0,1,2,3)])
        ground.uv_layers.new().data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],'f'))
        ground.materials.append(surface('Periwinkle',img));put('ground',ground)
        s.render.filepath=os.path.abspath(path)
        bpy.ops.render.render(write_still=True)
        for ob in created:bpy.data.objects.remove(ob,do_unlink=True)
    names=list(models)
    def grid(degs,frac=.86):
        return [[(name,d,frac) for name in names[j:j+4]] for d in degs for j in (0,4)]
    if 'review' in sys.argv:
        shoot('review.png',grid([0,180,90,-90]),1728,2688,10)
        shoot('game.png',grid([38,-142],.45),800,550,29)
    if 'detail' in sys.argv:
        shoot('detail.png',[[('snowman',d,.91) for d in (0,48,-70,172)],[('crates',d,.94) for d in (0,27,-85,165)]],2100,1090,10)
    s.cycles.samples=12
    views={'wall-low':(-20,142),'wall-high':(-19,148),'wall-corner':(-42,135),'wall-broken':(-21,150),
           'snowman':(17,149),'hay':(-26,122),'logs':(-19,137),'crates':(-18,142)}
    sheet=[]
    for j in (0,2,4,6):
        sheet.append([(name,d,.915 if name=='snowman' else .878) for name in names[j:j+2] for d in views[name]])
    shoot('out/sheet.png',sheet,1600,1520,17,True)
