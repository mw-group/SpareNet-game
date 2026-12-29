"""Assemble the contact sheet from the full-colour Cycles passes and write the delivery notes."""
import json,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps,ImageEnhance
from functools import lru_cache
stats=json.load(open('tmp/verified.json'))
ink='#202727';cream='#E9E6DC';muted='#B2B7AF';gray='#57605D';amber='#EBAD4F';paper='#DFDDD3';ash='#C6C7C0'
W=1600
out=Image.new('RGB',(W,9000),ink);dr=ImageDraw.Draw(out)
@lru_cache(None)
def font(size):return ImageFont.load_default(size)
def txt(x,y,t,size,col=ink,bold=0,anchor='lm'):
 dr.text((x,y),t,font=font(size),fill=col,anchor=anchor,stroke_width=bold,stroke_fill=col)
def rect(x,y,w,h,col):dr.rectangle((x,y,x+w-1,y+h-1),fill=col)
def dash(x,y):
 for i in range(3):dr.polygon([(x+i*16,y),(x+10+i*16,y),(x-5+i*16,y+27),(x-15+i*16,y+27)],fill=amber)
def im(f):return Image.open('tmp/'+f+'.png').convert('RGBA')
def place(f,x,y,w,h,shade=False):
 pic=im(f);pic=pic.crop(pic.getchannel('A').getbbox())
 pic.thumbnail((w,h),Image.Resampling.LANCZOS)
 left=int(x-pic.width/2);top=int(y-pic.height/2)
 if shade:
  shadow=Image.new('L',(w+80,h+80),0)
  shadow.paste(pic.getchannel('A'),((w+80-pic.width)//2,(h+80-pic.height)//2))
  shadow=shadow.filter(ImageFilter.GaussianBlur(13)).point(lambda v:int(v*.18))
  corner=(int(x-w/2-40)+2,int(y-h/2-40)+12)
  out.paste(Image.new('RGB',shadow.size,'#2D231A'),corner,shadow)
 out.paste(pic,(left,top),pic)
def label(y,s,c):
 txt(41,y,s,15,c,0)
 rect(32,y-7,3,14,'#AE792E')
dash(55,38)
txt(116,52,'CANYON STATION',43,cream,1)
txt(43,110,'VAULT EQUIPMENT     /     MAGNETIC DRILL    +    HYDRAULIC CUTTER',19,amber)
txt(1558,45,'FIELD STUDIES     02',24,cream,0,'rm')
txt(1558,109,'4 MODELS      /      1 SHARED ATLAS      /      4096 PX',16,muted,0,'rm')
y=145
for no,(f,desc) in enumerate([('vm-drill','FIRST PERSON'),('w-drill','WORLD'),('drill-on','DOOR MOUNT'),('vm-cutter','FIRST PERSON'),('w-cutter','WORLD')]):
 key=f if f in stats else 'w-drill'
 n,sh,ext=stats[key]
 h=371 if 'cutter' not in f else 326
 base=274 if 'cutter' not in f else 242
 rect(0,y,W,h+base+118,cream)
 rect(34,y+21,47,34,ink);txt(57,y+38,f'{no+1:02}',20,cream,0,'mm')
 txt(100,y+37,f,32,ink,1)
 txt(1558,y+39,f'{desc}       /       {n:,} TRIANGLES       /       {sh} SHELLS',17,gray,0,'rm')
 rect(34,y+70,1532,1,'#AFB0A7')
 label(y+95,'SOFT LIGHT     /     ALL MAPS',gray)
 for side in range(2):place(f+'-lit'+str(side),400+800*side,y+106+h//2,730,h-18,True)
 y+=h+118
 rect(0,y,W,base+45,ash)
 label(y+24,'BASE COLOR ONLY',gray)
 for side in range(2):place(f+'-flat'+str(side),400+800*side,y+33+base//2,657,base-12)
 y+=base+45
 rect(0,y,W,2,'#898E84');y+=2
# Four frames per clip in the same eye camera
plate=ImageOps.fit(Image.open('art/station.png').convert('RGB'),(378,213),method=Image.Resampling.LANCZOS)
plate=ImageEnhance.Brightness(plate.filter(ImageFilter.GaussianBlur(2.2))).enhance(.84)
clips=[('idle',3,[0,.25,.5,.75]),('run',.6,[0,.25,.5,.75]),('draw',.7,[0,.44,.61,1]),('work',2,[0,.24,.55,.84]),('done',.8,[0,.33,.56,1]),('away',.4,[0,.31,.53,1])]
for model in ['vm-drill','vm-cutter']:
 y+=12;dash(53,y+24);txt(112,y+37,model,34,cream,1)
 txt(1558,y+39,'POLICE      /      FIRST PERSON      /      65° VERTICAL      /      60 FPS',17,muted,0,'rm')
 y+=78
 for a,dur,times in clips:
  rect(32,y,1536,1,'#464C48')
  for i,t in enumerate(times):
   x=32+i*386
   if not i:
    txt(x,y+23,a.upper(),18,amber,0)
    txt(x+84,y+23,f'{dur:g} s',16,muted)
   txt(x+375,y+23,f'{round(t*dur*60)/60:.2f} s',15,muted,0,'rm')
   picture=plate.copy();sample=im(model+'-'+a+str(i)).resize(plate.size,Image.Resampling.LANCZOS)
   picture.paste(sample,(0,0),sample)
   out.paste(picture,(x,y+43))
  y+=271
y+=14
out.crop((0,0,W,y)).save('out/sheet.png')
print('sheet',W,y)
with open('out/notes.md','w') as n:
 n.write("""# Canyon Station · Vault equipment

| Asset | Triangles | Loose shells | Width × length × height (mm) |
|---|---:|---:|---:|
""")
 for key,(tri,sh,d) in stats.items():
  n.write(f'| {key} | {tri:,} | {sh} | {" × ".join(map(str,d))} |\n')
 n.write("""
Shell counts join matching positions across UV and shading seams. Each file embeds the same three 4096 × 4096 JPEGs at quality 95, with sRGB base color, +Y tangent normal and linear occlusion / roughness / metallic in RGB.

The two view models use the reference bind pose and 49 joint names. All six clips are baked at 60 fps. Arms appear only in the sheet. The second scene in `w-drill.glb` exposes `drill-on`, an upright instance of the same mesh with the magnetic face flush to the door at glTF Z = 0.

## Limitations

No earlier tool meshes were supplied for a size comparison. I sized the tools to the gloved grips. The world reel loses some roundness at close range. The drill hides part of the left glove, and the cutter tips are hard to see straight down the shaft. Buried faces were culled by visibility sampling, which can miss small patches at moving joints.

Rebuild offline with `node blender.mjs make.py` from the project root. Keep `art/` and `refs/` as source inputs.
""")
