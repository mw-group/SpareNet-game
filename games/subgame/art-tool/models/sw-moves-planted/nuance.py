from preview import *
from stats import skin
gl=File('refs/sw-planted.glb')
m=build();order=gl.order(m);mesh=gl.mesh()
move=skin(m)
im=Image.new('RGB',(1480,1260),pale)
for j,(n,t) in enumerate([('notice',0),('notice',8),('notice',17),('notice',23),('hurt',3),('hurt',5),('hurt',7),('hurt',11),('killed',0),('killed',22),('killed',32),('killed',48)]):
 f=motion(n,t)
 img=render((move(f)[order],*mesh[1:]),370,420,0 if j<8 else 16,5 if j<8 else 29,scale=258 if j<8 else 175,at=a(0,-.26 if j<8 else -1.35,.63 if j<8 else .44),ss=2,back=pale,clip=True)
 im.paste(img,(j%4*370,j//4*420))
im.save('tmp/nuance'+sys.argv[1]+'.jpg',quality=94)
