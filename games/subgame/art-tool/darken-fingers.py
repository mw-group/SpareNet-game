# Paints the fingers of a figure darker (light strands cannot be seen before a pale floor): python3 darken-fingers.py <in.glb> <out.glb> <0..1>
import json,struct,io,sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
p,out=sys.argv[1:3]; b=open(p,'rb').read();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);B=bytearray(b[28+n:])
def acc(i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];w={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];T={5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']];s=np.dtype(T).itemsize*w;st=v.get('byteStride') or s;o=v.get('byteOffset',0)+a.get('byteOffset',0)
    r=np.stack([np.frombuffer(bytes(B[o+k*st:o+k*st+s]),T) for k in range(a['count'])]).astype(float);return r/{5121:255,5123:65535}.get(a['componentType'],1) if a.get('normalized') else r
nd=[x for x in j['nodes'] if 'mesh' in x and 'skin' in x][0];pr=j['meshes'][nd['mesh']]['primitives'][0];sk=j['skins'][nd['skin']]['joints'];names=[j['nodes'][i]['name'] for i in sk]
F=[i for i,x in enumerate(names) if any(w in x.lower() for w in('fing','thumb','strand','tip','digit'))];
J=acc(pr['attributes']['JOINTS_0']).astype(int);W=acc(pr['attributes']['WEIGHTS_0']);U=acc(pr['attributes']['TEXCOORD_0']);I=acc(pr['indices']).astype(int).ravel().reshape(-1,3)
f=(W*np.isin(J,F)).sum(1)
im=j['images'][0];v=j['bufferViews'][im['bufferView']];o=v.get('byteOffset',0);img=Image.open(io.BytesIO(bytes(B[o:o+v['byteLength']]))).convert('RGB');S=img.size[0]
m=Image.new('L',img.size,0);d=ImageDraw.Draw(m)
for t in I:
    if f[t].mean()>.4: d.polygon([tuple(U[k]*S) for k in t],fill=255,outline=255)
m=m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(3));A=np.asarray(img).astype(float);M=np.asarray(m)[...,None]/255
sel=M[...,0]>.9;print('light',np.percentile(A[sel].mean(1),[10,50,90]).round())
C=A*(1-M)+M*(A*float(sys.argv[3]));r=Image.fromarray(C.clip(0,255).astype('uint8'));q=io.BytesIO();r.save(q,'JPEG',quality=92);q=q.getvalue()
o2=len(B)+(-len(B)%4);B+=b'\0'*(o2-len(B))+q;B+=b'\0'*(-len(B)%4)
# the old picture is cut out when it lies at the end, else it stays: put the new one into its place if it fits
if len(q)<=v['byteLength']: B=B[:o2];B[o:o+len(q)]=q;v['byteLength']=len(q)
else: j['bufferViews'].append({'buffer':0,'byteOffset':o2,'byteLength':len(q)});im['bufferView']=len(j['bufferViews'])-1
j['buffers'][0]['byteLength']=len(B);t=json.dumps(j,separators=(',',':')).encode();t+=b' '*(-len(t)%4)
open(out,'wb').write(b'glTF'+struct.pack('<II',2,28+len(t)+len(B))+struct.pack('<I',len(t))+b'JSON'+t+struct.pack('<I',len(B))+b'BIN\0'+bytes(B));print(len(b),20+len(t)+8+len(B))
