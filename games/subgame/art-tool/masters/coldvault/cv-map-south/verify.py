# Run in Blender after the GLB write. Build collision and artwork BVHs independently.
from mathutils.bvhtree import BVHTree
from inspectref import load as load_glb
from collections import Counter,defaultdict
import random
def proof():
 j,read=load_glb('out/cv-map-south.glb')
 player=plan['player']
 assert len(j['nodes'])==len(j['meshes'])==4
 assert len(j["materials"])==len(mats) and len(j["images"])==3*len(mats)
 positions=[];polys=[];groups=[]
 def tree(pts,faces):return BVHTree.FromPolygons(pts,faces,all_triangles=True)
 ntri=0;small=0
 for node in j['nodes']:
  room=node['name']
  assert room[5:] in data
  for p in j['meshes'][node['mesh']]['primitives']:
   v,N,uv,cc=[read(p['attributes'][k]) for k in ['POSITION','NORMAL','TEXCOORD_0','COLOR_0']]
   assert np.isfinite(uv).all() and np.isfinite(v).all() and cc.min()/65535>=.22
   f=read(p['indices']).astype('i').reshape(-1,3)
   a,b,c=v[f].transpose(1,0,2)
   nn=np.cross(b-a,c-a)
   small+=np.sum(np.linalg.norm(nn,axis=1)<1.e-7)
   assert np.all((nn*N[f[:,0]]).sum(1)>0)
   polys.extend((f+len(positions)).tolist());positions.extend(v.tolist());groups.extend([room]*len(f))
   ntri+=len(f)
 assert ntri<=220000 and small==0
 art=tree(positions,polys)
 ref=[];fr=[];ids=[]
 slots=[j for j,s in enumerate(plan['solids']) if s['object'][5:] in data]
 covers=[41,93,95,124,134,135,136]
 for idx,box in enumerate(plan['solids']+plan['ramps']):
  if box['object'].startswith('cover'):continue
  a=box['min'];b=box['max']
  vs=[(x,y,z) for y in (a[1],b[1]) for z in (a[2],b[2]) for x in (a[0],b[0])]
  if 'from' in box:
   for i,(x,y,z) in enumerate(vs):
    vs[i]=(x,-3.0 if i<4 else (box['from'] if (x==a[0] if box['axis']=='x' else z==a[2]) else box['to']),z)
   if box['object'][5:] in data:slots.append(idx)
  for i,x,k,l in [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]:
   for tri in ((i,x,k),(k,l,i)):
    fr.append(tuple(len(ref)+n for n in tri));ids.append(idx)
  ref+=vs
 coll=tree(ref,fr)
 def viewpoint(name):
  for attempt in range(5000):
   x,z=[rng.uniform(a,b) for a,b in areas[name]]
   h=-2.5 if name=='tunnel' else 0
   for ramp in plan['ramps']:
    a,_,c=ramp['min'];b,_,d=ramp['max']
    if a<x<b and c<z<d:
     t=(x-a)/(b-a) if ramp['axis']=='x' else (z-c)/(d-c)
     h=ramp['from']*(1-t)+ramp['to']*t
   if name=='tunnel' and x>=-16:h=0
   if name=='turbine' and -5<x and z<12.8 and rng.random()<.53:h=3
   for s in plan['solids']:
    a,l,c=s['min'];b,u,d=s['max']
    if a-.35<x<b+.35 and c-.35<z<d+.35 and l<h+1.8-.001 and u>h+.001:break
   else:return Vector((x,h+1.65,z))
  raise RuntimeError(name)
 areas={'dock':[(8,30),(10,22)],'canal':[(22,30),(-9,9)],'turbine':[(-14,7),(10,22)],'tunnel':[(-27,-14),(10,20)]}
 rng=random.Random(12917)
 mismatch=Counter();distances=defaultdict(list);sky=0;seen=0;closed=0;bad=0;dbg=[];holes=[]
 total=0
 for name in areas:
  for q in range(50):
   pt=viewpoint(name);phase=rng.random()*math.tau
   for k in range(800):
    phi=phase+2.39996322973*k;y=(k+.5)/400-1
    h=(1-y*y)**.5
    d=Vector((math.cos(phi)*h,y,math.sin(phi)*h))
    hit,normal,ix,dist=coll.ray_cast(pt,d)
    m,n,mx,t=art.ray_cast(pt,d)
    total+=1
    if ix==None:
     sky+=1
     if y<0 and mx is None:
      holes.append((name,pt,d,'sky'))
     continue
    bid=ids[ix]
    if bid not in slots:
     closed+=1;continue
    seen+=1
    # A ray may see ceiling/truss or a doorway frame before touching the old obstruction.
    pd,nn,ii,nd=art.find_nearest(hit)
    distances[bid].append(nd)
    if nd>.0301:
     mismatch[bid]+=1
     if len(dbg)<2000:dbg.append((bid,tuple(round(x,2) for x in hit),round(nd,3),tuple(round(x,2) for x in pd)))
    if (mx==None or t>dist+.4 or (n.dot(d)>.0 and t>dist-.03)):
     if mx!=None and t-dist<2 and n.dot(d)<0:continue
     if nd<.0301 and mx!=None and n.dot(d)<0:continue
     holes.append((name,bid,pt,d,hit,m,t,dist))
 log('QA',total,'rays, sky',sky,'connecting volumes',closed,'ours',seen,'misses',len(holes),'far from plan',mismatch)
 log('Solid counts',[(ix,len(distances[ix]),round(min(distances[ix] or [999]),4)) for ix in slots])
 open('tmp/far','w').write('\n'.join(map(str,dbg)))
 open('tmp/holes','w').write('\n'.join(map(str,holes[:400])))
 from surface_check import surface_check
 counts=surface_check(positions,polys,groups)
 from crosscheck import check_crossings
 check_crossings(positions,polys,groups)
 assert not holes and not mismatch
 assert all(distances[k] and max(distances[k])<.03 for k in slots)
 catalog=json.load(open('out/places.json'))
 for k in covers:
  s=plan['solids'][k];a,h,c=s['min'];b,_,d=s['max']
  assert sum(p['note'].startswith(s['object']) and abs(p['x']-(a+b)/2)<.001 and abs(p['z']-(c+d)/2)<.001 and p['y']==h for p in catalog)==1
 peak=max(max(distances[k]) for k in slots)
 log('QA passed. Worst deviation in metres',peak,counts)
 with open('out/notes.md','w') as f:
  f.write(f'''# Southern hydraulic works

{ntri:,} triangles across four room meshes. One connected surface per room after welding attribute seams, zero detached shells. Ten repeating 2048 × 2048 material sets, each with colour, tangent-space +Y normal and packed occlusion / roughness / metallic. All 30 images are embedded JPEGs at quality 95. Linear COLOR_0 carries Cycles lighting and contact shade, graded to 0.22–1.0.

| Room | Triangles |
| --- | ---: |
''')
  for key,count in counts.items():f.write(f'| {key} | {count:,} |\n')
  f.write(f'''
Ten eye views and two overhead cutaways show colour × vertex light. Neighbour walls belong to adjoining sectors. Dense tiled height fields supply surface normal, occlusion and curvature. Curvature modulates the wear.

The exported mesh passed {total:,} rays from 200 walkable eye positions against the plan with neighbour boundaries in place. No unintended escapes. All {len(slots)-3} southern architectural solids and three ramps were sampled. Maximum sampled surface offset was {100*peak:.2f} cm. All seven cover anchors match their blockout centres in the {len(catalog)}-entry placement list.

**Limitations** — The cliff crest follows the straight collision line. The rear dock windows open into the control room. The high clerestories and security grilles retain opaque backing. Fine floor wear can repeat on long views. Loose assets were checked by anchor only.
''')
proof()
