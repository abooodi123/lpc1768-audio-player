"""Converts raw 16-bit little-endian mono PCM into a C header stored in flash.

Usage: python pcm_to_header.py clip.pcm audio_data.h
"""
import struct
import sys
from pathlib import Path

FLASH_BYTES = 512 * 1024
CODE_RESERVE = 16 * 1024      # leave room for the program itself


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)

    data = Path(sys.argv[1]).read_bytes()
    data = data[:len(data) // 2 * 2]          # drop an odd trailing byte
    if len(data) > FLASH_BYTES - CODE_RESERVE:
        sys.exit(f"Clip is {len(data)} bytes; it does not fit in the LPC1768's 512 KB of flash.")

    count = len(data) // 2
    samples = struct.unpack(f"<{count}h", data)

    lines = [
        "#ifndef AUDIO_DATA_H",
        "#define AUDIO_DATA_H",
        "",
        "#include <stdint.h>",
        "",
        "// const keeps the array in flash instead of the 32 KB of RAM",
        f"const int16_t audio_data[{count}] = {{",
    ]
    for i in range(0, count, 12):
        lines.append("    " + ", ".join(map(str, samples[i:i + 12])) + ",")
    lines += ["};", "", f"const unsigned int audio_data_length = {count};", "", "#endif // AUDIO_DATA_H", ""]

    Path(sys.argv[2]).write_text("\n".join(lines))
    print(f"{sys.argv[2]}: {count} samples, {count / 44100:.2f} s at 44.1 kHz")


if __name__ == "__main__":
    main()
