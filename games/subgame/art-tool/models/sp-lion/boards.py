# 2x transparent Cycles emission passes
def wool(rgb):
    mat=material('Team proof',img)
    nodes=mat.node_tree.nodes
    mix=nodes.new('ShaderNodeMixRGB')
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=1
    mix.inputs[2].default_value=tuple(((v/255+.055)/1.055)**2.4 for v in rgb)+(1.,)
    mat.node_tree.links.new(nodes['Image Texture'].outputs[0],mix.inputs[1])
    mat.node_tree.links.new(mix.outputs[0],nodes['Emission'].inputs[0])
    return mat
teal=wool([21,131,132])
red=wool([237,40,55])
sc.cycles.samples=4
ones=[(None,0,0,1),(None,0,90,1),(None,0,180,3),('idle',0,41,2)]
proof('studio',ones,4,800,990,646,teal)
show=[('knead',17,39,-12),('throw',7,28,4),('fall-back',10,-31,7),('fall-front',9,63,4),('dizzy',3,-14,2),('run',14,-32,5),('glad',2,18,1),('sad',11,-10,-5)]
proof('playback',show,4,786,824,528,[teal,red,teal,red,red,teal,red,teal])
import subprocess,shutil
bin=shutil.which('python3')
print('Compose',bin)
if not bin or 'Blender.app' in bin:bin='/opt/homebrew/bin/python3'
subprocess.run([bin,'sheet.py'],check=True,cwd=str(root),env={k:val for k,val in os.environ.items() if k not in ['PYTHONHOME','PYTHONPATH']})
