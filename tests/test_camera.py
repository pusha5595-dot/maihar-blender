import json
from pathlib import Path
import unittest
from camera import settings, check_motion


class TestCamera(unittest.TestCase):
    def test_config(self):
        config = json.loads(Path('camera.json').read_text())
        self.assertEqual(settings(config)['source_camera'], 'Continuous dive')
        for bad in (None, True, float('nan'), 99):
            with self.assertRaises(ValueError):
                settings(dict(config, lens_mm=bad))

    def test_move(self):
        track = [(0, i, 35-i) for i in range(34)]
        self.assertGreater(check_motion(track), 1)
        for bad in ([], track[::-1], track[::6], track + track[-1:], [(0,0,float('nan'))]):
            with self.assertRaises(ValueError):
                check_motion(bad)
