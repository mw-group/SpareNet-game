"""Keep the image's original byte range, including all GLB offsets and padding."""
from pathlib import Path
from hashlib import sha256
from io import BytesIO
import struct
import numpy as np
from PIL import Image
from preserve import scan, blocks
from raster import Model
from asset import read,raw

SOURCE=Path('accepted/sw-ahead2.glb')
DELIVERY=Path('out/sw-ahead2.glb')
REFERENCE=Path('refs/sw-ahead.glb')
BASE_HASH='4787ccbd78f46517961a384c91f25e36fcbbf74bfd2fca6a0870b0f5368d442b'

def digest(data):
    return sha256(data).hexdigest()

def span(path):
    doc,buf=read(path)
    iv=doc['images'][0]['bufferView']
    view=doc['bufferViews'][iv]
    offset=path.stat().st_size-len(buf)+view['byteOffset']
    return offset,offset+view['byteLength'],iv

def pack(before,painting,mask):
    # Both encoders use baseline 4:2:0, IJG 98 and the standard code tables.
    # Carry out a coefficient transplant, avoiding a global JPEG round trip.
    original=Path('tmp/unpick.jpg')
    changed=Path('tmp/mended.jpg')
    original.write_bytes(before)
    Image.fromarray(painting).save(changed, quality=98, subsampling=2)
    assert Image.open(original).quantization==Image.open(changed).quantization
    header,tab,a=scan(original)
    _,newtab,b=scan(changed)
    assert tab==newtab
    affected=mask.reshape(64,2,8,64,2,8).any((2,5)).transpose(0,2,1,3).reshape(-1,4)
    chroma=affected.any(1).reshape(64,64)
    # Retain original chroma where an MCU touches another garment's padding.
    chroma[32:,12]=False
    chroma[19,32:]=False
    chroma[31,:30]=False
    chosen=np.c_[affected, np.repeat(chroma.reshape(-1,1),2,axis=1)].ravel()
    seq=[]
    dc=[0,0,0]
    for hit,old,new in zip(chosen,blocks(a,tab),blocks(b,tab),strict=True):
        channel,val,ac=new if hit else old
        delta=val-dc[channel]
        dc[channel]=val
        n=abs(delta).bit_length()
        seq.append(tab[int(channel!=0)][1][n])
        if n:seq.append(format(delta if delta>0 else delta+(1<<n)-1,f'0{n}b'))
        seq.append(ac)
    bits=''.join(seq)
    bits+='1'*(-len(bits)%8)
    payload=int(bits,2).to_bytes(len(bits)//8,'big').replace(b'\xff',b'\xff\x00')
    # The lighter repairs require fewer bytes. A standard JPEG comment
    # fills that space so that even the untouched JSON can pass verbatim.
    space=len(before)-len(header)-len(payload)-2
    print('JPEG comment space',space,'bytes. Patched 8 x 8 blocks',affected.sum())
    assert 4<=space<65538,space
    comment=b'\xff\xfe'+struct.pack('>H',space-2)+b'SW-AHEAD II  /  Linen'.ljust(space-4)[:space-4]
    return header[:20]+comment+header[20:]+payload+b'\xff\xd9'

def replace(accepted,painting,mask):
    original=SOURCE.read_bytes()
    assert digest(original)==BASE_HASH
    lo,hi,_=span(SOURCE)
    assert original[lo:hi]==accepted.jpeg
    encoded=pack(accepted.jpeg,painting,mask)
    assert len(encoded)==hi-lo
    Image.open(BytesIO(encoded)).load()
    output=original[:lo]+encoded+original[hi:]
    temp=Path('tmp/revised.glb')
    temp.write_bytes(output)
    report=verify(temp,mask)
    temp.replace(DELIVERY)
    assert DELIVERY.read_bytes()==output
    return report

def components(pos,f):
    pts,index=np.unique(pos,axis=0,return_inverse=True)
    sets=[{i} for i in range(len(pts))]
    for tri in index.reshape(-1)[f]:
        a,b,c=(sets[j] for j in tri)
        if a is b and b is c: continue
        combined=a|b|c
        for i in combined:sets[i]=combined
    return len({id(q) for q in sets})

def verify(path=DELIVERY,mask=None):
    doc,buf=read(path)
    baseline,bin0=read(SOURCE)
    x,y,num=span(path)
    src=SOURCE.read_bytes()
    out=path.read_bytes()
    assert digest(src)==BASE_HASH and (x,y,num)==span(SOURCE)
    assert len(out)==len(src) and baseline==doc
    # Direct equality on all bytes before and after the JPEG, including
    # chunk headers, JSON, every accessor, inter-view padding and alignment.
    assert src[:x]==out[:x] and src[y:]==out[y:] and src[x:y]!=out[x:y]
    views=[k for k in range(len(doc['bufferViews'])) if k!=num]
    for k in views:
        assert raw(doc,buf,k)==raw(baseline,bin0,k)
    old=Model(SOURCE)
    new=Model(path)
    assert old.texture.shape==new.texture.shape==(1024,1024,3)
    diff=(old.texture!=new.texture).any(2)
    if mask is not None:
        # JPEG chroma is subsampled, with a one-pixel interpolation footprint.
        affected=mask.reshape(64,16,64,16).any((1,3)).repeat(16,0).repeat(16,1)
        for d in [0,1]:
            affected=affected|np.roll(affected,1,d)|np.roll(affected,-1,d)
        assert not diff[~affected].any()
    protected={'face / hair':[(0,0,496,314),(520,912,590,982)],
               'case / tally marks':[(817,511,1024,863),(887,968,979,1023)],
               'sword':[(818,863,1024,910),(980,968,1024,1024)],
               'belt / torso / plate':[(475,319,1024,510)],
               'hands':[(402,831,811,908),(590,912,887,1024)],
               'other leg':[(202,512,401,1024)]}
    for name,rects in protected.items():
        for i,j,right,bottom in rects:
            assert not diff[j:bottom,i:right].any(),name
    parts=[]
    for v,n,u,j,w,f in new.meshes:parts.append((len(f),components(v,f)))
    assert parts==[(3350,5),(104,1),(44,1)]
    assert len(new.joints)==32 and list(new.motion)==['stay','talk','stand','flinch','count']
    print('Verified',len(views),'non-image views. Unchanged',len(src)-(y-x),'bytes.')
    print('Decoded pixels changed',diff.sum(),'Protected',', '.join(protected))
    return dict(first=x,last=y,views=len(views),total=len(out),hash=digest(out[:x]+out[y:]),
                glb=digest(out),pixels=int(diff.sum()),parts=parts)

if __name__=='__main__':
    print(verify())
