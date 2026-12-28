from PIL import Image
board=Image.new('RGB',(4*630,820+630),'#35546a')
for j,n in enumerate(['post','light']):
    for i in range(4):
        p=Image.open(f'tmp/out_{n}_{i}.png')
        if j:p=p.crop((0,95,630,725))
        board.paste(p,(630*i,820*j),p)
board.resize((1800,1036)).save('tmp/props.png')
