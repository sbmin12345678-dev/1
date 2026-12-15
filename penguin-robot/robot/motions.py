"""몸짓 모음: 뒤뚱 걷기, 회전, 눗눗(부리 내밀기), 춤, 날갯짓 등."""
import math
import threading
import time

import config
from robot.servos import Servos


class Motions:
    def __init__(self, servos: Servos, sound=None):
        self.s = servos
        self.sound = sound            # robot.voice.Voice (경적 소리용, 없어도 됨)
        self._lock = threading.Lock()  # 몸짓은 한 번에 하나씩
        self.log = print if servos.simulate else (lambda *_: None)

    # ───────── 걷기 (사인파 진동자 방식) ─────────
    def _oscillate(self, cycles, period, amp, offset, phase):
        """amp/offset/phase: hip_l, hip_r, ankle_l, ankle_r 순서."""
        names = ["hip_l", "hip_r", "ankle_l", "ankle_r"]
        dt = 0.02
        t = 0.0
        total = cycles * period
        while t < total:
            w = 2 * math.pi * t / period
            self.s.set_many(
                {n: offset[i] + amp[i] * math.sin(w + phase[i]) for i, n in enumerate(names)}
            )
            time.sleep(dt)
            t += dt

    def walk(self, steps: int = 4, direction: int = 1):
        """direction: 1 = 앞으로, -1 = 뒤로. 발목을 먼저 기울여 한쪽 발을 들고 고관절로 내딛음."""
        with self._lock:
            self.log(f"[몸짓] 뒤뚱뒤뚱 {'앞' if direction > 0 else '뒤'}으로 {steps}걸음")
            h, a = config.WALK_HIP_AMP, config.WALK_ANKLE_AMP
            self._oscillate(
                cycles=steps,
                period=config.WALK_STEP_SEC,
                amp=[h, h, a, a],
                offset=[0, 0, 4, -4],
                phase=[0, 0, direction * -math.pi / 2, direction * -math.pi / 2],
            )
            self.s.home(0.3)

    def turn(self, steps: int = 3, direction: int = 1):
        """direction: 1 = 왼쪽, -1 = 오른쪽. 한쪽 고관절만 크게 흔들어서 제자리 회전."""
        with self._lock:
            self.log(f"[몸짓] {'왼' if direction > 0 else '오른'}쪽으로 회전")
            h, a = config.WALK_HIP_AMP, config.WALK_ANKLE_AMP
            big, small = (h, h * 0.3) if direction > 0 else (h * 0.3, h)
            self._oscillate(
                cycles=steps,
                period=config.WALK_STEP_SEC,
                amp=[big, small, a, a],
                offset=[0, 0, 4, -4],
                phase=[0, 0, -math.pi / 2, -math.pi / 2],
            )
            self.s.home(0.3)

    def waddle(self, cycles: int = 3):
        """제자리에서 좌우로 뒤뚱뒤뚱 (펭귄 기본기)."""
        with self._lock:
            self.log("[몸짓] 제자리 뒤뚱뒤뚱")
            a = config.WALK_ANKLE_AMP
            self._oscillate(cycles, 0.8, [0, 0, a, a], [0, 0, 0, 0], [0, 0, 0, 0])
            self.s.home(0.3)

    # ───────── 부리 ─────────
    def noot(self, times: int = 2):
        """눗눗! 부리를 쭉 내밀고 입을 뻐끔거리며 경적 소리."""
        with self._lock:
            self.log(f"[몸짓] 눗눗 x{times}")
            self.s.glide({"beak_push": config.BEAK_PUSH_OUT}, 0.15)
            for _ in range(times):
                if self.sound:
                    self.sound.honk_async()
                self.s.glide({"jaw": config.JAW_OPEN, "flipper_l": 30, "flipper_r": 30}, 0.07)
                time.sleep(0.12)
                self.s.glide({"jaw": 0, "flipper_l": 0, "flipper_r": 0}, 0.07)
                time.sleep(0.12)
            self.s.glide({"beak_push": 0}, 0.2)

    def set_jaw(self, openness: float):
        """립싱크용: 0.0(닫힘) ~ 1.0(최대)."""
        self.s.set("jaw", config.JAW_OPEN * max(0.0, min(1.0, openness)))

    # ───────── 날개 / 기타 ─────────
    def wave(self, times: int = 3):
        with self._lock:
            self.log("[몸짓] 날개 흔들어 인사")
            for _ in range(times):
                self.s.glide({"flipper_r": 65}, 0.15)
                self.s.glide({"flipper_r": 30}, 0.15)
            self.s.glide({"flipper_r": 0}, 0.2)

    def flap(self, times: int = 4):
        with self._lock:
            self.log("[몸짓] 파닥파닥")
            for _ in range(times):
                self.s.glide({"flipper_l": 55, "flipper_r": 55}, 0.1)
                self.s.glide({"flipper_l": 0, "flipper_r": 0}, 0.1)

    def dance(self):
        with self._lock:
            self.log("[몸짓] 펭귄 댄스!")
            for i in range(4):
                side = 1 if i % 2 == 0 else -1
                self.s.glide(
                    {"ankle_l": 20 * side, "ankle_r": 20 * side,
                     "flipper_l": 50 if side > 0 else 0, "flipper_r": 0 if side > 0 else 50},
                    0.3,
                )
            self.s.home(0.3)
        self.noot(2)

    def surprised(self):
        with self._lock:
            self.log("[몸짓] 깜짝!")
            self.s.glide({"flipper_l": 70, "flipper_r": 70, "jaw": config.JAW_OPEN,
                          "ankle_l": -8, "ankle_r": -8}, 0.12)
            time.sleep(0.4)
            self.s.home(0.4)

    def sad(self):
        with self._lock:
            self.log("[몸짓] 시무룩…")
            self.s.glide({"flipper_l": -15, "flipper_r": -15, "hip_l": 0}, 0.6)
            time.sleep(0.8)
            self.s.home(0.6)

    # Claude가 고른 action 이름 → 실제 몸짓
    def do(self, action: str):
        table = {
            "none": lambda: None,
            "walk_forward": lambda: self.walk(4, 1),
            "walk_backward": lambda: self.walk(3, -1),
            "turn_left": lambda: self.turn(3, 1),
            "turn_right": lambda: self.turn(3, -1),
            "noot": lambda: self.noot(2),
            "waddle": lambda: self.waddle(3),
            "wave": lambda: self.wave(),
            "flap": lambda: self.flap(),
            "dance": lambda: self.dance(),
            "surprised": lambda: self.surprised(),
            "sad": lambda: self.sad(),
        }
        table.get(action, table["none"])()


ACTIONS = [
    "none", "walk_forward", "walk_backward", "turn_left", "turn_right",
    "noot", "waddle", "wave", "flap", "dance", "surprised", "sad",
]
