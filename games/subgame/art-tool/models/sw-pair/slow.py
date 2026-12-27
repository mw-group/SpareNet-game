"""slow.py in.glb out.glb: in the clip 'held' the last second takes two and the first three take two (still 4 s)."""
import json,struct,sys
from array import array
b=open(sys.argv[1],'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);bn=bytearray(b[28+n:])
an=[a for a in j['animations'] if a['name']=='held'][0];new={}
for s in an['samplers']:
    i=s['input']
    if i not in new:
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0)
        t=array('f',bytes(bn[o:o+4*a['count']]));t=array('f',[x*2/3 if x<=3 else 2+(x-3)*2 for x in t])
        while len(bn)%4: bn.append(0)
        j['bufferViews'].append({'buffer':0,'byteOffset':len(bn),'byteLength':4*len(t)});bn+=t.tobytes()
        j['accessors'].append({'bufferView':len(j['bufferViews'])-1,'componentType':5126,'count':len(t),'type':'SCALAR','min':[t[0]],'max':[t[-1]]});new[i]=len(j['accessors'])-1
    s['input']=new[i]
while len(bn)%4: bn.append(0)
j['buffers'][0]['byteLength']=len(bn);h=json.dumps(j,separators=(',',':')).encode();h+=b' '*(-len(h)%4)
open(sys.argv[2],'wb').write(struct.pack('<III',0x46546c67,2,28+len(h)+len(bn))+struct.pack('<II',len(h),0x4e4f534a)+h+struct.pack('<II',len(bn),0x4e4942)+bytes(bn))
