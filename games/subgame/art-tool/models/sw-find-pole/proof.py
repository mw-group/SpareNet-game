"""Workbench flat proof photographed from the glTF imports. Everything here is sheet-only."""
import math,struct,zlib
from math import atan2,cos,sin,tan,radians
import bpy,numpy as np
from mathutils import Matrix,Vector

def sheet(g):
    for name in ('sc','tmp','out','mesh','obj','models','camera','render','put','srgb','paper','log'):
        globals()[name]=g[name]
    global ink,rule,wash,cream
    ink=paint((48,42,38));rule=paint((184,174,157));wash=paint((98,89,78));cream=paint(paper)
    sc.render.dither_intensity=0
    sc.display.render_aa='16'
    parts=[]
    def panel(name,h):
        target=tmp/(name+'.png')
        render(target,1600,h)
        parts.append(target)
    camera(1600)
    def heading(y,name,tris):
        text(name,-736,y,27,ink)
        line(-472,y,528,y+1,rule)
        text(str(tris)+' triangles',735,y,23,wash,'RIGHT')
    heading(554,'sw-find-pole',180)
    put(0,-4,289,-12,15,707)
    put(0,-233,-112,170,27,445)
    put(0,521,-106,-68,30,366)
    heading(-292,'sw-find-pole-far',40)
    put(1,-392,-455,0,18,332)
    put(1,390,-453,168,21,335)
    panel('profiles',1200)
    camera(1600)
    for j,(t,h) in enumerate([(4,'Pale slabs'),(4,'Dark planks'),(12,'Pale slabs'),(12,'Dark planks')]):
        y=75-j*50
        line(-800,y-25,800,y+25,ink)
        text('%02d m'%t,-744,y,24,cream)
        text('/',-642,y,22,rule)
        text(h,-584,y,24,cream)
        text(('sw-find-pole' if t==4 else 'sw-find-pole-far')+'      /      1.80 m figure     /     2.50 m centres',744,y,21,cream,'RIGHT')
    panel('captions',200)
    for distance,height in [(4,548),(12,234)]:
        for wood in (False,True):
            field(distance,wood)
            panel(('wood' if wood else 'stone')+str(distance),height)
    title,labels,*photos=[read(p) for p in parts]
    rows=[title]
    for label,photo in zip(np.split(labels,4),photos):
        rows.extend([label,photo])
    png(out/'sheet.png',np.vstack(rows))
    log('sheet assembled')

def paint(rgb):
    mat=bpy.data.materials.new('Proof only')
    mat.diffuse_color=(*srgb(rgb),1)
    return mat

def text(value,x,y,size,mat,align='LEFT'):
    m=bpy.data.curves.new('Label','FONT')
    m.body=value;m.align_x=align;m.align_y='CENTER'
    m.size=size;m.space_character=1.09;m.resolution_u=6
    m.materials.append(mat)
    ob=obj('Sheet type',m)
    ob.location=(x,y,4)
    ob.color=mat.diffuse_color
def line(x0,y0,x1,y1,mat):
    m=mesh('Rule',[(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)],[(0,1,2,3)],mat=mat)
    ob=obj('Rule',m);ob.color=mat.diffuse_color

