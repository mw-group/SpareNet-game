import os,bpy,math
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def unit(a):return a/np.maximum(1.e-8,np.linalg.norm(a,axis=-1,keepdims=True))

def high(b):
 ob=b.obj()
 # two rounds of topological subdivision, followed by a short-range polish
 sub=ob.modifiers.new('Machining stock','SUBSURF');sub.subdivision_type='SIMPLE';sub.levels=2;sub.render_levels=2
 bpy.context.view_layer.objects.active=ob
 bpy.ops.object.modifier_apply(modifier=sub.name)
 me=ob.data
 p=np.array([v.co[:] for v in me.vertices])
 ed=np.array([e.vertices[:] for e in me.edges])
 a,d=np.vstack((ed,ed[:,::-1])).T
 l=np.linalg.norm(p[a]-p[d],axis=1)
 def avg(q,w):
  return np.array([np.bincount(a,Y[d]*w)/np.bincount(a,w) for Y in q.T]).T
 w=1/np.maximum(l,.001)
 orig=p.copy()
 for i in range(5):
  step=avg(p,w)-p
  delta=p+step*.64-orig
  p=orig+delta*np.minimum(1,.265/np.maximum(1.e-6,np.linalg.norm(delta,axis=1)))[:,None]
 me.vertices.foreach_set('co',p.astype(np.float32).ravel());me.update();me.calc_loop_triangles()
 f=np.array([t.vertices[:] for t in me.loop_triangles])
 normals=unit(np.array([v.normal[:] for v in me.vertices]))
 curvature=(normals*(p-avg(p,w))).sum(1)/np.maximum(.045,np.bincount(a)/np.bincount(a,w))
 curvature=np.clip(curvature*3,-1,1)
 b.field=(BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True),p,f,normals,curvature)
 print('Master',b.who,len(f),'triangles')
 ob.hide_render=True;ob.hide_set(True)
 return b

def data(b):
 me=b.ob.data
 me.calc_tangents(uvmap='Atlas')
 f=np.array([t.loops[:] for t in me.loop_triangles]);ids=np.array([l.vertex_index for l in me.loops])
 v=np.array([v.co[:] for v in me.vertices],np.float32)[ids]
 uv=np.array([d.uv[:] for d in me.uv_layers[0].data],np.float32)
 norm=np.array([n.vector[:] for n in me.corner_normals],np.float32)
 tang=np.array([list(l.tangent)+[l.bitangent_sign] for l in me.loops],np.float32)
 bone=np.array([d.value for d in me.attributes['joint'].data])[ids]
 mat=np.array([me.attributes['region'].data[t.polygon_index].value for t in me.loop_triangles])
 return dict(pts=v,uv=uv,n=norm,t=tang,j=bone,tri=f,mat=mat,keys=b.keys)

def bake(hi,b):
 d=data(b);f=d['tri'];pos=d['pts'][f];normal=d['n'][f]
 tree,verts,tris,hn,hc=hi.field
 # triangular lattice. Sample high relief, cavity and curvature on each face of the game cage
 m=4
 weights=np.array([[1-(i+j)/m,i/m,j/m] for i in range(m+1) for j in range(m-i+1)])
 P=(weights@pos).reshape(-1,3);N=unit((weights@normal).reshape(-1,3))
 q=np.array([tree.find_nearest(x)[2] for x in P])
 triangles=tris[q]
 v=verts[triangles]
 a=v[:,1]-v[:,0];c=v[:,2]-v[:,0];diff=P-v[:,0]
 n=np.cross(a,c);n/=np.maximum(1.e-20,(n*n).sum(1))[:,None]
 x=(np.cross(diff,c)*n).sum(1);y=(np.cross(a,diff)*n).sum(1)
 w=np.clip(np.stack((1-x-y,x,y),axis=1),0,1)
 w/=w.sum(1)[:,None]
 interpolated=unit((hn[triangles]*w[:,:,None]).sum(1))
 curvature=(hc[triangles]*w).sum(1)
 valid=(interpolated*N).sum(1)>.51
 interpolated[~valid]=N[~valid]
 Q=(v*w[:,:,None]).sum(1)
 rng=np.random.default_rng(84)
 T=unit(np.cross(interpolated,rng.normal(size=N.shape)))
 B=np.cross(interpolated,T)
 ao=np.zeros(len(P))
 samples=24
 for k in range(samples):
  t=2.399963*k
  r=math.sqrt((k+.5)/samples)
  rays=interpolated*math.sqrt(1-r*r)+r*(math.cos(t)*T+math.sin(t)*B)
  ao+=np.fromiter((1-((tree.ray_cast(p,d,15.)[3] or 15.)/15.)**.55 for p,d in zip(Q+interpolated*.035,rays)),float,len(P))
 ao=1-ao/samples
 output=np.column_stack([interpolated,ao,curvature]).reshape(len(f),-1,5).astype(np.float32)
 np.savez('tmp/'+b.who+'.npz',**d,field=output)
 print('Baked',len(P),'samples,',len(P)*samples,'rays')
