"""귀: Vosk로 한국어 음성을 오프라인 인식."""
import json
import queue

import config


class Ears:
    def __init__(self, voice):
        import sounddevice as sd
        from vosk import KaldiRecognizer, Model, SetLogLevel

        SetLogLevel(-1)
        self.sd = sd
        self.voice = voice
        self.q = queue.Queue()
        self.rec = KaldiRecognizer(Model(config.VOSK_MODEL_PATH), config.MIC_SAMPLE_RATE)

    def _callback(self, indata, frames, time_info, status):
        # 로봇이 말하는 동안에는 자기 목소리를 듣지 않도록 버림
        if not self.voice.speaking.is_set():
            self.q.put(bytes(indata))

    def listen(self):
        """문장이 하나 끝날 때마다 인식된 글자를 돌려주는 제너레이터."""
        with self.sd.RawInputStream(
            samplerate=config.MIC_SAMPLE_RATE, blocksize=8000, dtype="int16",
            channels=1, device=config.MIC_DEVICE, callback=self._callback,
        ):
            while True:
                data = self.q.get()
                if self.voice.speaking.is_set():
                    self.rec.Reset()
                    continue
                if self.rec.AcceptWaveform(data):
                    text = json.loads(self.rec.Result()).get("text", "").strip()
                    if text:
                        yield text
