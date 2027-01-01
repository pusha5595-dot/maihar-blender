"""Install the second camera track after the original six-second flight."""
from pathlib import Path
from math import dist,isfinite
import json

def read_route(path='route.json'):
    shots=json.loads(Path(path).read_text())
    cursor=181
    if len(shots) not in (6,8):
        raise ValueError('Expected six or eight shots after the opening')
    if len(shots)==8 and tuple(sh['first'] for sh in shots)!=(181,305,382,469,569,676,766,829):
        raise ValueError('Unexpected cut in the nine-shot edit')
    for shot in shots:
        if shot['first']!=cursor or not shot['keys']:
            raise ValueError('Gap or overlap')
        prev=None
        for key in shot['keys']:
            if len(key)!=7 or not all(map(isfinite,key)) or not 12<=key[-1]<=85:
                raise ValueError('Bad camera sample')
            if prev and (dist(prev[:3],key[:3])>.9 or dist(prev[3:6],key[3:6])>.10):
                raise ValueError(f'Unplanned camera cut at {cursor}')
            cursor+=1
            prev=key
    if cursor!=901:
        raise ValueError('Expected 30s at 30 fps')
    return shots

def install(scene,shots):
    import bpy
    cam=scene.camera.copy()
    cam.data=scene.camera.data.copy()
    cam.animation_data_clear()
    cam.data.animation_data_clear()
    cam.name='Maihar • Chapter 2'
    scene.collection.objects.link(cam)
    scene.frame_end=900
    for shot in shots:
        marker=scene.timeline_markers.new(shot['label'],frame=shot['first'])
        marker.camera=cam
        for f,key in enumerate(shot['keys'],shot['first']):
            cam.location=key[:3]
            cam.rotation_euler=key[3:6]
            cam.data.lens=key[6]
            cam.keyframe_insert('location',frame=f)
            cam.keyframe_insert('rotation_euler',frame=f)
            cam.data.keyframe_insert('lens',frame=f)
    return cam

if __name__=='__main__':
    import bpy
    s=bpy.context.scene
    import sys
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    shots=read_route(args[0] if args else 'route.json')
    cam=install(s,shots)
    for shot in shots:
        for k in range(len(shot['keys'])):
            s.frame_set(shot['first']+k)
            if dist(cam.matrix_world.translation,shot['keys'][k][:3])>.001:
                raise ValueError('Camera keyframe mismatch')
            if dist(cam.rotation_euler,shot['keys'][k][3:6])>.0001 or abs(cam.data.lens-shot['keys'][k][6])>.001:
                raise ValueError(f'Camera orientation or focal length mismatch at {s.frame_current}')
    print('Verified camera transforms and lenses on frames 181–900')
    s.frame_set(192)
    s.camera=cam
    s.render.resolution_percentage=50
    s.cycles.samples=2
    s.cycles.use_adaptive_sampling=False
    s.cycles.device='CPU'
    s.render.use_sequencer=False
    s.render.image_settings.file_format='PNG'
    s.render.filepath=str(Path('build/route-check.png').resolve())
    bpy.ops.render.render(write_still=True)
