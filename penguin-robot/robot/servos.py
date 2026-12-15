"""서보 제어. 실제 PCA9685 보드가 없으면 자동으로 '시뮬레이션 모드'(화면에 출력)로 동작."""
import threading
import time

import config


class Servos:
    def __init__(self, simulate: bool = False):
        self.simulate = simulate
        self._kit = None
        self._lock = threading.Lock()
        # 이름 -> 현재 '센터 기준 오프셋' 각도
        self.pos = {name: 0.0 for name in config.SERVO_CHANNELS}

        if not simulate:
            try:
                from adafruit_servokit import ServoKit

                self._kit = ServoKit(channels=16)
                for name, ch in config.SERVO_CHANNELS.items():
                    self._kit.servo[ch].set_pulse_width_range(
                        config.SERVO_PULSE_MIN_US, config.SERVO_PULSE_MAX_US
                    )
            except Exception as e:  # 보드 없음 / I2C 꺼짐 / 라이브러리 없음
                print(f"[서보] PCA9685를 못 찾아서 시뮬레이션 모드로 동작해요: {e}")
                self.simulate = True

    def set(self, name: str, offset: float):
        """센터 기준 offset(도)으로 이동. 안전 범위를 넘으면 잘라냄."""
        limit = config.SERVO_LIMIT[name]
        offset = max(-limit, min(limit, offset))
        self.pos[name] = offset
        if self.simulate:
            return
        signed = -offset if config.SERVO_REVERSED[name] else offset
        angle = max(0.0, min(180.0, config.SERVO_CENTER[name] + signed))
        with self._lock:
            self._kit.servo[config.SERVO_CHANNELS[name]].angle = angle

    def set_many(self, targets: dict):
        for name, offset in targets.items():
            self.set(name, offset)

    def glide(self, targets: dict, duration: float, steps_per_sec: int = 50):
        """여러 서보를 동시에 부드럽게 이동."""
        start = {n: self.pos[n] for n in targets}
        steps = max(1, int(duration * steps_per_sec))
        for i in range(1, steps + 1):
            t = i / steps
            t = t * t * (3 - 2 * t)  # 부드러운 가감속
            self.set_many({n: start[n] + (targets[n] - start[n]) * t for n in targets})
            time.sleep(duration / steps)

    def home(self, duration: float = 0.5):
        """차렷 자세."""
        self.glide({n: 0.0 for n in config.SERVO_CHANNELS}, duration)

    def relax(self):
        """서보 힘 풀기 (종료할 때)."""
        if self.simulate or self._kit is None:
            return
        for ch in config.SERVO_CHANNELS.values():
            self._kit.servo[ch].angle = None
