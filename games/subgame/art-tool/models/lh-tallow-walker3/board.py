import bpy,math,numpy as np
def matte(name,rgb):
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    mat.diffuse_color=[(a/255.)**2.2 for a in rgb]+[1]
    return mat
def lettering(caption,x,y,height,spacing,mat,alignment='CENTER'):
    data=bpy.data.curves.new('typeset','FONT')
    data.body=caption
    data.align_x=alignment;data.align_y='CENTER'
    data.space_character=spacing
    data.offset=0.
    data.resolution_u=12
    data.size=height/.7/320
    obj=bpy.data.objects.new('Letters',data)
    bpy.context.scene.collection.objects.link(obj)
    obj.rotation_euler[0]=math.pi/2
    obj.location=((x-800)/320,-2,(600-y)/320)
    data.materials.append(mat)
def canvas(shadows):
    # Shared slate ground and soft contact ellipses. All meshes are unlit.
    h,w=1200,1600
    y,x=np.ogrid[0:h,0:w]
    def fade(v):return np.clip(v,0,1)
    def alpha(a,b,t):return a+(np.asarray(b)-a)*t[:,:,None]
    v=fade((y-6)/495)
    base=alpha(np.array([29.,39.,54.]),[60,77,92],v*(2-v))
    base=alpha(base,[48,64,78],fade((y-535)/228))
    base=alpha(base,[32,43,59],fade((y-768)/420))
    base=base*(1-.16*((x-800)/820)**2)[:,:,None]
    for x0,y0,r in shadows:
        sm=np.exp(-((x-x0)/(r*1.18))**2-((y-y0)/8)**2)
        contact=np.exp(-((x-x0)/(r*.73))**2-((y-y0)/3.3)**2)
        base*=1-(.37*sm+.41*contact)[:,:,None]
    for x0,x1,y0 in [(458,1092,32),(38,1562,769)]:
        base[y0:y0+1,x0:x1]=[143,129,101]
    base[769:771,40:1560]*=.88
    for x0,y0,size in [(800,769,5),(448,32,4),(1102,32,4)]:
        mask=abs(x-x0)+abs(y-y0)<=size
        base[mask]=[241,192,115]
    im=bpy.data.images.new('Slate',width=w,height=h,alpha=False)
    im.pixels.foreach_set(np.dstack([base[::-1]/255,np.ones((h,w))]).astype('f').ravel())
    mat=matte('Ground',[30,41,54])
    tree=mat.node_tree;node=tree.nodes.new('ShaderNodeTexImage');node.image=im
    tree.nodes.active=node
    bpy.ops.mesh.primitive_plane_add(size=2,location=(0,2,0),rotation=(math.pi/2,0,0))
    plane=bpy.context.object;plane.scale=(2.5,1.875,1)
    plane.data.materials.append(mat)
def render(loadfile,action,setup,draw,filepath):
    arm=loadfile(filepath)
    obs=[bpy.data.objects[k] for k in ('body','glow')]
    for m in bpy.data.materials:
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE':m.node_tree.nodes.active=n
    arm.data.pose_position='REST'
    shadows=[]
    def add(px,floor,ang,scale):
        deps=bpy.context.evaluated_depsgraph_get()
        objs=[]
        for ob in obs:
            o=bpy.data.objects.new('Study',bpy.data.meshes.new_from_object(ob.evaluated_get(deps)))
            bpy.context.scene.collection.objects.link(o)
            o.rotation_euler.z=math.radians(ang)
            o.scale=(scale/320,)*3
            objs.append(o)
        psi=math.radians(ang)
        co=np.array([v.co[:] for v in objs[0].data.vertices])
        x=(co[:,0]*math.cos(psi)-co[:,1]*math.sin(psi))*scale
        z=co[:,2]*scale
        shift=px-(x.min()+x.max())*.5
        for o in objs:o.location=((shift-800)/320,0,(600-floor-z.min())/320)
        feet=x[z<z.min()+.06*scale]+shift
        shadows.append(((feet.max()+feet.min())*.5,floor,(feet.max()-feet.min())*.5+23))
    for x,a in zip([256,589,921,1363],[0,-90,180,-39]):add(x,732,a,325)
    amber=matte('Amber',(255,202,120));ivory=matte('Ivory',(202,216,223))
    for i,(name,t,ang) in enumerate([('idle',15,4),('walk',10,-34),('attack',13,-11),('hit',6,22),('melt',13,-47),('rise',29,27)]):
        action(arm,name,t)
        x=148+261*i
        add(x,1131,ang,160)
        lettering(name.upper(),x,1166,14,1.3,amber)
    for ob in obs:ob.hide_render=True
    canvas(shadows)
    lettering("TALLOW WALKER   III",39,32,22,1.21,amber,'LEFT')
    lettering("3,196  TRIANGLES     /     1024²     /     UNLIT",1560,33,13,1.15,ivory,'RIGHT')
    s=setup(1600,1200,5,(0,0,0));s.display.shading.color_type='TEXTURE'
    s.display.render_aa='32'
    draw(s,'out/sheet')
