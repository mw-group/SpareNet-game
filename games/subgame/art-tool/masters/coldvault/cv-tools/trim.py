import json,numpy as np,os,subprocess
from collections import Counter
def trim():
 os.environ['TMPDIR']=os.path.abspath('tmp')
 subprocess.run(['clang++','-std=c++17','-O3','trim.cpp','-o','tmp/trim'],check=True)
 tags=json.load(open('tmp/names.json'))
 for k in ['drill','cutter']:
  for l in ['view','world']:
   path='tmp/'+k+l
   d=np.load(path+'.npz');tri=d['f']
   vertices=np.column_stack([d['x'],d['n'],d['uv']*4096,d['c']]).astype('f')
   np.column_stack([vertices[tri].reshape(-1,27),np.column_stack([d['m'],d['p']]).astype('i').view('f')]).tofile(path+'.bin')
   subprocess.run(['tmp/trim',path+'.bin',path+'.mask'],check=True)
   mask=np.fromfile(path+'.mask','u1').astype(bool)
   lab=np.array([tags[i][1] for i in d['p']])
   mask[np.isin(lab,['shear','auger','chuck','paddle','squeeze','magnet','fork','crosshead','axle','clevis'])]=True
   print(k,l,'removed',sum(~mask),Counter(lab[~mask]))
   np.save(path+'.keep',mask)
if __name__=='__main__':trim()
