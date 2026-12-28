"""Unlit contact sheets of the exported files at presentation and game scale."""
import bpy, numpy as np
from mathutils import Vector
from pathlib import Path
from readmesh import glb,names
from studio import col,grad,gl,lit,mul,sm,mix
from math import pi,cos,sin,tan,radians
import __main__ as driver

def emit(n,c):
    m,add,l,e=driver.matnodes(n)
    if type(c)==str:
        x=col(c)/255
        e.inputs[0].default_value=(*np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4),1)
    else:
        a=add('ShaderNodeTexImage');a.image=c;l(a.outputs[0],e.inputs[0])
    return m
def start(w,h,samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    driver.S=s=bpy.context.scene
    driver.camera(w,h)
    s.cycles.samples=samples;s.cycles.use_adaptive_sampling=False
    s.camera.location=(w*.5,-h*.5,1200)
    s.camera.data.clip_end=2800
    s.cycles.filter_width=1.21
    s.render.image_settings.color_mode='RGB'
    pic=bpy.data.images.load(str(Path('tmp/Enamel.jpg').resolve()))
    return emit('Enamel',pic)
def quad(name,xy,z,m):
    return driver.obj(name,[(x,-y,z) for x,y in xy],[list(range(len(xy)))],m)
def paper(c):
    h,w=c.shape[:2]
    img=bpy.data.images.new('Stock',width=w,height=h,alpha=False)
    img.pixels.foreach_set(np.dstack([np.clip(c/255,0,1),np.ones((h,w))])[::-1].astype('f').ravel())
    m=emit('Paper',img);driver.S.world.color=(.87,.86,.83);o=quad('stock',[(0,h),(w,h),(w,0),(0,0)],-980,m)
    for vert in o.data.vertices:
        vert.co.x=(vert.co.x-w/2)*(1+4/w)+w/2
        vert.co.y=(vert.co.y+h/2)*(1+4/h)-h/2
    for node in m.node_tree.nodes:
        if node.type=='TEX_IMAGE':node.extension='EXTEND'
    layer=o.data.uv_layers.new()
    layer.data.foreach_set('uv',np.array([-2/w,-2/h,1+2/w,-2/h,1+2/w,1+2/h,-2/w,1+2/h],np.float32))
def type_(word,x,y,size,m,tracking=1,slant=0,offset=0,align='CENTER'):
    c=bpy.data.curves.new(word,'FONT');c.body=word;c.shear=slant
    c.align_x=align;c.align_y='CENTER'
    c.size=size;c.offset=offset;c.space_character=tracking;c.fill_mode='FRONT'
    o=bpy.data.objects.new(word,c);o.location=(x,-y,-650);c.materials.append(m)
    driver.S.collection.objects.link(o)
    return o
def rule(x,y,w,h,m):
    quad('stripe',[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],-710,m)
def show(n,m,view,x,y,w,h,dist=False):
    d,at,t,_=glb('out/'+n+'.glb')
    if not dist:
        p=driver.arrange(at['POSITION'],view,(x,-y),w,h)
    else:
        z=Vector(view).normalized();ax=Vector((z.z,0,-z.x)).normalized()
        b=at['POSITION']@np.array([ax,z.cross(ax),z]).T
        b-=.5*(b.max(0)+b.min(0))
        p=b*(640/tan(radians(32.5)))/(80-b[:,2:3])
        p+=np.array([x,-y,0])
    ob=driver.obj(n,p,t,m);lay=ob.data.uv_layers.new(name='Atlas')
    lay.data.foreach_set('uv',(at['TEXCOORD_0'][t.ravel()]*[1,-1]+[0,1]).astype('f').ravel())
    return np.ptp(p[:,0]),np.ptp(p[:,1]),len(t)
def distant():
    w,h=1650,730;m=start(w,h,8)
    bg=np.broadcast_to(grad(np.linspace(0,1,h)[:,None],0,.54,.62,1,'ccebf8','e8eccf','d9bb92','edc092'),(h,w,3)).copy()
    paper(bg)
    for n,x,y,view in [
        ('brushes',135,248,(.41,.14,1)),('jar',398,248,(-.36,.14,1)),('inkwell',692,369,(.4,.238,1)),('tapeup',921,376,(.72,.217,1)),('tape',1143,403,(.65,.32,1)),('stapler',1426,398,(-1,.311,.4)),
        ('pencil',235,570,(1,.121,.22)),('pencil2',235,656,(-1,.191,.22)),('scissors',641,597,(1,.51,.15)),('sharpener',837,535,(1,.321,.83)),('tube',1074,596,(1,.424,.526)),('eraser',1445,576,(1,.37,.59))]:
        show(n,m,view,x,y,0,0,True)
    driver.render('tmp/80m.png')
def sheet(preview=False):
    W=1600
    # row height, name, left camera, right camera
    rows=[
    (420,('brushes',(.155,.249,1),(-.24,.879,-1)),('jar',(.366,.26,1),(-1,.738,-.594))),
    (284,('inkwell',(.33,.30,1),(-.892,.78,-1)),('sharpener',(.823,.658,1),(-1,1.02,-.82))),
    (260,('scissors',(-.759,1.728,.443),(1,1.04,-.523)),('stapler',(1,.376,.481),(-1,.62,-.492))),
    (250,('tape',(1,.873,.755),(-1,1.168,-.48)),('tapeup',(-.706,.432,1),(.915,.785,-1))),
    (236,('tube',(1,1.214,.663),(-1,.893,.476)),('eraser',(1,.734,.583),(-1,.817,-.62))),
    (170,('pencil',(1,.518,.73),(-1,.72,-.46)),('pencil2',(1,.518,.73),(-1,.72,-.46)))]
    H=134+sum(r[0]+95 for r in rows)
    m=start(W,H,6 if preview else 24)
    navy=emit('Blue black','193448');teal=emit('Teal','008f89');gray=emit('Slate','4f6973');tan=emit('Brass','ffb823')
    ink=emit('Vermilion','ee5944');ivory=emit('Ivory','fff2d6');pale=emit('Light','8ed9ce')
    def lozenge(x,y,L,r,M,z=-705):
        quad('diamond',[(x-L,y),(x,y-r),(x+L,y),(x,y+r)],z,M)
    # winged enamel stamp
    for sign in [-1,1]:
        for i in range(3):
            y=52+i*13;a=39+i*8;b=74+i*6
            quad('wing',[(104+sign*(104-x),yy) for x,yy in [(a,y),(b,y),(b+4,y+8),(a+6,y+8)]],-720,teal)
    lozenge(104,69,28,36,navy);lozenge(104,69,21,28,tan,-700);lozenge(104,69,13,17,ink,-690)
    type_('BLOTTER',186,69,66,navy,1.072,.237,2.05,'LEFT')
    type_('DESK TOOLS',571,70,24,teal,1.21,0,.32,'LEFT')
    rule(523,47,2,43,teal)
    tris=sum(len(glb('out/'+n+'.glb')[2]) for n in names)
    type_(f'{tris:,} TRIANGLES      /      1024 × 1024 RGB      /      UNLIT',1551,70,18.8,gray,1.129,0,.084,'RIGHT')
    rule(45,122,1510,2,teal);rule(45,122,222,4,tan);rule(267,122,29,4,ink)
    bg=np.zeros((H,W,3),np.float32)
    yy,xx=np.mgrid[:H,:W].astype('f')
    bg[:]=grad(yy/H,0,.777,1,'faf7ef','f2ede2','e0dacc')
    y=144
    for i,(h,*row) in enumerate(rows):
        dark=i==5
        if dark:
            bg[y-9:]=grad(yy[y-9:],y-9,H,'213f4c','122539')
            rule(0,y-12,1600,5,teal);rule(0,y-12,226,5,tan);rule(226,y-12,29,5,ink)
        for j,(n,A,B) in enumerate(row):
            center=414+772*j
            gutter=[147,174,182,182,183,187][i]
            for sign,view in [(-1,A),(1,B)]:
                x=center+sign*gutter
                scale=1 if sign==-1 or i==5 else .876
                mx=[248,313,342,333,341,350][i]
                cy=y+8+h*.5+(1-scale)*h*.24
                a,b,t=show(n,m,view,x,cy,mx*scale,h*scale)
                # Subtle paper shadow, separate from the game texture.
                sw=a*[.343,.404,.424,.38,.367,.407][i]
                sy=cy+b*.495
                sl=np.s_[max(0,int(sy)-45):int(sy)+46,max(0,int(x)-290):int(x)+291]
                shade=gl(xx[sl],x,sw)*gl(yy[sl],sy,8)+.44*gl(xx[sl],x+6,sw*1.25)*gl(yy[sl],sy+4,17)
                if n in ['scissors','eraser','tube','stapler','pencil','pencil2','tape','sharpener','inkwell']:
                    contact(bg,n,x,cy,view,mx*scale,h*scale)
                else:
                    bg[sl]*=1-shade[...,None]*(.212 if i<2 else .151)
            base=y+h+51
            type_(n,center-17,base,29,ivory if dark else navy,1.075,0,.364,'RIGHT')
            lozenge(center,base+1,4,5,tan)
            type_(str(t)+' TRIS',center+17,base+1,17.6,pale if dark else gray,1.13,0,.07,'LEFT')
        y+=h+95
    paper(bg)
    driver.render('tmp/layout.png' if preview else 'out/sheet.png')

def contact(bg,n,x,y,view,w,h):
    _,at,t,_=glb('out/'+n+'.glb')
    v=at['POSITION']
    p=driver.arrange(v,view,(x,-y),w,h)
    # A soft display shadow only. The props themselves have no scene lighting.
    z=Vector(view).normalized()
    ax=Vector((z.z,0,-z.x)).normalized()
    vertical=z.cross(ax)
    s=np.ptp(p[:,0])/np.ptp(v@np.array(ax))
    above=(v[:,1]-v[:,1].min())*s
    p[:,1]=-p[:,1]+above*vertical.y
    l,r=max(0,int(p[:,0].min())-42),min(bg.shape[1],int(p[:,0].max())+43)
    a,b=max(0,int(p[:,1].min())-42),min(bg.shape[0],int(p[:,1].max())+45)
    img=np.zeros((b-a,r-l),np.float32)
    p[:,:2]-=[l-3,a-3]
    for f in t:
        A,B,C=p[f,:2]
        u=B-A;v=C-A
        det=u[0]*v[1]-u[1]*v[0]
        if abs(det)<.001:continue
        i,j=np.floor(p[f,:2].min(0)).astype(int)
        k,d=np.ceil(p[f,:2].max(0)).astype(int)
        Y,X=np.mgrid[j:d,i:k]
        uu=((X-A[0])*v[1]-(Y-A[1])*v[0])/det
        vv=((Y-A[1])*u[0]-(X-A[0])*u[1])/det
        inside=(vv>=0)&(uu>=0)&(uu+vv<=1)
        xh,yh,zh=above[f]
        zz=(1-uu-vv)*xh+uu*yh+vv*zh
        img[j:d,i:k]=np.maximum(img[j:d,i:k],inside*np.exp(-np.maximum(0,zz)*.0145))
    def blur(img,k):
        q=np.exp(-np.linspace(-2,2,k)**2);q/=q.sum()
        return np.apply_along_axis(lambda a:np.convolve(a,q,'same'),1,np.apply_along_axis(lambda a:np.convolve(a,q,'same'),0,img))
    shade=.166*blur(img,23)+.135*blur(img,63)
    bg[a:b,l:r]*=1-shade[...,None]
