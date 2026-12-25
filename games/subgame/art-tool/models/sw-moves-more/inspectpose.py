from motion import *
gl=loadfile()
def body(f):
 for j in cloth:f.attached(j)
 return points(gl.meshes[0],f)
def pts(n,t):
 f=pose(n,t)
 b=body(f)
 def val(j):
    return round(b[gl.meshes[0]['W'][:,list(bones).index(j)]>.5,2].min()*1000)
 print(t,' '.join('%4d'%val(j) for j in 'hips chest head armR foreR armL foreL legR shinR footR legL shinL footL'.split()),np.round(f.pos('shinL'),2),np.round(f.pos('foreL'),2))
if __name__=='__main__':
 for n in sys.argv[1:]:
    print(n,'    hips chst head armR forR armL forL legR shnR fotR legL shnL fotL')
    for t in range(round(lengths[n])+1):
        if n=='wake' and t<36 and t%5!=0:continue
        pts(n,t)
