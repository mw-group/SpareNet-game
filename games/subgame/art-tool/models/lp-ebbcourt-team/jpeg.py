"""Encode the baked colors with full chroma resolution.

Blender's JPEG writer subsamples color even at quality 100. Keep its standard
Huffman tables and all-one quantizers, and emit a 4:4:4 scan instead so the
small gold prints don't get gray edges. Baseline, interleaved, sRGB JPEG.
"""
import numpy as np

def bits(n,size):
    return format(n,'0%db'%size)
def tables(jpeg):
    p=2; books={}
    header=bytearray(jpeg[:2])
    while p<len(jpeg):
        code=jpeg[p+1]
        end=p+2+int.from_bytes(jpeg[p+2:p+4],'big')
        segment=bytearray(jpeg[p:end])
        if code==0xc0:
            assert segment[9]==3
            segment[11]=0x11
        if code==0xdb:
            assert all(i==1 for i in segment[5:])
        if code==0xc4:
            book={}
            n=0;j=21
            for length,count in enumerate(segment[5:21],1):
                for value in segment[j:j+count]:
                    book[value]=bits(n,length);n+=1
                j+=count
                n*=2
            books[segment[4]]=book
        if code!=0xe1:
            header.extend(segment)
        if code==0xda:break
        p=end
    return bytes(header),books

def encode(rgb,reference):
    h,w,_=rgb.shape
    assert w%8==0 and h%8==0
    header,books=tables(reference)
    # Pixel center DCT with level shift and ITU-R BT.601 luma coefficients
    ycc=rgb.astype(float)@np.array([[.299,-.168736,.5],[.587,-.331264,-.418688],[.114,.5,-.081312]])
    ycc[:,:,0]-=128
    blocks=ycc.reshape(h//8,8,w//8,8,3).transpose(0,2,4,1,3).reshape(-1,8,8)
    D=np.cos(np.arange(8)[:,None]*(np.arange(8)+.5)*np.pi/8)*.5
    D[0]/=np.sqrt(2)
    order=sorted(range(64),key=lambda i:(i//8+i%8,(i//8)*(-1)**(i//8+i%8+1)))
    coeff=np.rint(D@blocks@D.T).astype(int).reshape(-1,64)[:,order]
    coeff[3:,0]-=coeff[:-3,0].copy()
    coeff[:,1:]=coeff[:,1:].clip(-1023,1023)
    codes=['']*4096
    for n in range(1,2048):
        codes[n]=bits(n,n.bit_length())
        codes[-n]=bits((1<<n.bit_length())-1-n,n.bit_length())
    def stream():
        for j,block in enumerate(coeff.tolist()):
            k=int(j%3!=0)
            dc,ac=books[k],books[k+16]
            v=block[0]
            yield dc[v.bit_length()]+codes[v]
            gap=0
            for v in block[1:]:
                if v==0:
                    gap+=1
                    continue
                while gap>=16:
                    yield ac[240]
                    gap-=16
                yield ac[gap*16+v.bit_length()]+codes[v]
                gap=0
            if gap:yield ac[0]
    scan=''.join(stream())
    scan+='1'*(-len(scan)%8)
    data=int(scan,2).to_bytes(len(scan)//8,'big')
    return header+data.replace(b'\xff',b'\xff\x00')+b'\xff\xd9'
