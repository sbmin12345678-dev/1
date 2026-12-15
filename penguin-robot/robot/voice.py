"""말하기(TTS + 부리 립싱크)와 '눗눗' 경적 소리."""
import os
import subprocess
import tempfile
import threading
import time
import wave

import numpy as np

import config


def _load_wav(path):
    with wave.open(path, "rb") as w:
        sr = w.getframerate()
        ch = w.getnchannels()
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    if ch > 1:
        data = data.reshape(-1, ch).mean(axis=1)
    return data, sr


def synth_honk(sr=22050):
    """경적 소리 합성: 짧은 '뿌-' 두 번 (톱니파 + 저역통과 + 약간 떨림)."""
    def toot(freq, dur):
        t = np.arange(int(sr * dur)) / sr
        f = freq * (1 + 0.03 * np.sin(2 * np.pi * 7 * t)) * (1 - 0.06 * t / dur)
        phase = 2 * np.pi * np.cumsum(f) / sr
        wav = sum(np.sin(k * phase) / k for k in range(1, 8))  # 배음 섞기 → 나팔 느낌
        env = np.minimum(1, t / 0.015) * np.minimum(1, (dur - t) / 0.04)
        return 0.35 * wav * env
    gap = np.zeros(int(sr * 0.07))
    return np.concatenate([toot(330, 0.16), gap]).astype(np.float32), sr


class Voice:
    def __init__(self, motions=None, mute: bool = False):
        self.motions = motions
        self.mute = mute
        self.speaking = threading.Event()  # 말하는 중엔 마이크가 듣지 않도록
        self._sd = None
        if not mute:
            try:
                import sounddevice as sd

                self._sd = sd
            except Exception as e:
                print(f"[소리] 스피커를 못 써서 소리 없이 동작해요: {e}")
                self.mute = True

        if os.path.exists(config.HONK_WAV):
            self.honk_audio = _load_wav(config.HONK_WAV)
        else:
            self.honk_audio = synth_honk()

    # ───────── 재생 ─────────
    def _play(self, audio, sr, lipsync=False):
        if lipsync and self.motions:
            threading.Thread(target=self._lipsync, args=(audio, sr), daemon=True).start()
        if self.mute:
            time.sleep(len(audio) / sr)
            return
        self._sd.play(audio, sr)
        self._sd.wait()

    def _lipsync(self, audio, sr):
        """소리 크기(RMS)에 맞춰 아래 부리를 벌렸다 닫았다."""
        chunk = int(sr * 0.05)
        peak = np.sqrt(np.mean(audio**2)) * 2.5 + 1e-6
        start = time.time()
        for i in range(0, len(audio), chunk):
            rms = np.sqrt(np.mean(audio[i:i + chunk] ** 2))
            self.motions.set_jaw(rms / peak)
            wait = start + (i + chunk) / sr - time.time()
            if wait > 0:
                time.sleep(wait)
        self.motions.set_jaw(0)

    def honk(self):
        audio, sr = self.honk_audio
        self._play(audio, sr)

    def honk_async(self):
        threading.Thread(target=self.honk, daemon=True).start()

    # ───────── 말하기 ─────────
    def _tts_to_wav(self, text):
        """gTTS로 음성 생성 → ffmpeg로 목소리 높이/속도 바꿔서 wav로."""
        from gtts import gTTS

        tmp = tempfile.mkdtemp()
        mp3, wav_path = os.path.join(tmp, "say.mp3"), os.path.join(tmp, "say.wav")
        gTTS(text=text, lang=config.TTS_LANG).save(mp3)
        p, s = config.VOICE_PITCH, config.VOICE_SPEED
        # asetrate로 음높이를 올리고 atempo로 원래 속도로 되돌림
        filt = f"asetrate=24000*{p},aresample=22050,atempo={s / p:.3f}"
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-af", filt, "-ac", "1", wav_path],
            check=True,
        )
        return wav_path

    def say(self, text):
        print(f"🐧 {config.ROBOT_NAME}: {text}")
        if not text.strip():
            return
        self.speaking.set()
        try:
            if self.mute:
                # 소리 없이도 부리는 움직이게: 글자 수만큼 뻐끔뻐끔
                if self.motions:
                    for _ in range(min(len(text) // 3, 30)):
                        self.motions.set_jaw(0.8)
                        time.sleep(0.09)
                        self.motions.set_jaw(0)
                        time.sleep(0.09)
                return
            audio, sr = _load_wav(self._tts_to_wav(text))
            self._play(audio, sr, lipsync=True)
        except Exception as e:
            print(f"[소리] 말하기 실패 (인터넷/ffmpeg 확인): {e}")
        finally:
            time.sleep(0.3)  # 스피커 잔향이 마이크에 안 들어가게
            self.speaking.clear()
