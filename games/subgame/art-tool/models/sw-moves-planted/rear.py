from preview import *
from stats import skin
gl=File('refs/sw-planted.glb')
m=build();order=gl.order(m);mesh=gl.mesh()
move=skin(m)
im=Image.new('RGB',(1600,1460),pale)
for j,(n,t) in enumerate([('die',32),('die',64),('die',84),('die',108),('settles',63),('settles',80),('settles',95),('settles',108),('mows',27),('mows',57),('mows2',27),('mows2',57),('beats',24),('beats',48),('open',66),('killed',48)]):
 f=motion(n,t)
 img=render((move(f)[order],*mesh[1:]),400,365,175 if j<8 else 152,23,scale=188,at=a(0,-.19,.49),ss=2,back=pale,clip=True)
 im.paste(img,(j%4*400,j//4*365))
im.save('tmp/rear'+sys.argv[1]+'.jpg',quality=94)
