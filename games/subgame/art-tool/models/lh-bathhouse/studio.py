"""Only for the review renders. No studio geometry is sent to the game."""
import bpy,numpy as np
from math import pi
from mathutils import Matrix,Vector
S=400
W=1600
H=1270
def place(x,z,depth=0):return ((x-W/2)/S,depth,(H/2-z)/S)
def makepaper(shadows):
    y,x=np.mgrid[0:H,0:W].astype(np.float32)
    canvas=np.zeros((H,W,3),np.float32)
    base=np.array([248,243,231])
    canvas[:]=base
    # Cool indigo-tinted lower band
    canvas[808:]=[226,235,233]
    canvas[806:808]=[199,211,204]
    canvas[:10]=[43,60,94]
    canvas[10:14]=[225,160,60]
    canvas[86:88,48:1552]=[224,216,193]
    for cx,cz,w,sub in shadows:
        cast=np.exp(-((x-cx)/w)**2-((y-cz)/(.146*w))**2)
        for sx in sub:cast+=.52*np.exp(-((x-sx)/(.39*w))**2-((y-cz)/(.082*w))**2)
        canvas-=cast[:,:,None]*[25,25,22]
    # small crest, matching the jacket
    for px,py,r in [(68,50,11),(52,39,5),(84,39,5),(52,61,5),(84,61,5)]:
        canvas[((x-px)**2+(y-py)**2)<r*r]=[45,72,125]
    for px in [483,795,1134]:
        canvas[765:768,px-13:px+13]=[213,153,59]
    img=bpy.data.images.new('Paper',width=W,height=H,alpha=False)
    data=np.ones((H,W,4),np.float32)
    data[:,:,:3]=np.clip(canvas[::-1]/255,0,1)
    img.pixels.foreach_set(data.ravel());img.update()
    mat=bpy.data.materials.new('Review background')
    mat.use_nodes=True
    nd=mat.node_tree.nodes
    t=nd.new('ShaderNodeTexImage');t.image=img;nd.active=t
    mat.node_tree.links.new(t.outputs['Color'],nd['Principled BSDF'].inputs['Base Color'])
    me=bpy.data.meshes.new('paper')
    me.from_pydata([place(x,z,2.5) for x,z in [(0,H),(W,H),(W,0),(0,0)]],[],[(0,1,2,3)])
    uv=me.uv_layers.new()
    for i,co in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=co
    o=bpy.data.objects.new('paper',me);bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)
    return o
def label(msg,x,z,size=22,align='CENTER',tracking=1.03,col=(.028,.062,.15,1)):
    txt=bpy.data.curves.new('Caption','FONT')
    txt.align_x=align
    txt.align_y='CENTER'
    txt.size=size/S
    txt.space_character=tracking
    txt.body=msg
    mat=bpy.data.materials.new('Lettering');mat.diffuse_color=col
    txt.materials.append(mat)
    o=bpy.data.objects.new('caption',txt)
    o.location=place(x,z,1.8);o.rotation_euler[0]=pi/2
    bpy.context.scene.collection.objects.link(o)
    return o
def sheet(obj,arm,panel,pose,render):
    plots=[];shadows=[]
    def plot(ob,cx,zfloor,size,angle,pitch=0):
        o=panel(ob,angle,0,0,size,pitch)
        pts=np.array([list(o.matrix_world@v.co) for v in o.data.vertices])*S
        low=pts[:,2].min()
        mid=(pts[:,0].min()+pts[:,0].max())*.5
        o.location=place(cx-mid,zfloor+low)
        plots.append(o)
        foot=pts[pts[:,2]<low+.045*S*size,0]
        shadows.append((cx+foot.mean()-mid,zfloor,104*size,[cx-mid+np.percentile(foot,q) for q in [22,78]]))
    plots.extend([label('Bathhouse Guest',109,51,46,'LEFT',.975),
                  label('TABLE TENNIS     /     CHARACTER STUDY',1548,54,19,'RIGHT',1.17)])
    for x,name,theta in [(255,'Front',0),(605,'Profile',pi/2),(950,'Back',pi),(1344,'Three-quarter',-.71)]:
        plot(obj,x,725,1.048,theta,.052 if theta<0 else 0)
        plots.append(label(name,x,765,25))
    poses=[('ready',9,.3),('serve',14,-.41),('fore',8,.72),('back',7,2.51),('smash',15,-.74),('cheer',12,.31)]
    for i,(n,frame,theta) in enumerate(poses):
        p=pose(obj,arm,n,frame)
        x=150+i*260
        plot(p,x,1185,.592,theta,.069)
        plots.append(label(n.upper(),x,1227,19,tracking=1.23))
    plots.append(makepaper(shadows))
    render(plots,'out/sheet',W,H,W/S)
def game(obj,arm,panel,pose,render):
    # Level cameras aimed at the playing stance. 55-degree vertical field of view.
    from math import tan,radians
    p=pose(obj,arm,'ready',12)
    for name,dist,angle in [('opponent',4.,0),('player',2.5,pi)]:
        o=panel(p,angle,0,-.735)
        render([o],'tmp/'+name,740,720,1.,perspective=(dist,55))
