"""Plays raw 16-bit 44.1 kHz mono PCM on the PC.

Usage: python play.py received.pcm
"""
import sys

import numpy as np
import sounddevice as sd

SAMPLE_RATE = 44100

if len(sys.argv) != 2:
    sys.exit(__doc__)

audio = np.fromfile(sys.argv[1], dtype="<i2")
print(f"Playing {len(audio)} samples ({len(audio) / SAMPLE_RATE:.2f} s)")
sd.play(audio, samplerate=SAMPLE_RATE)
sd.wait()
