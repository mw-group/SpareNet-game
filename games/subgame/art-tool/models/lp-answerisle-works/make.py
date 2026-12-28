"""Rebuild the island props in Blender 5.1 with node blender.mjs make.py -- audit.
Use -- refs to render the source GLBs only. Use -- fast to skip previews.
All meshes use Blender Z up until the final glTF axis conversion.
"""
import bpy, sys, os, math, struct, json
from pathlib import Path
from mathutils import Vector, Matrix
import numpy as np
from math import *
root=Path(__file__).resolve().parent
os.chdir(root)
Path("tmp").mkdir(exist_ok=True)
Path("out").mkdir(exist_ok=True)
sys.path.insert(0,str(root))
names=['bell','bench','board','lamp','pump','vane','well0','well1','cloud']
limits=[1100,510,350,350,760,400,610,1400,550]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def glb(path):
    b=Path(path).read_bytes()
    l=struct.unpack_from('<I',b,12)[0]
    j=json.loads(b[20:20+l])
    def data(i):
        v=j['bufferViews'][i];off=v.get('byteOffset',0)+28+l
        return b[off:off+v['byteLength']]
    def acc(i):
        a=j['accessors'][i]
        ar=np.frombuffer(data(a['bufferView']),{5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
        if a.get('normalized'): ar=ar.astype(float)/np.iinfo(ar.dtype).max
        return ar
    return j,acc,data
def loadgeo(path):
    j,acc,data=glb(path)
    out=[]
    for n in j['nodes']:
        m=j['meshes'][n['mesh']]
        for p in m['primitives']:
            a=p['attributes']
            xyz=acc(a['POSITION'])[:,[0,2,1]]*[1,-1,1]
            out.append((n['name'],j['materials'][p['material']]['name'],xyz,acc(p['indices']).reshape(-1,3),acc(a['COLOR_0']) if 'COLOR_0' in a else acc(a['TEXCOORD_0'])))
    return out
def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def meshobj(n,points,faces):
    me=bpy.data.meshes.new(n)
    me.from_pydata(points,[],faces)
    me.update()
    ob=bpy.data.objects.new(n,me)
    bpy.context.collection.objects.link(ob)
    return ob
def rendergrid(inputs,angles,cols,w,h,file,ref=False,scale=0.9):
    clean()
    scene=bpy.context.scene
    scene.render.engine='BLENDER_WORKBENCH'
    sh=scene.display.shading
    sh.light='FLAT'
    sh.show_backface_culling=not ref
    sh.color_type='VERTEX' if ref else 'TEXTURE'
    sh.show_object_outline=sh.show_cavity=sh.show_shadows=sh.show_specular_highlight=False
    scene.view_settings.view_transform='Standard'
    scene.render.film_transparent=True
    scene.display.render_aa='16'
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    if not ref:
        im=bpy.data.images.load(str(root/'tmp/atlas.jpg'))
        mat=bpy.data.materials.new('atlas');mat.use_nodes=True
        nodes=mat.node_tree.nodes;tex=nodes.new('ShaderNodeTexImage');tex.image=im;nodes.active=tex
        mat.node_tree.links.new(tex.outputs[0],nodes.get('Principled BSDF').inputs[0])
    rows=ceil(len(inputs)/cols)
    W=w*cols*len(angles);H=h*rows
    sheet=file=='sheet.png'
    if sheet:
        import present
        W=1600;H=1254
        fields=[]
    scene.render.resolution_x=W;scene.render.resolution_y=H;scene.render.resolution_percentage=100
    for i,name in enumerate(inputs):
        if name=='assembled':
            objs=loadgeo('out/pump.glb')
            for n,m,vs,fs,col in loadgeo('out/vane.glb'):
                objs.append((n,m,vs+[0,-.36005859,3.30],fs,col))
        else:objs=loadgeo(('refs/' if ref else 'out/')+name+'.glb')
        xyz=np.vstack([o[2] for o in objs])
        places=[]
        for a,e in angles:
            R=Matrix.Rotation(radians(e),3,'X') @ Matrix.Rotation(radians(-a),3,'Z')
            pts=xyz@np.array(R).T
            mn=pts.min(0);mx=pts.max(0)
            size=min(w/(mx-mn)[0],h/(mx-mn)[2])
            places.append((R,(mx+mn)/2,size))
        for k,(R,c,_) in enumerate(places):
            s=min(p[2] for p in places)*scale
            x=(i%cols*len(angles)+k+.5)*w-W/2
            z=H/2-(i//cols+.5)*h
            if sheet:
                if not k:layout=present.pos(i,name,xyz,W,H,fields)
                R,c,s,x,z=layout[k]
            if file=='distance.png':
                s=102 if k==0 else 51
            for n,m,vs,fs,col in objs:
                ob=meshobj(n,((vs@np.array(R).T-c)*s+np.array([x,0,z]))/100,fs.tolist())
                me=ob.data
                if ref:
                    at=me.color_attributes.new(name='color',type='FLOAT_COLOR',domain='POINT')
                    for v,t in zip(at.data,col): v.color=(*t[:3],1)
                    me.color_attributes.active_color=at
                else:
                    layer=me.uv_layers.new()
                    for loop in me.loops:
                        u,v=col[loop.vertex_index];layer.data[loop.index].uv=(u,1-v)
                    me.materials.append(mat)
    if sheet:present.plane(meshobj,W,H,fields)
    bpy.ops.object.camera_add(location=(0,-100,0),rotation=(pi/2,0,0))
    cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=max(W,H)/100;cam.data.clip_end=250;scene.camera=cam
    scene.render.filepath=str(root/('out' if sheet else 'tmp')/file)
    bpy.ops.render.render(write_still=True)
def run():
    if 'refs' in args:
        rendergrid(names,[(22,20),(150,30)],3,280,336,'reference.png',True)
        return
    import paint as P
    import models as M
    import audit
    clean()
    P.paint()
    # Always rebuild the whole set. The cloud writes its normal bake to the
    # same atlas as the eight props. View selection only affects previews.
    assets={}
    for name,limit in zip(names,limits):
        geo=M.build(name,loadgeo('refs/'+name+'.glb'),meshobj)
        assets[name]=geo
        triangles=sum(len(a[-1])//3 for a in geo)
        print(name,triangles,'/',limit)
        assert triangles<=limit
    P.save()
    if 'paint' in args:return
    for name,geo in assets.items():M.write(name,geo)
    if 'audit' in args:
        for name in names:audit.check(name,loadgeo('out/'+name+'.glb'))
    audit.report(glb,loadgeo,names,limits,P.regions)
    if 'fast' in args:return
    selected=[n for n in names if n in args]
    if selected:
        rendergrid(selected,[(0,0),(43,24),(168,18),(-90,0)],1,360,334,'review.png')
    rendergrid(['assembled'],[(0,6),(36,25),(90,3)],1,400,660,'assembled.png')
    rendergrid(names,[(20,18),(152,23)],3,256,340,'sheet.png')
    rendergrid(names,[(28,38),(-128,37)],3,322,360,'distance.png')
    rendergrid(names,[(0,0),(90,0),(180,0),(-90,0),(40,27)],1,274,260,'turn.png')

if __name__=='__main__':
    run()
