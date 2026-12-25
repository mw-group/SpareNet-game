import json,struct
def read(path):
    with open(path,'rb') as fp:
        header=fp.read(20)
        assert header[:4]==b'glTF'
        g=json.loads(fp.read(struct.unpack_from('<I',header,12)[0]))
        ln,tag=struct.unpack('<I4s',fp.read(8))
        return g,fp.read(ln)
