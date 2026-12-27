"""seams.py in.glb out.glb: the pale streaks where front and side paint meet (coat, sleeves, wraps) are covered with the cloth beside them, mirrored."""
import io,json,struct,sys
import numpy as np
from PIL import Image,ImageFilter
b=open(sys.argv[1],'rb').read();n=struct.unpack('<I',b[12:16])[0];d=json.loads(b[20:20+n]);bn=b[28+n:]
v=d['bufferViews'][d['images'][0]['bufferView']];o=v.get('byteOffset',0)
a=np.asarray(Image.open(io.BytesIO(bn[o:o+v['byteLength']])).convert('L')).astype('f4').copy()
def fill(x0,x1,y0,y1,lo,hi):
    """columns x0..x1 from the mirrored strips on both sides, which stay inside lo..hi"""
    w=x1-x0;src=a.copy()
    for x in range(x0,x1):
        l=2*x0-1-x;r=2*x1-x;k=(x-x0+.5)/w
        L=src[y0:y1,l] if l>=lo else None;R=src[y0:y1,r] if r<hi else None
        k=np.clip((k-.35)/.3,0,1)
        a[y0:y1,x]=R if L is None else L if R is None else L*(1-k)+R*k
for m in (0,512):
    fill(m+108,m+152,258,600,m+2,m+511); fill(m+360,m+406,258,600,m+2,m+511)
    for c in (0,128):
        s=m+c
        fill(s+50,s+78,616,868,s+2,s+127)
        fill(s+1,s+20,616,868,s+1,s+127); fill(s+108,s+127,616,868,s+1,s+127)
        fill(s+256+27,s+256+45,616,955,s+257,s+383); fill(s+256+82,s+256+106,616,955,s+257,s+383)
    # the bare tops of the sleeves are cloth too
    for s in (m,m+128): a[614:690,s:s+128]*=(.6+.4*np.clip((np.arange(76)-46)/30,0,1))[:,None]
# nothing is quite white
a=np.where(a>165,165+(a-165)*.35,a)
if len(sys.argv)>3: Image.fromarray(a.astype('u1')).save(sys.argv[3])
pic=io.BytesIO();Image.fromarray(a.clip(0,255).astype('u1')).convert('RGB').save(pic,'JPEG',quality=95)
parts,at=[],0
for w in d['bufferViews']:
    q=pic.getvalue() if w is v else bn[w.get('byteOffset',0):w.get('byteOffset',0)+w['byteLength']]
    w['byteOffset'],w['byteLength']=at,len(q);q+=b'\0'*(-len(q)%4);parts.append(q);at+=len(q)
d['images'][0]['mimeType']='image/jpeg';d['buffers'][0]['byteLength']=at
j=json.dumps(d,separators=(',',':')).encode();j+=b' '*(-len(j)%4);z=b''.join(parts)
open(sys.argv[2],'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(z))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(z),0x4E4942)+z)
