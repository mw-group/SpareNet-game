"""Canyon Station art review proofs. Full 16:9 gate with separate material and action studies."""
import os
import bpy,blf,imbuf
import numpy as np
from paint import sat,smooth,blend,rgb,g

def image(name):
 im=bpy.data.images.load(os.path.abspath('tmp/'+name+'.png'),check_existing=False)
 a=np.empty(im.size[1]*im.size[0]*4,np.float32);im.pixels.foreach_get(a)
 a=a.reshape(im.size[1],im.size[0],4)[::-1]
 bpy.data.images.remove(im)
 return a
def station(w,h):
 # Background plate at the full camera gate. Defocus is confined to the 
 # photographic plate so that the player's hands and rifle stay sharp.
 im=bpy.data.images.load(os.path.abspath('source/station.png'))
 W,H=im.size;p=np.empty((H,W,4),'f');im.pixels.foreach_get(p.ravel())
 a=p[::-1,:,:3].copy()*255
 bpy.data.images.remove(im)
 for radius in (6,6,5):
  for axis in (0,1):
   A=a.swapaxes(0,axis)
   row=np.pad(A,((radius+1,radius),(0,0),(0,0)),mode='edge').cumsum(axis=0)
   A[:]=(row[radius*2+1:]-row[:-radius*2-1])/(2*radius+1)
 result=a[(np.arange(h)*H/h).astype(int)[:,None],(np.arange(w)*W/w).astype(int)[None,:]]
 return result*.84+np.array([29,29,31])+rgb(np.random.default_rng(23).normal(size=(h,w))*.87)
