from preview import *
from stats import skin
gl=File('refs/sw-planted.glb')
m=build();order=gl.order(m);mesh=gl.mesh()
move=skin(m)
im=Image.new('RGB',(1560,1780),pale)
for j,(n,t,ang,el,at) in enumerate([('mows',28,0,18,0),('mows2',28,0,18,0),('mows',50,10,51,0),('mows2',51,30,60,0),('beats',24,2,18,0),('beats',35,0,54,1),('settles',61,44,30,1),('settles',107,62,25,1),('open',65,-15,45,1),('killed',28,-6,17,1),('die',108,120,20,1),('die',108,-45,20,1)]):
 f=motion(n,t)
 img=render((move(f)[order],*mesh[1:]),520,445,ang,el,scale=218,at=a(0,-.47*at,.52),ss=2,back=pale,clip=True)
 im.paste(img,(j%3*520,j//3*445))
im.save('tmp/detail'+sys.argv[1]+'.jpg',quality=94)
