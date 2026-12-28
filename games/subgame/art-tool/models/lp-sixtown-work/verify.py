"""Read final GLB bytes to check reference alignment, topology, and material assignments."""
import collections, itertools, struct
import numpy as np
from inspectglb import read, islands
from atlas import tiles

limits=dict(ice=230,water=990,pad=370,bridge=460,button=470,buttonOn=470,
            gate=1410,gateOpen=620,crate=2000,posts=640)

def load(path):
 g,d,buf=read(path)
 info=[];ps=[];fs=[];box={};uvs=[]
 for n in g['nodes']:
  # Identity node (no latent translation, rotation, matrix, or scale).
  assert set(n)=={'name','mesh'}
  m=g['meshes'][n['mesh']]
  for t in m['primitives']:
   info.append((n['name'],m['name'],g['materials'][t['material']]['name']))
   a=t['attributes']
   assert t.get('mode',4)==4 and 'targets' not in t
   f=d(t['indices']).astype(np.int32).reshape(-1,3)
   p=d(a['POSITION'])[:,[0,2,1]]*[1,-1,1]
   box[n['name']]=np.array([p.min(0),p.max(0)])
   if 'TEXCOORD_0' in a:
    assert set(a)=={'POSITION','NORMAL','TEXCOORD_0'}
    uv=d(a['TEXCOORD_0'])*[1,-1]+[0,1]
    assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
    uvs.append(uv[f])
    assert np.isfinite(d(a['NORMAL'])).all()
    assert np.min(np.linalg.norm(d(a['NORMAL']),axis=-1))>.99
   fs.append(f+len(ps))
   ps.extend(p)
 return info,np.array(ps),np.vstack(fs),box,uvs,g,buf

def close_faces(tri,norm):
 # Same-facing, nonincident faces. Require projected interior overlap and
 # less than 5 mm separation on the normal and all triangle separating axes.
 low,high=tri.min(axis=1),tri.max(axis=1)
 cand=[]
 for i,p in enumerate(tri[:-1]):
  hit=np.all((low[i+1:]<high[i]+.005)&(high[i+1:]>low[i]-.005),axis=1)
  idx=np.flatnonzero(hit)+i+1
  idx=idx[norm[idx]@norm[i]>.7071]
  if len(idx):cand.extend((i,j) for j in idx)
 if not cand:return []
 pairs=np.asarray(cand)
 a=tri[pairs[:,0]];b=tri[pairs[:,1]]
 keep=~np.any(np.all(a[:,None,:,:]==b[:,:,None,:],axis=-1),axis=(1,2))
 pairs,a,b=pairs[keep],a[keep],b[keep]
 if not len(a):return []
 n=norm[pairs]
 avg=n.sum(axis=1)
 ea=a[:,[1,2,0]]-a
 eb=b[:,[1,2,0]]-b
 def separate(axes,dist):
  ia=a@axes.transpose(0,2,1);ib=b@axes.transpose(0,2,1)
  gap=np.maximum(ia.min(1)-ib.max(1),ib.min(1)-ia.max(1))
  size=np.linalg.norm(axes,axis=-1)
  return np.any((size>1.e-10)&(gap>=size*dist-1.e-12),axis=-1)
 edges=np.concatenate([ea,eb],axis=1)
 apart=separate(np.cross(avg[:,None],edges),0)
 c=np.cross(ea[:,:,None,:],eb[:,None,:,:]).reshape(-1,9,3)
 apart|=separate(np.concatenate([c,n,avg[:,None]],axis=1),.005)
 return pairs[~apart].tolist()

def meshstats(n,V,F,uv):
 # Weld the duplicated vertices at UV and material seams, then check every directed edge.
 p,iv=np.unique(V,axis=0,return_inverse=True)
 f=iv.reshape(-1)[F]
 count=collections.Counter((int(i),int(j)) for a,b,c in f for i,j in [(a,b),(b,c),(c,a)])
 errors=[(i,j) for (i,j),v in count.items() if v!=1 or (j,i) not in count]
 tri=p[f]
 norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
 area=np.linalg.norm(norm,axis=1)
 assert (norm*tri[:,0]).sum()>0
 near=close_faces(tri,norm/area[:,None])
 assert not near,(n,'near',len(near),near[:5])
 chunks=[];off=0
 for u in uv:
  part=f[off:off+len(u)]
  q,idx=np.unique(p[part].reshape(-1,3),axis=0,return_inverse=True)
  chunks.append(len(islands(q,idx.reshape(-1,3))))
  off+=len(u)
 assert off==len(f)
 uv=np.concatenate(uv,axis=0)
 a=uv[:,1]-uv[:,0];b=uv[:,2]-uv[:,0]
 ua=abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])
 lengths=np.linalg.norm(tri-p[f[:,[1,2,0]]],axis=-1)
 shells=len(islands(p,f))
 print(n,len(f),'tris, shells',shells,'per object',chunks,'winding errors',len(errors),'edge min mm',round(1000*lengths.min(),2))
 assert not errors and min(area)>1e-8 and min(ua)>1e-10 and lengths.min()>.009999
 try:
  from mathutils.bvhtree import BVHTree
 except ImportError:
  return shells,chunks,lengths.min(),False
 tree=BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
 pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and set(f[i]).isdisjoint(f[j])]
 assert not pairs,(n,'intersections',pairs[:5])
 return shells,chunks,lengths.min(),True