def page(G,shots,takes,vm,w):
 H=4116;W=1600;deep=[26,33,35];pale=[228,224,212];accent=[229,153,73];ink=[33,39,40];mute=[78,86,85]
 base=np.zeros((H,W,3),np.float32);base[:]=deep
 labels=[]
 def rect(x,y,w,h,c):base[y:y+h,x:x+w]=c
 def label(x,y,txt,size,c=pale,align=0,bold=0):labels.append((x,y,txt,size,c,align,bold))
 def place(name,x,y,w,h):
  # source renders are all at least twice the size of the printed frames
  a=image(name);sy,sx=a.shape[:2]
  v=(np.arange(h)*sy/h).astype(int);u=(np.arange(w)*sx/w).astype(int)
  src=np.zeros((h,w,4),np.float32)
  for j in range(2):
   for k in range(2):
    q=a[np.minimum(v+j,sy-1)[:,None],np.minimum(u+k,sx-1)[None,:]]
    src+=q*.25
  r=base[y:y+h,x:x+w]
  r[:]=blend(r,src[:,:,:3]*255,src[:,:,3])
 counts=[sum(len(o.data.polygons) for o in group) for group in (vm,w)]
 rect(40,30,6,84,accent)
 label(66,80,'CANYON STATION',65,pale,0,2)
 label(70,115,'E Q U I P M E N T      /      B A N D I T    R I F L E',15,accent)
 label(1558,61,'FIELD STUDIES    02',26,pale,1)
 label(1558,103,'2 MODELS     /     1 SHARED ATLAS     /     4096 PX',16,[182,185,175],1)
 for i,key in enumerate(['vm','w']):
  y=144+i*750
  rect(0,y,1600,750,pale)
  rect(0,y+421,1600,329,[208,207,196])
  rect(40,y+21,39,27,ink);label(59,y+42,'0'+str(i+1),17,pale,.5)
  label(95,y+43,key+'-rifle-bandit',31,ink,0,1.28)
  label(1558,y+42,('FIRST PERSON' if not i else 'WORLD')+f'      /      {counts[i]:,} TRIANGLES',17,mute,1)
  rect(40,y+65,1520,1,[159,158,151])
  for a in [46,800,1554]:rect(a,y+60,1,11,mute)
  label(42,y+90,'S O F T   L I G H T      /      A L L   M A P S',13,mute)
  label(42,y+450,'B A S E   C O L O U R   O N L Y',13,mute)
  for j in range(2):
   x=40+768*j
   place(key+('-litL' if j==0 else '-litR'),x+1,y+105,750,300)
   place(key+('-left' if j==0 else '-right'),x+61,y+465,630,252)
 label(40,1710,'DETAILS',34,pale,0,1.45)
 label(1558,1708,'COVER      /      FORE-END      /      STOCK WRAP',17,pale,1)
 for j,key in enumerate(['crown','furniture','cloth']):
  x=40+j*512
  rect(x,1742,496,354,[130,135,132])
  place(key,x,1742,496,354)
 label(40,2182,'PLAYER VIEW',34,pale,0,1.45)
 label(1558,2180,'POLICE ARMS      /      65° VERTICAL      /      16:9      /      30 FPS',17,pale,1)
 bg=station(752,423)
 titles=['Idle','Run','Fire','Aim','Reload   /   Magazine out','Reload   /   Rocking in','Reload empty   /   Charging','Look']
 for i,((name,k),title) in enumerate(zip(shots,titles)):
  x=40+(i%2)*768;y=2212+475*(i//2)
  base[y:y+423,x:x+752]=bg
  place('eye'+str(i),x,y,752,423)
  label(x,y+452,'0'+str(i+1),17,accent)
  label(x+36,y+453,title,22,pale)
  label(x+750,y+452,'F  %02d'%k,16,[162,168,160],1)
 im=G['raster'](np.clip(base,0,255),'tmp/board.png','PNG');bpy.data.images.remove(im)
 ib=imbuf.load(os.path.abspath('tmp/board.png'))
 with blf.bind_imbuf(0,ib,display_name='sRGB'):
  for x,y,txt,sz,col,align,bold in labels:
   blf.size(0,sz);ww,hh=blf.dimensions(0,txt)
   blf.color(0,*[(c/255) for c in col],1.0)
   for i in range(int(np.ceil(bold))+1):
    blf.position(0,x-ww*align+min(i,bold),H-y,0)
    blf.draw_buffer(0,txt)
 imbuf.write(ib,filepath=os.path.abspath('out/sheet.png'))
 notes(takes,counts,vm,w)
def notes(takes,counts,vm,w):
 text=f"""# Canyon Station · Bandit rifle

| File | Triangles | Closed shells | Mesh objects | Rig |
| --- | ---: | ---: | ---: | --- |
| vm-rifle-bandit.glb | {counts[0]:,} | {len(vm)} | {len(vm)} | 49 shared joints |
| w-rifle-bandit.glb | {counts[1]:,} | {len(w)} | 1 | None |

Each GLB embeds the same three **4096 × 4096** quality 95 JPEGs. Base colour includes contact shade. Normal uses tangent space with +Y up. The third image packs occlusion, roughness and metallic into R, G and B. UV charts have 20 pixels of separation and unique surfaces on each side.

Both versions use a continuous shell from the butt through the receiver and vented fore-end. The grip is the world origin, with the muzzle toward Blender −Y. The rifle is 790 mm long. The view model retains the earlier Bandit takes and police rig. The police arms appear only in the proofs.

## Animation

Times are seconds with frame numbers in parentheses, counted from frame 0 at 30 fps. Out marks separation, in marks seating and ready marks the end of recovery. The loops repeat from their first frame.

| Action | Length | Loop | Magazine out | Magazine in | Ready |
| --- | ---: | :---: | --- | --- | --- |
"""
 for name,M in takes.items():
  n=len(M)-1;loop=name in ('idle','aim-idle','run');reload=name.startswith('reload')
  def stamp(k):return f'{k/30:.3f} ({k})'
  ready='—' if name in ('away','run') else stamp(0 if loop else n)
  text+=f"| {name} | {stamp(n)} | {'Yes' if loop else 'No'} | {stamp(14) if reload else '—'} | {stamp(47) if reload else '—'} | {ready} |\n"
 text+="""
## Finish notes

The world model loses some rounding on the small controls. The cloth sits tight against the stock, with loose fibres in the maps. The feed detail is baked, and the existing reload reuses the magazine below frame.

Rebuild with `node blender.mjs make.py` in the project folder. Add `-- check qa` for extra proofs and contact tests.
"""
 open('out/notes.md','w').write(text)
