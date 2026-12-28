"""Exercise poses including both sides. Rendering-only controls are never exported."""
scene.frame_set(1)
idle=rig.animation_data.action
rig.animation_data.action=None
for title in ('grin','pout','scream','tongue','reverse','jaw','left','right','smile','sad'):
    for j in range(1,13):
        t=j/12
        if title in ('jaw','left','right','smile','sad'):
            expression('open')
            if title=='jaw':rotate('jaw',(1,0,0),22*t)
            else:
                for side in ['.L','.R']:
                    if title=='left' and side=='.R' or title=='right' and side=='.L':continue
                    move('mouth'+side,(0,0,(15 if title=='smile' else -34)*t))
            bpy.context.view_layer.update()
        else:expression('tongue' if title=='reverse' else title,t,-1 if title=='reverse' else 1)
        checks(quiet=True)
    print(title,'12 poses clear')
expression('open')
rig.animation_data.action=idle
scene.frame_set(1)
