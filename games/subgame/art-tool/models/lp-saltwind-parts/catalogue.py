"""Unlit proofs of the exported files. Paper and ellipses live behind the models."""
import numpy as np, bpy,math
from pathlib import Path
from studio import scene, make_emission, place, render, names
from package import details
from design import uv
W,H=1600,2470

def flat(hexcode):
    mat=make_emission()
    n=mat.node_tree.nodes
    n.remove(n.get('Color Attribute'))
    n.get('Emission').inputs[0].default_value=(*[(i/255)**2.23 for i in bytes.fromhex(hexcode)],1)
    return mat

def text(body,x,y,size,mat,alignment='CENTER',space=1.04):
    f=bpy.data.curves.new('Letterpress','FONT')
    f.body=body;f.align_x=alignment;f.align_y='CENTER';f.size=size;f.space_character=space;f.resolution_u=10
    o=bpy.data.objects.new('Label',f);bpy.context.scene.collection.objects.link(o)
    o.location=(x,H-y,-401)
    f.materials.append(mat)

def artwork(points,mat,coords=None,z=-450):
    m=bpy.data.meshes.new('Ink')
    m.from_pydata([(x,H-y,z) for x,y in points],[],[list(range(len(points)))])
    if coords is not None:
        t=m.uv_layers.new()
        for corner,p in zip(t.data,coords):corner.uv=p
    m.materials.append(mat)
    m.update()
    bpy.context.scene.collection.objects.link(bpy.data.objects.new('Print',m))

def background(spots):
    y,x=np.mgrid[0:H,0:W].astype('f')
    pix=np.ones((H,W,4),'f')
    tint=(((x-W*.52)/W)**2+((y-H*.42)/H)**2)
    pix[:,:,:3]=np.array([.905,.917,.881])-(tint[...,None]*np.array([.216,.161,.13]))
    for a,b,width,depth in spots:
        j=slice(int(b-26),int(b+26));k=slice(max(0,int(a-width)),min(W,int(a+width)))
        shadow=np.exp(-((x[j,k]-a)/(.377*width))**2-((y[j,k]-b)/8.6)**2)
        pix[j,k,:3]*=1-(depth*shadow)[...,None]
    paper=bpy.data.images.new('Stock',W,H,float_buffer=True)
    paper.pixels.foreach_set(pix[::-1].copy().ravel())
    paper.update()
    artwork([(0,0),(W,0),(W,H),(0,H)],make_emission(paper),[(0,1),(1,1),(1,0),(0,0)],-600)
def sheet():
    s=scene(W,H,24)
    s.render.filter_size=1.17
    dark=flat('21434a');faint=flat('b4c6bc');gold=flat('e9ab31');red=flat('d44533');blue=flat('28768a');green=flat('14755b')
    def dash(x,y,mat,width=8,height=14):
        artwork([(x,y+height/2),(x+height*.46,y-height/2),(x+height*.46+width,y-height/2),(x+width,y+height/2)],mat)
    def rule(y):
        artwork([(58,y),(1542,y),(1542,y+1.4),(58,y+1.4)],faint)
    shadows=[]
    def model(m,x,y,w,h,angle,depth=.133):
        scale=place(m,x,H-y,w,h,*angle)
        ob=bpy.context.scene.collection.objects[-1]
        R=ob.rotation_euler.to_matrix()
        p=np.array([R@v.co for v in m.vertices])
        base,size=np.ptp(p,axis=0)[:2]*scale
        shadows.append((x,y+size*.5+10,base*.77,depth))
    def label(name,x,y,mat):
        text(name,x,y,27,dark)
        for i in range(2):
            dash(x-137+13*i,y,mat)
            dash(x+109+13*i,y,mat)
    # Sheet proofs use the UVs and triangles read from the delivered GLBs.
    image=bpy.data.images.load(str(Path('tmp/enamel.jpg').resolve()))
    paint=make_emission(image)
    models={}
    for name in names:
        j,access,d,labels,origin,primitive,p=details(Path('out',name+'.glb'))
        faces=access(primitive['indices']).reshape(-1,3)
        t=access(primitive['attributes']['TEXCOORD_0'])
        m=bpy.data.meshes.new(name)
        m.from_pydata((p[:,[0,2,1]]*[1,-1,1]).tolist(),[],faces.tolist())
        tex=m.uv_layers.new()
        for loop in m.loops:
            u,v=t[loop.vertex_index]
            tex.data[loop.index].uv=(u,1-v)
        m.materials.append(paint);m.update()
        models[name]=m
    circle=[(math.cos(k*math.pi/40),math.sin(k*math.pi/40)) for k in range(80)]
    artwork([(88+x*33,59+y*33) for x,y in circle],paint,
           [uv('wing0',(151+33*x)/380,.436-35*y/120) for x,y in circle])
    text('ISLAND AIR MAIL',146,59,44,dark,'LEFT',1.13)
    text('AIRCRAFT PARTS',1541,60,26,dark,'RIGHT',1.28)
    for k in range(21):
        dash(614+k*27,59,[green,red][k%2],15,11)
    for y in [110,736,1350,1889]:rule(y)
    for i,x in enumerate([292,800,1308]):
        n,t,w=names[i*3:i*3+3]
        accent=[green,red,blue][i]
        model(models[n],x,276,441,289,(41,17,-2))
        model(models[n],x,555,345,215,(-134,11,-3))
        label(n,x,699,accent)
        model(models[t],x,900,439,281,(47,21,-4))
        model(models[t],x,1160,362,214,(-124,17,1))
        label(t,x,1311,accent)
        model(models[w],x,1483,450,212,(22,47,-2))
        model(models[w],x,1712,414,196,(-154,-37,2))
        label(w,x,1850,accent)
    for name,x,first,last in [('bit-wheel',222,(64,7,-4),(-121,13,6)),
         ('prop2',604,(9,4,40),(-136,14,-43)),('prop3',994,(5,0,11),(-142,5,-24)),
         ('prop4',1377,(4,0,11),(-142,5,-24))]:
        model(models[name],x,2058,327,256,first)
        model(models[name],x,2306,232,162,last,.124)
        text(name,x,2424,27,dark)
    background(shadows)
    render('out/sheet.png')
