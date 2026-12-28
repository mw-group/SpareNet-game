"""Paper-only shadow falloff, projected from the exported footings."""
import bpy,numpy as np
from mathutils import Vector
from book import H,colour,plain,block
def shadow(objects,matrix,index):
    edges={}
    for obj in objects:
        for p in obj.data.polygons:
            v=[tuple(obj.data.vertices[k].co) for k in p.vertices]
            for a,b in zip(v,v[1:]+v[:1]):
                if max(a[2],b[2])>0:continue
                key=tuple(sorted((a,b)))
                if key in edges:del edges[key]
                else:edges[key]=key
    if not edges:return
    seg=np.array([[(v.x,H-v.z) for v in (matrix@Vector(a),matrix@Vector(b))] for a,b in edges])
    x,y=np.floor(seg.min((0,1))).astype(int)-[25,22]
    w,h=np.ceil(seg.max((0,1))).astype(int)-[x,y]+[25,23]
    V,U=np.mgrid[:h,:w]
    U=U+x+.5;V=y+h-V-.5
    dist=1e6;inn=np.zeros_like(V,dtype=bool)
    for ((x0,y0),(x1,y1)) in seg:
        u=x1-x0;v=y1-y0
        t=np.clip(((U-x0)*u+(V-y0)*v)/(u*u+v*v),0,1)
        dist=np.minimum(dist,(U-x0-t*u)**2+(V-y0-t*v)**2)
        if abs(v)>1e-6:inn^=((V>=y0)!=(V>=y1)) & (U<x0+(V-y0)*(u/v))
    dist[inn]=0.
    a=.23*np.exp(-dist/14)+.115*np.exp(-dist/128)
    bg=1-(1-np.array(colour('e8eef7')))*((V-88-396*(index//2))/396)[:,:,None]
    bg[:,:,:3]*=(1-a[:,:,None])
    img=bpy.data.images.new('Ground',width=w,height=h,float_buffer=True,alpha=False)
    img.pixels.foreach_set(bg.astype('f').ravel())
    mat=plain('ffffff');t=mat.node_tree
    tex=t.nodes.new('ShaderNodeTexImage');tex.image=img;tex.extension='EXTEND'
    uv=t.nodes.new('ShaderNodeTexCoord')
    f=t.nodes.new('ShaderNodeSeparateXYZ')
    comb=t.nodes.new('ShaderNodeCombineXYZ')
    L=t.links.new
    L(uv.outputs[0],f.inputs[0]);L(f.outputs[0],comb.inputs[0]);L(f.outputs[2],comb.inputs[1]);L(comb.outputs[0],tex.inputs[0])
    L(tex.outputs[0],next(x for x in t.nodes if x.type=='EMISSION').inputs[0])
    block(x,y,w,h,mat,780)
