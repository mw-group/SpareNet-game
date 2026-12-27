# Puts the split hero into a private pack: FIX=<this file> full.sh HEAD
import sys,subprocess,os,shutil,re
t=sys.argv[1]; here=os.path.dirname(os.path.abspath(__file__)); root=t[:t.index('/games/subgame/soulwork')]
subprocess.run(['patch','-p1','-s','-d',root,'-i',here+'/wire.patch'],check=True)
kinds='now great axe maul pole more'.split()
for k in kinds: shutil.copy(f'{here}/hero-{k}.glb',f'{t}/assets/models/hero-{k}.glb')
p=t+'/models.ts'; s=open(p).read(); a="hero: 'models/hero.glb',"; assert s.count(a)==1
s=s.replace(a,"hero: 'models/hero-now.glb', "+' '.join(f"'hero-{k}': 'models/hero-{k}.glb'," for k in kinds[1:])); open(p,'w').write(s)
os.remove(t+'/assets/models/hero.glb')
