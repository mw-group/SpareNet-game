"""Rebuild with node blender.mjs make.py. Optional passes: verify, study, print."""
import os,sys,subprocess
sys.dont_write_bytecode=True
sys.path.insert(0,os.getcwd())
from motion import key, np, tracks, world, ib
import proof,checks,publish,audit

def main():
    os.makedirs('tmp',exist_ok=True)
    os.makedirs('out',exist_ok=True)
    checks.contact()
    g,b=publish.put(np.stack([key(t) for t in range(181)]))
    if 'study' in sys.argv:
        proof.setup()
        pal=world(tracks(g,b))@ib
        proof.study(pal[0],'study')
        proof.study(pal[111],'dip')
        proof.strip(pal,'review')
        return
    if 'print' in sys.argv:pal=world(tracks(g,b))@ib
    else:
        pal=audit.validate(g,b)
        audit.playback(pal)
    if 'verify' not in sys.argv:
        proof.setup()
        proof.prints(pal)
        subprocess.run(['/opt/homebrew/bin/python3','-B','sheet.py'],check=True)
if __name__=='__main__':main()
