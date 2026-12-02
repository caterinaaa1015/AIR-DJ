import unittest
from air_dj_core import AirDJController, Config, DistanceFilter


class AirDJTests(unittest.TestCase):
    def setUp(self):
        self.c = AirDJController(Config(stable_frames=3, cooldown_ms=0))

    def frames(self, gesture, hand=True, distance=20, start=0):
        return [self.c.update(gesture, hand, distance, start + i * 40) for i in range(3)]

    def test_play_is_latched(self):
        self.assertEqual(self.frames("0")[-1], [("play", None)])
        self.assertEqual(self.c.update("0", True, 20, 160), [])

    def test_pause_only_when_playing(self):
        self.assertEqual(self.frames("5")[-1], [])
        self.c.playing = True; self.c.latched_gesture = None; self.c.gesture_history.clear()
        self.assertEqual(self.frames("5", start=200)[-1], [("pause", None)])

    def test_track_requires_valid_distance_and_latches(self):
        self.assertEqual(self.frames("3", distance=None)[-1], [("mode", "track")])
        self.c.latched_gesture = None; self.c.gesture_history.clear()
        self.assertEqual(self.frames("3", distance=20, start=300)[-1], [("mode", "track"), ("next", None)])
        self.assertEqual(self.c.update("3", True, 20, 450), [])

    def test_distance_rejects_bad_and_spike(self):
        f = DistanceFilter(Config())
        self.assertIsNone(f.add(0)); self.assertIsNone(f.add(50))
        self.assertEqual(f.add(20), 20.0); self.assertIsNone(f.add(35))


if __name__ == "__main__":
    unittest.main()
