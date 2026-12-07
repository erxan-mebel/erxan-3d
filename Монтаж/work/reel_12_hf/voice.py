"""Synthesize the Kazakh voiceover line by line (Piper, ISSAI), write voice.wav + timing.json."""
import json, subprocess, wave
from pathlib import Path
from piper import PiperVoice, SynthesisConfig

HERE = Path(__file__).parent
LINES = [
 "Ас үйге қанша розетка керек? Санап көрейік.",
 "Тоңазытқыш. Біреу. Үстіндегі шкафта.",
 "Духовка. Біреу. Бөлек желіде.",
 "Плита. Қуатына сай бөлек кабель.",
 "Ыдыс жуғыш. Біреу. Көрші шкафта, машинаның артында емес.",
 "Сорғыш. Біреу. Үстіңгі шкафта.",
 "Микротолқынды пеш. Тағы біреу. Алты болды, ал шәйнекті қосатын жер жоқ.",
 "Шәйнек пен кофемашина. Екеу. Үстелден он-он бес сантиметр жоғары.",
 "Тостер мен блендер. Тағы екеу.",
 "Подсветка. Біреу. Шкафтағы қуат блогының жанында.",
 "Мойканың астына тағы бір-екеу — су жылытқышқа немесе майдалағышқа. Оларды құбырдан жоғары, ток жылыстауынан қорғанысымен қойыңыз.",
 "Және зарядка. Телефон жататын жерге.",
 "Барлығы шамамен он төрт. Бірақ санау аз.",
 "Электрикке дейін техника жоспары керек: моделі мен қуаты.",
 "Соған қарап қуатты құрылғылар бөлек желілерге тартылады.",
 "Бұл тек розетка, ал ас үйде шешімдер ондаған.",
 "Жазылыңыз — ас үйді қадам-қадам талдаймыз.",
]
GAP = 0.25
v = PiperVoice.load(str(HERE / "../tts/kk_KZ-issai-high.onnx"))
cfg = SynthesisConfig(speaker_id=1, length_scale=0.8)
parts = HERE / "../tmp_reel_12"; parts.mkdir(exist_ok=True)
t, timing, inputs, filt = 0.4, [], [], []
for i, line in enumerate(LINES):
    p = parts / f"l{i:02}.wav"
    with wave.open(str(p), "wb") as w:
        v.synthesize_wav(line, w, syn_config=cfg)
    q = parts / f"t{i:02}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,aresample=48000",
                    str(q)], check=True)
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(q)]))
    timing.append({"start": round(t, 2), "end": round(t + d, 2), "text": line})
    inputs += ["-i", str(q)]
    filt.append(f"[{i}:a]adelay={int(t * 1000)}|{int(t * 1000)}[a{i}]")
    t += d + GAP
total = round(t + 0.6, 2)
mix = ";".join(filt) + ";" + "".join(f"[a{i}]" for i in range(len(LINES))) + \
      f"amix=inputs={len(LINES)}:normalize=0,apad=whole_dur={total},atrim=0:{total},highpass=f=70,equalizer=f=3000:t=q:w=1.5:g=2,acompressor=threshold=-20dB:ratio=3:makeup=2,loudnorm=I=-15:TP=-1.5[out]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", mix, "-map", "[out]", "-ac", "2",
                "-c:a", "aac", "-b:a", "192k", str(HERE / "assets/voice.m4a")], check=True)
json.dump({"lines": timing, "voice_end": total}, open(HERE / "timing.json", "w"), ensure_ascii=False, indent=1)
print("voice ok", total)
