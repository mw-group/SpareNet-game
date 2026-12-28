"""Flat studio views. No lights. The ground and captions only occur in the review scene."""
import bpy
import numpy as np
from math import *
from mathutils import Matrix,Vector
def plane(meshobj,W,H,fields):
    y,x=np.mgrid[0:H,0:W].astype('f')
    cream=np.array([252.,247.,234.],dtype='f')
    sage=np.array([224.,239.,229.],dtype='f')
    row=H/3
    bg=np.where(((y//row)==1)[...,None],sage,cream)
    bg=np.where(((y//row)==2)[...,None],np.array([208.,231.,237.],dtype='f'),bg)
    bg+=np.cos(y[...,None]%row/row*pi)*np.array([2.,4.,5.])
    bg+=np.random.default_rng(938).normal(0,.72,(H,W,1)).astype('f')
    for a,b,w,h,g in fields:
        dz=(((x-a)/w)**2+((y-b)/h)**2)
        bg-=g*(np.exp(-dz*1.23)+.28*np.exp(-dz*.34))[...,None]*np.array([.62,.73,.8])
    im=bpy.data.images.new('Stock',W,H,alpha=False)
    pix=np.ones((H,W,4),'f')
    pix[:,:,:3]=np.clip(bg[::-1]/255,0,1)
    im.pixels.foreach_set(pix.ravel())
    mat=bpy.data.materials.new('Paper')
    mat.use_nodes=True
    n=mat.node_tree.nodes
    tex=n.new('ShaderNodeTexImage');tex.image=im;n.active=tex
    mat.node_tree.links.new(tex.outputs[0],n.get('Principled BSDF').inputs[0])
    ob=meshobj('Background',[(-W/200,6,-H/200),(W/200,6,-H/200),(W/200,6,H/200),(-W/200,6,H/200)],[(0,1,2,3)])
    uv=ob.data.uv_layers.new()
    for i,t in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=t
    ob.data.materials.append(mat)
def title(name,x,z):
    bpy.ops.object.text_add(location=(x/100,3,z/100),rotation=(pi/2,0,0))
    ob=bpy.context.object
    txt=ob.data
    txt.body=name.upper()
    txt.align_x='CENTER';txt.align_y='CENTER'
    txt.space_character=1.27;txt.size=.282
    txt.offset=.002
    ink=bpy.data.materials.new('Ink')
    ink.diffuse_color=(.037,.099,.093,1)
    ob.data.materials.append(ink)
def pos(i,name,xyz,W,H,fields):
    cx=(i%3+.5)*(W-44)/3+22
    cy=(i//3+.495)*H/3-16
    title(name,cx-W/2,H/2-(i//3+.905)*H/3)
    pairs={'bell':[(3,9),(135,-16)],'bench':[(25,19),(-148,27)],'board':[(13,14),(147,22)],'lamp':[(9,6),(133,28)],'pump':[(33,14),(-113,21)],'vane':[(0,0),(138,21)],'well0':[(22,38),(-153,24)],'well1':[(14,9),(-144,29)],'cloud':[(14,9),(153,23)]}
    P=[]
    for a,e in pairs[name]:
        R=Matrix.Rotation(radians(e),3,'X') @ Matrix.Rotation(radians(-a),3,'Z')
        pts=xyz@np.array(R).T
        mn=pts.min(0);mx=pts.max(0)
        P.append((R,(mx+mn)/2,mx-mn))
    w=458 if name!='cloud' else 465
    s=min(w/(P[0][-1][0]+P[1][-1][0]),(.733*H/3)/max(p[-1][2] for p in P))
    if name=='cloud':s*=.975
    result=[]
    gap={'lamp':66,'pump':30}.get(name,12)
    for j,(R,c,d) in enumerate(P):
        a=cx+(1 if j else -1)*(P[1-j][2][0]*s*.5+gap)
        b=cy-.5*(d[2]*s-max(p[-1][2] for p in P)*s)*.64
        elev={'bell':12,'cloud':21,'vane':11}.get(name,0)
        width=d[0]*s*{'lamp':.31,'pump':.41,'board':.39,'vane':.29,'bell':.415}.get(name,.45)
        fields.append((a,b+d[2]*s*.497+elev,width,7+elev*.33+(5 if name in ['well0','well1','bench'] else 0),20 if elev else 34))
        if name=='well0':
            fields[-1]=(a,b+d[2]*.266*s,width,29,37)
        if name=='bench':
            fields[-1]=(a,b+d[2]*.372*s,width*.94,21,31)
        result.append((R,c,s,a-W/2,H/2-b))
    return result
