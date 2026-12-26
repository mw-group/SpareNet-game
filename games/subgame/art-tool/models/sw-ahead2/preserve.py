"""Copy untouched JPEG blocks from the accepted atlas without a second lossy pass.

Both images come from Blender at quality 98, sequential 4:2:0 with identical
quantizers and Huffman tables. AC payloads pass straight through. DC differences
at the transition between sources need to be relative to the new predecessor.
"""
from pathlib import Path
import numpy as np

def scan(path):
 data=Path(path).read_bytes()
 assert data[:2]==b'\xff\xd8' and data[-2:]==b'\xff\xd9'
 tables={}
 cursor=2
 while True:
  code=data[cursor+1];end=cursor+2+int.from_bytes(data[cursor+2:cursor+4],'big')
  segment=data[cursor+4:end];cursor=end
  if code==0xda:break
  if code==0xc0:assert segment==bytes.fromhex('08 0400 0400 03 012200 021101 031101')
  if code!=0xc4:continue
  decode={};encode={}
  word=0;index=17
  for size,count in enumerate(segment[1:17],start=1):
   word*=2
   for _ in range(count):
    token=format(word,'0%db'%size)
    value=segment[index]
    decode[token]=value;encode[value]=token
    index+=1;word+=1
  tables[segment[0]]=decode,encode
 packed=data[cursor:-2].replace(b'\xff\x00',b'\xff')
 bits=''.join(format(b,'08b') for b in packed)
 return data[:cursor],tables,bits

def blocks(bits,tables):
 cursor=0;dc=[0,0,0]
 def symbol(table):
  nonlocal cursor
  start=cursor
  while cursor-start<16:
   cursor+=1
   token=bits[start:cursor]
   if token in table:return table[token]
  raise ValueError('bad JPEG code')
 for _ in range(64*64):
  for component in (0,0,0,0,1,2):
   k=int(component!=0)
   size=symbol(tables[k][0])
   if size:
    value=int(bits[cursor:cursor+size],2)
    if bits[cursor]=='0':value-=2**size-1
    dc[component]+=value;cursor+=size
   start=cursor
   slot=1
   while slot<64:
    ac=symbol(tables[16+k][0])
    if ac==0:break
    slot+=1+(ac>>4)
    cursor+=ac&15
   yield component,dc[component],bits[start:cursor]

def preserve(untouched):
 first,tables,a=scan('tmp/source.jpg')
 header,_,b=scan('tmp/ash.jpg')
 assert first==header
 use=untouched.reshape(64,16,64,16).all((1,3)).ravel()
 # The facial painting itself lies entirely in the retained region.
 assert use.reshape(64,64)[:12,:31].all() and use.reshape(64,64)[:16,10:21].all()
 parts=[];prev=[0,0,0]
 for i,(old,new) in enumerate(zip(blocks(a,tables),blocks(b,tables))):
  c,val,ac=old if use[i//6] else new
  delta=val-prev[c];prev[c]=val
  size=abs(delta).bit_length()
  parts.append(tables[int(c!=0)][1][size])
  if size:parts.append(format(delta if delta>0 else delta+2**size-1,'0%db'%size))
  parts.append(ac)
 bits=''.join(parts);bits+='1'*(-len(bits)%8)
 payload=int(bits,2).to_bytes(len(bits)//8,'big').replace(b'\xff',b'\xff\0')
 Path('tmp/ash.jpg').write_bytes(header+payload+b'\xff\xd9')
 print('Source atlas blocks retained',int(use.sum()))
