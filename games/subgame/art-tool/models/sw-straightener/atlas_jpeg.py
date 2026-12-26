"""Keep original JPEG coefficients on unpainted charts, including their chroma.

The source is a single sequential JFIF scan, Y 2x2, Cb/Cr 1x1. Use its own
quantisation and prefix tables. A little extra AC suppression is confined to
new wool paint. This avoids generational loss in the portrait and fine scales.
"""
from io import BytesIO
import numpy as np
from PIL import Image

def read_header(data):
    tables = {}
    pos = 2
    while True:
        assert data[pos] == 255
        tag = data[pos + 1]
        length = int.from_bytes(data[pos+2:pos+4], 'big')
        d = data[pos+4:pos+2+length]
        pos += 2 + length
        if tag == 0xc4:
            index = 17
            code = 0
            entries = {}
            for size, count in enumerate(d[1:17], 1):
                code *= 2
                for _ in range(count):
                    entries[d[index]] = format(code, '0%db' % size)
                    code += 1
                    index += 1
            tables[d[0]] = entries
        if tag == 0xda:
            assert d == bytes.fromhex('03010002110311003f00')
            return data[:pos], tables

def read_scan(data, header, tables):
    assert data.startswith(header) and data.endswith(b'\xff\xd9')
    scan = data[len(header):-2].replace(b'\xff\x00', bytes([255]))
    lookup = {}
    for t, entries in tables.items():
        dec = {}
        for value, code in entries.items():
            prefix = int(code, 2) << (16 - len(code))
            span = 1 << (16 - len(code))
            rec = (value >> 4, value & 15, len(code))
            dec.update(dict.fromkeys(range(prefix,prefix + span),rec))
        lookup[t] = dec
    bits = ''.join(format(v, '08b') for v in scan) + '0'*16
    p = 0
    blocks = np.zeros((64,64,6,64), dtype=np.int16)
    prev = [0]*3
    for i,b in enumerate(blocks.reshape(-1,64)):
        plane = max(0, i%6 - 3)
        typ = int(plane>0)
        dc,ac = lookup[typ],lookup[16+typ]
        k = 0
        while k < 64:
            zeros, size, step = (dc if k==0 else ac)[int(bits[p:p+16],2)]
            p += step
            if k and zeros == size == 0:
                break
            k += zeros
            value = 0
            if size:
                value = int(bits[p:p+size],2)
                if bits[p] == '0':
                    value -= (1<<size)-1
                p += size
            if k == 0:
                value += prev[plane]
                prev[plane] = value
            b[k] = value
            k += 1
    assert 0 <= 8*len(scan)-p < 8
    return blocks

