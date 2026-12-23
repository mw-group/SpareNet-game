"""Flat Workbench colour proofs, clipped at terrain level on the presentation sheet."""
import bpy,bmesh
from mathutils import Euler
from math import pi,radians
from paint import write, mix, bell, q
import numpy as np

W,H=1600,1370
P=200.
def proof(scene,cam,objs,folder,dest):
    for ob in objs.values(): ob.hide_render=True
    cam.data.ortho_scale=W/P
    scene.render.resolution_x=W*2
    scene.render.resolution_y=H*2
    tree,far,bank,grass=[objs['m4-'+n] for n in ['fir','fir-far','drift','tuft']]
    samples=[
        (tree, -9,9, 267,989,129),
        (tree, 143,12, 721,989,129),
        (far,-9,9, 1118,573,61),
        (far,143,12, 1391,573,61),
        (grass,1,13, 1112,954,397),
        (grass,183,18, 1402,954,397),
        (bank,12,17,423,1238,168),
        (bank,196,22,1185,1238,168)]
    temporary=[]
    for ob,a,e,x,z,r in samples:
        mesh=ob.data.copy()
        bm=bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],
            dist=.000001,plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True)
        bm.to_mesh(mesh);bm.free();mesh.update()
        cp=bpy.data.objects.new('View',mesh)
        scene.collection.objects.link(cp)
        cp.rotation_mode='ZXY'
        cp.rotation_euler=Euler((radians(e),0,radians(-a)),'ZXY')
        cp.location=((x-W/2)/P,0,(H/2-z)/P)
        cp.scale=(r/P,)*3
        temporary.append(cp)
    def paint_layer(label):
        scene.render.filepath=str(folder/(label+'.png'))
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(scene.render.filepath,check_existing=False)
        im.colorspace_settings.name='Non-Color'
        pixels=np.empty(len(im.pixels),np.float32)
        im.pixels.foreach_get(pixels)
        pixels=pixels.reshape(H*2,W*2,4)[::-1]
        bpy.data.images.remove(im)
        for ob in temporary: bpy.data.objects.remove(ob,do_unlink=True)
        temporary.clear()
        return pixels
    art=paint_layer('art')
    def typeset(s,x,y,size,space=1.0,right=False):
        shape=bpy.data.curves.new('Label',type='FONT')
        shape.body=s
        shape.align_x='RIGHT' if right else 'LEFT'
        shape.space_character=space
        shape.size=size/P
        shape.resolution_u=12
        ob=bpy.data.objects.new('Lettering',shape)
        scene.collection.objects.link(ob)
        ob.rotation_euler.x=pi/2
        ob.location=((x-W/2)/P,0,(H/2-y)/P)
        temporary.append(ob)
    typeset('The High Pass',53,74,61)
    typeset('W I N T E R   P L A N T S',516,71,22)
    typeset('UNLIT     /     SHARED  512 × 512  ATLAS',1544,69,23,1.065,True)
    for name,x,y,end in [
      ('m4-fir',55,156,898),
      ('m4-fir-far',986,156,1544),
      ('m4-tuft',986,682,1544),
      ('m4-drift',55,1096,1544)]:
        count=len(objs[name].data.polygons)
        typeset(name,x,y,37)
        typeset(str(count)+'  TRIANGLES',end,y-2,20,1.12,True)
    alpha=paint_layer('type')[:,:,3].reshape(H,2,W,2).mean(axis=(1,3))
    y,x=np.mgrid[:H,:W].astype('f')
    rgb=np.full((H,W,3),[237,221,199],dtype='f')
    rgb+=q(bell(x,657,1068)*bell(y,354,1076))*[10,11,14]
    rgb+=q(np.random.default_rng(318).normal(0,.83,(H,W)))
    blue=[38,61,81]
    red=[146,72,44]
    line=[198,170,141]
    for y0,x0,x1 in [(103,55,1544),(632,985,1544),(1045,55,1544)]:
        rgb[y0:y0+2,x0:x1]=line
        rgb[y0-1:y0+3,x0:x0+66]=red
    rgb[132:1013,940:942]=line
    letters=np.full_like(rgb,blue)
    letters[129:165,668:908]=red
    letters[129:165,1338:]=red
    letters[646:696,1338:]=red
    letters[1062:1112,1338:]=red
    rgb=mix(rgb,letters,alpha)
    # Neutral contact ellipses are printed on the sheet only.
    for ob,a,e,cx,cy,r in samples:
        rx,ry,dx=[(1.31,.208,.117),(.31,.069,.012),(1.85,.39,.0)][0 if ob in [tree,far] else 1 if ob==grass else 2]
        if ob==bank:ry+=.23
        x0=max(0,int(cx-1.55*rx*r));x1=min(W,int(cx+1.55*rx*r))
        y0=max(0,int(cy-1.66*ry*r));y1=min(H,int(cy+1.66*ry*r))
        tile=rgb[y0:y1,x0:x1]
        u=(x[y0:y1,x0:x1]-cx)/r;v=(y[y0:y1,x0:x1]-cy)/r
        if ob==bank:
            v=v-u*np.sin(radians(a))*np.sin(radians(e))*np.sign(np.cos(radians(a)))
        soft=np.exp(-((u-dx)/rx)**2*1.6-(v/ry)**2*1.8)
        contact=np.exp(-((u/((.436 if ob in [tree,far] else rx*.82)))**2+(v/(ry*.5))**2)*1.36)
        tile[:]=mix(tile,[82,76,99],.236*soft+.49*contact)
    # Downsample the printed art at 2x. PNG is straight-alpha.
    m=art[:,:,3:4]
    matte=m.reshape(H,2,W,2,1).mean(axis=(1,3))
    fg=(art[:,:,:3]*m).reshape(H,2,W,2,3).mean(axis=(1,3))
    rgb=rgb*(1-matte)+fg*255
    write(rgb,dest)
    for ob in objs.values():ob.hide_render=False
