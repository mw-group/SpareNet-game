"""Combine the two supplied colour maps, leaving the body's JPEG blocks intact.
Both inputs use baseline JFIF 4:2:0. Copy coefficients, including absolute DC values.
Only the new tiles require a lossy encode. No painting or rebake.
"""
from asset import *
from PIL import Image,ImageDraw,ImageFilter
from io import BytesIO

def decode(jpg):
    i=2;tables={}
    while True:
        assert jpg[i]==255
        tag=jpg[i+1];l=int.from_bytes(jpg[i+2:i+4],'big')
        chunk=jpg[i+4:i+2+l];i+=2+l
        if tag==218:break
        if tag!=196:continue
        while chunk:
            name=chunk[0];d={};val=0;k=17
            for size,num in enumerate(chunk[1:17],1):
                for j in range(num):
                    d[format(val,'0%db'%size)]=chunk[k];val+=1;k+=1
                val*=2
            tables[name]=d;chunk=chunk[k:]
    data=jpg[i:-2].replace(b'\xff\0',b'\xff')
    bits=format(int.from_bytes(data,'big'),'0%db'%(8*len(data)))
    cursor=0;dc=[0]*3
    def take(n):
        nonlocal cursor
        cursor+=n
        return bits[cursor-n:cursor]
    def code(tab):
        s=''
        for n in range(16):
            s+=take(1)
            if s in tab:return tab[s]
        raise ValueError(s)
    blocks=[]
    for index in range(4096):
        block=[]
        for c in [0,0,0,0,1,2]:
            n=code(tables[min(c,1)])
            if n:
                s=take(n)
                dc[c]+=int(s,2)-(2**n-1 if s[0]=='0' else 0)
            ac=[];j=1
            while j<64:
                a=code(tables[16+min(c,1)])
                ac.append((a,take(a%16)))
                j+=a//16+1
                if not a:break
            block.append((dc[c],ac))
        blocks.append(block)
    assert len(bits)-cursor<8
    return jpg[:i],{k:{v:u for u,v in t.items()} for k,t in tables.items()},blocks

def splice(old,new,mask):
    _,_,orig=decode(old)
    hdr,tables,patch=decode(new)
    out=[];dc=[0]*3
    for i,changed in enumerate(mask.ravel()):
        block=(patch if changed else orig)[i]
        for c,(value,ac) in zip([0,0,0,0,1,2],block):
            diff=value-dc[c];dc[c]=value
            n=abs(diff).bit_length()
            out.append(tables[min(c,1)][n])
            if n:out.append(format(diff if diff>0 else diff+2**n-1,'0%db'%n))
            tab=tables[min(c,1)+16]
            for a,val in ac:
                out.extend([tab[a],val])
    b=''.join(out);b+='1'*(-len(b)%8)
    return hdr+int(b,2).to_bytes(len(b)//8,'big').replace(b'\xff',b'\xff\0')+b'\xff\xd9'

def mask(m,uv):
    im=Image.new('L',(1024,1024))
    d=ImageDraw.Draw(im)
    for tri in uv[m['F']]:d.polygon([tuple(s) for s in tri],fill=255)
    return im

def build():
    a=Image.open(BytesIO(body.jpg()))
    w=Image.open(BytesIO(weapon.jpg()))
    base=a.copy();used=mask(body.geo[0],body.geo[0]['TEXCOORD_0']*1024)
    tiles=np.zeros((64,64),bool)
    m=weapon.geo[0];uv=m['TEXCOORD_0']*512
    target=np.zeros_like(uv)
    for src,dst in [
        ((0,0,512,144),(528,144,480,112)),
        ((0,275,512,349),(16,0,512,64)),
        ((0,152,173,267),(528,272,144,80)),
        ((178,150,300,269),(688,272,112,96)),
        ((304,144,512,231),(672,384,192,80)),
        ((406,462,456,512),(816,288,48,48))]:
        u,v,r,b=src;x,y,width,height=dst
        region=(uv[:,0]>=u)&(uv[:,0]<=r)&(uv[:,1]>=v)&(uv[:,1]<=b)
        assert region.any()
        target[region]=(uv[region]-[u,v])*[width/(r-u),height/(b-v)]+[x,y]
        tiles[y//16:(y+height)//16,x//16:(x+width)//16]=True
        tile=w.crop(src).resize((width,height),Image.Resampling.LANCZOS)
        base.paste(tile,(x,y))
    assert target.min()>0
    inside=mask(m,target)
    assert not (np.asarray(inside)&np.asarray(used.filter(ImageFilter.MaxFilter(17)))).any()
    assert not (np.asarray(used.filter(ImageFilter.MaxFilter(5))).reshape(64,16,64,16).max((1,3))&tiles).any()
    buffer=BytesIO();base.save(buffer,format='JPEG',qtables=a.quantization,subsampling=2)
    jpg=splice(body.jpg(),buffer.getvalue(),tiles)
    after=Image.open(BytesIO(jpg))
    assert np.all(np.asarray(a)[np.asarray(used)>0]==np.asarray(after)[np.asarray(used)>0])
    print('verified: byte-identical decoded RGB under all body triangles', len(jpg))
    open('tmp/shared.jpg','wb').write(jpg)
    np.save('tmp/uv.npy',target/1024)
if __name__=='__main__':build()
