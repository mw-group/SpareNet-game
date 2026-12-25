# Makes only out/m4-fir-far.glb, after make.py. Lay it at tmp/far/revision/make.py of the set's build folder (its paths count from there).
"""Run node blender.mjs tmp/far/revision/make.py from the project directory.
Pass 'deliver' to update the single far GLB once the working file is approved.
The original generator, accepted assets and atlas stay untouched.
"""
from pathlib import Path
import math, json, struct, hashlib, sys
import numpy as np

work=Path(__file__).resolve().parent
root=work.parents[2]
out=root/'out'
sys.dont_write_bytecode=True
sys.path.insert(0,str(root))
from check import read,parts

def getmesh(path):
    doc,acc,data=read(path)
    prim=doc['meshes'][0]['primitives'][0]
    a=prim['attributes']
    p=acc(a['POSITION'])[:,[0,2,1]]*[1.,-1.,1.]
    f=acc(prim['indices']).reshape(-1,3)
    t=acc(a['TEXCOORD_0'])*512.
    return (p,f,t[f]),data(doc['images'][0]['bufferView']),doc

def sculpt(near):
    verts,faces,t=near
    # The four low rows of the near fir's painted hems, in atlas pixels.
    def measured(row):
        return np.unique(verts[faces][np.isclose(t[:,:,1],row)],axis=0)
    rims=list(map(measured,[98.4,212,313.92,408.73]))
    assert list(map(len,rims))==[12,10,9,7]
    # Six supports per layer fitted from the outer snow shoulder AND hem
    # (a six-sided section needs more reach at its corners than the original).
    # Heights and uneven lengths follow the corresponding branch groups.
    loops=[
      [[0.012,1.608,0.835],[-1.283,0.739,0.958],[-1.354,-0.865,0.821],[0.068,-1.648,1.089],[1.358,-0.882,0.887],[1.198,0.948,0.829]],
      [[-0.036,1.393,2.169],[-1.184,0.67,1.975],[-1.045,-0.667,2.12],[-0.119,-1.349,2.004],[0.995,-0.693,2.01],[1.075,0.677,2.078]],
      [[0.015,1.068,3.207],[-0.842,0.516,3.217],[-0.838,-0.431,3.379],[-0.004,-1.146,3.287],[0.946,-0.502,3.275],[0.969,0.444,3.231]],
      [[0.012,0.677,4.387],[-0.574,0.417,4.53],[-0.785,-0.256,4.35],[-0.133,-0.852,4.575],[0.558,-0.353,4.368],[0.445,0.432,4.518]]]
    crown=verts[verts[:,2]>6.2]
    high=crown[crown[:,2].argmax()]
    peaks=[[-0.101,0.051,4.676],[0.002,0.008,5.143],[-0.068,0.028,5.584],high]
    p=[];f=[];uv=[]
    # These wedges are mirrored exactly across the two halves of the tree.
    # That gives the boughs enough pixels for a rounded edge at the switch.
    maps=[
       ([[483,468.55],[465,468.36],[449,469.5],[465,468.36],[483,468.55],[506,469.6]],[485,392.75]),
       ([[388.567,471.71],[417.445,469.38],[427.85,466.46],[417.445,469.38],[388.567,471.71],[377.399,469.31]],[398,407.76]),
       ([[452,415],[432,412.65],[417,416.7],[432,412.65],[452,415],[462,416.95]],[448,364]),
       ([[395,389.05],[407,386.75],[423,388.7],[407,386.75],[395,389.05],[376,389.05]],[411,346])]
    for j,ring in enumerate(rims):
        centre=ring.mean(0)
        radius=np.linalg.norm(ring[:,:2]-centre[:2],axis=1).mean()
        print('near rim',j+1,centre.round(5),'mean radius',round(radius,5))
        assert np.linalg.norm(np.mean(loops[j],axis=0)-centre)<.105
        start=len(p)
        p.extend(loops[j]);p.append(peaks[j])
        hem,top=maps[j]
        for i in range(6):
            k=(i+1)%6
            f.append([start+i,start+k,start+6])
            uv.append([hem[i],hem[k],top])
    # Two snow lips roll off the high point, one extending into the hook.
    # Terminate them on the upper cone, just above the painted needles.
    p.extend([[-0.304,0.088,5.783],[0.315,-0.194,5.875],measured(340)[0],crown[crown[:,0].argmax()]])
    for x,y,h,b in [(22,21,.17,.055),(23,24,.19,.051),(24,25,.32,.3),(26,25,.24,.275)]:
        q=np.array(p[x])*(1-b)+np.array(p[y])*b
        p.append(q*(1-h)+high*h)
    f.extend([[32,28,27],[28,33,27],[34,29,27],[29,35,27],[29,30,31],[29,31,27]])
    uv.extend([[[376,360],[381,356],[380,342]],[[381,356],[386,360],[380,342]],
               [[501,368],[482,365],[486,344]],[[482,365],[501,368],[486,344]],
               [[482,365],[469,364],[467,349]],[[482,365],[467,349],[486,344]]])
    # Lid and four tapered bark panels. The top of the bark meets the central
    # triangle of the lid precisely, without a second cap or any buried faces.
    lid=[[0,2,1],[0,4,2],[2,4,3],[4,0,5]]
    f.extend(lid)
    uv.extend(np.array(p)[lid][:,:,:2]*[1.35,1.1]+[438.35,471.4])
    foot=[[-0.11,0.387],[-0.348,-0.241],[0.191,-0.362],[0.399,0.15]]
    neck=np.array([[-0.068,0.229],[-0.19,-0.144],[0.134,-0.206],[0.185,0.114]])
    # Solve on the actual float32 lid. Round down by one float step so
    # the top edges stay on the trunk side after glTF quantisation.
    a,b,c=np.asarray(p,dtype='f')[lid[1]].astype(float)
    n=np.cross(b-a,c-a)
    z=a[2]-(neck.astype('f').astype(float)-a[:2])@n[:2]/n[2]
    z=np.nextafter(z.astype('f'),np.float32(-np.inf))
    p.extend([[x,y,verts[:,2].min()] for x,y in foot])
    p.extend(np.column_stack([neck,z]))
    for j in range(4):
        i=36+j;k=36+(j+1)%4
        f.extend([[i,k,k+4],[k+4,i+4,i]])
        x=376+32.5*j;y=x+32.5
        uv.extend([[[x,500.1],[y,500.1],[y,481.6]],[[y,481.6],[x,481.6],[x,500.1]]])
    return np.array(p),np.array(f),np.array(uv)

