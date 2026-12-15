"""펭귄 로봇 설정 파일 — 조립한 로봇에 맞게 여기 숫자만 고치면 됩니다."""

# ───────── 이름 / 성격 ─────────
ROBOT_NAME = "핑구"

# 이 단어가 들리면 대답함. 빈 리스트 []로 두면 들리는 말마다 다 대답함.
# (Vosk가 이름을 잘못 알아들을 때가 많아서 비슷한 발음을 여러 개 넣어둠)
WAKE_WORDS = ["핑구", "핑꾸", "빙구", "펭구", "핑코"]
# 한 번 부른 뒤 이 시간(초) 동안은 이름 없이 말해도 대답함
CONVERSATION_WINDOW_SEC = 20

# ───────── Claude API ─────────
MODEL = "claude-opus-5-5"
EFFORT = "low"          # low = 빠른 대답 (대화용으로 충분). 더 똑똑하게: "medium"
MAX_HISTORY_TURNS = 20  # 기억할 최근 대화 수

# ───────── 서보 (PCA9685 채널 번호) ─────────
# 다리 4개는 '오토(Otto) 방식' 2족 보행: 고관절(좌우 회전) + 발목(옆으로 기울이기)
SERVO_CHANNELS = {
    "hip_l": 0,       # 왼쪽 고관절
    "hip_r": 1,       # 오른쪽 고관절
    "ankle_l": 2,     # 왼쪽 발목
    "ankle_r": 3,     # 오른쪽 발목
    "jaw": 4,         # 아래 부리 (입 벌리기 / 말할 때 립싱크)
    "beak_push": 5,   # 부리 전체를 앞으로 쭉 내밀기 (눗눗!)
    "flipper_l": 6,   # 왼쪽 날개
    "flipper_r": 7,   # 오른쪽 날개
}

# 각 서보의 '차렷 자세' 각도. calibrate.py로 맞춘 뒤 여기 적어 넣기.
SERVO_CENTER = {
    "hip_l": 90, "hip_r": 90,
    "ankle_l": 90, "ankle_r": 90,
    "jaw": 90, "beak_push": 90,
    "flipper_l": 90, "flipper_r": 90,
}

# 반대로 장착된 서보는 True.
# 3d/ 폴더의 설계는 양쪽 다리 서보가 '같은 방향'으로 들어가서 다리는 전부 False가 기본.
# motion_test.py로 확인했을 때 한쪽만 반대로 움직이면 그쪽을 True로.
SERVO_REVERSED = {
    "hip_l": False, "hip_r": False,
    "ankle_l": False, "ankle_r": False,
    "jaw": False, "beak_push": False,
    "flipper_l": False, "flipper_r": True,
}

# 안전 범위 — 이 이상 돌리면 기구가 부딪히는 각도 (센터 기준 ±)
SERVO_LIMIT = {
    "hip_l": 40, "hip_r": 40,
    "ankle_l": 25, "ankle_r": 25,   # 3D 설계상 25도 넘으면 다리 박스가 바닥에 닿음
    "jaw": 35, "beak_push": 40,
    "flipper_l": 70, "flipper_r": 70,
}

# 서보 펄스 폭 (서보 종류마다 다름. MG996R/MG90S는 보통 500~2500)
SERVO_PULSE_MIN_US = 500
SERVO_PULSE_MAX_US = 2500

# 부리 동작 각도 (센터 기준)
JAW_OPEN = 30          # 입 최대로 벌릴 때
BEAK_PUSH_OUT = 35     # 부리 쭉 내밀 때

# ───────── 걷기 ─────────
WALK_STEP_SEC = 1.0      # 한 걸음 주기 (작을수록 빠름, 너무 작으면 넘어짐)
WALK_HIP_AMP = 25        # 다리 흔드는 폭
WALK_ANKLE_AMP = 18      # 뒤뚱거리는 폭 (펭귄 느낌의 핵심!)

# ───────── 소리 ─────────
# 직접 녹음한 '눗눗' 소리가 있으면 sounds/honk.wav 에 넣으면 그걸 씀.
# 없으면 프로그램이 경적 소리를 합성해서 냄.
HONK_WAV = "sounds/honk.wav"
TTS_LANG = "ko"
VOICE_PITCH = 1.35     # 목소리 높이 (1.0 = 원래 목소리, 클수록 귀여움)
VOICE_SPEED = 1.05

# ───────── 음성 인식 (Vosk, 오프라인) ─────────
VOSK_MODEL_PATH = "models/vosk-model-small-ko-0.22"
MIC_SAMPLE_RATE = 16000
MIC_DEVICE = None      # None = 기본 마이크. 안 되면 `python -m sounddevice`로 번호 확인
