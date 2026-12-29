from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps,ImageEnhance
import os,json
from verify import checkmodels
from rig import durations

def note(counts):
 lines=['# Canyon Station / Box machine pistol','','| File | Triangles | Closed shells | Texture set |','| --- | ---: | ---: | --- |']
 for name,(tris,shells) in zip(['vm-smg-box','w-smg-box'],counts):
  lines.append(f'| {name}.glb | {tris:,} | {shells} | 4096 × 4096 |')
 lines+=['','Both files embed the same three quality-95 JPEGs. Base Color is sRGB. Normal uses tangent-space +Y. ORM stores occlusion in red, roughness in green and metalness in blue. The packed islands have an 18 px gutter. The exposed receiver sides use about 73 px/cm.','','The grip is the world origin. No earlier SMG was supplied for a size comparison. The body, stick magazine and extended stock give the model a length of 47.5 cm and a height of 28.7 cm. The view model uses the exact 49-joint rest skeleton and inverse binds from the police arms. The arms appear only in the preview.','','## Animation','','Times are seconds from frame zero at 30 fps. Magazine out means the old magazine has cleared the grip. Magazine in means the new one has seated. Ready marks the return to the firing pose. An em dash means the event does not apply.','','| Action | Length | Loop | Magazine out | Magazine in | Ready |','| --- | ---: | :---: | ---: | ---: | ---: |']
 for name,n in durations.items():
  loop=name in ('idle','run','aim-idle')
  mag=name.startswith('reload')
  ready='—' if name in ['away','run'] else ('0.00' if loop else f'{n/30:.2f}')
  lines.append('| '+ ' | '.join([name,f'{n/30:.2f}','Yes' if loop else 'No','0.67' if mag else '—','1.63' if mag else '—',ready])+' |')
 lines+=['','The magazine leaves the picture before the replacement comes up. Both use the same mesh and mag joint. In reload-empty the charging handle comes back on frames 63–69 and returns by frame 73.','','## Remaining limitations','','The sling swings from a single keyed joint. Its lower loop holds its shape during fast moves. The tape has folds and weave, but the cut fibres at its edges are painted. The glove can overlap the charging handle slightly in close-up. Closed fittings retain contact faces at their joints.','','## Rebuild','','Run `node blender.mjs make.py` in the project folder. The build uses Blender for the three geometry passes and renders, a local C++ baker and the installed Python 3 with NumPy and Pillow. Source paintings and prompts are in `art/`.']
 open('out/notes.md','w').write('\n'.join(lines)+'\n')
def sheet(counts):
 W=1600;H=4560
 ink='#1a2225';bone='#e4e1d8';pale='#d1d0c6';muted='#545e5f';red='#e2974b';soft='#a4aaa5'
 im=Image.new('RGB',(W,H),ink);d=ImageDraw.Draw(im)
 def txt(x,y,s,size,c=ink,f='Arial',anchor='lm'):
  font=ImageFont.truetype(f+'.ttf',size)
  d.text((x,y),s,c,font,anchor=anchor)
 def tag(x,y,t,c=muted):txt(x,y,' '.join(t),13,c)
 def line(y):d.line((42,y,1558,y),fill='#939793',width=1)
 def render(path,box,crop=True):
  pic=Image.open('tmp/'+path+'.png').convert('RGBA')
  if crop:pic=pic.crop(pic.getbbox())
  x,y,w,h=box
  pic=ImageOps.contain(pic,(w,h),method=Image.Resampling.LANCZOS)
  im.paste(pic,(x+(w-pic.width)//2,y+(h-pic.height)//2),pic)
 d.rectangle((40,32,46,118),fill=red)
 txt(66,58,'CANYON STATION',59,bone,'Arial Narrow Bold')
 tag(70,107,'VAULT   /   ROBBER  EQUIPMENT',red)
 txt(1557,57,'FIELD STUDIES    02',25,bone,'Arial',anchor='rm')
 txt(1557,105,'TWO MODELS     /     ONE ATLAS     /     4096 PX',16,soft,anchor='rm')
 for i,g in enumerate(['view','world']):
  y=144+982*i
  d.rectangle((0,y,W,y+981),fill=bone)
  d.rectangle((0,y+549,W,y+981),fill=pale)
  d.rectangle((42,y+22,80,y+50),fill=ink)
  txt(61,y+36,f'0{i+1}',16,bone,'Arial',anchor='mm')
  txt(95,y+35,['vm-smg-box','w-smg-box'][i],31,ink,'Arial Bold')
  txt(1556,y+36,('FIRST PERSON' if i==0 else 'WORLD')+f'     /     {counts[i][0]:,} TRIANGLES',17,muted,anchor='rm')
  line(y+67)
  tag(44,y+88,'SOFT LIGHT   /   ALL MAPS')
  tag(44,y+572,'BASE COLOR ONLY')
  for k in range(2):
   render(g+str(k),(40+773*k,y+111,744,416))
   render(g+str(k+2),(41+774*k,y+597,739,350))
 txt(40,2155,'RECEIVER',32,bone,'Arial Narrow Bold')
 txt(1555,2156,'VIEW MODEL     /     REAR THREE-QUARTER',16,soft,anchor='rm')
 # A material study of the controls nearest the eye
 pic=Image.open('tmp/detail.png').convert('RGBA')
 pic=ImageOps.fit(pic,(1520,357),centering=(.5,.475),method=Image.Resampling.LANCZOS)
 d.rectangle((40,2190,1559,2546),fill='#858a86')
 im.paste(pic,(40,2190),pic)
 txt(41,2597,'PLAYER VIEW',34,bone,'Arial Narrow Bold')
 txt(1557,2596,'POLICE ARMS     /     65° VERTICAL     /     16:9     /     30 FPS',16,soft,anchor='rm')
 bg=ImageOps.fit(Image.open('art/canyon.png').convert('RGB'),(1504,846),method=Image.Resampling.LANCZOS)
 bg=ImageEnhance.Color(bg).enhance(.72).filter(ImageFilter.GaussianBlur(7))
 bg=Image.blend(bg,Image.new('RGB',bg.size,'#8c8a86'),.2)
 labels=['Idle','Run','Fire','Aim','Reload   /   Magazine out','Reload   /   Seating','Reload empty   /   Charging','Look']
 ticks=[32,9,2,22,22,47,68,24]
 for i in range(8):
  x=40+i%2*768;y=2640+i//2*478
  fg=Image.open('tmp/play%d.png'%i).convert('RGBA')
  b=bg.copy();fg=fg.resize(bg.size,Image.Resampling.LANCZOS)
  b.paste(fg,(0,0),fg)
  im.paste(b.resize((752,423),Image.Resampling.LANCZOS),(x,y))
  txt(x,y+445,f'0{i+1}',16,red)
  txt(x+35,y+445,labels[i],19,bone)
  txt(x+751,y+445,f'F  {ticks[i]:02}',15,soft,anchor='rm')
 im.save('out/sheet.png')
if __name__=='__main__':
 c=checkmodels();note(c);sheet(c)
