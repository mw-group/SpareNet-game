import numpy as np
from PIL import Image
data=np.fromfile('tmp/paint',np.uint8).reshape(4096,4096,3,3)
for j,key in enumerate(('sand','normal','orm')):Image.fromarray(data[:,:,j].copy()).save('tmp/'+key+'.jpg',quality=95,subsampling=0)