def verify():
 rows=[]
 edge=1.
 margin=min(max(x2-x1-w1,x1-x2-w2,y2-y1-h1,y1-y2-h2)
           for (x1,y1,w1,h1),(x2,y2,w2,h2) in itertools.combinations(tiles.values(),2))
 assert margin>=8
 texture=open('tmp/Postal.jpg','rb').read()
 assert texture[:2]==b'\xff\xd8'
 frame=texture.index(b'\xff\xc0')
 height,width=struct.unpack_from('>HH',texture,frame+5)
 assert (height,width)==(1024,1024)
 maxbound=0.
 def vec(arr):
  return ' × '.join(f'{x*1000:.3f}'.rstrip('0').rstrip('.') for x in arr)
 for n,limit in limits.items():
  info,p,f,b,uv,g,buf=load('out/'+n+'.glb')
  names,ref,_,rb,*_=load('refs/'+n+'.glb')
  assert info==names
  sizes=np.ptp(p,axis=0);old=np.ptp(ref,axis=0)
  assert max(abs(sizes/old-1))<=.020001
  delta=max(abs(b[k]-rb[k]).max() for k in b)*1000
  maxbound=max(delta,max(abs(sizes-old))*1000)
  assert len(f)<=limit
  assert len(g['images'])==len(g['textures'])==1 and g['images'][0]['mimeType']=='image/jpeg'
  for mat in g['materials']:
   assert mat['pbrMetallicRoughness']['baseColorTexture']=={'index':0}
   assert mat['extensions']=={'KHR_materials_unlit':{}}
  view=g['bufferViews'][g['images'][0]['bufferView']]
  s=view.get('byteOffset',0)
  assert buf[s:s+view['byteLength']]==texture
  assert not (set(g)&{'animations','cameras','extensions','skins'})
  assert g['extensionsUsed']==['KHR_materials_unlit']
  shells,chunks,shortest,bvh=meshstats(n,p,f,uv)
  edge=min(edge,shortest)
  rows.append(f"| {n} | {len(f)} / {limit} | {shells} | {' + '.join(map(str,chunks))} | {vec(sizes)} | {delta:.4f} | {'S + L' if len(info)==2 else 'S'} | Match |")
 assert maxbound<.1
 txt=f"""# Six-sided town

All ten GLBs use one byte-identical {width} × {height} JPEG at quality 100. Each file embeds one image and one texture. Repeated details reuse UVs. Separately painted regions have at least {margin} pixels between them. The only texture input is Base Color.

## Export checks

The build compared each exported file against the same name in `refs/`. Dimensions use Blender X × Y × Z in millimetres. The error column gives the largest difference between corresponding minimum or maximum coordinates, including the individual glow objects. All object origins are (0, 0, 0) with identity transforms in both files. The GLBs use metres and +Y up.

| File | Triangles / cap | Shells | By object | Size in mm | Max error in mm | Names matched | Origin |
|---|---:|---:|---:|---|---:|---|---|
{chr(10).join(rows)}

S means object `hard`, mesh `hard`, material `solid`. L means object `hard-light`, mesh `hard.001`, material `lit_shine`. The exporter preserves normals and UVs, omits vertex colours and compression, and sets `KHR_materials_unlit`.

Shells count connected surfaces after joining coincident positions across UV and material boundaries. The next column counts the solid and glow objects independently. The two leaves and flower join the pond at the waterline. Each paw has a heel and four toes fitted into the plate. The only physically separate parts are the twelve retracted gate sockets and four posts.

The shortest exported edge measures {edge*1000:.2f} mm. The checks found no open edges, winding errors, degenerate triangles or intersections between triangles without shared vertices. The 5 mm spacing check found no overlapping, similarly oriented faces on separate parts of a surface.

## Art review

The large views use separate framing. The bottom strip shows all ten at one scale, 106 pixels per metre, with a 10 m orthographic camera. Contact shadows appear only on the sheet. The facets on the paw toes and post caps show at close range. The smallest stitching on the pad fades in the distance.

Rebuild with `node blender.mjs make.py`. Add `-- audit` for the four elevation views and larger detail renders in `tmp/`.
"""
 if bvh:
  with open('out/notes.md','w') as f:f.write(txt)
 return txt
if __name__=='__main__':verify()
