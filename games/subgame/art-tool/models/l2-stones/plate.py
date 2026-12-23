"""Unlit orthographic presentation and a switch-distance test with an eye
height of 1.7 m and a 60 degree vertical field of view on a 1080 line display."""
import bpy,bmesh,os
from mathutils import Matrix
from math import radians,cos,sin
import numpy as np
import paint
def surface(rgb):
    m=bpy.data.materials.new('Ink');m.use_nodes=True
    nt=m.node_tree;nt.nodes.clear()
    e=nt.nodes.new('ShaderNodeEmission');o=nt.nodes.new('ShaderNodeOutputMaterial')
    e.inputs[0].default_value=[((c/255+.055)/1.055)**2.4 for c in rgb]+[1.]
    nt.links.new(e.outputs[0],o.inputs[0])
    return m
angles={'arch':[(75,9),(-123,27)],'slab-a':[(53,14),(-121,25)],'slab-b':[(-43,19),(128,20)],'slab-c':[(56,16),(-129,24)],'heap':[(-18,16),(148,28)],'wall-low':[(-20,18),(150,24)],'wall-long':[(19,12),(-148,21)],'wall-end':[(26,11),(-141,17)],'peat':[(22,11),(-128,26)],'pier':[(27,10),(-128,19)]}
def plate(sc,models,material,distance=False):
    for ob in list(sc.collection.objects):
        if ob.type!='CAMERA':bpy.data.objects.remove(ob,do_unlink=True)
    sections=[(364,[('arch',1200,316)]),(409,[('wall-long',1200,316)]),(321,[('wall-low',927,0),('peat',589,0)]),
              (442,[('wall-end',689,245),('pier',582,0)]),(446,[('slab-a',720,214),('slab-b',582,0)]),
              (530,[('slab-c',1126,390)]),(374,[('heap',1200,316)])]
    W,H=(1820,740) if distance else (1600,121+sum(a for a,b in sections))
    paper=np.ones((H,W,3),np.float32)*np.array([253,247,233],'f')
    def coord(x,y,z):return ((x-W*.5)/100,(H*.5-y)/100,z)
    ink=surface([50,68,85]);sepia=surface([149,73,47]);blue=surface([66,88,112])
    def label(x,y,txt,size,mat,align='LEFT',spacing=1.0):
        d=bpy.data.curves.new('Title','FONT');d.body=txt;d.size=size/100;d.align_x=align;d.space_character=spacing;d.resolution_u=8
        ob=bpy.data.objects.new('Type',d);sc.collection.objects.link(ob);d.materials.append(mat)
        ob.location=coord(x,y,6)
    cache={}
    def view(name,x,y,w,h,angle,fixed=None):
        if name not in cache:
            me=models[name]
            if not name.startswith('arch') and name!='peat':
                bm=bmesh.new();bm.from_mesh(me)
                bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True)
                me=me.copy();bm.to_mesh(me);bm.free()
            cache[name]=me
        me=cache[name];az,el=angle
        R=Matrix.Rotation(radians(el-90),4,'X')@Matrix.Rotation(radians(-az),4,'Z')
        v=np.array([R@p.co for p in me.vertices])
        c=(v.max(0)+v.min(0))*.5
        X,Y,Z=np.ptp(v,axis=0)
        scale=fixed or min((w-22)/X,(h-10)/Y)
        ob=bpy.data.objects.new('Study',me);sc.collection.objects.link(ob)
        cx=x+w/2-c[0]*scale;cy=y+h/2+c[1]*scale
        ob.matrix_world=Matrix.Translation(coord(cx,cy,0))@Matrix.Scale(scale/100,4)@R
        if distance:return
        # Soft grounding on the page. Contact colour never enters the model.
        xyz=np.array([p.co[:] for p in me.vertices])
        feet=xyz[xyz[:,2]<xyz[:,2].min()+.08]
        rad=np.ptp(feet,axis=0)/2
        regions=[(0,0,rad[0],rad[1])]
        if name.startswith('arch'):regions=[(0,sgn*4.87,1.52,1.29) for sgn in [-1,1]]
        yy,xx=np.mgrid[int(y):int(y+h+17),int(x):int(x+w)]
        for u,t,rx,ry in regions:
            rx=max(rx,.45);ry=max(ry,.33)
            z=feet[:,2].min()
            dx=(xx-cx-3)/scale;dy=((cy-yy+1)/scale-z*cos(radians(el)))/sin(radians(el))
            a=radians(az)
            px=(dx*cos(a)-dy*sin(a)-u)/rx;py=(dx*sin(a)+dy*cos(a)-t)/ry
            exponent=2 if 'slab' in name or 'heap' in name or 'peat' in name else 5
            q=(abs(px)**exponent+abs(py)**exponent)**(1/exponent)
            fade=np.exp(-np.maximum(q-.67,0)**2*(8.5 if name.startswith('heap') else 6.7))
            fade*=np.clip(np.minimum(xx-x,x+w-xx)/(w*.097),0,1)
            fade*=np.clip((y+h+15-yy)/(h*.119),0,1)
            paper[yy,xx]-=fade[...,None]*[47,48,46]
    if distance:
        for j,name in enumerate(['slab-a','slab-c','wall-end','wall-long','heap','arch']):
            label(10,j*120+58,name,22,ink)
            for a,az in enumerate(([0,32,90,141] if name!='arch' else [90,63,22,125])):
                for i in (0,1):view(name+'-far'*i,120+a*420+i*210,8+j*120,210,116,(az,3),15.59)
    else:
        label(42,76,'Slatemoor',66,ink)
        label(387,71,'VALLEY POST    /    LAND II',22,blue,spacing=1.12)
        label(1556,71,'UNLIT     /     SHARED 1024 PX ATLAS',21,blue,'RIGHT',1.11)
        n=1;y=101
        for h,items in sections:
            paper[y:y+2,42:1558]=[200,175,142]
            x=42
            for key,w,far in items:
                if x!=42:paper[y+15:y+h-15,x:x+1]=[195,172,137]
                paper[y-1:y+3,x:x+53]=[157,77,48]
                label(x+6,y+38,'%02d'%n,22,sepia)
                label(x+61,y+39,'m2-'+key,30,ink)
                n+=1
                for i in (0,1):view(key,x+i*w/2+4,y+55,w/2-8,h-77,angles[key][i])
                x+=w
                if far:
                    paper[y+15:y+h-15,x:x+1]=[197,170,135]
                    label(x+26,y+37,'m2-'+key+'-far',24,blue)
                    for i in (0,1):view(key+'-far',x+6,y+50+i*(h-69)/2,far-12,(h-69)/2-1,angles[key][i])
                    x+=far
            y+=h
    paint.save(paper,'tmp/paper.png')
    bg=bpy.data.meshes.new('Page')
    bg.from_pydata([coord(x,y,-18) for x,y in [(0,H),(W,H),(W,0),(0,0)]],[],[(0,1,2,3)])
    uv=bg.uv_layers.new();uv.data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],'f'));bg.update()
    bg.materials.append(material('tmp/paper.png'))
    sc.collection.objects.link(bpy.data.objects.new('Page',bg))
    sc.camera.data.ortho_scale=max(W,H)/100
    sc.render.resolution_x=W;sc.render.resolution_y=H
    sc.render.filepath=os.path.abspath('tmp/distance.png' if distance else 'out/sheet.png')
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    sc.cycles.samples=8
    bpy.ops.render.render(write_still=True)
