WIDTH,HEIGHT=1600,2200
# center, fit, turn, elevation
groups=[
 ('snowman',54,126,749,[(247,402,375,433,-16,4),(625,402,332,412,-151,12)]),
 ('sled',825,126,722,[(1061,302,458,230,62,17),(1320,532,438,212,-120,20)]),
 ('flags',54,670,749,[(414,887,683,283,5,2),(438,1190,663,272,-160,6)]),
 ('fence',825,670,722,[(1189,887,685,269,-11,6),(1189,1182,685,259,163,8)]),
 ('lever',54,1360,295,[(130,1595,117,337,17,10),(269,1595,107,337,-147,15)]),
 ('lever-base',377,1360,527,[(503,1597,246,346,20,11),(776,1597,246,346,-142,20)]),
 ('star',939,1360,608,[(1085,1595,286,311,9,53),(1401,1595,282,307,-138,36)]),
 ('whirl',54,1797,407,[(157,2012,166,313,12,7),(353,2012,166,313,-143,15)]),
 ('whirl-sails',493,1797,1054,[(753,2012,480,323,28,55),(1285,2012,480,323,-135,-40)])]
if __name__=='__main__':
 from PIL import Image,ImageDraw,ImageFont,ImageFilter
 import numpy as np,json
 counts=json.load(open('tmp/stats.json'))
 p=Image.open('tmp/models.png')
 # Paper ground. No shadow, lighting or correction over model pixels.
 rng=np.random.default_rng(5)
 a=np.asarray([251,244,230],float)+rng.normal(0,.74,(HEIGHT,WIDTH,1))
 paper=Image.fromarray(np.uint8(a)).convert('RGBA')
 paper.alpha_composite(p.resize(paper.size,Image.Resampling.LANCZOS))
 layer=Image.new('RGBA',(WIDTH*2,HEIGHT*2))
 def label(x,y,s,sz,c,anchor='lm',heavy=0,track=0):
  font=ImageFont.load_default(size=2*sz)
  d=ImageDraw.Draw(layer)
  if not track:d.text((2*x,2*y),s,font=font,anchor=anchor,fill=c,stroke_width=heavy,stroke_fill=c)
  else:
   for char in s:
    d.text((2*x,2*y),char,font=font,anchor='lm',fill=c,stroke_width=heavy,stroke_fill=c)
    x+=d.textlength(char,font=font)*.5+track
 def rule(x1,y1,x2,y2,c,thick=1):
  ImageDraw.Draw(layer).line((2*x1,2*y1,2*x2,2*y2),fill=c,width=2*thick)
 ink='#25465a';rust='#a0492c';sep='#d9c7aa'
 label(52,62,'The High Pass',50,ink,heavy=1)
 label(432,69,'VILLAGE PROPS',18,rust,heavy=0,track=2.5)
 label(1546,69,'UNLIT    /    512 x 512 PREVIEW',18,ink,anchor='rm')
 rule(53,101,1547,101,sep,2)
 rule(53,101,126,101,rust,3)
 for n,(k,x,y,w,_) in enumerate(groups):
  if n>=2:rule(x,y-16,x+w,y-16,sep)
  label(x+1,y+17,'%02d'%(n+1),19,rust,heavy=1)
  label(x+49,y+16,'m4-'+k,27,ink,heavy=1)
  label(x+w-6,y+17,str(counts[k][0])+' tris',17,'#71574b',anchor='rm')
 paper.alpha_composite(layer.resize(paper.size,Image.Resampling.LANCZOS))
 paper.convert('RGB').save('out/sheet.png')
 paper.convert('RGB').resize((960,1320),Image.Resampling.LANCZOS).save('tmp/proof.png')
