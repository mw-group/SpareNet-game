from check import *
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from math import pi
def shadow(name,settings):
 # Project the footprint onto the sheet ground. The asset itself is a direct,
 # colour unmanaged Workbench flat-texture render, imported from the GLB.
 g,buf,attrs,tri,box,keys=load('out/'+name+'.glb')
 m=np.array(settings['R'])[:3,:3]
 blender=tri[:,:,[0,2,1]]*[1,-1,1]
 canvas=np.zeros((474,800),np.float32)
 for low,rad,weight in [(False,27,.158),(True,6,.245)]:
  pts=blender.copy()
  if low:pts=pts[pts[:,:,2].min(1)<.16]
  else:pts[:,:,0]+=pts[:,:,2]*.074
  pts[:,:,2]=max(.005,box[0,1])
  projection=((pts@m.T-settings['center'])[:,:,:2]*settings['scale']*[1,-1]+[400,237])
  alpha=Image.new('L',(800,474))
  brush=ImageDraw.Draw(alpha)
  for tri2 in projection:brush.polygon([tuple(p) for p in tri2],fill=255)
  canvas+=np.asarray(alpha.filter(ImageFilter.GaussianBlur(rad)))*weight
 return canvas*np.clip(np.minimum(np.arange(474),np.arange(473,-1,-1))/35,0,1)[:,None]
# Geometric round-ended lettering, optically spaced for these nine short names
GLYPHS={
 'H':[[(0,0),(0,20)],[(15,0),(15,20)],[(0,10),(15,10)]],
 'U':[[(0,0),(0,13)]+[(7.5+7.5*math.cos(t),13+7.3*math.sin(t)) for t in np.linspace(pi,0,26)]+[(15,0)]],
 'T':[[(0,0),(16,0)],[(8,0),(8,20)]],
 'O':[[(9+9*math.cos(t),10+10.2*math.sin(t)) for t in np.linspace(0,pi*2,43)]],
 'S':[[(13,2),(10,.35),(6,0),(3,.6),(1,2.4),(.5,4.6),(1.1,6.7),(3.5,8.4),(10,10.9),(12.7,12.4),(14,14.6),(13.7,16.9),(12.3,18.7),(9.6,20),(5,20.1),(1.7,18.9),(0,17.6)]],
 'E':[[(13,0),(0,0),(0,20),(13,20)],[(0,9.8),(11,9.8)]],
 'D':[[(0,0),(0,20),(6,20)]+[(6+10*math.cos(t),10+10*math.sin(t)) for t in np.linspace(pi/2,-pi/2,25)]+[(0,0)]],
 'A':[[(0,20),(8.45,0),(17,20)],[(3.1,13),(13.9,13)]],
 'L':[[(0,0),(0,20),(12.5,20)]],
 'G':[[(9.4+9.4*math.cos(t),10+10.2*math.sin(t)) for t in np.linspace(-.78,-5.65,42)]+[(17,11),(10.3,11)]],
 'B':[[(0,0),(0,20),(8.2,20)]+[(8.2+6*math.cos(t),14.8+5.2*math.sin(t)) for t in np.linspace(pi/2,-pi/2,22)]+[(0,9.6)],[(0,0),(7,0)]+[(7+5.8*math.cos(t),4.8+4.8*math.sin(t)) for t in np.linspace(-pi/2,pi/2,21)]],
 'I':[[(0,0),(0,20)]], 'N':[[(0,20),(0,0),(15.8,20),(15.8,0)]],
 'F':[[(13,0),(0,0),(0,20)],[(0,10),(11,10)]],
 'R':[[(0,20),(0,0),(8,0)]+[(8+6*math.cos(t),5.4+5.4*math.sin(t)) for t in np.linspace(-pi/2,pi/2,23)]+[(0,10.8)],[(7,10.8),(14,20)]],
 'M':[[(0,20),(0,0),(9.5,14),(19,0),(19,20)]]}
def label(s):
 q=6
 boxes=[GLYPHS[c] for c in s.upper()]
 im=Image.new('RGBA',(300*q,34*q))
 d=ImageDraw.Draw(im);col='#35544e';bw=12
 widths=[max(p[0] for path in g for p in path)+6.5 for g in boxes]
 x=150-(sum(widths)-6.5)*.5
 for glyph,w in zip(boxes,widths):
  for path in glyph:
   pts=[(int((x+u)*q),int((v+7)*q)) for u,v in path]
   d.line(pts,col,bw,joint='curve')
   for X,Y in (pts[0],pts[-1]):d.ellipse([X-5,Y-5,X+5,Y+5],fill=col)
  x+=w
 return im.resize((450,51),Image.Resampling.LANCZOS)
