# Temporary matte rifle for checking socket and poses. Neither prop nor cameras are serialized.
import bpy,numpy as np,os
from mathutils import Vector,Matrix
from math import pi,sin,cos,radians
def prop():
    V=[];F=[];C=[]
    def prism(p,w,shade=1):
        n=len(p);s=len(V)
        for sign in (-1,1): V.extend([(w*sign*.0005,y*.001,z*.001) for z,y in p])
        for i in range(n):
            a=s+i;b=s+(i+1)%n
            F.append([a,b,b+n,a+n]);C.append(round(shade*(2.5+1.5*np.sign(p[i][0]-p[(i+1)%n][0]))))
        F.extend([list(range(s,s+n)),list(range(s+n,s+2*n))]);C.extend([round(2*shade)]*2)
    def strip(x,y,l,h,w,t):prism([(x,y),(x+l,y),(x+l,y+h),(x,y+h)],w,t)
    prism([(-239,-12),(-212,-17),(-153,31),(-64,47),(-41,69),(-43,90),(-216,93),(-240,82)],43,.9)
    prism([(-242,-13),(-229,-16),(-230,87),(-244,80)],50,.48)
    prism([(-218,69),(-94,68),(-72,84),(-203,87)],47,1.36)
    prism([(-57,39),(-31,27),(47,29),(65,13),(132,15),(149,48),(149,95),(-46,95),(-58,78)],56,.94)
    prism([(-42,44),(-30,32),(19,34),(-7,-54),(-43,-57),(-49,-48),(-22,18)],35,.74)
    strip(-49,62,202,19,58,1.44)
    strip(-24,65,69,12,59,.32)
    strip(139,41,199,50,47,1.52)
    strip(149,32,180,15,40,.6)
    for j in range(10):strip(151+j*18,56,11,20,49,.76)
    strip(-21,95,308,6,47,.64)
    strip(338,56,119,18,18,1.2)
    strip(435,51,51,28,30,.77)
    strip(330,53,21,55,21,.81)
    prism([(313,87),(339,87),(344,123),(335,126)],14,.82)
    strip(-42,96,37,24,26,.72)
    strip(53,93,64,12,37,.62)
    prism([(67,102),(72,137),(111,137),(119,102)],39,1.24)
    prism([(66,21),(115,21),(130,-53),(158,-105),(110,-121),(81,-65)],36,.99)
    prism([(75,16),(82,16),(99,-57),(126,-112),(119,-113),(91,-62)],38,1.56)
    strip(5,7,45,6,17,.8);strip(48,7,6,30,17,.8)
    me=bpy.data.meshes.new('gauge');me.from_pydata(V,[],F)
    o=bpy.data.objects.new('gauge',me);bpy.context.scene.collection.objects.link(o)
    for v in [15,24,35,49,63,76,88,100]:
        mat=bpy.data.materials.new('Steel');mat.use_nodes=True
        nt=mat.node_tree
        sh=nt.nodes.new('ShaderNodeEmission');tone=((v/255+.055)/1.055)**2.4
        sh.inputs[0].default_value=(tone*.90,tone*.98,tone*1.09,1)
        nt.links.new(sh.outputs[0],nt.nodes.get('Material Output').inputs[0]);me.materials.append(mat)
    for f,t in zip(me.polygons,C):f.material_index=min(7,t)
    return o
def read(path):
    im=bpy.data.images.load(os.path.abspath('tmp/'+path+'.png'))
    im.colorspace_settings.name='Non-Color'
    im.alpha_mode='CHANNEL_PACKED'
    w,h=im.size
    D=np.empty(h*w*4,'f');im.pixels.foreach_get(D)
    bpy.data.images.remove(im)
    return D.reshape(h,w,4)[::-1]
def backdrop(w,h,col=(154,150,146),amp=1):
    y,x=np.mgrid[0:h,0:w];rng=np.random.default_rng(404)
    t=.95+.22*y/h-.107*((x/w-.45)**2+.08*np.sin(x/w*5))*amp
    return np.array(col,dtype='f')*t[...,None]+rng.standard_normal((h,w,1))*.95
