"""Hardware-independent AIR DJ controller core (Python 3.7+).

Input to update(): a classified gesture ("0", "1", "2", "3", "5", or None),
whether a hand is visible, and a filtered distance in centimetres.  Adapters for
the camera and ultrasonic board intentionally live outside this module.
"""
from __future__ import print_function

from collections import Counter, deque
from dataclasses import dataclass
from enum import Enum
from statistics import median
from typing import Optional


class Mode(str, Enum):
    IDLE = "idle"
    VOLUME = "volume"
    SEEK = "seek"
    TRACK = "track"


@dataclass
class Config:
    stable_frames: int = 6          # ~200 ms at 30 fps
    cooldown_ms: int = 700
    distance_min_cm: float = 8.0
    distance_max_cm: float = 40.0
    max_distance_jump_cm: float = 12.0
    value_deadband_percent: int = 3
    value_update_ms: int = 120
    distance_window: int = 5


class DistanceFilter:
    """Reject invalid/outlier raw values then take a short median filter."""
    def __init__(self, config):
        self.config = config
        self.values = deque(maxlen=config.distance_window)
        self.last = None

    def add(self, raw_cm):
        if raw_cm is None or raw_cm <= 0:
            return None
        if not self.config.distance_min_cm <= raw_cm <= self.config.distance_max_cm:
            return None
        if self.last is not None and abs(raw_cm - self.last) > self.config.max_distance_jump_cm:
            return None
        self.values.append(raw_cm)
        self.last = float(median(self.values))
        return self.last


class AirDJController:
    """Produces commands; the player adapter is responsible for executing them."""
    def __init__(self, config=None):
        self.c = config or Config()
        self.mode = Mode.IDLE
        self.playing = False
        self.gesture_history = deque(maxlen=self.c.stable_frames)
        self.latched_gesture = None
        self.last_action_ms = -self.c.cooldown_ms
        self.last_value = None
        self.last_value_ms = 0
        self.seek_preview = None

    def _stable_gesture(self):
        if len(self.gesture_history) != self.c.stable_frames:
            return None
        candidate, count = Counter(self.gesture_history).most_common(1)[0]
        return candidate if candidate is not None and count == self.c.stable_frames else None

    def _map_percent(self, distance_cm):
        span = self.c.distance_max_cm - self.c.distance_min_cm
        return max(0, min(100, round((distance_cm - self.c.distance_min_cm) * 100 / span)))

    def _command_value(self, name, distance_cm, now_ms):
        if distance_cm is None:
            return []
        value = self._map_percent(distance_cm)
        changed = self.last_value is None or abs(value - self.last_value) >= self.c.value_deadband_percent
        due = now_ms - self.last_value_ms >= self.c.value_update_ms
        if changed and due:
            self.last_value, self.last_value_ms = value, now_ms
            return [(name, value)]
        return []

    def update(self, gesture, hand_visible, filtered_distance_cm, now_ms):
        """Return [(command, optional_value)]. Call once for each camera frame."""
        commands = []
        if not hand_visible or gesture is None:
            self.gesture_history.clear()
            # Releasing gesture 2 commits exactly one previously previewed position.
            if self.mode == Mode.SEEK and self.seek_preview is not None:
                commands.append(("seek_commit", self.seek_preview))
                self.seek_preview = None
            self.latched_gesture = None
            return commands

        self.gesture_history.append(gesture)
        stable = self._stable_gesture()
        if stable is None:
            return commands

        # A retained gesture is one-shot. Releasing it above arms it again.
        if stable == self.latched_gesture:
            if stable == "1":
                return self._command_value("set_volume", filtered_distance_cm, now_ms)
            if stable == "2":
                update = self._command_value("seek_preview", filtered_distance_cm, now_ms)
                if update:
                    self.seek_preview = update[0][1]
                return update
            return commands

        if now_ms - self.last_action_ms < self.c.cooldown_ms:
            return commands
        # Choosing another stable gesture ends a seek just like releasing it.
        if self.mode == Mode.SEEK and stable != "2" and self.seek_preview is not None:
            commands.append(("seek_commit", self.seek_preview))
            self.seek_preview = None
        self.latched_gesture = stable
        self.last_action_ms = now_ms
        self.last_value = None

        if stable == "0":
            if not self.playing:
                self.playing = True
                commands.append(("play", None))
        elif stable == "5":
            if self.playing:
                self.playing = False
                commands.append(("pause", None))
        elif stable == "1":
            self.mode = Mode.VOLUME
            commands.append(("mode", self.mode.value))
        elif stable == "2":
            self.mode = Mode.SEEK
            self.seek_preview = None
            commands.append(("mode", self.mode.value))
        elif stable == "3":
            self.mode = Mode.TRACK
            commands.append(("mode", self.mode.value))
            # Hand visibility and a valid, filtered distance are both required.
            if filtered_distance_cm is not None:
                if filtered_distance_cm < 10:
                    commands.append(("previous", None))
                elif filtered_distance_cm > 15:
                    commands.append(("next", None))
        return commands
