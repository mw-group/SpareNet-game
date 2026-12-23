"""Camera-ready, unlit model board. Artwork is pulled from the packed mesh data."""
import bpy, bmesh
import numpy as np
from mathutils import Matrix
from math import cos,sin,pi
from atelier import color
def board(sc,meshes,link,draw,proof):
    ground={};contacts={}
    for name,b in meshes.items():
        # The in-game preview stops at the terrain plane. Keep the source skirts intact.
        c=b.copy()
        geo=bmesh.new()
        geo.from_mesh(c)
        bmesh.ops.bisect_plane(geo,geom=list(geo.verts)+list(geo.edges)+list(geo.faces),plane_co=(0,0,0),plane_no=(0,0,1),dist=.000001,clear_inner=True)
        geo.to_mesh(c);geo.free();ground[name]=c
        rim=np.array([v.co[:] for v in c.vertices if abs(v.co.z)<1.e-4])
        contacts[name]=([rim[rim[:,0]<0],rim[rim[:,0]>0]] if name.startswith('root-a') else [rim])
    def solid(code):
        mat=bpy.data.materials.new('paper')
        mat.use_nodes=True;t=mat.node_tree;t.nodes.clear()
        em=t.nodes.new('ShaderNodeEmission');out=t.nodes.new('ShaderNodeOutputMaterial')
        em.inputs[0].default_value=(*((color(code)/255)**2.2),1)
        t.links.new(em.outputs[0],out.inputs[0]);return mat
    ink=solid('472838');wine=solid('9c4144');clay=solid('925e55');rule=solid('d7b699')
    def label(x,y,msg,size,mat=ink,spacing=1.0,align='LEFT'):
        c=bpy.data.curves.new('legend','FONT');c.body=msg;c.align_x=align
        c.size=size;c.space_character=spacing;c.resolution_u=8
        c.materials.append(mat);o=link(c);o.location=(x,-y,708)
    def bar(x,y,w,h,mat):
        b=bpy.data.meshes.new('ruling')
        b.from_pydata([(x,-y,620),(x+w,-y,620),(x+w,-y-h,620),(x,-y-h,620)],[],[[0,1,2,3]])
        b.materials.append(mat);link(b)
    # Soft painted contact on the proofing paper, never exported.
    shadow=bpy.data.materials.new('contact');shadow.use_nodes=True
    t=shadow.node_tree;t.nodes.clear()
    uv=t.nodes.new('ShaderNodeTexCoord')
    dist=t.nodes.new('ShaderNodeVectorMath');dist.operation='DISTANCE';dist.inputs[1].default_value=(.50,.50,.5)
    t.links.new(uv.outputs[0],dist.inputs[0])
    shade=t.nodes.new('ShaderNodeValToRGB');cr=shade.color_ramp;cr.interpolation='EASE'
    cr.elements[0].color=(.52,.32,.28,1);cr.elements[1].position=.498
    bg=(.988,.914,.79,1);cr.elements[1].color=bg
    cr.elements.new(.31).color=(.909,.792,.662,1)
    t.links.new(dist.outputs['Value'],shade.inputs[0])
    em=t.nodes.new('ShaderNodeEmission');out=t.nodes.new('ShaderNodeOutputMaterial')
    t.links.new(shade.outputs[0],em.inputs[0]);t.links.new(em.outputs[0],out.inputs[0])
    pad=bpy.data.meshes.new('shadow');pad.from_pydata([(-1,-1,-.01),(1,-1,.01),(1,1,.01),(-1,1,-.01)],[],[(0,1,2,3)])
    pad.materials.append(shadow)
    # Generated Z is undefined on zero-thickness planes, use the flat UV plane
    dist.inputs[1].default_value=(.5,.5,0)
    lay=pad.uv_layers.new();lay.data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],'f'))
    t.links.new(uv.outputs['UV'],dist.inputs[0])
    def place(name,x,y,w,h,az,el,scale=None,shadows=True):
        obj=link(ground[name]);az,el=np.radians([az,el])
        right=np.array([cos(az),sin(az),0]);back=np.array([sin(az)*cos(el),-cos(az)*cos(el),sin(el)])
        R=np.array([right,np.cross(back,right),back])
        q=np.array([v.co[:] for v in obj.data.vertices]);p=q@R.T
        if scale is None:scale=min(w/np.ptp(p[:,0]),h/np.ptp(p[:,1]))
        a=np.eye(4);a[:3,:3]=R*scale
        tr=np.array([x,-y,0])-(p.max(0)+p.min(0))*.5*scale
        a[:3,3]=tr;obj.matrix_world=Matrix(a)
        for i,r in enumerate(contacts[name] if shadows else []):
            c=r@R.T*scale+tr
            o=link(pad)
            o.location=(*((c[:,:2].max(0)+c[:,:2].min(0))/2),-541-i)
            o.scale=(min(w*.53,max(.104*w,.87*np.ptp(c[:,0]))),min(h*.079,max(.036*h,.804*np.ptp(c[:,1]))),1)
    if proof:
        for j,angle in enumerate([2,49,138]):
            x=0
            for name,width in [('root-a',217),('root-b',125),('root-c',152),('tree',115)]:
                for lod in ['', '-far']:
                    place(name+lod,x+width/2,83+145*j,width,146,angle,4,scale=14.2,shadows=False)
                    x+=width
        draw('tmp/range.png',1218,448)
    label(48,76,'Heart of the Brambles',65,ink)
    label(1550,51,'VALLEY POST     /     LAND  05',22,wine,1.14,'RIGHT')
    label(1550,83,'UNLIT     /     SHARED 1024 PX ATLAS',18,clay,1.1,'RIGHT')
    def rule_at(y):
        bar(48,y,1504,1.5,rule);bar(48,y,69,4,wine)
    def pair(name,x,y,w,h,ang,ang2,ratio=.5):
        label(x+7,y+34,'m5-'+name,30 if not name.endswith('far') else 25,wine if name.endswith('far') else ink)
        for j,(az,el) in enumerate((ang,ang2)):
            width=w*(ratio if j==0 else 1-ratio)
            mid=x+(.5*ratio if j==0 else ratio+(1-ratio)*.5)*w
            place(name,mid,y+49+h*.5,width-28,h-31,az,el)
    def pairfar(name,y,h):
        x=1168;w=384
        bar(1150,y+17,1,h+26,rule)
        label(x+13,y+34,'m5-'+name+'-far',25,wine)
        for j,ang in enumerate([(7,5),(201,10)]):
            place(name+'-far',x+w*.5,y+47+(j+.5)*h/2,w-60,h/2-21,*ang)
    rule_at(110)
    pair('root-a',41,119,1095,391,(2,5),(202,11),.516)
    pairfar('root-a',119,391)
    rule_at(582)
    pair('root-c',41,591,1095,393,(6,7),(205,13),.505)
    pairfar('root-c',591,393)
    rule_at(1059)
    pair('root-b',42,1068,398,425,(12,4),(151,11))
    pair('root-b-far',455,1068,238,420,(12,4),(151,11))
    bar(701,1082,1,450,rule)
    pair('tree',716,1068,537,425,(5,7),(200,14))
    pair('tree-far',1267,1068,295,420,(5,7),(200,14))
    rule_at(1560)
    pair('oldest',41,1569,765,495,(0,6),(206,12))
    bar(812,1580,1,512,rule)
    pair('rose',830,1569,729,494,(16,31),(201,5),.55)
    rule_at(2128)
    pair('sapling',42,2137,752,397,(16,14),(209,10))
    bar(812,2154,1,416,rule)
    pair('grass',830,2137,732,397,(-15,9),(201,13))
    rule_at(2609)
    sc.cycles.samples=16
    draw('out/sheet.png',1600,2648)
