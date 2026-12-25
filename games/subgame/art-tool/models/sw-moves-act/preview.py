from camera import *
from drape import add_cloth
from act import *
if __name__=='__main__':
    names=sys.argv[2:] or duration
    if sys.argv[1]=="final":add_cloth();review(Asset('out/sw-moves-act.glb'),'final',names=names,sz=200)
    else:
        reference.clips.clear()
        review(reference,sys.argv[1],pose,names,sz=176)
