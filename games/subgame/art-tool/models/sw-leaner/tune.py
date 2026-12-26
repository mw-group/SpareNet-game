p='form.py'
s=open(p).read().replace('    cr=[','    m.part="body"\n    cr=[').replace('h=117+max(-v,0)*26-10*max(v,0);y-=10','h=126+max(-v,0)*18-7*max(v,0);y-=10; x*=.884').replace('25*max(u,0)**2-12*max(v,0)','20*max(u,0)**2-7*max(v,0)').replace('x=[0,.18','x=[0,.18')
s=s.replace('q=pi*(j-1)/3;u=cos(q);v=sin(q)','q=pi*(j+1)/3;u=cos(q);v=-sin(q)').replace('x=[231,234][i]+u*[13,10][i];y=[-83,-92][i]+v*[14,11][i]','x=[219,218][i]+u*[13,10][i];y=[-84,-95][i]+v*[14,11][i]').replace('h=[538,565][i]+u*4','h=[529,555][i]+(u+v)*[7,3][i]')
s=s.replace('m.seam(a[0],a[3]);m.seam(a[1],a[2])','m.cut(a)').replace('m.seam(a[0],a[1]);m.seam(a[2],a[3])','m.cut(a)').replace('m.band(a,end,(0,1))','m.band(a,end,(2,))').replace('m.band(a,loop,(0,1))','m.band(a,loop,(2,))').replace('m.face(*a);m.seam(a[2],a[3])','m.face(*a);m.seam(a[1],a[2],a[3],a[0])')
s=s.replace('m.cut(prev)\n    # wrap','m.cut(prev)\n    # wrap').replace('m.band(prev,row,(0,6) if i<2 else (0,6))','m.band(prev,row,(0,6) if i<2 else (0,6))')
s=s.replace('m.band(prev,row,(2,8),[3,4]', 'm.band(prev,row,(2,8),[3,4]')
s=s.replace('if i<2:\n','if i<2:\n')
open(p,'w').write(s)
p='make.py'
s=open(p).read().replace('    part=m.tag[f.verts[-1][source]]','    part=any(m.tag[q[source]]=="head" for q in f.verts)').replace("1.39 if tag=='head' or m.tag[f.verts[1][source]]=='head' and tag=='body' else 1.","1.39 if part else 1.").replace("hits[:16]","hits[:45]")
open(p,'w').write(s)