def man(x):
    # Plain silhouette drawn in a vertical plane, 1.80 m from boot to crown.
    edge=[(.0,1.8),(.053,1.796),(.083,1.771),(.101,1.734),(.106,1.692),(.096,1.675),
      (.093,1.636),(.077,1.627),(.064,1.585),(.084,1.561),(.155,1.532),
      (.223,1.496),(.250,1.45),(.263,1.388),(.271,1.322),(.288,1.251),
      (.288,1.21),(.301,1.162),(.302,1.092),(.308,1.006),(.321,.942),(.316,.892),
      (.293,.864),(.264,.878),(.249,.912),(.244,.976),(.248,.99),(.222,1.069),
      (.202,1.157),(.204,1.2),(.183,1.259),(.168,1.283),(.152,1.205),(.133,1.097),
      (.149,1.052),(.14,1.022),(.165,.979),(.19,.916),(.197,.845),(.225,.674),
      (.2,.668),(.188,.558),(.192,.497),(.202,.448),(.188,.399),(.194,.36),(.17,.218),
      (.167,.121),(.179,.095),(.178,.072),(.219,.043),(.23,.017),(.23,.0),(.108,.0),
      (.097,.016),(.099,.089),(.089,.177),(.065,.31),(.063,.375),(.071,.429),(.059,.487),(.064,.55),(.026,.749),(.0,.756)]
    outline=edge+[(-i,j) for i,j in reversed(edge[1:-1])]
    mat=paint((30,27,28))
    m=mesh('Height guide',[(x+i,0,j) for i,j in outline],[list(reversed(range(len(outline))))],mat=mat)
    o=obj('Height guide',m);o.color=mat.diffuse_color

def floor(wood):
    mat=models[0].materials[0]
    V=[];F=[];W=[]
    if wood:sections=[(958,267,1015,401),(941,277,1009,391),(960,266,1018,382),(954,287,1015,398)]
    else:sections=[(325,183,728,279),(419,92,628,185)]
    from random import Random
    rand=Random(427)
    for j in range(-10,360):
        x1,y1,x2,y2=sections[j%len(sections)]
        h=.410 if wood else .48
        w=1.57 if wood else (2.04 if j%2==0 else 1.02)
        y0=j*h-.222
        seam=rand.uniform(0,w) if wood else ((j*701)%17)*.087
        for i in range(-int((y0+16)/w)-3,int((y0+16)/w)+3):
            x0=i*w+(.594 if wood else .402)+seam
            start=len(V)
            V.extend([(x0,y0,0),(x0+w,y0,0),(x0+w,y0+h,0),(x0,y0+h,0)])
            F.append([start,start+1,start+2,start+3])
            if wood:
                u,v=(y1,y2) if rand.getrandbits(1) else (y2,y1)
                W.append([(x1,u),(x1,v),(x2,v),(x2,u)])
            else:
                u,v=(x1,x2) if (i+j)%2 else (x2,x1)
                W.append([(u,y2),(v,y2),(v,y1),(u,y1)])
    obj('Floor',mesh('Floor',V,F,W,mat))
def field(distance,wood):
    cx=-.685
    data=bpy.data.cameras.new('Game')
    data.type='PERSP';data.lens=18.6;data.sensor_width=36
    data.sensor_fit='HORIZONTAL'
    cam=obj('Game view',data)
    cam.location=(cx,-distance,2)
    cam.rotation_euler=(radians(90),0,0)
    data.lens=18 if distance==4 else 26.5
    data.shift_y=-data.lens/36*(1.413 if distance==4 else 1.156)/distance
    sc.camera=cam
    man(-4.02)
    data.clip_end=300
    sc.world.color=srgb((76,72,68) if wood else (143,138,133))
    for x,a in zip([-2.5,0,2.5],[0,141,83]):
        o=obj('Pickup',models[int(distance==12)])
        o.rotation_euler.z=atan2(cx-x,distance)+radians(a)
        o.location=(x,0,0)
    floor(wood)

def read(path):
    # Load each finished render as bytes of display RGB, preserving Standard colour.
    im=bpy.data.images.load(str(path),check_existing=False)
    im.colorspace_settings.name='Non-Color'
    w,h=im.size
    a=np.empty((h,w,4),dtype=np.float32)
    im.pixels.foreach_get(a.reshape(-1))
    bpy.data.images.remove(im)
    return np.rint(a[::-1,:,:3]*255).astype(np.uint8)
def png(path,rows):
    def chunk(name,data):
        return struct.pack('!I',len(data))+name+data+struct.pack('!I',zlib.crc32(name+data))
    h,w,_=rows.shape
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('!2I5B',w,h,8,2,0,0,0))
        +chunk(b'sRGB',bytes([0]))+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+r.tobytes() for r in rows),4))+chunk(b'IEND',b''))
