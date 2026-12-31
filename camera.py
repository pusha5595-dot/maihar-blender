"""Blender camera variant generator and motion checks for Maihar."""
from pathlib import Path
import argparse
import json
import math
import sys


def settings(data):
    fields = {'lens_mm': (12, 85), 'horizontal_offset': (-1, 1),
              'vertical_offset': (-0.5, 2), 'motion_blur': (0, 1)}
    for name, (lo, hi) in fields.items():
        v = data.get(name)
        if type(v) not in (int, float) or not lo <= v <= hi:
            raise ValueError(f'{name} must be a finite number in [{lo}, {hi}]')
    if not data.get('source_camera') or len(data.get('markers', [])) != 4:
        raise ValueError('Supply the source camera and four markers')
    return data


def check_motion(points):
    if len(points) < 2 or not all(math.isfinite(x) for p in points for x in p):
        raise ValueError('Incomplete or invalid camera data')
    steps = [math.dist(a, b) for a, b in zip(points, points[1:])]
    if max(steps) > 5 or min(steps) < 0.00001:
        raise ValueError('Camera jump or unintended hold')
    if points[0][2] - points[-1][2] < 20 or points[-1][2] < 0.5:
        raise ValueError('Invalid descent')
    return max(steps)


def generate(scene, config):
    import bpy
    base = scene.objects.get(config['source_camera'])
    if not base or base.type != 'CAMERA' or not base.animation_data:
        raise ValueError('Animated source camera missing')
    cam = base.copy()
    cam.data = base.data.copy()
    cam.animation_data.action = base.animation_data.action.copy()
    cam.name = 'Maihar camera variant'
    scene.collection.objects.link(cam)
    cam.data.lens = config['lens_mm']
    cam.delta_location.x += config['horizontal_offset']
    cam.delta_location.z += config['vertical_offset']
    scene.render.motion_blur_shutter = config['motion_blur']
    scene.camera = cam
    markers = [scene.timeline_markers.get(k) for k in config['markers']]
    if not all(markers) or [m.frame for m in markers] != [1, 37, 85, 126]:
        raise ValueError('Scene markers missing or mistimed')
    if (scene.frame_start, scene.frame_end, scene.render.fps) != (1, 180, 30):
        raise ValueError('Unexpected timeline')
    if (scene.render.resolution_x, scene.render.resolution_y) != (1080, 1920):
        raise ValueError('Unexpected master resolution')
    images = [im for im in bpy.data.images if im.source == 'FILE']
    if len(images) < 7 or any(not im.packed_file for im in images):
        raise ValueError('Missing packed signage')
    if not any(sound.packed_file for sound in bpy.data.sounds):
        raise ValueError('No packed soundtrack')
    cabin = scene.objects.get('Ropeway cabin')
    if not cabin or not scene.objects.get('Hiker') or not scene.objects.get('Sari'):
        raise ValueError('One or more scene models missing')
    path, rope = [], []
    for frame in range(1, 181):
        scene.frame_set(frame)
        path.append(tuple(cam.matrix_world.translation))
        rope.append(tuple(cabin.matrix_world.translation))
    if math.dist(rope[0], rope[-1]) < 1:
        raise ValueError('Ropeway is stationary')
    return {'frames_checked': len(path), 'max_camera_step': check_motion(path),
            'markers': {m.name: m.frame for m in markers}, 'camera_xyz': path,
            'packed_images': len(images), 'scene_objects': len(scene.objects)}


def main():
    import bpy
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', type=Path, default=Path('camera.json'))
    parser.add_argument('--output', type=Path, default=Path('build'))
    parser.add_argument('--save-variant', action='store_true')
    parser.add_argument('--smoke', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    s = bpy.context.scene
    out = args.output.resolve()
    out.mkdir(exist_ok=True, parents=True)
    report = generate(s, settings(json.loads(args.config.read_text())))
    s.frame_set(1)
    if args.save_variant:
        dst = out / 'Variant.blend'
        if dst == Path(bpy.data.filepath).resolve() or dst.exists():
            raise FileExistsError(dst)
        bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True, copy=True)
    if args.smoke:
        s.render.engine = 'CYCLES'
        s.cycles.device = 'CPU'
        s.cycles.samples = 2
        s.cycles.use_adaptive_sampling = False
        s.cycles.use_denoising = False
        s.render.use_persistent_data = True
        s.render.resolution_percentage = 20
        s.render.image_settings.file_format = 'PNG'
        s.render.use_sequencer = False
        report['preview_frames'] = [1, 16, 31, 37, 61, 76, 85, 106, 121, 126, 151, 180]
        for i, frame in enumerate(report['preview_frames']):
            s.frame_set(frame)
            s.render.filepath = str(out / f'check-{i:02d}.png')
            bpy.ops.render.render(write_still=True)
    (out / 'motion.json').write_text(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
