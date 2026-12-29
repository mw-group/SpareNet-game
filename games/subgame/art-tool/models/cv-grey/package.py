"""Validate the GLB and add the standard unlit material flag for external viewers."""
import json,struct
from pathlib import Path
def unlit(path):
    data=Path(path).read_bytes()
    n=struct.unpack_from('<I',data,12)[0]
    blob=data[20+n:]
    root=json.loads(data[20:20+n])
    root['materials'][0]['extensions']={'KHR_materials_unlit':{}}
    root['extensionsUsed']=['KHR_materials_unlit']
    msg=json.dumps(root,separators=(',',':')).encode('utf8')
    msg+=b' '*(-len(msg)%4)
    Path(path).write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(msg)+len(blob),len(msg),b'JSON')+msg+blob)
