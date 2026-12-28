"""Unlit proof views of the exported geometry. No changes to the game materials."""
from pathlib import Path
from math import sin,cos
import numpy as np
from inspect_glb import names,read
import bpy
import mathutils

def material(name):
    if name in bpy.data.materials:return bpy.data.materials[name]
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    t=m.node_tree
    t.nodes.clear()
    output=t.nodes.new('ShaderNodeOutputMaterial')
    emission=t.nodes.new('ShaderNodeEmission')
    t.links.new(emission.outputs[0],output.inputs['Surface'])
    if name=='Pond Atlas':
        tex=t.nodes.new('ShaderNodeTexImage')
        tex.image=bpy.data.images.load(str(Path('tmp/pond.jpg').resolve()),check_existing=True)
        t.links.new(tex.outputs['Color'],emission.inputs['Color'])
    else:
        value=np.array(list(bytes.fromhex(name)))/255
        emission.inputs['Color'].default_value=(*np.where(value<.04045,value/12.92,((value+.055)/1.055)**2.4),1)
    return m
def mesh(name,vertices,faces,mat,co=None):
    m=bpy.data.meshes.new(name)
    m.from_pydata(vertices,[],faces)
    if co is not None:
        layer=m.uv_layers.new()
        layer.data.foreach_set('uv',np.array(co,dtype=np.float32).ravel())
    m.materials.append(material(mat))
    obj=bpy.data.objects.new(name,m)
    bpy.context.collection.objects.link(obj)
def flat(col,*xy,z=-1100):
    mesh('ink',[(x,-y,z) for x,y in xy],[list(range(len(xy)))],col)
def rect(col,x0,y0,x1,y1,z=-1150):
    flat(col,(x0,y0),(x0,y1),(x1,y1),(x1,y0),z=z)
def text(s,x,y,size=30,col='28354c',align='CENTER',tracking=1.04):
    t=bpy.data.curves.new('label','FONT')
    t.align_x=align
    t.align_y='CENTER'
    t.size=size
    t.space_character=tracking
    t.body=s
    obj=bpy.data.objects.new(s,t)
    bpy.context.collection.objects.link(obj)
    t.materials.append(material(col))
    obj.location=(x,-y,1000)
def model(name,x,y,w,h,angle,elev,scale=None):
    j,obs,_=read('out/'+name+'.glb')
    a,b=np.radians([angle,elev])
    Z=np.array([sin(a)*cos(b),sin(b),cos(a)*cos(b)])
    X=np.array([cos(a),0,-sin(a)])
    R=np.array([X,np.cross(Z,X),Z]).T
    positions=np.concatenate([d['POSITION'] for d,t,k in obs.values()])@R
    if scale is None:scale=min(w/np.ptp(positions[:,0]),h/np.ptp(positions[:,1]))
    mid=(positions.min(0)+positions.max(0))/2
    for tag,(d,t,k) in obs.items():
        pos=(d['POSITION']@R-mid)*scale+[x,-y,0]
        uv=d['TEXCOORD_0'][t]
        uv[:,:,1]=1-uv[:,:,1]
        mesh(name+' '+tag,pos,t,'Pond Atlas',uv)
def set_camera(w,h):
    sc=bpy.context.scene
    cam=bpy.data.cameras.new('Proof')
    obj=bpy.data.objects.new('Proof',cam)
    bpy.context.collection.objects.link(obj)
    obj.location=(w*.5,-h*.5,3500)
    cam.type='ORTHO'
    cam.ortho_scale=max(w,h)
    cam.clip_end=10000
    sc.camera=obj
    sc.render.resolution_percentage=100
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.dither_intensity=.42
    sc.view_settings.view_transform='Standard'
    sc.view_settings.look='None'
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=48
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
def layout():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    set_camera(1600,2090)
    ivory='faf5eb'
    sea='d8eae9'
    teal='476d70'
    rule='d4d5c6'
    rect(ivory,-4,-4,1604,2094,-1200)
    rect(sea,-4,862,1604,1240)
    flat('e44026',(51,48),(122,48),(106,65),(65,65))
    flat('ffab41',(64,48),(91,25),(86,48))
    flat('fb6927',(86,48),(91,25),(107,48))
    text('PAPERBOATS',143,46,28,align='LEFT',tracking=1.29)
    text('GARDEN POND    /    08',1546,46,22,teal,'RIGHT',1.20)
    rect(rule,49,89,1551,90.5)
    rect(rule,49,461,1551,462.5)
    for i,(n,a,b,c,d) in enumerate([
            ('pad',28,54,196,28),('padFlower',-12,23,157,53),
            ('pebbles',-29,29,156,49),('rock',15,29,202,45),
            ('cap',-26,30,147,45),('dream',164,8,-24,15)]):
        x=[417,1183][i%2]
        y=[256,646,1029][i//2]
        model(n,x-183,y,350,278,a,b)
        model(n,x+191,y,324,268,c,d)
        text(n,x,[424,819,1198][i//2],30)
    for i,(a,b) in enumerate([(14,10),(201,26)]):
        model('lantern',169+267*i,1637,248,708,a,b)
    model('goal',1075,1454,920,361,-3,14)
    model('goal',1075,1823,921,343,192,31)
    text('lantern',301,2034)
    text('goal',1075,2034)
    rect(rule,579,1292,580.5,2036)
    bpy.context.scene.render.filepath=str(Path('out/sheet.png').resolve())
    bpy.ops.render.render(write_still=True)
def review():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    set_camera(1620,1990)
    rect('c7e1e4',-4,-4,1624,1994,-1200)
    for i,n in enumerate(['pad','padFlower','rock','pebbles','cap','dream','lantern','goal']):
        for k,(a,b) in enumerate([(0,6),(90,7),(180,10),(-90,4),(-37,36),(145,41)]):
            model(n,135+k*270,106+i*210,247,186,a,b)
    for i,n in enumerate(['pad','padFlower','rock','pebbles','cap','dream','lantern','goal']):
        model(n,[103,254,390,569,748,870,989,1304][i],1831,None,None,164,27,37)
    bpy.context.scene.cycles.samples=3
    bpy.context.scene.render.filepath=str(Path('tmp/turns.png').resolve())
    bpy.ops.render.render(write_still=True)
