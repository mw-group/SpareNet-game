"""Keep unpainted JPEG blocks lossless when revising the face.

The supplied atlas is a baseline, single-scan 4:2:0 JPEG using the
standard tables. The artist's re-bake has the same tables. Copy AC runs
verbatim from one or the other, updating only the predictive DC deltas
at each cut. No second lossy encoding of the untouched fur or clothing.
"""
import numpy as np

def unpack(data):
    sos=data.index(b'\xff\xda')
    start=sos+2+int.from_bytes(data[sos+2:sos+4],'big')
    assert data[-2:]==b'\xff\xd9' and data[start-10:start]==bytes.fromhex('03010002110311003f00')
    header=data[:start]
    stream=data[start:-2].replace(b'\xff\x00',b'\xff')
    return header, ''.join(format(x,'08b') for x in stream)

def tables(header):
    codebook={}
    i=header.index(b'\xff\xc4')
    while header[i:i+2]==b'\xff\xc4':
        end=i+2+int.from_bytes(header[i+2:i+4],'big')
        kind=header[i+4]
        codes=codebook[kind]={}
        cur=i+21
        code=0
        for n,count in enumerate(header[i+5:i+21],1):
            for _ in range(count):
                codes[format(code,'0%db'%n)]=header[cur]
                code+=1
                cur+=1
            code*=2
        assert cur==end
        i=end
    return codebook

def blocks(bits,huff):
    offset=0
    def symbol(book):
        nonlocal offset
        n=2
        while (value:=book.get(bits[offset:offset+n])) is None:
            n+=1
            assert n<=16
        offset+=n
        return value
    prev=[0]*3
    while True:
        for chan in (0,0,0,0,1,2):
            index=int(chan!=0)
            size=symbol(huff[index])
            if size:
                delta=int(bits[offset:offset+size],2)
                if delta<1<<(size-1):delta-= (1<<size)-1
                prev[chan]+=delta
                offset+=size
            begin=offset
            coef=1
            while coef<64:
                run=symbol(huff[16+index])
                if run==0:break
                coef+=(run>>4)+1
                offset+=run&15
            yield chan,prev[chan],bits[begin:offset]

def merge(old,new,changed):
    a,original=unpack(old)
    b,paint=unpack(new)
    assert a[a.index(b'\xff\xdb'):]==b[b.index(b'\xff\xdb'):]
    huff=tables(a)
    enc=[{v:k for k,v in huff[t].items()} for t in (0,1)]
    assert changed.shape==(1024,1024)
    # Each 16x16 MCU contains four luma blocks and two chroma blocks.
    touched=changed.reshape(64,16,64,16).any((1,3))
    ga,gb=blocks(original,huff),blocks(paint,huff)
    prev=[0]*3
    stream=[]
    for repaint in touched.ravel():
        for _ in range(6):
            oldblock=next(ga)
            newblock=next(gb)
            c,dc,ac=newblock if repaint else oldblock
            delta=dc-prev[c]
            prev[c]=dc
            n=abs(delta).bit_length()
            stream.append(enc[int(c!=0)][n])
            if n:stream.append(format(delta if delta>0 else delta+(1<<n)-1,'0%db'%n))
            stream.append(ac)
    out=''.join(stream)
    out=out+'1'*(-len(out)%8)
    data=np.packbits(np.frombuffer(out.encode(),np.uint8)&1).tobytes()
    return a+data.replace(b'\xff',b'\xff\x00')+b'\xff\xd9'
