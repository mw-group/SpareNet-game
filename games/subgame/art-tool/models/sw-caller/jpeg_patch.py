"""Replace selected 8x8 blocks in the Caller's original 4:4:4 baseline JPEG.
Reuse all other quantized coefficients so the face, hands etc. are bit-exact
even after JPEG decoding. DC prediction crosses block boundaries.
"""
from io import BytesIO
from PIL import Image
import numpy as np
import struct


def tables(jpg):
    assert jpg[:2] == b'\xff\xd8'
    p=2
    lut={}
    while True:
        mark=jpg[p+1]
        end=p+2+int.from_bytes(jpg[p+2:p+4],'big')
        data=jpg[p+4:end]
        if mark==0xc4:
            d=lut[data[0]]={}
            j=17
            num=0
            for k,count in enumerate(data[1:17],1):
                for _ in range(count):
                    d[format(num,f'0{k}b')]=data[j]
                    num+=1
                    j+=1
                num*=2
            assert j==len(data)
        elif mark==0xc0:
            assert data==bytes.fromhex("080200020003011100021101031101")
        elif mark==0xda:
            assert data==bytes.fromhex("03010002110311003f00")
            return jpg[:end],lut
        p=end


def blocks(jpg,head,lut):
    assert jpg.startswith(head) and jpg.endswith(b'\xff\xd9')
    scan=jpg[len(head):-2].replace(b'\xff\x00',b'\xff')
    bits=''.join(format(x,'08b') for x in scan)
    pos=0
    def get(table):
        nonlocal pos
        start=pos
        while pos-start<16:
            pos+=1
            code=bits[start:pos]
            if code in table:
                return table[code]
        raise ValueError('Invalid Huffman code')
    prev=[0]*3
    for _ in range(64*64):
        for c in range(3):
            table=int(c!=0)
            s=get(lut[table])
            if s:
                delta=int(bits[pos:pos+s],2)
                if not bits[pos]=='1':delta-=2**s-1
                prev[c]+=delta
                pos+=s
            start=pos
            i=1
            while i<64:
                a=get(lut[16+table])
                if a==0:break
                i+=1+(a>>4)
                pos+=a&15
            yield prev[c],bits[start:pos]
    assert len(bits)-pos<8 and not bits[pos:].strip('1')


def cuff_blocks(source, rgb):
    """Two rows of bright cuff share JPEG blocks with the first hand pixels.
    Keep the original chroma and find luminance blocks which decode exactly
    to the original bottom half. Vary only the paint above the wrist.
    """
    def luma(data):
        im=Image.open(BytesIO(data))
        im.draft('L',im.size)
        return np.asarray(im)
    old=luma(source)
    new=np.asarray(Image.fromarray(rgb).convert('L'))
    rng=np.random.default_rng(11)
    result={}
    for x in range(0,184,8):
        if old[256:258,x:x+8].max()<155:continue
        goal=old[256:264,x:x+8].copy()
        goal[:3]=new[256:259,x:x+8]
        for _ in range(100):
            candidates=np.tile(goal,(4096,1,1)).astype(np.int16)
            candidates[:,:4]+=rng.integers(-6,7,(4096,4,8))
            m=candidates.reshape(64,64,8,8).transpose(0,2,1,3).reshape(512,512)
            m=m.clip(0,255).astype(np.uint8)
            buf=BytesIO()
            Image.fromarray(m).save(buf,'JPEG',quality=99)
            decoded=luma(buf.getvalue()).reshape(64,8,64,8).transpose(0,2,1,3).reshape(4096,8,8)
            ok=(decoded[:,4:]==goal[None,4:]).all((1,2))
            if ok.any():
                result[32*64+x//8]=candidates[ok][0].clip(0,255).astype(np.uint8)
                break
        else:
            raise ValueError('Cannot protect wrist pixels')
    return result


def replace(source, rgb, select):
    head,lut=tables(source)
    cuffs=cuff_blocks(source,rgb)
    rgb=rgb.copy()
    for idx,block in cuffs.items():
        x=(idx%64)*8
        rgb[256:264,x:x+8]=block[:,:,None]
    b=BytesIO()
    Image.fromarray(rgb).save(b,'JPEG',quality=99,subsampling=0,optimize=False)
    fresh=b.getvalue()
    assert tables(fresh)==(head,lut)
    encode=[{v:k for k,v in lut[i].items()} for i in (0,1,1)]
    prev=[0]*3
    stream=[]
    assert select.shape==(64,64)
    pairs=zip(blocks(source,head,lut),blocks(fresh,head,lut),strict=True)
    for i,pair in enumerate(pairs):
        c=i%3
        dc,ac=pair[int(select.flat[i//3] or (c==0 and i//3 in cuffs))]
        delta=dc-prev[c]
        prev[c]=dc
        s=abs(delta).bit_length()
        stream.append(encode[c][s])
        if s:
            stream.append(format(delta if delta>0 else 2**s-1+delta,f'0{s}b'))
        stream.append(ac)
    bits=''.join(stream)
    bits+='1'*(-len(bits)%8)
    scan=int(bits,2).to_bytes(len(bits)//8,'big').replace(b'\xff',b'\xff\x00')
    # Standard JPEG comments fill the released space. No change to even
    # a single offset, alignment byte, or length in the GLB.
    size=len(source)-len(head)-len(scan)-2
    comment=b''
    while size:
        n=min(65537,size)
        if size-n in (1,2,3): n-=4
        assert n>=4, 'image exceeds original reserved length'
        label=b'Caller / ink on cloth. Padding to preserve original GLB offsets.'
        comment+=b'\xff\xfe'+struct.pack('>H',n-2)+label[:n-4].ljust(n-4)
        size-=n
    final=head[:20]+comment+head[20:]+scan+b'\xff\xd9'
    assert len(source)==len(final)
    pixels=lambda data:np.asarray(Image.open(BytesIO(data)))
    protect=np.repeat(np.repeat(~select,8,0),8,1)
    compare=~protect
    for idx in cuffs:
        x=(idx%64)*8
        protect[256:260,x:x+8]=False
    out=pixels(final)
    assert np.array_equal(out[protect],pixels(source)[protect])
    assert np.array_equal(out[compare],pixels(fresh)[compare])
    print(f'Untouched {protect.sum():,} pixels exactly. JPEG padding {len(comment):,} bytes.')
    return final
