"""Captures one clip from uart-streamer and saves it as raw PCM.

Usage: python receive.py COM14 clip.pcm received.pcm
The original clip is used to know how many bytes to expect and to verify them.
"""
import sys
from pathlib import Path

import serial

BAUD_RATE = 921600
START_MARKER = b"START"


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    port, original_path, output_path = sys.argv[1:]
    original = Path(original_path).read_bytes()
    expected = len(original) // 2 * 2

    try:
        # The timeout must cover the 5 s pause between passes plus the transfer
        with serial.Serial(port, BAUD_RATE, timeout=20) as ser:
            ser.reset_input_buffer()
            print("Waiting for START marker...")
            if not ser.read_until(START_MARKER).endswith(START_MARKER):
                sys.exit("No START marker received.")
            data = ser.read(expected)
    except serial.SerialException as e:
        sys.exit(f"Serial error: {e}")

    Path(output_path).write_bytes(data)
    match = "matches the original" if data == original[:expected] else "DIFFERS from the original"
    print(f"Saved {len(data)} of {expected} bytes to {output_path}; {match}.")


if __name__ == "__main__":
    main()
