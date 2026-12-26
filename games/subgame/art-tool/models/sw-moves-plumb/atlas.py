"""Fit the weapon's two UV bands in unoccupied MCU rectangles. The entropy
stream outside those rectangles is copied, correcting only DC predictors."""
from gl import *
import io
from PIL import Image,ImageDraw,ImageFilter

def scan(buf):
    start=2
    while buf[start:start+2]!=b'\xff\xda':
        start+=2+int.from_bytes(buf[start+2:start+4],'big')
    return start+2+int.from_bytes(buf[start+2:start+4],'big')
def tables(buf):
    h={}
    for ii in range(len(buf)-2):
        if buf[ii:ii+2]!=b'\xff\xc4':continue
        key=buf[ii+4];tab=h[key]={}
        j=ii+21;bits=0
        for i,n in enumerate(buf[ii+5:ii+21]):
            for a in range(n):
                tab[f'{bits:0{i+1}b}']=buf[j];bits+=1;j+=1
            bits*=2
    return h
def blocks(buf):
    start=scan(buf)
    h=tables(buf[:start]);bits=''.join(f'{b:08b}' for b in buf[start:-2].replace(b'\xff\x00',b'\xff'))
    k=0;pred=[0]*3
    for i in range(4096):
        for c in (0,0,0,0,1,2):
            t=int(c!=0)
            def read(key):
                nonlocal k
                tab=h[key]
                j=k+1
                while bits[k:j] not in tab:j+=1
                a=tab[bits[k:j]];k=j
                return a
            size=read(t)
            if size:
                v=int(bits[k:k+size],2);k+=size
                pred[c]+=v if v>=1<<(size-1) else v-(1<<size)+1
            ac=k;cnt=1
            while cnt<64:
                a=read(t+16)
                if not a:break
                cnt+=1+(a>>4);k+=a&15
            yield pred[c],bits[ac:k]
def repack(b0,b1,which):
    header=b0[:scan(b0)]
    tables0=tables(header)
    assert tables0==tables(b1[:scan(b1)])
    dec=[blocks(b0),blocks(b1)]
    pred=[0]*3;payload=[]
    inv=[{v:k for k,v in tables0[i].items()} for i in range(2)]
    for i in range(4096):
        for c in (0,0,0,0,1,2):
            dc,ac=[next(a) for a in dec][which[i]]
            d=dc-pred[c];pred[c]=dc
            n=abs(d).bit_length()
            payload.extend([inv[int(c!=0)][n],f'{d if d>0 else d+(1<<n)-1:0{n}b}' if n else '',ac])
    s=''.join(payload);s+='1'*(-len(s)%8)
    return header+int(s,2).to_bytes(len(s)//8,'big').replace(b'\xff',b'\xff\x00')+b'\xff\xd9'
def prepare():
    human=GL('refs/sw-body');weapon=GL('refs/sw-plumb')
    src=Image.open(io.BytesIO(human.img));p=Image.open(io.BytesIO(weapon.img))
    patch=Image.new('RGB',src.size);which=[0]*4096
    for (x,y,w,h,aa,bb) in [(528,192,272,160,0,380),(0,0,400,64,380,512)]:
        patch.paste(p.crop((0,aa,512,bb)).resize((w,h),Image.Resampling.LANCZOS),(x,y))
        for j in range(y//16,(y+h)//16):
            for i in range(x//16,(x+w)//16):which[64*j+i]=1
    io2=io.BytesIO();patch.save(io2,format='JPEG',qtables=src.quantization,subsampling=2)
    out=repack(human.img,io2.getvalue(),which)
    mask=Image.new('L',src.size);dr=ImageDraw.Draw(mask)
    xyz,u,tr,_=human.mesh(0)
    for tri in u[tr]*1024:dr.polygon(tri.ravel().tolist(),fill=255)
    assert not np.any((np.asarray(src)!=np.asarray(Image.open(io.BytesIO(out))))[np.asarray(mask.filter(ImageFilter.MaxFilter(17)))>0])
    open('tmp/atlas.jpg','wb').write(out)
    print('Shared atlas, unmodified decoded RGB throughout body + 8 px margin')
if __name__=='__main__':prepare()