def encode(blocks, header, tables):
    out = []
    prev = [0]*3
    mag = {a: (abs(a).bit_length(), bin(abs(a))[2:] if a>0 else
               format((1<<abs(a).bit_length())-1+a,'0%db'%abs(a).bit_length()) if a else '')
           for a in range(-2047, 2048)}
    for i,b in enumerate(blocks.reshape(-1,64)):
        plane = max(0,i%6 - 3)
        typ = int(plane>0)
        dc,ac = tables[typ],tables[16+typ]
        v = int(b[0])
        n,s = mag[v-prev[plane]]
        prev[plane] = v
        out.append(dc[n]+s)
        last = 0
        for j in np.flatnonzero(b[1:]).tolist():
            gap = j - last
            while gap >= 16:
                out.append(ac[240])
                gap -= 16
            n,s = mag[int(b[j+1])]
            out.append(ac[16*gap+n]+s)
            last = j+1
        if last < 63:
            out.append(ac[0])
    bits = ''.join(out)
    bits += '1'*(-len(bits)%8)
    scan = int(bits,2).to_bytes(len(bits)//8,'big')
    return header + scan.replace(b'\xff',b'\xff\x00') + b'\xff\xd9'


def frequencies(data,plane):
    diff = np.diff(data[:,:,0],axis=1,prepend=0)
    dc = np.bincount(np.frexp(abs(diff))[1].ravel())
    ac = data[:,:,1:].reshape(-1,63)
    row,col = np.nonzero(ac)
    length = np.frexp(abs(ac[row,col]))[1]
    zeros = np.where(np.diff(row,prepend=-1)!=0,col,np.diff(col,prepend=-1)-1)
    sym = np.bincount((zeros%16)*16+length,minlength=256)
    sym[0] += (ac[:,-1]==0).sum()
    sym[240] += (zeros//16).sum()
    return {plane:dc,16+plane:sym}

def optimise(header, blocks):
    # Re-fit prefix lengths to the new distribution (JPEG T.81, annex K).
    # This changes no image coefficients. Reserve an unused all-ones code.
    from heapq import heapify, heappop, heappush
    freqs = frequencies(blocks[:,:,:4].reshape(1,-1,64),0)
    freqs.update(frequencies(blocks[:,:,4:].transpose(2,0,1,3).reshape(2,-1,64),1))
    chunks = []
    for tag,counts in freqs.items():
        heap = [(int(f),[i]) for i,f in enumerate(counts) if f]
        heap.append((1,[256]))
        heapify(heap)
        depth = [0]*257
        while len(heap)>1:
            f,ids = heappop(heap)
            g,jds = heappop(heap)
            for j in ids+jds:
                depth[j]+=1
            heappush(heap,(f+g,ids+jds))
        lens = np.bincount(depth,minlength=17).tolist()
        for i in range(len(lens)-1,16,-1):
            while lens[i]:
                j = i-2
                while lens[j]==0:
                    j-=1
                lens[i]-=2
                lens[i-1]+=1
                lens[j]-=1
                lens[j+1]+=2
        lens[max(i for i in range(1,17) if lens[i])]-=1
        ids = sorted([k for k in range(256) if depth[k]], key=lambda k:(depth[k],k))
        spec = bytes([tag]+lens[1:17]+ids)
        chunks.append(bytes([255,196])+(len(spec)+2).to_bytes(2,'big')+spec)
    header = header[:header.index(b'\xff\xc4')] + b''.join(chunks) + header[header.index(b'\xff\xda'):]
    return read_header(header)

def pack(original, rgb, change):
    src = Image.open(BytesIO(original))
    assert src.size == (1024,1024) and src.layer == [(1,2,2,0),(2,1,1,1),(3,1,1,1)]
    head,tables = read_header(original)
    blocks = read_scan(original,head,tables)
    dst = BytesIO()
    Image.fromarray(rgb).save(dst, 'JPEG', qtables=src.quantization, subsampling=2)
    new = dst.getvalue()
    h,t = read_header(new)
    assert t == tables and Image.open(BytesIO(new)).quantization == src.quantization
    paint = read_scan(new,h,t)
    # Only change chroma on wholly repainted tiles. In particular, do not
    # touch the blocks across the hairline, or bleed into the next UV island.
    select = change.reshape(64,2,8,64,2,8).any((2,5)).transpose(0,2,1,3).reshape(64,64,4)
    chroma = change.reshape(64,16,64,16).all((1,3))
    # Decoders may interpolate chroma from the adjacent MCU.
    mask = np.pad(change,1,mode='edge')
    for a,b in [(0,0),(0,2),(2,0),(2,2)]:
        chroma &= mask[a:a+1024,b:b+1024].reshape(64,16,64,16).all((1,3))
    blocks[:,:,4:,:][chroma] = paint[:,:,4:,:][chroma]
    blocks[:,:,4:,1:][chroma] = 0
    painted = paint[:,:,:4,:][select]
    # Retain fine structure on rims, seams and buttonholes. Choose the
    # gentlest noise floor that meets the byte limit on this particular scan.
    z = sorted(range(64), key=lambda k:(k%8+k//8, (1 if (k%8+k//8)%2 else -1)*(k//8)))
    scale = np.asarray(src.quantization[0])[z]
    power = abs(painted)*scale
    for threshold in [4,5,6.5,8,9,10,11,12,13,14,16]:
        cut = threshold*np.interp(np.arange(64),[0,1,6,15,42,63],[0,.25,.65,1,1.4,1.6])
        discard = power<cut
        blocks[:,:,:4,:][select] = np.where(discard,0,painted)
        result = encode(blocks,*optimise(head,blocks))
        print('JPEG AC floor',threshold,'bytes',len(result))
        if len(result)<300000:
            return result
    raise ValueError('texture too large')