def sheet():
 image=Image.open('tmp/contact.png').convert('RGBA')
 layout=json.loads(Path('tmp/layout.json').read_text())
 h=1040
 out=Image.new('RGBA',(2400,3*h))
 palette=[((255,250,238),(247,236,215)),((222,241,233),(201,225,215)),((254,246,230),(247,233,210))]
 for j,(a,b) in enumerate(palette):
  y=np.linspace(0,1,h)[:,None,None]
  bg=np.broadcast_to((1-y)*a+y*b,(h,2400,3)).copy()
  for i,name in enumerate(list(layout)[j*3:j*3+3]):
   for k,setting in enumerate(layout[name]):
    opacity=shadow(name,setting)
    y0=11+k*474
    bg[y0:y0+474,i*800:(i+1)*800,:]-=opacity[:,:,None]*np.array((.68,.76,.77))
  bg+=np.random.default_rng(j).normal(size=(h,2400,1))*1.68
  out.paste(Image.fromarray(np.uint8(np.clip(bg,0,255))),(0,j*h))
  out.alpha_composite(image.crop((0,948*j,2400,948*(j+1))),(0,j*h+11))
  for i,name in enumerate(list(layout)[j*3:j*3+3]):
   out.alpha_composite(label(name),(i*800+175,j*h+967))
 out=out.convert('RGB').resize((1600,2080),Image.Resampling.LANCZOS)
 out.save('out/sheet.png',compress_level=6)

def notes():
 # All assertions use the exported triangles and GLB JSON.
 assert Image.open('tmp/palette.jpg').size==(1024,1024)
 assert Image.open('out/sheet.png').size==(1600,2080)
 rect=json.loads(Path('tmp/uv.json').read_text())
 for k,(x,y,w,h) in rect.items():
  for j,(a,b,c,d) in rect.items():
   if k!=j:assert max(x-a-c,a-x-w,y-b-d,b-y-h)>=10
 table=[];total=0;shortest=1
 for name in limits:
  n,ct,keys,box,diff=compare(name)
  g,buf,attrs,tri,box,keys=load('out/'+name+'.glb')
  assert len(g['textures'])==1 and len(g['materials'])==len(keys)
  assert not len(clearance(tri))
  assert diff==0
  shortest=min(shortest,np.linalg.norm(tri-np.roll(tri,1,axis=1),axis=-1).min())
  split=[]
  for mesh,(attr,uv) in zip(g['meshes'],attrs):
   p=mesh['primitives'][0]
   assert p.get('mode',4)==4 and 'targets' not in p and 'extensions' not in p
   assert g['materials'][p['material']]['pbrMetallicRoughness']['baseColorTexture']['index']==0
   def get(i):
    a=g['accessors'][i]
    return np.frombuffer(buf(a['bufferView']),dtype={5126:'<f',5123:'<H',5125:'<I'}[a['componentType']]).reshape(a['count'],-1)
   idx=get(p['indices']).reshape(-1,3)
   split.append(geometry(get(attr['POSITION'])[idx])[0])
   assert np.allclose(np.linalg.norm(get(attr['NORMAL']),axis=1),1,atol=.0005)
   q=uv[idx]*1024
   lower=q.min(1);upper=q.max(1)
   contained=np.zeros(len(idx),dtype=bool)
   for x,y,w,h in rect.values():
    contained|=((lower>=[x,y]).all(1)&(upper<=[x+w,y+h]).all(1))
   assert contained.all()
  total+=ct
  v=lambda row:' · '.join(f'{x:.4f}' for x in row)
  table.append(f"| {name} | {ct} / {limits[name]} | {n} | {' + '.join(map(str,split))} | {v(box[0])} | {v(box[1])} | match |")
 assert shortest>=.01
 head=f"""# Answer Isle · island buildings

All nine GLBs passed the comparison with their matching references. The {total:,} triangles use one byte-identical 1024 × 1024 base colour JPEG per file, encoded at quality 98 with 4∶4∶4 sampling. Repeated materials reuse the same UV regions. The {len(rect)} painted regions have at least 10 pixels between them, including edge bleed.

## Export check

Bounds are in metres in glTF X, Y, Z order. Each minimum and maximum matches the reference exactly. Each node has the identity transform and its origin at (0, 0, 0). The front faces +Z in glTF and −Y in Blender. The small ground offsets follow the source files.

| Asset | Triangles / limit | Shells | By mesh | Minimum XYZ | Maximum XYZ | Names, materials, origin |
|---|---:|---:|---:|---|---|---|
"""
 tail=f"""

Shells count connected surfaces after welding identical positions across UV, normal and material seams. The next column counts each mesh separately, with `hard` using `solid` first. A second value means `hard-light` using `lit_shine`. The lights are the cottage glazing, bath water and shrine panels. The greenhouse stays open as in the reference.

The shortest exported edge measures {shortest*1000:.1f} mm. The checks found no zero-area faces, triangle piercings or overlapping near-parallel faces within 5 mm. All primitives carry positions, normals and UVs. There are no vertex colours, morph targets, cameras, lights or Draco compression.

## Art review

I would like more variation in the rear clapboards. The pale greenhouse ribs lose contrast on bright ground, and the stall canopy obscures some produce at steep angles. The sheet uses unlit Workbench renders at individually fitted scales. Soft ground shadows belong to the sheet only.

Rebuild with `node blender.mjs make.py`. Add `review` to render extra angles and the two game-distance previews into `tmp/`.
"""
 Path('out/notes.md').write_text(head+'\n'.join(table)+tail)
 print('Verified all nine exports and sheet.',flush=True)
if __name__=='__main__':
 sheet()
 notes()
