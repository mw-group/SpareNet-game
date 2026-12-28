import bpy,numpy as np,math
from mathutils import Vector
from paint import mix,sat,bell
def material(name,color=None,img=None):
    m=bpy.data.materials.new(name);m.use_nodes=True
    nodes=m.node_tree.nodes;link=m.node_tree.links.new
    E=nodes.new('ShaderNodeEmission')
    if img:
        tex=nodes.new('ShaderNodeTexImage')
        tex.image=img;tex.extension='EXTEND'
        link(tex.outputs[0],E.inputs[0])
    else:
        E.inputs[0].default_value=[((t/255+.055)/1.055)**2.4 for t in color]+[1]
    link(E.outputs[0],next(t for t in nodes if t.type=='OUTPUT_MATERIAL').inputs[0])
    return m
def title(word,x,y,mat,size):
    font=bpy.data.curves.new('caption','FONT')
    font.body=word;font.align_x='CENTER';font.align_y='CENTER'
    font.size=size;font.space_character=1.18;font.offset=.36;font.resolution_u=10
    o=bpy.data.objects.new('Caption',font)
    bpy.context.collection.objects.link(o);o.location=(x,y,620)
    o.data.materials.append(mat)
    return o
def background(rgb,w,h):
    data=np.ones((h,w,4),'f')
    x=sat(rgb[::-1]/255)
    data[:,:,:3]=np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4)
    img=bpy.data.images.new('Gouache ground',width=w,height=h,float_buffer=True)
    img.pixels.foreach_set(data.ravel())
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,-640))
    o=bpy.context.object
    o.scale=(w,h,1)
    o.data.materials.append(material('Ground',img=img))
def proof(clear,load,emission,place,draw):
    clear()
    w,h=1600,2256
    sky=material('ink',[35,74,87]);ivory=material('chalk',[255,243,214])
    Y=np.arange(h,dtype='f')[:,None]
    c=mix([213,229,230],[254,243,220],sat(Y/697))
    c=np.where((Y>=697)[...,None],mix([211,228,226],[253,241,219],sat((Y-697)/710)),c)
    c=np.where((Y>=1407)[...,None],mix([43,76,99],[112,159,172],sat((Y-1407)/849)),c)
    C=np.repeat(c,w,axis=1).astype('f')
    X=np.arange(w,dtype='f')[None,:]
    def ellipse(x,y,rx,ry,amount):
        xmin,xmax=max(0,int(x-rx*2.25)),min(w,int(x+rx*2.25)+1)
        ymin,ymax=max(0,int(y-ry*2.25)),min(h,int(y+ry*2.25)+1)
        c=C[ymin:ymax,xmin:xmax]
        t=bell(X[:,xmin:xmax]-x,rx)*bell(Y[ymin:ymax]-y,ry)*amount
        c[:]=mix(c,[28,36,55],t)
    def caption(s,x,y,light=False):
        title(s,x-800,h/2-y,ivory if light else sky,33)
        offset=34+len(s)*10
        for sign in [-1,1]:
            x0=int(x+offset*sign)
            for j in range(-5,6):
                k=5-abs(j)
                C[y+j,x0-k:x0+k+1]=[252,188,70] if light else [207,104,59]
    def pair(name,views,label):
        obs=load(name,'out')
        emission(obs)
        for x,y,mw,mh,ang,el in views:
            sz,sc=place(obs,x-w/2,h/2-y,mw,mh,ang,el)
            a,b=sz[:2]*sc
            if name.startswith('net'):
                for s in [-1,1]:
                    x0=x+s*(a-.64*sc)/2
                    lift=(a-.64*sc)/2*math.tan(math.radians(ang))*math.sin(math.radians(el))
                    y0=y+b*.5-.24*sc*math.sin(math.radians(el))+s*lift-abs(lift)
                    ellipse(x0,y0,.44*sc,.057*sc,.29);ellipse(x0,y0,.28*sc,.03*sc,.30)
            elif name.startswith('log'):
                # projected footprint of the beam
                slope=-math.tan(math.radians(ang))*math.sin(math.radians(el))
                for i in range(35):
                    dx=(i-17)/34*(a-.32*sc)
                    ellipse(x+dx,y+.5*b-slope*dx-abs(slope)*(a-.32*sc)*.5,.061*a,.022*sc,.056)
                    ellipse(x+dx,y+.5*b-slope*dx-abs(slope)*(a-.32*sc)*.5,.082*a,.059*sc,.026)
            else:
                ellipse(x,y+b/2-.017*b,.40*a,.047*b,.32)
                ellipse(x,y+b/2-.006*b,.269*a,.020*b,.34)
        for o in obs:o.hide_render=True
        caption(name,*label)
    pair('log',[(406,211,660,357,-24,15),(1194,211,664,357,151,18)],(800,408))
    pair('logWide',[(412,537,720,180,10,20),(1188,537,720,180,165,11)],(800,651))
    pair('net',[(213,1032,339,558,1,4),(596,1032,337,558,155,11)],(404,1358))
    pair('netWide',[(1172,866,721,284,-4,5),(1172,1175,721,294,-166,10)],(1172,1358))
    pair('rock',[(275,1623,440,351,174,13),(275,2007,440,340,-29,16)],(275,2209,True))
    pair('stack',[(800,1623,460,351,147,17),(800,2007,460,340,-11,9)],(800,2209,True))
    pair('coral',[(1325,1623,449,351,171,13),(1325,2007,449,340,-13,7)],(1325,2209,True))
    background(C,w,h)
    draw('out/sheet.png',w,h,w,12)
def distance(names,clear,load,emission,place,draw):
    clear()
    w=1550;h=1232
    C=np.broadcast_to(mix([38,75,89],[115,162,166],np.arange(h)[:,None]/h),(h,w,3)).copy()
    for i,n in enumerate(names):
        obs=load(n,'out')
        emission(obs)
        for j,a in enumerate([0,90,180,-90,147]):
            place(obs,(j-3)*210-31,528-i*176,201,150,a,20 if j==4 else 4)
        # project into a phone display with a 900 px focal length
        for d,x in [(12,1171),(30,1427)]:
            k=900/d
            s=np.array([o.matrix_world@v.co for o in obs for v in o.data.vertices])
            size=np.ptp(s,axis=0)
            place(obs,x-w*.5,528-i*176,min(218,size[0]*k),min(151,(size[2]+.28*size[1])*k),177,16)
        for o in obs:o.hide_render=True
    background(C,w,h)
    draw('tmp/turns.png',w,h,w,6)