def build():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    near,jpg,source=getmesh(out/'m4-fir.glb')
    previous,oldjpg,_=getmesh(work.parent/'original.glb')
    assert jpg==oldjpg and hashlib.sha256(jpg).hexdigest()=='b81ea56830a12e3fbc9eb1b7700487fd2a2b56a330ea5e78c946a692138d47c5'
    path=root/'tmp/pass.jpg'
    if not path.is_file() or path.read_bytes()!=jpg:
        path=work/'shared.jpg';path.write_bytes(jpg)
    mat=bpy.data.materials.new('set')
    if not mat.use_nodes:mat.use_nodes=True
    nt=mat.node_tree
    tex=nt.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(path))
    nt.links.new(tex.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color'])
    nt.nodes.active=tex
    def mesh(name,g):
        p,f,uv=g
        me=bpy.data.meshes.new(name)
        me.from_pydata(p.tolist(),[],f.tolist())
        me.update()
        layer=me.uv_layers.new()
        layer.data.foreach_set('uv',(uv.reshape(-1,2)/[512,-512]+[0,1]).astype('f').ravel())
        for poly in me.polygons:poly.use_smooth=True
        me.materials.append(mat)
        return me
    geom=sculpt(near)
    far=mesh('hard',geom)
    obj=bpy.data.objects.new('hard',far)
    scene.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    dest=work/'m4-fir-far.glb'
    bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',use_selection=True,
          export_animations=False,export_cameras=False,export_apply=True,export_yup=True,
          export_image_format='AUTO',export_texcoords=True,export_normals=True,export_materials='EXPORT')
    raw=dest.read_bytes()
    end=20+struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:end])
    doc['materials']=source['materials']
    doc['images'][0]['name']='pass'
    for key in ['extensionsUsed','extensionsRequired']:doc.pop(key,None)
    j=json.dumps(doc,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    dest.write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(j)+len(raw)-end,len(j),b'JSON')+j+raw[end:])
    result,jpg2,d=getmesh(dest)
    assert jpg==jpg2 and d['nodes']==[{'mesh':0,'name':'hard'}] and d['meshes'][0]['name']=='hard'
    assert len(result[1])==42
    pp,inv=np.unique(result[0],axis=0,return_inverse=True)
    assert parts(inv.reshape(-1)[result[1]])==5
    assert np.max(abs(np.ptp(pp,axis=0)/np.ptp(near[0],axis=0)-1))<.05
    bpy.data.objects.remove(obj,do_unlink=True)
    # Flat, unlit turntable contact sheets from the actual exported triangles.
    meshes=[mesh(name,g) for name,g in [('near',near),('old',previous),('far',result)]]
    scene.render.engine='BLENDER_WORKBENCH'
    scene.view_settings.view_transform='Standard'
    sh=scene.display.shading
    sh.light='FLAT';sh.color_type='TEXTURE'
    sh.show_specular_highlight=sh.show_shadows=sh.show_cavity=False
    sh.show_object_outline=sh.show_backface_culling=False
    scene.display.render_aa='16'
    scene.render.film_transparent=True
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.resolution_percentage=100
    cam=bpy.data.objects.new('Proof',bpy.data.cameras.new('Proof'))
    cam.data.clip_end=180
    scene.collection.objects.link(cam);scene.camera=cam
    def capture(name,width,height,rows,angles,perspective=False):
        inst=[]
        for j,k in enumerate(rows):
            for i,ang in enumerate(angles):
                o=bpy.data.objects.new('View',meshes[k])
                scene.collection.objects.link(o)
                o.rotation_euler[2]=-math.radians(ang)
                o.location=((i-(len(angles)-1)/2)*3.55,0.,((len(rows)-1)/2-j)*7.15)
                inst.append(o)
        cam.location=(0,-60,1.65 if perspective else 3)
        cam.rotation_euler=(math.pi/2+(math.atan(1.43/60) if perspective else 0),0,0)
        cam.data.type='PERSP' if perspective else 'ORTHO'
        cam.data.ortho_scale=len(angles)*3.55
        cam.data.lens=36*(540/math.tan(math.radians(27.5)))/width
        scene.render.resolution_x=width;scene.render.resolution_y=height
        scene.render.filepath=str(work/(name+'.png'))
        bpy.ops.render.render(write_still=True)
        for o in inst:bpy.data.objects.remove(o,do_unlink=True)
    capture('blender',1800,914,[0,2],range(0,360,45))
    capture('pass60',512,390,[0,1,2],range(0,360,45),True)
    if '--' in sys.argv and 'deliver' in sys.argv[sys.argv.index('--')+1:]:
        (out/dest.name).write_bytes(dest.read_bytes())
    print('42 triangles, 5 shells, identical atlas',hashlib.sha256(jpg2).hexdigest())
if __name__=='__main__':build()
