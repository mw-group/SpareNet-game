"""Make two independent delivery archives after the GLB and sheet checks."""
from pathlib import Path
import struct
from zipfile import ZipFile,ZIP_STORED,ZIP_DEFLATED
import verify
def pack(dst,files):
    with ZipFile(dst,'w') as out:
        if dst=="canyon-cover-source.zip":out.writestr("jobs/",b"")
        for p in files:
            out.write(p,compress_type=ZIP_DEFLATED if p.suffix in ('.md','.py','.mjs') else ZIP_STORED)
    with ZipFile(dst) as check:
        assert check.testzip() is None
        print(dst,len(check.namelist()),Path(dst).stat().st_size)
if __name__=='__main__':
    files=sorted(Path('out').glob('*.glb'))
    assert len(files)==10 and len({verify.audit(p)[0] for p in files})==1
    assert struct.unpack_from('>II',Path('out/sheet.png').read_bytes(),16)==(1600,4450)
    pack('canyon-cover-hd.zip',files+[Path('out/notes.md'),Path('out/sheet.png')])
    pack('canyon-cover-source.zip',sorted(Path('art').glob('*'))+
         [Path(n) for n in ['blender.mjs','README.md','make.py','cavity.py','gallery.py','finishes.py','models.py','layout.py','verify.py','clearance.py','package.py','hd/masters.blend']])
