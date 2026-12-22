"""Writes a short 44.1 kHz test melody as raw 16-bit PCM.

Usage: python make_test_clip.py test_clip.pcm
"""
import math
import struct
import sys

RATE = 44100
NOTES_HZ = [523.25, 659.25, 783.99, 1046.50]   # C5 E5 G5 C6
NOTE_SECONDS = 0.4


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    samples = []
    for freq in NOTES_HZ:
        n = int(RATE * NOTE_SECONDS)
        for i in range(n):
            fade = min(1.0, i / 400, (n - i) / 4000)     # avoid clicks between notes
            samples.append(int(20000 * fade * math.sin(2 * math.pi * freq * i / RATE)))
    with open(sys.argv[1], "wb") as f:
        f.write(struct.pack(f"<{len(samples)}h", *samples))


if __name__ == "__main__":
    main()
