#!/usr/bin/env python3
"""Звук: по tones.txt (кадр -> частота) синтезирует WAV, по короткому "писку" на кадр.
python3 make_audio.py tones.txt out.wav FPS"""
import math, struct, sys, wave

tones_file, out, fps = sys.argv[1], sys.argv[2], int(sys.argv[3])
RATE = 44100
spf = RATE // fps                      # сэмплов на кадр
tones = sorted((int(a), float(b)) for a, b in (l.split() for l in open(tones_file)))
buf = bytearray()
phase = 0.0
for _, f in tones:
    for s in range(spf):
        env = min(1.0, s / 60, (spf - s) / 60)          # мягкие края, без щелчков
        v = 0.0
        if f > 0:
            phase += 2 * math.pi * f / RATE
            v = 0.25 * env * (1 if math.sin(phase) > 0 else -1) * 0.5 + 0.25 * env * math.sin(phase)
        buf += struct.pack("<h", int(v * 32767))
with wave.open(out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(bytes(buf))
print(f"{out}: {len(tones)} frames, {len(tones) / fps:.1f} s")
