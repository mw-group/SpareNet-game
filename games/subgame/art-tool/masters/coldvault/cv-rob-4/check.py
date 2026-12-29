import json,struct,numpy as np
def read(f):
 b=open(f,'rb').read()
 n=struct.unpack_from('<I',b,12)[0]
 g=json.loads(b[20:20+n])
 return g,b[28+n:]
