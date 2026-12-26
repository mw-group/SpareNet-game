from look import *
def strips(pose,a):
    pic=Image.new('L',(1600,1220),152)
    for r,name in enumerate(lengths):
        for j in range(8):
            az=(42 if r==0 else -38) if r<2 else 85
            pic.paste(shot(pose(name,j*lengths[name]/8),a,200,302,az,3,110 if r<2 else 92,(0,0,1.11),bg=181),(200*j,305*r))
    pic.save('tmp/motion.png')
if __name__=='__main__':strips(*setup())
