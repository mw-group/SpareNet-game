import subprocess,sys,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent); sys.path.insert(0,os.getcwd())
if __name__=='__main__':
    from paint import bake
    bake(); subprocess.run(['node','blender.mjs','make.py','fit','test','proof'],check=True)
