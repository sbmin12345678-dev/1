"""서보 센터 맞추기 도구.

조립 전에 실행해서 서보를 모두 90도로 맞춘 뒤 혼(팔)을 끼우고,
조립 후에는 각 서보를 1도씩 움직여 '차렷 자세'를 찾아 config.py의 SERVO_CENTER에 적으세요.
"""
import config
from adafruit_servokit import ServoKit

kit = ServoKit(channels=16)
names = list(config.SERVO_CHANNELS)
center = dict(config.SERVO_CENTER)

for n in names:
    ch = config.SERVO_CHANNELS[n]
    kit.servo[ch].set_pulse_width_range(config.SERVO_PULSE_MIN_US, config.SERVO_PULSE_MAX_US)
    kit.servo[ch].angle = center[n]

print("모든 서보를 센터로 맞췄어요.")
print("명령: 서보이름 선택 → '+' / '-' 로 1도씩, '++' / '--' 로 5도씩, 엔터 = 다음 서보, q = 끝")
for n in names:
    ch = config.SERVO_CHANNELS[n]
    while True:
        cmd = input(f"[{n}] 현재 {center[n]}도 > ").strip()
        step = {"+": 1, "-": -1, "++": 5, "--": -5}.get(cmd)
        if step:
            center[n] = max(0, min(180, center[n] + step))
            kit.servo[ch].angle = center[n]
        elif cmd == "q":
            break
        elif cmd == "":
            break
    if cmd == "q":
        break

print("\nconfig.py의 SERVO_CENTER를 아래로 바꾸세요:\n")
print("SERVO_CENTER = {")
for n in names:
    print(f'    "{n}": {center[n]},')
print("}")
