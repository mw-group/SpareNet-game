"""Re-render using the installed Python and Pillow, with no Blender restart."""
import os,subprocess,sys,json
if not os.path.exists('tmp/raster.so') or os.path.getmtime('raster.c')>os.path.getmtime('tmp/raster.so'):
    subprocess.run(['clang','-O3','-shared','-fPIC','raster.c','-o','tmp/raster.so'],check=True,env={**os.environ,'TMPDIR':os.path.abspath('tmp')})
from gallery import *
from between import examine
def notes(gl):
    a=json.load(open('tmp/results.json'))
    r=[ '# Great sword','',
    '20 linear actions at 30 fps with subframes. One connected body, 3,754 triangles, one embedded 1024 × 1024 JPEG. The mesh attributes, indices, original 28 inverse binds and image match sw-body.glb. Four unweighted cloth controls bring the skin to 32 joints. The root stays fixed. Both weapons are absent from the GLB.',
    '', '## Readback', '',
    'I checked every exported key and each 30 fps frame. Slip is horizontal travel from first contact at the ball of the foot with game travel added. The two floor columns give the lowest height above ground, including the crossguard and pommel. Grip is left socket error on the two-hand handle passages. Idle, guard, the transfers to the blade and the throw have separate hand targets. Angles are in degrees. Turn is the largest local rotation over a 30 fps frame.', '',
    '| Action | s | Keys per track | Slip mm | Body mm | Steel mm | Grip mm | Knees | Elbows | Turn |',
    '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|',*a['rows'],'',
    '## Contacts','',
    'Metres relative to the stationary root. These are tip centres except for kill and backstab, which use the point on the blade at the target distance. The ground strokes put the lower edge of the 12 cm blade on the floor.',
    '', '| Action | s | Right | Forward | Up |','|---|---:|---:|---:|---:|',*a['extra'],'',
    f"Maximum joint position difference was {1000*a['joins']:.4f} mm at the ready and combination joins and {1000*a['loop']:.4f} mm across loop seams. Maximum joint orientation difference at the joins was {a['rotation']:.5f} degrees. Maximum measured seam velocity difference was {a['vel']:.4f} m/s. The heavy hold moved at most {1000*a['hold']:.4f} mm over 0.44–0.60 s.",'']
    bladehits=sum(len(v[0]) for v in a['issues'].values());clothhits=sum(len(v[1]) for v in a['issues'].values())
    r+= [examine(gl),'',f'Triangle tests found {bladehits} sampled blade overlaps outside the deliberate left-hand contacts and {clothhits} cloth bone crossings. The cloth check tests bone centre lines. There is no cloth mesh.', '',
         '## Review', '',
         'I reviewed the strokes from the side, front, rear quarter and as rear silhouettes. I revised the elbow paths, shoulder carry, landing, extension of the heavy cut and cloth clearance. The accepted leg cycles are retained.', '',
         'The most compressed movement is the fall into the floor strike in 0.05 s. The mannequin has one finger control per fist, so the open guard palm and stacked idle grip are approximations. The idle hands stack on the handle with the right socket fixed at the fist, leaving the pommel above them.']
    open('out/notes.md','w').write('\n'.join(r)+'\n')
if __name__=='__main__':
    gl=File('out/sw-moves-great.glb')
    notes(gl)
    sheet(gl)
    if '--sheet' not in sys.argv:review('review',gl)
