# Bake a native acceleration helper locally. No dependencies are installed.
import os,subprocess
def compile_baker():
 env=dict(os.environ);env['TMPDIR']=os.path.abspath('tmp')
 subprocess.run(['/usr/bin/clang++','-std=c++17','-O3','-ffast-math','cast.cpp','-o','tmp/cast'],check=True,env=env)
if __name__=='__main__': compile_baker()
