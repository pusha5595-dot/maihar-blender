# Maihar • शारदा मंदिर

Blender 4.3.2 camera generator and regression tests for the six-second vertical V4 scene.
The packed original stays in `scenes/Maihar-V4.blend`. Edit `camera.json` to adjust focal length (mm), X/Z offsets (scene units) and shutter (frames).

## GitHub पर टेस्ट

Actions → Maihar camera tests → Run workflow → main. Code, scene and configuration pushes to main also run the tests. After a successful run, download **maihar-camera-check** from Artifacts within one day.

- `motion.json` records camera positions for all 180 frames. Tests check for jumps, stalls, descent, shot markers, packed assets, characters and ropeway displacement.
- `preview.mp4` is a silent diagnostic montage of 12 selected frames at 216×384, 2 fps. The samples include the shot markers, so their spacing is uneven. Use the master for judging sharpness and playback speed.

The job uses one Linux runner with a 12-minute timeout. No API keys or external AI calls are required.

## Development

With Blender 4.3.2, Python 3 and FFmpeg on PATH, run `bash check.sh`. To create an editable variant without modifying the original, run

```sh
blender -b --disable-autoexec scenes/Maihar-V4.blend --python-exit-code 1 -P camera.py -- --save-variant --output build/v1
```

Choose a fresh output folder each time. Open Variant.blend to inspect the new active camera.

## 30-second route

The new route.py importer uses 720 extra camera samples in route.json. Six shots start at 181, 301, 466, 565, 676 and 826. The test validates timing, jumps and Blender keyframes and renders frame 192 against the original V4 fixture. The finished video uses an expanded environment for the stairs, summit and ropeway. The CI image is a camera check only.
