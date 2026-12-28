"""Contact sheet from unlit GLB renders. Input views are rendered at 2x."""
from PIL import Image,ImageDraw,ImageFont
def compose():
 cream=(248,242,226)
 ink=(45,69,111)
 gold=(224,149,46)
 base=Image.new('RGB',(3200,3480),cream)
 draw=ImageDraw.Draw(base)
 def rect(x,y,w,h,c):draw.rectangle((2*x,2*y,2*(x+w)-1,2*(y+h)-1),fill=c)
 def txt(x,y,words,sz,style=5,anchor='lm',color=ink):
  font=ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',sz*2,index=style)
  draw.text((2*x,2*y),words,anchor=anchor,fill=color,font=font)
 rect(0,0,1600,10,ink)
 rect(0,10,1600,4,gold)
 def dot(x,y,r):draw.ellipse((2*(x-r),2*(y-r),2*(x+r),2*(y+r)),fill=ink)
 dot(64,57,10)
 for i in (-1,1):
  for j in (-1,1):dot(64+i*15,57+j*11,4.5)
 txt(105,57,'Bathhouse Hall',41)
 txt(1386,59,'T A B L E   T E N N I S',16,anchor='rm')
 rect(1410,50,2,19,gold)
 txt(1556,56,'room2',30,2,anchor='rm')
 rect(40,95,1520,2,(224,212,189))
 def render(key,x,y,w,h):
  b=Image.open('tmp/s'+key+'.png').convert('RGB')
  if b.size!=(w*2,h*2):b=b.resize((w*2,h*2),Image.Resampling.LANCZOS)
  base.paste(b,(x*2,y*2))
 render('serve',0,98,1600,636)
 render('return',0,744,1600,636)
 for i,k in enumerate(('valve','pendant','cedar')):render(k,i*536,1390,528,336)
 rect(0,1730,1600,10,ink)
 rect(0,1726,1600,4,gold)
 base.resize((1600,1740),Image.Resampling.LANCZOS).save('out/sheet.png')
if __name__=='__main__':compose()
