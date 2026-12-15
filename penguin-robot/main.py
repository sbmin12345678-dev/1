"""펭귄 로봇 실행 파일.

  python main.py              # 실제 로봇 (마이크로 듣고 스피커로 말함)
  python main.py --text       # 마이크 대신 키보드로 대화 (테스트용)
  python main.py --sim        # 서보 없이 시뮬레이션 (컴퓨터에서 테스트)
  python main.py --sim --text --mute   # 하드웨어 전혀 없이 테스트
"""
import argparse
import random
import threading
import time

import config
from robot.brain import Brain
from robot.motions import Motions
from robot.servos import Servos
from robot.voice import Voice

# 말 안 걸어도 가끔 혼자 하는 짓
IDLE_ACTIONS = ["waddle", "noot", "flap", "none", "none"]
IDLE_EVERY_SEC = (40, 90)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", action="store_true", help="키보드로 대화")
    ap.add_argument("--sim", action="store_true", help="서보 없이 시뮬레이션")
    ap.add_argument("--mute", action="store_true", help="스피커 끄기")
    ap.add_argument("--no-idle", action="store_true", help="혼자 노는 동작 끄기")
    args = ap.parse_args()

    servos = Servos(simulate=args.sim)
    motions = Motions(servos)
    voice = Voice(motions, mute=args.mute)
    motions.sound = voice
    brain = Brain()

    servos.home()
    busy = threading.Event()
    last_talk = [time.time()]

    def idle_loop():
        while True:
            time.sleep(random.uniform(*IDLE_EVERY_SEC))
            if not busy.is_set() and time.time() - last_talk[0] > 30:
                motions.do(random.choice(IDLE_ACTIONS))

    if not args.no_idle:
        threading.Thread(target=idle_loop, daemon=True).start()

    def respond(text):
        busy.set()
        try:
            motions.set_jaw(0)
            result = brain.think(text)
            # 말하면서 동시에 몸짓하면 넘어질 수 있는 걷기는 말 끝난 뒤에
            if result["action"] in ("wave", "flap", "noot"):
                t = threading.Thread(target=motions.do, args=(result["action"],))
                t.start()
                voice.say(result["reply"])
                t.join()
            else:
                voice.say(result["reply"])
                motions.do(result["action"])
        finally:
            last_talk[0] = time.time()
            busy.clear()

    motions.noot(2)
    voice.say(f"안녕! 나는 {config.ROBOT_NAME}야. 눗눗!")

    if args.text:
        print("(글자로 말 걸어보세요. 종료: Ctrl+C)")
        while True:
            text = input("🙂 나: ").strip()
            if text:
                respond(text)
    else:
        from robot.ears import Ears

        ears = Ears(voice)
        awake_until = 0.0
        print(f"(듣는 중… '{config.ROBOT_NAME}'라고 불러보세요. 종료: Ctrl+C)")
        for heard in ears.listen():
            print(f"👂 들음: {heard}")
            now = time.time()
            called = not config.WAKE_WORDS or any(w in heard for w in config.WAKE_WORDS)
            if called or now < awake_until:
                respond(heard)
                awake_until = time.time() + config.CONVERSATION_WINDOW_SEC


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n잘 자! 눗눗…")
