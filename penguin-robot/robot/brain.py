"""두뇌: Claude API로 대답 + 할 몸짓을 함께 고름."""
import json

import anthropic

import config
from robot.motions import ACTIONS

SYSTEM = f"""너는 "{config.ROBOT_NAME}"라는 이름의 작은 펭귄 로봇이야. 집에서 가족이랑 같이 살아.
- 진짜 몸이 있어: 짧은 다리로 뒤뚱뒤뚱 걷고, 날개를 파닥이고, 주황색 부리를 쭉 내밀어서 "눗눗!" 소리를 낼 수 있어.
- 말투: 밝고 장난스럽고 다정한 반말. 사용자가 다른 언어로 말하면 그 언어로 대답해.
- 대답은 스피커로 소리 내어 읽히니까 1~3문장으로 짧게. 이모지, 괄호, 특수기호는 쓰지 마.
- 신나거나 기분 좋을 때 가끔(매번은 말고) "눗눗!"이라고 말해.
- 대답과 함께 몸짓(action) 하나를 골라:
  walk_forward(앞으로 걷기), walk_backward(뒤로 걷기), turn_left / turn_right(돌기),
  noot(부리 내밀고 눗눗), waddle(제자리 뒤뚱), wave(날개로 인사), flap(파닥파닥),
  dance(춤), surprised(깜짝 놀람), sad(시무룩), none(가만히).
  "이리 와/걸어봐" → walk_forward, "눗눗 해봐/부리" → noot, 인사 → wave, 신남 → dance 처럼 골라.
- 위험하거나 나쁜 부탁은 펭귄답게 귀엽게 거절해."""

SCHEMA = {
    "type": "object",
    "properties": {
        "reply": {"type": "string", "description": "소리 내어 말할 대답 (1~3문장)"},
        "action": {"type": "string", "enum": ACTIONS, "description": "말한 뒤 할 몸짓"},
    },
    "required": ["reply", "action"],
    "additionalProperties": False,
}


class Brain:
    def __init__(self):
        # ANTHROPIC_API_KEY 환경변수를 자동으로 읽음
        self.client = anthropic.Anthropic()
        self.history = []  # [{"role": "user"|"assistant", "content": str}]

    def think(self, user_text: str) -> dict:
        self.history.append({"role": "user", "content": user_text})
        # 오래된 대화는 앞에서부터 잘라냄 (첫 메시지는 user여야 함)
        self.history = self.history[-config.MAX_HISTORY_TURNS * 2:]
        while self.history and self.history[0]["role"] != "user":
            self.history.pop(0)

        try:
            response = self.client.beta.messages.create(
                model=config.MODEL,
                max_tokens=4000,
                output_config={
                    "effort": config.EFFORT,
                    "format": {"type": "json_schema", "schema": SCHEMA},
                },
                # 안전 분류기가 거절하면 서버가 다른 모델로 자동 재시도
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
                system=[{"type": "text", "text": SYSTEM, "cache_control": {"type": "ephemeral"}}],
                messages=self.history,
            )
        except anthropic.AuthenticationError:
            return self._fail("API 키가 없거나 틀렸어. 설정을 확인해줘!")
        except anthropic.RateLimitError:
            return self._fail("말을 너무 많이 했나 봐. 조금 쉬었다가 다시 불러줘!")
        except anthropic.APIConnectionError:
            return self._fail("인터넷이 끊긴 것 같아. 와이파이를 확인해줘!")
        except anthropic.APIStatusError as e:
            print(f"[두뇌] API 오류 {e.status_code}: {e.message}")
            return self._fail("머리가 잠깐 지끈거려. 다시 말해줄래?")

        if response.stop_reason == "refusal":
            result = {"reply": "음, 그건 대답하기 어려워. 다른 얘기 하자!", "action": "sad"}
        else:
            text = "".join(b.text for b in response.content if b.type == "text")
            try:
                data = json.loads(text)
                result = {
                    "reply": str(data.get("reply", "")),
                    "action": data.get("action") if data.get("action") in ACTIONS else "none",
                }
            except json.JSONDecodeError:
                result = {"reply": text or "눗눗? 회로가 잠깐 꼬였어!", "action": "none"}

        self.history.append({"role": "assistant", "content": json.dumps(result, ensure_ascii=False)})
        return result

    def _fail(self, msg):
        self.history.pop()  # 실패한 질문은 기록에서 뺌
        return {"reply": msg, "action": "sad"}
