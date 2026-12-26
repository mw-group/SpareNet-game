"""Keep original quantized coefficients on the portrait, hair, cuffs and fists.

Both JPEGs use the same baseline Huffman and quantization tables. Splice
untouched 8x8 blocks, updating the DC predictors at the boundaries. Leave
room for bilinear sampling and for the 4:2:0 upsampler around the keep masks.
"""
import io
from functools import lru_cache
import numpy as np
from PIL import Image
from robe_glb import GLB,ACCEPTED

def protected(src):
    mask=np.zeros(src.tex.shape[:2],bool)
    for mesh,n in [(src.models[0],314),(src.models[2],884)]:
        uv=mesh['TEXCOORD_0'][mesh['f'][:n]]*768
        for a,b in zip(np.rint(uv.min(1)).astype(int),np.rint(uv.max(1)).astype(int)):
            mask[a[1]-2:b[1]+2,a[0]-2:b[0]+2]=True
    return mask

def tables(header):
    start=0
    dc,look={},{}
    while (p:=header.find(b'\xff\xc4',start))>=0:
        start=p+2+int.from_bytes(header[p+2:p+4],'big')
        key=header[p+4]
        lut=[None]*65536
        code=0
        ptr=p+21
        for size,count in enumerate(header[p+5:p+21],1):
            code*=2
            for val in header[ptr:ptr+count]:
                w=1<<(16-size)
                lut[w*code:w*(code+1)]=[(size,val)]*w
                if key<2:
                    dc[key,val]=format(code,'0%db'%size)
                code+=1
            ptr+=count
        look[key]=lut
    return dc,look

def parse(jpg):
    pos=jpg.index(b'\xff\xda')
    start=pos+2+int.from_bytes(jpg[pos+2:pos+4],'big')
    header=jpg[:start]
    scan=jpg[start:-2].replace(b'\xff\x00',b'\xff')
    assert jpg[-2:]==b'\xff\xd9'
    bits=np.unpackbits(np.frombuffer(scan+b'\xff\xff\xff',np.uint8))
    string=(bits+48).tobytes().decode('ascii')
    # Huffman lookahead at each possible bit offset
    words=np.zeros(len(bits),np.uint16)
    for s in range(8):
        temp=np.packbits(bits[s:]).astype(np.uint16)
        words[s:-8:8]=(temp[:-1]<<8)|temp[1:]
    dc,look=tables(header)
    cur=0
    prev=[0]*3
    blocks=[]
    for tile in range(48*48):
        for channel in [0,0,0,0,1,2]:
            k=min(1,channel)
            n,b=look[k][words[cur]]
            cur+=n
            if b:
                diff=int(string[cur:cur+b],2)
                if diff<(1<<(b-1)):
                    diff-=(1<<b)-1
                prev[channel]+=diff
                cur+=b
            base=cur
            i=1
            lut=look[k+16]
            while i<64:
                n,rs=lut[words[cur]]
                cur+=n+(rs&15)
                if rs==0:break
                i+=1+(rs>>4)
            blocks.append((channel,prev[channel],string[base:cur]))
    assert 0<=len(scan)*8-cur<8
    return header,dc,blocks

@lru_cache
def original():
    src=GLB(ACCEPTED)
    mask=protected(src)
    chroma=np.logical_or.reduce([np.roll(mask,(i,j),(0,1)) for i in (-2,0,2) for j in (-2,0,2)])
    def tiles(m):
        return m.reshape(48,2,8,48,2,8).any(axis=(2,5)).transpose(0,2,1,3).reshape(-1,4)
    keep=np.c_[tiles(mask),np.repeat(tiles(chroma).any(1)[:,None],2,axis=1)].ravel()
    return src,mask,keep,parse(src.jpg)

def encode(pic):
    src,mask,keep,(oldhead,origdc,old)=original()
    buff=io.BytesIO()
    pic.save(buff,format='JPEG',qtables=src.pic.quantization,subsampling=2)
    head,dc,new=parse(buff.getvalue())
    assert oldhead[oldhead.index(b'\xff\xdb'):]==head[head.index(b'\xff\xdb'):]
    segments=[]
    last=[0]*3
    for source,a,b in zip(keep,old,new,strict=True):
        ch,d,ac=a if source else b
        diff=d-last[ch]
        last[ch]=d
        n=abs(diff).bit_length()
        segments.append(dc[min(ch,1),n])
        if n:segments.append(format(diff if diff>0 else diff+(1<<n)-1,'0%db'%n))
        segments.append(ac)
    data=''.join(segments)
    data+='1'*(-len(data)%8)
    scan=np.packbits(np.frombuffer(data.encode(),'u1')&1).tobytes().replace(b'\xff',b'\xff\x00')
    jpeg=head+scan+b'\xff\xd9'
    rgb=np.array(Image.open(io.BytesIO(jpeg)))
    assert np.array_equal(rgb[mask],src.tex[mask])
    return jpeg
