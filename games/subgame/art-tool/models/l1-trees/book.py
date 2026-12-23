"""Audit the shipped buffers and produce an unlit model sheet at native sRGB."""
import numpy as np
from pathlib import Path
from collections import Counter
import io
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from pack import limits
from sculpt import Model
from checks import intersections
from proximity import pairs
from sculpt import anchors
from measure import read,shells
import proof
import struct,sys
def load(name):
 path=Path('out/'+name+'.glb')
 p,tri,g,readbuf=read(path)
 assert len(g['materials'])==len(g['meshes'])==len(g['images'])==len(g['nodes'])==1
 assert g['meshes'][0]['name']=='hard' and g['materials'][0]['name']=='set'
 a=g['meshes'][0]['primitives'][0]['attributes']
 assert set(a.keys())==set(('POSITION','NORMAL','TEXCOORD_0'))
 b=path.read_bytes()
 base=28+struct.unpack_from('<I',b,12)[0]
 im=g['images'][0];view=g['bufferViews'][im['bufferView']]
 begin=base+view['byteOffset']
 data=b[begin:begin+view['byteLength']]
 assert data==Path('tmp/set.jpg').read_bytes()
 assert Image.open(io.BytesIO(data)).size==(1024,1024)
 assert im['mimeType']=='image/jpeg'
 s=Model(name)
 s.p,inv=np.unique(p,axis=0,return_inverse=True)
 s.f=inv.ravel()[tri]
 uv=readbuf(a['TEXCOORD_0'])
 assert uv.min()>0 and uv.max()<1
 s.uv=uv[tri].copy()
 s.uv[:,:,1]=1-s.uv[:,:,1]
 assert len(tri)<=limits[name]
 assert np.max(abs(np.linalg.norm(readbuf(a['NORMAL']),axis=1)-1))<.0001
 E=Counter((int(i),int(j)) for f in s.f for i,j in zip(f,np.roll(f,-1)))
 assert max(E.values())==1
 bd=[(i,j) for i,j in E if (j,i) not in E]
 assert not bd or (max(s.p[i,2] for i,j in bd)<0 and not name.endswith('-far'))
 C=len(shells(s.p,s.f))
 assert C==1 or not name.endswith('-far')
 assert len(intersections(s))==0
 assert not pairs(s)
 if name in ['briar','briar-far']:
  graph={i:{i} for i,z in enumerate(s.p[:,2]) if z<-1.5}
  for u,v in E:
   if u in graph and v in graph:
    cluster=graph[u]|graph[v]
    for x in cluster:graph[x]=cluster
  components=set(tuple(sorted(r)) for r in graph.values())
  assert len(components)==10,(name,components)
  centers=np.array([s.p[list(r)].mean(0) for r in components])
  for left,right,height in anchors:
   for center in (left,right):
    assert min(np.linalg.norm(centers-np.array([*center,-2]),axis=1))<1.e-5,(name,center,centers)
 r,*_=read('refs/'+name.replace('-far','')+'.glb')
 diff=np.max(abs(np.ptp(p,axis=0)/np.ptp(r,axis=0)-1))
 assert diff<.05,(name,diff)
 t=s.p[s.f]
 L=np.linalg.norm(t-np.roll(t,1,axis=1),axis=2)
 D=np.abs(np.linalg.det(s.uv[:,1:]-s.uv[:,:1]))*1024**2
 area=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)
 assert L.min()>.06
 if not name.endswith('-far'):
  near=t[:,:,2].min(1)<(5.8 if name=='briar' else 999)
  density=np.sqrt(D[near]/area[near])
  print('min ppm at player',round(density.min(),1),end=' ')
  assert density.min()>99.99,(name,density.min())
 assert area.min()>1.e-7 and D.min()>.0001
 print(name,len(tri),'shells',C,'edge',round(L.min(),4),'ppm',round(np.sqrt(D.sum()/area.sum())), 'bounds delta %.1f%%'%(100*diff),flush=True)
 s.count=C
 return s
models={n:load(n) for n in limits}
if '+check' in sys.argv:quit()
def report():
 notes=Path('notes-template.md').read_text().splitlines()
 for i,line in enumerate(notes):
  if not line.startswith('| '):continue
  n=line.split('|')[1].strip()
  if n not in models:continue
  m=models[n];far=models.get(n+'-far')
  row=f'| {n} | {len(m.f):,} | {m.count} | '
  notes[i]=row+(f'{len(far.f)} | {far.count} |' if far is not None else '— | — |')
 Path('out/notes.md').write_text('\n'.join(notes)+'\n')
