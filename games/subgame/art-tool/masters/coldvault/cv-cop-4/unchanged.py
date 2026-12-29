"""Exact comparison of render-visible corners below the material cut."""
from verify import *
from PIL import Image
def extract(name,old):
    g,b=read(('tmp/approved/' if old else 'out/')+name+'.glb')
    prim=g['meshes'][0]['primitives'][0]
    T=grab(g,b,prim['indices']).reshape(-1,3)
    attrs={k:grab(g,b,i) for k,i in prim['attributes'].items()}
    if name.endswith('far'):
        T=T[attrs['TEXCOORD_0'][T][:,:,1].mean(1)<.75]
    tex=[buf(g,b,i['bufferView']) for i in g['images'][:3]]
    return {k:v[T] for k,v in attrs.items()},tex
def fingerprint(name,old=False):
    import hashlib
    attrs,images=extract(name,old)
    def digest(data):return hashlib.sha256(data).hexdigest()
    hashes={k:digest(a.tobytes()) for k,a in attrs.items()}
    for j,image in enumerate(images):
        if name.endswith('far'):
            image=np.asarray(Image.open(io.BytesIO(image)))[:768].tobytes()
        hashes['map'+str(j)]=digest(image)
    return hashes,len(attrs['POSITION'])
def comparebody():
    with open('body-hashes.json') as f: original=json.load(f)
    info=[]
    for name,ref in original.items():
        result,count=fingerprint(name)
        for k,code in ref.items():
            assert result[k]==code, (name,k,'changed from approved build')
        print(name,count,'body triangles and maps unchanged')
        info.append(count)
    return info
if __name__=='__main__':comparebody()