def place(dst,x,y,img,reduction=1,shadow=0):
    h,w=img.shape[:2];w//=reduction;h//=reduction
    p=dst[y:y+h,x:x+w]
    a=img[:,:,3,None]
    fg=img[:,:,:3]*a
    def avg(q):return q.reshape(h,reduction,w,reduction,-1).mean((1,3))
    f=avg(fg);al=avg(a)
    if shadow:
        sc=shadow
        t,z=np.mgrid[:h,:w]
        floor=np.where(al[:,:,0]>.35,t,0).max(axis=0)
        high=floor.max()
        c=np.zeros((h,w))
        c+=.34*np.exp(-((t-high)/(h*.018))**2-((z-w*.5)/(w*.43))**2)
        for k in range(0,w,4):
            if high-floor[k]<h*.027:
                c+=.13*np.exp(-((t-floor[k])/(h*.009))**2-((z-k)/12)**2)
        p*=1-sc*np.minimum(.73,c[...,None])
    p[:]=p*(1-al)+f*255
def showpose(action,when,degrees,w,h,el=5,pad=.94,gun=True,scale=1):
    pose(action,when)
    rifle.hide_render=not gun
    rifle.matrix_world=rig.matrix_world@rig.pose.bones['hold.R'].matrix
    deps=bpy.context.evaluated_depsgraph_get()
    me=body.evaluated_get(deps).data
    V=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',V);V=V.reshape(-1,3)
    if gun:V=np.concatenate((V,np.array([(rifle.matrix_world@v.co)[:] for v in rifle.data.vertices])))
    a=radians(degrees);b=radians(el)
    B=np.array([[cos(a),sin(a),0],[-sin(a)*sin(b),cos(a)*sin(b),cos(b)],[sin(a)*cos(b),-cos(a)*cos(b),sin(b)]])
    P=V@B.T
    lo=P.min(0);hi=P.max(0)
    H=max(hi[1]-lo[1],(hi[0]-lo[0])*h/w)/pad
    centre=(lo+hi)*.5
    centre[1]=lo[1]+H*(.5-(1-pad)*.50)
    frame(*(B.T@centre),degrees,el,w*scale,h*scale,H,'eval')
    return read('eval')
def audit():
    shader(body,False)
    names=clipnames
    for group in range(3):
        w=188;h=235;grid=backdrop(w*7,h*6)
        for i,n in enumerate(names):
            tm=[.13,.47,.78][group]
            a=[-50,60,151][group]
            place(grid,(i%7)*w,(i//7)*h,showpose(n,tm,a,w,h,el=7,gun=True))
        paint.write('tmp/audit%d.png'%group,grid)
def start(context):
    global rifle,clipnames
    globals().update({k:context[k] for k in ['pose','frame','rig','body','paint','scene','cam','shader']})
    clipnames=[a['name'] for a in context['delivery'].load('refs/cv-moves.glb')[0]['animations']]
    rifle=prop()
def sheet():
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update()
    rifle.hide_render=True
    def grab(yaw,w,h,scale=1.94,el=2,z=.896,cy=0,x=0):
        frame(x,cy,z,yaw,el,w*2,h*2,scale,'proof')
        return read('proof')
    def lineup(lit):
        shader(body,lit)
        if lit:scene.cycles.samples=24
        a=backdrop(1600,750,(142,144,145) if lit else (155,149,143))
        for x,w,yaw in [(0,350,0),(350,230,90),(580,345,180),(925,290,-43)]:
            place(a,x,0,grab(yaw,w,750),2,.87)
        a[:,1215:]=backdrop(385,750,(105,100,97) if lit else (92,98,105))
        if lit:scene.cycles.samples=36
        place(a,1215,0,grab(23 if lit else 0,385,750,.478,1.4,1.563,-.020),2)
        return a
    hero=lineup(True)
    flat=lineup(False)
    shader(body,True);scene.cycles.samples=14
    b=backdrop(1600,415,(128,119,111));c=backdrop(1600,415,(114,111,109))
    for n,(act,f,ang,el,g) in enumerate([
                ('run-f',.26,-51,6,True),('crouch-f',.55,58,6,True),('rifle-fire',.33,-57,3,True),('rifle-reload',.32,27,9,True),
                ('work',.46,66,6,True),('out-back',.42,-82,24,True),('glad',.4,24,4,False),('stand-1',.62,-39,5,True)]):
        tile=showpose(act,f,ang,400,415,el=el,pad=.87,gun=g,scale=2)
        place([b,c][n//4],(n%4)*400,0,tile,2,.67)
    paint.write('out/sheet.png',np.vstack((hero,flat,b,c)))
