"""Emission-only proof stages, kept outside the exported scenes."""
from math import atan,tan
from mathutils import Euler
ink=material('Ink','302d2a')
rule=material('Ruling','bfb8a9')
caption=material('Chalk','e8e3d7')
background=material('Stock','e8e3d7')
silhouette=material('Scale','201e1e')
def flat(pts,mat,tag='Stage'):
    return place(mesh(pts,[tuple(range(len(pts)))],None,mat,tag))
def bar(x,y,w,h,mat,z=0):
    return flat([(x,y,z),(x+w,y,z),(x+w,y+h,z),(x,y+h,z)],mat)
def label(msg,x,y,size,col,align='CENTER',space=1.08,z=0):
    text=bpy.data.curves.new('Caption','FONT')
    text.body=msg;text.align_x=align;text.align_y='CENTER'
    text.size=size;text.space_character=space
    text.materials.append(col)
    ob=place(text)
    ob.location=(x,y,z)
    return ob
def plate():
    clear()
    w,h=1600,1170
    cam=camera(w,h);cam.data.type='ORTHO';cam.data.ortho_scale=w
    cam.location.z=2000
    bar(-800,-h/2,1600,h,background,-1000)
    views=[(-23,27,143,33),(7,27,193,12),(-26,21,152,19),(19,32,153,49),(-9,22,157,39),(-24,26,134,26)]
    for i,m in enumerate(models[:6]):
        cx=-392+784*(i%2)
        cy=397-(i//2)*381
        a,e,b,f=views[i]
        for offset,j,k in [(-187,a,e),(187,b,f)]:
            show(m,cx+offset,cy+12,343,287,j,k)
        y=cy-164
        wid=11.5*len(m.name)*.5+29
        label(m.name,cx,y,26,ink,space=1.08)
        for x in (cx-358,cx+wid):bar(x,y-1,358-wid,1.4,rule,-400)
    render(temp/'plate.png',14)
# The scale figure is a simple featureless clothed silhouette, 1.80 m high.
# It and the studio floors only appear on the sheet.
def person():
    def solid(cx,y,outline):
        flat([(cx+x,y,z) for x,z in outline],silhouette,'Scale figure')
    solid(-4.5,0,[
    (-.108,1.65),(-.118,1.704),(-.088,1.768),(-.048,1.794),(-.026,1.787),(.019,1.8),(.088,1.762),(.113,1.717),
    (.099,1.65),(.072,1.604),(.073,1.562),(.114,1.555),(.136,1.542),(.209,1.506),(.247,1.453),(.256,1.38),(.297,1.242),
    (.287,1.212),(.3,1.121),(.304,1.032),(.321,.981),(.317,.908),(.295,.895),(.265,.913),(.25,.982),(.243,1.035),
    (.203,1.161),(.205,1.206),(.171,1.30),(.149,1.201),(.135,1.121),(.16,1.094),(.166,1.023),(.197,.956),
    (.207,.834),(.225,.769),(.216,.695),(.208,.721),(.193,.646),(.182,.579),(.192,.519),(.192,.479),(.203,.471),
    (.193,.404),(.207,.363),(.192,.26),(.188,.159),(.207,.091),(.255,.051),(.259,.013),(.239,0),(.113,0),(.104,.018),
    (.102,.103),(.082,.19),(.067,.302),(.061,.421),(.048,.48),(.059,.525),(.006,.77),(-.022,.759),(-.074,.532),
    (-.062,.497),(-.076,.432),(-.058,.389),(-.081,.293),(-.097,.105),(-.107,.035),(-.116,.003),(-.23,0),(-.24,.033),
    (-.184,.09),(-.186,.18),(-.207,.309),(-.195,.385),(-.209,.453),(-.179,.532),(-.195,.66),(-.242,.685),(-.197,.91),
    (-.175,.971),(-.156,1.092),(-.133,1.123),(-.16,1.227),(-.189,1.306),(-.207,1.186),(-.222,1.154),(-.25,1.043),
    (-.252,.965),(-.283,.923),(-.307,.929),(-.323,.977),(-.31,1.044),(-.309,1.18),(-.301,1.232),(-.273,1.351),(-.26,1.428),
    (-.214,1.501),(-.118,1.55),(-.123,1.59),(-.084,1.594)])
def deck(wood):
    # The far ground spans the full camera frustum at grazing angles.
    flat([(-900,-10,-.003),(900,-10,-.003),(900,3000,-.003),(-900,3000,-.003)],
         material('Distance','514e4c' if wood else '908e8c'))
    # Restrict AO to the floor shader. Each pick-up is pure JPEG emission.
    mat=material('Dark planks' if wood else 'Middle grey')
    n=mat.node_tree.nodes;link=mat.node_tree.links.new
    em=n.get('Emission')
    pic=n.get('Image Texture')
    tint=n.new('ShaderNodeMixRGB')
    tint.inputs[0].default_value=.24 if wood else .135
    tint.inputs[1].default_value=(*rgb('343231' if wood else '8d8b88'),1)
    link(pic.outputs[0],tint.inputs[2])
    oc=n.new('ShaderNodeAmbientOcclusion')
    oc.samples=4
    oc.inputs['Distance'].default_value=.23
    link(tint.outputs[0],oc.inputs['Color'])
    link(oc.outputs[0],em.inputs[0])
    pts=[];tri=[];uv=[]
    def tile(x,y,sizeX,sizeY,box):
        j=len(pts);pts.extend([(x,y,-.001),(x+sizeX,y,-.001),(x+sizeX,y+sizeY,-.001),(x,y+sizeY,-.001)])
        u,v1,r,b=box
        tri.extend([(j,j+1,j+2),(j,j+2,j+3)])
        if wood:uv.extend([[(u,v1),(u,b),(r,b)],[(u,v1),(r,b),(r,v1)]])
        else:uv.extend([[(u,b),(r,b),(r,v1)],[(u,b),(r,v1),(u,v1)]])
    for j in range(-14,200):
        for i in range(-17,17):
            ix=(i*13+j*37)%83
            tile(i*2.9+(j%3)*.91,j*.64-.19,2.9,.64,
                 (6+ix,650,132+ix,888) if wood else (328,191,537,277))
    place(mesh(pts,tri,uv,mat,'Floor'))
def street(d,wood,samples):
    clear()
    if scene.world.node_tree:
        bg=next((n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND'),None)
        if bg:bg.inputs[0].default_value=(*rgb('514e4c' if wood else '908e8c'),1)
    w=1600;h=398 if d==4 else 280
    cam=camera(w,h)
    cam.location=(0,-d,2)
    cam.rotation_euler=(pi/2,0,0)
    cam.data.sensor_width=36;cam.data.sensor_fit='HORIZONTAL'
    cam.data.lens=13.25 if d==4 else 25.0
    cam.data.shift_y=-.096 if d==4 else -.061
    for i,m in enumerate(models[6:] if d==12 else models[:6]):
        ob=place(m.mesh);ob.location.x=(i-2)*1.5
    person();deck(wood)
    # Camera-space caption.
    factor=.5*36/cam.data.lens/w
    def overlay(ob):
        ob.parent=cam
        ob.scale=(factor,factor,factor)
        ob.location=v(ob.location.x*factor,(ob.location.y+1600*cam.data.shift_y)*factor,-.5+ob.location.z*.0001)
    overlay(bar(-800,h/2-39,1600,39,ink))
    overlay(label(('04 m     /     stone' if not wood else '04 m     /     planks') if d==4 else
                ('12 m     /     stone' if not wood else '12 m     /     planks'),-756,h/2-20,21,caption,'LEFT',1.09,1))
    overlay(label('1.80 m     /     1.50 m centres' if d==4 else 'far',756,h/2-20,20,caption,'RIGHT',1.09,1))
    render(temp/('%s-%s.png'%(d,int(wood))),samples)
def stack(paths,dest):
    # Stitch rendered rows in linear space, without resampling.
    rows=[]
    for p in paths:
        im=bpy.data.images.load(str(p),check_existing=False)
        w,h=im.size
        px=np.empty(w*h*4,np.float32);im.pixels.foreach_get(px)
        # The byte PNG buffers report encoded RGB values.
        if not im.is_float:px=np.where(px<.04045,px/12.92,((px+.055)/1.055)**2.4)
        rows.append(px.reshape(h,w,4))
        bpy.data.images.remove(im)
    bitmap=np.ascontiguousarray(np.concatenate(rows[::-1],axis=0))
    im=bpy.data.images.new('Sheet',width=w,height=len(bitmap),alpha=True,float_buffer=True)
    im.pixels.foreach_set(bitmap.ravel())
    im.save_render(str(dest),scene=scene)
if mode!='distance':plate()
for d in (4,12):
    for wood in (False,True):street(d,wood,5 if mode=='distance' else 14)
paths=[temp/('%s-%s.png'%(d,j)) for d in (4,12) for j in range(2)]
if mode=='distance':stack(paths,temp/'range.png')
else:stack([temp/'plate.png']+paths,out/'sheet.png')
