from PIL import Image,ImageDraw
import sys
def contact(names,w=548,fn='tmp/contact.png',cols=3):
 h=w*9//16
 out=Image.new('RGB',(w*cols,(h+24)*((len(names)+cols-1)//cols)),(171,165,145));d=ImageDraw.Draw(out)
 for i,n in enumerate(names):
  im=Image.open('tmp/'+n+'.png').convert('RGBA').resize((w,h))
  x=i%cols*w;y=i//cols*(h+24)
  out.paste(im,(x,y),im.getchannel('A'))
  d.rectangle([x,y+h,x+w,y+h+23],fill='#23272c')
  d.text((x+10,y+h+3),n)
 out.save(fn)
if __name__=='__main__':contact(sys.argv[1:] or 'idle32 run8 fire2 aim-idle0 reload19 reload44 reload-empty77 look25 look62 bolt9 bolt16 bolt21 draw0 away12 reload31 reload14'.split())
