"""몸짓 하나씩 시험하기 — 조립 후 걷기를 맞출 때 사용.

  python motion_test.py          # 메뉴에서 골라서 실행
  python motion_test.py --sim    # 서보 없이
"""
import sys

from robot.motions import Motions
from robot.servos import Servos

servos = Servos(simulate="--sim" in sys.argv)
m = Motions(servos)
servos.home()

menu = {
    "1": ("차렷", lambda: servos.home()),
    "2": ("왼쪽 고관절만 +20도 (발끝이 어느 쪽으로 도는지 확인)", lambda: servos.glide({"hip_l": 20}, 0.5)),
    "3": ("오른쪽 고관절만 +20도", lambda: servos.glide({"hip_r": 20}, 0.5)),
    "4": ("왼쪽 발목만 +15도 (몸이 어느 쪽으로 기우는지 확인)", lambda: servos.glide({"ankle_l": 15}, 0.5)),
    "5": ("오른쪽 발목만 +15도", lambda: servos.glide({"ankle_r": 15}, 0.5)),
    "6": ("제자리 뒤뚱", lambda: m.waddle(3)),
    "7": ("앞으로 4걸음", lambda: m.walk(4, 1)),
    "8": ("뒤로 3걸음", lambda: m.walk(3, -1)),
    "9": ("왼쪽으로 돌기", lambda: m.turn(3, 1)),
    "0": ("눗눗", lambda: m.noot(2)),
    "d": ("춤", lambda: m.dance()),
    "w": ("날개 인사", lambda: m.wave()),
}
print("2~5번으로 양쪽이 '같은 방향'으로 움직이는지 먼저 확인하세요.")
print("한쪽만 반대면 config.py의 SERVO_REVERSED에서 그 서보를 True로.\n")
try:
    while True:
        for k, (name, _) in menu.items():
            print(f"  {k}. {name}")
        c = input("번호 (q=끝) > ").strip()
        if c == "q":
            break
        if c in menu:
            menu[c][1]()
finally:
    servos.home()
    servos.relax()
