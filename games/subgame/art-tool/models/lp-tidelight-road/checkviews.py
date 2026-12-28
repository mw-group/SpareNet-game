from PIL import Image
import sys
def grid(source):
    board=Image.new('RGB',(2000,1620),'#35546a')
    for j,n in enumerate(['road0','road1','road2','roadHole','post','light']):
        for i in range(2):
            p=Image.open(f'tmp/{source}_{n}_{i}.png')
            if j<4:x,y=(j%2)*1000+500*i,(j//2)*460
            else:x,y=(j-4)*800+i*390+210,928
            if j<4:p.thumbnail((500,460))
            board.paste(p,(x,y),p)
    board.crop((0,0,2000,1350)).resize((1600,1080)).save(f'tmp/{source}.png')
grid(sys.argv[1])
