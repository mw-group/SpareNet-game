from readback import *
from proof import render
gl=Game()
im=Image.new('RGB',(1600,1580),'#85817d')
for i,(center,ang,scale) in enumerate([
 ((-.075,-.06,.47),0,549),((-.05,-.08,1.854),-18,621),((0,0,2.816),0,540),
 ((.09,-.065,4.61),145,505),((0,0,6.633),0,672),((0,0,7.245),22,588),
 ((0,0,6.818),110,614),((0,0,.54),102,640),((0,0,7.156),0,550)
 ]):
 k='gather' if False else ('hangs' if i==8 else None)
 a=render(*gl.read(k,73),gl.tex,angle=ang,center=V(*center),size=(530,524),ppm=scale,samples=2)
 im.paste(a,(533*(i%3),526*(i//3)),a)
im.save('tmp/details.png')
