from PIL import Image
import glob,re
s=Image.new('RGB',(7*278,6*293),'#38445A')
for j,clip in enumerate(['idle','walk','attack','hit','melt','rise']):
 for i,path in enumerate(sorted(glob.glob('tmp/'+clip+'*.png'),key=lambda p:int(re.findall(r'\d+',p)[0]))):
  im=Image.open(path);im.thumbnail((278,293));s.paste(im,(i*278,j*293),im)
s.save('tmp/motion.png')
