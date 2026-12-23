"""Orthographic presentation. All figures use the final sRGB texture, flat shaded."""
from math import pi
import bpy,numpy as np
def build(scene,root,setup,render,poses,bind):
    width=1600;height=1700;ppm=500.
    centers=(216,600,988,1380)
    row1=987;row2=1617
    setup()
    scene.display.render_aa='32'
    objects=[]
    def label(caption,x,y,px,tracking=1.35):
        curve=bpy.data.curves.new(caption,'FONT')
        curve.body=caption
        curve.size=px/ppm
        curve.align_x='CENTER';curve.align_y='CENTER'
        curve.space_character=tracking
        obj=bpy.data.objects.new(caption,curve)
        scene.collection.objects.link(obj)
        obj.location=((x-800)/ppm,.85,(height/2-y)/ppm)
        obj.rotation_euler[0]=pi/2
        ink=bpy.data.materials.new('Caption')
        ink.diffuse_color=(.086,.106,.103,1.)
        curve.materials.append(ink)
        objects.append(obj)
    label('THE GENTLEMAN',800,44,33,1.36)
    arr=[]
    y,x=np.mgrid[:height,:width].astype(np.float32)
    v=np.exp(-((y-671)/708)**2)
    vignette=1-((x-800.)/800)**2
    page=np.array([214,208,197],dtype=np.float32)+(6*v+4*vignette)[...,None]
    page+=np.random.default_rng(306).normal(0,.84,(height,width,1)).astype(np.float32)
    page[1021:]-=[9,8,6]
    for i,c in enumerate(centers):
        for j in [0,1]:
            if j==0:
                pos=bind;size=1.;foot=row1;angle=[0,-90,180,-37][i]
                off=[-8,23,7,0][i]
            else:
                name=['stand','walk','turn','bow'][i]
                pos=poses[name];size=.611;foot=row2;angle=[26,-80,-16,-64][i]
                off=[0,18,0,28][i]
                label(name.upper(),c,1658,23,1.32)
            arr.append(((c+off-800)/ppm,(height/2-foot)/ppm,angle,np.array(pos)*size))
            spread=[106,114,109,115][i]*size
            if i==1 and j==1:spread=124
            dx=x-c;dy=y-foot
            shade=np.exp(-(dx/spread)**2-(dy/(9*size))**2)*31
            shade+=np.exp(-(dx/(spread*1.32))**2-(dy/(20*size))**2)*10
            shade+=np.exp(-(dx/(spread*.7))**2-(dy/(2.35*size))**2)*29
            page-=shade[...,None]
    def rule(y,left,right):
        page[y,left:right]=[150,133,102]
        page[y+3,left:right]=[180,161,134]
    for level,gap in ((42,188),(1020,17)):
        rule(level,54,800-gap)
        rule(level,800+gap,1546)
        for cx in ([800] if gap==17 else [628,972]):
            d=abs(y-level-1.5)+1.3*abs(x-cx+.5)
            page[d<7]=[142,116,78]
            page[d<3.7]=[209,199,172]
    bg=bpy.data.images.new('Stock',width,height,alpha=False)
    rgba=np.ones((height,width,4),np.float32);rgba[:,:,:3]=np.clip(page[::-1]/255,0.,1.)
    bg.pixels.foreach_set(rgba.ravel());bg.update()
    verts=[(a*width/ppm,2,b*height/ppm) for a,b in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
    mesh=bpy.data.meshes.new('Backdrop')
    mesh.from_pydata(verts,[],[(0,1,2,3)])
    coord=mesh.uv_layers.new()
    for loop,p in zip(coord.data,[(0,0),(1,0),(1,1),(0,1)]):loop.uv=p
    paper=bpy.data.materials.new('Paper')
    paper.use_nodes=True
    node=paper.node_tree.nodes.new('ShaderNodeTexImage');node.image=bg
    paper.node_tree.nodes.active=node
    mesh.materials.append(paper)
    plane=bpy.data.objects.new('Backdrop',mesh)
    scene.collection.objects.link(plane)
    objects.append(plane)
    render('out/sheet.png',width,height,max(width,height)/ppm,0,arr)
    for o in objects:bpy.data.objects.remove(o,do_unlink=True)