report()
def render(s,a,W,tilt=5,scale=None):
 im=proof.draw(s,a,W,tilt,ss=2,scale=scale)
 return im.crop(im.getbbox())
def inspection():
 groups=['oak','pine','birch','old','snag']
 # 960 vertical pixels, 55-degree vertical field of view, camera 60 m out.
 panel=Image.new('RGB',(1024,676),'#fff2dd')
 for i,n in enumerate(groups):
  for k,angle in enumerate([0,48,166]):
   for j,suffix in enumerate(['','-far']):
    im=render(models[n+suffix],angle,374,1.45,15.37)
    x=[52,277,452,668,898,1121][i]+(0 if not j else [95,68,72,176,66,0][i])
    panel.paste(im,(x-im.width//2,k*224+212-im.height),im)
 B=Image.new('RGB',(1360,642),'#fff2dd')
 for i,a in enumerate([0,39,100,172]):
  for j,suffix in enumerate(['','-far']):
   im=render(models['briar'+suffix],a,414,2,15.37)
   B.paste(im,(i*340+170-im.width//2,(j+1)*315-im.height),im)
 panel.save('tmp/distance.png')
 B.save('tmp/hoops.png')
if '+distance' in sys.argv:inspection();quit()
def sheet():
 width=1600;heights=[416,426,408,550,396,504,362]
 ns=['oak','pine','birch','old','snag','briar','bush']
 bg='#fff6e7';ink='#4a2b28';rust='#965033';sage='#365945';gold='#c99448'
 page=Image.new('RGB',(width,sum(heights)+194),bg)
 dr=ImageDraw.Draw(page)
 def text(x,y,t,size,color=ink,anchor='lm',thick=False):
  font=ImageFont.load_default(size=size)
  dr.text((x,y),t,fill=color,anchor=anchor,font=font,stroke_width=1 if thick else 0,stroke_fill=color)
 def line(x,y,w,col='#e1c8a7',t=2):dr.line((x,y,x+w,y),fill=col,width=t)
 # Letterhead
 dr.rounded_rectangle((60,49,132,96),radius=6,outline=rust,width=4)
 dr.line([(62,53),(96,79),(130,53)],fill=rust,width=4,joint='curve')
 dr.ellipse((89,71,103,85),fill=gold)
 text(161,74,'Green Valley',52,sage,thick=True)
 text(1538,75,'TREES   /   BRAMBLES   /   BLOSSOMS',21,rust,'rm')
 line(60,125,1480,gold,3)
 y=145
 for i,(n,H) in enumerate(zip(ns,heights)):
  if i:line(60,y,1480)
  angles={'briar':[3,147],'snag':[-19,146],'bush':[16,174],'birch':[-11,145],'old':[-6,145]}.get(n,[-4,144])
  for k,suffix in enumerate(['','-far'] if n!='bush' else ['']):
   s=models[n+suffix]
   xa,xb=(60,917) if k==0 else (968,1540)
   if n=='bush':xa,xb=144,1456
   middle=(xa+xb)//2;col=sage if not k else rust
   text(xa,y+38,s.name,31,col,thick=True)
   text(xb,y+38,str(len(s.f))+' triangles',21,col,'rm')
   for j,ang in enumerate(angles):
    X=int(xa+(xb-xa)*(.25+.5*j))
    Y=y+H-29
    size=min(550,H-70)
    pic=render(s,ang,size,6 if n!='bush' else 14)
    f=min((H-96)/pic.height,((xb-xa)*.49-9)/pic.width)
    pic=pic.resize((round(pic.width*f),round(pic.height*f)),Image.Resampling.LANCZOS)
    if k and n in ('oak','pine','birch'):Y-=8
    if k and n in ('old','snag','briar'):Y-=int((H-86-pic.height)*.35)
    # Only the sheet has contact shadows. No lighting on the meshes.
    w=int(pic.width*(.69 if n not in ('bush','snag','briar') else 1.04))
    shadow=Image.new('RGBA',(w+72,52))
    dc=ImageDraw.Draw(shadow)
    dc.ellipse((34,18,w+36,34),fill=(78,47,26,62))
    shadow=shadow.filter(ImageFilter.GaussianBlur(6))
    page.paste(shadow,(X-shadow.width//2,Y-26),shadow)
    page.paste(pic,(X-pic.width//2,Y-pic.height),pic)
  y+=H
 line(60,y+4,1480,gold,2)
 page.save('out/sheet.png')
 page.thumbnail((840,1840));page.save('tmp/small.png')
sheet()
