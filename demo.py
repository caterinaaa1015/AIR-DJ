"""Run without any hardware: python demo.py"""
from air_dj_core import AirDJController, DistanceFilter


def feed(controller, filt, gesture, hand, raw, t):
    distance = filt.add(raw) if raw is not None else None
    result = controller.update(gesture, hand, distance, t)
    if result:
        print("t={:4} gesture={!r} distance={!r} -> {}".format(t, gesture, distance, result))


if __name__ == "__main__":
    c, f = AirDJController(), DistanceFilter(AirDJController().c)
    t = 0
    # Stable 0 starts playback once; a held 0 cannot retrigger.
    for _ in range(6):
        feed(c, f, "0", True, 20, t); t += 40
    feed(c, f, None, False, None, t); t += 800
    # Stable 1 selects volume, then hand movement emits rate-limited changes.
    for _ in range(6):
        feed(c, f, "1", True, 12, t); t += 40
    for raw in (14, 16, 20, 23, 26):
        feed(c, f, "1", True, raw, t); t += 140
    feed(c, f, None, False, None, t); t += 800
    # Stable 3 with >15 cm changes exactly one track.
    for _ in range(6):
        feed(c, f, "3", True, 22, t); t += 40
