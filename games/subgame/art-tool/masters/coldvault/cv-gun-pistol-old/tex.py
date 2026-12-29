from PIL import Image
import numpy as np,sys
if 'input' in sys.argv:
 for name in ['steel','wood','patina']:
    ar=np.array(Image.open('sources/'+name+'.png').convert('RGB'))
    print(name,ar.shape,ar.mean((0,1)),ar.std((0,1)))
    with open('tmp/'+name+'.rgb','wb') as f:
        np.array(ar.shape[:2],'i').tofile(f);ar.tofile(f)
else:
 ar=np.fromfile('tmp/rgb.bin','u1').reshape((4096,4096,3,3))[::-1]
 for i,n in enumerate(['Bluing','Normal','ORM']):
    img=Image.fromarray(ar[:,:,i].copy())
    img.save('tmp/'+n+'.jpg',quality=95,subsampling=0)
    img.thumbnail((1100,1100));img.save('tmp/'+n+'.png')
